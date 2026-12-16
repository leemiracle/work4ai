# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tools/ooanalyzer/ida/README.md](tools/ooanalyzer/ida/README.md)

</details>



The Pharos static binary analysis framework is a comprehensive suite of tools and libraries designed for automated analysis of binary programs. Developed by the Software Engineering Institute at Carnegie Mellon University, Pharos provides researchers and security analysts with powerful capabilities for examining compiled executables without source code access. For detailed information on building and installing Pharos, see [Build and Installation](#2).

## Introduction to Pharos

Pharos leverages the ROSE compiler infrastructure developed by Lawrence Livermore National Laboratory to provide disassembly, control flow analysis, and instruction semantics capabilities. Built as a research project, Pharos focuses on sophisticated static analysis techniques including symbolic execution, object-oriented analysis, and API usage pattern detection.

The framework provides both a core library (`libpharos`) that implements fundamental analysis capabilities and a collection of specialized tools that address specific reverse engineering tasks.

```mermaid
flowchart TD
    subgraph "Pharos Framework"
        libpharos["libpharos Core Library"]
        tools["Analysis Tools"]
    end
    
    ROSE["ROSE Compiler Infrastructure"] --> libpharos
    libpharos --> tools
    
    subgraph "Key Capabilities"
        disassembly["Binary Disassembly"]
        cfg["Control Flow Analysis"]
        symexec["Symbolic Execution"]
        ooanalysis["Object-Oriented Analysis"]
        api["API Analysis"]
    end
    
    libpharos --> disassembly
    libpharos --> cfg
    libpharos --> symexec
    libpharos --> ooanalysis
    libpharos --> api
    
    BinaryProgram["Binary Executable"] --> ROSE
    tools --> AnalysisResults["Analysis Results"]
```

Sources: [README.md:1-28]()

## Core Library Components

The `libpharos` library forms the foundation of the framework, providing essential services for binary analysis. It implements a range of capabilities including symbolic execution, object-oriented analysis, API dictionary services, and binary partitioning.

```mermaid
flowchart TD
    subgraph "libpharos Core Components"
        descriptors["Program Descriptors"]
        sym["Symbolic Execution Engine"]
        part["Binary Partitioning System"]
        api["API Dictionary"]
        oo["Object-Oriented Analysis"]
    end
    
    descriptors --> sym
    descriptors --> part
    descriptors --> api
    descriptors --> oo
    
    subgraph "Code Entities"
        ds["DescriptorSet Class"]
        fd["FunctionDescriptor Class"]
        cd["CallDescriptor Class"]
        bbd["BasicBlockDescriptor Class"]
        apid["APIDefinition Class"]
    end
    
    descriptors --> ds
    descriptors --> fd
    descriptors --> cd
    descriptors --> bbd
    api --> apid
```

Sources: [README.md:30-87]()

## Analysis Tools

Pharos includes several specialized analysis tools built on top of the core library. Each tool addresses specific reverse engineering challenges.

| Tool | Purpose | Key Features |
|------|---------|-------------|
| OOAnalyzer | Recovery of object-oriented constructs | Class hierarchy reconstruction, virtual function table analysis, method identification |
| APIAnalyzer | Detection of API call sequences | Data and control flow analysis between API calls |
| CallAnalyzer | Analysis of function call parameters | Static parameter recovery, type inference |
| FN2Yara | Generation of YARA signatures | Function similarity detection |
| FN2Hash | Generation of function hashes | Support for binary similarity analysis |

```mermaid
flowchart LR
    subgraph "Core Library"
        libpharos["libpharos"]
    end
    
    libpharos --> OOAnalyzer
    libpharos --> APIAnalyzer
    libpharos --> CallAnalyzer
    libpharos --> FN2Yara
    libpharos --> FN2Hash
    
    subgraph "Visualization Plugins"
        ida["IDA Pro Plugin"]
        ghidra["Ghidra/Kaiju Plugin"]
    end
    
    OOAnalyzer --> ida
    OOAnalyzer --> ghidra
    
    OOAnalyzer --> JSONOutput["JSON Output"]
    APIAnalyzer --> APIReport["API Usage Report"]
    CallAnalyzer --> ParamReport["Parameter Analysis Report"]
    FN2Yara --> YARARules["YARA Signatures"]
    FN2Hash --> FunctionHashes["Function Hash Database"]
```

Sources: [README.md:30-87](), [tools/ooanalyzer/ida/README.md:1-171]()

## Object-Oriented Analysis

One of Pharos's most sophisticated capabilities is its object-oriented analysis system, implemented primarily in the OOAnalyzer tool. This system recovers C++ class hierarchies, methods, and member variables from compiled binaries.

```mermaid
flowchart TD
    BinaryExecutable["Binary Executable"] --> DS["DescriptorSet"]
    DS --> OOA["OOAnalyzer"]
    
    OOA --> VFTables["VFTable Analysis"]
    OOA --> Methods["Method Analysis"]
    OOA --> Members["Member Analysis"]
    OOA --> VCalls["Virtual Call Analysis"]
    
    VFTables & Methods & Members & VCalls --> OOSolver["OO Solver"]
    OOSolver --> PrologFacts["Prolog Facts"]
    PrologFacts --> PrologEngine["Prolog Rules Engine"]
    PrologEngine --> JSONOutput["JSON Output"]
    
    JSONOutput --> IDAPlugin["IDA Pro Plugin"]
    JSONOutput --> GhidraPlugin["Ghidra/Kaiju Plugin"]
    
    IDAPlugin --> IDAStructures["IDA Structures"]
    GhidraPlugin --> GhidraClasses["Ghidra Class Definitions"]
```

OOAnalyzer identifies object-oriented constructs through a combination of static analysis and logical inference. The system:

1. Identifies potential virtual function tables in the binary
2. Analyzes how the program uses these tables
3. Tracks object pointers through the program
4. Infers class hierarchies and relationships
5. Uses Prolog rules to reason about and reconstruct object-oriented structures

Results can be exported in JSON format and visualized in reverse engineering tools like IDA Pro and Ghidra through specialized plugins.

Sources: [README.md:39-57](), [tools/ooanalyzer/ida/README.md:1-171]()

## Development Status

Pharos is an ongoing research project with active development. While it provides substantial analysis capabilities, it has some limitations:

- Primarily tested on Windows PE executables
- OOAnalyzer focuses on Microsoft Visual C++ compiled binaries
- Some components are experimental and under active development

The framework is released under a BSD license and welcomes contributions from the research community.

Sources: [README.md:15-28]()

For more detailed information about the architecture and components, see [Architecture](#1.1). To learn about the various analysis tools, see [Tools Overview](#1.2).

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libpharos/descriptors.cpp](libpharos/descriptors.cpp)
- [libpharos/masm.cpp](libpharos/masm.cpp)
- [libpharos/masm.hpp](libpharos/masm.hpp)
- [libpharos/misc.cpp](libpharos/misc.cpp)
- [tools/ooanalyzer/ida/README.md](tools/ooanalyzer/ida/README.md)

</details>



## Purpose and Scope

This document describes the high-level architecture of the Pharos static binary analysis framework. It explains how the framework is organized, the relationships between its components, and how they work together to support binary analysis tasks. For information about specific analysis tools, see [Tools Overview](#1.2).

## Architectural Layers

Pharos is structured in three primary layers, with each layer building upon the capabilities provided by the layers below it.

```mermaid
graph TD
    ROSE["ROSE Compiler Infrastructure"] --> Pharos["Pharos Framework"]
    Pharos --> libpharos["libpharos Core Library"]
    Pharos --> Tools["Analysis Tools"]
    
    libpharos --> SymbolicExec["Symbolic Execution Engine"]
    libpharos --> OOAnalysis["Object-Oriented Analysis Components"]
    libpharos --> ApiDict["API Dictionary"]
    libpharos --> Descriptors["Program Descriptors"]
    libpharos --> PartitionSystem["Binary Partitioning System"]
    
    Tools --> OOAnalyzer["OOAnalyzer"]
    Tools --> Fn2Yara["Fn2Yara"]
    Tools --> ApiAnalyzer["APIAnalyzer"]
    Tools --> CallAnalyzer["CallAnalyzer"]
    Tools --> PathAnalyzer["PathAnalyzer"]
```

Sources: [README.md:1-29](), [libpharos/descriptors.cpp:31-163]()

### ROSE Compiler Infrastructure

At the foundation is the ROSE compiler infrastructure developed by Lawrence Livermore National Laboratory. ROSE provides essential capabilities for binary analysis:

- Disassembly of binary executables
- Control flow analysis
- Instruction semantics
- Binary file format parsing (PE, ELF)

### Core Library (libpharos)

The middle layer is the Pharos core library, implemented as `libpharos`. This library contains the primary analysis capabilities:

1. **Symbolic Execution Engine**: Simulates program execution without running code
2. **Object-Oriented Analysis**: Identifies OO constructs like classes and methods
3. **API Dictionary**: Provides information about known API functions
4. **Program Descriptors**: Maintains representations of program elements
5. **Binary Partitioning System**: Identifies and delimits functions

### Analysis Tools

The top layer consists of user-facing analysis tools built on top of the core library:

1. **OOAnalyzer**: Recovers object-oriented constructs from binaries
2. **Fn2Yara**: Generates YARA signatures for functions
3. **APIAnalyzer**: Analyzes API usage patterns
4. **CallAnalyzer**: Analyzes function call parameters
5. **PathAnalyzer**: Analyzes execution paths

Sources: [README.md:30-86]()

## Core Components in Detail

### Descriptor System

The Descriptor System is the foundation of Pharos's program representation. The `DescriptorSet` class serves as the central manager that creates and maintains various types of descriptors.

```mermaid
classDiagram
    DescriptorSet *-- FunctionDescriptor : contains
    DescriptorSet *-- CallDescriptor : contains
    DescriptorSet *-- ImportDescriptor : contains
    DescriptorSet *-- GlobalMemoryDescriptor : contains
    
    class DescriptorSet {
        +function_descriptors: map
        +call_descriptors: map
        +import_descriptors: map
        +global_descriptors: map
        +create()
        +update_connections()
        +resolve_imports()
        +get_arch_reg()
        +get_disassembler()
    }
    
    class FunctionDescriptor {
        +address: rose_addr_t
        +name: string
        +stack_delta: StackDelta
        +parameters: ParameterList
        +update_connections()
        +propagate_thunk_info()
    }
    
    class CallDescriptor {
        +address: rose_addr_t
        +target_addresses: set
        +import_targets: set
        +update_connections()
        +validate()
    }
    
    class ImportDescriptor {
        +address: rose_addr_t
        +dll_name: string
        +name: string
        +is_name_valid()
        +get_best_name()
        +get_dll_root()
    }
    
    class GlobalMemoryDescriptor {
        +address: rose_addr_t
        +bits: size_t
        +add_ref()
        +add_read()
        +add_write()
    }
```

Sources: [libpharos/descriptors.cpp:63-540]()

The initialization process in `DescriptorSet` includes:
1. Creating a partitioner to disassemble the binary
2. Loading API information from the API dictionary
3. Creating function, call, import, and global memory descriptors
4. Building a program dependence graph (PDG)
5. Establishing connections between descriptors

Sources: [libpharos/descriptors.cpp:227-249](), [libpharos/descriptors.cpp:383-489]()

### Binary Partitioning System

The Binary Partitioning System identifies functions within the binary. Pharos offers multiple partitioning strategies:

```mermaid
flowchart TD
    BinaryFile["Binary File"] --> Engine["P2Engine"]
    
    Engine --> RosePartitioner["Standard ROSE Partitioner"]
    Engine --> SupersetEngine["Pharos Superset Engine"]
    Engine --> CERTEngine["Default CERT Engine"]
    
    RosePartitioner & SupersetEngine & CERTEngine --> Functions["Identified Functions"]
    Functions --> FunctionDescriptors["Function Descriptors"]
```

Sources: [libpharos/descriptors.cpp:286-326]()

The partitioning strategy can be specified through configuration options:
- `rose` - Standard ROSE function partitioner
- `superset` - Pharos superset disassembly algorithm
- `pharos` - Default Pharos function partitioner (CERTEngine)

### Assembly Code Handling

Pharos includes components for parsing, representing, and displaying assembly code:

```mermaid
flowchart TD
    Instructions["SgAsmInstruction Objects"] --> masmModule["MASM Module"]
    
    masmModule --> unparseExpr["masm_unparseExpression()"]
    masmModule --> debugInstr["debug_instruction()"]
    masmModule --> debugFunc["debug_function()"]
    
    unparseExpr --> Display["Assembly Display"]
    debugInstr --> Display
    debugFunc --> Display
```

Sources: [libpharos/masm.hpp:15-51](), [libpharos/masm.cpp:13-413]()

The `masm` module provides functionality for displaying and manipulating assembly code:
- `debug_instruction`: Formats instruction display with address, mnemonic, operands
- `masm_unparseExpression`: Converts instruction expressions to readable assembly
- `debug_function`: Formats function display with all instructions

## Object-Oriented Analysis Architecture

The OO analysis capabilities of Pharos are primarily implemented in the OOAnalyzer tool, which works with the core library components.

```mermaid
flowchart TD
    Binary["Binary Executable"] --> DS["DescriptorSet"]
    DS --> OOA["OOAnalyzer"]
    
    OOA --> Methods["Method Analysis"]
    OOA --> VFTables["VFTable Analysis"]
    OOA --> ObjectUses["Object Usage Analysis"]
    OOA --> VirtualCalls["Virtual Call Analysis"]
    
    Methods & VFTables & ObjectUses & VirtualCalls --> OOS["OOSolver"]
    OOS --> Facts["Generate Prolog Facts"]
    Facts --> solve["Prolog Rules Engine"]
    
    solve --> guessing{"Guessing Required?"}
    guessing -->|"Yes"| reasonForward["Forward Reasoning"]
    guessing -->|"No"| finalFacts["Generate Final Facts"]
    reasonForward --> test{"Valid?"}
    test -->|"Yes"| finalFacts
    test -->|"No"| backtrack["Backtrack"]
    backtrack --> guessing
    
    finalFacts --> JSONOutput["JSON Output"]
    JSONOutput --> IDAPlugin["IDA Pro Plugin"]
    JSONOutput --> GhidraPlugin["Ghidra/Kaiju Plugin"]
```

Sources: [README.md:39-50](), [tools/ooanalyzer/ida/README.md:1-33]()

The OOAnalyzer process:
1. Uses the `DescriptorSet` to analyze the binary
2. Identifies methods, virtual function tables, and object usages
3. Generates Prolog facts describing these elements
4. Uses a Prolog rules engine to infer class relationships
5. Outputs results in JSON format
6. Provides plugins for IDA Pro and Ghidra to visualize the results

Sources: [tools/ooanalyzer/ida/README.md:34-171]()

## Binary Representation and Memory

Pharos uses several components to represent binary code and memory:

```mermaid
flowchart TD
    Binary["Binary File"] --> Memory["Memory Map"]
    Binary --> Partitioner["Partitioner"]
    
    Memory --> MemoryDescriptors["Memory Descriptors"]
    Partitioner --> Functions["Functions"]
    Partitioner --> BasicBlocks["Basic Blocks"]
    Partitioner --> Instructions["Instructions"]
    
    Functions --> FunctionDescriptors["Function Descriptors"]
    BasicBlocks --> ControlFlowGraph["Control Flow Graph"]
    Instructions --> CallDescriptors["Call Descriptors"]
    Instructions --> GlobalDescriptors["Global Memory Descriptors"]
```

Sources: [libpharos/descriptors.cpp:132-189](), [libpharos/descriptors.cpp:383-489]()

The memory representation includes:
- Memory maps from the binary file
- Function descriptors for identified functions
- Call descriptors for function calls
- Import descriptors for imported API functions
- Global memory descriptors for global variables

## Architecture Support

Pharos primarily supports analysis of x86 architecture binaries, with a focus on:
- 32-bit Windows PE executables for full OO analysis
- Basic support for 64-bit binaries
- Limited support for other architectures through ROSE

The architecture details are determined during initialization:
```
arch_bytes = disassembler->bytesPerWord();
set_global_arch_bytes(arch_bytes);
```

Sources: [libpharos/descriptors.cpp:146-162](), [README.md:47-50]()

## Integration with External Tools

Pharos integrates with popular reverse engineering tools:

### IDA Pro Plugin

The OOAnalyzer IDA Pro Plugin applies OOAnalyzer results to an IDA Pro database:
- Parses JSON output from OOAnalyzer
- Creates IDA structures for recovered classes
- Creates virtual function table structures
- Applies these structures to the disassembly
- Provides a class viewer for navigation

Sources: [tools/ooanalyzer/ida/README.md:1-86](), [tools/ooanalyzer/ida/README.md:87-167]()

### Ghidra Integration

The Kaiju plugin for Ghidra provides similar functionality:
- Was previously included as part of Pharos
- Now available as a separate project
- Imports OOAnalyzer results into Ghidra

Sources: [README.md:52-57]()

## Conclusion

The Pharos architecture is designed to provide a comprehensive framework for static binary analysis. It builds upon the ROSE compiler infrastructure to provide advanced analysis capabilities, with a particular focus on recovering object-oriented constructs from compiled binaries. The layered design allows for both reuse of core components and the development of specialized analysis tools.

---

# Page: Tools Overview

# Tools Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [tools/apianalyzer/CMakeLists.txt](tools/apianalyzer/CMakeLists.txt)
- [tools/ooanalyzer/ida/README.md](tools/ooanalyzer/ida/README.md)

</details>



This page provides an overview of the command-line analysis tools included in the Pharos static binary analysis framework. Each tool is designed for a specific type of binary analysis and built upon the `libpharos` core library.

For information about the core library that powers these tools, see [Core Library (libpharos)](#3).

## Tool Architecture

All Pharos tools share a common architectural pattern, leveraging the ROSE compiler infrastructure and the `libpharos` library.

```mermaid
graph TD
    ROSE["ROSE Compiler Infrastructure"] --> libpharos["libpharos Core Library"]
    libpharos --> Tools["Pharos Analysis Tools"]
    
    Tools --> OOAnalyzer["OOAnalyzer (tools/ooanalyzer)"]
    Tools --> APIAnalyzer["APIAnalyzer (tools/apianalyzer)"]
    Tools --> CallAnalyzer["CallAnalyzer (tools/callanalyzer)"]
    Tools --> FN2Yara["FN2Yara (tools/fn2yara)"]
    Tools --> FN2Hash["FN2Hash (tools/fn2hash)"]
    Tools --> DumpMASM["DumpMASM (tools/dumpmasm)"]
    
    libpharos --> DescriptorSet["DescriptorSet (program representation)"]
    libpharos --> Partitioner["Partitioner (function identification)"]
    libpharos --> SymbolicAnalysis["Symbolic Analysis Engine"]
    libpharos --> ApiDictionary["API Dictionary"]
```

Sources: [CMakeLists.txt:121-122](), [README.md:30-86]()

## Common Usage Pattern

All Pharos tools follow a similar command-line usage pattern:

```mermaid
flowchart LR
    Binary["Input Binary"] --> Tool["Pharos Tool"]
    Config["Configuration File (--config)"] --> Tool
    Options["Command Line Options"] --> Tool
    Tool --> Output["Analysis Output"]
    
    subgraph "Common Options"
        direction TB
        verbosity["--verbose=N"]
        threads["--threads=N"]
        apidef["--apidef=FILE"]
        partitioner["--partitioner=NAME"]
    end
```

Sources: [README.md:30-86]()

## OOAnalyzer

OOAnalyzer is a tool for analyzing and recovering object-oriented constructs from binary executables. It identifies class hierarchies, methods, and virtual function tables in C++ programs.

### Purpose

OOAnalyzer identifies object members and methods by tracking object pointers between functions in the program. It uses Prolog rules to recover object attributes. The current version supports analysis of 32-bit x86 executables compiled by Microsoft Visual C++.

### Architecture and Workflow

```mermaid
flowchart TD
    Binary["Binary Executable"] --> DS["DescriptorSet"]
    DS --> OOA["OOAnalyzer (tools/ooanalyzer)"]
    
    OOA --> Methods["Method Analysis"]
    OOA --> VFTables["VFTable Detection"]
    OOA --> ObjectUses["Object Usage Analysis"]
    OOA --> VirtualCalls["Virtual Call Analysis"]
    
    Methods & VFTables & ObjectUses & VirtualCalls --> OOSolver["OOSolver (Prolog Engine)"]
    OOSolver --> JSONOutput["JSON Output"]
    
    JSONOutput --> IDAPlugin["IDA Pro Plugin (OOAnalyzer.py)"]
    JSONOutput --> GhidraPlugin["Ghidra Plugin (Kaiju)"]
```

Sources: [README.md:39-57](), [tools/ooanalyzer/ida/README.md:1-171]()

### Integration

The OOAnalyzer results can be imported into reverse engineering tools using plugins:

1. **IDA Pro Plugin** - Located at `tools/ooanalyzer/ida/OOAnalyzer.py`, this plugin allows applying the recovered C++ class information in IDA Pro.

2. **Ghidra Plugin (Kaiju)** - Available as a separate project, this plugin provides similar functionality for the Ghidra reverse engineering platform.

Sources: [README.md:52-57](), [tools/ooanalyzer/ida/README.md:1-171]()

## APIAnalyzer

APIAnalyzer is a tool for finding sequences of API calls with specified data and control relationships. This capability is designed to detect common operating system interaction patterns, such as opening a file, writing to it, and then closing it.

### Architecture

```mermaid
flowchart TD
    Binary["Binary Executable"] --> DS["DescriptorSet"]
    DS --> API["APIAnalyzer (tools/apianalyzer/apianalyzer.cpp)"]
    Config["Signature Config (sig.json)"] --> API
    
    API --> ApiGraph["ApiGraph (call sequence analysis)"]
    API --> DataFlow["Data Flow Analysis"]
    API --> PatternMatch["Pattern Matching Engine"]
    
    ApiGraph & DataFlow & PatternMatch --> Results["API Sequence Report"]
```

Sources: [README.md:32-37](), [tools/apianalyzer/CMakeLists.txt:1-10]()

## CallAnalyzer

CallAnalyzer reports the static parameters to API calls in a binary program. It demonstrates the Pharos framework's calling convention analysis, parameter analysis, and type detection capabilities. This tool is particularly useful for understanding what data is being passed to system API calls.

### Architecture

```mermaid
flowchart TD
    Binary["Binary Executable"] --> DS["DescriptorSet"]
    DS --> Call["CallAnalyzer (tools/callanalyzer)"]
    
    Call --> FunctionAnalysis["Function Analysis"]
    Call --> ParameterAnalysis["Parameter Value Analysis"]
    Call --> TypeSystem["Type System"]
    
    FunctionAnalysis & ParameterAnalysis & TypeSystem --> Report["API Call Parameter Report"]
```

Sources: [README.md:59-65]()

## FN2Yara

FN2Yara generates YARA signatures for matching functions in executable programs. These signatures can be used to identify similar functions across different binaries, which can help determine if programs share significant behavior.

### Architecture

```mermaid
flowchart TD
    Binary["Binary Executable"] --> DS["DescriptorSet"]
    DS --> FN["FN2Yara (tools/fn2yara)"]
    
    FN --> FunctionAnalyzer["Function Analyzer"]
    FunctionAnalyzer --> SigGen["YARA Signature Generator"]
    
    SigGen --> YaraRules["YARA Rules File"]
```

Sources: [README.md:67-71]()

## FN2Hash

FN2Hash generates various hashes and descriptive properties for functions in an executable program. Like FN2Yara, it supports binary similarity analysis and can provide features for machine learning algorithms.

### Architecture

```mermaid
flowchart TD
    Binary["Binary Executable"] --> DS["DescriptorSet"]
    DS --> FN["FN2Hash (tools/fn2hash)"]
    
    FN --> FunctionAnalyzer["Function Analyzer"]
    FunctionAnalyzer --> HashGen["Hash Generator"]
    FunctionAnalyzer --> PropertyExtractor["Property Extractor"]
    
    HashGen & PropertyExtractor --> Output["Function Fingerprint Report (JSON)"]
```

Sources: [README.md:73-78]()

## DumpMASM

DumpMASM is a tool for dumping disassembly listings from an executable using the Pharos framework. It has not been actively maintained, and users are recommended to use ROSE's standard `recursiveDisassemble` instead.

Sources: [README.md:80-86]()

## Tool Selection Guide

This table provides guidance on which tool to use for specific analysis tasks:

| Analysis Task | Recommended Tool | Output Format |
|---------------|------------------|---------------|
| Recover C++ classes | OOAnalyzer | JSON + IDE integration |
| Identify API call sequences | APIAnalyzer | Text report |
| Analyze function parameters | CallAnalyzer | Text report |
| Generate signatures for malware | FN2Yara | YARA rules |
| Compare binary similarity | FN2Hash | JSON function properties |
| Basic disassembly | ROSE recursiveDisassemble | Text listing |

Sources: [README.md:30-86]()

## Integration Workflow

Pharos tools can be used independently or as part of an integrated analysis workflow:

```mermaid
flowchart TD
    Binary["Binary Executable"] --> OOA["OOAnalyzer"]
    Binary --> FN2["FN2Yara"]
    Binary --> Call["CallAnalyzer"]
    Binary --> API["APIAnalyzer"]
    
    OOA --> OOAJSON["OOAnalyzer JSON Output"]
    FN2 --> YaraRules["YARA Rules"]
    Call --> APIParams["API Parameter Report"]
    API --> APISequences["API Sequence Report"]
    
    OOAJSON --> ReverseEngineering["Reverse Engineering Tools"]
    YaraRules --> MalwareDetection["Malware Detection"]
    APIParams & APISequences --> BehaviorAnalysis["Behavior Analysis"]
    
    subgraph "Reverse Engineering Tools"
        IDAPro["IDA Pro + OOAnalyzer Plugin"]
        Ghidra["Ghidra + Kaiju Plugin"]
    end
```

Sources: [README.md:30-86](), [tools/ooanalyzer/ida/README.md:1-171]()

---

# Page: Build and Installation

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [scripts/build.bash](scripts/build.bash)
- [scripts/build_prereqs.bash](scripts/build_prereqs.bash)
- [tools/fn2yara/fn2yara.cpp](tools/fn2yara/fn2yara.cpp)

</details>



This page provides comprehensive information on how to build and install the Pharos static binary analysis framework. It covers multiple installation methods ranging from using pre-built Docker images to manually building from source code. For information about system architecture and components, see [Architecture](#1.1). For details about specific tools included in Pharos, see [Tools Overview](#1.2).

## Installation Methods

Pharos offers several installation methods with varying levels of complexity:

| Method | Difficulty | Best For | Configuration Flexibility |
|--------|------------|----------|---------------------------|
| Pre-built Docker Images | Easiest | Quick start, testing | Limited |
| Building Docker Image | Easy | Custom Docker environment | Medium |
| Build Scripts | Medium | Fresh Ubuntu installation | Medium |
| Manual Build | Hard | Custom environments, specific versions | Highest |

## Using Pre-built Docker Images

The easiest way to get started with Pharos is to use the pre-built Docker images.

```bash
# Download the image
docker pull seipharos/pharos

# Start an interactive session with a host directory mapped
docker run --rm -it -v /local/directory:/container/directory seipharos/pharos
```

The Pharos tools will be installed in `/usr/local/bin` within the container.

Sources: [INSTALL.md:4-21]()

## Building the Docker Image

You can build your own Docker image with customized configurations:

```bash
docker build --build-arg NCPU=4 -t seipharos/pharos .
```

The `NCPU` argument specifies how many cores to use for building. More cores will speed up the build process but require more RAM:
- 1-4 cores: ~4GiB RAM per CPU recommended
- 16+ cores: ~1GiB RAM per CPU should be sufficient

### Docker Build Process

```mermaid
flowchart TD
    start["docker build"] --> arg["Set build args\nNCPU, CXXFLAGS, RECLAIM"]
    arg --> baseImage["From Ubuntu Latest"]
    baseImage --> installDeps["Install Dependencies\nsudo, build-essential, etc."]
    installDeps --> buildPrereqs["Run build_prereqs.bash\nROSE, Z3, Boost, SWI Prolog"]
    buildPrereqs --> addSource["Add Pharos Source Code"]
    addSource --> buildPharos["Run build.bash\nCMake, compile, install"]
    buildPharos --> strip["Strip Debug Symbols\nFrom libraries"]
    strip --> finalImage["Final Docker Image"]
```

Sources: [Dockerfile:1-25](), [INSTALL.md:23-35](), [.devcontainer/devcontainer.json:5-14]()

## Building with Build Scripts

For Ubuntu users, Pharos provides build scripts that automate the installation process:

1. Install prerequisite packages:
```bash
sudo apt update
sudo apt install build-essential wget flex ghostscript bzip2 \
  git subversion automake libtool bison python3 libncurses-dev \
  vim-common sqlite3 libsqlite3-0 libsqlite3-dev zlib1g-dev cmake \
  libyaml-cpp-dev libboost-all-dev libboost-dev libxml2-dev ninja-build
```

2. Build all dependencies:
```bash
./scripts/build_prereqs.bash
```

3. Build and install Pharos:
```bash
NCPU=4 ./scripts/build.bash
```

The build script requires sudo access without password prompting.

### Build Scripts Architecture

```mermaid
flowchart TD
    start["Start Build Process"] --> buildPrereqs["build_prereqs.bash"]
    buildPrereqs --> boostCheck{"COMPILE_BOOST\nset?"}
    boostCheck -->|"Yes"| buildBoost["Build Boost 1.64.0"]
    boostCheck -->|"No"| skipBoost["Skip Boost Build"]
    buildBoost --> buildSWIPL["Build SWI Prolog 8.5.12"]
    skipBoost --> buildSWIPL
    buildSWIPL --> buildZ3["Build Z3 4.8.7"]
    buildZ3 --> buildROSE["Build ROSE v0.11.145.18"]
    buildROSE --> finishPrereqs["Finish Prerequisites"]
    
    finishPrereqs --> buildScript["build.bash"]
    buildScript --> setupEnv["Setup Environment"]
    setupEnv --> createBuildDir["Create build directory"]
    createBuildDir --> cmakeConfig["Configure with CMake\nSet PREFIX, ROSE_ROOT, etc."]
    cmakeConfig --> ninjaParallel["Ninja build (parallel)"]
    ninjaParallel --> checkFailed{"Build\nFailed?"}
    checkFailed -->|"Yes"| ninjaSingle["Ninja build (single thread)"]
    checkFailed -->|"No"| skipSingle["Skip single-thread build"]
    ninjaSingle --> install["sudo ninja install"]
    skipSingle --> install
    install --> reclaimCheck{"Reclaim\nSpace?"}
    reclaimCheck -->|"Yes"| runTests["Run tests"]
    reclaimCheck -->|"No"| finish["Finish Build"]
    runTests --> cleanUp["Remove build directory"]
    cleanUp --> finish
```

Sources: [scripts/build_prereqs.bash:1-76](), [scripts/build.bash:1-37](), [INSTALL.md:37-66]()

## Manual Build from Source

The most flexible but complex approach is building Pharos manually from source.

### Supported Environments

Pharos has been tested on:
- RedHat Enterprise Linux 7, GCC 8.3.1/6.3.1, Boost 1.61
- Ubuntu 19.04, GCC 8.3.0/9.1.0, Boost 1.67
- OpenSUSE Leap 15.1/Tumbleweed, GCC 8.3.1, Boost 1.69

Pharos requires C++14 support in your compiler.

### Dependencies

Building Pharos requires several key dependencies:

| Dependency | Version | Purpose | Installation |
|------------|---------|---------|-------------|
| Boost | 1.64+ | C++ libraries | OS packages or from source |
| yaml-cpp | Latest git | YAML parsing | OS packages or from source |
| SQLite | Latest | Database storage | OS packages |
| Z3 | 4.8.7 | SMT solver | Build from source |
| ROSE | v0.11.145.18+ | Compiler infrastructure | Build from source |
| SWI Prolog | 8.3.19+ (8.5.12 recommended) | OOAnalyzer reasoning | Build from source |

#### Boost Installation

Boost can be installed via OS packages or built from source:

```bash
# From OS packages
sudo yum install boost boost-devel    # RHEL/CentOS
sudo apt install libboost-dev libboost-all-dev    # Debian/Ubuntu
sudo zypper install boost-devel    # OpenSUSE

# From source
mkdir boost && cd boost
wget https://archives.boost.io/release/1.64.0/source/boost_1_64_0.tar.bz2
tar -xjvf boost_1_64_0.tar.bz2
cd boost_1_64_0
./bootstrap.sh --prefix=/usr/local
./b2 clean
./b2 -j4 toolset=gcc install
```

Required Boost components: system, thread, program_options, iostreams, filesystem, regex, wave, chrono, date_time, atomic, and serialization.

#### YAML-CPP Installation

```bash
git clone https://github.com/jbeder/yaml-cpp.git yaml
mkdir yaml/build && cd yaml/build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local -DBUILD_SHARED_LIBS=true ..
make -j4
make -j4 install
```

#### Z3 Installation

```bash
git clone -b z3-4.8.7 https://github.com/Z3Prover/z3.git
cd z3 && mkdir build && cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
make -j4
sudo make -j4 install
```

#### ROSE Installation

```bash
git clone -b develop https://github.com/rose-compiler/rose rose
cd rose
# For stable version:
git checkout v0.11.145.18
mkdir release && cd release
cmake -DCMAKE_INSTALL_PREFIX=/usr/local \
  -Denable-binary-analysis=yes -Denable-c=no \
  -Denable-java=no -Denable-fortran=no \
  -Ddisable-tutorial-directory=yes -Ddisable-tests-directory=yes ..
make -j4
sudo make -j4 install
```

#### SWI Prolog Installation

```bash
git clone --recursive -b V8.5.12 --depth 1 https://github.com/swi-prolog/swipl-devel
cd swipl-devel && mkdir build && cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local -DINSTALL_DOCUMENTATION=off ..
make
sudo make install
```

### Building Pharos

Once all dependencies are installed:

```bash
cd pharos
mkdir build && cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
make -j4
```

Run tests to verify your installation:

```bash
make tests
ctest -j4
```

Install Pharos:

```bash
sudo make install
```

Sources: [INSTALL.md:67-326]()

## Pharos Build System Architecture

The following diagram shows how the various build components interact:

```mermaid
graph TD
    source["Pharos Source Code"] --> scripts["Build Scripts"]
    scripts --> buildPrereqs["build_prereqs.bash"]
    scripts --> buildPharos["build.bash"]
    source --> cmake["CMake Configuration"]
    buildPrereqs --> extDeps["External Dependencies"]
    
    extDeps --> boost["Boost 1.64+"]
    extDeps --> z3["Z3 4.8.7"]
    extDeps --> rose["ROSE v0.11.145.18+"]
    extDeps --> swipl["SWI Prolog 8.5.12"]
    extDeps --> yamlcpp["yaml-cpp"]
    
    buildPharos --> cmake
    cmake --> ninja["Ninja Build System"]
    extDeps --> buildPharos
    ninja --> lib["libpharos Library"]
    ninja --> tools["Pharos Tools"]
    
    source --> docker["Dockerfile"]
    docker --> dockerBuild["Docker Build"]
    extDeps --> dockerBuild
    dockerBuild --> container["Docker Container"]
```

The build system is centered around CMake configuration with Ninja as the build tool of choice. The build scripts automate the process of building dependencies and the Pharos codebase itself.

Sources: [scripts/build.bash:1-37](), [scripts/build_prereqs.bash:1-76](), [Dockerfile:1-25]()

---

# Page: Prerequisites

# Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [scripts/build.bash](scripts/build.bash)
- [scripts/build_prereqs.bash](scripts/build_prereqs.bash)
- [tools/fn2yara/fn2yara.cpp](tools/fn2yara/fn2yara.cpp)

</details>



This page details the prerequisites required to build and install the Pharos static binary analysis framework. It covers system requirements, compiler toolchain, and the various third-party libraries and dependencies needed. For instructions on actually building Pharos once prerequisites are satisfied, see [Building from Source](#2.2).

## System Requirements

Pharos has significant computational and memory requirements, particularly when building its dependencies.

```mermaid
flowchart LR
    subgraph "Hardware Requirements"
        CPU["CPU: Multi-core processor"]
        RAM["RAM: 4GB+ per CPU core"]
        Disk["Disk: 10GB+ free space"]
    end
```

Sources: [INSTALL.md:30-33]()

### Operating Systems

Pharos has been tested on the following operating systems and compiler combinations:

| Operating System | Compiler | Boost Version |
|------------------|----------|---------------|
| RHEL 7 | GCC 8.3.1 | 1.61 |
| RHEL 7 | GCC 6.3.1 | 1.61 |
| Ubuntu 19.04 | GCC 8.3.0 | 1.67 |
| Ubuntu 19.04 | GCC 9.1.0 | 1.67 |
| OpenSUSE Leap 15.1/Tumbleweed | GCC 8.3.1 | 1.69 |

The build system requires a compiler with C++14 support.

Sources: [INSTALL.md:70-80]()

## Dependency Overview

Pharos requires several major dependencies that must be installed before building:

```mermaid
graph TD
    Pharos["Pharos Framework"] --> ROSE["ROSE Compiler Infrastructure"]
    Pharos --> Boost["Boost C++ Libraries"]
    Pharos --> YamlCpp["yaml-cpp"]
    Pharos --> SQLite["SQLite"]
    Pharos --> Z3["Z3 Theorem Prover"]
    Pharos --> SWIProlog["SWI Prolog 8.x"]
    
    ROSE --> Boost
    ROSE --> Z3
```

Sources: [INSTALL.md:86-97](), [scripts/build_prereqs.bash:10-53]()

### System Packages

Before building the main dependencies, several system packages are required. These can be installed using your distribution's package manager.

For Ubuntu:

```bash
sudo apt update
sudo apt install build-essential wget flex ghostscript bzip2 \
  git subversion automake libtool bison python3 libncurses-dev \
  vim-common sqlite3 libsqlite3-0 libsqlite3-dev zlib1g-dev cmake \
  libyaml-cpp-dev libboost-all-dev libboost-dev libxml2-dev ninja-build
```

Sources: [INSTALL.md:43-49](), [Dockerfile:13]()

For Red Hat-based systems (RHEL, CentOS, Fedora):

```bash
sudo yum install gcc gcc-c++ make wget flex ghostscript bzip2 \
  git subversion automake libtool bison python3 ncurses-devel \
  vim-common sqlite sqlite-devel zlib-devel cmake \
  yaml-cpp-devel boost-devel boost-devel libxml2-devel ninja-build
```

Sources: [INSTALL.md:109-111](), [INSTALL.md:182-184]()

For OpenSUSE:

```bash
sudo zypper install gcc gcc-c++ make wget flex ghostscript bzip2 \
  git subversion automake libtool bison python3 ncurses-devel \
  vim-common sqlite3 sqlite3-devel zlib-devel cmake \
  yaml-cpp-devel boost-devel libxml2-devel ninja
```

Sources: [INSTALL.md:113](), [INSTALL.md:186]()

## Major Dependencies

### Boost

Pharos uses Boost version 1.64 or later. The following Boost components are required:

- system
- thread
- program_options
- iostreams
- filesystem
- regex
- wave
- chrono
- date_time
- atomic
- serialization

You can install Boost from your distribution's package manager or build it from source:

```bash
mkdir boost
cd boost
wget https://archives.boost.io/release/1.64.0/source/boost_1_64_0.tar.bz2
tar -xjvf boost_1_64_0.tar.bz2
cd boost_1_64_0
./bootstrap.sh --prefix=/usr/local
./b2 clean
./b2 -j4 toolset=gcc install
```

Sources: [INSTALL.md:98-140](), [scripts/build_prereqs.bash:11-22]()

### yaml-cpp

The yaml-cpp library is used for configuration files. You can install it from your distribution's package manager or build from the GitHub repository:

```bash
git clone https://github.com/jbeder/yaml-cpp.git yaml
mkdir yaml/build
cd yaml/build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local -DBUILD_SHARED_LIBS=true ..
make -j4
make -j4 install
```

Sources: [INSTALL.md:150-172]()

### SQLite

SQLite is used for database functionality. Install it from your distribution's package manager:

```bash
# Ubuntu
sudo apt install sqlite3 libsqlite3-dev

# RHEL/CentOS
sudo yum install sqlite sqlite-devel

# OpenSUSE
sudo zypper install sqlite3 sqlite3-devel
```

Sources: [INSTALL.md:175-187]()

### Z3 Theorem Prover

Z3 is an SMT solver used by some Pharos tools. Version 4.8.7 is recommended:

```mermaid
flowchart TD
    Z3["Z3 Theorem Prover"] --> SMT["SMT Solving Capabilities"]
    Z3 --> Symbolic["Symbolic Expression Equivalence"]
    Z3 --> PharosTools["Required by some Pharos tools"]
```

To build Z3:

```bash
git clone -b z3-4.8.7 https://github.com/Z3Prover/z3.git
cd z3
mkdir build
cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
make -j4
sudo make -j4 install
```

Sources: [INSTALL.md:189-207](), [scripts/build_prereqs.bash:36-47]()

### ROSE Compiler Infrastructure

ROSE is the foundation for Pharos's binary analysis capabilities. It's recommended to use version v0.11.145.18 or later:

```mermaid
flowchart TD
    ROSE["ROSE Compiler Infrastructure"] --> BinaryAnalysis["Binary Analysis Component"]
    ROSE --> DisassemblyEngine["Disassembly Engine"]
    ROSE --> CFGAnalysis["Control Flow Graph Analysis"]
    BinaryAnalysis --> SymbolicExpressions["Symbolic Expression Analysis"]
    BinaryAnalysis --> PharosFramework["Pharos Framework"]
```

To build ROSE:

```bash
git clone -b develop https://github.com/rose-compiler/rose rose
cd rose
mkdir release
cd release
cmake -DCMAKE_INSTALL_PREFIX=/usr/local \
  -Denable-binary-analysis=yes -Denable-c=no \
  -Denable-java=no -Denable-fortran=no \
  -Ddisable-tutorial-directory=yes -Ddisable-tests-directory=yes ..
make -j4
sudo make -j4 install
```

Note: Building ROSE requires significant memory and CPU resources. If building with multiple cores (`-j4`), ensure you have at least 4GB of RAM per core.

Sources: [INSTALL.md:209-268](), [scripts/build_prereqs.bash:49-74]()

### SWI Prolog

SWI Prolog is required for OOAnalyzer's reasoning system. Version 8.2.0 or later is required, with version 8.3.19+ recommended for fixing a specific bug:

```bash
git clone --recursive -b V8.5.12 --depth 1 https://github.com/swi-prolog/swipl-devel
cd swipl-devel
mkdir build
cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local -DINSTALL_DOCUMENTATION=off ..
make
sudo make install
```

Sources: [INSTALL.md:270-290](), [scripts/build_prereqs.bash:25-34]()

## Automated Prerequisite Installation

For convenience, Pharos provides a script to build all prerequisites:

```bash
./scripts/build_prereqs.bash
```

This will download and install Boost, SWI Prolog, Z3, and ROSE to `/usr/local`. You can modify the installation location using the `PREFIX` environment variable:

```bash
PREFIX=/opt/pharos ./scripts/build_prereqs.bash
```

Note that building all prerequisites is resource-intensive and may take several hours depending on your system.

Sources: [INSTALL.md:52-54](), [scripts/build_prereqs.bash:1-76]()

## Build System Tools

Pharos uses CMake and Ninja for its build system:

```mermaid
flowchart LR
    CMake["CMake 3.5+"] --> NinjaGenerator["Ninja Generator"]
    NinjaGenerator --> NinjaBuildTool["Ninja Build Tool"]
    NinjaBuildTool --> ParallelBuilds["Parallel Build Process"]
    
    CMake --> ConfigureOptions["Configure Build Options"]
    CMake --> DependencyResolution["Dependency Resolution"]
    CMake --> BuildRules["Build Rules Generation"]
```

These tools are required:

1. **CMake**: Version 3.5 or later
2. **Ninja**: For faster builds (optional but recommended)

Sources: [scripts/build.bash:18-20](), [Dockerfile:13]()

## Docker Alternative

If you prefer not to install all the prerequisites manually, you can use Docker instead. See [Docker Installation](#2.3) for details on using the pre-built Docker image or building your own.

Sources: [INSTALL.md:4-35](), [Dockerfile:1-25]()

## Troubleshooting

### Memory Issues

When building ROSE, you may encounter out-of-memory errors. The build script handles this by attempting a parallel build first, then falling back to a single-threaded build if that fails:

```bash
ninja -k $NCPU -j $NCPU || true
ninja -j1
```

If you're building manually and encounter memory issues, reduce the number of parallel jobs or add more memory.

Sources: [scripts/build_prereqs.bash:71-72]()

### CMake and Boost Version Compatibility

Older versions of CMake may not recognize newer Boost versions. In this case, you may need to update CMake or modify the FindBoost.cmake module to remove the upper version bound.

Sources: [INSTALL.md:138-148]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [scripts/build.bash](scripts/build.bash)
- [scripts/build_prereqs.bash](scripts/build_prereqs.bash)
- [tools/apianalyzer/CMakeLists.txt](tools/apianalyzer/CMakeLists.txt)
- [tools/fn2yara/fn2yara.cpp](tools/fn2yara/fn2yara.cpp)

</details>



This document provides detailed instructions for building the Pharos static binary analysis framework from source code. For information about using pre-built Docker containers instead, see [Docker Installation](#2.3).

## Purpose and Overview

Building Pharos from source gives you complete control over the build process and allows you to customize the installation to fit your specific requirements. The process involves setting up the build environment, compiling dependencies, and then building the Pharos framework itself.

The build process uses CMake and Ninja to manage compilation and supports multiple operating systems including Ubuntu, RedHat Enterprise Linux, and OpenSUSE.

### Build System Architecture

```mermaid
flowchart TD
    src["Source Code"] --> scripts["Build Scripts"]
    scripts --> prereqs["build_prereqs.bash"]
    scripts --> build["build.bash"]
    
    prereqs --> boost["Boost (1.64)"]
    prereqs --> swipl["SWI Prolog (8.5.12)"]
    prereqs --> z3["Z3 (4.8.7)"]
    prereqs --> rose["ROSE (v0.11.145.18)"]
    
    build --> cmake["CMake Configuration"]
    cmake --> ninja["Ninja Build"]
    ninja --> test["Run Tests (optional)"]
    ninja --> install["Installation"]

    subgraph "Dependencies" 
        boost
        swipl
        z3
        rose
    end
    
    subgraph "Build Process"
        cmake
        ninja
        test
        install
    end
```

Sources: [scripts/build_prereqs.bash:1-76](), [scripts/build.bash:1-37](), [INSTALL.md:1-327]()

## Supported Platforms

Pharos has been tested on several configurations:

| Operating System | Compiler | Boost Version |
|------------------|----------|---------------|
| RHEL 7           | GCC 8.3.1| 1.61          |
| RHEL 7           | GCC 6.3.1| 1.61          |
| Ubuntu 19.04     | GCC 8.3.0| 1.67          |
| Ubuntu 19.04     | GCC 9.1.0| 1.67          |
| OpenSUSE Leap 15.1| GCC 8.3.1| 1.69         |

Pharos requires C++14 support, so you'll need a compiler that supports this standard.

Sources: [INSTALL.md:68-80](), [CMakeLists.txt:61-63]()

## Building with Scripts (Recommended Approach)

The simplest way to build Pharos is to use the provided build scripts. This approach automates the process of building dependencies and Pharos itself.

### Step 1: Install System Prerequisites

First, install the required system packages:

```bash
sudo apt update
sudo apt install build-essential wget flex ghostscript bzip2 \
  git subversion automake libtool bison python3 libncurses-dev \
  vim-common sqlite3 libsqlite3-0 libsqlite3-dev zlib1g-dev cmake \
  libyaml-cpp-dev libboost-all-dev libboost-dev libxml2-dev ninja-build
```

Sources: [INSTALL.md:43-49](), [Dockerfile:13]()

### Step 2: Build Dependencies

Run the `build_prereqs.bash` script to build and install all required dependencies:

```bash
./scripts/build_prereqs.bash
```

This script will build:
- SWI Prolog 8.5.12
- Z3 4.8.7
- ROSE v0.11.145.18
- Optionally Boost 1.64 (if COMPILE_BOOST environment variable is set)

Sources: [scripts/build_prereqs.bash:1-76](), [INSTALL.md:52-54]()

### Step 3: Build Pharos

Once all dependencies are installed, build Pharos using the `build.bash` script:

```bash
NCPU=4 ./scripts/build.bash
```

You can control the number of parallel jobs with the `NCPU` environment variable. Using more CPUs speeds up the build but requires more RAM. If you have limited RAM, use `NCPU=1`.

Sources: [scripts/build.bash:1-37](), [INSTALL.md:56-62]()

### Build Script Workflow Diagram

```mermaid
flowchart TD
    start["Start"] --> installsys["Install System Prerequisites"]
    installsys --> buildprereqs["Run build_prereqs.bash"]
    
    buildprereqs --> swipl["Build SWI Prolog 8.5.12"]
    swipl --> z3["Build Z3 4.8.7"]
    z3 --> rose["Build ROSE v0.11.145.18"]
    
    rose --> buildpharos["Run build.bash"]
    buildpharos --> cmakeconf["Configure with CMake"]
    cmakeconf --> ninjabuild["Build with Ninja"]
    ninjabuild --> install["Install to /usr/local"]
    
    install --> runtests["Run Tests (optional)"]
    runtests --> finish["Finished"]
```

Sources: [scripts/build_prereqs.bash:1-76](), [scripts/build.bash:1-37]()

## Manual Build Process

If you prefer more control or need to customize the build process, you can build Pharos manually.

### Building Dependencies Manually

#### Boost

Install via package manager or build from source:

```bash
wget https://archives.boost.io/release/1.64.0/source/boost_1_64_0.tar.bz2
tar -xjvf boost_1_64_0.tar.bz2
cd boost_1_64_0
./bootstrap.sh --prefix=/usr/local
./b2 clean
./b2 -j4 toolset=gcc install
```

Components needed: system, thread, program_options, iostreams, filesystem, regex, wave, chrono, date_time, atomic, and serialization.

Sources: [INSTALL.md:98-125](), [scripts/build_prereqs.bash:11-22]()

#### YAML-cpp

Install via package manager or build from source:

```bash
git clone https://github.com/jbeder/yaml-cpp.git yaml
mkdir yaml/build
cd yaml/build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local -DBUILD_SHARED_LIBS=true ..
make -j4
sudo make -j4 install
```

Sources: [INSTALL.md:150-172]()

#### SQLite

Install via package manager:

```bash
sudo apt install sqlite3 libsqlite3-dev
# or
sudo yum install sqlite sqlite-devel
# or
sudo zypper install sqlite3 sqlite3-devel
```

Sources: [INSTALL.md:174-187]()

#### Z3

Build from source:

```bash
git clone -b z3-4.8.7 https://github.com/Z3Prover/z3.git
cd z3
mkdir build
cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
make -j4
sudo make -j4 install
```

Sources: [INSTALL.md:189-207](), [scripts/build_prereqs.bash:36-47]()

#### ROSE

Build from source:

```bash
git clone -b develop https://github.com/rose-compiler/rose rose
cd rose
git checkout v0.11.145.18  # Use this version for Pharos compatibility
mkdir release
cd release
cmake -DCMAKE_INSTALL_PREFIX=/usr/local \
  -Denable-binary-analysis=yes -Denable-c=no \
  -Denable-java=no -Denable-fortran=no \
  -Ddisable-tutorial-directory=yes -Ddisable-tests-directory=yes ..
make -j4
sudo make -j4 install
```

Sources: [INSTALL.md:209-253](), [scripts/build_prereqs.bash:49-74]()

#### SWI Prolog

Build from source:

```bash
git clone --recursive -b V8.5.12 --depth 1 https://github.com/swi-prolog/swipl-devel
cd swipl-devel
mkdir build
cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local -DINSTALL_DOCUMENTATION=off ..
make
sudo make install
```

Sources: [INSTALL.md:255-290](), [scripts/build_prereqs.bash:24-34]()

### Building Pharos Manually

Once all dependencies are installed:

```bash
cd pharos
mkdir build
cd build
cmake -DCMAKE_INSTALL_PREFIX=/usr/local -DROSE_ROOT=/usr/local \
      -DBOOST_ROOT=/usr/local -DZ3_ROOT=/usr/local -DSWIPL_ROOT=/usr/local \
      -DYamlCpp_ROOT=/usr/local ..
make -j4
```

To run tests:
```bash
make tests
ctest -j4
```

To install:
```bash
sudo make install
```

Sources: [INSTALL.md:291-326](), [scripts/build.bash:14-24](), [CMakeLists.txt:1-127]()

### Dependencies Relationship Diagram

```mermaid
graph BT
    pharos["Pharos Framework"] --> rose["ROSE"]
    pharos --> boost["Boost"]
    pharos --> yamlcpp["yaml-cpp"]
    pharos --> z3["Z3"]
    pharos --> swipl["SWI Prolog"]
    
    rose --> boost
    z3 --> boost
    
    subgraph "Core Dependencies"
        rose
        boost
        yamlcpp
        z3
        swipl
    end
    
    subgraph "System Libraries"
        syslibs["System Libraries"]
    end
    
    rose --> syslibs
    boost --> syslibs
    yamlcpp --> syslibs
    z3 --> syslibs
    swipl --> syslibs
    
    syslibs --> zlib["zlib"]
    syslibs --> sqlite["SQLite"]
    syslibs --> xml["libxml2"]
    syslibs --> ncurses["ncurses"]
```

Sources: [INSTALL.md:85-97](), [CMakeLists.txt:47-50]()

## Build Configuration Options

### CMake Variables

Pharos supports several CMake configuration variables:

| Variable | Purpose | Default |
|----------|---------|---------|
| CMAKE_INSTALL_PREFIX | Installation prefix | /usr/local |
| ROSE_ROOT | Path to ROSE installation | |
| BOOST_ROOT | Path to Boost installation | |
| Z3_ROOT | Path to Z3 installation | |
| YamlCpp_ROOT | Path to yaml-cpp installation | |
| PHAROS_BUILD_TESTS | Build optional test files | OFF |
| PHAROS_BROKEN_THREADS | Turn off multi-threading | OFF |
| PHAROS_FAIL_ON_WARNING | Fail compilation on warnings | OFF |

You can set these variables with `-D` options when running CMake:

```bash
cmake -DCMAKE_INSTALL_PREFIX=/usr/local -DROSE_ROOT=/opt/rose ..
```

Sources: [CMakeLists.txt:47-118](), [scripts/build.bash:17-20]()

### Local Configuration

You can create a `local.cmake` file in the Pharos root directory to set persistent CMake variables without modifying the build scripts.

Sources: [CMakeLists.txt:40-53](), [.gitignore:28-46]()

## Troubleshooting

### Memory Issues

Building ROSE can require significant memory. If you encounter memory-related failures:

1. Reduce parallel jobs by setting `NCPU=1`
2. Add swap space if possible
3. Use compiler flags to reduce memory usage (as in the Dockerfile): `CXXFLAGS="--param ggc-min-expand=5 --param ggc-min-heapsize=32768"`

Sources: [Dockerfile:6-8](), [scripts/build_prereqs.bash:68-73]()

### Dependency Version Conflicts

If you encounter dependency version conflicts:

1. Make sure the Boost version used to build ROSE is the same as the one used for Pharos
2. Check that dependency versions match those in the build scripts
3. Use the `build_prereqs.bash` script to ensure compatible versions

Sources: [INSTALL.md:98-104](), [CMakeLists.txt:73-80]()

### Build Failures

Common build failures and solutions:

1. **CMake not finding a dependency**: Set the appropriate `*_ROOT` variable
2. **Compiler errors about C++14 features**: Make sure your compiler supports C++14
3. **Link errors**: Ensure all dependencies are built with compatible options

Sources: [CMakeLists.txt:61-63](), [INSTALL.md:79-80]()

---

# Page: Docker Installation

# Docker Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [scripts/build_prereqs.bash](scripts/build_prereqs.bash)
- [tools/fn2yara/fn2yara.cpp](tools/fn2yara/fn2yara.cpp)

</details>



This page explains how to install and use the Pharos static binary analysis framework using Docker containers. Docker provides a convenient, isolated environment with all required dependencies pre-configured, making it the easiest way to get started with Pharos. For information about building Pharos from source without Docker, see [Building from Source](#2.2).

## Overview of Docker Installation Options

Pharos provides two primary Docker installation methods:

1. **Using pre-built Docker images** - The easiest and recommended approach
2. **Building a custom Docker image** - Useful when you need to customize the image

```mermaid
flowchart TD
    Start["Start Pharos Installation"]
    PreBuilt["Use Pre-built Docker Images"]
    CustomBuild["Build Custom Docker Image"]
    
    Start --> Decision{"Choose Installation Method"}
    Decision -->|"Easiest (Recommended)"| PreBuilt
    Decision -->|"Customizable"| CustomBuild
    
    PreBuilt --> Pull["docker pull seipharos/pharos"]
    Pull --> Run["docker run --rm -it -v /dir:/dir seipharos/pharos"]
    
    CustomBuild --> Clone["Clone Pharos Repository"]
    Clone --> Build["docker build --build-arg NCPU=X -t seipharos/pharos ."]
    Build --> Run
```

Sources: [INSTALL.md:4-35]()

## Using Pre-built Docker Images

The simplest way to get started with Pharos is to use the pre-built Docker images. These images contain the entire Pharos framework and all its dependencies, ready to use.

### Pulling the Image

To download the pre-built Pharos Docker image:

```bash
docker pull seipharos/pharos
```

Alternatively, you can use the GitHub Container Registry (ghcr.io) images that are built through the CI/CD pipeline:

```bash
docker pull ghcr.io/cmu-sei/pharos
```

### Running Pharos in a Container

To start an interactive session:

```bash
docker run --rm -it -v /dir:/dir seipharos/pharos
```

Where:
- `--rm` removes the container when it exits
- `-it` provides an interactive terminal
- `-v /dir:/dir` maps a directory from the host to the container (replace `/dir` with the directory containing your binary files)

The Pharos tools will be installed in `/usr/local/bin` inside the container.

Sources: [INSTALL.md:4-21]()

## Building a Custom Docker Image

You may want to build your own Docker image if you need to customize Pharos or want to ensure you have the latest version.

### Prerequisites

- Docker installed on your system
- Git to clone the Pharos repository

### Building the Image

1. Clone the Pharos repository:
   ```bash
   git clone https://github.com/cmu-sei/pharos.git
   cd pharos
   ```

2. Build the Docker image:
   ```bash
   docker build --build-arg NCPU=4 -t seipharos/pharos .
   ```

   The `NCPU` argument specifies the number of cores to use for building. Using more processors consumes more RAM:
   - For 1-4 CPUs: approximately 4GiB of RAM per CPU
   - For 16+ CPUs: approximately 1GiB of RAM per CPU

3. Run the container using the same command as with pre-built images:
   ```bash
   docker run --rm -it -v /dir:/dir seipharos/pharos
   ```

Sources: [INSTALL.md:23-35](), [Dockerfile:1-24]()

## Docker Image Architecture

The Pharos Docker image is built upon Ubuntu and includes all necessary dependencies and the Pharos framework itself.

```mermaid
flowchart TD
    Base["Ubuntu Base Image"]
    Dependencies["System Dependencies"]
    BuildPrereqs["Build Prerequisites"]
    PharosCode["Pharos Source Code"]
    Build["Build & Install Pharos"]
    Final["Final Pharos Image"]
    
    Base --> Dependencies
    Dependencies --> BuildPrereqs
    BuildPrereqs -->|"build_prereqs.bash"| ExternalDeps["External Dependencies"]
    ExternalDeps --> ROSE["ROSE Compiler v0.11.145.18"]
    ExternalDeps --> Boost["Boost 1.64.0"]
    ExternalDeps --> Z3["Z3 Solver 4.8.7"]
    ExternalDeps --> SWIProlog["SWI Prolog 8.5.12"]
    
    PharosCode --> Build
    ROSE & Boost & Z3 & SWIProlog --> Build
    Build -->|"build.bash"| Final
```

Sources: [Dockerfile:1-24](), [scripts/build_prereqs.bash:1-77]()

### Docker Image Components

The Docker image includes the following key components:

| Component | Version | Purpose |
|-----------|---------|---------|
| Ubuntu | Latest | Base operating system |
| ROSE | v0.11.145.18 | Compiler infrastructure for binary analysis |
| Boost | 1.64.0 | C++ libraries used by Pharos |
| Z3 | 4.8.7 | SMT solver used for symbolic analysis |
| SWI Prolog | 8.5.12 | Used by OOAnalyzer for reasoning system |
| Pharos Tools | Latest | Binary analysis tools installed in `/usr/local/bin` |

Sources: [scripts/build_prereqs.bash:10-74](), [Dockerfile:10-19]()

## Multi-Architecture Support

Pharos Docker images are built for multiple CPU architectures through the CI/CD pipeline, making them available for different hardware platforms.

```mermaid
flowchart TD
    GHActions["GitHub Actions Workflow"]
    BuildAMD64["Build amd64 Image"]
    BuildARM64["Build arm64 Image"]
    Push["Push to GitHub Container Registry"]
    Manifest["Create Multi-Architecture Manifest"]
    Final["Final Multi-Architecture Image"]
    
    GHActions --> BuildAMD64 & BuildARM64
    BuildAMD64 & BuildARM64 --> Push
    Push --> Manifest
    Manifest --> Final
```

Currently supported architectures:
- `amd64` (x86_64) - Standard desktop/server architecture
- `arm64` (aarch64) - ARM-based systems including Apple Silicon Macs

Sources: [.github/workflows/docker.yml:15-100]()

## CI/CD Pipeline for Docker Images

Pharos uses GitHub Actions to automatically build and publish Docker images when changes are pushed to the repository.

### Build Triggers

The Docker build workflow is triggered by:
- Pushes to any branch
- Pull requests
- Weekly scheduled builds (Saturdays at 06:42 UTC)

### Build Process

The workflow:
1. Checks out the code
2. Sets up Docker Buildx for multi-architecture builds
3. Logs in to GitHub Container Registry
4. Extracts metadata for Docker tags
5. Builds and pushes images for each architecture (amd64, arm64)
6. Creates multi-architecture manifests

Docker images are tagged based on:
- Branch name
- Git commit SHA
- "latest" for the default branch

Sources: [.github/workflows/docker.yml:1-100]()

## Using Pharos Tools in Docker

After starting the container, all Pharos tools are available in the `/usr/local/bin` directory. These include:

- **OOAnalyzer** - Recovers object-oriented constructs from binaries
- **Fn2Yara** - Generates YARA signatures from functions
- **APIAnalyzer** - Analyzes API usage patterns
- **PathAnalyzer** - Analyzes execution paths
- **CallAnalyzer** - Analyzes function call parameters

Example of using a tool inside the Docker container:

```bash
fn2yara --help
ooanalyzer --json output.json binary_file
```

When analyzing binaries, make sure they are in a directory that you've mounted into the container using the `-v` option.

Sources: [INSTALL.md:14-21](), [tools/fn2yara/fn2yara.cpp:19-682]()

## Performance Considerations

The Dockerfile uses compiler flags to reduce memory usage by default:

```
--param ggc-min-expand=5 --param ggc-min-heapsize=32768
```

When running memory-intensive analyses in Docker containers, consider:

1. Limiting the number of parallel processes when building (`NCPU` parameter)
2. Allocating sufficient memory to the Docker container (especially for large binaries)
3. Using volume mounts for I/O operations to avoid copying large files into the container

Sources: [Dockerfile:7-8]()

## Troubleshooting

### Common Issues

1. **Insufficient memory during build**
   - Solution: Reduce the `NCPU` value when building or increase Docker's memory allocation

2. **Permission issues with mounted volumes**
   - Solution: Ensure the user inside the container has appropriate permissions for mounted directories

3. **Container exits immediately**
   - Solution: Make sure to use the `-it` flag to get an interactive terminal

Sources: [INSTALL.md:25-35]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [azure-pipelines.yml](azure-pipelines.yml)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline used for building, testing, and deploying the Pharos static binary analysis framework. The CI/CD pipeline is implemented using Azure Pipelines for building and testing the code, and GitHub Actions for creating and publishing Docker images.

For information on building Pharos from source manually, see [Building from Source](#2.2). For information on using the pre-built Docker images, see [Docker Installation](#2.3).

## Overview

The Pharos CI/CD pipeline consists of two main components:

1. **Azure Pipelines**: Responsible for building the Pharos codebase and its dependencies, and running tests.
2. **GitHub Actions**: Responsible for building Docker images and publishing them to GitHub Container Registry (GHCR).

The pipeline runs automatically on code pushes, pull requests, and on a weekly schedule to ensure the codebase remains buildable over time.

### CI/CD Pipeline Architecture

```mermaid
flowchart TD
    subgraph triggers["Trigger Mechanisms"]
        pr["Pull Request"]
        push["Push to Branch"]
        schedule["Weekly Schedule"]
    end

    subgraph azurePipelines["Azure Pipelines"]
        buildPrereqs["Build_Prereqs Job"]
        buildPharos["Build_Pharos Job"]
        test["Run Tests"]
    end

    subgraph githubActions["GitHub Actions"]
        dockerBuildAMD64["Docker Build (AMD64)"]
        dockerBuildARM64["Docker Build (ARM64)"]
        createManifest["Create Multi-arch Manifest"]
        pushImages["Push Images to GHCR"]
    end

    pr --> buildPrereqs
    push --> buildPrereqs
    schedule --> buildPrereqs

    pr --> dockerBuildAMD64
    pr --> dockerBuildARM64
    push --> dockerBuildAMD64
    push --> dockerBuildARM64
    schedule --> dockerBuildAMD64
    schedule --> dockerBuildARM64

    buildPrereqs --> buildPharos
    buildPharos --> test

    dockerBuildAMD64 & dockerBuildARM64 --> createManifest
    createManifest --> pushImages
```

Sources: [azure-pipelines.yml:1-84](), [.github/workflows/docker.yml:1-101]()

## Azure Pipelines Configuration

Azure Pipelines is used to build the Pharos codebase and its dependencies, and to run tests. The pipeline is defined in the `azure-pipelines.yml` file at the root of the repository.

### Key Configuration Settings

The Azure Pipelines workflow is configured with the following key settings:

- **Schedule**: Runs weekly on Sundays at 12:00 UTC (`cron: "0 12 * * 0"`)
- **Variables**:
  - `CCACHE_DIR`: Directory for ccache to speed up compilation
  - `PREFIX`: Installation directory for built prerequisites (`/usr/local/pharos-build`)
  - `CXXFLAGS`: Compiler flags (`-std=c++11 -D_GLIBCXX_USE_CXX11_ABI=1`)

| Variable | Value | Purpose |
|----------|-------|---------|
| `CCACHE_DIR` | `$(Pipeline.Workspace)/cache` | Directory for ccache storage |
| `PREFIX` | `/usr/local/pharos-build` | Installation path for prerequisites |
| `CXXFLAGS` | `-std=c++11 -D_GLIBCXX_USE_CXX11_ABI=1` | Compiler flags |

Sources: [azure-pipelines.yml:1-14]()

### Job Structure

The Azure Pipelines workflow consists of two main sequential jobs:

```mermaid
flowchart TD
    subgraph azurePipelines["Azure Pipelines Workflow"]
        buildPrereqs["Build_Prereqs Job"]
        buildPharos["Build_Pharos Job"]
        
        subgraph buildPrereqsSteps["Build_Prereqs Steps"]
            installCCache1["Install ccache"]
            installPrereqs1["Install system prerequisites"]
            setupCache1["Setup ccache with Cache@2 task"]
            runBuildPrereqs["Run build_prereqs.bash -reclaim"]
            createTarball["Create local.tar of prerequisites"]
            publishArtifact["Publish Prereqs artifact"]
        end
        
        subgraph buildPharosSteps["Build_Pharos Steps"]
            installCCache2["Install ccache"]
            installPrereqs2["Install system prerequisites"]
            setupCache2["Setup ccache with Cache@2 task"]
            downloadArtifact["Download Prereqs artifact"]
            extractTarball["Extract prerequisites from local.tar"]
            runBuildPharos["Run build.bash -reclaim"]
        end
        
        buildPrereqs --> buildPharos
        
        installCCache1 --> installPrereqs1
        installPrereqs1 --> setupCache1
        setupCache1 --> runBuildPrereqs
        runBuildPrereqs --> createTarball
        createTarball --> publishArtifact
        
        installCCache2 --> installPrereqs2
        installPrereqs2 --> setupCache2
        setupCache2 --> downloadArtifact
        downloadArtifact --> extractTarball
        extractTarball --> runBuildPharos
    end
```

Sources: [azure-pipelines.yml:16-84]()

#### Build_Prereqs Job Details

The `Build_Prereqs` job is responsible for building all the prerequisites required by Pharos, including ROSE, Boost, Z3, SWI Prolog, and other dependencies. The job runs on an Ubuntu 20.04 VM and has a timeout of 660 minutes (11 hours).

Key steps in this job:

1. Install ccache and update PATH to use linked compiler versions
2. Install system prerequisites using apt-get
3. Set up ccache cache using the Azure Pipelines Cache@2 task
4. Run the `build_prereqs.bash` script with the `-reclaim` option and `NCPU=2` to limit concurrency
5. Create a tarball (`local.tar`) of the built prerequisites
6. Publish the tarball as a pipeline artifact for use by the `Build_Pharos` job

Sources: [azure-pipelines.yml:16-48]()

#### Build_Pharos Job Details

The `Build_Pharos` job depends on the successful completion of the `Build_Prereqs` job. It's responsible for building the Pharos codebase itself, using the prerequisites built by the `Build_Prereqs` job. This job also runs on an Ubuntu 20.04 VM and has a timeout of 660 minutes.

Key steps in this job:

1. Install ccache and update PATH to use linked compiler versions
2. Install system prerequisites using apt-get
3. Set up ccache cache using the Azure Pipelines Cache@2 task
4. Download the `Prereqs` artifact containing the prerequisites tarball
5. Extract the prerequisites tarball to the designated prefix directory
6. Run the `build.bash` script with the `-reclaim` option and `NCPU=2` to limit concurrency

Sources: [azure-pipelines.yml:50-84]()

### Caching Strategy

The Azure Pipelines workflow employs an effective caching strategy to speed up builds:

- **ccache**: Used in both jobs to cache compiled object files, with cache keys based on OS, job name, and compiler flags
- **Artifact passing**: The built prerequisites are passed between jobs as an artifact to avoid redundant rebuilding

This caching strategy reduces build times by avoiding repeated compilation of unchanged source files and reconstruction of prerequisite libraries.

Sources: [azure-pipelines.yml:10-11](), [azure-pipelines.yml:32-36](), [azure-pipelines.yml:65-69]()

## GitHub Actions Configuration

GitHub Actions is used to build and publish Docker images for Pharos. The workflow is defined in the `.github/workflows/docker.yml` file.

### Workflow Triggers and Settings

The GitHub Actions workflow is configured with the following triggers and settings:

- **Triggers**:
  - Push to any branch
  - Pull requests
  - Weekly schedule (Saturdays at 06:42 UTC)
- **Registry**: GitHub Container Registry (ghcr.io)

Sources: [.github/workflows/docker.yml:1-14]()

### Workflow Structure

The GitHub Actions workflow consists of two main jobs:

```mermaid
flowchart TD
    subgraph githubActions["GitHub Actions Docker Workflow"]
        buildMatrix["build job (matrix strategy)"]
        createManifest["create-manifest job"]
        
        subgraph buildJobSteps["Build Job Steps (Per Architecture)"]
            checkoutCode["actions/checkout@v4"]
            setupBuildx["docker/setup-buildx-action@v3"]
            loginToGHCR["docker/login-action@v3"]
            extractMetadata["docker/metadata-action@v5"]
            buildAndPush["docker/build-push-action@v5"]
            logDigest["Log Docker image digest"]
        end
        
        subgraph createManifestSteps["Create Manifest Steps"]
            loginToGHCR2["docker/login-action@v3"]
            extractMetadata2["docker/metadata-action@v5"]
            createPushManifest["Create and push multi-architecture manifest"]
        end
        
        buildMatrix --> createManifest
        
        checkoutCode --> setupBuildx
        setupBuildx --> loginToGHCR
        loginToGHCR --> extractMetadata
        extractMetadata --> buildAndPush
        buildAndPush --> logDigest
        
        loginToGHCR2 --> extractMetadata2
        extractMetadata2 --> createPushManifest
    end
```

Sources: [.github/workflows/docker.yml:15-101]()

#### Build Matrix Job

The `build` job uses a matrix strategy to parallelize builds across multiple architectures:

| Architecture | Runner |
|--------------|--------|
| amd64 | ubuntu-latest |
| arm64 | ubuntu-24.04-arm |

For each architecture, the job performs the following steps:

1. Checkout the code using `actions/checkout@v4`
2. Set up Docker Buildx for multi-architecture builds using `docker/setup-buildx-action@v3`
3. Log in to GitHub Container Registry (GHCR) using `docker/login-action@v3`
4. Extract metadata (tags, labels) for Docker images using `docker/metadata-action@v5`
   - Images are tagged with architecture-specific suffixes (e.g., `-amd64`, `-arm64`)
5. Build and push the Docker image using `docker/build-push-action@v5`
   - Images are only pushed on push events or on pull requests with the "push to docker" label
   - Build arguments include `NCPU=4` to control build concurrency
   - Caching is used to speed up builds (except for weekly scheduled builds)

Sources: [.github/workflows/docker.yml:15-67]()

#### Create Manifest Job

The `create-manifest` job runs after the successful completion of the `build` job and only if Docker images were pushed. Its purpose is to create and push multi-architecture manifests that include both amd64 and arm64 variants. 

The job performs these steps:

1. Log in to GitHub Container Registry
2. Extract metadata (tags) for Docker images
3. For each tag:
   - Create a manifest referencing both architecture-specific images
   - Push the manifest to GHCR

This enables users to pull images without specifying an architecture, and Docker will automatically select the appropriate image for their system architecture.

Sources: [.github/workflows/docker.yml:69-101]()

## CI/CD Pipeline Workflow

The following diagram illustrates how both CI/CD systems work together to build, test, and deploy Pharos:

```mermaid
flowchart TD
    subgraph triggers["Repository Events"]
        codeChange["Code Change"]
        prEvent["Pull Request"]
        pushEvent["Push to Branch"]
        weeklyAPSchedule["Weekly Azure (Sunday)"]
        weeklyGHSchedule["Weekly GitHub (Saturday)"]
    end
    
    subgraph buildPipeline["Build Pipeline (Azure)"]
        buildPrereqs["build_prereqs.bash"]
        buildPharos["build.bash"]
        runTests["Run Tests"]
    end
    
    subgraph dockerPipeline["Docker Pipeline (GitHub)"]
        buildDockerAMD64["Build Dockerfile (AMD64)"]
        buildDockerARM64["Build Dockerfile (ARM64)"]
        pushImages["Push Architecture-Specific Images"]
        createMultiArchManifest["Create Multi-Architecture Manifest"]
    end
    
    subgraph artifacts["Artifacts"]
        pharosBinary["Pharos Binaries"]
        dockerImages["Docker Images in GHCR"]
    end
    
    codeChange --> |Triggers| prEvent
    codeChange --> |Triggers| pushEvent
    
    prEvent --> buildPipeline
    pushEvent --> buildPipeline
    weeklyAPSchedule --> buildPipeline
    
    prEvent --> dockerPipeline
    pushEvent --> dockerPipeline
    weeklyGHSchedule --> dockerPipeline
    
    buildPrereqs --> buildPharos
    buildPharos --> runTests
    runTests --> pharosBinary
    
    buildDockerAMD64 & buildDockerARM64 --> pushImages
    pushImages --> createMultiArchManifest
    createMultiArchManifest --> dockerImages
```

Sources: [azure-pipelines.yml:1-84](), [.github/workflows/docker.yml:1-101]()

### Job Dependencies and Artifact Flow

The CI/CD pipeline employs a sequential workflow with job dependencies:

1. In Azure Pipelines:
   - `Build_Prereqs` runs first to build all dependencies
   - `Build_Pharos` depends on `Build_Prereqs` and uses its output artifact

2. In GitHub Actions:
   - The `build` matrix job runs all architectures in parallel
   - The `create-manifest` job depends on the `build` job

This structure ensures that jobs run in the correct order and that artifacts produced by one job are available to dependent jobs.

## Summary

The Pharos CI/CD pipeline integrates Azure Pipelines and GitHub Actions to provide a comprehensive build, test, and deployment solution:

- **Azure Pipelines** handles the compilation and testing of the Pharos codebase
- **GitHub Actions** automates the building and publishing of Docker images

The pipeline's efficiency is enhanced through:
- Strategic caching with ccache and Docker layer caching
- Artifact passing between jobs
- Parallel builds for multiple architectures
- Weekly scheduled builds to catch integration issues early

This dual-pipeline approach ensures that Pharos is continuously built, tested, and made available for deployment through Docker images, supporting both amd64 and arm64 architectures.

Sources: [azure-pipelines.yml:1-84](), [.github/workflows/docker.yml:1-101]()

---

# Page: Core Library (libpharos)

# Core Library (libpharos)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpharos/descriptors.cpp](libpharos/descriptors.cpp)
- [libpharos/masm.cpp](libpharos/masm.cpp)
- [libpharos/masm.hpp](libpharos/masm.hpp)
- [libpharos/misc.cpp](libpharos/misc.cpp)
- [libpharos/options.cpp](libpharos/options.cpp)
- [libpharos/partitioner.cpp](libpharos/partitioner.cpp)
- [libpharos/partitioner.hpp](libpharos/partitioner.hpp)

</details>



The Core Library (libpharos) is the foundation of the Pharos static binary analysis framework. It provides essential components and services for analyzing binary executables, serving as a bridge between the underlying ROSE compiler infrastructure and the higher-level analysis tools. For information about specific analysis tools built on libpharos, see [Tools Overview](#1.2).

## Architecture Overview

```mermaid
graph TD
    ROSE["ROSE Compiler Infrastructure"] --> libpharos["libpharos Core Library"]
    libpharos --> Tools["Pharos Analysis Tools"]
    
    subgraph "libpharos Components"
        DescriptorSystem["Descriptor System"] --> FunctionDesc["Function Descriptors"]
        DescriptorSystem --> CallDesc["Call Descriptors"]
        DescriptorSystem --> ImportDesc["Import Descriptors"]
        DescriptorSystem --> GlobalDesc["Global Memory Descriptors"]
        
        Partitioner["Binary Partitioner"]
        APIDict["API Dictionary"]
        Config["Configuration System"]
        MemMgmt["Memory Management"]
        Utilities["Utility Functions"]
    end
    
    Partitioner --> DescriptorSystem
    APIDict --> DescriptorSystem
```

Sources: [libpharos/descriptors.cpp:1-63](), [libpharos/partitioner.hpp:1-20]()

## Descriptor System

The Descriptor System is the central component of libpharos, providing a structured representation of program elements. It's implemented through the `DescriptorSet` class, which serves as the main entry point for using the library.

```mermaid
classDiagram
    class DescriptorSet {
        +function_descriptors: FunctionDescriptorMap
        +call_descriptors: CallDescriptorMap
        +import_descriptors: ImportDescriptorMap
        +global_descriptors: GlobalMemoryDescriptorMap
        +add_function_descriptor()
        +add_import()
        +create()
        +update_connections()
        +resolve_imports()
        +init()
    }
    
    class FunctionDescriptor {
        +get_address()
        +get_name()
        +get_parameters()
        +get_stack_delta()
    }
    
    class CallDescriptor {
        +get_address()
        +get_target_address()
        +update_connections()
    }
    
    class ImportDescriptor {
        +get_address()
        +get_dll()
        +get_name()
        +get_ordinal()
        +merge_api_definition()
    }
    
    class GlobalMemoryDescriptor {
        +get_address()
        +get_size()
        +add_ref()
    }
    
    DescriptorSet --> "many" FunctionDescriptor: manages
    DescriptorSet --> "many" CallDescriptor: manages
    DescriptorSet --> "many" ImportDescriptor: manages
    DescriptorSet --> "many" GlobalMemoryDescriptor: manages
```

Sources: [libpharos/descriptors.cpp:63-95](), [libpharos/descriptors.cpp:255-277](), [libpharos/descriptors.cpp:131-249]()

### DescriptorSet Class

The `DescriptorSet` class is the primary interface for interacting with the binary analysis capabilities. It manages collections of various descriptor types and provides methods to create, access, and update these descriptors.

Key methods include:

| Method | Description |
|--------|-------------|
| `init()` | Initializes the descriptor set after partitioning |
| `create()` | Creates descriptors based on partitioning results |
| `update_connections()` | Links descriptors to each other based on relationships |
| `resolve_imports()` | Resolves imported functions using the API dictionary |
| `add_function_descriptor()` | Adds a function descriptor to the set |
| `add_import()` | Adds an import descriptor to the set |
| `get_func()` | Gets a function descriptor by address |
| `get_call()` | Gets a call descriptor by address |

Sources: [libpharos/descriptors.cpp:131-249](), [libpharos/descriptors.cpp:383-489](), [libpharos/descriptors.cpp:491-509]()

### Descriptor Types

The descriptor system uses several types of descriptors to represent different program elements:

| Descriptor Type | Purpose | Key Methods |
|-----------------|---------|-------------|
| `FunctionDescriptor` | Represents a function | `get_address()`, `get_name()`, `get_parameters()` |
| `CallDescriptor` | Represents a call site | `get_address()`, `get_target_address()`, `update_connections()` |
| `ImportDescriptor` | Represents an imported function | `get_address()`, `get_dll()`, `get_name()`, `get_ordinal()` |
| `GlobalMemoryDescriptor` | Represents a global memory location | `get_address()`, `get_size()`, `add_ref()` |

Sources: [libpharos/descriptors.cpp:63-95](), [libpharos/descriptors.cpp:384-489]()

## Binary Partitioning System

The Binary Partitioning System is responsible for dividing the binary executable into functions, basic blocks, and data regions. It extends ROSE's partitioning capabilities with Pharos-specific enhancements.

```mermaid
graph TD
    Binary["Binary Executable"] --> createPartitioner["create_partitioner()"]
    createPartitioner --> Partitioner["Partitioner Object"]
    Partitioner --> Engine["Partitioning Engine"]
    
    Engine -->|uses| RefuseZeroCode["RefuseZeroCode"]
    Engine -->|uses| RefuseOverlappingCode["RefuseOverlappingCode"]
    Engine -->|uses| MatchJmpToPrologue["MatchJmpToPrologue"]
    
    Partitioner --> Functions["Functions"]
    Partitioner --> BasicBlocks["Basic Blocks"]
    Partitioner --> DataBlocks["Data Blocks"]
    
    Functions --> DescriptorSet
    BasicBlocks --> DescriptorSet
    DataBlocks --> DescriptorSet
```

Sources: [libpharos/partitioner.hpp:19-210](), [libpharos/partitioner.cpp:110-444]()

### Partitioning Engines

Libpharos provides several custom partitioning engines that extend ROSE's capabilities:

| Engine | Description |
|--------|-------------|
| `CERTEngine` | Default engine with enhanced function detection, thunk handling, and gap analysis |
| `SupersetEngine` | Aggressive engine attempting to disassemble all possible instructions |
| `P2Engine` | Base engine wrapping ROSE's Partitioner2 with customizations |

Sources: [libpharos/partitioner.hpp:129-201](), [libpharos/partitioner.cpp:1104-1216]()

### Partitioning Process

The partitioning process follows these steps:

1. Load the binary executable and create a memory map
2. Initialize the partitioner with appropriate settings
3. Identify entry points and function start addresses
4. Recursively disassemble from these points
5. Identify additional functions using prologue patterns
6. Handle special cases like thunks and padding
7. Build the function call graph

Sources: [libpharos/partitioner.cpp:110-444](), [libpharos/descriptors.cpp:234-238]()

## Configuration and Options

The library includes a robust system for handling configuration options, including command-line arguments, configuration files, and environment variables.

```mermaid
graph TD
    CommandLine["Command Line Arguments"] --> OptionParser["parse_cert_options()"]
    ConfigFiles["Configuration Files"] --> OptionParser
    EnvironmentVars["Environment Variables"] --> OptionParser
    
    OptionParser --> ProgOptVarMap["ProgOptVarMap"]
    ProgOptVarMap --> DescriptorSet
    ProgOptVarMap --> Partitioner
    ProgOptVarMap --> APIDict["API Dictionary"]
    
    ProgOptVarMap --> ResourceLimits["Resource Limits"]
    ProgOptVarMap --> LoggingConfig["Logging Configuration"]
```

Sources: [libpharos/options.cpp:138-270](), [libpharos/options.cpp:376-705]()

### ProgOptVarMap Class

The `ProgOptVarMap` class extends Boost's program options variable map with Pharos-specific functionality:

| Method | Description |
|--------|-------------|
| `config()` | Accesses the configuration settings |
| `get<T>()` | Gets a typed option value with fallback to configuration |
| `count()` | Checks if an option was specified |

Sources: [libpharos/options.cpp:276-294](), [libpharos/options.cpp:376-705]()

### Resource Limits

Pharos implements resource limits to prevent analysis from consuming excessive resources:

| Limit | Description | Option |
|-------|-------------|--------|
| Timeout | Time limit for analysis | `--timeout` |
| Function timeout | CPU limit per function | `--per-function-timeout` |
| Memory limit | Memory limit for analysis | `--maximum-memory` |
| Instruction limit | Maximum instructions per basic block | `--maximum-instructions-per-block` |
| Iteration limit | Maximum iterations per function | `--maximum-iterations-per-function` |

Sources: [libpharos/options.cpp:187-203](), [libpharos/partitioner.cpp:1662-1699]()

## API Dictionary

The API Dictionary provides information about external functions imported by the binary, enabling accurate analysis of API calls.

```mermaid
graph TD
    ImportDescriptor -->|uses| APIDict["API Dictionary"]
    APIDict -->|contains| APIDefinition["API Definitions"]
    APIDefinition -->|has| FunctionName["Function Name"]
    APIDefinition -->|has| Parameters["Parameters"]
    APIDefinition -->|has| StackDelta["Stack Delta"]
    
    DescriptorSet -->|calls| ResolveImports["resolve_imports()"]
    ResolveImports -->|uses| APIDict
    ResolveImports -->|updates| ImportDescriptor
```

Sources: [libpharos/descriptors.cpp:133-135](), [libpharos/descriptors.cpp:549-589]()

### Import Resolution

The import resolution process:

1. For each import in the binary, retrieve DLL and function name/ordinal
2. Look up the function in the API dictionary
3. Merge the API definition with the import descriptor
4. Update function parameters and stack delta information

Sources: [libpharos/descriptors.cpp:549-589](), [libpharos/descriptors.cpp:593-623]()

## Utility Functions

Libpharos provides numerous utility functions to simplify common operations in binary analysis.

### Assembly Utilities

The `masm.cpp` module provides utilities for working with assembly instructions:

| Function | Description |
|----------|-------------|
| `debug_instruction()` | Formats an instruction for debugging output |
| `debug_function()` | Formats a function's instructions for debugging output |
| `masm_unparseX86Expression()` | Converts an X86 expression to a string representation |

Sources: [libpharos/masm.cpp:145-301](), [libpharos/masm.cpp:337-413]()

### Instruction Analysis

The `misc.cpp` module contains functions for analyzing instructions:

| Function | Description |
|----------|-------------|
| `insn_is_call()` | Checks if an instruction is a call |
| `insn_is_jmp()` | Checks if an instruction is an unconditional jump |
| `insn_is_control_flow()` | Checks if an instruction affects control flow |
| `insn_get_fallthru()` | Gets the fallthrough address of an instruction |
| `insn_get_branch_target()` | Gets the branch target of an instruction |

Sources: [libpharos/misc.cpp:112-323]()

## Initialization and Usage Flow

```mermaid
sequenceDiagram
    participant Tool as "Tool"
    participant DS as "DescriptorSet"
    participant Part as "Partitioner"
    participant ROSE as "ROSE"
    
    Tool->>DS: DescriptorSet(options)
    DS->>Part: create_partitioner(options)
    Part->>ROSE: analyze binary
    ROSE-->>Part: instruction and CFG data
    Part-->>DS: function and basic block info
    DS->>DS: init()
    Note over DS: Initialize API Dictionary
    DS->>DS: create()
    Note over DS: Create descriptors
    DS->>DS: update_connections()
    Note over DS: Link descriptors
    DS->>DS: resolve_imports()
    Note over DS: Process imports
    DS-->>Tool: Ready for analysis
```

Sources: [libpharos/descriptors.cpp:131-249](), [libpharos/descriptors.cpp:383-489](), [libpharos/partitioner.cpp:110-444]()

## Using libpharos in Tools

A typical pattern for using libpharos in a tool:

1. Parse command-line options using `pharos::parse_cert_options()`
2. Create a `DescriptorSet` with the binary to analyze
3. Access functions, calls, and imports through the descriptor set
4. Perform tool-specific analysis
5. Output results

Sources: [libpharos/options.cpp:707-719](), [libpharos/descriptors.cpp:255-277]()

---

# Page: Symbolic Execution Engine

# Symbolic Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpharos/cdg.cpp](libpharos/cdg.cpp)
- [libpharos/cdg.hpp](libpharos/cdg.hpp)
- [libpharos/misc.hpp](libpharos/misc.hpp)
- [libpharos/rose.hpp](libpharos/rose.hpp)
- [libpharos/semantics.hpp](libpharos/semantics.hpp)
- [libpharos/state.cpp](libpharos/state.cpp)
- [libpharos/state.hpp](libpharos/state.hpp)
- [libpharos/znode.hpp](libpharos/znode.hpp)

</details>



The Symbolic Execution Engine forms the core analysis foundation of the Pharos framework. It enables static analysis of binaries by simulating program execution using symbolic values rather than concrete ones, allowing the framework to reason about multiple execution paths simultaneously without actually running the code. This engine is a fundamental component that powers other analyses in Pharos, including object-oriented analysis, API usage analysis, and path analysis.

For binary partitioning that determines function and basic block boundaries used by this engine, see [Binary Partitioning](#3.4). For higher-level analyses that build upon this engine, see [Object-Oriented Analysis](#4).

## Architecture Overview

```mermaid
graph TD
    subgraph "Symbolic Execution Engine"
        SymValues["Symbolic Values"] --> SymState["Symbolic State"]
        SymValues --> SymExpr["Expression System"]
        
        SymState --> RegState["Register State"]
        SymState --> MemState["Memory State"]
        MemState --> MapMem["Map-based Model"]
        MemState --> ListMem["List-based Model"]
        
        SymExpr --> TreeNodes["Expression Trees"]
        TreeNodes --> LeafNodes["Leaf Nodes\n(variables/constants)"]
        TreeNodes --> IntNodes["Internal Nodes\n(operations)"]
        
        SymState --> StateMerge["State Merging"]
        SymState --> RiscOps["RISC Operators"]
    end
    
    Z3["Z3 Solver"] <--> SymState
    ROSE["ROSE IR"] <--> SymExpr
```

Sources: [libpharos/semantics.hpp:26-64](), [libpharos/state.hpp:16-43]()

## Symbolic Representation

### Symbolic Values

The foundation of the symbolic execution engine is the `SymbolicValue` class, which represents a value that may be concrete (a specific number) or symbolic (a variable or expression).

```mermaid
classDiagram
    class SymbolicValue {
        +TreeNodePtr expr
        +is_incomplete() bool
        +get_stack_const() boost::optional~int64_t~
        +get_memory_type() MemoryType
        +get_possible_values() TreeNodePtrSet
        +can_be_equal(other) bool
        +merge(elt, condition, inverted) void
    }
    
    class TreeNode {
        +hash() uint64_t
        +nBits() size_t
    }
    
    class LeafNode {
        +constant/variable
    }
    
    class InternalNode {
        +operation
        +children
    }
    
    TreeNode <|-- LeafNode
    TreeNode <|-- InternalNode
    SymbolicValue o-- TreeNode: contains
```

Sources: [libpharos/semantics.hpp:64-252](), [libpharos/misc.hpp:51-65]()

Symbolic values have several important properties:

- **Validity**: A value can be valid or invalid (zero width)
- **Completeness**: A value can be marked as incomplete, indicating that it was not reasoned about rigorously (e.g., after loops)
- **Memory Type**: Values representing addresses can be categorized as stack, heap, or image memory
- **Possible Values**: A value can represent multiple possible concrete values

Sources: [libpharos/semantics.hpp:107-129]()

### Expression Trees

Symbolic expressions are represented as trees:

- **Leaf Nodes**: Represent constants or variables
- **Internal Nodes**: Represent operations like ADD, SUB, MUL, AND, OR, XOR, ITE (If-Then-Else)

The engine tracks additional information such as the defining instructions for each symbolic value, enabling data flow analysis.

Sources: [libpharos/misc.hpp:56-93]()

## State Management

The engine maintains a representation of the program state during analysis, comprising register and memory states.

### Register State

The `SymbolicRegisterState` class tracks symbolic values associated with each register:

```mermaid
classDiagram
    class SymbolicRegisterState {
        +read_register(rd) SymbolicValuePtr
        +inspect_register(rd) SymbolicValuePtr
        +equals(other) bool
        +diff(other) RegisterSet
    }
    
    class RegisterStateGeneric {
        +readRegister(rd, undefined, ops) BaseSValuePtr
    }
    
    RegisterStateGeneric <|-- SymbolicRegisterState
```

Sources: [libpharos/state.hpp:76-167](), [libpharos/state.cpp:27-123]()

Key capabilities include:
- Reading register values
- Comparing register states from different paths
- Finding differences between register states

### Memory State

Pharos supports two memory models:

1. **Map-based Memory Model** (`SymbolicMemoryMapState`): Efficient for random access but less precise for aliasing analysis
2. **List-based Memory Model** (`SymbolicMemoryListState`): More precise for tracking aliases but less efficient

```mermaid
classDiagram
    class SymbolicMemoryMapState {
        +read_memory(address, nbits) SymbolicValuePtr
        +write_memory(address, value) void
        +equals(other) bool
        +merge(other, addrOps, valOps) bool
    }
    
    class SymbolicMemoryListState {
        +allCells() CellList
    }
    
    class BaseMemoryCellMap
    class BaseMemoryCellList
    
    BaseMemoryCellMap <|-- SymbolicMemoryMapState
    BaseMemoryCellList <|-- SymbolicMemoryListState
```

Sources: [libpharos/state.hpp:169-357](), [libpharos/state.cpp:346-424]()

The map-based model uses symbolic address hashes as keys for efficient lookups, while the list-based model maintains a history of memory operations for more precise alias analysis.

### Combined State

The `SymbolicState` class combines register and memory state:

```mermaid
classDiagram
    class SymbolicState {
        +get_register_state() SymbolicRegisterStatePtr
        +read_register(reg) SymbolicValuePtr
        +read_memory(address, nbits) SymbolicValuePtr
        +equals(other) bool
        +merge(other, ops, condition) bool
    }
    
    SymbolicState o-- SymbolicRegisterState: contains
    SymbolicState o-- SymbolicMemoryMapState: contains (map-based)
    SymbolicState o-- SymbolicMemoryListState: contains (list-based)
```

Sources: [libpharos/state.hpp:522-671](), [libpharos/state.cpp:310-339]()

## State Merging

When analyzing branching code, the engine needs to merge states from different execution paths. The `CERTMerger` class handles this operation:

```mermaid
classDiagram
    class CERTMerger {
        +bool inverted
        +SymbolicValuePtr condition
        +instance() Ptr
    }
    
    class Merger
    
    Merger <|-- CERTMerger
```

Sources: [libpharos/state.hpp:51-73](), [libpharos/state.cpp:23-25]()

The merger uses the branch condition to create if-then-else expressions that capture the possible values from both paths. For memory states, special care is taken to handle cells that exist in one state but not the other.

Sources: [libpharos/state.cpp:426-541]()

## Abstract Memory Access

The engine tracks memory and register accesses using the `AbstractAccess` class:

```mermaid
classDiagram
    class AbstractAccess {
        +SymbolicValuePtr memory_address
        +RegisterDescriptor register_descriptor
        +size_t size
        +SymbolicValuePtr value
        +InsnSet latest_writers
        +bool isRead
        +bool is_reg() const
        +bool is_mem() const
    }
```

This provides a unified representation for tracking both memory and register accesses, enabling sophisticated data flow analysis.

Sources: [libpharos/semantics.hpp:274-351]()

## Integration with Constraint Solving

The symbolic execution engine integrates with the Z3 theorem prover through the `PharosZ3Solver` class:

```mermaid
classDiagram
    class PharosZ3Solver {
        +z3_to_treenode(expr) TreeNodePtr
        +treenode_to_z3(tnp) z3::expr
        +simplify(e) z3::expr
        +mk_and(args) z3::expr
        +mk_or(args) z3::expr
    }
```

This allows the engine to:
- Convert between symbolic expressions and Z3 formulas
- Determine if path constraints are satisfiable
- Find concrete values that satisfy constraints
- Simplify complex expressions

Sources: [libpharos/znode.hpp:26-139]()

## Control Flow Analysis Integration

The symbolic execution engine works closely with control flow analysis through the Control Dependence Graph (CDG):

```mermaid
classDiagram
    class CDG {
        +dominates(a, b) bool
        +post_dominates(a, b) bool
        +getControlDependencies() Addr2InsnSetMap
    }
```

This enables the engine to understand:
- Dominance relationships between basic blocks
- Which branch conditions control the execution of each block
- Dependencies between different parts of the program

Sources: [libpharos/cdg.hpp:23-83](), [libpharos/cdg.cpp:16-236]()

## Usage in Higher-Level Analyses

The symbolic execution engine serves as the foundation for multiple higher-level analyses in Pharos:

1. **Object-Oriented Analysis**: Uses symbolic execution to track object usages, methods, and virtual function tables

2. **API Analysis**: Leverages symbolic execution to determine parameter values passed to API calls

3. **Path Analysis**: Employs symbolic execution to reason about feasible paths through a program

4. **Call Analysis**: Uses symbolic execution to track parameter values passed between functions

Sources: High-Level Architecture diagram (from instructions)

## Memory Chunking

For more efficient processing of memory regions, the engine provides a `CellMapChunks` class that groups contiguous memory chunks:

```mermaid
classDiagram
    class CellMapChunks {
        +begin() iterator
        +end() iterator
    }
    
    class Chunk {
        +begin() iterator
        +end() iterator
        +symbol() TreeNodePtr
    }
    
    CellMapChunks o-- "*" Chunk: contains
```

This allows for efficient traversal and analysis of memory regions that represent structures or arrays.

Sources: [libpharos/state.hpp:382-517](), [libpharos/state.cpp:151-236]()

## Summary

The Symbolic Execution Engine in Pharos provides a robust foundation for analyzing binary code without execution. By maintaining symbolic representations of program state and integrating with constraint solving, it enables sophisticated analyses of program behavior, data flow, and control flow. This engine powers the higher-level analyses in the Pharos framework, making it a critical component of the overall system.

---

# Page: Program Descriptors

# Program Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpharos/descriptors.cpp](libpharos/descriptors.cpp)
- [libpharos/masm.cpp](libpharos/masm.cpp)
- [libpharos/masm.hpp](libpharos/masm.hpp)
- [libpharos/misc.cpp](libpharos/misc.cpp)

</details>



The Program Descriptors system is a core component of the Pharos framework that provides a unified abstraction over binary program elements such as functions, calls, imports, and global memory locations. It serves as a bridge between the low-level program representation provided by ROSE and the higher-level analyses performed by Pharos tools. For information about API handling, see [API Dictionary](#3.3).

## Overview

Program Descriptors encapsulate and enrich the information obtained from the ROSE disassembler, providing a more convenient interface for analysis tools. The system maintains relationships between different program elements, enabling sophisticated analyses that traverse the program structure.

```mermaid
classDiagram
    class DescriptorSet {
        +function_descriptors: FunctionDescriptorMap
        +call_descriptors: CallDescriptorMap
        +import_descriptors: ImportDescriptorMap
        +global_descriptors: GlobalMemoryDescriptorMap
        +add_function_descriptor()
        +add_import()
        +create()
        +update_connections()
        +resolve_imports()
    }
    
    class FunctionDescriptor {
        +get_address(): rose_addr_t
        +update_connections()
        +propagate_thunk_info()
        +validate()
    }
    
    class CallDescriptor {
        +get_address(): rose_addr_t
        +update_connections()
        +add_import_target()
        +validate()
    }
    
    class ImportDescriptor {
        +get_address(): rose_addr_t
        +get_name(): string
        +get_dll_name(): string
        +get_ordinal(): size_t
        +validate()
    }
    
    class GlobalMemoryDescriptor {
        +get_address(): rose_addr_t
        +add_ref()
        +validate()
    }
    
    DescriptorSet "1" *-- "*" FunctionDescriptor: contains
    DescriptorSet "1" *-- "*" CallDescriptor: contains
    DescriptorSet "1" *-- "*" ImportDescriptor: contains
    DescriptorSet "1" *-- "*" GlobalMemoryDescriptor: contains
    FunctionDescriptor "1" -- "*" CallDescriptor: contains
    CallDescriptor "1" -- "*" ImportDescriptor: may target
```

Sources: [libpharos/descriptors.cpp:31-716]()

## DescriptorSet

The `DescriptorSet` class is the central component of the Program Descriptors system. It serves as a container for all types of descriptors and manages their creation and interconnections.

### Initialization and Creation

A `DescriptorSet` is typically created once per binary analysis, with the constructor handling the parsing and initial analysis of the binary file:

```mermaid
sequenceDiagram
    participant Client
    participant DS as "DescriptorSet"
    participant P2 as "ROSE Partitioner"
    participant API as "API Dictionary"
    
    Client->>DS: "Create(vm, specimens)"
    DS->>P2: "create_partitioner()"
    P2-->>DS: "partitioner"
    DS->>DS: "init()"
    DS->>API: "create_standard(vm)"
    API-->>DS: "apidb"
    DS->>DS: "create()"
    Note over DS: Creates function, call, import, and global descriptors
    DS->>DS: "update_connections()"
    Note over DS: Links descriptors together
    DS-->>Client: "Initialized DescriptorSet"
```

Sources: [libpharos/descriptors.cpp:131-249](), [libpharos/descriptors.cpp:281-334]()

### Key Components

The `DescriptorSet` maintains several maps that organize the different types of descriptors:

| Map | Type | Purpose |
|-----|------|---------|
| `function_descriptors` | `FunctionDescriptorMap` | Maps function addresses to their descriptors |
| `call_descriptors` | `CallDescriptorMap` | Maps call instruction addresses to their descriptors |
| `import_descriptors` | `ImportDescriptorMap` | Maps import addresses to their descriptors |
| `global_descriptors` | `GlobalMemoryDescriptorMap` | Maps global memory addresses to their descriptors |
| `import_variables` | `ImportVariableMap` | Maps symbolic variable IDs to their import descriptors |

Sources: [libpharos/descriptors.cpp:63-95](), [libpharos/descriptors.cpp:383-489]()

## Descriptor Types

### FunctionDescriptor

The `FunctionDescriptor` represents a function in the binary program. It provides access to the function's properties and its relationships with other program elements.

Key attributes and methods:
- Address (entry point)
- Basic blocks
- Callers and callees
- Stack delta information
- Parameter information

Sources: [libpharos/descriptors.cpp:82-95](), [libpharos/descriptors.cpp:383-392](), [libpharos/descriptors.cpp:497-508]()

### CallDescriptor

The `CallDescriptor` represents a call instruction or a tail-call-optimized jump instruction. It tracks the instruction's properties and its potential targets.

Key attributes and methods:
- Address of the call instruction
- The containing function
- Call targets (functions or imports)
- Call parameters

Sources: [libpharos/descriptors.cpp:477-487](), [libpharos/descriptors.cpp:492-495](), [libpharos/descriptors.cpp:610-623]()

### ImportDescriptor

The `ImportDescriptor` represents an imported function from a DLL. It provides information about the import and facilitates analysis of cross-module calls.

Key attributes and methods:
- Address in the Import Address Table
- DLL name
- Function name or ordinal
- Symbolic loader variable

Sources: [libpharos/descriptors.cpp:63-80](), [libpharos/descriptors.cpp:176-225](), [libpharos/descriptors.cpp:549-585]()

### GlobalMemoryDescriptor

The `GlobalMemoryDescriptor` represents a global memory location referenced by the program. It tracks which instructions reference the memory location.

Key attributes and methods:
- Address of the memory location
- Size (typically arch_bits)
- Instructions that reference the location

Sources: [libpharos/descriptors.cpp:404-474]()

## Creation Process

The creation process involves several steps:

1. **Initialization**: The `DescriptorSet` constructor initializes the architecture information and creates a partitioner.
2. **Function Discovery**: The partitioner identifies functions in the binary.
3. **Descriptor Creation**: The `create()` method creates descriptors for functions, calls, imports, and global memory.
4. **Connection Update**: The `update_connections()` method establishes relationships between descriptors.

```mermaid
flowchart TD
    A["Constructor(vm, specimens)"] --> B["init()"]
    B --> C["create_partitioner()"]
    B --> D["Set architecture info"]
    B --> E["Create API Dictionary"]
    B --> F["Process imports"]
    B --> G["create()"]
    G --> H["Create function descriptors"]
    G --> I["Create call descriptors"]
    G --> J["Create global memory descriptors"]
    B --> K["update_connections()"]
    K --> L["Connect calls to targets"]
    K --> M["Connect functions to callers/callees"]
    K --> N["Propagate thunk information"]
```

Sources: [libpharos/descriptors.cpp:383-508]()

## Architecture Support

The Program Descriptors system handles architecture-specific details, primarily supporting x86 and x64 architectures. It manages differences like register naming and pointer sizes.

Key architecture-related functionality:
- `set_global_arch_bytes()`: Sets the architecture word size (4 for 32-bit, 8 for 64-bit)
- `get_arch_reg()`: Retrieves registers in an architecture-independent way
- `get_arch_bits()`: Returns the architecture bit width (32 or 64)

Sources: [libpharos/descriptors.cpp:33-61](), [libpharos/descriptors.cpp:143-164](), [libpharos/misc.cpp:843-854]()

## Integration with Other Components

The Program Descriptors system integrates with several other components of the Pharos framework:

```mermaid
flowchart TD
    A["DescriptorSet"] --> B["ROSE Partitioner"]
    A --> C["API Dictionary"]
    A --> D["Function Call Graph"]
    A --> E["PDG Graph"]
    
    F["OOAnalyzer"] --> A
    G["Function Analysis Tools"] --> A
    H["Symbolic Execution"] --> A
    
    subgraph "Core Infrastructure"
        B
        C
        D
        E
    end
    
    subgraph "Analysis Tools"
        F
        G
        H
    end
```

Sources: [libpharos/descriptors.cpp:237-248](), [libpharos/descriptors.cpp:133-143]()

## Using Program Descriptors

The Program Descriptors system provides a convenient interface for various analyses:

### Accessing Functions

```cpp
// Get a function by address
const FunctionDescriptor* fd = ds.get_func(addr);

// Get all functions that contain a specific address
std::vector<const FunctionDescriptor*> fds = ds.get_funcs_containing_address(addr);
```

Sources: [libpharos/descriptors.cpp:625-677]()

### Resolving Imports

```cpp
// Resolve all imports with information from the API Dictionary
ds.resolve_imports();

// Get an import descriptor by address
ImportDescriptor* id = ds.get_import(addr);

// Get an import descriptor from a symbolic value (loader variable)
ImportDescriptor* id = ds.get_import_by_variable(symval);
```

Sources: [libpharos/descriptors.cpp:549-608]()

### Analyzing Calls

```cpp
// Get a call descriptor by address
const CallDescriptor* cd = ds.get_call(addr);

// Update a call's target if it calls an import
ds.update_import_target(symval, insn);
```

Sources: [libpharos/descriptors.cpp:610-623]()

## Conclusion

The Program Descriptors system provides a crucial abstraction layer in the Pharos framework, bridging the gap between low-level binary representation and high-level analyses. It encapsulates complex binary structures into manageable objects with clearly defined relationships, enabling sophisticated analyses while hiding implementation details related to the underlying ROSE infrastructure.

---

# Page: API Dictionary

# API Dictionary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpharos/apidb.cpp](libpharos/apidb.cpp)
- [libpharos/apidb.hpp](libpharos/apidb.hpp)
- [share/prolog/oorules/README.md](share/prolog/oorules/README.md)

</details>



The API Dictionary is a core component of the Pharos framework that provides a system for storing, retrieving, and managing information about API functions, particularly those from Windows DLLs. It enables Pharos analysis tools to identify API calls in binaries, understand their parameters and return types, and analyze their behavior. This helps with reverse engineering tasks like understanding program functionality, identifying malicious behavior, and analyzing API usage patterns.

For information about how the API Dictionary is used in specific analysis tools, see [APIAnalyzer](#5.2).

## Overview

The API Dictionary system provides:

1. Lookup of API functions by DLL name and function name
2. Lookup of API functions by DLL name and ordinal number
3. Lookup of API functions by regex pattern
4. Information about function parameters, return types, and calling conventions
5. Support for multiple data sources (JSON files, SQLite databases, etc.)

### Key Diagram: API Dictionary Architecture

```mermaid
classDiagram
    APIDictionary <|-- MultiApiDictionary
    APIDictionary <|-- JSONApiDictionary
    APIDictionary <|-- SQLLiteApiDictionary
    APIDictionary <|-- DecoratedDictionary
    APIDictionary <|-- PassThroughDictionary
    PassThroughDictionary <|-- ReportDictionary
    PassThroughDictionary <|-- DLLStateCacheDict
    
    class APIDictionary {
        <<abstract>>
        +get_api_definition(dll_name, func_name)
        +get_api_definition(func_name)
        +get_api_definition(regex)
        +get_api_definition(dll_name, ordinal)
        +get_api_definition(addr)
        +handles_dll(dll_name)
        +describe()
    }
    
    class MultiApiDictionary {
        +add(dict)
    }
    
    class JSONApiDictionary {
        -load_json(filename)
        -known_dll(dll_name)
    }
    
    class SQLLiteApiDictionary {
        -Data
        -get_db_function(lookup)
    }
    
    class DecoratedDictionary {
        Parse MSVC decorated names
    }
    
    class PassThroughDictionary {
        #subdict()
    }
    
    class ReportDictionary {
        +dll_error_log(s)
        +fn_error_log(s)
        +fn_detail_log(s)
    }
    
    class DLLStateCacheDict {
        -cache
    }
```

Sources: [libpharos/apidb.hpp:3-451](), [libpharos/apidb.cpp:26-177]()

## API Dictionary Core Classes

The API Dictionary is based on a flexible architecture with an abstract base class and multiple implementations:

### APIDictionary

The abstract base class that defines the interface for all dictionary implementations:

```mermaid
classDiagram
    class APIDictionary {
        <<abstract>>
        +get_api_definition(dll_name, func_name): APIDefinitionList
        +get_api_definition(func_name): APIDefinitionList
        +get_api_definition(regex): APIDefinitionList
        +get_api_definition(dll_name, ordinal): APIDefinitionList
        +get_api_definition(addr): APIDefinitionList
        +handles_dll(dll_name): bool
        +describe(): string
        +create_standard(vm): unique_ptr~APIDictionary~
        +initDiagnostics(): Facility&
    }
```

The `create_standard()` static method is the primary factory method used to create an API Dictionary instance with the appropriate configuration. It reads configuration from the program options and creates a hierarchy of dictionary implementations.

Sources: [libpharos/apidb.hpp:57-106](), [libpharos/apidb.cpp:365-408]()

### Dictionary Implementations

The framework provides several implementations of the API Dictionary interface:

1. **MultiApiDictionary**: Contains multiple dictionaries and tries each one in order until it finds a match.
2. **JSONApiDictionary**: Loads API definitions from JSON files (either a single file or a directory of per-DLL files).
3. **SQLLiteApiDictionary**: Loads API definitions from an SQLite database.
4. **DecoratedDictionary**: Extracts API information from decorated function names (like `_Function@12`).
5. **PassThroughDictionary**: Base class for wrapper dictionaries that delegate to another dictionary.
6. **ReportDictionary**: Adds logging capabilities to another dictionary.
7. **DLLStateCacheDict**: Caches DLL lookup results for better performance.

Sources: [libpharos/apidb.hpp:108-440](), [libpharos/apidb.cpp:180-1751]()

## Data Flow and Initialization

### API Dictionary Creation Process

```mermaid
flowchart TD
    subgraph "API Dictionary Factory"
        config["Config.yaml apidb"]
        cmdline["--apidb Command Line"]
        create["create_standard()"]
    end

    subgraph "Dictionary Hierarchy"
        multidb["MultiApiDictionary"]
        jsondb["JSONApiDictionary"]
        sqldb["SQLLiteApiDictionary"]
        decdb["DecoratedDictionary"]
        reportdb["ReportDictionary"]
    end

    subgraph "Data Sources"
        jsonfiles["JSON API Files"]
        sqlitedb["SQLite API Database"]
        names["Decorated Names"]
    end

    config -->|Load| create
    cmdline -->|Load| create
    create -->|Create| multidb
    multidb -->|Add| jsondb
    multidb -->|Add| sqldb
    multidb -->|Add| decdb
    multidb -->|Wrap with| reportdb
    
    jsondb -.->|Read| jsonfiles
    sqldb -.->|Query| sqlitedb
    decdb -.->|Parse| names
    
    reportdb -->|Return| finaldb["Final API Dictionary"]
```

The dictionary is initialized through the `create_standard()` static method, which:

1. Creates a `MultiApiDictionary` as the base container
2. Adds dictionaries from command-line and config file paths
3. Adds a `DecoratedDictionary` as a fallback
4. Wraps everything in a `ReportDictionary` for logging

Sources: [libpharos/apidb.cpp:365-408]()

### API Lookup Process

```mermaid
flowchart TD
    client["Client Code"] -->|"get_api_definition(dll, func)"| reportdb["Report Dictionary"]
    reportdb -->|Forward lookup| multidb["Multi API Dictionary"]
    multidb -->|Try each| dicts["Dictionary Implementations"]
    
    dicts -->|1st| jsondb["JSON Dictionary"]
    dicts -->|2nd| sqldb["SQLite Dictionary"]
    dicts -->|Last| decdb["Decorated Dictionary"]
    
    jsondb -->|Cache miss| jsonLoad["Load JSON File"]
    jsonLoad -->|Parse| jsonData["JSON Data"]
    jsonData -->|Create| defs1["API Definitions"]
    
    sqldb -->|Query| sqliteQuery["Execute SQL Query"]
    sqliteQuery -->|Results| defs2["API Definitions"]
    
    decdb -->|Parse| nameParser["Parse Decorated Name"]
    nameParser -->|Extract info| defs3["API Definitions"]
    
    defs1 & defs2 & defs3 -->|Return| result["API Definition List"]
    result -->|Return to| client
```

When a client requests API information:

1. The request is passed through any wrapper dictionaries (like `ReportDictionary`)
2. The primary dictionary (usually `MultiApiDictionary`) tries each implementation
3. The first implementation that finds a match returns the results
4. The results are returned as `APIDefinitionPtr` objects in an `APIDefinitionList`

Sources: [libpharos/apidb.cpp:89-95](), [libpharos/apidb.cpp:99-133]()

## Data Structures

### APIDefinition

The `APIDefinition` structure contains all information about an API function:

```mermaid
classDiagram
    APIDefinition "1" -- "*" APIParam : contains
    
    class APIDefinition {
        +source: APIDictionary const &
        +export_name: string
        +display_name: string
        +dll_name: string
        +dll_version: string
        +dll_stamp: string
        +relative_address: rose_addr_t
        +calling_convention: string
        +return_type: string
        +parameters: vector~APIParam~
        +stackdelta: size_t
        +ordinal: size_t
        +get_name(): string
    }
    
    class APIParam {
        +name: string
        +type: string
        +direction: inout_t
        +NONE, IN, OUT, INOUT: inout_t
    }
```

Key fields include:
- `export_name`: The exported name of the function
- `display_name`: A user-friendly name (often demangled)
- `dll_name`: The name of the DLL containing the function
- `calling_convention`: The calling convention (e.g., "stdcall", "cdecl")
- `parameters`: Information about function parameters
- `stackdelta`: The number of bytes popped from the stack (important for analyzing calls)
- `ordinal`: The ordinal number of the function (for ordinal-based imports)

Sources: [libpharos/apidb.hpp:31-50](), [libpharos/apidb.cpp:83-88]()

### APIParam

The `APIParam` structure contains information about a function parameter:

```
struct APIParam {
  enum inout_t { NONE, IN, OUT, INOUT };
  std::string   name;
  apidb::type_t type;
  inout_t       direction;
};
```

The `direction` field indicates whether the parameter is an input parameter, an output parameter, or both.

Sources: [libpharos/apidb.hpp:22-27](), [libpharos/apidb.cpp:35-54]()

## Dictionary Implementations

### JSONApiDictionary

The JSON-based dictionary can load API definitions from:
- A single JSON file containing all definitions
- A directory containing per-DLL JSON files (loaded on demand)

JSON files are structured with API information organized by function name and DLL name. The dictionary maintains internal maps for quick lookup by name, ordinal, and address.

Sources: [libpharos/apidb.cpp:180-637]()

### SQLLiteApiDictionary

The SQLite-based dictionary loads API definitions from an SQLite database. It supports multiple database schema versions and uses prepared statements for efficient querying.

The dictionary handles:
- Lookup by function name and DLL name
- Lookup by ordinal number
- Lookup by regex pattern
- Parameter information retrieval

Sources: [libpharos/apidb.cpp:684-1418]()

### DecoratedDictionary

This specialized dictionary parses Microsoft Visual C++ decorated function names to extract information about functions. This provides a fallback for functions not found in other dictionaries.

For example, from a name like `_FunctionName@12`, it can determine:
- Function name: `FunctionName`
- Calling convention: `stdcall`
- Stack delta: 12 bytes (3 parameters on 32-bit)

Sources: [libpharos/apidb.cpp:1666-1751]()

## Usage Example

Here's an example of how the API Dictionary is typically used in Pharos:

```cpp
// Create a standard API dictionary
auto apidict = APIDictionary::create_standard(vm);

// Look up a function by name and DLL
auto defs = apidict->get_api_definition("kernel32.dll", "CreateFileA");

// Process the results
for (const auto& def : defs) {
  std::cout << "Function: " << def->display_name << std::endl;
  std::cout << "Parameters: " << def->parameters.size() << std::endl;
  std::cout << "Stack delta: " << def->stackdelta << std::endl;
}
```

## Configuration

The API Dictionary can be configured through command-line options and configuration files:

| Option | Description |
|--------|-------------|
| `--apidb <path>` | Specify an API database file or directory to use |
| `pharos.apidb` in config.yaml | Configure API databases in the configuration file |

The API database files can be in JSON format or SQLite format. JSON files can be either single files containing all definitions or directories containing per-DLL JSON files.

## Summary

The API Dictionary is a flexible system for looking up information about API functions. It supports multiple data sources, efficient querying, and provides detailed information about function parameters and calling conventions. This information is essential for many of Pharos's analysis tools, which need to understand how binary code interacts with external APIs.

The architecture allows for easy extension with new dictionary implementations and data sources, making it adaptable to different analysis requirements and target systems.

Sources: [libpharos/apidb.hpp:3-451](), [libpharos/apidb.cpp:1-1761]()

---

# Page: Binary Partitioning

# Binary Partitioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpharos/options.cpp](libpharos/options.cpp)
- [libpharos/partitioner.cpp](libpharos/partitioner.cpp)
- [libpharos/partitioner.hpp](libpharos/partitioner.hpp)

</details>



Binary partitioning is a fundamental capability within the Pharos static binary analysis framework that divides executable files into analyzable components such as functions and basic blocks. This partitioning process creates the foundation for more advanced analyses in the Pharos ecosystem, including function analysis, object-oriented structure recovery, and API usage pattern detection.

For information about the overall architecture of Pharos, see [Architecture](#1.1). For details about the descriptor system that uses the partitioned data, see [Program Descriptors](#3.2).

## Overview of Binary Partitioning

The binary partitioning system in Pharos leverages the ROSE compiler infrastructure's Partitioner2 engine but extends it with custom functionality to handle challenging real-world cases in binary analysis. This extension allows Pharos to more accurately identify function boundaries, basic blocks, and control flow in complex executables.

```mermaid
flowchart TD
    subgraph "Binary Partitioning Process"
        Executable["Binary Executable"] --> Partitioner["Partitioner Creation"]
        Partitioner --> RunPartitioner["Run Partitioner"]
        RunPartitioner --> DiscoverFunctions["Discover Functions"]
        RunPartitioner --> DiscoverBlocks["Discover Basic Blocks"]
        RunPartitioner --> IdentifySpecialCases["Identify Special Cases"]
        DiscoverFunctions & DiscoverBlocks & IdentifySpecialCases --> CFG["Control Flow Graph"]
        CFG --> Functions["Function Descriptors"]
        CFG --> BBs["Basic Block Descriptors"]
    end
```

Sources: [libpharos/partitioner.cpp:27-50](), [libpharos/partitioner.cpp:106-144]()

## Partitioning Architecture

Pharos implements a custom partitioning engine (`CERTEngine`) that extends the ROSE Partitioner2 engine (`P2Engine`). This engine enhances the standard ROSE partitioning process with additional heuristics and special case handling to improve accuracy in complex binaries.

```mermaid
classDiagram
    class P2Engine {
        +createTunedPartitioner()
        +runPartitioner()
        +runPartitionerRecursive()
    }
    
    class CERTEngine {
        -MatchJmpToPrologue jump_to_prologue_matcher
        -RefuseOverlappingCode overlapping_code_detector
        -AddressSet not_pad_gaps
        -AddressSet not_thunk_gaps
        -AddressSet not_code_gaps
        +createTunedPartitioner()
        +runPartitioner()
        +runPartitionerRecursive()
        -consume_thunks()
        -consume_padding()
        -create_arbitrary_code()
        -try_making_thunk()
        -try_making_padding_block()
    }
    
    class SupersetEngine {
        +runPartitioner()
    }
    
    P2Engine <|-- CERTEngine
    P2Engine <|-- SupersetEngine
    
    class Monitor {
        +ResourceLimit partitioner_limit
        +operator()(AttachedBasicBlock)
        +operator()(DetachedBasicBlock)
    }
    
    class RefuseZeroCode {
        +operator()
        +check_zeros()
    }
    
    class RefuseOverlappingCode {
        +operator()
        +set_refusing()
        +get_refusing()
    }
    
    class MatchJmpToPrologue {
        +operator()
        +make_functions()
    }
    
    CERTEngine --> Monitor
    CERTEngine --> RefuseZeroCode
    CERTEngine --> RefuseOverlappingCode
    CERTEngine --> MatchJmpToPrologue
```

Sources: [libpharos/partitioner.hpp:152-201](), [libpharos/partitioner.cpp:1145-1216]()

## Partitioning Process

The partitioning process begins with creating a tuned partitioner and then running it on the binary executable. This process involves multiple phases and includes special handling for various edge cases.

### 1. Creating the Partitioner

The partitioner is created with configured options that affect how the binary is analyzed:

```mermaid
flowchart TD
    VM["Program Options"] --> CreatePartitioner["create_partitioner()"]
    Engine["P2Engine"] --> CreatePartitioner
    Specimens["Binary Specimens"] --> CreatePartitioner
    
    CreatePartitioner --> SetOptions["Configure Engine Settings"]
    SetOptions --> LoadSpecimen["Load Specimen"]
    LoadSpecimen --> GetInterp["Get Interpretation"]
    GetInterp --> CreateTunedPartitioner["Create Tuned Partitioner"]
    CreateTunedPartitioner --> AttachCallbacks["Attach Callbacks"]
    AttachCallbacks --> CheckArch["Check Architecture"]
    CheckArch --> RunEngine["Run Partitioner Engine"]
    RunEngine --> Partitioner["Return Partitioner"]
```

Sources: [libpharos/partitioner.cpp:110-144](), [libpharos/partitioner.cpp:283-444]()

### 2. Running the Partitioner

The `runPartitioner` and `runPartitionerRecursive` methods manage the main partitioning process:

1. First, the standard ROSE partitioning is performed
2. Then, Pharos-specific enhancements are applied:
   - Detecting and handling jumps to function prologues
   - Consuming thunks (jumps to function entry points)
   - Identifying padding blocks
   - Creating code in "gaps" between known functions

Sources: [libpharos/partitioner.cpp:1106-1143](), [libpharos/partitioner.cpp:1146-1216]()

## Key Components and Callbacks

The partitioning system uses several key components to improve function and basic block identification.

### Callback Mechanisms

Pharos implements several callback classes that are registered with the partitioner to handle specific situations:

| Callback Class | Purpose |
|----------------|---------|
| `RefuseZeroCode` | Prevents creating code from sequences of zero bytes |
| `RefuseOverlappingCode` | Prevents creating overlapping instructions |
| `MatchJmpToPrologue` | Identifies jumps to function prologues |
| `MatchThunkPrologue` | Identifies thunk functions |
| `Monitor` | Monitors resource usage and enforces limits |

Sources: [libpharos/partitioner.hpp:29-75](), [libpharos/partitioner.hpp:85-115](), [libpharos/partitioner.hpp:118-139]()

### Block Detection and Creation

The `CERTEngine` extends the standard ROSE partitioning with special handling for:

1. **Thunks** - Jump instructions that transfer control to a function entry point
2. **Padding** - Sequences of bytes (typically 0xCC or 0x90) used for alignment
3. **Arbitrary Code** - Code found in gaps between known functions

Sources: [libpharos/partitioner.cpp:446-670](), [libpharos/partitioner.cpp:892-1103]()

## Special Case Handling

The binary partitioning system implements numerous strategies to handle challenging cases in binary analysis.

### Handling Thunks

Thunks are one-instruction functions consisting of a jump that transfers control to another function. Proper thunk handling is critical for correct function boundary identification.

```mermaid
flowchart TD
    subgraph "Thunk Handling Process"
        Start["Find Gaps"] --> CheckThunk["try_making_thunk()"]
        CheckThunk -->|"Is Jump Instruction"| CreateThunkFunc["Create Thunk Function"]
        CreateThunkFunc --> CreateTargetFunc["Create Target Function"]
        CheckThunk -->|"Not a Jump"| Skip["Skip (Not a Thunk)"]
    end
```

Sources: [libpharos/partitioner.cpp:595-631](), [libpharos/partitioner.cpp:637-670]()

### Handling Padding

Padding blocks are sequences of special bytes (typically 0xCC [INT3] or 0x90 [NOP]) used for alignment or placeholders. Pharos detects these patterns and creates data blocks for them.

```mermaid
flowchart TD
    subgraph "Padding Detection"
        Gap["Find Executable Gap"] --> CheckPad["try_making_padding_block()"]
        CheckPad -->|"Found Padding Byte"| FindMore["Find Extent of Padding"]
        FindMore --> CreateBlock["Create Data Block"]
        CheckPad -->|"Not Padding"| MarkNotPad["Mark as Not Padding"]
    end
```

Sources: [libpharos/partitioner.cpp:456-539](), [libpharos/partitioner.cpp:545-592]()

### Handling Zero Code

The `RefuseZeroCode` callback prevents creating code from sequences of zero bytes, which often decode to suspicious instructions like `add byte ds:[eax], al` (two zero bytes in x86). This helps avoid creating invalid functions.

Sources: [libpharos/partitioner.cpp:1302-1344]()

### Speculative Code Creation

For gaps between known code regions, Pharos can speculatively create code and determine if it's valid based on various heuristics:

```mermaid
flowchart TD
    subgraph "Speculative Code Creation"
        Gap["Executable Gap"] --> TryMakingBlock["Create Speculative Basic Block"]
        TryMakingBlock -->|"Valid"| Analyze["Analyze Block Validity"]
        Analyze -->|"Valid Code"| Attach["Attach Block to Function"]
        Analyze -->|"Invalid"| MakeData["Create Data Block Instead"]
    end
```

Sources: [libpharos/partitioner.cpp:738-890](), [libpharos/partitioner.cpp:892-1103]()

## Resource Management

The partitioning process can be resource-intensive, especially for large binaries. The `Monitor` class implements resource limits for memory usage and execution time, throwing exceptions when limits are exceeded.

Sources: [libpharos/partitioner.cpp:1663-1699]()

## Integration with Pharos

The binary partitioning system is used by the DescriptorSet to create function and basic block descriptors, which are then used by higher-level analyses.

```mermaid
flowchart TD
    subgraph "Integration with Pharos Analysis"
        Binary["Binary Executable"] --> Partitioner["Binary Partitioner"]
        Partitioner --> CFG["Control Flow Graph"]
        CFG --> DescriptorSet["DescriptorSet"]
        DescriptorSet --> FuncDesc["Function Descriptors"]
        DescriptorSet --> BBDesc["Basic Block Descriptors"]
        FuncDesc --> OOAnalyzer["OOAnalyzer"]
        FuncDesc --> APIAnalyzer["APIAnalyzer"]
        FuncDesc --> CallAnalyzer["CallAnalyzer"]
        FuncDesc --> PathAnalyzer["PathAnalyzer"]
    end
```

Sources: [libpharos/partitioner.cpp:27-50](), [libpharos/options.cpp:724-762]()

## Summary

The binary partitioning system in Pharos provides the foundation for all subsequent analysis by dividing executable binaries into analyzable components. It extends the ROSE Partitioner2 with custom logic to handle challenging real-world cases, improving the accuracy of function boundary identification and control flow analysis in complex binaries.

---

# Page: Object-Oriented Analysis

# Object-Oriented Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpharos/bua.hpp](libpharos/bua.hpp)
- [libpharos/memory.cpp](libpharos/memory.cpp)
- [libpharos/ooanalyzer.cpp](libpharos/ooanalyzer.cpp)
- [libpharos/oosolver.cpp](libpharos/oosolver.cpp)
- [libpharos/usage.cpp](libpharos/usage.cpp)
- [libpharos/vcall.cpp](libpharos/vcall.cpp)
- [share/prolog/oorules/facts.pl](share/prolog/oorules/facts.pl)
- [tools/ooanalyzer/ooanalyzer.cpp](tools/ooanalyzer/ooanalyzer.cpp)

</details>



## Purpose and Scope

The Object-Oriented Analysis system in Pharos is responsible for recovering object-oriented programming constructs from compiled binaries. It analyzes executables to identify C++ classes, methods, inheritance relationships, and virtual function tables without source code access. This component powers several Pharos capabilities, most notably the OOAnalyzer tool which produces detailed class hierarchies that can be visualized in disassemblers like IDA Pro and Ghidra.

This document focuses specifically on the internal architecture and workflow of the Object-Oriented Analysis system. For information about using the OOAnalyzer tool, see [OOAnalyzer Tool](#4.1). For information about the Prolog rules engine that supports OO Analysis, see [Prolog Rules Engine](#4.2).

## System Architecture 

The Object-Oriented Analysis system works through a phased approach that combines static program analysis with logic-based inference to reconstruct C++ class information from binaries. 

```mermaid
graph TD
    Binary["Binary Executable"] --> OOA["OOAnalyzer"]
    
    subgraph "Static Analysis Phase"
        OOA --> Methods["Method Analysis"]
        OOA --> VFTables["VFTable Analysis"]
        OOA --> ObjectUses["Object Usage Analysis"]
        OOA --> VirtualCalls["Virtual Call Analysis"]
    end
    
    Methods & VFTables & ObjectUses & VirtualCalls --> Facts["Generated Prolog Facts"]
    
    subgraph "Inference Phase"
        Facts --> OOS["OOSolver"]
        OOS --> PrologRules["Prolog Rules Engine"]
        PrologRules --> ClassReconstruction["Class Hierarchy Reconstruction"]
    end
    
    ClassReconstruction --> JSON["JSON Output"]
    JSON --> IDA["IDA Pro Plugin"]
    JSON --> Ghidra["Ghidra/Kaiju Plugin"]
```

Sources: [libpharos/ooanalyzer.cpp](), [libpharos/oosolver.cpp](), [tools/ooanalyzer/ooanalyzer.cpp]()

## Key Components

### OOAnalyzer

The `OOAnalyzer` class is the primary engine of the static analysis phase. It inherits from `BottomUpAnalyzer` which provides the infrastructure for analyzing functions in bottom-up order (from callees to callers). During analysis, `OOAnalyzer` processes each function to identify:

1. Methods following object-oriented calling conventions
2. Virtual function tables and their installations
3. Object usages within functions
4. Virtual function calls

```mermaid
classDiagram
    class BottomUpAnalyzer {
        +DescriptorSet ds
        +analyze()
        #visit()
        #start()
        #finish()
    }
    
    class OOAnalyzer {
        +methods: Map~address, ThisCallMethod~
        +vcalls: Map~address, VFCallInfo~
        +object_uses: Map~address, ObjectUse~
        +vftables: Map~address, VFTable~
        +vbtables: Map~address, VBTable~
        +identify_method()
        +find_vtable_installations()
        +analyze_possible_vtable()
        +find_heap_allocs()
    }
    
    BottomUpAnalyzer <|-- OOAnalyzer
```

Sources: [libpharos/ooanalyzer.cpp:19-29](), [libpharos/ooanalyzer.cpp:211-306](), [libpharos/bua.hpp:14-58]()

### OOSolver

The `OOSolver` class bridges the static analysis results from `OOAnalyzer` with the Prolog inference engine. It:

1. Takes the analysis artifacts from `OOAnalyzer`
2. Converts them to Prolog facts
3. Invokes the Prolog rules engine to perform inference
4. Imports the resulting class information back into C++ objects
5. Generates the final JSON output

```mermaid
classDiagram
    class OOSolver {
        -session: Session
        -facts_filename: string
        -results_filename: string
        -json_path: string
        +analyze(OOAnalyzer&)
        +add_facts(OOAnalyzer&)
        +import_results()
        +dump_facts()
        +dump_results()
    }
    
    class Session {
        +add_fact()
        +query()
        +command()
        +consult()
    }
    
    OOSolver --> Session
```

Sources: [libpharos/oosolver.cpp:62-175](), [libpharos/oosolver.cpp:194-248]()

### Method and Object Detection

A central challenge in OO Analysis is identifying object-oriented methods within the binary. The system uses several heuristics:

1. **Calling Convention Detection**: Methods using the "thiscall" convention where `this` is passed in ECX (on x86)
2. **Constructor/Destructor Identification**: Based on method ordering and memory access patterns
3. **New/Delete Method Recognition**: Using known signatures and patterns
4. **Virtual Function Detection**: By analyzing call patterns through vtables

```mermaid
graph TD
    Function["Function Descriptor"] --> CC["Calling Convention Analysis"]
    CC --> ThisCall{"Is ThisCall?"}
    ThisCall -->|Yes| MethodCreation["Create ThisCallMethod"]
    
    MethodCreation --> CtorCheck["Check Constructor Properties"]
    MethodCreation --> DtorCheck["Check Destructor Properties"] 
    MethodCreation --> MemberAccess["Analyze Member Access"]
    MethodCreation --> VTableWrites["Find VTable Installations"]
    
    ThisCall -->|No| RegularFunc["Regular Function"]
```

Sources: [libpharos/ooanalyzer.cpp:33-201](), [libpharos/usage.cpp:276-714]()

### Virtual Table Analysis

Virtual table detection and analysis is critical for recovering class inheritance hierarchies. The system:

1. Identifies potential virtual tables in memory
2. Analyzes instructions that install virtual table pointers into objects
3. Differentiates between virtual function tables (VFTables) and virtual base tables (VBTables)
4. Maps the relationship between objects, vtables, and virtual functions

```mermaid
graph TD
    Memory["Memory Image"] --> TableCandidates["Find Table Candidates"]
    TableCandidates --> VFT["VFTable Analysis"]
    TableCandidates --> VBT["VBTable Analysis"]
    
    Function["Function Analysis"] --> VTI["VTable Installation Instructions"]
    VTI --> ObjPtr["Object Pointer"]
    VTI --> Offset["Installation Offset"]
    VTI --> TableAddr["Table Address"]
    
    ObjPtr & Offset & TableAddr --> ClassStructure["Class Structure Evidence"]
```

Sources: [libpharos/ooanalyzer.cpp:490-660]()

## Analysis Workflow

The Object-Oriented Analysis process follows these major stages:

### 1. Function-Level Analysis

During this phase, `OOAnalyzer` processes each function to:

1. Identify methods that follow object-oriented calling conventions
2. Find memory accesses that represent object member access
3. Detect virtual table installations
4. Identify virtual function calls

This analysis is performed in the `visit()` method of `OOAnalyzer` which is called for each function in bottom-up order.

Sources: [libpharos/ooanalyzer.cpp:211-306]()

### 2. Object Usage Analysis

After function-level analysis, the system correlates object usages across the program to:

1. Identify object allocation sites (stack, heap, global)
2. Determine object lifetimes
3. Identify constructors and destructors based on method call patterns

This analysis helps establish the relationship between different methods operating on the same object.

Sources: [libpharos/ooanalyzer.cpp:376-487](), [libpharos/usage.cpp:276-714]()

### 3. Fact Generation

The `OOSolver` converts all the analysis results into Prolog facts, including:

1. Method information (this-call methods, constructor/destructor candidates)
2. Virtual table data (tables, entries, installation sites)
3. Object usage patterns
4. Virtual call information
5. RTTI data (if present and not ignored)

These facts serve as the input to the Prolog inference engine.

```mermaid
graph LR
    subgraph "C++ Fact Extraction"
        Methods["Method Facts"]
        VTables["VTable Facts"]
        Objects["Object Usage Facts"]
        Calls["Call Facts"]
        RTTI["RTTI Facts"]
    end
    
    subgraph "Prolog Knowledge Base"
        Methods --> PrologFacts["Prolog Facts Database"]
        VTables --> PrologFacts
        Objects --> PrologFacts
        Calls --> PrologFacts
        RTTI --> PrologFacts
    end
```

Sources: [libpharos/oosolver.cpp:252-811](), [share/prolog/oorules/facts.pl:14-254]()

### 4. Prolog Reasoning

The Prolog rules engine uses the facts to:

1. Determine class boundaries
2. Establish inheritance relationships
3. Assign methods to classes
4. Resolve virtual function calls
5. Identify class members and their offsets

The rules use a combination of forward reasoning with backtracking when necessary (for "guessing" when information is incomplete).

Sources: [libpharos/oosolver.cpp:220-248]()

### 5. Result Import and Output

Finally, the results from Prolog are imported back into C++ objects representing:

1. Class definitions with inheritance relationships
2. Class methods with proper assignments
3. Class member variables with types and offsets
4. Virtual function tables with correct method mappings

These results can be output as JSON for visualization in IDA Pro or Ghidra.

Sources: [libpharos/oosolver.cpp:220-248](), [tools/ooanalyzer/ooanalyzer.cpp:82-127]()

## Virtual Function Call Detection

One of the most complex aspects of OO Analysis is identifying virtual function calls. The system uses a sophisticated pattern-matching approach:

```mermaid
graph TD
    Call["Call Instruction"] -->|"Step 1"| FindVFuncAA["Find VFunc Abstract Access"]
    FindVFuncAA -->|"Step 2"| FindVTableInsn["Find VTable Instructions"]
    FindVTableInsn -->|"Step 3"| FindVTableAccess["Find VTable Memory Access"]
    FindVTableAccess -->|"Step 4"| ExtractVTableOffset["Extract VTable Offset"]
    ExtractVTableOffset -->|"Step 5"| FindObjAccess["Find Object Abstract Access"]
    FindObjAccess -->|"Step 6"| FindObjInsn["Find Object Instruction"]
    FindObjInsn -->|"Step 7"| FindObjMemAccess["Find Object Memory Access"]
    FindObjMemAccess -->|"Step 8"| ExtractObjInfo["Extract Object Pointer & Offset"]
    
    ExtractObjInfo --> VCallInfo["Virtual Call Information"]
```

This process follows the chain of dependencies in the program dependence graph (PDG) to identify the pattern of a virtual function call, which typically involves:

1. Loading a vtable pointer from an object
2. Loading a function pointer from the vtable
3. Calling the function pointer

Sources: [libpharos/vcall.cpp:10-337]()

## Prolog Facts and Inference

The OO Analysis system uses Prolog for advanced reasoning about class relationships. The main categories of facts include:

| Fact Type | Description | Example Usage |
|-----------|-------------|---------------|
| Method Facts | Information about methods, their properties, and calling conventions | Identifying constructors and destructors |
| VTable Facts | Virtual tables, their entries, and installation points | Establishing class inheritance |
| Object Usage | How objects are allocated and used | Determining object lifetime |
| Member Access | Object member accesses in methods | Identifying class members |
| Virtual Calls | Calls through virtual function tables | Resolving polymorphic behavior |

These facts enable the Prolog engine to perform reasoning such as:

1. If method M writes vtable V at offset 0 and has no calls before it, M is likely a constructor for the class with vtable V
2. If methods M1 and M2 operate on the same object but at different offsets, they likely belong to different classes in an inheritance relationship

Sources: [share/prolog/oorules/facts.pl:14-254](), [libpharos/oosolver.cpp:252-811]()

## RTTI Analysis

When Run-Time Type Information (RTTI) is present in the binary, the system can extract detailed class information including:

1. Complete class names
2. Inheritance relationships
3. Member offset information

RTTI provides highly reliable class information but is only present if the binary was compiled with RTTI support enabled.

```mermaid
graph TD
    VFTable["VFTable"] -->|Points to| RTTI["RTTI CompleteObjectLocator"]
    RTTI -->|Contains| TypeDesc["Type Descriptor"]
    RTTI -->|Contains| CHD["Class Hierarchy Descriptor"]
    
    TypeDesc -->|Provides| ClassName["Class Name"]
    CHD -->|Contains list of| BaseClasses["Base Class Descriptors"]
    BaseClasses -->|Contain| BaseOffset["Base Class Offset"]
    BaseClasses -->|Contain| BaseTypeDesc["Base Type Descriptor"]
```

Sources: [libpharos/oosolver.cpp:383-483]()

## Limitations and Edge Cases

The Object-Oriented Analysis system has some known limitations:

1. **Multiple Inheritance Complexity**: Complex multiple inheritance with virtual bases can be challenging to reconstruct fully
2. **Optimized Code**: Highly optimized code may eliminate or inline important class operations
3. **Template Instantiations**: Multiple instantiations of templates can be difficult to differentiate
4. **Custom Memory Management**: Non-standard allocation patterns may not be detected correctly

When the system encounters ambiguous or incomplete information, it can use "guessing" mode to make informed hypotheses about class structure, which can be disabled when higher precision is required.

Sources: [libpharos/oosolver.cpp:132-135](), [tools/ooanalyzer/ooanalyzer.cpp:36-37]()

## Integration with Pharos

The OO Analysis system integrates with the broader Pharos framework by:

1. Using the Program Descriptor System for function and call information
2. Leveraging Symbolic Execution for tracking object pointers
3. Utilizing the PDG for determining data dependencies
4. Providing results that can be visualized through plugins

```mermaid
graph TD
    DS["DescriptorSet"] -->|Provides| Functions["Function Descriptors"]
    DS -->|Provides| Calls["Call Descriptors"]
    DS -->|Provides| Memory["Memory Map"]
    
    Functions & Calls & Memory --> OOA["OOAnalyzer"]
    OOA --> OOS["OOSolver"]
    OOS -->|JSON| Visualization["Visualization Plugins"]
```

Sources: [tools/ooanalyzer/ooanalyzer.cpp:98-110](), [libpharos/ooanalyzer.cpp:25-32]()

## Performance Considerations

OO Analysis can be computationally intensive, especially for large binaries. The system employs several strategies to improve performance:

1. The analysis is performed in a bottom-up fashion to minimize redundant analysis
2. Memory usage is controlled by freeing Program Dependence Graphs (PDGs) after analysis
3. Multi-threading options allow parallel processing of functions
4. The Prolog reasoning can be configured with different memory limits for large analyses

These optimizations allow the system to handle real-world binaries with thousands of functions efficiently.

Sources: [libpharos/ooanalyzer.cpp:302-303](), [libpharos/oosolver.cpp:152-159]()

---

# Page: OOAnalyzer Tool

# OOAnalyzer Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpharos/bua.hpp](libpharos/bua.hpp)
- [libpharos/memory.cpp](libpharos/memory.cpp)
- [libpharos/ooanalyzer.cpp](libpharos/ooanalyzer.cpp)
- [libpharos/oosolver.cpp](libpharos/oosolver.cpp)
- [libpharos/usage.cpp](libpharos/usage.cpp)
- [libpharos/vcall.cpp](libpharos/vcall.cpp)
- [share/prolog/oorules/facts.pl](share/prolog/oorules/facts.pl)
- [tools/ooanalyzer/ooanalyzer.cpp](tools/ooanalyzer/ooanalyzer.cpp)
- [tools/ooanalyzer/tests/ooex_vs2010/Lite/oo.json](tools/ooanalyzer/tests/ooex_vs2010/Lite/oo.json)
- [tools/ooanalyzer/tests/ooex_vs2010/Lite/oo.results](tools/ooanalyzer/tests/ooex_vs2010/Lite/oo.results)
- [tools/ooanalyzer/tests/ooex_vs2010/Lite/ooex7.json](tools/ooanalyzer/tests/ooex_vs2010/Lite/ooex7.json)
- [tools/ooanalyzer/tests/ooex_vs2010/Lite/ooex7.results](tools/ooanalyzer/tests/ooex_vs2010/Lite/ooex7.results)
- [tools/ooanalyzer/tests/ooex_vs2010/Lite/poly.json](tools/ooanalyzer/tests/ooex_vs2010/Lite/poly.json)
- [tools/ooanalyzer/tests/ooex_vs2010/Lite/poly.results](tools/ooanalyzer/tests/ooex_vs2010/Lite/poly.results)

</details>



The OOAnalyzer is a specialized tool within the Pharos framework that recovers object-oriented programming constructs from compiled binaries. It uses advanced static analysis techniques to identify classes, methods, inheritance relationships, virtual function tables, and object usage patterns. The tool is particularly valuable for reverse engineering C++ programs where symbolic information has been stripped.

For information about the theoretical object-oriented analysis approach and the Prolog rules engine that powers this tool, see [Prolog Rules Engine](#4.2).

## Architecture Overview

OOAnalyzer integrates with the Pharos framework by extending the `BottomUpAnalyzer` class and leveraging the core analysis capabilities provided by libpharos.

```mermaid
flowchart TD
    subgraph "Pharos Framework"
        ROSE["ROSE Compiler\nInfrastructure"]
        libpharos["libpharos Core Library"]
        OOA["OOAnalyzer"]
        OOS["OOSolver"]
        
        ROSE --> libpharos
        libpharos --> OOA
        OOA --> OOS
    end
    
    input["Binary Executable"] --> OOA
    OOS --> json["JSON Output"]
    json --> plugins["IDA Pro/Ghidra Plugins"]
    
    subgraph "OO Analysis Pipeline"
        direction LR
        methAnalysis["Method Analysis"]
        vftAnalysis["VFTable Analysis"]
        objAnalysis["Object Usage Analysis"]
        vcallAnalysis["Virtual Call Analysis"]
        prologReason["Prolog Reasoning"]
        
        methAnalysis --> prologReason
        vftAnalysis --> prologReason
        objAnalysis --> prologReason
        vcallAnalysis --> prologReason
    end
    
    OOA --> OO["OO Analysis Pipeline"]
```

Sources: [libpharos/ooanalyzer.cpp:1-32](), [tools/ooanalyzer/ooanalyzer.cpp:1-16](), [libpharos/oosolver.cpp:1-16]()

## Analysis Workflow

The OOAnalyzer workflow consists of several phases, executed in a bottom-up manner to build a comprehensive understanding of the binary's object-oriented structure.

```mermaid
sequenceDiagram
    participant Binary as "Binary Executable"
    participant OOA as "OOAnalyzer"
    participant Methods as "Method Analyzer"
    participant VFTables as "VFTable Analyzer"
    participant ObjUse as "Object Usage Analyzer" 
    participant VCalls as "Virtual Call Analyzer"
    participant OOSolver as "OOSolver (Prolog)"
    participant Output as "JSON Output"
    
    Binary->>OOA: Input
    OOA->>Methods: Identify C++ methods
    Note over Methods: Constructors, Destructors, new(), delete()
    
    OOA->>VFTables: Find virtual function tables
    Note over VFTables: VTable installations, RTTI data
    
    OOA->>ObjUse: Analyze object usage
    Note over ObjUse: Track this pointers, allocation patterns
    
    OOA->>VCalls: Analyze virtual calls
    Note over VCalls: Identify virtual function calls
    
    Methods-->>OOSolver: Method facts
    VFTables-->>OOSolver: VFTable facts
    ObjUse-->>OOSolver: Object usage facts
    VCalls-->>OOSolver: Virtual call facts
    
    OOSolver->>OOSolver: Prolog reasoning
    Note over OOSolver: Apply OO rules, resolve classes
    
    OOSolver->>OOA: Return recovered classes
    OOA->>Output: Generate JSON
```

Sources: [libpharos/ooanalyzer.cpp:308-369](), [libpharos/oosolver.cpp:193-248]()

## Key Components

### OOAnalyzer Class

The `OOAnalyzer` class orchestrates the entire analysis process. It extends the `BottomUpAnalyzer` class which provides capabilities for analyzing functions in a bottom-up manner.

Key components and responsibilities:

| Component | Description |
|-----------|-------------|
| `visit()` | Processes each function, identifying methods, vtables, and object usages |
| `find_vtable_installations()` | Identifies where virtual function tables are installed |
| `analyze_possible_vtable()` | Validates and analyzes potential virtual tables |
| `find_heap_allocs()` | Identifies heap allocations through new() operators |
| `identify_method()` | Classifies methods based on behavior and characteristics |

Sources: [libpharos/ooanalyzer.cpp:25-45](), [libpharos/ooanalyzer.cpp:211-306]()

### OOSolver

The `OOSolver` class interfaces with the Prolog reasoning engine to infer object-oriented structures from the facts gathered during analysis.

```mermaid
flowchart TD
    OOA["OOAnalyzer"] --> OOS["OOSolver"]
    
    subgraph "OOSolver Components"
        Facts["Prolog Facts"]
        Rules["Prolog Rules"]
        Analysis["Prolog Analysis"]
        Results["Analysis Results"]
        
        Facts --> Analysis
        Rules --> Analysis
        Analysis --> Results
    end
    
    OOS --> |"add_facts()"| Facts
    OOS --> |"analyze()"| Analysis
    Results --> |"get_classes()"| OOA
    
    subgraph "Fact Categories"
        direction LR
        MethodFacts["Method Facts"]
        VFTableFacts["VFTable Facts"]
        UsageFacts["Usage Facts"]
        CallFacts["Call Facts"]
        
        MethodFacts --> Facts
        VFTableFacts --> Facts
        UsageFacts --> Facts
        CallFacts --> Facts
    end
```

Sources: [libpharos/oosolver.cpp:62-175](), [libpharos/oosolver.cpp:193-248]()

### Virtual Function Analysis

OOAnalyzer has sophisticated mechanisms for detecting and analyzing virtual function calls and virtual function tables.

```mermaid
flowchart TD
    subgraph "Virtual Function Analysis"
        FindVFT["Find VFTables"]
        AnalyzeVFT["Analyze VFTable Structure"]
        FindVCalls["Identify Virtual Calls"]
        ResolveVCalls["Resolve Virtual Call Targets"]
        
        FindVFT --> AnalyzeVFT
        FindVCalls --> ResolveVCalls
        AnalyzeVFT --> ResolveVCalls
    end
    
    subgraph "VFTable Components"
        VFT["VirtualFunctionTable"]
        VBT["VirtualBaseTable"]
        RTTI["RTTI Information"]
        
        VFT --> RTTI
    end
    
    subgraph "Virtual Call Components"
        VCall["VirtualFunctionCallAnalyzer"]
        VCallInfo["VirtualFunctionCallInformation"]
        
        VCall --> VCallInfo
    end
```

Sources: [libpharos/ooanalyzer.cpp:493-528](), [libpharos/vcall.cpp:10-65]()

## Command Line Usage

The OOAnalyzer tool can be invoked from the command line with various options to control the analysis process and output.

```
OOAnalyzer [options] <binary>
```

Key command line options:

| Option | Description |
|--------|-------------|
| `--json <file>` | Specify the JSON output file for use with IDA/Ghidra plugins |
| `--new-method <addr>` | Specify a function address that is a new() method |
| `--delete-method <addr>` | Specify a function address that is a delete() method |
| `--purecall <addr>` | Specify a function address that is a purecall stub |
| `--no-guessing` | Disable hypothetical reasoning (for experiments only) |
| `--ignore-rtti` | Ignore RTTI metadata if present |
| `--prolog-facts <file>` | Output the Prolog facts to a file |
| `--prolog-results <file>` | Output the Prolog reasoning results to a file |
| `--prolog-loglevel <1-7>` | Set the Prolog logging verbosity level |

Sources: [tools/ooanalyzer/ooanalyzer.cpp:19-51]()

## Analysis Process in Detail

### Method Identification

OOAnalyzer identifies different types of methods based on their behavior and characteristics:

- **Constructors**: Methods that initialize object state, typically without calling other methods first
- **Destructors**: Methods that clean up object state, typically without calls after them
- **Virtual Methods**: Methods called through virtual function tables
- **new()/delete() Methods**: Memory allocation and deallocation methods

The process involves:
1. Analyzing memory access patterns
2. Detecting this-pointer usage
3. Identifying calling conventions
4. Recognizing initialization and cleanup patterns

Sources: [libpharos/ooanalyzer.cpp:34-170]()

### VFTable Analysis

Virtual function tables (VFTables) are key structures in C++ programs for implementing polymorphism. OOAnalyzer:

1. Finds potential VFTables in the binary
2. Validates them based on structure and usage
3. Identifies entries (virtual function pointers)
4. Analyzes relationships between tables
5. Processes RTTI data when available

```mermaid
flowchart TD
    FindVFTables["Find potential VFTables"] --> ValidateVFTables["Validate VFTable structure"]
    ValidateVFTables --> AnalyzeEntries["Analyze VFTable entries"]
    AnalyzeEntries --> ProcessRTTI["Process RTTI information"]
    ProcessRTTI --> RelateVFTables["Relate VFTables to classes"]
    
    subgraph "VFTable Structure"
        VFTPtr["VFTable Pointer"] --> VFTEntries["Function Pointers"]
        VFTPtr --> RTTIPtr["RTTI Pointer (optional)"]
        RTTIPtr --> TypeDescriptor["Type Descriptor"]
        RTTIPtr --> ClassHierarchy["Class Hierarchy Descriptor"]
    end
```

Sources: [libpharos/ooanalyzer.cpp:493-660](), [libpharos/oosolver.cpp:306-480]()

### Object Usage Analysis

OOAnalyzer tracks how object instances are used throughout the program:

1. Tracks this-pointers through analysis
2. Identifies object allocation sites (stack, heap, global)
3. Monitors member variable access
4. Tracks object parameter passing
5. Follows object lifetime (construction to destruction)

Sources: [libpharos/ooanalyzer.cpp:376-455](), [libpharos/usage.cpp:73-162]()

### Prolog Reasoning

The collected facts are processed by a Prolog-based reasoning engine that:

1. Processes facts about methods, VFTables, object usage, and calls
2. Applies object-oriented rules and patterns
3. Performs deductive reasoning to identify classes and relationships
4. Makes educated guesses when definitive conclusions aren't possible
5. Produces a consistent class model

```mermaid
flowchart TD
    subgraph "Prolog Reasoning Process"
        Facts["Gather Facts"] --> AddFacts["Add Facts to Prolog Engine"]
        AddFacts --> ApplyRules["Apply OO Rules"]
        ApplyRules --> ForwardReason["Forward Reasoning"]
        
        ForwardReason --> Certain{"Certain\nconclusion?"}
        Certain -->|"Yes"| Record["Record Conclusion"]
        Certain -->|"No"| Guess["Make Educated Guess"]
        
        Guess --> Test{"Valid?"}
        Test -->|"Yes"| Record
        Test -->|"No"| Backtrack["Backtrack"]
        Backtrack --> Guess
        
        Record --> BuildModel["Build Class Model"]
    end
```

Sources: [libpharos/oosolver.cpp:193-248](), [share/prolog/oorules/facts.pl:1-20]()

## Output Format

OOAnalyzer produces a JSON file that describes the recovered object-oriented structures. The output includes:

- Class definitions with demangled names when available
- Class members with offsets and sizes
- Methods (constructors, destructors, virtual, regular)
- Virtual function tables with entries
- Inheritance relationships
- Method usages and evidence

This JSON output can be loaded into IDA Pro or Ghidra using specialized plugins to visualize and navigate the recovered class structures.

Example JSON snippet:
```json
{
  "structures": {
    ".?AVClassName@@": {
      "demangled_name": "ClassName",
      "members": {
        "0x0": {
          "offset": "0x0",
          "size": 4,
          "type": "vftptr"
        }
      },
      "methods": {
        "0x401000": {
          "type": "ctor",
          "name": "ctor_0x401000"
        }
      },
      "vftables": {
        "0x410000": {
          "entries": {
            "0": {
              "ea": "0x401100",
              "type": "meth"
            }
          }
        }
      }
    }
  }
}
```

Sources: [tools/ooanalyzer/tests/ooex_vs2010/Lite/oo.json:1-50](), [tools/ooanalyzer/ooanalyzer.cpp:110-127]()

## Integration with IDA Pro and Ghidra

OOAnalyzer's JSON output can be imported into popular reverse engineering tools:

1. **IDA Pro Plugin**: Visualizes the recovered classes directly in IDA Pro
2. **Ghidra Plugin (Kaiju)**: Imports OOAnalyzer results into Ghidra

These plugins allow reverse engineers to:
- Navigate class hierarchies
- See class members and methods
- Understand virtual function dispatch
- Rename variables and functions based on recovered information

For more information about these plugins, see [IDA Pro Plugin](#4.3) and [Ghidra Plugin](#4.4).

Sources: [libpharos/ooanalyzer.cpp:365-367]()

## Limitations and Challenges

While OOAnalyzer is a powerful tool, it has some inherent limitations:

- Complex inheritance hierarchies can be difficult to recover completely
- Compiler optimizations may obscure object-oriented patterns
- Heavily obfuscated code can defeat analysis
- Templates and STL containers add complexity
- Inline functions may not be recognized as methods
- Non-standard object implementations might not be detected

The tool applies heuristics and makes educated guesses in ambiguous cases, which might occasionally lead to incorrect classifications or missed structures.

Sources: [libpharos/ooanalyzer.cpp:203-210]()

## Internal Data Structures

OOAnalyzer maintains several important data structures during analysis:

| Structure | Description |
|-----------|-------------|
| `methods` | Map of methods identified as this-call methods |
| `vcalls` | Map of virtual function calls and their possible targets |
| `vftables` | Map of identified virtual function tables |
| `vbtables` | Map of identified virtual base tables |
| `object_uses` | Map tracking how objects are used in functions |
| `call_addrs` | Map of special function types (new, delete, purecall) |

These structures are populated during the analysis phase and then used by the OOSolver to infer the complete class model.

Sources: [libpharos/ooanalyzer.cpp:16-32]()

---

# Page: Prolog Rules Engine

# Prolog Rules Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/GetPrologDependencies.cmake](cmake/GetPrologDependencies.cmake)
- [libpharos/bua.hpp](libpharos/bua.hpp)
- [libpharos/memory.cpp](libpharos/memory.cpp)
- [libpharos/oosolver.cpp](libpharos/oosolver.cpp)
- [share/prolog/oorules/class.pl](share/prolog/oorules/class.pl)
- [share/prolog/oorules/complete.pl](share/prolog/oorules/complete.pl)
- [share/prolog/oorules/facts.pl](share/prolog/oorules/facts.pl)
- [share/prolog/oorules/final.pl](share/prolog/oorules/final.pl)
- [share/prolog/oorules/logging.pl](share/prolog/oorules/logging.pl)
- [share/prolog/oorules/oojson.pl](share/prolog/oorules/oojson.pl)
- [share/prolog/oorules/ooprolog.pl](share/prolog/oorules/ooprolog.pl)
- [share/prolog/oorules/report.pl](share/prolog/oorules/report.pl)
- [share/prolog/oorules/rtti.pl](share/prolog/oorules/rtti.pl)
- [share/prolog/oorules/rules.pl](share/prolog/oorules/rules.pl)
- [share/prolog/oorules/setup.pl](share/prolog/oorules/setup.pl)
- [share/prolog/oorules/util.pl](share/prolog/oorules/util.pl)
- [share/prolog/oorules/webstat_helper.pl](share/prolog/oorules/webstat_helper.pl)

</details>



This document describes the Prolog Rules Engine used in Pharos for automated reasoning about object-oriented constructs. The Rules Engine is a core component of OOAnalyzer, which is responsible for recovering object-oriented structures from binary executables. It uses SWI Prolog to implement a sophisticated reasoning system that can make both certain and probabilistic conclusions about classes, methods, inheritance relationships, and other object-oriented features.

The Rules Engine implements several key capabilities:
- Forward reasoning to draw certain conclusions from observed facts
- Hypothesis generation and testing when certainty isn't possible
- Handling of class relationships and membership
- Processing of RTTI (Runtime Type Information) when available
- Export of results in programmatically usable formats

For information about how OOAnalyzer uses these results, see [OOAnalyzer Tool](#4.1).

## Architecture Overview

The Prolog Rules Engine sits between the fact extraction systems in Pharos's OOAnalyzer and the results visualization components. It takes observed behaviors from the binary as inputs and produces structured object-oriented analysis results as output.

```mermaid
flowchart TD
    subgraph "Pharos OOAnalyzer"
        FE["Fact Extraction Components"] -->|"Raw facts about\nbinary behavior"| PRE
        
        subgraph PRE["Prolog Rules Engine"]
            PF["Prolog Facts"] --> PR["Prolog Rules"]
            PR --> FR["Forward Reasoning"]
            PR --> G["Guessing Mechanism"]
            FR --> R["Results"]
            G --> R
        end
        
        PRE --> |"Classes, Methods,\nInheritance, etc."| RP["Results Processing"]
        RP --> J["JSON Output"]
        RP --> V["Visualization Plugins"]
    end
    
    style PRE stroke:#000,stroke-width:2px
```

Sources: [libpharos/oosolver.cpp:28-171](). [share/prolog/oorules/setup.pl:1-196]()

## Core Components

The Prolog Rules Engine consists of several coordinated components that work together to analyze and reason about object-oriented structures.

```mermaid
classDiagram
    class OOSolver {
        +add_facts()
        +analyze()
        +import_results()
    }

    class PrologRules {
        +reasonXXX()
        +concludeXXX()
    }

    class PrologFacts {
        +factXXX
        +guessedXXX
    }

    class ForwardReasoning {
        +reasonForward()
        +reasonForwardAsManyTimesAsPossible()
    }

    class GuessingMechanism {
        +guess()
        +tryAGuess()
    }

    class ResultsExport {
        +finalXXX()
        +exportJSONTo()
    }

    OOSolver --> PrologRules : invokes
    OOSolver --> PrologFacts : adds
    PrologRules --> PrologFacts : modifies
    PrologRules --> ForwardReasoning : uses
    PrologRules --> GuessingMechanism : uses when needed
    PrologRules --> ResultsExport : produces
```

Sources: [libpharos/oosolver.cpp:62-169](). [share/prolog/oorules/setup.pl:27-196](). [share/prolog/oorules/rules.pl:7-47]()

### OOSolver

The `OOSolver` class serves as the interface between C++ components and the Prolog engine. It extracts facts from the binary through OOAnalyzer's various fact extraction mechanisms and adds them to the Prolog system. It also handles invoking the Prolog analysis and importing the results back into C++ data structures.

Sources: [libpharos/oosolver.cpp:62-171](). [libpharos/oosolver.cpp:194-219]()

### Rules and Facts System

The Rules Engine maintains two main types of information:

1. **Initial Facts** - Directly extracted from the binary by C++ analysis
2. **Dynamic Facts** - Concluded through reasoning or guessing

The system uses these naming conventions:
- `possibleXXX` - Observations from binary behavior that could indicate certain structures
- `factXXX` - Conclusions that are certain based on reasoning
- `reasonXXX` - Rules that can draw conclusions with certainty
- `guessXXX` - Rules that make educated guesses when certainty isn't possible
- `finalXXX` - Results formatted for export

Sources: [share/prolog/oorules/facts.pl:4-166](). [share/prolog/oorules/setup.pl:40-84]()

## Reasoning Process

The Rules Engine employs a sophisticated reasoning process that combines forward reasoning with hypothesis generation and testing when necessary.

```mermaid
flowchart TD
    FE["Facts Extraction"] --> IF["Initial Facts"]
    IF --> FR["Forward Reasoning"]
    
    subgraph "Reasoning Process"
        FR --> SC1{"Sanity\nChecks"}
        SC1 -->|"PASS"| CR["Complete\nResults?"]
        CR -->|"YES"| R["Final Results"]
        CR -->|"NO"| GN["Guessing\nNeeded?"]
        
        GN -->|"NO"| R
        GN -->|"YES"| G["Make a Guess"]
        G --> SC2{"Sanity\nChecks"}
        SC2 -->|"PASS"| FR2["Forward Reasoning\nwith Guess"]
        SC2 -->|"FAIL"| G
        FR2 --> SC3{"Sanity\nChecks"}
        SC3 -->|"PASS"| CR
        SC3 -->|"FAIL"| G
    end
    
    R --> RE["Results Export"]
```

Sources: [share/prolog/oorules/setup.pl:392-487](). [share/prolog/oorules/rules.pl:26-44]()

### Forward Reasoning

The forward reasoning process uses a set of deterministic rules to draw certain conclusions from the available facts. The system repeatedly applies these rules until no new facts can be determined.

Key methods in this process:

- `reasonForward` - Applies one forward reasoning rule
- `reasonForwardAsManyTimesAsPossible` - Repeatedly applies reasoning rules until no more conclusions can be drawn

Types of forward reasoning include:

- Method identification (`reasonMethod`)
- Constructor/destructor identification (`reasonConstructor`, `reasonRealDestructor`)
- VFTable identification (`reasonVFTable`)
- Inheritance relationship identification (`reasonDerivedClass`)

Sources: [share/prolog/oorules/setup.pl:393-456](). [share/prolog/oorules/rules.pl:26-172]()

### Guessing Mechanism

When forward reasoning can't determine all needed facts with certainty, the guessing mechanism makes educated hypotheses and tests them. This is done in a controlled manner with validation to ensure consistency.

The process follows these steps:

1. Make a guess based on rules with varying degrees of confidence
2. Apply forward reasoning with the guessed fact in place
3. Check if the results violate any known constraints (sanity checks)
4. If valid, accept the guess and continue; if invalid, backtrack and try a different guess

The guessing is done in a specific order to maximize effectiveness:

1. Virtual function call and table guesses
2. Method type guesses (constructor, destructor)
3. Class relationship guesses
4. Inheritance guesses

Sources: [share/prolog/oorules/setup.pl:458-487](). [share/prolog/oorules/setup.pl:506-591]()

## Rule Types and Organization

The Rules Engine contains several categories of rules that work together to analyze object-oriented structures:

### Method Classification Rules

Rules that determine if a function is an object-oriented method and what type of method it is (constructor, destructor, etc.).

Example rule: Determining if a function is a method:

```prolog
reasonMethod(Method) :-
    or([reasonMethod_A(Method),
        reasonMethod_B(Method),
        reasonMethod_C(Method),
        ...
      ]).
```

Sources: [share/prolog/oorules/rules.pl:26-44](). [share/prolog/oorules/rules.pl:47-62]()

### Class Membership Rules

Rules for determining which methods belong to which classes and how classes relate to each other:

```mermaid
flowchart LR
    M1["Method 1"] -->|"find()"| C1["Class 1"]
    M2["Method 2"] -->|"find()"| C1
    M3["Method 3"] -->|"find()"| C2["Class 2"]
    
    C1 ---o|"factDerivedClass()"| C2
    V1["VFTable 1"] -->|"findVFTable()"| C1
    V2["VFTable 2"] -->|"findVFTable()"| C2
```

The `find` predicate is used to determine which class a method belongs to, and `mergeClasses` can combine classes when necessary.

Sources: [share/prolog/oorules/class.pl:1-77](). [share/prolog/oorules/setup.pl:322-387]()

### RTTI Analysis Rules

Rules that analyze Runtime Type Information (RTTI) when available in the binary. RTTI can provide definitive information about class names, inheritance relationships, and virtual function tables.

Sources: [share/prolog/oorules/rtti.pl:3-101](). [share/prolog/oorules/rtti.pl:135-156]()

### Results Formatting Rules

Rules that transform the internal representation into final results that can be exported:

```prolog
finalClass(ClassID, VFTableOrNull, CSize, LSize, RealDestructorOrNull, MethodList)
finalVFTable(VFTable, CertainSize, LikelySize, RTTIAddressOrNull, RTTINameOrNull)
finalInheritance(DerivedClassID, BaseClassID, ObjectOffset, VFTableOrNull, false)
```

Sources: [share/prolog/oorules/final.pl:175-201](). [share/prolog/oorules/final.pl:246-269]()

## Integration with C++

The OOSolver class provides the bridge between the C++ fact extraction components and the Prolog Rules Engine. Here's how the integration works:

```mermaid
sequenceDiagram
    participant OOA as "OOAnalyzer"
    participant OOS as "OOSolver"
    participant PRE as "Prolog Rules Engine"
    participant JSON as "JSON Output"
    
    OOA->>OOS: analyze(ooa)
    OOS->>OOS: add_facts(ooa)
    OOS->>PRE: Call Prolog Rules
    
    activate PRE
    PRE->>PRE: Initial Forward Reasoning
    PRE->>PRE: Guessing if needed
    PRE->>PRE: Final Results Generation
    deactivate PRE
    
    OOS->>OOS: import_results()
    OOS->>JSON: Generate JSON output
    OOS->>OOA: Return results
```

The main steps in this integration are:

1. **add_facts()** - The OOSolver extracts facts from the OOAnalyzer and adds them to the Prolog knowledge base. This includes:
   - Method facts (this-calls, member accesses)
   - VFTable facts (entries, RTTI)
   - Usage facts (object allocations, usages)
   - Call facts (parameters, targets)

2. **analyze()** - Invokes the Prolog reasoning system to process the facts

3. **import_results()** - Extracts the final conclusions from Prolog back into C++ data structures

Sources: [libpharos/oosolver.cpp:194-245](). [libpharos/oosolver.cpp:252-728]()

## Results and Export

The Rules Engine produces structured results that can be exported in several formats:

### Final Result Predicates

The system generates these core result predicates:

- `finalClass` - Classes with their methods and properties
- `finalVFTable` - Virtual function tables and their entries
- `finalInheritance` - Inheritance relationships between classes
- `finalMember` - Members of classes (data members)
- `finalMethodProperty` - Properties of methods (constructor, destructor, etc.)

Sources: [share/prolog/oorules/final.pl:179-371]()

### JSON Export

Results can be exported to JSON format for easy consumption by other tools:

```mermaid
flowchart LR
    FP["Final Predicates"] --> JE["JSON Export"]
    JE --> JF[("JSON\nOutput")]
    
    subgraph "JSON Structure"
        C["classes"] --- M["methods"]
        C --- MB["members"]
        C --- V["vftables"]
        C --- I["inherits_from"]
    end
```

Sources: [share/prolog/oorules/oojson.pl:1-368](). [share/prolog/oorules/final.pl:173-373]()

## Conclusion

The Prolog Rules Engine is a sophisticated system for reasoning about object-oriented structures in binaries. It combines certain reasoning with educated guessing to recover class hierarchies, method types, and other object-oriented constructs. The integration between C++ fact extraction and Prolog reasoning allows for powerful analysis capabilities, with results that can be exported in various formats for further processing and visualization.

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tools/ooanalyzer/ida/OOAnalyzer.py](tools/ooanalyzer/ida/OOAnalyzer.py)
- [tools/ooanalyzer/ida/README.md](tools/ooanalyzer/ida/README.md)

</details>



This page documents the IDA Pro plugin component of the OOAnalyzer tool, which allows analysts to visualize and apply the object-oriented structure recovery results within the IDA Pro disassembler environment. The plugin facilitates importing class hierarchies, methods, members, and virtual function tables discovered by OOAnalyzer and represents them as IDA structures.

For information about the core OOAnalyzer functionality, see [OOAnalyzer Tool](#4.1). For the Prolog rules engine that powers the object-oriented analysis, see [Prolog Rules Engine](#4.2). For the Ghidra version of this visualization capability, see [Ghidra Plugin](#4.4).

## Overview

The OOAnalyzer IDA Pro Plugin transforms the JSON output from the OOAnalyzer tool into IDA Pro structures, making object-oriented constructs easily navigable within the disassembly. The plugin provides:

1. A class viewer interface for browsing recovered class hierarchies
2. Automatic creation of IDA structures for C++ classes
3. Creation of virtual function table structures
4. Application of these structures to references in the code
5. Visualization of inheritance relationships
6. Naming of functions based on their role in classes (methods, constructors, destructors)

The plugin bridges the gap between OOAnalyzer's static analysis capabilities and IDA Pro's interactive disassembly environment.

Sources: [tools/ooanalyzer/ida/README.md:1-15](), [tools/ooanalyzer/ida/OOAnalyzer.py:7-15]()

## Plugin Workflow

```mermaid
flowchart TD
    Start("OOAnalyzer Plugin Start") --> LoadJSON["Prompt for JSON File"]
    LoadJSON --> ParseJSON["Parse JSON Output"]
    ParseJSON --> CreateStructs["Create IDA Structures"]
    CreateStructs --> PromptUser["Prompt User for Action"]
    PromptUser --> |"Yes"| ApplyAll["Apply All Structures"]
    PromptUser --> |"No"| ShowViewer["Show Class Viewer Only"]
    ApplyAll --> ApplyVFCalls["Apply Virtual Function Calls"]
    ShowViewer --> ApplyVFCalls
    ApplyVFCalls --> ClassViewer["Display OOAnalyzer Class Viewer"]
    
    subgraph "User Interaction"
        ClassViewer --> |"Select Class"| ViewClass["View Class Details"]
        ViewClass --> |"Apply"| ApplyClass["Apply Selected Class"]
        ViewClass --> |"Rename"| RenameItem["Rename Class/Method/Member"]
        ViewClass --> |"Navigate"| JumpToCode["Jump to Function in Disassembly"]
    end
```

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:2585-2645](), [tools/ooanalyzer/ida/README.md:60-71]()

## Installation and Requirements

### Requirements

The OOAnalyzer IDA Pro Plugin has been tested with the following configurations:

| IDA Pro Version | Operating System | Python Version |
|-----------------|------------------|----------------|
| 7.5             | Linux            | 3.8.2, 3.6.9   |
| 7.4             | Linux            | 3.6.9          |
| 7.4             | macOS            | 3.7.4, 2.7.16  |
| 7.2             | Linux            | 2.7.18         |

### Installation

To install the plugin:

1. Copy `tools/ooanalyzer/ida/OOAnalyzer.py` to the plugins directory of your IDA Pro installation
2. Restart IDA Pro or load the plugin manually

The plugin will be available under the Edit > Plugins menu or can be activated using the F3 key.

Sources: [tools/ooanalyzer/ida/README.md:48-63]()

## Data Model

The plugin uses a comprehensive data model to represent object-oriented constructs:

```mermaid
classDiagram
    direction TB
    
    PyOOAnalyzer --> "many" PyClassStructure : contains
    PyClassStructure --> "many" PyClassMethod : methods
    PyClassStructure --> "many" PyClassMember : members
    PyClassStructure --> "many" PyClassVftable : vftables
    PyClassStructure --> "many" PyClassStructure : parents
    PyClassStructure --> "many" PyMemberUsage : usages
    PyClassStructure --> "many" PyVirtualFunctionCallUsage : vfcalls
    
    PyClassVftable --> "many" PyClassMethod : virtual_functions
    
    class PyOOAnalyzer {
        parse()
        apply()
        apply_struct()
        apply_all_structs()
        apply_vfcalls()
    }
    
    class PyClassStructure {
        name
        demangled_name
        ida_name
        id
        methods
        members
        vftables
        parents
        usages
        vfcalls
        applied
    }
    
    class PyClassMethod {
        method_name
        demangled_name
        start_ea
        is_virtual
        is_ctor
        is_dtor
        is_import
    }
    
    class PyClassMember {
        member_name
        offset
        member_type
        size
        is_parent
        is_vftptr
        class_member
    }
    
    class PyClassVftable {
        start_ea
        vtable_name
        id
        length
        virtual_functions
    }
```

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:481-1987]()

## Class Viewer Interface

The OOAnalyzer Class Viewer is the main interface for interacting with recovered class structures. It provides a hierarchical view of:

1. Classes
2. Methods belonging to each class
3. Members (data fields) of each class
4. Parent classes (inheritance relationships)

```mermaid
flowchart TD
    subgraph "OOAnalyzer Class Viewer"
        ClassTree["Class Tree View"] --> ClassNode["Class (e.g., Base)"]
        ClassNode --> MethodsNode["Methods"]
        ClassNode --> MembersNode["Members"]
        ClassNode --> ParentsNode["Parents (if any)"]
        
        MethodsNode --> Method1["Method (e.g., ctor_401000)"]
        MethodsNode --> Method2["Method (e.g., virt_meth_401020)"]
        
        MembersNode --> Member1["Member (e.g., vfptr_0)"]
        MembersNode --> Member2["Member (e.g., mbr_4)"]
        
        ParentsNode --> ParentClass["Parent Class (e.g., BaseClass)"]
    end
    
    ClassTree --> ContextMenu["Context Menu"]
    ContextMenu --> Apply["Apply Class"]
    ContextMenu --> Rename["Rename Item"]
    ContextMenu --> GotoDef["Open Definition"]
    
    Method1 -.-> |"Click"| JumpToCode["Jump to Function in Disassembly"]
    ClassNode -.-> |"Right-click"| ContextMenu
```

The viewer allows users to:
- Navigate through recovered classes
- Jump to method implementations in the disassembly
- Apply classes to the IDB
- Rename classes, methods, and members
- View class definitions

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:1992-2232](), [tools/ooanalyzer/ida/OOAnalyzer.py:2426-2496]()

## JSON Format and Parsing

The plugin parses a JSON file produced by OOAnalyzer that contains information about recovered C++ classes. The JSON structure includes:

1. **File metadata**: MD5 hash, filename, and version
2. **Structures**: Recovered C++ classes with their methods, members, and virtual function tables
3. **Virtual calls**: Virtual function call sites and their possible targets

```mermaid
flowchart TD
    subgraph "JSON Structure"
        Root["JSON Root"] --> Version["version: '2.2.0'"]
        Root --> FileMD5["filemd5: hash"]
        Root --> Filename["filename: binary name"]
        Root --> Structs["structures: {...}"]
        Root --> VCalls["vcalls: {...}"]
        
        Structs --> Class1["ClassA: {...}"]
        Structs --> Class2["ClassB: {...}"]
        
        Class1 --> Methods1["methods: {...}"]
        Class1 --> Members1["members: {...}"]
        Class1 --> VFTables1["vftables: {...}"]
        
        VCalls --> Call1["call_address: {...}"]
        Call1 --> Targets["targets: [addresses]"]
    end
    
    ParseJSON["parse() method"] --> ParseStructs["__parse_structs()"]
    ParseJSON --> ParseVFCalls["__parse_vf_calls()"]
    
    ParseStructs --> CreateClass["Create PyClassStructure"]
    ParseStructs --> ParseMethods["__parse_methods()"]
    ParseStructs --> ParseVFTables["__parse_vftables()"]
    ParseStructs --> ParseMembers["__parse_members()"]
```

The parsing process:
1. Validates the JSON version (expected: 2.2.0)
2. Verifies the file MD5 matches the current IDB (with option to override)
3. Creates class structures for each recovered class
4. Populates methods, members, and virtual function tables
5. Records virtual function calls for later application

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:574-638](), [tools/ooanalyzer/ida/OOAnalyzer.py:677-923]()

## Applying OOAnalyzer Results

### Creating IDA Structures

The plugin creates several types of IDA structures:

1. **Class structures**: Represent C++ classes with members and inheritance
2. **Virtual function tables**: Represent vtables with pointers to virtual methods

Example class structures as created in IDA:

```
; Base virtual function table
Base_vftable    struc ; (sizeof=0x8)
virt_meth_401020 dd ?
virt_meth_401040 dd ?
Base_vftable    ends

; Original mangled name: .?AVBase@@
Base            struc ; (sizeof=0x10)
vfptr_0         dd ?
mbr_4           dd ?
mbr_8           db ?
                db ? ; undefined
                db ? ; undefined
                db ? ; undefined
mbr_c           dd ?
Base            ends
```

### Inheritance Representation

Inheritance is represented by including parent structures as members:

```
; Original mangled name: .?AVDerived@@
Derived         struc ; (sizeof=0x14)
parent_0        Base ?    ; Parent class embedded at offset 0
mbr_10          dd ?      ; Additional members of derived class
Derived         ends
```

When overridden virtual functions exist, the plugin creates special vtable structures that show the inheritance chain:

```
; Base virtual function table with overrides
Derived_Base_vftable struc ; (sizeof=0xC)
virt_meth_401020 dd ?
virt_meth_401040 dd ?
virt_meth_4010a0 dd ?    ; New virtual method in derived class
Derived_Base_vftable ends
```

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:926-988](), [tools/ooanalyzer/ida/OOAnalyzer.py:1064-1162](), [tools/ooanalyzer/ida/README.md:88-140]()

## Virtual Function Call Resolution

One of the key features of the plugin is resolving virtual function calls:

```mermaid
flowchart LR
    subgraph "Virtual Function Call Resolution"
        VFCall["Virtual Function Call"] --> VFTarget1["Target Method 1"]
        VFCall --> VFTarget2["Target Method 2"]
        VFCall --> VFTarget3["Target Method 3"]
        
        Parse["__parse_vf_calls()"] --> VFCallsArray["Array of PyVirtualFunctionCallUsage"]
        VFCallsArray --> ApplyVFCalls["apply_vfcalls()"]
        ApplyVFCalls --> CreateXrefs["Create IDA Cross-References"]
        CreateXrefs --> AddComments["Add Comments to Call Sites"]
    end
```

For each virtual function call identified by OOAnalyzer, the plugin:

1. Creates cross-references from the call site to potential target methods
2. Adds comments indicating possible target addresses
3. Improves navigation by allowing users to follow virtual call targets

This significantly enhances the analysis of object-oriented code by making virtual dispatch transparent in the disassembly.

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:903-922](), [tools/ooanalyzer/ida/OOAnalyzer.py:1258-1357]()

## Method Application and Naming

The plugin assigns meaningful names to class methods based on their role:

1. **Constructors and Destructors**: Methods identified as constructors or destructors are appropriately commented
2. **Virtual Methods**: Virtual methods are marked as such in comments
3. **Member Functions**: Regular member functions are named based on class membership

This naming scheme is applied when:

- Applying an entire class via the "Apply All" option
- Individually applying a class from the Class Viewer
- Renaming a method in the Class Viewer (which propagates to the disassembly)

Example of method application:

```
; Before application
sub_401020      proc near

; After application
Base_method1    proc near
; virtual Base::method1
```

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:1025-1063]()

## Synchronization with IDA

The plugin maintains synchronization between its internal data model and IDA's database:

1. IDA hooks track changes to structure names, member names, and function names
2. When users rename items in IDA, the plugin updates its internal model
3. When users rename items in the Class Viewer, the plugin applies changes to IDA

This two-way synchronization ensures consistency between the plugin's view and IDA's structures.

```mermaid
flowchart TD
    subgraph "Synchronization"
        IDAChanges["Changes in IDA"] --> IDAHooks["IDA Hooks (IDP_Hooks, IDB_Hooks)"]
        IDAHooks --> UpdateModel["Update Internal Model"]
        UpdateModel --> UpdateViewer["Update Class Viewer"]
        
        ViewerChanges["Changes in Class Viewer"] --> EditActions["Edit Actions (Rename, etc.)"]
        EditActions --> UpdateIDA["Update IDA Structures/Functions"]
        UpdateIDA --> IDAChanges
    end
```

The plugin uses two types of hooks:
- `PyOOAnalyzerIDPHooks`: Monitors processor-related events like function renaming
- `PyOOAnalyzerIDBHooks`: Monitors database events like structure and member renaming

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:2675-2831]()

## Persistence in IDA Database

The plugin stores its data in the IDA database using a netnode, allowing the OOAnalyzer results to persist between IDA sessions:

1. When closing the Class Viewer, the JSON data and applied class information are saved to a netnode
2. When reopening the plugin, it first checks for existing data in the netnode
3. If found, it loads the previously parsed data and restores the state of applied classes

This persistence mechanism uses a custom implementation of the netnode storage system to handle large data and different key types.

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:131-479](), [tools/ooanalyzer/ida/OOAnalyzer.py:2494-2521]()

## Usage Example

Here's a typical workflow for using the OOAnalyzer IDA Pro Plugin:

1. Run OOAnalyzer on a binary to generate a JSON file with recovered class information
2. Open the binary in IDA Pro and allow auto-analysis to complete
3. Launch the OOAnalyzer plugin (F3 or Edit > Plugins > OOAnalyzer)
4. Select the JSON file when prompted
5. Choose whether to apply all structures automatically or do it manually
6. Use the Class Viewer to navigate the recovered class hierarchy
7. Apply selected classes as needed
8. Jump to method implementations by clicking on them in the Class Viewer
9. Rename classes, methods, or members as desired
10. View disassembly with C++ structures applied, making the code more readable

The following disassembly shows a virtual function call with OOAnalyzer structures applied:

```
mov     eax, [esi+Derived.parent_0.vfptr_0] ; Original mangled name: .?AVDerived@@
mov     edx, [eax+Derived_Base_vftable.virt_meth_4010a0] ; 4010a0
mov     ecx, esi
call    edx             ; 4010a0
```

This representation makes it clear that a virtual method is being called through the vtable, with full type information available.

Sources: [tools/ooanalyzer/ida/README.md:142-166]()

## Conclusion

The OOAnalyzer IDA Pro Plugin provides a crucial bridge between the automated object-oriented analysis capabilities of the Pharos framework and the interactive disassembly environment of IDA Pro. By representing recovered C++ classes as IDA structures and providing an intuitive interface for navigating class hierarchies, the plugin significantly enhances the reverse engineering experience for object-oriented binaries.

Key benefits include:
- Improved readability of disassembly through application of C++ type information
- Clear visualization of class hierarchies and inheritance relationships
- Resolution of virtual function call targets
- Intuitive navigation between related class methods and structures
- Persistence of recovered information in the IDA database

The plugin forms an essential part of the Pharos object-oriented analysis workflow, allowing analysts to effectively leverage the sophisticated analysis performed by OOAnalyzer within their familiar IDA Pro environment.

Sources: [README.md:40-57]()

---

# Page: Ghidra Plugin

# Ghidra Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tools/ooanalyzer/ida/OOAnalyzer.py](tools/ooanalyzer/ida/OOAnalyzer.py)
- [tools/ooanalyzer/ida/README.md](tools/ooanalyzer/ida/README.md)

</details>



## Purpose and Overview

The Ghidra Plugin, now known as Kaiju, enables visualization and integration of OOAnalyzer results within the Ghidra reverse engineering platform. This plugin serves as a bridge between Pharos's object-oriented analysis capabilities and Ghidra's reverse engineering environment, allowing analysts to apply recovered C++ class information to their Ghidra projects. For information about the IDA Pro equivalent, see [IDA Pro Plugin](#4.3).

Sources: [README.md:52-57]()

## Integration with Pharos Framework

The Ghidra Plugin plays a crucial role in the overall Pharos object-oriented analysis workflow, providing a graphical interface for the results produced by the OOAnalyzer component.

```mermaid
flowchart LR
    subgraph "Analysis Phase"
        Binary["Binary Executable"] --> OOA["OOAnalyzer"]
        OOA --> OOSolver["OO Solver"]
        OOSolver --> PrologRules["Prolog Rules Engine"]
        PrologRules --> JSONOutput["JSON Output"]
    end
    
    subgraph "Visualization Phase"
        JSONOutput --> IDAPro["IDA Pro Plugin"]
        JSONOutput --> Kaiju["Ghidra Plugin (Kaiju)"]
    end
    
    subgraph "User Analysis"
        Kaiju --> ClassStructures["C++ Class Structures"]
        Kaiju --> VFTables["Virtual Function Tables"]
        Kaiju --> ClassHierarchy["Class Hierarchy View"]
        Kaiju --> MemberReferences["Member References"]
    end
```

Sources: [README.md:52-57]()

## Plugin Architecture

The Ghidra Plugin has been externalized from the Pharos codebase and is now maintained as part of the Kaiju project. It provides similar functionality to the IDA Pro plugin but adapted for Ghidra's architecture.

```mermaid
flowchart TD
    subgraph "Kaiju Ghidra Plugin"
        JSONParser["JSON Parser"] --> StructureCreator["Structure Creator"]
        StructureCreator --> VFTableMapper["VFTable Mapper"]
        VFTableMapper --> ClassHierarchyBuilder["Class Hierarchy Builder"]
        JSONParser --> FunctionAnalyzer["Function Analyzer"]
        FunctionAnalyzer --> MethodTagger["Method Tagger"]
        UX["User Interface Components"] --> ClassViewer["Class Viewer"]
        UX --> ClassEditor["Class Editor"]
    end
    
    OOAnalyzerOutput["OOAnalyzer JSON"] --> JSONParser
    ClassHierarchyBuilder --> GhidraDataTypes["Ghidra Data Types"]
    MethodTagger --> GhidraFunctions["Ghidra Functions"]
    ClassViewer --> UserInteraction["User Analysis"]
```

Sources: [README.md:52-57]()

## Installation and Usage

The Ghidra Plugin is now available as part of the Kaiju project. To use it:

1. Install the Kaiju plugin for Ghidra from the [CERTCC/kaiju](https://github.com/CERTCC/kaiju) repository
2. Run OOAnalyzer on your binary to produce JSON output
3. Import the JSON output into Ghidra using the Kaiju plugin

## Features

The Ghidra Plugin offers several key features to enhance reverse engineering of object-oriented code:

### Class Structure Recovery

The plugin creates Ghidra data types representing the C++ classes identified by OOAnalyzer, including:

- Class structures with members
- Parent-child relationships (inheritance)
- Virtual function tables

### Virtual Function Resolution

```mermaid
flowchart TD
    subgraph "Virtual Function Resolution"
        VCall["Virtual Function Call"] --> VPtr["Load Virtual Function Pointer"]
        VPtr --> VTable["Index into VTable"]
        VTable --> CallTarget["Resolve Call Target"]
    end
    
    subgraph "Plugin Enhancement"
        CallTarget --> Annotation["Add Class Context Annotation"]
        Annotation --> TypeInfo["Apply Type Information"]
        TypeInfo --> CrossRef["Create Cross-References"]
    end
```

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:1246-1351]()

### Class Hierarchy Visualization

The plugin provides tools to visualize the class hierarchies recovered by OOAnalyzer, making it easier to understand inheritance relationships.

### Member References and Usage

Similar to the IDA plugin, the Ghidra plugin can identify and annotate references to class members throughout the code.

## Workflow Comparison with IDA Plugin

The Ghidra Plugin performs similar tasks to the IDA Pro plugin but is adapted to Ghidra's architecture:

| Function | IDA Pro Plugin | Ghidra Plugin |
|----------|---------------|---------------|
| JSON Parsing | Parses OOAnalyzer output | Parses OOAnalyzer output |
| Class Creation | Creates IDA structures | Creates Ghidra data types |
| VFTable Handling | Creates separate structures | Creates composite data types |
| Method Annotation | Renames functions and adds comments | Labels functions and applies function signatures |
| User Interface | Custom class viewer | Integrated with Ghidra's UI |
| Member Usage | Applies structure offsets | Creates references and applies types |

Sources: [tools/ooanalyzer/ida/OOAnalyzer.py:584-637](), [tools/ooanalyzer/ida/README.md:87-167]()

## Expected Results

When applied correctly, the Ghidra Plugin transforms raw disassembly into more meaningful C++-like structures:

1. Class structures appear in Ghidra's data type manager
2. Virtual function tables are properly modeled
3. Function calls show parameter types based on class methods
4. Inheritance relationships are visible
5. Cross-references between methods and class instances are created

## Transition to Kaiju

The Pharos distribution previously included the Ghidra Plugin directly, but this functionality has been moved to the Kaiju project. Users should install Kaiju to get the latest version of the plugin with ongoing support and enhancements.

```mermaid
flowchart LR
    subgraph "Historical"
        PharosOld["Pharos (Earlier Versions)"] --> GhidraPluginOld["Integrated Ghidra Plugin"]
    end
    
    subgraph "Current Architecture"
        PharosNew["Pharos (Current)"] --> OOA["OOAnalyzer"]
        OOA --> JSONOutput["JSON Output"]
        JSONOutput --> Kaiju["Kaiju Ghidra Plugin"]
    end
    
    GhidraPluginOld -. "Functionality moved" .-> Kaiju
```

Sources: [README.md:52-57]()

## Use Case Example

A typical workflow using the Ghidra Plugin would be:

1. Analyze a binary with OOAnalyzer: `ooanalyzer --json-file=output.json binary.exe`
2. Open the binary in Ghidra
3. Use the Kaiju plugin to import the JSON file
4. View recovered C++ classes and their relationships
5. Navigate through virtual function calls with properly applied types

This integration significantly improves the reverse engineering experience for C++ binaries, especially those with complex object-oriented designs.

Sources: [tools/ooanalyzer/ida/README.md:66-83]()

---

# Page: Other Analysis Tools

# Other Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [scripts/build_prereqs.bash](scripts/build_prereqs.bash)
- [tools/apianalyzer/CMakeLists.txt](tools/apianalyzer/CMakeLists.txt)
- [tools/fn2yara/fn2yara.cpp](tools/fn2yara/fn2yara.cpp)

</details>



This page documents the collection of specialized binary analysis tools provided by Pharos beyond the primary OOAnalyzer system. These tools focus on specific analysis tasks such as signature generation, API usage analysis, execution path analysis, and function call parameter analysis. For information about the object-oriented analysis features, see [Object-Oriented Analysis](#4).

```mermaid
graph TD
    libpharos["libpharos Core Library"] --> Fn2Yara["Fn2Yara"]
    libpharos --> APIAnalyzer["APIAnalyzer"]
    libpharos --> PathAnalyzer["PathAnalyzer"]
    libpharos --> CallAnalyzer["CallAnalyzer"]
    
    Fn2Yara --> YARASignatures["YARA Signatures<br>for Binary Matching"]
    APIAnalyzer --> ApiPatterns["API Usage Pattern<br>Analysis"]
    PathAnalyzer --> ExecutionPaths["Execution Path<br>Analysis"]
    CallAnalyzer --> FunctionParams["Function Call<br>Parameter Analysis"]
```

*Diagram: Pharos Analysis Tools Overview*

Sources: [tools/fn2yara/fn2yara.cpp:1-689](), [tools/apianalyzer/CMakeLists.txt:1-41](), [CMakeLists.txt:121-124]()

## Fn2Yara

Fn2Yara is a tool designed to automatically generate YARA signatures from binary executables. It helps analysts find similarities between binaries by creating position-independent signatures for functions that can be matched across different compilations or variants of the same code.

### Key Features

- Automatically generates YARA rules from functions in binary files
- Makes signatures position-independent by identifying and wildcarding address references
- Allows customization of rule generation parameters
- Can operate in comparison mode to generate a single rule that matches all instruction blocks
- Supports filtering functions based on instruction count and other criteria

### Workflow

```mermaid
flowchart LR
    BinaryExecutable["Binary Executable"] --> FunctionExtraction["Function Extraction"]
    FunctionExtraction --> BlockAnalysis["Instruction Block Analysis"]
    BlockAnalysis --> PICGeneration["Position-Independent<br>Code Generation"]
    PICGeneration --> YARACreation["YARA Rule Creation"]
    YARACreation --> YARAFile["YARA Signature File"]
```

*Diagram: Fn2Yara Workflow*

Sources: [tools/fn2yara/fn2yara.cpp:404-636]()

### Command Line Options

| Option | Description |
|--------|-------------|
| `--output-filename`, `-o` | Output filename (defaults to input filename with .yara suffix) |
| `--min-instructions`, `-m` | Minimum number of instructions for a block to be included (default: 5) |
| `--max-string-bytes`, `-M` | Maximum size for a YARA string in bytes (default: 10000) |
| `--basic-blocks`, `-B` | Split rules strictly by basic blocks |
| `--comparison`, `-c` | Output a single rule that matches all instruction blocks |
| `--threshold`, `-T` | Percentage threshold for matches in a rule (default: 100.0%) |
| `--prefix`, `-p` | Prefix for rule names |
| `--address-only`, `-a` | Only output addresses of candidate functions |
| `--include-thunks` | Include thunks in output |

Sources: [tools/fn2yara/fn2yara.cpp:27-56]()

### Implementation Details

Fn2Yara works by:

1. Analyzing each function in the binary using the `FnToYaraAnalyzer` class
2. Identifying blocks of contiguous instructions
3. Identifying and wildcarding memory addresses in the instruction bytes
4. Generating YARA-compatible strings representing the byte patterns
5. Creating rules with appropriate conditions based on user settings

The tool has two methods for making signatures position-independent:
1. The original method searches for integer constants that might be addresses
2. A newer method examines the AST structure of instructions to more precisely identify address operands

Sources: [tools/fn2yara/fn2yara.cpp:59-637]()

## APIAnalyzer

APIAnalyzer is a tool for identifying and analyzing API usage patterns in binaries. It helps analysts understand how a program interacts with external libraries and the operating system.

### Components

```mermaid
graph TD
    APIAnalyzer["APIAnalyzer"] --> APIDict["API Dictionary<br>Lookup"]
    APIAnalyzer --> APIGraphGen["API Graph<br>Generator"]
    APIDict --> SignatureMatching["Signature<br>Matching"]
    APIGraphGen --> CallSequenceAnalysis["Call Sequence<br>Analysis"]
    SignatureMatching --> PatternIdentification["Pattern<br>Identification"]
    CallSequenceAnalysis --> GraphVisualization["Graph<br>Visualization"]
```

*Diagram: APIAnalyzer Components*

Sources: [tools/apianalyzer/CMakeLists.txt:1-41]()

### Key Features

- Identifies API calls in binary code
- Maps relationships between API calls
- Generates API call graphs
- Matches against known API usage patterns
- Supports custom signature definitions via JSON

The APIAnalyzer system includes several components:
- `apianalyzer`: The main analysis tool
- `apigraphgen`: Utility for generating API call graphs
- `sig.json`: Signature definitions for known API patterns

Sources: [tools/apianalyzer/CMakeLists.txt:1-41]()

## PathAnalyzer

PathAnalyzer is a tool for analyzing execution paths through binary code. It helps identify possible execution flows and understand program behavior under different conditions.

### Capabilities

```mermaid
flowchart TD
    BinaryInput["Binary Input"] --> PathAnalyzer["PathAnalyzer"]
    PathAnalyzer --> ControlFlow["Control Flow<br>Analysis"]
    PathAnalyzer --> SymbolicExecution["Symbolic<br>Execution"]
    ControlFlow --> PathExtraction["Path<br>Extraction"]
    SymbolicExecution --> ConstraintAnalysis["Constraint<br>Analysis"]
    PathExtraction --> PathGraph["Path Graph"]
    ConstraintAnalysis --> FeasibilityAnalysis["Path Feasibility<br>Analysis"]
```

*Diagram: PathAnalyzer Workflow*

Sources: [CMakeLists.txt:121-124]()

PathAnalyzer leverages the symbolic execution capabilities in the libpharos core library to:
- Trace possible execution paths through a binary
- Identify branch conditions and their dependencies
- Analyze path feasibility based on constraints
- Help understand complex control flows in the absence of source code

## CallAnalyzer

CallAnalyzer is a specialized tool for analyzing function call parameters and return values in binary code. It helps understand data flow between functions and API usage patterns.

### Features

```mermaid
flowchart TD
    BinaryInput["Binary Input"] --> CallAnalyzer["CallAnalyzer"]
    CallAnalyzer --> FunctionIdentification["Function<br>Identification"]
    CallAnalyzer --> CallSiteAnalysis["Call Site<br>Analysis"]
    FunctionIdentification --> ParameterExtraction["Parameter<br>Extraction"]
    CallSiteAnalysis --> ArgumentAnalysis["Argument Value<br>Analysis"]
    ParameterExtraction --> CallingConvention["Calling Convention<br>Determination"]
    ArgumentAnalysis --> DataFlowAnalysis["Data Flow<br>Analysis"]
```

*Diagram: CallAnalyzer Capabilities*

Sources: [CMakeLists.txt:121-124]()

CallAnalyzer focuses on:
- Identifying function call sites in the binary
- Recovering function parameter count and types
- Analyzing parameter values at call sites
- Tracking how values flow between function calls
- Helping understand the semantics of functions without source code

## Building and Running the Tools

All analysis tools are built as part of the standard Pharos build process. You can build and install them using:

```
$ mkdir build
$ cd build
$ cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..
$ make
$ sudo make install
```

After installation, the tools are available in the bin directory of your installation path.

Sources: [INSTALL.md:67-325](), [Dockerfile:1-25](), [scripts/build_prereqs.bash:1-77]()

## Common Options

All Pharos tools share a common set of options for configuration, including:

- **Input file specification**: Path to the binary file to analyze
- **Verbosity control**: Options to control the level of logging detail
- **Threading options**: Control of parallel execution
- **Output format control**: Options for formatting the analysis results

For more information on building and installing these tools, see the [Build and Installation](#2) section of the documentation.

---

# Page: Fn2Yara

# Fn2Yara

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [INSTALL.md](INSTALL.md)
- [scripts/build_prereqs.bash](scripts/build_prereqs.bash)
- [tools/fn2yara/fn2yara.cpp](tools/fn2yara/fn2yara.cpp)

</details>



## Purpose

Fn2Yara is a specialized tool within the Pharos framework that generates YARA signatures from binary executable functions. YARA is an industry-standard pattern matching tool commonly used in malware analysis and threat hunting. Fn2Yara helps analysts create function-level signatures that can identify specific functions across different binary samples, even when those functions have been slightly modified or relocated within memory.

Sources: [tools/fn2yara/fn2yara.cpp:1-59]()

## Overview

Fn2Yara works by analyzing binary executables, identifying functions, and generating YARA rules that capture the unique characteristics of those functions while accommodating potential variations caused by position-independent code, compiler optimizations, or minor modifications. 

The tool provides options to control signature generation, including minimum instruction thresholds, handling of position-independent code, and output formats. It can generate either individual rules for each function or a single comparative rule for an entire binary.

```mermaid
flowchart TD
    subgraph "Fn2Yara Workflow"
        input["Binary Executable"] --> Parser["Parse Binary with ROSE"]
        Parser --> FunctionExtraction["Extract Functions"]
        FunctionExtraction --> BlockCreation["Create Instruction Blocks"]
        BlockCreation --> PICAnalysis["Analyze Position-Independent Code"]
        PICAnalysis --> WildcardInsertion["Insert Wildcards for Addresses"]
        WildcardInsertion --> RuleGeneration["Generate YARA Rules"]
        RuleGeneration --> YARAOutput["YARA Signature File"]
    end
```

Sources: [tools/fn2yara/fn2yara.cpp:59-158](), [tools/fn2yara/fn2yara.cpp:402-636]()

## Architecture

Fn2Yara is built on top of the Pharos core library and leverages the ROSE Compiler Infrastructure for binary parsing and analysis. The tool is structured around the `FnToYaraAnalyzer` class, which extends Pharos's `BottomUpAnalyzer` class to process each function in the binary.

```mermaid
classDiagram
    class BottomUpAnalyzer {
        +analyze()
        +visit(FunctionDescriptor*)
    }
    class FnToYaraAnalyzer {
        -DescriptorSet program
        -std::string basename
        -std::string prefix
        -bool include_thunks
        -std::string outname
        -size_t minimum_instr
        -size_t maximum_str_bytes
        -bool compare_mode
        -bool coalesce_blocks
        +FnToYaraAnalyzer(DescriptorSet&, ProgOptVarMap&)
        +start()
        +visit(FunctionDescriptor*)
        +finish()
        -output_rule()
        -output_strings()
    }
    class Block {
        -rose_addr_t addr
        -size_t size
        -vector<rose_addr_t> addresses
        -bool end_block
        -bool bblock_split
        +add(SgAsmInstruction*)
        +contains(rose_addr_t)
        +get_addr()
    }
    class RuleString {
        +std::string addr
        +std::string match
        +size_t count
        +size_t byte_count
    }
    
    BottomUpAnalyzer <|-- FnToYaraAnalyzer
    FnToYaraAnalyzer *-- Block
    FnToYaraAnalyzer *-- RuleString
```

Sources: [tools/fn2yara/fn2yara.cpp:59-158]()

## Key Components

### FnToYaraAnalyzer

The main analysis class responsible for processing functions and generating YARA rules. It extends the Pharos `BottomUpAnalyzer` class and implements the visitor pattern to process each function in the binary.

### Block

Represents a block of contiguous instructions in a function. Blocks are used to organize instructions for signature generation. The analyzer can either create blocks strictly based on basic blocks (with control flow instructions ending blocks) or coalesce contiguous instructions across basic blocks based on configuration options.

### RuleString

Represents a YARA signature string associated with a specific instruction block. Contains the block's address, the YARA pattern string, the instruction count, and byte count.

### IntegerSearcher and IntegerOffsetSearcher

Utility classes that identify potential address references within instructions, which need to be "wildcarded" to create position-independent signatures.

Sources: [tools/fn2yara/fn2yara.cpp:140-184](), [tools/fn2yara/fn2yara.cpp:119-132](), [tools/fn2yara/fn2yara.cpp:187-205](), [tools/fn2yara/fn2yara.cpp:546-598]()

## Function Analysis Process

For each function in the binary, Fn2Yara performs the following steps:

1. **Instruction Block Creation**: Groups instructions into contiguous blocks
2. **Position-Independent Code Analysis**: Identifies address references that need to be wildcarded
3. **YARA Pattern Generation**: Creates YARA patterns for each block
4. **Rule Assembly**: Combines patterns into YARA rules with appropriate conditions

This process is implemented in the `visit()` method of the `FnToYaraAnalyzer` class, which is called for each function in the binary.

```mermaid
flowchart TD
    subgraph "Function Analysis Process"
        FD["FunctionDescriptor"] --> CheckThunk["Check if Thunk"]
        CheckThunk -->|"Not Thunk"| GetInsns["Get Instructions"]
        GetInsns --> CreateBlocks["Create Instruction Blocks"]
        CreateBlocks --> ProcessInsns["Process Each Instruction"]
        ProcessInsns --> FindPIC["Find Position-Independent Code"]
        FindPIC --> CreateWildcards["Create Wildcards for Addresses"]
        CreateWildcards --> BuildPattern["Build YARA Pattern"]
        BuildPattern --> OutputRule["Output YARA Rule"]
    end
```

Sources: [tools/fn2yara/fn2yara.cpp:402-636]()

## Position-Independent Code Handling

One of the key features of Fn2Yara is its ability to handle position-independent code (PIC). PIC contains address references that may change when the code is relocated, which would break simple byte pattern matching.

Fn2Yara provides two approaches for handling PIC:

1. **Traditional Method** (activated with `--oldway`): Uses an integer searching algorithm to find and wildcard address references
2. **Modern Method** (default): Uses more precise analysis of instruction operands to identify address references

For each identified address reference, Fn2Yara replaces the bytes with wildcards (`??`) in the generated YARA pattern, allowing the pattern to match regardless of the specific address values.

Sources: [tools/fn2yara/fn2yara.cpp:483-536](), [tools/fn2yara/fn2yara.cpp:537-612]()

## Command-Line Options

Fn2Yara provides several command-line options to control its behavior:

| Option | Description | Default |
|--------|-------------|---------|
| `--output-filename, -o` | Output filename | `[input].yara` |
| `--min-instructions, -m` | Minimum instruction count for block inclusion | 5 |
| `--max-string-bytes, -M` | Maximum string bytes for inclusion | 10000 |
| `--basic-blocks, -B` | Split rules strictly by basic blocks | `false` |
| `--comparison, -c` | Output a single rule that matches all blocks | `false` |
| `--threshold, -T` | Percentage threshold for string matches | 100.0 |
| `--prefix, -p` | Prefix for rule names | MD5 of input file |
| `--address-only, -a` | Output only addresses, not rules | `false` |
| `--include-thunks` | Include thunk functions in output | `false` |
| `--oldway, -O` | Use old method for PIC detection | `false` |

Sources: [tools/fn2yara/fn2yara.cpp:27-57](), [tools/fn2yara/fn2yara.cpp:16-17]()

## Output Format

Fn2Yara generates YARA rules in the standard YARA format. Each rule includes:

1. A rule name derived from the function address and an optional prefix
2. String definitions for each instruction block
3. A condition specifying how many strings must match for the rule to trigger

Example output format:

```
rule Func_prefix_00401000
{
  strings:
    // File example.exe @ 0x00401000 (2024-03-15)
    $prefix_00401000 = { 55 8B EC 83 EC 18 53 56 57 8B ?? ?? ?? ?? ?? 85 C0 }
    $prefix_00401020 = { 6A 00 68 ?? ?? ?? ?? FF 15 ?? ?? ?? ?? 8B F0 85 F6 }
  condition:
    all of them
}
```

When the `--comparison` option is used, Fn2Yara generates a single rule containing all instruction blocks from the binary, allowing for similarity matching across samples.

Sources: [tools/fn2yara/fn2yara.cpp:207-297]()

## Use Cases

Fn2Yara is particularly useful for:

1. **Malware Analysis**: Creating signatures to detect specific functions across malware variants
2. **Vulnerability Detection**: Generating signatures for vulnerable functions to scan for them in other binaries
3. **Code Similarity Analysis**: Identifying shared code between different binaries
4. **Binary Diffing**: Comparing functions across different versions of the same software

By default, Fn2Yara excludes thunk functions (simple wrapper functions that just jump to another location) to focus on more meaningful code, but they can be included with the `--include-thunks` option.

Sources: [tools/fn2yara/fn2yara.cpp:407-409]()

## Integration with Pharos

Fn2Yara integrates with the Pharos framework by utilizing several core components:

1. **DescriptorSet**: Provides access to program information
2. **BottomUpAnalyzer**: Provides the analysis framework
3. **FunctionDescriptor**: Represents individual functions
4. **ROSE Compiler Infrastructure**: Provides binary parsing and instruction analysis

The tool can be built and installed as part of the overall Pharos framework, either directly from source or using the provided Docker images.

Sources: [INSTALL.md:1-327](), [Dockerfile:1-25](), [scripts/build_prereqs.bash:1-77]()

## Limitations

While Fn2Yara is a powerful tool, it has some limitations:

1. **Function Size**: Very small functions may not generate useful signatures
2. **Highly Position-Dependent Code**: Functions with many address references may result in signatures with too many wildcards
3. **Compiler Optimizations**: Different optimization levels can change instruction patterns
4. **Architecture Dependence**: The tool is primarily designed for x86/x64 architectures

To address some of these limitations, Fn2Yara provides options to adjust the minimum instruction count and maximum byte size for signatures.

Sources: [tools/fn2yara/fn2yara.cpp:212-228](), [tools/fn2yara/fn2yara.cpp:238-256]()

---

# Page: APIAnalyzer

# APIAnalyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [libpharos/apigraph.cpp](libpharos/apigraph.cpp)
- [libpharos/apigraph.hpp](libpharos/apigraph.hpp)
- [libpharos/matcher.hpp](libpharos/matcher.hpp)
- [libpharos/matcherimpl.hpp](libpharos/matcherimpl.hpp)
- [libpharos/matchertags.hpp](libpharos/matchertags.hpp)
- [libpharos/revision.hpp](libpharos/revision.hpp)
- [tools/apianalyzer/CMakeLists.txt](tools/apianalyzer/CMakeLists.txt)

</details>



APIAnalyzer is a tool within the Pharos static binary analysis framework that identifies and analyzes API usage patterns in binary executables. The tool builds a graph representation of API calls and their relationships, then searches for specific patterns defined by signatures. This capability makes it valuable for behavior-based analysis, malware detection, and understanding binary functionality without source code.

For information about general binary analysis capabilities in Pharos, see [Core Library (libpharos)](#3).

## Overview

APIAnalyzer focuses on identifying sequences of API calls that match predefined signatures. These signatures represent specific behaviors such as file manipulation, network communication, or encryption operations. The tool constructs an API call flow graph and performs graph traversal to find matching patterns.

Key capabilities include:
- API call graph construction from binary executables
- Signature-based pattern matching for API sequences
- Parameter and return value tracking across API calls
- Detailed path analysis showing the execution flow
- Multiple output formats (text, JSON) for further analysis

Sources: [libpharos/apigraph.hpp:796-856](), [tools/apianalyzer/CMakeLists.txt:1-11]()

## Architecture

APIAnalyzer is built on the Pharos framework, which leverages the ROSE compiler infrastructure for binary disassembly and analysis.

### System Architecture

```mermaid
graph TD
    Binary["Binary Executable"] --> DS["DescriptorSet"]
    DS --> ApiG["ApiGraph"]
    ApiSigs["API Signatures"] --> SearchExec["ApiSearchExecutor"]
    ApiG --> Components["ApiCfgComponents"]
    ApiG --> SearchExec
    SearchExec --> Results["ApiSearchResults"]
    Results --> OutputMgr["ApiOutputManager"]
    OutputMgr --> TextOut["Text Output"]
    OutputMgr --> JsonOut["JSON Output"]
```

Sources: [libpharos/apigraph.hpp:796-856](), [libpharos/apigraph.cpp:828-860]()

### Core Components

The APIAnalyzer architecture consists of several key classes that work together to perform API analysis:

```mermaid
classDiagram
    class ApiGraph {
        -ApiCfgComponentMap components_
        -XrefMap xrefs_
        -AddrSet api_calls_
        -ApiSearchExecutor search_executor_
        +Build() size_t
        +Search(ApiSig, ApiSearchResultVector*) bool
        +GetComponent(rose_addr_t) ApiCfgComponentPtr
    }
    
    class ApiCfgComponent {
        -ApiCfgPtr cfg_
        -rose_addr_t entry_
        -rose_addr_t exit_
        +ContainsApi(string) bool
        +Merge(ApiCfgComponentPtr, rose_addr_t, bool) bool
        +GetCfg() ApiCfgPtr
    }
    
    class ApiSearchExecutor {
        -ApiSearchState state_
        -ApiGraph* graph_
        +Search(ApiSig, ApiSearchResultVector*) bool
        +CheckMatch(ApiVertexInfo) bool
        -RunSearch() bool
        -Backtrack() bool
    }
    
    class ApiSig {
        +string name
        +string category
        +vector~ApiSigFunc~ api_calls
        +size_t api_count
    }
    
    class ApiSearchResult {
        +vector~ApiWaypointDescriptor~ search_tree
        +rose_addr_t match_start
        +rose_addr_t match_component_start
        +string match_name
        +string match_category
    }
    
    class ApiOutputManager {
        -ApiResultFormatter* formatter_
        -OutputFormat output_format_
        -PathLevel path_level_
        +GenerateOutput(ApiSearchResultVector&) bool
    }
    
    ApiGraph *-- ApiCfgComponent : contains
    ApiGraph --> ApiSearchExecutor : uses
    ApiSearchExecutor --> ApiSig : matches
    ApiSearchExecutor --> ApiSearchResult : produces
    ApiSearchResult --> ApiOutputManager : formats
```

Sources: [libpharos/apigraph.hpp:686-778](), [libpharos/apigraph.hpp:382-512](), [libpharos/apigraph.hpp:590-654]()

#### ApiGraph

The `ApiGraph` class is the core data structure that represents the API call graph for a binary. It's responsible for:
- Building the control flow graph of API calls
- Managing connections between function components
- Providing search functionality through its embedded `ApiSearchExecutor`

The graph construction process is implemented in `ApiGraph::Build()`.

Sources: [libpharos/apigraph.hpp:796-856](), [libpharos/apigraph.cpp:847-860]()

#### ApiCfgComponent

Each `ApiCfgComponent` represents a function in the binary as a control flow graph (CFG) of basic blocks that may contain API calls. Components can be merged to follow function calls, creating a complete picture of API call flows across function boundaries.

Sources: [libpharos/apigraph.hpp:686-778](), [libpharos/apigraph.cpp:702-778]()

#### ApiSearchExecutor

The `ApiSearchExecutor` performs graph traversal to find sequences of API calls matching a signature. It uses a modified depth-first search algorithm that can track parameters and return values between API calls.

The search algorithm is implemented in `ApiSearchExecutor::Search()` and `ApiSearchExecutor::RunSearch()`.

Sources: [libpharos/apigraph.hpp:590-654](), [libpharos/apigraph.cpp:1061-1167](), [libpharos/apigraph.cpp:661-743]()

## API Call Graph Construction

The API call graph is constructed through several steps:

1. **Basic Block Analysis**: Identify basic blocks containing API calls
2. **Control Flow Graph Creation**: Build CFGs for each function containing API calls
3. **Cross-Reference Resolution**: Identify and resolve calls between functions
4. **Graph Merging**: Merge component graphs to follow execution paths across function boundaries

```mermaid
graph TD
    subgraph "API Graph Construction"
        Start["Start"] --> BuildXrefs["BuildXrefs()"]
        BuildXrefs --> Consolidate["ConsolidateThunks()"]
        Consolidate --> UpdateXrefs["UpdateXrefs()"]
        UpdateXrefs --> End["End"]
    end
```

Sources: [libpharos/apigraph.cpp:847-860](), [libpharos/apigraph.cpp:815-845]()

## Signature Matching Algorithm

The signature matching process is a multi-stage algorithm that traverses the API call graph:

1. **Find Starting Points**: Identify API calls matching the first API in the signature
2. **Depth-First Search**: For each starting point, perform a depth-first search to find paths matching the signature
3. **Parameter Validation**: For matches, verify that parameter constraints in the signature are satisfied
4. **Result Collection**: Collect and report all successful matches

```mermaid
graph TD
    subgraph "Signature Matching Process"
        Init["Initialize Search"] --> Find["Find Start API"]
        Find --> DFS["Depth-First Search"]
        DFS --> Check{"Match Found?"}
        Check -->|"Yes"| Update["Update Search State"]
        Check -->|"No"| Backtrack["Backtrack"]
        Update --> Complete{"Signature Complete?"}
        Complete -->|"Yes"| Save["Save Result"]
        Complete -->|"No"| DFS
        Backtrack --> Find
    end
```

The search algorithm uses exceptions to handle special cases:
- `ReachedGoalException`: Thrown when a goal API is found
- `MergeAndRestartSearchException`: Thrown when components need to be merged
- `SearchCompleteException`: Thrown when a signature is fully matched
- `AbortSearchException`: Thrown when a search needs to be terminated

Sources: [libpharos/apigraph.hpp:574-586](), [libpharos/apigraph.cpp:661-743](), [libpharos/apigraph.cpp:1061-1167]()

## Parameter Tracking

A key feature of APIAnalyzer is its ability to track parameters between API calls. This allows it to verify that the same values are used across multiple API calls, which is important for identifying complex behaviors.

Parameter tracking is implemented in the `ApiSearchExecutor::EvaluateApiMatchTable()` method, which:
1. Identifies parameters for each API call
2. Builds a map of symbolic values for these parameters
3. Verifies that constraints in the signature are satisfied

This enables tracking relationships such as:
- A handle returned by one API being used in another API
- A buffer address passed to multiple APIs
- Return values influencing subsequent API calls

Sources: [libpharos/apigraph.cpp:867-1039]()

## API Signature Format

API signatures are defined in JSON format and specify sequences of API calls to match. A signature includes:

- **name**: Identifier for the signature
- **category**: Classification of the behavior (e.g., "file_manipulation")
- **apis**: Array of API functions in sequence, each with:
  - **name**: Name of the API function
  - **params** (optional): Array of parameter constraints
  - **retval** (optional): Return value constraints

Example signature for file write operations:

```json
{
  "name": "file_write_operation",
  "category": "file_manipulation",
  "apis": [
    {
      "name": "CreateFileA",
      "params": [
        {
          "name": "filename",
          "index": 0,
          "type": "in"
        }
      ],
      "retval": {
        "name": "handle"
      }
    },
    {
      "name": "WriteFile",
      "params": [
        {
          "name": "handle",
          "index": 0,
          "type": "in"
        },
        {
          "name": "buffer",
          "index": 1,
          "type": "in"
        }
      ]
    },
    {
      "name": "CloseHandle",
      "params": [
        {
          "name": "handle",
          "index": 0,
          "type": "in"
        }
      ]
    }
  ]
}
```

This signature would match a sequence where:
1. `CreateFileA` is called, returning a handle
2. `WriteFile` is called with that same handle
3. `CloseHandle` is called with that same handle

Sources: [tools/apianalyzer/CMakeLists.txt:7-10]()

## Usage

### Command Line Interface

The APIAnalyzer is invoked from the command line:

```
apianalyzer [options] binary_file
```

### Common Options

| Option | Description |
|--------|-------------|
| `--sig-file=<file>` | Specify a file containing API signatures |
| `--output-format=<format>` | Specify the output format (text, json) |
| `--path-level=<level>` | Specify the detail level for path reporting (none, sig_path, full_path) |
| `--output-file=<file>` | Specify a file for output |
| `--config=<file>` | Specify a configuration file for the analysis |

Sources: [tools/apianalyzer/CMakeLists.txt:1-11]()

### Output Format

The output from APIAnalyzer includes:
- Matched signatures with their names and categories
- The starting address of each match
- Path information showing the execution flow
- Parameter and return value information where available

#### JSON Output Format

The JSON output is generated by the `ApiResultJsonFormatter` class and contains detailed information about each match:

```json
{
  "results": [
    {
      "signature": "file_write_operation",
      "category": "file_manipulation",
      "match_address": "0x401000",
      "path": [
        {
          "address": "0x401000",
          "function": "0x401000",
          "api": "CreateFileA",
          "is_signature": true
        },
        {
          "address": "0x401030",
          "function": "0x401000",
          "api": "WriteFile",
          "is_signature": true
        },
        {
          "address": "0x401050",
          "function": "0x401000",
          "api": "CloseHandle",
          "is_signature": true
        }
      ]
    }
  ]
}
```

Sources: [libpharos/apigraph.hpp:490-511]()

## Integration with Other Pharos Tools

APIAnalyzer works in conjunction with other Pharos tools to provide comprehensive binary analysis:

```mermaid
graph TD
    Binary["Binary Executable"] --> Pharos["Pharos Framework"]
    Pharos --> API["APIAnalyzer"]
    Pharos --> OO["OOAnalyzer"]
    Pharos --> FN["Fn2Yara"]
    Pharos --> Path["PathAnalyzer"]
    
    API -->|"API Patterns"| Analysis["Analysis Results"]
    OO -->|"Class Structure"| Analysis
    FN -->|"YARA Rules"| Analysis
    Path -->|"Execution Paths"| Analysis
```

- **OOAnalyzer**: Recover object-oriented structures while APIAnalyzer identifies behavioral patterns
- **Fn2Yara**: Generate YARA signatures that can incorporate API pattern information from APIAnalyzer
- **PathAnalyzer**: Analyze execution paths that may include API sequences identified by APIAnalyzer
- **CallAnalyzer**: Provide detailed information about function calls and parameters that can complement APIAnalyzer's API call analysis

For more information on these related tools, see:
- [OOAnalyzer Tool](#4.1)
- [Fn2Yara](#5.1)
- [PathAnalyzer](#5.3)
- [CallAnalyzer](#5.4)

Sources: [CMakeLists.txt:121-123]()

## Testing Framework

APIAnalyzer includes a comprehensive testing framework to ensure its functionality works as expected:

```mermaid
graph TD
    Test["Test Executables"] --> ApiTests["APIAnalyzer Tests"]
    ApiTests --> Test1["apitests1"]
    ApiTests --> Test2["apitests2"] 
    ApiTests --> Test3["apitests3"]
    ApiTests --> SigTest["apisigtest"]
    Test1 --> Result["Test Results"]
    Test2 --> Result
    Test3 --> Result
    SigTest --> Result
```

The tests verify different aspects of APIAnalyzer functionality:
- Basic API graph construction
- API pattern matching
- Signature parsing and validation
- Parameter tracking across API calls

Sources: [tools/apianalyzer/CMakeLists.txt:14-40]()

## Conclusion

APIAnalyzer is a powerful tool for understanding API usage patterns in binary executables. By identifying sequences of API calls and tracking parameters between them, it provides valuable insights into binary behavior without requiring source code. This makes it particularly useful for malware analysis, reverse engineering, and security research.

The combination of graph-based analysis, pattern matching, and parameter tracking capabilities makes APIAnalyzer a versatile addition to the binary analyst's toolkit in the Pharos framework.

---

# Page: PathAnalyzer

# PathAnalyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpharos/ir.cpp](libpharos/ir.cpp)
- [libpharos/spacer.cpp](libpharos/spacer.cpp)
- [libpharos/wp.cpp](libpharos/wp.cpp)
- [tools/pathanalyzer/pathanalyzer_test.cpp](tools/pathanalyzer/pathanalyzer_test.cpp)

</details>



PathAnalyzer is a static binary analysis tool in the Pharos framework that determines whether execution paths exist between two addresses in a binary. It uses symbolic execution, SMT solving, and formal verification techniques to find or prove the absence of paths between specified locations in an executable.

## Overview

PathAnalyzer uses three distinct analysis methods, each with different strengths and tradeoffs in terms of precision and performance. It integrates with the Z3 SMT solver to reason about path feasibility and find example inputs that could trigger specific program paths.

### Path Analysis Methods

```mermaid
flowchart TD
    subgraph "PathAnalyzer Components"
        Z3PS["Z3PathAnalyzer Abstract Base"]
        
        Z3PS --> PF["PathFinder (fs)"]
        Z3PS --> WP["WPPathAnalyzer (wp)"]
        Z3PS --> SA["SpacerAnalyzer (spacer)"]
        
        PF-.-|"Simple path\nfinding"|Analysis
        WP-.-|"Weakest\nprecondition"|Analysis
        SA-.-|"CHC-based\nfixed point"|Analysis
    end
    
    subgraph "Analysis Process"
        Start["Source Address"] --> Analysis["Path Analysis"]
        Analysis --> Result["Goal Address"]
        Analysis --> SMT["SMT Solver (Z3)"]
        SMT --> PathExists{Path Exists?}
        PathExists -->|"Yes"| SAT["Satisfiable (Reachable)"]
        PathExists -->|"No"| UNSAT["Unsatisfiable (Unreachable)"]
    end
```

Sources: [tools/pathanalyzer/pathanalyzer_test.cpp:87-106](), [libpharos/wp.cpp:466-496](), [libpharos/spacer.cpp:20-48]()

## Implementation Architecture

PathAnalyzer includes three different implementations for analyzing paths through a binary:

1. **PathFinder (fs)** - A simple path finder that searches for execution paths
2. **WPPathAnalyzer (wp)** - Uses weakest precondition calculation to reason about path existence
3. **SpacerAnalyzer (spacer)** - Uses Z3's SPACER constrained horn clause (CHC) engine for fixed-point path analysis

Each analyzer implements the common `Z3PathAnalyzer` interface, which provides methods for:
- Setting up a path problem between two addresses
- Solving the path problem
- Outputting the problem definition and solution

```mermaid
classDiagram
    class Z3PathAnalyzer {
        <<abstract>>
        +setup_path_problem(src_addr, tgt_addr)
        +solve_path_problem() z3::check_result
        +output_problem(stream)
        +output_solution(stream)
    }
    
    class PathFinder {
        -PharosZ3Solver solver
        +PathFinder(ds, solver)
    }
    
    class WPPathAnalyzer {
        -PharosZ3Solver solver
        -ImportRewriteSet imports
        +WPPathAnalyzer(ds, solver, imports)
    }
    
    class SpacerAnalyzer {
        -DescriptorSet ds
        -PharosZ3Solver z3
        -ImportRewriteSet import_set
        -PharosZ3Solver::Fixedpoint fp
        +SpacerAnalyzer(ds, z3, imports, engine)
    }
    
    Z3PathAnalyzer <|-- PathFinder
    Z3PathAnalyzer <|-- WPPathAnalyzer
    Z3PathAnalyzer <|-- SpacerAnalyzer
```

Sources: [tools/pathanalyzer/pathanalyzer_test.cpp:32-42](), [libpharos/wp.cpp:466-515](), [libpharos/spacer.cpp:20-48]()

## Working with Paths

PathAnalyzer works by constructing and analyzing path problems, which represent the question of whether a given target address is reachable from a source address. It handles:

1. Import function calls by using a set of predefined rules for common imports
2. Call inlining to handle interprocedural paths
3. Branch conditions and their constraints
4. Memory operations and their effects

### Path Problem Creation and Solving

The process of analyzing a path involves several steps:

```mermaid
sequenceDiagram
    participant User
    participant PA as PathAnalyzer
    participant IR as IR Generator
    participant Z3 as Z3 Solver
    
    User->>PA: setup_path_problem(src, tgt)
    PA->>IR: get_inlined_cfg(src, tgt)
    IR-->>PA: control flow graph
    
    Note over PA: Process CFG for chosen method (fs/wp/spacer)
    
    alt fs method
        PA->>Z3: Create direct path constraints
    else wp method
        PA->>Z3: Calculate weakest precondition
    else spacer method
        PA->>Z3: Create CHC fixed-point formulation
    end
    
    User->>PA: solve_path_problem()
    PA->>Z3: Query solver
    Z3-->>PA: sat/unsat/unknown
    PA-->>User: Return result
    
    User->>PA: output_problem(stream)
    PA->>User: SMT problem formulation
    
    User->>PA: output_solution(stream)
    PA->>User: Solved model or proof
```

Sources: [tools/pathanalyzer/pathanalyzer_test.cpp:223-297](), [libpharos/wp.cpp:466-515](), [libpharos/spacer.cpp:352-865]()

## Analysis Methods in Detail

### PathFinder (fs)

The basic path finder approach creates a direct set of constraints that model the program's control flow, memory operations, and conditions. It attempts to find a path through the binary from source to target by using Z3 to solve these constraints.

### WPPathAnalyzer (wp)

The weakest precondition approach works backward from the target, computing the condition under which execution would reach the target. It:

1. Starts with a post-condition that asserts the target is reached
2. Computes the weakest precondition for each statement along possible paths
3. Checks if the weakest precondition is satisfiable from the start address

```
setup_path_problem:
- Get inlined CFG between source and target addresses
- Rewrite imported calls to handle API functions
- Initialize stack pointer and remove undefined operations
- Add data blocks
- Add reached postcondition to mark the target
- Calculate weakest precondition from target back to source
- Insert into Z3 solver
```

Sources: [libpharos/wp.cpp:466-495]()

### SpacerAnalyzer (spacer)

The SPACER approach translates the path problem into a set of constrained horn clauses (CHCs) and uses Z3's SPACER engine to solve them. It:

1. Builds a call graph to identify functions between source and target
2. Encodes each basic block as a relation with pre/post conditions
3. Encodes control flow and function calls as logical rules
4. Uses SPACER to solve the system of rules

```
setup_path_problem:
- Build call graph between source and target functions
- Add a special "hit_target" variable to track whether target is reached
- Encode each function's CFG with CHC rules
- Add special rules for function calls and returns
- Create a global goal assertion using "hit_target"
- Configure Z3's SPACER engine for solving
```

Sources: [libpharos/spacer.cpp:352-837]()

## Special Handling

PathAnalyzer includes special handling for:

1. **Import Functions** - Predefined behavior for common API calls
2. **Memory Operations** - Symbolic tracking of reads and writes
3. **Symbolic Branching** - Tracking of path conditions
4. **Stack Operations** - Initialization of stack pointers
5. **Function Calls** - Inlining or summarization based on the approach

### Import Function Handling

PathAnalyzer has a predefined set of imports it can handle during analysis:

| Import Function | Purpose |
|-----------------|---------|
| `__assert_symbolic_dummy_import` | Used for symbolic assertions |
| `time`, `rand`, `random` | Random value generators |
| `_Znwm`, `_Znwj` | C++ memory allocation operators |
| `cgc_*` | Cyber Grand Challenge functions |

Sources: [tools/pathanalyzer/pathanalyzer_test.cpp:60-76]()

## Usage

PathAnalyzer is used by specifying a source address and a target address in a binary. It then determines whether the target can be reached from the source, and can optionally provide a model that demonstrates how.

The test program demonstrates how PathAnalyzer is configured and run:

1. Set up an analysis context using a descriptor set for the binary
2. Create the appropriate analyzer (fs, wp, or spacer)
3. Set up the path problem with source and target addresses
4. Solve the path problem
5. Interpret the result:
   - `z3::sat` - Path exists
   - `z3::unsat` - Path definitely doesn't exist
   - `z3::unknown` - Path existence couldn't be determined

Sources: [tools/pathanalyzer/pathanalyzer_test.cpp:223-297]()

## Integration with Pharos

PathAnalyzer integrates with the core Pharos infrastructure:

1. Uses `DescriptorSet` to access binary information
2. Uses Pharos's IR system to represent program semantics
3. Leverages the `PharosZ3Solver` for SMT solving
4. Uses the call graph and control flow graph from Pharos

PathAnalyzer can help answer questions like:
- Can a given code path be executed?
- Under what conditions might a vulnerable function be reached?
- Is there any way for a program to reach a specific error condition?
- What inputs would cause execution to reach a particular code location?

Sources: [tools/pathanalyzer/pathanalyzer_test.cpp:109-137](), [libpharos/wp.cpp:466-495](), [libpharos/spacer.cpp:20-48]()

---

# Page: CallAnalyzer

# CallAnalyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tools/ooanalyzer/ida/README.md](tools/ooanalyzer/ida/README.md)

</details>



CallAnalyzer is a tool within the Pharos static binary analysis framework designed to report static parameters to API calls in a binary program. While it serves as a practical demonstration of Pharos's capabilities in calling convention analysis, parameter analysis, and type detection, it also provides valuable insights into how a program interacts with external APIs.

For related tools that analyze API usage patterns more broadly, see [APIAnalyzer](#5.2).

## Overview and Purpose

CallAnalyzer examines binary executables to identify function calls to external APIs and determines what parameters are being passed to these calls. By leveraging Pharos's symbolic execution capabilities, CallAnalyzer can analyze both direct values and complex expressions used as function parameters, providing analysts with a clearer understanding of how the program interacts with its environment.

The tool is particularly useful for:
- Identifying the specific parameters passed to API calls
- Understanding data flow into external system interfaces
- Supporting malware analysis by revealing API usage patterns
- Aiding reverse engineering efforts where API interactions are significant

Sources: [README.md:59-65]()

## Architecture

CallAnalyzer integrates with the core components of the Pharos framework to perform its analysis. It builds upon the program descriptors, function analysis, and symbolic execution capabilities provided by libpharos.

```mermaid
graph TD
    subgraph "CallAnalyzer Tool"
        CA["CallAnalyzer Program"]
        CallSites["Call Site Identification"]
        ParamAnalysis["Parameter Analysis"]
        TypeDetection["Type Detection"]
        Report["Results Reporting"]
    end
    
    subgraph "Pharos Framework Core"
        DescriptorSet["DescriptorSet"]
        SymbolicExec["Symbolic Execution Engine"]
        ApiDict["API Dictionary"]
        FuncDescriptors["Function Descriptors"]
    end
    
    BinaryInput["Binary Executable"] --> DescriptorSet
    DescriptorSet --> CA
    CA --> CallSites
    CallSites --> ApiDict
    ApiDict --> ParamAnalysis
    ParamAnalysis --> SymbolicExec
    SymbolicExec --> TypeDetection
    TypeDetection --> Report
    FuncDescriptors --> CallSites
```

Sources: [README.md:5-9]()

## Workflow and Operation

CallAnalyzer follows a structured workflow to analyze API calls in a binary:

```mermaid
flowchart TD
    A["Binary Input"] --> B["Load Binary using ROSE"]
    B --> C["Create DescriptorSet"]
    C --> D["Identify API Calls"]
    D --> E["Build Call Site Context"]
    E --> F["Analyze Parameters"]
    F --> G["Perform Type Detection"]
    G --> H["Apply Calling Conventions"]
    H --> I["Generate Parameter Report"]
    
    subgraph "Parameter Analysis Process"
        F1["Stack Parameters"] --> F2["Register Parameters"]
        F2 --> F3["Symbolic Expression Evaluation"]
        F3 --> F4["Memory Reference Resolution"]
    end
    
    F --> F1
```

Sources: [README.md:59-65]()

## Key Features

### API Call Detection

CallAnalyzer identifies external API calls in a binary through multiple mechanisms:

- Direct function calls to imported libraries
- Analysis of indirect call targets where possible
- Correlation with known API signatures from the API dictionary

### Parameter Analysis

The tool employs several techniques to determine parameters passed to API functions:

| Mechanism | Description |
|-----------|-------------|
| Stack analysis | Examines stack offsets before function calls |
| Register tracking | Identifies register values at call sites |
| Symbolic execution | Evaluates complex expressions to determine parameter values |
| Memory dereferencing | Resolves pointers to reveal actual parameter data |

### Type Detection

CallAnalyzer attempts to infer the types of parameters passed to API calls by:

1. Consulting the API dictionary for known parameter types
2. Analyzing how the parameters are used
3. Examining the size and nature of data being passed
4. Detecting common patterns associated with specific data types

### Calling Convention Support

The tool supports analysis of various calling conventions:

- stdcall (common in Windows API)
- cdecl
- fastcall
- thiscall (for C++ member functions)
- Microsoft x64 calling convention

## Usage

CallAnalyzer is typically invoked through the command line with options to specify the target binary and control the analysis:

```
callanalyzer [OPTIONS] EXECUTABLE
```

Common options include specifying output formats, controlling the verbosity of analysis, and focusing on specific API calls of interest.

## Example Output

CallAnalyzer generates a detailed report of API calls encountered in the binary, including:

- The address of each call site
- The target API function name
- Parameters passed to each function, with type information when available
- The symbolic expressions representing complex parameter values
- Context about the calling function

## Limitations

As with other Pharos tools, CallAnalyzer has some inherent limitations:

1. Static analysis cannot always determine runtime values
2. Complex indirect calls may not be resolvable
3. Obfuscated code can limit the effectiveness of parameter analysis
4. Type inference is best-effort and may not always be accurate
5. Currently focuses primarily on common Windows APIs

## Integration with Other Pharos Tools

CallAnalyzer works well in conjunction with other Pharos tools:

- Results can complement [APIAnalyzer](#5.2) for more comprehensive API usage analysis
- Insights from [OOAnalyzer](#4.1) can improve parameter analysis for object-oriented code
- [PathAnalyzer](#5.3) can help understand the conditions under which specific API calls occur

Sources: [README.md:30-66]()

## Code Architecture

The CallAnalyzer implementation relies on several core components of the Pharos framework:

```mermaid
classDiagram
    class CallAnalyzerMain {
        +main(int argc, char* argv[])
        -analyze_calls()
        -report_results()
    }
    
    class DescriptorSet {
        +get_call_targets()
        +get_import_map()
    }
    
    class ApiCallDescriptor {
        +address
        +target_name
        +parameters
        +get_parameter_values()
    }
    
    class ParameterAnalyzer {
        +analyze_call_site()
        +resolve_parameter()
        +infer_type()
    }
    
    class SymbolicValue {
        +get_expression()
        +is_constant()
        +get_constant()
    }
    
    CallAnalyzerMain --> DescriptorSet : uses
    CallAnalyzerMain --> ApiCallDescriptor : creates
    CallAnalyzerMain --> ParameterAnalyzer : uses
    ParameterAnalyzer --> SymbolicValue : uses
```

Sources: [README.md:59-65]()