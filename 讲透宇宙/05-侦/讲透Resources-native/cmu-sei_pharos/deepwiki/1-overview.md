<!-- source: DeepWiki mcp.deepwiki.com · repo cmu-sei/pharos · page 1 Overview · fetched 2026-11-16 -->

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

