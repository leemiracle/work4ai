# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [src/caller/Cargo.toml](src/caller/Cargo.toml)
- [src/caller/src/cfg_stats.rs](src/caller/src/cfg_stats.rs)
- [src/config.json](src/config.json)
- [src/cwe_checker_lib/Cargo.toml](src/cwe_checker_lib/Cargo.toml)
- [src/cwe_checker_lib/src/checkers.rs](src/cwe_checker_lib/src/checkers.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs](src/cwe_checker_lib/src/checkers/cwe_119/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_332.rs](src/cwe_checker_lib/src/checkers/cwe_332.rs)
- [src/cwe_checker_lib/src/checkers/cwe_337.rs](src/cwe_checker_lib/src/checkers/cwe_337.rs)
- [src/cwe_checker_lib/src/checkers/cwe_476.rs](src/cwe_checker_lib/src/checkers/cwe_476.rs)
- [src/cwe_checker_lib/src/checkers/cwe_78.rs](src/cwe_checker_lib/src/checkers/cwe_78.rs)
- [src/cwe_checker_lib/src/checkers/cwe_782.rs](src/cwe_checker_lib/src/checkers/cwe_782.rs)
- [src/cwe_checker_lib/src/lib.rs](src/cwe_checker_lib/src/lib.rs)
- [src/installer/Cargo.toml](src/installer/Cargo.toml)
- [test/Cargo.toml](test/Cargo.toml)

</details>



This document provides a comprehensive overview of the cwe_checker system, a sophisticated static analysis tool designed to identify Common Weakness Enumeration (CWE) vulnerabilities in binary code. The cwe_checker primarily analyzes ELF binaries found on Linux and Unix systems, but also supports other executable formats that Ghidra can disassemble.

For detailed installation instructions, see [Installation and Setup](#1.1).
For command-line usage details, see [Command-line Usage](#1.2).
For information about the internal architecture, see [Architecture](#2).

## Purpose and Scope

The primary purpose of cwe_checker is to aid security analysts in quickly identifying potentially vulnerable code paths in binary executables without requiring access to source code. It serves as an automated analysis tool that can detect common security weaknesses defined in the [Common Weakness Enumeration](https://cwe.mitre.org/) (CWE) catalog.

Key features of cwe_checker include:

- Analysis of ELF binaries across multiple CPU architectures (x86, ARM, MIPS, PPC, and more)
- Disassembly via Ghidra into a common intermediate representation (IR)
- Advanced static analysis techniques including abstract interpretation
- Extensible plugin-based architecture for implementing new CWE checks
- Integration with other tools including Ghidra and FACT (Firmware Analysis and Comparison Tool)
- Support for bare-metal binaries and Linux kernel modules

Sources: [README.md:11-29](), [src/cwe_checker_lib/src/lib.rs:4-14]()

## System Architecture Overview

The cwe_checker follows a multi-stage pipeline architecture that processes binaries through disassembly, transforms them into an intermediate representation, applies optimization passes, performs core analyses, and executes CWE-specific checks.

### High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph Input ["Input Processing"]
        direction LR
        BinaryFile["Binary File"] --> Ghidra["Ghidra Disassembly"]
        Ghidra --> PcodeExtractor["P-Code Extraction"]
    end

    subgraph IRProcessing ["IR Processing"]
        direction LR
        PcodeExtractor --> IRGen["IR Generation"]
        IRGen --> IROptimize["IR Optimization Passes"]
    end

    subgraph CoreAnalyses ["Core Analysis Components"]
        direction TB
        CFG["Control Flow Graph"]
        CallGraph["Call Graph"]
        PointerInf["Pointer Inference"]
        StringAbs["String Abstraction"]
        FuncSig["Function Signatures"]
    end

    subgraph CWECheckers ["CWE Checkers"]
        direction TB
        Memory["Memory Safety"]
        InputValid["Input Validation"]
        Numeric["Numeric Issues"]
        Other["Other Security Checks"]
    end

    subgraph Output ["Output Formats"]
        direction TB
        CLI["CLI Output"]
        JSON["JSON Output"]
        GhidraPlugin["Ghidra Plugin"]
        FACT["FACT Integration"]
    end

    IROptimize --> CoreAnalyses
    CoreAnalyses --> CWECheckers
    CWECheckers --> Output

    Config["Configuration Files"] --> IRGen
    Config --> CWECheckers
```

Sources: [README.md:34-37](), [src/config.json:1-434]()

### Analysis Pipeline

The cwe_checker follows a defined pipeline for binary analysis:

1. **Binary Disassembly**: The input binary is disassembled using Ghidra
2. **P-Code Extraction**: Ghidra's P-Code (an intermediate representation) is extracted
3. **IR Construction**: P-Code is transformed into cwe_checker's custom IR
4. **IR Optimization**: Several optimization passes improve analysis accuracy
5. **Core Analyses**: Fundamental analyses establish a foundation for CWE checks
6. **CWE Checks**: Specific vulnerability checks are run using analysis results
7. **Output Generation**: Results are formatted for display or integration

```mermaid
flowchart LR
    Binary["Binary Input"] --> Ghidra["Ghidra Analysis"]
    Ghidra --> PCode["P-Code Extraction"]
    PCode --> IRTerm["IR Term Construction"]
    IRTerm --> IRPasses["IR Optimization Passes"]
    
    subgraph IRPasses
        direction TB
        DeadBlock["Dead Block Elimination"]
        ExprProp["Expression Propagation"]
        TrivialExpr["Trivial Expression Substitution"]
        DeadVar["Dead Variable Elimination"]
        CtrlFlow["Control Flow Propagation"]
        StackAlign["Stack Pointer Alignment"]
    end
    
    IRPasses --> CoreAnalysis["Core Analyses"]
    CoreAnalysis --> CWECheckers["CWE Checkers"]
    CWECheckers --> Results["Results Generation"]
```

Sources: [CHANGES.md:4-13](), [src/cwe_checker_lib/src/lib.rs:67-75]()

## Intermediate Representation

The cwe_checker uses a custom intermediate representation (IR) to enable analysis across different CPU architectures. This IR is structure-oriented and represents a program as a collection of terms and their relationships.

```mermaid
classDiagram
    Project *-- Program
    Program *-- "many" Sub
    Program *-- "many" ExternSymbol
    Sub *-- "many" Blk
    Blk *-- "many" Def
    Blk *-- "many" Jmp
    Term -- Tid
    
    class Project {
        +Program program
        +String cpu_architecture
        +Map~String, CallingConvention~ calling_conventions
    }
    
    class Program {
        +Map~Tid, Sub~ subs
        +Map~Tid, ExternSymbol~ extern_symbols
        +Set~Tid~ entry_points
    }
    
    class Term {
        +Tid tid
        +T term
    }
    
    class Sub {
        +String name
        +List~Blk~ blocks
        +Option~String~ calling_convention
    }
    
    class Blk {
        +List~Def~ defs
        +List~Jmp~ jmps
    }
    
    class Def {
        +Var variable
        +Expression value
    }
    
    class Jmp {
        +Branch|BranchInd
        +Call|CallInd
        +Return
    }
```

The IR has the following key components:

- **Project**: Top-level container with program information and architecture
- **Program**: Collection of subroutines and external symbols
- **Sub**: Represents a function with a collection of blocks
- **Blk**: Basic block containing a sequence of definitions and jumps
- **Def**: Variable assignments and memory operations
- **Jmp**: Control flow instructions like calls, branches, and returns
- **Tid**: Unique identifiers for terms

Sources: [src/cwe_checker_lib/src/intermediate_representation](), [src/cwe_checker_lib/src/lib.rs:72]()

## Core Analyses

The cwe_checker implements several fundamental analyses that form the foundation for specific CWE checks:

### Pointer Inference

Pointer Inference is a core static analysis that tracks where pointers may point to throughout program execution. It uses abstract interpretation to determine possible memory targets for each pointer and tracks allocation/deallocation operations.

### String Abstraction

The String Abstraction analysis tracks string values and operations throughout the program. It is essential for detecting issues like command injection (CWE-78) and format string vulnerabilities (CWE-134).

### Function Signatures

Function Signature analysis identifies function parameter types and return values. It helps in understanding cross-function interactions and propagating analysis information across function boundaries.

```mermaid
flowchart TD
    subgraph Analyses
        PointerInference["Pointer Inference"]
        StringAbstraction["String Abstraction"]
        FunctionSignature["Function Signature Analysis"]
    end
    
    subgraph AbstractDomains
        IntervalDomain["Interval Domain"]
        BitvectorDomain["Bitvector Domain"]
        DataDomain["Data Domain"]
        CharacterDomain["Character Inclusion Domain"]
    end
    
    subgraph GraphAnalyses
        CFG["Control Flow Graph"]
        CallGraph["Call Graph"]
        IntraproceduralCFG["Intraprocedural CFG"]
    end
    
    PointerInference --> DataDomain
    PointerInference --> IntervalDomain
    PointerInference --> CFG
    
    StringAbstraction --> CharacterDomain
    StringAbstraction --> CFG
    
    FunctionSignature --> CFG
    FunctionSignature --> CallGraph
    
    AbstractDomains --> Analyses
    GraphAnalyses --> Analyses
```

Sources: [src/cwe_checker_lib/src/analysis](), [CHANGES.md:20-22](), [src/cwe_checker_lib/src/checkers/cwe_78.rs:14-23]()

## CWE Checkers

The cwe_checker implements a variety of checks for different Common Weakness Enumeration (CWE) categories. Each check is implemented as a module that uses the results from the core analyses to identify potential vulnerabilities.

### Available CWE Checks

| CWE ID | Vulnerability | Description |
|--------|---------------|-------------|
| CWE-78 | OS Command Injection | Detects improper neutralization of special elements in OS commands |
| CWE-119 | Buffer Overflow | Detects operations that might read or write outside buffer boundaries |
| CWE-134 | Format String Vulnerability | Identifies uncontrolled format strings that could be exploited |
| CWE-190 | Integer Overflow | Detects arithmetic that could lead to integer overflows |
| CWE-215 | Information Exposure | Identifies debug information exposure in production binaries |
| CWE-252 | Unchecked Return Value | Detects when critical function return values are not checked |
| CWE-332 | Insufficient Entropy in PRNG | Identifies weak random number generation |
| CWE-337 | Predictable Seed in PRNG | Detects predictable seeds used for random number generation |
| CWE-367 | TOCTOU Race Condition | Identifies time-of-check to time-of-use vulnerabilities |
| CWE-416 | Use After Free | Detects memory accesses after freeing memory |
| CWE-476 | NULL Pointer Dereference | Identifies potential NULL pointer dereferences |
| CWE-789 | Memory Allocation with Excessive Size | Detects abnormally large memory allocations |

```mermaid
flowchart TD
    subgraph CoreAnalyses
        PointerInf["Pointer Inference"]
        StringAbs["String Abstraction"]
        FuncSig["Function Signatures"]
    end
    
    subgraph MemorySafety ["Memory Safety Checks"]
        CWE119["CWE-119: Buffer Overflow"]
        CWE416["CWE-416: Use After Free"]
        CWE476["CWE-476: NULL Pointer Dereference"]
        CWE789["CWE-789: Excessive Allocation"]
    end
    
    subgraph InputValidation ["Input Validation Checks"]
        CWE78["CWE-78: Command Injection"]
        CWE134["CWE-134: Format String"]
    end
    
    subgraph NumericIssues ["Numeric Issues"]
        CWE190["CWE-190: Integer Overflow"]
    end
    
    subgraph OtherChecks ["Other Security Checks"]
        CWE215["CWE-215: Info Exposure"]
        CWE252["CWE-252: Unchecked Return"]
        CWE332["CWE-332: Insufficient Entropy"]
        CWE337["CWE-337: Predictable Seed"]
        CWE367["CWE-367: TOCTOU"]
    end
    
    PointerInf --> MemorySafety
    StringAbs --> InputValidation
    FuncSig --> OtherChecks
    
    PointerInf --> NumericIssues
```

Sources: [src/cwe_checker_lib/src/checkers.rs:16-33](), [README.md:105-127](), [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs:1-76](), [src/cwe_checker_lib/src/checkers/cwe_476.rs:1-123]()

### Checker Implementation

Each checker follows a common pattern:
1. Receive analysis results from the core analyses
2. Apply CWE-specific logic to identify vulnerabilities
3. Generate appropriate warnings with context information

For example, the CWE-78 (OS Command Injection) checker:
- Uses the String Abstraction analysis to identify strings passed to system calls
- Checks if those strings might contain unsanitized, user-controlled data
- Flags potential command injection vulnerabilities in the output

Sources: [src/cwe_checker_lib/src/checkers/cwe_78.rs:72-146](), [src/cwe_checker_lib/src/checkers/cwe_332.rs:44-74](), [src/cwe_checker_lib/src/checkers/cwe_337.rs:60-123]()

## Integration and Output

The cwe_checker can be integrated into various workflows and provides multiple output formats:

### Command-Line Interface

The primary interface is through the command-line, where users can analyze binaries directly:

```
cwe_checker BINARY [OPTIONS]
```

Options include:
- `--json`: Output results in JSON format
- `--quiet`: Suppress logging output
- `--config=FILE`: Use a custom configuration file
- `--bare-metal-config=FILE`: Use a configuration for bare-metal binaries

### Ghidra Integration

A Ghidra plugin allows for visualizing cwe_checker results directly in the Ghidra disassembler:

```mermaid
flowchart LR
    cwe_checker["cwe_checker Analysis"] --> JSONOutput["JSON Output"]
    JSONOutput --> GhidraScript["Ghidra Python Script"]
    GhidraScript --> Annotations["Ghidra Annotations"]
    Annotations --> CodeView["Enhanced Code View"]
```

The Ghidra plugin parses the JSON output and adds bookmarks and comments to the disassembly view, making it easier to navigate to and understand the detected vulnerabilities.

### FACT Integration

FACT (Firmware Analysis and Comparison Tool) includes a cwe_checker plugin that allows running the analysis as part of a firmware analysis workflow.

Sources: [README.md:61-79](), [src/cwe_checker_lib/src/lib.rs:16-48](), [README.md:131-140]()

## Configuration

The cwe_checker is highly configurable through JSON configuration files:

- `config.json`: Main configuration file for user-space programs
- `lkm_config.json`: Configuration for Linux kernel modules
- Bare-metal configuration files (e.g., `bare_metal/stm32f407vg.json`)

These files allow customizing:
- Function symbols to analyze for each CWE check
- Threshold values for certain checks
- Implementation-specific parameters

For example, the CWE-78 checker can be configured with a list of system functions to check:

```json
"CWE78": {
  "system_symbols": [
    "system"
  ]
}
```

Similarly, memory allocation checks can be configured with appropriate thresholds:

```json
"CWE789": {
  "stack_threshold": 7500,
  "heap_threshold": 1000000,
  "symbols": [
    "malloc",
    "calloc",
    "realloc",
    "xmalloc"
  ]
}
```

Sources: [src/config.json:1-434](), [README.md:79-87](), [src/cwe_checker_lib/src/checkers/cwe_78.rs:66-69]()

## Special Use Cases

### Linux Kernel Modules

The cwe_checker provides specialized support for analyzing Linux Kernel Modules (LKMs) with a subset of the available CWE checks. It automatically recognizes LKM files and uses a dedicated configuration file.

### Bare-Metal Binaries

For firmware and bare-metal applications, the cwe_checker offers support through special configuration files that define memory layouts and hardware-specific information.

Sources: [README.md:83-97](), [src/cwe_checker_lib/src/lib.rs:33-47](), [src/cwe_checker_lib/src/checkers.rs:10-14]()

## Summary

The cwe_checker is a sophisticated static analysis tool that leverages Ghidra's disassembly capabilities and implements advanced program analysis techniques to detect common security vulnerabilities in binary code. By using a custom intermediate representation and a suite of core analyses, it provides valuable insights for security analysts working with binary executables across multiple architectures.

For more details on specific components, see:
- [Architecture](#2) for deeper technical details
- [Intermediate Representation](#2.1) for IR structure
- [CWE Checkers](#3) for vulnerability detection approaches
- [Command-line Usage](#1.2) for practical usage examples

Sources: [README.md:142-150](), [src/cwe_checker_lib/src/lib.rs:62-66]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/acceptance-tests.yml](.github/workflows/acceptance-tests.yml)
- [.github/workflows/codestyle_checks.yml](.github/workflows/codestyle_checks.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [CHANGES.md](CHANGES.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [Cargo.lock](Cargo.lock)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [src/caller/Cargo.toml](src/caller/Cargo.toml)
- [src/caller/src/cfg_stats.rs](src/caller/src/cfg_stats.rs)
- [src/config.json](src/config.json)
- [src/cwe_checker_lib/Cargo.toml](src/cwe_checker_lib/Cargo.toml)
- [src/cwe_checker_lib/src/checkers.rs](src/cwe_checker_lib/src/checkers.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs](src/cwe_checker_lib/src/checkers/cwe_119/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_332.rs](src/cwe_checker_lib/src/checkers/cwe_332.rs)
- [src/cwe_checker_lib/src/checkers/cwe_337.rs](src/cwe_checker_lib/src/checkers/cwe_337.rs)
- [src/cwe_checker_lib/src/checkers/cwe_476.rs](src/cwe_checker_lib/src/checkers/cwe_476.rs)
- [src/cwe_checker_lib/src/checkers/cwe_78.rs](src/cwe_checker_lib/src/checkers/cwe_78.rs)
- [src/cwe_checker_lib/src/checkers/cwe_782.rs](src/cwe_checker_lib/src/checkers/cwe_782.rs)
- [src/cwe_checker_lib/src/lib.rs](src/cwe_checker_lib/src/lib.rs)
- [src/installer/Cargo.toml](src/installer/Cargo.toml)
- [test/Cargo.toml](test/Cargo.toml)
- [test/lkm_samples/build.sh](test/lkm_samples/build.sh)

</details>



This document provides comprehensive instructions for installing and configuring the cwe_checker tool, a static analysis suite designed to detect common vulnerability patterns in binary files. For information about the overall functionality and capabilities of the tool, see [Overview](#1). For details on using the tool after installation, see [Command-line Usage](#1.2).

## Installation Methods Overview

The cwe_checker project supports three installation methods, each suited for different user needs:

```mermaid
flowchart TD
    subgraph "Installation Methods"
        Docker["Docker Container"]
        Local["Native Installation"]
        Nix["Nix Flakes"]
    end

    subgraph "Runtime Components"
        Executable["cwe_checker Executable"]
        Config["Configuration Files"]
        Ghidra["Ghidra Integration"]
    end

    Docker --> Executable
    Local --> Executable
    Nix --> Executable
    
    Executable --> Config
    Executable --> Ghidra
    
    Config --> StandardConfig["config.json"]
    Config --> LKMConfig["lkm_config.json"]
    Config --> BareMetalConfig["bare_metal configs"]
```

Sources: [README.md:35-51](), [Dockerfile:1-46]()

## Prerequisites

Before installing cwe_checker locally, ensure you have the following prerequisites:

| Requirement | Minimum Version | Purpose |
|-------------|----------------|-------|
| Rust        | 1.82           | Required for compiling the cwe_checker code |
| Ghidra      | 10.2           | Required for binary disassembly and analysis |

Sources: [README.md:55-56](), [src/cwe_checker_lib/Cargo.toml:6](), [src/caller/Cargo.toml:6]()

## Docker Installation (Recommended)

Using Docker is the simplest way to install and run cwe_checker, as it eliminates the need to manage dependencies manually.

### Using Prebuilt Docker Images

Official Docker images are available from the Github container registry:

```bash
# Latest development version (master branch)
docker pull ghcr.io/fkie-cad/cwe_checker:latest

# Latest stable release
docker pull ghcr.io/fkie-cad/cwe_checker:stable

# Specific version (e.g., v0.9)
docker pull ghcr.io/fkie-cad/cwe_checker:v0.9
```

It's recommended to use stable releases as improvements between versions can be significant.

Sources: [README.md:37-43]()

### Building Docker Images Locally

To build the Docker image yourself:

```bash
docker build -t cwe_checker .
```

This approach is especially useful for building native Docker images for ARM-based systems (e.g., newer Apple Macs), as the prebuilt Docker images are currently only x86-based.

Sources: [README.md:45-50](), [Dockerfile:1-46]()

## Native Installation

For a native installation, you need to have both Rust (≥ 1.82) and Ghidra (≥ 10.2) installed.

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/fkie-cad/cwe_checker.git
   cd cwe_checker
   ```

2. Build and install:
   ```bash
   make all GHIDRA_PATH=/path/to/ghidra_folder
   ```

If you omit the `GHIDRA_PATH` argument, the installer will search your filesystem for a local Ghidra installation.

Sources: [README.md:52-59](), [Makefile:1-7]()

## Installation with Nix Flakes

If you use Nix flakes, you can run cwe_checker directly without explicit installation:

```bash
nix run github:fkie-cad/cwe_checker -- BINARY
```

Sources: [README.md:75-78]()

## Configuration Files

The cwe_checker tool uses several configuration files to control its behavior:

1. **Standard Configuration**: `src/config.json` - Controls general behavior of the tool and CWE checks
2. **Linux Kernel Module Configuration**: `src/lkm_config.json` - Used when analyzing Linux kernel modules
3. **Bare Metal Configuration**: Example at `bare_metal/stm32f407vg.json` for analyzing bare-metal binaries

To use a custom configuration file, provide the `--config` flag:

```bash
cwe_checker --config=path/to/custom_config.json BINARY
```

For bare-metal binary analysis, use:

```bash
cwe_checker --bare-metal-config=path/to/config.json BINARY
```

Sources: [README.md:79-97](), [src/config.json:1-436](), [src/cwe_checker_lib/src/lib.rs:39-47]()

## System Integration

The following diagram shows how cwe_checker integrates with Ghidra and processes binaries:

```mermaid
flowchart LR
    BinaryFile["Binary File"] --> cwe_checker["cwe_checker\nExecutable"]
    
    subgraph "Core Components"
        cwe_checker --> GhidraDisasm["Ghidra\nDisassembly"]
        GhidraDisasm --> PcodeExtractor["P-Code\nExtractor"]
        PcodeExtractor --> IRGen["Intermediate\nRepresentation"]
        IRGen --> Analysis["Analysis\nModules"]
        Analysis --> CWECheckers["CWE\nCheckers"]
    end
    
    CWECheckers --> Results["Analysis\nResults"]
    
    Config["Configuration Files"] -.- cwe_checker
    Config -.- CWECheckers
```

Sources: [README.md:11-21](), [src/cwe_checker_lib/src/lib.rs:11-16]()

## Installation Verification

To verify your installation is working correctly:

### For Docker Installation

```bash
docker run --rm -v /bin/echo:/input ghcr.io/fkie-cad/cwe_checker /input
```

### For Native Installation

```bash
cwe_checker /bin/echo
```

Both commands should analyze the `/bin/echo` binary and produce output showing detected CWEs.

Sources: [README.md:67-74]()

## Docker Installation Details

The Docker image uses a multi-stage build process:

1. First stage (builder):
   - Uses Rust 1.82 on Alpine 3.20
   - Builds the cwe_checker executable

2. Second stage (runtime):
   - Based on a headless Ghidra container
   - Copies the executable and configuration files
   - Configures the environment for running cwe_checker

The container's file structure is:

```
/home/cwe/
├── cwe_checker (main executable)
├── .config/
│   └── cwe_checker/
│       ├── config.json
│       ├── lkm_config.json
│       └── ghidra.json
└── .local/share/
    └── cwe_checker/
        └── ghidra/
            └── p_code_extractor/
```

Sources: [Dockerfile:1-46]()

## Testing Infrastructure

To run the test suite and ensure everything is working correctly:

```bash
# Compile test files (requires Docker)
make compile_test_files

# Run tests
make test
```

This compiles test binaries using cross-compilation in Docker and runs the acceptance tests.

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        TestCompile["make compile_test_files"]
        TestRun["make test"]
        
        TestCompile --> DockerCross["Docker Cross-Compilation"]
        DockerCross --> TestBinaries["Test Binaries"]
        TestBinaries --> TestRun
        TestRun --> TestResults["Test Results"]
    end
    
    subgraph "Test Components"
        ArtificialSamples["Artificial Samples\n(test/artificial_samples)"]
        LKMSamples["LKM Samples\n(test/lkm_samples)"]
        AcceptanceTests["Acceptance Tests"]
    end
    
    TestCompile --> ArtificialSamples
    TestCompile --> LKMSamples
    ArtificialSamples --> TestRun
    LKMSamples --> TestRun
    TestRun --> AcceptanceTests
```

Sources: [Makefile:8-28](), [test/Cargo.toml:1-13](), [.github/workflows/acceptance-tests.yml:1-62](), [test/lkm_samples/build.sh:1-19]()

## Troubleshooting Common Issues

1. **Ghidra Path Issues**: If the installer can't find Ghidra, explicitly specify the path with `GHIDRA_PATH`.

2. **Docker Permission Issues**: Ensure your user has permission to run Docker commands. You might need to add your user to the Docker group: `sudo usermod -aG docker $USER`.

3. **Missing Dependencies**: When building locally, ensure all dependencies are installed including the Rust toolchain (1.82+) and Ghidra (10.2+).

4. **Testing Failures**: If tests fail, ensure you've built the test binaries correctly with `make compile_test_files`.

Sources: [README.md:55-59](), [.github/workflows/unit-tests.yml:1-25](), [.github/workflows/codestyle_checks.yml:1-63]()

---

# Page: Command-line Usage

# Command-line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [src/caller/Cargo.toml](src/caller/Cargo.toml)
- [src/caller/src/cfg_stats.rs](src/caller/src/cfg_stats.rs)
- [src/caller/src/main.rs](src/caller/src/main.rs)
- [src/cwe_checker_lib/Cargo.toml](src/cwe_checker_lib/Cargo.toml)
- [src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs](src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs)
- [src/cwe_checker_lib/src/ghidra_pcode/ir_passes/fn_start_blocks.rs](src/cwe_checker_lib/src/ghidra_pcode/ir_passes/fn_start_blocks.rs)
- [src/cwe_checker_lib/src/pipeline/mod.rs](src/cwe_checker_lib/src/pipeline/mod.rs)
- [src/cwe_checker_lib/src/utils/debug.rs](src/cwe_checker_lib/src/utils/debug.rs)
- [src/cwe_checker_lib/src/utils/ghidra.rs](src/cwe_checker_lib/src/utils/ghidra.rs)
- [src/cwe_checker_lib/src/utils/mod.rs](src/cwe_checker_lib/src/utils/mod.rs)
- [src/installer/Cargo.toml](src/installer/Cargo.toml)
- [test/Cargo.toml](test/Cargo.toml)

</details>



This page documents the command-line interface of the cwe_checker tool, including all available options, flags, and usage examples. The cwe_checker is designed to analyze binary files for potential security vulnerabilities through static analysis. This page focuses specifically on how to invoke the tool from the command line and configure its behavior through command-line arguments. For information about installation and setup, see [Installation and Setup](#1.1), and for integration with other tools, see [Integration with Other Tools](#1.3).

## Basic Usage

The cwe_checker takes a binary file as input, performs static analysis to identify potential vulnerabilities, and outputs warnings corresponding to Common Weakness Enumeration (CWE) categories.

### Basic Command Formats

Depending on your installation method, you can invoke cwe_checker using one of these forms:

```
# Docker installation
docker run --rm -v /PATH/TO/BINARY:/input ghcr.io/fkie-cad/cwe_checker /input

# Local installation
cwe_checker BINARY

# Using Nix flakes
nix run github:fkie-cad/cwe_checker -- BINARY
```

Sources: [README.md:68-78]()

## Command-Line Options

The cwe_checker provides various command-line options to control its behavior. Below is a complete list of supported options:

| Option | Description |
|--------|-------------|
| `<binary>` | Path to the binary file to analyze (required unless `--module-versions` is specified) |
| `--config`, `-c <file>` | Path to a custom configuration file to use instead of the standard one |
| `--out`, `-o <file>` | Write results to a file instead of stdout |
| `--partial`, `-p <modules>` | Specify a comma-separated list of checks to run (e.g., 'CWE332,CWE476,CWE782') |
| `--json`, `-j` | Generate JSON output |
| `--quiet`, `-q` | Do not print log messages (useful when using JSON output) |
| `--verbose`, `-v` | Print additional debug log messages |
| `--statistics` | Include analysis statistics in log messages |
| `--bare-metal-config <file>` | Path to configuration file for analyzing bare-metal binaries |
| `--module-versions` | Print version numbers of all available modules and exit |
| `--cfg-stats` | Print statistics about the program's control flow graph and exit |

Sources: [src/caller/src/main.rs:115-177]()

## Command Processing Flow

The following diagram illustrates how command-line arguments are processed and how they influence the analysis pipeline:

```mermaid
flowchart TD
    subgraph "Command-Line Processing"
        CmdArgs["Parse Command-Line Arguments"]
        CheckArgs["Validate Arguments"]
        LoadConfig["Load Configuration File"]
        SelectModules["Select CWE Modules to Run"]
    end

    subgraph "Analysis Pipeline"
        Disassemble["Disassemble Binary with Ghidra"]
        BuildIR["Build Intermediate Representation"]
        RunAnalyses["Run Core Analyses"]
        RunCWECheckers["Execute CWE Checkers"]
        FormatOutput["Format and Output Results"]
    end

    CmdArgs --> CheckArgs
    CheckArgs --> LoadConfig
    LoadConfig --> SelectModules
    SelectModules --> Disassemble
    
    Disassemble --> BuildIR
    BuildIR --> RunAnalyses
    RunAnalyses --> RunCWECheckers
    RunCWECheckers --> FormatOutput
    
    CmdArgs -- "--config" --> LoadConfig
    CmdArgs -- "--partial" --> SelectModules
    CmdArgs -- "--bare-metal-config" --> Disassemble
    CmdArgs -- "--json/--out" --> FormatOutput
    CmdArgs -- "--verbose/--quiet" --> FormatOutput
    CmdArgs -- "--statistics" --> RunAnalyses
```

Sources: [src/caller/src/main.rs:206-387](), [src/pipeline/mod.rs:1-57]()

## Binary Analysis Modes

The cwe_checker supports three main analysis modes, each with specific command-line options:

### 1. Standard Mode

The default analysis mode for analyzing regular ELF binaries like executable files and shared libraries.

```
cwe_checker /path/to/binary
```

### 2. Linux Kernel Module (LKM) Analysis

The cwe_checker can analyze Linux Kernel Modules with a subset of checks. It automatically detects LKM binaries and uses a special configuration file.

```
cwe_checker /path/to/kernel_module.ko
```

Sources: [README.md:83-86](), [src/caller/src/main.rs:265-268]()

### 3. Bare-Metal Binary Analysis

For analyzing firmware binaries that run directly on hardware without an operating system:

```
cwe_checker --bare-metal-config /path/to/config.json /path/to/firmware.bin
```

Sources: [README.md:90-96]()

The bare metal configuration specifies details like memory layout and processor architecture. An example can be found at `bare_metal/stm32f407vg.json`.

## Relationship Between Command-Line Options and System Components

```mermaid
graph LR
    subgraph "Command-Line Options"
        BIN["binary"]
        CFG["--config"]
        OUT["--out"]
        JSON["--json"]
        QUIET["--quiet"]
        VERB["--verbose"]
        PART["--partial"]
        STATS["--statistics"]
        BMC["--bare-metal-config"]
        MODVER["--module-versions"]
        DEBUG["--debug"]
    end

    subgraph "System Components"
        GHI["Ghidra Disassembler"]
        IR["IR Generation"]
        PI["Pointer Inference"]
        STR["String Abstraction"]
        FUNC["Function Signatures"]
        CWEM["CWE Modules"]
        OUTFMT["Output Formatter"]
    end

    BIN --> GHI
    CFG --> CWEM
    OUT --> OUTFMT
    JSON --> OUTFMT
    QUIET --> OUTFMT
    VERB --> OUTFMT
    PART --> CWEM
    STATS --> PI
    BMC --> GHI
    DEBUG --> IR
    MODVER --> CWEM
    
    GHI --> IR
    IR --> PI
    IR --> STR
    IR --> FUNC
    PI --> CWEM
    STR --> CWEM
    FUNC --> CWEM
    CWEM --> OUTFMT
```

Sources: [src/caller/src/main.rs:226-346]()

## Configuring Analysis

### Available CWE Checks

cwe_checker implements various security checks. You can select specific checks using the `--partial` flag. Available checks include:

| Check | Description |
|-------|-------------|
| CWE78 | OS Command Injection (disabled by default) |
| CWE119 | Buffer Overflow |
| CWE134 | Use of Externally-Controlled Format String |
| CWE190 | Integer Overflow or Wraparound |
| CWE215 | Information Exposure Through Debug Info |
| CWE243 | Creation of chroot Jail Without Changing Working Directory |
| CWE332 | Insufficient Entropy in PRNG |
| CWE337 | Predictable Seed in PRNG |
| CWE367 | Time-of-check Time-of-use Race Condition |
| CWE416 | Use After Free |
| CWE426 | Untrusted Search Path |
| CWE467 | Use of sizeof() on a Pointer Type |
| CWE476 | NULL Pointer Dereference |
| CWE560 | Use of umask() with chmod-style Argument |
| CWE676 | Use of Potentially Dangerous Function |
| CWE782 | Exposed IOCTL with Insufficient Access Control |
| CWE789 | Memory Allocation with Excessive Size Value |

Sources: [README.md:107-125]()

To run only specific checks:

```
cwe_checker --partial CWE119,CWE476 /path/to/binary
```

### Custom Configuration Files

You can provide a custom configuration file using the `--config` option:

```
cwe_checker --config=/path/to/custom_config.json /path/to/binary
```

The configuration file controls the behavior of individual checks, including function signatures, thresholds, and other parameters. The default configuration is located at `src/config.json`.

Sources: [README.md:79-81]()

## Output Options

### Output Formats

cwe_checker supports multiple output formats and destinations:

1. **Default text output** to stdout
2. **JSON output** with the `--json` flag
3. **File output** with the `--out` option

Example for JSON output to a file:

```
cwe_checker --json --out=results.json /path/to/binary
```

Combine with `--quiet` to suppress log messages when using JSON output:

```
cwe_checker --json --quiet --out=results.json /path/to/binary
```

Sources: [src/caller/src/main.rs:356-384]()

### Verbosity Control

Control the verbosity of output with these options:

- `--quiet`: Suppress all log messages
- `--verbose`: Include additional debug information
- `--statistics`: Include analysis statistics in the output

## Advanced Analysis Features

### Detailed Architecture Analysis

The following diagram shows how command-line options influence specific analysis components:

```mermaid
flowchart TD
    subgraph "Command-Line Options"
        Binary["binary: Path to executable"]
        Config["--config: Custom configuration"]
        PartialRun["--partial: Selected checks"]
        BareMetalCfg["--bare-metal-config: Hardware config"]
    end

    subgraph "Analysis Setup"
        GhidraDisasm["Ghidra Disassembly"]
        PcodeExtr["P-Code Extraction"]
        IRGen["IR Generation"]
        OptPasses["Optimization Passes"]
    end

    subgraph "Core Analyses"
        FuncSig["Function Signatures Analysis"]
        PointerInf["Pointer Inference Analysis"]
        StringAbs["String Abstraction Analysis"]
    end

    subgraph "CWE Checkers"
        MemSafety["Memory Safety Checks"]
        InputValid["Input Validation Checks"]
        NumericChecks["Numeric Checks"]
        OtherChecks["Other Security Checks"]
    end

    Binary --> GhidraDisasm
    BareMetalCfg --> GhidraDisasm
    GhidraDisasm --> PcodeExtr
    PcodeExtr --> IRGen
    IRGen --> OptPasses
    
    OptPasses --> FuncSig
    FuncSig --> PointerInf
    PointerInf --> StringAbs
    
    StringAbs --> MemSafety
    StringAbs --> InputValid
    PointerInf --> MemSafety
    PointerInf --> NumericChecks
    
    Config --> PointerInf
    Config --> StringAbs
    Config --> CWE Checkers
    PartialRun --> CWE Checkers
```

Sources: [src/caller/src/main.rs:289-332](), [src/pipeline/mod.rs:1-57]()

### Process Flow from Binary to Results

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command-Line Interface"
    participant Ghidra as "Ghidra Disassembler"
    participant IR as "IR Generator"
    participant Analysis as "Core Analyses"
    participant Checkers as "CWE Checkers"
    participant Output as "Output Formatter"
    
    User->>CLI: cwe_checker [options] binary
    CLI->>Ghidra: Disassemble binary
    Ghidra->>IR: Extract P-code
    IR->>IR: Optimize IR
    IR->>Analysis: Build CFG
    Analysis->>Analysis: Function Signatures
    Analysis->>Analysis: Pointer Inference
    Analysis->>Analysis: String Abstraction
    Analysis->>Checkers: Run selected CWE checks
    Checkers->>Output: Generate warnings
    Output->>User: Display results (text/JSON)
```

Sources: [src/caller/src/main.rs:207-386]()

## Troubleshooting

### Common Issues

1. **Ghidra Execution Failed**: Use the `--verbose` flag to see detailed error messages from Ghidra
   ```
   cwe_checker --verbose /path/to/binary
   ```

2. **Specific Check Hangs**: Some checks (like CWE78) may consume excessive resources on large binaries. Use `--partial` to exclude these:
   ```
   cwe_checker --partial CWE119,CWE416,CWE476 /path/to/binary
   ```

3. **Configuration Issues**: Confirm paths to configuration files are correct:
   ```
   cwe_checker --config=/absolute/path/to/config.json /path/to/binary
   ```

Sources: [src/utils/ghidra.rs:140-151](), [src/caller/src/main.rs:389-405]()

## Examples

### Basic Vulnerability Scan
```
cwe_checker /path/to/binary
```

### Focused Analysis with Specific Checks
```
cwe_checker --partial CWE476,CWE416 /path/to/binary
```

### JSON Output for Integration with Other Tools
```
cwe_checker --json --quiet --out=results.json /path/to/binary
```

### Bare-Metal Firmware Analysis
```
cwe_checker --bare-metal-config config.json --out=results.txt /path/to/firmware.bin
```

### Display Module Versions
```
cwe_checker --module-versions
```

Sources: [README.md:61-81](), [src/caller/src/main.rs:228-235]()

---

# Page: Integration with Other Tools

# Integration with Other Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [src/caller/Cargo.toml](src/caller/Cargo.toml)
- [src/caller/src/cfg_stats.rs](src/caller/src/cfg_stats.rs)
- [src/cwe_checker_lib/Cargo.toml](src/cwe_checker_lib/Cargo.toml)
- [src/ghidra/p_code_extractor/PcodeExtractor.java](src/ghidra/p_code_extractor/PcodeExtractor.java)
- [src/installer/Cargo.toml](src/installer/Cargo.toml)
- [test/Cargo.toml](test/Cargo.toml)

</details>



This page documents how to integrate `cwe_checker` with other security analysis tools and frameworks. The `cwe_checker` provides several integration points that allow it to fit into larger analysis pipelines and enhance the capabilities of other reverse engineering tools. This page covers officially supported integrations with Ghidra and FACT (Firmware Analysis and Comparison Tool), as well as guidelines for creating custom integrations using the JSON output format.

For information about general command-line usage, see [Command-line Usage](#1.2). For information about the internal architecture of `cwe_checker`, see [Architecture](#2).

## Ghidra Integration

The `cwe_checker` comes with a Ghidra plugin that visualizes the analysis results directly within the Ghidra disassembler. This integration allows security analysts to see potential vulnerabilities in the context of the disassembled code, making manual verification more efficient.

### Installation and Setup

The Ghidra plugin is located in the `ghidra_plugin` directory of the `cwe_checker` repository. To use it:

1. Run `cwe_checker` on your binary with the `--json` flag to generate JSON output
2. In Ghidra, select **Script Manager** (from the Window menu)
3. Click the "Script Directories" button (folder icon) and add the `ghidra_plugin` directory
4. Find `cwe_checker_ghidra_plugin.py` in the script list
5. Right-click the script and select "Run"
6. When prompted, select the JSON file generated by `cwe_checker`

### How It Works

The plugin parses the JSON output generated by `cwe_checker` and adds comments and bookmarks in Ghidra's disassembly view at the relevant addresses where vulnerabilities were detected. This creates a visual mapping between `cwe_checker`'s findings and the actual code in Ghidra.

```mermaid
flowchart LR
    subgraph "cwe_checker Pipeline"
        Binary["Binary File"]
        Analysis["cwe_checker Analysis"]
        JSON["JSON Results"]
        Binary --> Analysis
        Analysis --> JSON
    end

    subgraph "Ghidra Environment"
        GhidraImport["Binary Import"]
        Plugin["cwe_checker_ghidra_plugin.py"]
        Annotations["Code Annotations"]
        GhidraImport --> Plugin
        JSON --> Plugin
        Plugin --> Annotations
    end

    Binary -.-> GhidraImport
```

Sources: [README.md:131-137]()

## FACT Integration

The Firmware Analysis and Comparison Tool (FACT) is a platform for analyzing firmware packages. `cwe_checker` is integrated as a plugin within FACT, allowing automatic vulnerability detection as part of FACT's firmware analysis pipeline.

### Using cwe_checker within FACT

When FACT analyzes a firmware sample, it extracts executables from the firmware and automatically runs various analysis plugins, including `cwe_checker`. The results are then displayed in the FACT web interface, showing potential vulnerabilities identified by `cwe_checker`.

```mermaid
flowchart TD
    subgraph "FACT Platform"
        FirmwareUpload["Firmware Upload"]
        Unpacking["Unpacking"]
        FileExtraction["File Extraction"]
        Analysis["Analysis Plugins"]
        Results["Results Dashboard"]
        
        FirmwareUpload --> Unpacking
        Unpacking --> FileExtraction
        FileExtraction --> Analysis
        Analysis --> Results
    end
    
    subgraph "cwe_checker Integration"
        CWEPlugin["cwe_checker Plugin"]
        BinaryAnalysis["Binary Analysis"]
        Findings["Vulnerability Findings"]
        
        CWEPlugin --> BinaryAnalysis
        BinaryAnalysis --> Findings
    end
    
    FileExtraction -.-> CWEPlugin
    Findings -.-> Results
```

Sources: [README.md:139-141]()

## JSON Output for Custom Integrations

`cwe_checker` provides a structured JSON output format that can be used to integrate with other analysis tools or custom pipelines. This facilitates automated analysis and custom reporting solutions.

### Generating JSON Output

To generate JSON output, use the following command-line options:

```bash
cwe_checker /path/to/binary --json --out=results.json
```

or

```bash
cwe_checker /path/to/binary --json --quiet > results.json
```

The `--json` flag instructs `cwe_checker` to format the output as JSON. The `--out` option specifies the output file, while the `--quiet` option suppresses standard output so that only the JSON is written to stdout.

### JSON Output Structure

The JSON output is structured hierarchically with the following key components:

```
{
  "binary": "path/to/analyzed/binary",
  "time": "timestamp",
  "warnings": [
    {
      "name": "CWE-XXX: Description",
      "description": "Detailed description of the finding",
      "address": "0xAddress",
      "symbols": ["Affected_function", "..."],
      "other_addresses": ["0xAddress", "..."],
      "cwe_id": "CWE-XXX",
      "context": {
        ...context-specific information...
      }
    },
    ...
  ]
}
```

Some CWE checks, like the CWE-119 (Buffer Overflow) and CWE-416 (Use-After-Free) checks, include additional context information like call traces in their JSON output. This enhanced information helps with understanding and verifying the findings.

Sources: [README.md:140-141](), [CHANGES.md:46-47](), [CHANGES.md:51-52]()

## Integration System Architecture

The following diagram shows the architecture of `cwe_checker`'s integration system and how it interfaces with external tools:

```mermaid
graph TD
    subgraph "cwe_checker Core"
        Binary[("Binary Input")]
        Disassembly["Ghidra Disassembly"]
        PcodeExtraction["PcodeExtractor"]
        IR["Intermediate Representation"]
        Analysis["Analysis Pipeline"]
        CWEChecks["CWE Checks"]
        Results["Analysis Results"]
        
        Binary --> Disassembly
        Disassembly --> PcodeExtraction
        PcodeExtraction --> IR
        IR --> Analysis
        Analysis --> CWEChecks
        CWEChecks --> Results
    end
    
    subgraph "Output Formats"
        CLI["CLI Output"]
        JSON["JSON Output"]
        Stats["Analysis Statistics"]
        
        Results --> CLI
        Results --> JSON
        Results --> Stats
    end
    
    subgraph "Integration Points"
        GhidraPlugin["Ghidra Plugin"]
        FACTPlugin["FACT Plugin"]
        CustomTool["Custom Tool Integration"]
        
        JSON --> GhidraPlugin
        JSON --> FACTPlugin
        JSON --> CustomTool
        Binary -.-> GhidraPlugin
    end
```

The architecture shows how `cwe_checker` processes binary files through multiple phases and provides different output formats that can be consumed by external tools. The primary integration point is the JSON output format, which serves as a standardized interface for tools like Ghidra plugin, FACT, and custom analysis pipelines.

Sources: [README.md:130-141](), [src/ghidra/p_code_extractor/PcodeExtractor.java:34-308]()

## PcodeExtractor and External Tool Communication

The PcodeExtractor component (implemented in `PcodeExtractor.java`) plays a crucial role in tool integration by extracting P-code from binaries using Ghidra and serializing it into a format that `cwe_checker` can process:

```mermaid
sequenceDiagram
    participant Binary as "Binary File"
    participant Ghidra as "Ghidra"
    participant PcodeExt as "PcodeExtractor"
    participant JSON as "JSON Serialization"
    participant CWE as "cwe_checker Core"
    participant Results as "Analysis Results"
    participant Tools as "External Tools"
    
    Binary->>Ghidra: Disassembled in
    Ghidra->>PcodeExt: Runs as script
    PcodeExt->>PcodeExt: Extract functions, registers,<br>architecture details, etc.
    PcodeExt->>JSON: Serialize to JSON
    JSON->>CWE: Process P-code
    CWE->>CWE: Perform analysis
    CWE->>Results: Generate findings
    Results->>Tools: Consumed by
```

The PcodeExtractor performs the following key functions that enable integration:

1. Collects function information, register properties, and CPU architecture details
2. Extracts P-code for each function in the binary
3. Serializes the collected data into a JSON format
4. Outputs the JSON data to a file that can be processed by `cwe_checker`

This extraction process creates a standardized intermediate representation that enables `cwe_checker` to work with multiple architectures and integrate with other tools through a common interface.

Sources: [src/ghidra/p_code_extractor/PcodeExtractor.java:34-181]()

## Configuration and Statistics for Advanced Integrations

For more advanced integrations, `cwe_checker` provides:

1. **Configurable Checks**: Using the configuration file at `src/config.json`
2. **Control Flow Graph Statistics**: Using the `--cfg-stats` flag to extract metrics about program structure

### Control Flow Graph Statistics

The `--cfg-stats` flag generates detailed information about a program's control flow graph, which can be useful for integration with tools that perform program complexity analysis or prioritize vulnerability checks based on code structure:

```bash
cwe_checker /path/to/binary --cfg-stats
```

This generates a JSON report containing:

- Cyclomatic complexity metrics
- Control flow flattening scores
- Number of basic blocks and instructions
- External function call information

Sources: [src/caller/src/cfg_stats.rs:1-95](), [CHANGES.md:13]()

## Version Compatibility

When integrating `cwe_checker` with other tools, it's important to consider version compatibility. The table below summarizes major version changes that might affect integrations:

| Version | Key Changes Affecting Integration |
|---------|-----------------------------------|
| 0.9     | Added experimental support for Linux Kernel Modules |
| 0.7     | Generate call trace information in JSON output for CWE-119 and CWE-416 |
| 0.6     | Added support for analysis of bare-metal binaries |
| 0.5     | Switched default backend to Ghidra |
| 0.4     | Added Ghidra as an alternative backend to BAP |
| 0.3     | Added JSON support via `--json` flag |

Sources: [CHANGES.md:15-25](), [CHANGES.md:30-52](), [CHANGES.md:54-75](), [CHANGES.md:77-88](), [CHANGES.md:89-105](), [CHANGES.md:107-119]()

## Summary

`cwe_checker` provides multiple integration options to fit into existing security analysis workflows:

1. **Ghidra Integration**: Visualize findings directly within Ghidra's disassembly
2. **FACT Integration**: Automate vulnerability detection as part of firmware analysis
3. **JSON Output**: Create custom integrations with other tools using standardized output
4. **Configuration Options**: Customize analysis based on specific needs
5. **Statistics Output**: Extract program metrics for advanced analysis pipelines

By supporting these integration points, `cwe_checker` can be effectively used as a component in larger binary analysis systems, providing specialized vulnerability detection capabilities to complement other analysis tools.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [src/caller/Cargo.toml](src/caller/Cargo.toml)
- [src/caller/src/cfg_stats.rs](src/caller/src/cfg_stats.rs)
- [src/caller/src/main.rs](src/caller/src/main.rs)
- [src/config.json](src/config.json)
- [src/cwe_checker_lib/Cargo.toml](src/cwe_checker_lib/Cargo.toml)
- [src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs](src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs)
- [src/cwe_checker_lib/src/checkers.rs](src/cwe_checker_lib/src/checkers.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs](src/cwe_checker_lib/src/checkers/cwe_119/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_332.rs](src/cwe_checker_lib/src/checkers/cwe_332.rs)
- [src/cwe_checker_lib/src/checkers/cwe_337.rs](src/cwe_checker_lib/src/checkers/cwe_337.rs)
- [src/cwe_checker_lib/src/checkers/cwe_476.rs](src/cwe_checker_lib/src/checkers/cwe_476.rs)
- [src/cwe_checker_lib/src/checkers/cwe_78.rs](src/cwe_checker_lib/src/checkers/cwe_78.rs)
- [src/cwe_checker_lib/src/checkers/cwe_782.rs](src/cwe_checker_lib/src/checkers/cwe_782.rs)
- [src/cwe_checker_lib/src/ghidra_pcode/ir_passes/fn_start_blocks.rs](src/cwe_checker_lib/src/ghidra_pcode/ir_passes/fn_start_blocks.rs)
- [src/cwe_checker_lib/src/lib.rs](src/cwe_checker_lib/src/lib.rs)
- [src/cwe_checker_lib/src/pipeline/mod.rs](src/cwe_checker_lib/src/pipeline/mod.rs)
- [src/cwe_checker_lib/src/utils/debug.rs](src/cwe_checker_lib/src/utils/debug.rs)
- [src/cwe_checker_lib/src/utils/ghidra.rs](src/cwe_checker_lib/src/utils/ghidra.rs)
- [src/cwe_checker_lib/src/utils/mod.rs](src/cwe_checker_lib/src/utils/mod.rs)
- [src/installer/Cargo.toml](src/installer/Cargo.toml)
- [test/Cargo.toml](test/Cargo.toml)

</details>



This page describes the high-level architecture and analysis pipeline of the cwe_checker tool. It explains how the tool processes binary files, performs static analysis, and identifies potential vulnerabilities. For information about specific CWE checks, see [CWE Checkers](#3).

## Overview

The cwe_checker is a static analysis tool designed to detect Common Weakness Enumeration (CWE) vulnerabilities in binary executables without requiring source code. It follows a multi-stage pipeline architecture that processes binaries through disassembly, transformation, analysis, and vulnerability detection stages.

```mermaid
flowchart TD
    subgraph "Input"
        Binary["Binary File"]
    end
    
    subgraph "Disassembly Phase"
        Ghidra["Ghidra Disassembler"]
        PcodeExtract["P-Code Extraction"]
    end
    
    subgraph "IR Phase"
        IRGen["IR Generation"]
        IROptimize["IR Optimization"]
    end
    
    subgraph "Analysis Phase"
        CFG["Control Flow Graph"]
        CallGraph["Call Graph"]
        PI["Pointer Inference"]
        FuncSig["Function Signatures"]
        StringAbs["String Abstraction"]
    end
    
    subgraph "Check Phase"
        CWECheckers["CWE-specific Checkers"]
    end
    
    subgraph "Output Phase"
        CLI["CLI Output"]
        JSON["JSON Output"]
        Plugins["Tool Integrations"]
    end
    
    Binary --> Ghidra
    Ghidra --> PcodeExtract
    PcodeExtract --> IRGen
    IRGen --> IROptimize
    IROptimize --> CFG
    IROptimize --> CallGraph
    CFG --> PI
    CallGraph --> FuncSig
    PI --> StringAbs
    PI --> CWECheckers
    FuncSig --> CWECheckers
    StringAbs --> CWECheckers
    CWECheckers --> CLI
    CWECheckers --> JSON
    CWECheckers --> Plugins
```

Sources: [README.md:11-21](), [README.md:142-146](), [src/cwe_checker_lib/src/lib.rs:1-16]()

## Execution Pipeline

The cwe_checker processes binaries through several key stages, transforming the input from machine code to a custom intermediate representation, then performing analyses and vulnerability checks.

```mermaid
flowchart LR
    Binary["Binary Input"] --> Ghidra["Ghidra Analysis"]
    Ghidra --> PCode["P-Code Extraction"]
    PCode --> IRTerm["IR Term Construction"]
    IRTerm --> OptimizationPasses
    
    subgraph OptimizationPasses["IR Optimization Passes"]
        DeadBlock["Dead Block Elimination"]
        ExprProp["Expression Propagation"]
        TrivialExpr["Trivial Expression Substitution"]
        DeadVar["Dead Variable Elimination"]
        ControlFlow["Control Flow Propagation"]
        StackAlign["Stack Pointer Alignment"]
    end
    
    OptimizationPasses --> CoreAnalyses
    
    subgraph CoreAnalyses["Core Analyses"]
        PointerInf["Pointer Inference"]
        FunctionSig["Function Signatures"]
        StringAbstraction["String Abstraction"]
    end
    
    CoreAnalyses --> Checkers
    
    subgraph Checkers["CWE Checkers"]
        BufferOverflow["CWE-119: Buffer Overflow"]
        UseAfterFree["CWE-416: Use After Free"]
        NullPointer["CWE-476: NULL Pointer"]
        CommandInj["CWE-78: Command Injection"]
        OtherChecks["Other CWE Checks"]
    end
    
    Checkers --> Results["Results Collection"]
    Results --> Output["Output (CLI/JSON)"]
```

Sources: [src/caller/src/main.rs:207-235](), [src/caller/src/main.rs:246-285](), [src/cwe_checker_lib/src/pipeline/mod.rs:18-57]()

## System Components

### Command-Line Interface

The entry point of cwe_checker is a CLI application that parses command-line arguments, configures the analysis pipeline, and orchestrates the execution of various components.

```mermaid
classDiagram
    class CmdlineArgs {
        +String binary
        +String config
        +String out
        +String partial
        +bool json
        +bool quiet
        +bool verbose
        +bool statistics
        +parse()
    }
    
    class DebugSettings {
        +Stage stage
        +Verbosity verbosity
        +TerminationPolicy termination_policy
        +print()
        +should_debug()
    }
    
    CmdlineArgs --> DebugSettings : creates
```

Sources: [src/caller/src/main.rs:115-178](), [src/cwe_checker_lib/src/utils/debug.rs:113-147]()

### Disassembly and IR Generation

The first major phase converts the binary into an intermediate representation (IR) by using Ghidra's disassembly capabilities.

```mermaid
flowchart TD
    Binary["Binary File"] --> GhidraPlugin["Ghidra P-Code Extractor Plugin"]
    GhidraPlugin --> PcodeJSON["P-Code JSON"]
    PcodeJSON --> IRGen["IR Generator"]
    IRGen --> Project["Project IR"]
    
    subgraph ProjectStructure["Project Structure"]
        Program["Program"]
        Program --> Sub["Functions (Subs)"]
        Sub --> Block["Basic Blocks (Blk)"]
        Block --> Def["Definitions (Def)"]
        Block --> Jmp["Control Flow (Jmp)"]
    end
    
    Project -.- ProjectStructure
```

Sources: [src/cwe_checker_lib/src/utils/ghidra.rs:22-69](), [src/cwe_checker_lib/src/pipeline/mod.rs:18-57]()

### Intermediate Representation

The cwe_checker uses a custom intermediate representation that enables architecture-independent analysis.

```mermaid
classDiagram
    class Project {
        +Program program
        +String cpu_architecture
        +Map~String, CallingConvention~ calling_conventions
        +RuntimeMemoryImage runtime_memory_image
        +optimize()
    }
    
    class Program {
        +Map~Tid, Term~Sub~~ subs
        +Map~Tid, ExternSymbol~ extern_symbols
        +Set~Tid~ entry_points
    }
    
    class Sub {
        +String name
        +Vec~Term~Blk~~ blocks
        +Option~String~ calling_convention
    }
    
    class Blk {
        +Vec~Term~Def~~ defs
        +Vec~Term~Jmp~~ jmps
    }
    
    class Def {
        +Load~var, address~
        +Store~address, value~
        +Assign~var, value~
    }
    
    class Jmp {
        +Branch(Tid)
        +BranchInd(Expression)
        +CBranch~target, condition~
        +Call~target, return_~
        +CallInd~target, return_~
        +Return(Expression)
    }
    
    Project o-- Program
    Program o-- Sub
    Sub o-- Blk
    Blk o-- Def
    Blk o-- Jmp
```

Sources: [CHANGES.md:3-10](), [src/ghidra_pcode/ir_passes/fn_start_blocks.rs:1-87]()

### IR Optimization

Before analysis, several optimization passes improve the IR quality, which enhances analysis precision and performance.

```mermaid
flowchart TD
    Raw["Raw IR"] --> DeadBlocks["Dead Block Elimination"]
    DeadBlocks --> TrivialExpr["Trivial Expression Substitution"]
    TrivialExpr --> ExprProp["Expression Propagation"]
    ExprProp --> DeadVar["Dead Variable Elimination"]
    DeadVar --> CtrlFlow["Control Flow Propagation"]
    CtrlFlow --> StackAlign["Stack Pointer Alignment"]
    StackAlign --> Optimized["Optimized IR"]
```

Sources: [src/caller/src/main.rs:27-75](), [CHANGES.md:19-21]()

### Analysis Framework

The core analyses provide information used by the CWE checkers.

```mermaid
flowchart TD
    IR["Optimized IR"] --> CFG["Control Flow Graph"]
    IR --> CallGraph["Call Graph"]
    
    CFG --> PointerInference["Pointer Inference Analysis"]
    CallGraph --> FunctionSignatures["Function Signature Analysis"]
    PointerInference --> StringAbstraction["String Abstraction"]
    
    subgraph AbstractDomains["Abstract Domains"]
        IntervalDomain["Interval Domain"]
        BitvectorDomain["Bitvector Domain"]
        DataDomain["Data Domain"]
        CharInclusion["Character Inclusion Domain"]
        BricksDomain["Bricks Domain"]
    end
    
    PointerInference -.-> IntervalDomain
    PointerInference -.-> BitvectorDomain
    PointerInference -.-> DataDomain
    StringAbstraction -.-> CharInclusion
    StringAbstraction -.-> BricksDomain
```

Sources: [src/caller/src/main.rs:284-332](), [src/cwe_checker_lib/src/checkers/cwe_78.rs:11-19](), [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs:16-22]()

### Fixpoint Computations

Many analyses in cwe_checker use fixpoint algorithms to compute results over the program's control flow graph.

```mermaid
flowchart TD
    subgraph ForwardAnalysis["Forward Interprocedural Analysis"]
        FP_Init["Initialize Entry Nodes"]
        FP_Propagate["Propagate Values Through CFG"]
        FP_Merge["Merge Values at Join Points"]
        FP_Fixpoint["Check for Fixpoint"]
        
        FP_Init --> FP_Propagate
        FP_Propagate --> FP_Merge
        FP_Merge --> FP_Fixpoint
        FP_Fixpoint -->|"Not reached"| FP_Propagate
        FP_Fixpoint -->|"Reached"| FP_Results["Return Results"]
    end
```

Sources: [src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs:1-54](), [src/cwe_checker_lib/src/checkers/cwe_476.rs:69-123]()

### CWE Checker Modules

Each CWE checker is implemented as a module with a standard interface. Checkers can be enabled/disabled and configured via the configuration file.

```mermaid
classDiagram
    class CweModule {
        +String name
        +String version
        +CweModuleFn run
    }
    
    class CweModuleFn {
        <<function>>
        +WithLogs~Vec~CweWarning~~ function(AnalysisResults, serde_json::Value, debug::Settings)
    }
    
    class CweWarning {
        +String name
        +String version
        +String description
        +Vec~String~ addresses
        +Vec~String~ tids
        +Vec~String~ symbols
        +Vec~Vec~String~~ other
    }
    
    CweModule --> CweModuleFn : contains
    CweModuleFn --> CweWarning : produces
```

Sources: [src/cwe_checker_lib/src/checkers.rs:41-98]()

## Analysis Results

The analysis results structure aggregates outputs from different analyses and makes them available to checkers.

```mermaid
classDiagram
    class AnalysisResults {
        +binary : Vec~u8~
        +project : Project
        +control_flow_graph : Graph
        +function_signatures : Option~FunctionSignatures~
        +pointer_inference : Option~PointerInference~
        +string_abstraction : Option~StringAbstraction~
        +compute_function_signatures()
        +compute_pointer_inference()
        +compute_string_abstraction()
    }
    
    class Project {
        +Program program
        +RuntimeMemoryImage runtime_memory_image
    }
    
    class Graph {
        +get_entry_nodes_of_subs()
        +get_node_value()
    }
    
    AnalysisResults o-- Project
    AnalysisResults o-- Graph
```

Sources: [src/caller/src/main.rs:288-332](), [src/cwe_checker_lib/src/pipeline/mod.rs:4-5]()

## Example Checker: CWE-78 (OS Command Injection)

As an example of how checkers use the analysis results, the CWE-78 checker uses string abstraction to detect potential OS command injection vulnerabilities.

```mermaid
flowchart TD
    StringAbs["String Abstraction Analysis"] --> CWE78["CWE-78 Checker"]
    PIState["Pointer Inference State"] --> CWE78
    Config["Configured System Symbols"] --> CWE78
    
    subgraph CWE78Process["CWE-78 Check Process"]
        FindSystem["Find System Call Functions"]
        AnalyzeParams["Analyze String Parameters"]
        CheckDomain["Check Brick Domain for Taint"]
        GenerateWarning["Generate Warning if Vulnerable"]
    end
    
    CWE78 --> CWE78Process
    CWE78Process --> Warnings["CWE Warnings"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_78.rs:1-62](), [src/cwe_checker_lib/src/checkers/cwe_78.rs:73-146]()

## Configuration System

The cwe_checker uses JSON configuration files to customize the behavior of checkers and analyses.

| Component | Configuration |
|-----------|---------------|
| CWE-78    | System command symbols (`system`, etc.) |
| CWE-119   | Buffer overflow detection thresholds |
| CWE-476   | NULL pointer return symbols |
| Memory    | Allocation symbols for pointer tracking |
| StringAbstraction | String manipulation functions |

Sources: [src/config.json:1-435](), [src/caller/src/main.rs:274-282]()

## Extension Points

The cwe_checker is designed to be extensible in several ways:

1. **Adding New Checkers**: Implement a new module that conforms to the `CweModule` interface and register it in the `get_modules()` function.

2. **Supporting New Architectures**: The use of Ghidra for disassembly and a common IR allows support for any architecture that Ghidra can disassemble.

3. **Custom Analyses**: New analyses can be implemented and made available to checkers through the `AnalysisResults` structure.

4. **Integration Options**: Results can be output in various formats (CLI, JSON) or integrated with tools like Ghidra and FACT.

Sources: [README.md:131-140](), [src/cwe_checker_lib/src/checkers.rs:100-123]()

## Summary

The cwe_checker architecture follows a clear pipeline pattern:

1. **Binary Input**: Takes a binary executable file as input
2. **Disassembly**: Uses Ghidra to disassemble the binary into P-code
3. **IR Generation**: Converts P-code to a custom intermediate representation
4. **IR Optimization**: Applies optimization passes to improve analysis quality
5. **Core Analyses**: Performs abstract interpretation and other analyses
6. **CWE Checks**: Applies specific vulnerability detectors
7. **Results Output**: Provides findings in user-friendly formats

This architecture enables the tool to find vulnerabilities across different CPU architectures without requiring source code, making it particularly valuable for analyzing firmware and binary applications where source code is unavailable.

Sources: [README.md:11-21](), [src/cwe_checker_lib/src/lib.rs:1-16]()

---

# Page: Intermediate Representation

# Intermediate Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/abstract_domain/bitvector.rs](src/cwe_checker_lib/src/abstract_domain/bitvector.rs)
- [src/cwe_checker_lib/src/abstract_domain/interval.rs](src/cwe_checker_lib/src/abstract_domain/interval.rs)
- [src/cwe_checker_lib/src/abstract_domain/interval/bin_ops.rs](src/cwe_checker_lib/src/abstract_domain/interval/bin_ops.rs)
- [src/cwe_checker_lib/src/abstract_domain/interval/simple_interval.rs](src/cwe_checker_lib/src/abstract_domain/interval/simple_interval.rs)
- [src/cwe_checker_lib/src/abstract_domain/interval/tests.rs](src/cwe_checker_lib/src/abstract_domain/interval/tests.rs)
- [src/cwe_checker_lib/src/intermediate_representation/bitvector.rs](src/cwe_checker_lib/src/intermediate_representation/bitvector.rs)
- [src/cwe_checker_lib/src/intermediate_representation/blk.rs](src/cwe_checker_lib/src/intermediate_representation/blk.rs)
- [src/cwe_checker_lib/src/intermediate_representation/def.rs](src/cwe_checker_lib/src/intermediate_representation/def.rs)
- [src/cwe_checker_lib/src/intermediate_representation/expression.rs](src/cwe_checker_lib/src/intermediate_representation/expression.rs)
- [src/cwe_checker_lib/src/intermediate_representation/expression/tests.rs](src/cwe_checker_lib/src/intermediate_representation/expression/tests.rs)
- [src/cwe_checker_lib/src/intermediate_representation/expression/trivial_operation_substitution.rs](src/cwe_checker_lib/src/intermediate_representation/expression/trivial_operation_substitution.rs)
- [src/cwe_checker_lib/src/intermediate_representation/jmp.rs](src/cwe_checker_lib/src/intermediate_representation/jmp.rs)
- [src/cwe_checker_lib/src/intermediate_representation/program.rs](src/cwe_checker_lib/src/intermediate_representation/program.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project.rs](src/cwe_checker_lib/src/intermediate_representation/project.rs)
- [src/cwe_checker_lib/src/intermediate_representation/sub.rs](src/cwe_checker_lib/src/intermediate_representation/sub.rs)
- [src/cwe_checker_lib/src/intermediate_representation/term.rs](src/cwe_checker_lib/src/intermediate_representation/term.rs)
- [src/cwe_checker_lib/src/intermediate_representation/term/builder_low_lvl.rs](src/cwe_checker_lib/src/intermediate_representation/term/builder_low_lvl.rs)

</details>



The Intermediate Representation (IR) is the core data structure used by cwe_checker to analyze binary code for security vulnerabilities. It provides an architecture-independent abstraction of machine code, enabling analysis algorithms to operate consistently across different CPU architectures. The IR is derived from Ghidra's P-Code but enhanced with features specifically designed for static analysis.

This page describes the structure and components of the IR. For information about how the IR is extracted from binaries, see [P-code Extraction](#6).

## IR Structure Overview

The cwe_checker IR is organized as a hierarchical structure representing a binary program, from the program level down to individual instructions and expressions. This hierarchy enables precise modeling of code semantics while facilitating different levels of analysis.

```mermaid
classDiagram
    Project *-- Program
    Program *-- "many" Term~Sub~
    Program *-- "many" ExternSymbol
    Term~Sub~ *-- "many" Term~Blk~
    Term~Blk~ *-- "many" Term~Def~
    Term~Blk~ *-- "many" Term~Jmp~
    Term *-- Tid
    Tid *-- TidAddress
    
    class Project {
        +Program program
        +String cpu_architecture
        +Map~String, CallingConvention~ calling_conventions
    }
    
    class Program {
        +Map~Tid, Term~Sub~~ subs
        +Map~Tid, ExternSymbol~ extern_symbols
        +Set~Tid~ entry_points
    }
    
    class Term~T~ {
        +Tid tid
        +T term
    }
    
    class Sub {
        +String name
        +Vec~Term~Blk~~ blocks
        +Option~String~ calling_convention
    }
    
    class Blk {
        +Vec~Term~Def~~ defs
        +Vec~Term~Jmp~~ jmps
    }
    
    class Def {
        +Load{var, address}
        +Store{address, value}
        +Assign{var, value}
    }
    
    class Jmp {
        +Branch(Tid)
        +BranchInd(Expression)
        +CBranch{target, condition}
        +Call{target, return_}
        +CallInd{target, return_}
        +Return(Expression)
    }
    
    class Expression {
        +Var(Variable)
        +Const(Bitvector)
        +BinOp{op, lhs, rhs}
        +UnOp{op, arg}
        +Cast{op, size, arg}
        +Subpiece{low_byte, size, arg}
    }
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/term.rs:1-392](), [src/cwe_checker_lib/src/intermediate_representation/sub.rs:1-383](), [src/cwe_checker_lib/src/intermediate_representation/blk.rs:1-551](), [src/cwe_checker_lib/src/intermediate_representation/program.rs:1-228](), [src/cwe_checker_lib/src/intermediate_representation/jmp.rs:1-113]()

## Core Components

### Term and Term Identifiers

The `Term` struct is a generic container that wraps an object (like a function, block, or instruction) with a unique identifier. This design allows for easy cross-referencing between different parts of the program.

```mermaid
classDiagram
    class Term~T~ {
        +Tid tid
        +T term
    }
    
    class Tid {
        +String id
        +TidAddress address
        +new_program()
        +new_function()
        +new_block()
        +new_instr()
    }
    
    class TidAddress {
        +Option~u64~ address
        +is_unknown()
    }
    
    Term~T~ --> Tid
    Tid --> TidAddress
```

- `Term<T>`: A generic wrapper containing an identifier and the wrapped object
- `Tid`: Contains a unique string identifier and an address 
- `TidAddress`: Represents the memory address of a term (may be unknown)

Term identifiers (`Tid`) follow specific naming conventions depending on their type (function, block, instruction). They may also have special prefixes for artificial constructs like sink blocks.

Sources: [src/cwe_checker_lib/src/intermediate_representation/term.rs:11-392]()

### Program Structure

The `Program` struct represents a disassembled binary:

```rust
pub struct Program {
    pub subs: BTreeMap<Tid, Term<Sub>>,
    pub extern_symbols: BTreeMap<Tid, ExternSymbol>,
    pub entry_points: BTreeSet<Tid>,
    pub address_base_offset: u64,
}
```

- `subs`: A map from term identifiers to function terms
- `extern_symbols`: References to external functions linked to the binary
- `entry_points`: Functions that may be called from outside the binary
- `address_base_offset`: An offset applied to all addresses compared to the original binary

The `Program` provides methods to iterate over functions, blocks, jumps, etc., facilitating different types of analysis.

Sources: [src/cwe_checker_lib/src/intermediate_representation/program.rs:1-228]()

### Functions (Sub)

A `Sub` represents a function with a name and a list of basic blocks:

```rust
pub struct Sub {
    pub name: String,
    pub blocks: Vec<Term<Blk>>,
    pub calling_convention: Option<String>,
    non_returning: bool,
}
```

- `name`: The function name
- `blocks`: List of basic blocks, with the first block being the entry point
- `calling_convention`: Optional calling convention name
- `non_returning`: Flag indicating if the function returns to its caller

Functions may have multiple exits, identified by `Jmp::Return` instructions.

Sources: [src/cwe_checker_lib/src/intermediate_representation/sub.rs:1-182]()

### Basic Blocks (Blk)

A `Blk` is a sequence of Def instructions followed by up to two Jmp instructions:

```rust
pub struct Blk {
    pub defs: Vec<Term<Def>>,
    pub jmps: Vec<Term<Jmp>>,
    indirect_control_flow_targets: Option<Box<IndirectCfTargets>>,
}
```

- `defs`: List of Def instructions executed in order
- `jmps`: List of jump instructions (0-2)
- `indirect_control_flow_targets`: Possible targets for indirect jumps/calls

Basic blocks are single-entry, single-exit:
- Execution always enters at the beginning
- Execution only exits via the jumps at the end
- If a new control flow edge would jump to the middle of a block, the block structure must be updated

Sources: [src/cwe_checker_lib/src/intermediate_representation/blk.rs:1-551]()

### Control Flow (Jmp)

The `Jmp` enum represents different types of control flow transfers:

```mermaid
classDiagram
    class Jmp {
        +Branch(Tid)
        +BranchInd(Expression)
        +CBranch{target, condition}
        +Call{target, return_}
        +CallInd{target, return_}
        +Return(Expression)
        +CallOther{description, return_}
    }
```

- `Branch`: Direct intraprocedural jump
- `BranchInd`: Indirect jump to a computed address
- `CBranch`: Conditional branch (only taken if condition is true)
- `Call`: Direct function call with optional return target
- `CallInd`: Indirect function call (computed address)
- `Return`: Return from a function
- `CallOther`: Represents side effects not captured by other instructions (e.g., syscalls)

Sources: [src/cwe_checker_lib/src/intermediate_representation/jmp.rs:1-113]()

### Side Effects (Def)

The `Def` enum represents operations with side effects:

```mermaid
classDiagram
    class Def {
        +Load{var, address}
        +Store{address, value}
        +Assign{var, value}
    }
```

- `Load`: Read from memory into a register
- `Store`: Write to memory
- `Assign`: Assign a value to a register

Sources: [src/cwe_checker_lib/src/intermediate_representation/def.rs:1-194]()

## Expressions

Expressions represent calculations on values without side effects. They can be nested, unlike the original P-Code, and each expression has a specific byte size.

```mermaid
classDiagram
    class Expression {
        +Var(Variable)
        +Const(Bitvector)
        +BinOp{op, lhs, rhs}
        +UnOp{op, arg}
        +Cast{op, size, arg}
        +Unknown{description, size}
        +Subpiece{low_byte, size, arg}
        +bytesize()
        +input_vars()
    }
    
    class BinOpType {
        +Piece
        +IntEqual, IntNotEqual
        +IntAdd, IntSub, IntMult
        +IntAnd, IntOr, IntXOr
        +...
    }
    
    class UnOpType {
        +IntNegate
        +Int2Comp
        +BoolNegate
        +...
    }
    
    class CastOpType {
        +IntZExt
        +IntSExt
        +Int2Float
        +...
    }
    
    Expression --> BinOpType
    Expression --> UnOpType
    Expression --> CastOpType
```

Expression types:
- `Var`: A variable (register or temporary)
- `Const`: A constant value (bitvector)
- `BinOp`: Binary operation (e.g., add, subtract, comparison)
- `UnOp`: Unary operation (e.g., negation)
- `Cast`: Type conversion (e.g., zero-extend, sign-extend)
- `Unknown`: Unknown value with known size
- `Subpiece`: Extract a sub-bitvector from an argument

Operations correspond to Ghidra P-Code operations, with semantics defined in the [P-Code Reference Manual](https://ghidra.re/courses/languages/html/pcoderef.html).

Sources: [src/cwe_checker_lib/src/intermediate_representation/expression.rs:1-329](), [src/cwe_checker_lib/src/intermediate_representation/expression/trivial_operation_substitution.rs:1-631]()

### Bitvectors

The `Bitvector` type (an alias for `apint::ApInt`) represents constant values in the IR:

```rust
pub type Bitvector = apint::ApInt;
```

Bitvectors support various operations like arithmetic, bitwise operations, comparisons, and can be manipulated through an extended trait (`BitvectorExtended`).

Sources: [src/cwe_checker_lib/src/intermediate_representation/bitvector.rs:1-349]()

## IR Optimization

The IR undergoes several optimization passes to simplify it for analysis:

```mermaid
flowchart TD
    IR["Initial IR"] --> DeadBlock["Dead Block Elimination"]
    DeadBlock --> ExprProp["Input Expression Propagation"]
    ExprProp --> TrivExpr["Trivial Expression Substitution"]
    TrivExpr --> DeadVar["Dead Variable Elimination"]
    DeadVar --> CtrlFlow["Control Flow Propagation"]
    CtrlFlow --> SPAlign["Stack Pointer Alignment Substitution"]
    SPAlign --> OptimizedIR["Optimized IR"]
```

These optimizations:
1. Remove unreachable code
2. Propagate expressions to simplify calculations
3. Substitute trivial operations with their results
4. Remove unused variables
5. Optimize control flow based on known conditions
6. Substitute stack pointer alignments

Sources: [src/cwe_checker_lib/src/intermediate_representation/project.rs:79-154](), [src/cwe_checker_lib/src/intermediate_representation/expression/trivial_operation_substitution.rs:1-631]()

## Abstract Domains

The IR is used with abstract domains that support various analyses:

### IntervalDomain

The `IntervalDomain` represents values as intervals with strides and widening hints:

```rust
pub struct IntervalDomain {
    interval: Interval,
    widening_upper_bound: Option<Bitvector>,
    widening_lower_bound: Option<Bitvector>,
    widening_delay: u64,
}
```

This domain is useful for tracking possible value ranges of variables, which can help detect buffer overflows and other numeric issues.

Sources: [src/cwe_checker_lib/src/abstract_domain/interval.rs:1-380](), [src/cwe_checker_lib/src/abstract_domain/interval/simple_interval.rs:1-577](), [src/cwe_checker_lib/src/abstract_domain/interval/bin_ops.rs:1-155]()

### BitvectorDomain

The `BitvectorDomain` is a simpler domain that can represent either an exact value or "Top" (unknown):

```rust
pub enum BitvectorDomain {
    Top(ByteSize),
    Value(Bitvector),
}
```

This domain is used when precise values are needed but might be unknown during analysis.

Sources: [src/cwe_checker_lib/src/abstract_domain/bitvector.rs:1-292]()

## IR Generation and Usage

The IR is generated from Ghidra's P-Code and used throughout cwe_checker for various analyses:

```mermaid
flowchart LR
    Binary["Binary File"] --> Ghidra["Ghidra Disassembly"]
    Ghidra --> PCode["P-Code Extraction"]
    PCode --> IR["IR Generation"]
    IR --> IROptimize["IR Optimization"]
    
    IROptimize --> Analyses["Core Analyses"]
    
    subgraph Analyses
        CFG["Control Flow Graph"]
        Pointer["Pointer Inference"]
        Strings["String Abstraction"]
        FuncSig["Function Signatures"]
    end
    
    Analyses --> CWEChecks["CWE Checkers"]
    
    subgraph CWEChecks
        BufferOverflow["Buffer Overflow (CWE-119)"]
        UseAfterFree["Use After Free (CWE-416)"]
        NULLPointer["NULL Pointer (CWE-476)"]
        CommandInj["Command Injection (CWE-78)"]
    end
    
    CWEChecks --> Results["Analysis Results"]
```

First, the binary is disassembled by Ghidra, which produces P-Code. This P-Code is then converted to the IR, which undergoes optimization passes to simplify analysis. Various analysis algorithms operate on the IR, and finally, specific CWE checkers use the analysis results to detect vulnerabilities.

Sources: [src/cwe_checker_lib/src/intermediate_representation/project.rs:11-33](), [src/cwe_checker_lib/src/intermediate_representation/program.rs:1-228]()

## Summary

The Intermediate Representation (IR) is a critical component of cwe_checker that provides a unified view of binary code, abstracted from architecture-specific details. It consists of a hierarchical structure of terms, with programs containing functions, functions containing blocks, and blocks containing instructions.

The IR supports various operations and analyses through its expression system and is designed to be optimized for more efficient analysis. By providing a common representation across architectures, it enables cwe_checker to detect vulnerabilities in binaries compiled for different platforms.

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/analysis/backward_interprocedural_fixpoint/tests.rs](src/cwe_checker_lib/src/analysis/backward_interprocedural_fixpoint/tests.rs)
- [src/cwe_checker_lib/src/analysis/graph.rs](src/cwe_checker_lib/src/analysis/graph.rs)
- [src/cwe_checker_lib/src/analysis/graph/intraprocedural_cfg.rs](src/cwe_checker_lib/src/analysis/graph/intraprocedural_cfg.rs)
- [src/cwe_checker_lib/src/checkers/cwe_476/context.rs](src/cwe_checker_lib/src/checkers/cwe_476/context.rs)
- [src/cwe_checker_lib/src/intermediate_representation/blk.rs](src/cwe_checker_lib/src/intermediate_representation/blk.rs)
- [src/cwe_checker_lib/src/intermediate_representation/program.rs](src/cwe_checker_lib/src/intermediate_representation/program.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project.rs](src/cwe_checker_lib/src/intermediate_representation/project.rs)
- [src/cwe_checker_lib/src/intermediate_representation/sub.rs](src/cwe_checker_lib/src/intermediate_representation/sub.rs)
- [src/cwe_checker_lib/src/intermediate_representation/term.rs](src/cwe_checker_lib/src/intermediate_representation/term.rs)
- [src/cwe_checker_lib/src/intermediate_representation/term/builder_low_lvl.rs](src/cwe_checker_lib/src/intermediate_representation/term/builder_low_lvl.rs)

</details>



This page describes the Control Flow Analysis system in cwe_checker, responsible for constructing and manipulating control flow graphs (CFGs) from disassembled binary code. These CFGs serve as the foundation for many of the analyses performed by cwe_checker, including pointer inference ([Pointer and Memory Analysis](#2.3)) and other security checks.

## Overview

The Control Flow Analysis module constructs graph representations of a program's control flow to enable various static analyses. It builds both interprocedural (whole-program) and intraprocedural (function-level) control flow graphs from the intermediate representation (IR) generated from disassembled binaries.

```mermaid
graph TD
    subgraph "Control Flow Graph Construction"
        IR["Intermediate Representation"] --> InterCFG["Interprocedural CFG Construction"]
        IR --> IntraCFG["Intraprocedural CFG Construction"]
        InterCFG --> ProgCFG["Program-level CFG"]
        IntraCFG --> FuncCFG["Function-level CFGs"]
        ProgCFG --> Analyses["Program Analyses"]
        FuncCFG --> Analyses
    end

    subgraph "Additional Analyses"
        ProgCFG --> Dominators["Dominator Analysis"]
        FuncCFG --> NatLoops["Natural Loop Detection"]
    end
```

Sources: [src/cwe_checker_lib/src/analysis/graph.rs:1-58](), [src/cwe_checker_lib/src/analysis/graph/intraprocedural_cfg.rs:1-12]()

## Core Data Structures

### Term and TID

The control flow analysis operates on the cwe_checker's intermediate representation, which uses `Term` objects to wrap program structures with unique identifiers called `Tid`s.

```mermaid
classDiagram
    class Tid {
        +String id
        +TidAddress address
    }
    class Term~T~ {
        +Tid tid
        +T term
    }
    class Blk {
        +Vec~Term~Def~~ defs
        +Vec~Term~Jmp~~ jmps
        +Option~IndirectCfTargets~ indirect_control_flow_targets
    }
    class Sub {
        +String name
        +Vec~Term~Blk~~ blocks
        +Option~String~ calling_convention
        -bool non_returning
    }

    Term --> Tid: contains
    Term "1" --> "*" Blk: may contain
    Term "1" --> "1" Sub: may contain
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/term.rs:15-102](), [src/cwe_checker_lib/src/intermediate_representation/blk.rs:6-46](), [src/cwe_checker_lib/src/intermediate_representation/sub.rs:5-23]()

### Control Flow Graph Structure

The CFG is represented as a directed graph (`DiGraph`) from the petgraph library, with specialized node and edge types.

```mermaid
classDiagram
    class Graph {
        DiGraph~Node, Edge~
    }
    
    class Node {
        +BlkStart(Term~Blk~, Term~Sub~)
        +BlkEnd(Term~Blk~, Term~Sub~)
        +CallReturn{call, return_}
        +CallSource{source, target}
    }
    
    class Edge {
        +Block
        +Jump(Term~Jmp~, Option~Term~Jmp~~)
        +Call(Term~Jmp~)
        +ExternCallStub(Term~Jmp~)
        +CrCallStub
        +CrReturnStub
        +CallCombine(Term~Jmp~)
        +ReturnCombine(Term~Jmp~)
    }

    Graph --> Node: contains
    Graph --> Edge: contains
```

Sources: [src/cwe_checker_lib/src/analysis/graph.rs:74-214]()

## Interprocedural Control Flow Graph

The interprocedural CFG represents the control flow across function boundaries for the entire program. It models both intraprocedural control flow (within functions) and interprocedural control flow (between functions).

### Graph Representation

```mermaid
graph TD
    subgraph "Function A"
        A_Start["BlkStart A"] --> A_End["BlkEnd A"]
        A_End --> B_Start["BlkStart B"]
        B_Start --> B_End["BlkEnd B"]
    end
    
    subgraph "Function Call"
        B_End --> Call_Source["CallSource"]
        Call_Source --> C_Start["BlkStart C"]
        C_End["BlkEnd C"] --> Return_Node["CallReturn"]
        Call_Source --> Return_Node
        Return_Node --> D_Start["BlkStart D"]
    end
    
    subgraph "Function B"
        C_Start --> C_End
    end
    
    subgraph "Continuation"
        D_Start --> D_End["BlkEnd D"]
    end
    
    classDef block fill:none,stroke:#000;
    class A_Start,A_End,B_Start,B_End,C_Start,C_End,D_Start,D_End block;
```

Sources: [src/cwe_checker_lib/src/analysis/graph.rs:24-57](), [src/cwe_checker_lib/src/analysis/graph.rs:235-471]()

### Graph Construction

The `GraphBuilder` constructs the interprocedural CFG through the following steps:

1. Add all blocks from the program
2. Register function entry points as call targets
3. Add all jump and call edges
4. Add return edges connecting return sites to their corresponding call sites

```mermaid
flowchart TD
    Start["Build Graph"] --> AddBlocks["Add all blocks from program"]
    AddBlocks --> RegisterCalls["Register function entry points"]
    RegisterCalls --> AddJumpEdges["Add jump and call edges"]
    AddJumpEdges --> AddReturnEdges["Add return edges"]
    AddReturnEdges --> End["Return completed graph"]
```

Sources: [src/cwe_checker_lib/src/analysis/graph.rs:235-557]()

## Intraprocedural Control Flow Graph

The intraprocedural CFG represents the control flow within a single function. It's used for function-specific analyses.

### IntraproceduralCfg Structure

```mermaid
classDiagram
    class IntraproceduralCfg {
        -Graph graph
        -HashMap blk_tid_to_idx_map
        -BlockIdxs entry
        -Vec~BlockIdxs~ calls
        -Vec~BlockIdxs~ ext_calls
        -Vec~(SinkType, BlockIdxs)~ sinks
        -Option~BTreeMap~ dominators
        -Option~Vec~NaturalLoop~~ natural_loops
        +new(Program, Term~Function~)
        +graph()
        +entry()
        +call_sites()
        +sinks()
        +callees()
        +compute_dominators()
        +compute_natural_loops()
    }
```

Sources: [src/cwe_checker_lib/src/analysis/graph/intraprocedural_cfg.rs:255-386]()

### Control Flow Sinks

The intraprocedural CFG identifies different types of control flow sinks:

- **Artificial Sink**: Target of broken control flow transfers
- **Artificial Return Target**: Return target for calls to non-returning functions
- **Return Site**: Function return site
- **Self Loop**: An endless loop

Sources: [src/cwe_checker_lib/src/intermediate_representation/blk.rs:375-385](), [src/cwe_checker_lib/src/analysis/graph/intraprocedural_cfg.rs:229-252]()

## Advanced Analyses

### Dominator Analysis

Dominators are an important concept in control flow analysis:

- Node A dominates node B if every path from the entry point to B must go through A
- This information is used for identifying natural loops and for data flow analyses

Sources: [src/cwe_checker_lib/src/analysis/graph/intraprocedural_cfg.rs:352-364]()

### Natural Loop Detection

Natural loops are detected using the dominator relationship:

- A natural loop is formed by a back edge from node B to node A, where A dominates B
- The natural loop consists of A and all nodes that can reach B without going through A

```mermaid
graph TD
    Entry["Entry"] --> A["A (Header)"]
    A --> B["B (Loop Body)"]
    B --> C["C (Loop Body)"]
    C --> A
    A --> Exit["Exit"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources: [src/cwe_checker_lib/src/analysis/graph/intraprocedural_cfg.rs:366-378]()

## Artificial Nodes and Edges

The control flow graph uses several types of artificial nodes and edges to represent complex control flow patterns:

| Artificial Element | Purpose |
|-------------------|---------|
| CallReturn node | Combines information from call site and return site |
| CallSource node | Represents the source of a function call |
| CrCallStub edge | Links call site to CallReturn node |
| CrReturnStub edge | Links return site to CallReturn node |
| ReturnCombine edge | Links CallReturn node to return-to site |
| CallCombine edge | Links call site to CallSource node |
| ExternCallStub edge | Represents calls to external functions |

Sources: [src/cwe_checker_lib/src/analysis/graph.rs:95-117](), [src/cwe_checker_lib/src/analysis/graph.rs:189-214]()

## Utility Functions

The control flow graph module provides several utility functions:

- `get_program_cfg`: Builds the interprocedural CFG for a program
- `get_entry_nodes_of_subs`: Gets the entry nodes for all functions
- `IntraproceduralCfg::new`: Creates an intraprocedural CFG for a function
- Various node and edge accessor methods for traversing the graph

Sources: [src/cwe_checker_lib/src/analysis/graph.rs:560-587](), [src/cwe_checker_lib/src/analysis/graph/intraprocedural_cfg.rs:269-386]()

## Relations with Other Components

The control flow analysis is a foundation for many other analyses in cwe_checker:

```mermaid
graph TD
    CFG["Control Flow Analysis"] --> PI["Pointer Inference Analysis"]
    CFG --> SA["String Abstraction"]
    CFG --> FA["Function Signature Analysis"]
    CFG --> VSA["Value Set Analysis"]
    
    PI --> CWE119["CWE-119: Buffer Overflow"]
    PI --> CWE416["CWE-416: Use After Free"]
    PI --> CWE476["CWE-476: NULL Pointer Dereference"]
    
    SA --> CWE78["CWE-78: OS Command Injection"]
    SA --> CWE134["CWE-134: Format String Vulnerability"]
    
    FA --> CWE367["CWE-367: TOCTOU"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_476/context.rs:1-26](), [src/cwe_checker_lib/src/analysis/backward_interprocedural_fixpoint/tests.rs:90-252]()

## Example CFG Construction Code Flow

1. The program starts with a disassembled binary in IR form
2. `get_program_cfg` is called to build the interprocedural CFG
3. A `GraphBuilder` is created and initialized
4. Blocks are added with `add_program_blocks`
5. Function entries are registered with `add_subs_to_call_targets`
6. Jump and call edges are added with `add_jump_and_call_edges`
7. Return edges are added with `add_return_edges`
8. The completed graph is returned

Sources: [src/cwe_checker_lib/src/analysis/graph.rs:550-557]()

---

# Page: Pointer and Memory Analysis

# Pointer and Memory Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/analysis/pointer_inference/context/mod.rs](src/cwe_checker_lib/src/analysis/pointer_inference/context/mod.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/context/tests.rs](src/cwe_checker_lib/src/analysis/pointer_inference/context/tests.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs](src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs](src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/state/access_handling.rs](src/cwe_checker_lib/src/analysis/pointer_inference/state/access_handling.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs](src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs)
- [src/cwe_checker_lib/src/analysis/string_abstraction/context/symbol_calls.rs](src/cwe_checker_lib/src/analysis/string_abstraction/context/symbol_calls.rs)
- [src/cwe_checker_lib/src/analysis/string_abstraction/context/symbol_calls/sprintf.rs](src/cwe_checker_lib/src/analysis/string_abstraction/context/symbol_calls/sprintf.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/context/bounds_computation.rs](src/cwe_checker_lib/src/checkers/cwe_119/context/bounds_computation.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/context/mod.rs](src/cwe_checker_lib/src/checkers/cwe_119/context/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/context/param_replacement.rs](src/cwe_checker_lib/src/checkers/cwe_119/context/param_replacement.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/context/tests.rs](src/cwe_checker_lib/src/checkers/cwe_119/context/tests.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/context/trait_impls.rs](src/cwe_checker_lib/src/checkers/cwe_119/context/trait_impls.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/state.rs](src/cwe_checker_lib/src/checkers/cwe_119/state.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/stubs.rs](src/cwe_checker_lib/src/checkers/cwe_119/stubs.rs)
- [src/cwe_checker_lib/src/checkers/cwe_416/context.rs](src/cwe_checker_lib/src/checkers/cwe_416/context.rs)
- [src/cwe_checker_lib/src/checkers/cwe_416/state.rs](src/cwe_checker_lib/src/checkers/cwe_416/state.rs)
- [src/cwe_checker_lib/src/intermediate_representation/macros/mod.rs](src/cwe_checker_lib/src/intermediate_representation/macros/mod.rs)
- [src/cwe_checker_lib/src/pipeline/results.rs](src/cwe_checker_lib/src/pipeline/results.rs)

</details>



## Purpose and Scope

The Pointer and Memory Analysis module is a crucial component of the cwe_checker framework that tracks memory objects and pointers throughout program execution. This analysis implements a fixpoint algorithm that monitors all memory accesses in a program, maintaining information about memory objects and pointers at specific program points. It combines points-to analysis (determining what objects a pointer might reference) with value-set analysis (determining the range of possible values).

The results of this analysis are used by other components to detect various memory-related vulnerabilities such as buffer overflows (CWE-119), use-after-free (CWE-416), and null pointer dereferences (CWE-476).

This page covers the internals of the pointer inference system. For more information about the abstract domains used in this analysis, see [Abstract Domains](#2.4). For Function Signatures analysis, which this analysis depends on, see [Function Signatures](#2.5).

## Core Concepts

### Memory Objects and Abstract Identifiers

Memory objects represent regions of memory such as stack frames, heap allocations, or global memory. Each memory object is identified by an `AbstractIdentifier` and contains information about its type, content, and size.

The three main types of memory objects tracked are:
- **Stack objects**: Representing function stack frames
- **Heap objects**: Representing dynamically allocated memory (via malloc, calloc, etc.)
- **Global objects**: Representing global variables and constants

### Abstract Memory Model

The analysis uses an abstract model of memory where:

1. Memory objects are represented by `AbstractObject` instances
2. Collections of memory objects are managed in `AbstractObjectList`
3. Register values and memory content are represented as `Data` (a domain combining absolute values and pointer targets)
4. Program states are captured in `State` objects that track:
   - Register values
   - Memory objects and their contents
   - Current stack frame 
   - Known global addresses

## System Architecture

### Component Diagram

```mermaid
graph TD
    subgraph "Pointer Inference System"
        PI["PointerInference<br>Main analysis wrapper"]
        Computation["Computation<br>Fixpoint algorithm"]
        Context["Context<br>Analysis context"]
        State["State<br>Program state"]
        AOL["AbstractObjectList<br>Memory objects"]
        AO["AbstractObject<br>Memory object"]
        AI["AbstractIdentifier<br>Memory object identifier"]
        Data["Data<br>Register/memory value"]
    end
    
    subgraph "CWE Checkers"
        CWE119["CWE119<br>Buffer Overflow"]
        CWE416["CWE416<br>Use After Free"] 
    end

    PI -->|contains| Computation
    Computation -->|uses| Context
    Context -->|updates| State
    State -->|contains| AOL
    State -->|contains| AI
    State -->|contains| Data
    AOL -->|stores| AO
    AO -->|identified by| AI
    Data -->|references| AI

    PI -->|provides results to| CWE119
    PI -->|provides results to| CWE416
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:68-95](), [src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs:18-31](), [src/cwe_checker_lib/src/analysis/pointer_inference/context/mod.rs:25-44]()

### Analysis Flow

```mermaid
sequenceDiagram
    participant IR as Intermediate Representation
    participant PI as PointerInference
    participant Context as PointerInferenceContext
    participant State as State
    participant CWE as CWE Checkers
    
    IR->>PI: Binary code converted to IR
    PI->>+Context: Initialize with project & config
    
    loop For each program point in CFG
        Context->>+State: Current state 
        Context->>State: Update based on IR instruction
        State-->>-Context: Updated state
        Context->>PI: Store results
    end
    
    Context-->>-PI: Analysis complete
    PI->>CWE: Provide memory & pointer information
    CWE->>CWE: Check for vulnerabilities
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:434-464](), [src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs:3-316]()

## Memory Object Structure

Memory objects in the system are represented hierarchically:

```mermaid
graph TD
    State["State"]
    AbstractObjectList["AbstractObjectList"]
    AO1["AbstractObject (Stack)"]
    AO2["AbstractObject (Heap)"]
    AO3["AbstractObject (Global)"]
    AI1["AbstractIdentifier<br>func_tid, register location"]
    AI2["AbstractIdentifier<br>malloc_tid, RAX location"]
    AI3["AbstractIdentifier<br>func_tid, global location"]
    MR1["MemRegion<br>Stack memory content"]
    MR2["MemRegion<br>Heap memory content"]
    MR3["MemRegion<br>Global memory content"]
    
    State -->|"memory"| AbstractObjectList
    State -->|"stack_id"| AI1
    AbstractObjectList -->|"contains"| AO1
    AbstractObjectList -->|"contains"| AO2
    AbstractObjectList -->|"contains"| AO3
    AO1 -->|"id"| AI1
    AO2 -->|"id"| AI2
    AO3 -->|"id"| AI3
    AO1 -->|"mem_region"| MR1
    AO2 -->|"mem_region"| MR2
    AO3 -->|"mem_region"| MR3
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs:18-31](), [src/cwe_checker_lib/src/analysis/pointer_inference/object/mod.rs]()

## Key Operations

### State Initialization

The analysis begins by initializing states for all function entry points. The initial state includes:

1. A stack frame object for the function
2. Register values based on function signatures
3. Parameter objects for dereferenced parameters
4. Global memory objects

```mermaid
graph TD
    Init["Initialize PointerInference"] -->|"Create Context"| Context
    Context -->|"Get function signatures"| FnSigs["Function Signatures"]
    Context -->|"Get CFG entry points"| EntryNodes["Entry Nodes"]
    
    EntryNodes -->|"For each function"| CreateState["Create initial State"]
    FnSigs -->|"Parse parameters"| CreateState
    
    CreateState -->|"Set stack register"| SetupStack["Setup stack frame"]
    CreateState -->|"Create parameter objects"| SetupParams["Setup parameters"]
    CreateState -->|"Mark global addresses"| SetupGlobals["Setup global memory"]
    
    SetupStack --> StartComputation["Begin fixpoint computation"]
    SetupParams --> StartComputation
    SetupGlobals --> StartComputation
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:102-149](), [src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs:68-97]()

### Tracking Memory Access and Updates

The system tracks three types of memory operations:

1. **Assignment**: Updates register values
2. **Load**: Fetches values from memory into registers
3. **Store**: Writes values from registers into memory

For each operation, the context updates the state and checks for potential memory errors like null dereferences:

```
State update with memory access:
1. Check if address might be a null pointer
2. If so, report CWE-476 (NULL Pointer Dereference)
3. Handle the instruction type:
   - Store: Write value to memory at address
   - Load: Read value from memory at address into register
   - Assign: Update register with computed value
4. Return updated state
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs:17-55](), [src/cwe_checker_lib/src/analysis/pointer_inference/state/access_handling.rs:5-355]()

### Handling Function Calls

Function calls present special challenges as they must track:
- Parameter passing
- Stack frame changes
- Return values
- Memory object access across function boundaries

The analysis handles both direct and indirect calls:

```mermaid
graph TD
    Call["Encounter function call"] -->|"Is it a direct call?"| DirectCall{"Direct call?"}
    
    DirectCall -->|"Yes"| KnownTarget["Use function signature"]
    DirectCall -->|"No"| UnknownTarget["Apply conservative model"]
    
    KnownTarget -->|"Allocating function?"| AllocCheck{"malloc-like?"}
    AllocCheck -->|"Yes"| CreateObject["Create new heap object"]
    AllocCheck -->|"No"| StdFunction["Handle standard function"]
    
    UnknownTarget --> GenericHandler["Use generic call handler"]
    
    CreateObject --> ReturnState["Return updated state"]
    StdFunction --> ReturnState
    GenericHandler --> ReturnState
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs:90-230](), [src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs:232-296]()

## Integration with Vulnerability Checkers

The pointer inference system provides critical information to vulnerability checkers, particularly:

### Buffer Overflow Detection (CWE-119)

```mermaid
graph TD
    PI["Pointer Inference"] -->|"provides state"| CWE119["CWE-119 Checker"]
    CWE119 -->|"compute_bounds_of_id()"| Bounds["Memory Object Bounds"]
    Bounds -->|"lower_bound"| Check1["Check lower bound violation"]
    Bounds -->|"upper_bound"| Check2["Check upper bound violation"]
    
    Check1 -->|"if access < lower_bound"| Warning1["Generate CWE-125 warning<br>(Out-of-bounds Read)"]
    Check2 -->|"if access + size > upper_bound"| Warning2["Generate CWE-787 warning<br>(Out-of-bounds Write)"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_119/context/trait_impls.rs:23-71](), [src/cwe_checker_lib/src/checkers/cwe_119/state.rs:62-147](), [src/cwe_checker_lib/src/checkers/cwe_119/context/bounds_computation.rs:133-169]()

### Use-After-Free Detection (CWE-416)

```mermaid
graph TD
    PI["Pointer Inference"] -->|"provides state"| CWE416["CWE-416 Checker"]
    CWE416 -->|"track free operations"| FreeOps["Free Operations"]
    FreeOps -->|"mark_as_freed()"| DanglingObjs["Dangling Objects Map"]
    
    MemoryAccess["Memory Access"] -->|"check_address_for_use_after_free()"| UAFCheck["Dangling Pointer Check"]
    DanglingObjs -->|"provides dangling state"| UAFCheck
    UAFCheck -->|"if dangling pointer used"| Warning["Generate CWE-416 warning<br>(Use After Free)"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_416/context.rs:140-169](), [src/cwe_checker_lib/src/checkers/cwe_416/state.rs:91-120]()

## Key Algorithms

### Fixpoint Computation

The analysis uses a worklist-based fixpoint algorithm to compute states at all program points:

```
1. Initialize states at function entry points
2. Add entry points to worklist
3. While worklist is not empty:
   a. Remove a node from worklist
   b. Compute new state based on node type and current state
   c. If state changes at successor nodes, add them to worklist
4. Continue until no more changes (or max iterations reached)
5. Fill result maps with computed values
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:151-169]()

### Memory Object Bounds Computation

For buffer overflow detection, the system computes memory object bounds:

| Object Type | Lower Bound Source | Upper Bound Source |
|-------------|-------------------|-------------------|
| Heap | Fixed at 0 | Allocation size parameter |
| Stack Frame | Not fixed (stack grows down) | Function parameter size + arch-specific adjustment |
| Parameter Object | Derived from source object | Derived from source object |
| Global Object | Fixed at 0 | Size determined by function signatures |

Sources: [src/cwe_checker_lib/src/checkers/cwe_119/context/bounds_computation.rs:133-169]()

### Parameter Value Substitution

To handle function calls, the analysis must substitute parameter values across function boundaries:

```
1. Create mapping from parameter IDs to their values at call sites
2. For each parameter ID:
   a. Find all call sites to the function
   b. Extract parameter values at call sites
   c. Merge values to get a sound approximation
3. Recursively substitute parameter values until fixpoint
4. Use context-sensitive information when available
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_119/context/param_replacement.rs:52-93](), [src/cwe_checker_lib/src/checkers/cwe_119/context/param_replacement.rs:130-152]()

## Error Handling and Reporting

The pointer inference module reports CWE-476 (NULL Pointer Dereference) warnings when it detects potential null dereferences:

```mermaid
graph TD
    CheckDef["check_def_for_null_dereferences()"] -->|"Extract address"| GetAddr["Get address expression"]
    GetAddr -->|"Evaluate expression"| EvalAddr["Evaluate address"]
    EvalAddr -->|"Check if near zero"| NullCheck{"Possible null?"}
    
    NullCheck -->|"Yes"| TrySpecialize["Try to specialize state"]
    NullCheck -->|"No"| NoError["No error"]
    
    TrySpecialize -->|"State still satisfiable?"| Satisfiable{"Satisfiable?"}
    Satisfiable -->|"Yes"| ReportWarning["Report CWE-476 warning"]
    Satisfiable -->|"No"| ReportError["Report unsatisfiable state"]
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/state/access_handling.rs:315-354](), [src/cwe_checker_lib/src/analysis/pointer_inference/context/mod.rs:296-310](), [src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs:20-27]()

## Configuration

The pointer inference module is configurable through the `Config` struct:

```rust
pub struct Config {
    /// Names of extern functions that are `malloc`-like,
    /// i.e. the unique return value is a pointer to a newly allocated chunk of memory or a NULL pointer.
    pub allocation_symbols: Vec<String>,
}
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:70-75]()

## Summary

The Pointer and Memory Analysis system is a cornerstone of cwe_checker's vulnerability detection capabilities. It provides accurate tracking of memory objects and pointers through a program's execution, enabling the detection of various memory-related vulnerabilities. 

Through its abstract representation of memory, sophisticated fixpoint algorithm, and integration with vulnerability checkers, it serves as a robust foundation for identifying critical security issues in binary code.

---

# Page: Abstract Domains

# Abstract Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/abstract_domain/bitvector.rs](src/cwe_checker_lib/src/abstract_domain/bitvector.rs)
- [src/cwe_checker_lib/src/abstract_domain/character_inclusion.rs](src/cwe_checker_lib/src/abstract_domain/character_inclusion.rs)
- [src/cwe_checker_lib/src/abstract_domain/data/arithmetics.rs](src/cwe_checker_lib/src/abstract_domain/data/arithmetics.rs)
- [src/cwe_checker_lib/src/abstract_domain/data/conditional_specialization.rs](src/cwe_checker_lib/src/abstract_domain/data/conditional_specialization.rs)
- [src/cwe_checker_lib/src/abstract_domain/data/trait_impl.rs](src/cwe_checker_lib/src/abstract_domain/data/trait_impl.rs)
- [src/cwe_checker_lib/src/abstract_domain/domain_map.rs](src/cwe_checker_lib/src/abstract_domain/domain_map.rs)
- [src/cwe_checker_lib/src/abstract_domain/interval.rs](src/cwe_checker_lib/src/abstract_domain/interval.rs)
- [src/cwe_checker_lib/src/abstract_domain/interval/bin_ops.rs](src/cwe_checker_lib/src/abstract_domain/interval/bin_ops.rs)
- [src/cwe_checker_lib/src/abstract_domain/interval/simple_interval.rs](src/cwe_checker_lib/src/abstract_domain/interval/simple_interval.rs)
- [src/cwe_checker_lib/src/abstract_domain/interval/tests.rs](src/cwe_checker_lib/src/abstract_domain/interval/tests.rs)
- [src/cwe_checker_lib/src/abstract_domain/mod.rs](src/cwe_checker_lib/src/abstract_domain/mod.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/context/mod.rs](src/cwe_checker_lib/src/analysis/pointer_inference/context/mod.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/context/tests.rs](src/cwe_checker_lib/src/analysis/pointer_inference/context/tests.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs](src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs](src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/state/access_handling.rs](src/cwe_checker_lib/src/analysis/pointer_inference/state/access_handling.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs](src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs)
- [src/cwe_checker_lib/src/intermediate_representation/bitvector.rs](src/cwe_checker_lib/src/intermediate_representation/bitvector.rs)

</details>



Abstract domains are mathematical structures used to represent approximations of program values during static analysis in the `cwe_checker`. They form the foundation of the abstract interpretation framework that enables the detection of vulnerabilities without executing the program. This page explains the abstract domain system used throughout the codebase.

For information about how these domains are used in pointer analysis specifically, see [Pointer and Memory Analysis](#2.3). For information about control flow analysis, see [Control Flow Analysis](#2.2).

## Core Abstract Domain Concept

In abstract interpretation, concrete program values (like integers, pointers, or strings) are approximated by elements from abstract domains. These domains implement operations that mimic the concrete operations but work on approximations. The `cwe_checker` implements several abstract domains that capture different aspects of program behavior.

```mermaid
classDiagram
    class AbstractDomain {
        <<trait>>
        +merge(other)
        +merge_with(other)
        +is_top(): bool
    }
    
    class RegisterDomain {
        <<trait>>
        +bin_op(op, rhs)
        +un_op(op)
        +subpiece(low_byte, size)
        +cast(kind, width)
    }
    
    class SizedDomain {
        <<trait>>
        +bytesize(): ByteSize
        +new_top(bytesize): Self
    }
    
    class HasTop {
        <<trait>>
        +top(): Self
    }
    
    class SpecializeByConditional {
        <<trait>>
        +add_signed_less_equal_bound()
        +add_unsigned_less_equal_bound()
        +add_signed_greater_equal_bound()
        +add_unsigned_greater_equal_bound()
        +add_not_equal_bound()
        +intersect()
        +without_widening_hints()
    }
    
    AbstractDomain <|-- RegisterDomain
    RegisterDomain --|> SizedDomain
    RegisterDomain --|> HasTop
    RegisterDomain <|-- SpecializeByConditional
```

Sources: [src/cwe_checker_lib/src/abstract_domain/mod.rs:34-211](). [src/cwe_checker_lib/src/abstract_domain/mod.rs:1-33]().

## Key Abstract Domain Traits

The domain system is built on a set of Rust traits that define the capabilities of each abstract domain:

1. **AbstractDomain**: The foundation trait requiring `merge` and `is_top` operations
2. **SizedDomain**: For domains with a fixed byte size, like register values
3. **RegisterDomain**: Domains that can represent values in CPU registers with operations like binary ops, unary ops, etc.
4. **SpecializeByConditional**: Domains that can be refined based on conditions (e.g., from branch conditions)
5. **TryToBitvec/TryToInterval**: Conversion traits for extracting concrete values when possible

These traits enable both composability and flexibility in the analysis system.

### The AbstractDomain Trait

The `AbstractDomain` trait defines the core operations needed for any abstract domain:

```rust
pub trait AbstractDomain: Sized + Eq + Clone {
    #[must_use]
    fn merge(&self, other: &Self) -> Self;
    
    fn merge_with(&mut self, other: &Self) -> &mut Self { /* default implementation */ }
    
    fn is_top(&self) -> bool;
}
```

The `merge` operation combines two domain elements, producing an element that approximates both inputs. The `is_top` method checks if the element is the top element of the domain, representing maximum uncertainty.

Sources: [src/cwe_checker_lib/src/abstract_domain/mod.rs:45-79]().

## Main Abstract Domain Types

The `cwe_checker` implements several concrete abstract domains for different analysis needs:

```mermaid
graph TD
    subgraph "Value Domains"
        BitvectorDomain["BitvectorDomain<br>- Concrete or unknown<br>- Fixed width"]
        IntervalDomain["IntervalDomain<br>- Value ranges<br>- Strides<br>- Widening hints"]
    end
    
    subgraph "Composite Domains"
        DataDomain["DataDomain&lt;T&gt;<br>- Pointers and values<br>- Memory content"]
        DomainMap["DomainMap&lt;K,V,S&gt;<br>- Maps keys to domains<br>- Parameterized merge strategy"]
        CharacterInclusionDomain["CharacterInclusionDomain<br>- String content<br>- Certain/possible chars"]
    end
    
    BitvectorDomain --> DataDomain
    IntervalDomain --> DataDomain
    DataDomain --> DomainMap
```

Sources: [src/cwe_checker_lib/src/abstract_domain/mod.rs:7-32](), [src/cwe_checker_lib/src/abstract_domain/bitvector.rs:9-16](), [src/cwe_checker_lib/src/abstract_domain/interval.rs:26-37](), [src/cwe_checker_lib/src/abstract_domain/data/trait_impl.rs:1-73](), [src/cwe_checker_lib/src/abstract_domain/domain_map.rs:26-36](), [src/cwe_checker_lib/src/abstract_domain/character_inclusion.rs:44-51]().

### BitvectorDomain

The `BitvectorDomain` is a simple domain that can either represent an exact bitvector value or the "Top" element (representing an unknown value of a specific size).

```rust
pub enum BitvectorDomain {
    Top(ByteSize),
    Value(Bitvector),
}
```

This domain serves as a foundational building block for more complex domains.

Sources: [src/cwe_checker_lib/src/abstract_domain/bitvector.rs:9-16](), [src/cwe_checker_lib/src/abstract_domain/bitvector.rs:31-40]().

### IntervalDomain

The `IntervalDomain` represents ranges of possible integer values with additional information:

```rust
pub struct IntervalDomain {
    interval: Interval,
    widening_upper_bound: Option<Bitvector>,
    widening_lower_bound: Option<Bitvector>,
    widening_delay: u64,
}
```

It tracks value intervals with:
- Start and end bounds (inclusive)
- Stride (the step between values)
- Widening hints to accelerate fixpoint computation
- Widening delay to prevent premature widening

The interval domain is particularly important for loop analysis, as it helps determine loop bounds and detect potential issues like integer overflows.

Sources: [src/cwe_checker_lib/src/abstract_domain/interval.rs:26-37](), [src/cwe_checker_lib/src/abstract_domain/interval.rs:51-378]().

### DataDomain

The `DataDomain<T>` is a parameterized domain that can represent both absolute values and pointers (relative values):

```rust
pub struct DataDomain<T: RegisterDomain> {
    size: ByteSize,
    relative_values: BTreeMap<AbstractIdentifier, T>,
    absolute_value: Option<T>,
    contains_top_values: bool,
}
```

It's used extensively in the pointer inference analysis to track:
- Absolute values (direct integer values)
- Pointers to memory objects (relative values, represented as an abstract ID + offset)
- Unknown values (marked by the `contains_top_values` flag)

The `DataDomain` combines value tracking with pointer tracking, making it the primary domain for modeling memory in the analysis.

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:64-67](), [src/cwe_checker_lib/src/abstract_domain/data/trait_impl.rs:3-106]().

### DomainMap

The `DomainMap<K, V, S>` provides a generic map from keys to abstract domain values with customizable merge strategies:

```rust
pub struct DomainMap<K, V, S>
where
    K: PartialOrd + Ord + Clone,
    V: AbstractDomain,
    S: MapMergeStrategy<K, V>,
{
    inner: Arc<BTreeMap<K, V>>,
    phantom: PhantomData<S>,
}
```

This is used to model things like register files (mapping register names to values) or memory objects (mapping offsets to values).

Sources: [src/cwe_checker_lib/src/abstract_domain/domain_map.rs:26-36](), [src/cwe_checker_lib/src/abstract_domain/domain_map.rs:95-129]().

## Abstract Domains in Action

To understand how abstract domains are used in practice, let's examine their role in pointer inference analysis.

### Pointer Inference State

The `State` structure in pointer inference uses abstract domains to model program state:

```rust
pub struct State {
    register: DomainMap<Variable, Data, MergeTopStrategy>,
    pub memory: AbstractObjectList,
    pub stack_id: AbstractIdentifier,
    known_global_addresses: Arc<BTreeSet<u64>>,
}
```

Where:
- `register` maps program variables to their values using `DataDomain<ValueDomain>`
- `memory` tracks memory objects and their contents
- `stack_id` identifies the current stack frame
- `known_global_addresses` tracks known global variables

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs:18-31]().

### Value Specialization

The `SpecializeByConditional` trait allows domains to be refined based on branch conditions:

```mermaid
flowchart TB
    subgraph "Before Condition"
        BeforeState["State with:<br>RAX = [-10, 20]"]
    end
    
    subgraph "After Condition: RAX <= 0"
        TrueState["True Branch State:<br>RAX = [-10, 0]"]
        FalseState["False Branch State:<br>RAX = [1, 20]"]
    end
    
    BeforeState --> TrueState
    BeforeState --> FalseState
```

This allows the analysis to track different possible values along different control flow paths, increasing precision.

Sources: [src/cwe_checker_lib/src/abstract_domain/mod.rs:174-211](), [src/cwe_checker_lib/src/abstract_domain/data/conditional_specialization.rs:22-139](), [src/cwe_checker_lib/src/analysis/pointer_inference/context/tests.rs:250-287]().

## Advanced Concepts: Widening in Interval Analysis

The `IntervalDomain` uses a sophisticated widening strategy to ensure termination when analyzing loops:

```mermaid
flowchart LR
    subgraph "Loop Analysis"
        Iteration1["i = 0"]
        Iteration2["i = [0, 1]"]
        Iteration3["i = [0, 2]"]
        Iteration4["i = [0, 99]"]
        TopValue["i = [MIN_INT, MAX_INT]"]
    end
    
    Iteration1 -->|"First merge"| Iteration2
    Iteration2 -->|"Second merge"| Iteration3
    Iteration3 -->|"Apply widening<br>with hint 99"| Iteration4
    Iteration3 -->|"Without hints"| TopValue
```

The widening strategy uses several heuristics:
1. Delays widening until the interval grows beyond a threshold
2. Uses widening hints (bounds) when available
3. Falls back to "Top" when necessary to ensure termination

This approach balances precision and performance, critical for analyzing real-world programs.

Sources: [src/cwe_checker_lib/src/abstract_domain/interval.rs:151-202](), [src/cwe_checker_lib/src/abstract_domain/interval/tests.rs:106-141]().

## Integration with Other Analyses

Abstract domains are integrated throughout the analysis pipeline, particularly in:

```mermaid
flowchart TD
    subgraph "Analysis Pipeline"
        IR["Intermediate Representation"]
        PtrInf["Pointer Inference"]
        MemCheck["Memory Safety Checks"]
        OtherChecks["Other CWE Checks"]
    end
    
    subgraph "Abstract Domains"
        IntervalDomain
        DataDomain
        BitvectorDomain
        CharacterDomains["Character/String Domains"]
    end
    
    IR --> PtrInf
    PtrInf --> MemCheck
    PtrInf --> OtherChecks
    
    IntervalDomain --> PtrInf
    DataDomain --> PtrInf
    BitvectorDomain --> DataDomain
    CharacterDomains --> OtherChecks
```

The pointer inference analysis in particular relies heavily on abstract domains to model program state and detect potential vulnerabilities.

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:1-33](), [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:63-97]().

## Conclusion

Abstract domains form the foundation of the static analysis capabilities in `cwe_checker`. They provide a mathematically sound way to approximate program behavior, enabling the tool to detect potential vulnerabilities without having to execute the program. The extensible domain system allows for different kinds of analyses to be performed, balancing precision and performance.

The core domain types (`BitvectorDomain`, `IntervalDomain`, `DataDomain`) serve different analysis needs, while the trait system enables composition and reuse across the codebase. Advanced features like widening strategies and domain specialization make the analysis robust enough for real-world programs.

---

# Page: Function Signatures

# Function Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/abstract_domain/data.rs](src/cwe_checker_lib/src/abstract_domain/data.rs)
- [src/cwe_checker_lib/src/analysis/function_signature/access_pattern.rs](src/cwe_checker_lib/src/analysis/function_signature/access_pattern.rs)
- [src/cwe_checker_lib/src/analysis/function_signature/context/tests.rs](src/cwe_checker_lib/src/analysis/function_signature/context/tests.rs)
- [src/cwe_checker_lib/src/analysis/function_signature/global_var_propagation.rs](src/cwe_checker_lib/src/analysis/function_signature/global_var_propagation.rs)
- [src/cwe_checker_lib/src/analysis/function_signature/mod.rs](src/cwe_checker_lib/src/analysis/function_signature/mod.rs)
- [src/cwe_checker_lib/src/analysis/function_signature/state/tests.rs](src/cwe_checker_lib/src/analysis/function_signature/state/tests.rs)
- [src/cwe_checker_lib/src/intermediate_representation/mod.rs](src/cwe_checker_lib/src/intermediate_representation/mod.rs)
- [src/cwe_checker_lib/src/utils/arguments.rs](src/cwe_checker_lib/src/utils/arguments.rs)
- [src/cwe_checker_lib/src/utils/arguments/tests.rs](src/cwe_checker_lib/src/utils/arguments/tests.rs)

</details>



## Purpose and Scope

The Function Signatures analysis is a core component of the cwe_checker that infers parameter information and access patterns for functions in a binary. This module performs a fixpoint computation to determine which registers and stack locations are used as parameters for each function, and how these parameters are accessed (read, dereferenced for reading, or dereferenced for writing). This information is essential for cross-function analysis and detecting various security vulnerabilities.

This page covers the Function Signature analysis component, its structure, computation algorithm, and how it integrates with other parts of the system. For Control Flow Graph information, see [Control Flow Analysis](#2.2).

## Function Signature Model

A function signature represents the interface of a function in terms of its parameters and their usage patterns. In cwe_checker, this is modeled by the `FunctionSignature` struct:

```mermaid
classDiagram
    class FunctionSignature {
        +BTreeMap~AbstractLocation, AccessPattern~ parameters
        +BTreeMap~AbstractLocation, AccessPattern~ global_parameters
        +new()
        +merge_with_fn_sig_of_state()
        +sanitize()
        +get_stack_params_total_size()
    }

    class AccessPattern {
        +bool dereferenced
        +bool read
        +bool mutably_dereferenced
        +new()
        +with_read_flag()
        +with_dereference_flag()
        +with_mutably_dereferenced_flag()
    }

    class AbstractLocation {
        +Register(Variable)
        +GlobalAddress{address, size}
        +Pointer(Variable, AbstractMemoryLocation)
        +GlobalPointer(address, AbstractMemoryLocation)
    }

    FunctionSignature "1" -- "many" AccessPattern
    FunctionSignature -- AbstractLocation
    AccessPattern -- AbstractLocation
```

Sources: [src/cwe_checker_lib/src/analysis/function_signature/mod.rs:203-211](), [src/cwe_checker_lib/src/analysis/function_signature/access_pattern.rs:5-14]()

## Parameter Access Patterns

The `AccessPattern` tracks how a parameter is used within a function:

```mermaid
flowchart TD
    subgraph "AccessPattern"
        Read["Read: Parameter value is used"]
        Deref["Dereferenced: Used as pointer for reading"]
        MutDeref["Mutably Dereferenced: Used as pointer for writing"]
    end

    Parameter --> AccessPattern
    AccessPattern --> Analysis["Security Analysis"]
```

Each flag represents a different kind of access:
- `read`: The parameter was used in computation or stored somewhere
- `dereferenced`: The parameter was used to compute a pointer that was read from
- `mutably_dereferenced`: The parameter was used to compute a pointer that was written to

These patterns are rendered as a three-character string where each position represents one of the flags (`r` for read, `d` for dereferenced, `w` for mutably dereferenced). For example, "r--" means a parameter is only read, while "rd-" means it's read and dereferenced for reading.

Sources: [src/cwe_checker_lib/src/analysis/function_signature/access_pattern.rs:115-132]()

## Function Signature Computation

The function signature analysis computes parameter information using a fixpoint algorithm:

```mermaid
flowchart LR
    Project["Program IR"] --> FixpointAlgo["Fixpoint Algorithm"]
    FixpointAlgo --> TrackValues["Track Register and Stack Values"]
    TrackValues --> CollectAccesses["Collect Parameter Accesses"]
    CollectAccesses --> RecordPatterns["Record Access Patterns"]
    RecordPatterns --> PropagateGlobals["Propagate Global Variables"]
    PropagateGlobals --> FunctionSigs["Function Signatures"]
```

The computation follows these steps:
1. Initialize parameter candidates from calling convention registers
2. Gradually increase pointer recursion depth limit in the fixpoint computation
3. Extract function signatures from the computed fixpoint
4. Sanitize parameters (removing return addresses, merging intersecting stack parameters)
5. Propagate global variables through the call graph

The `compute_function_signatures` function orchestrates this process and returns a map from function TIDs to their signatures.

Sources: [src/cwe_checker_lib/src/analysis/function_signature/mod.rs:61-201]()

## Global Variable Propagation

Global variables are propagated through the call graph in two phases:

```mermaid
flowchart TD
    CallGraph["Program Call Graph"] --> TopDown["Top-Down: Propagate Known Globals"]
    TopDown --> KnownGlobals["Known Globals Map"] 
    KnownGlobals --> BottomUp["Bottom-Up: Propagate Access Patterns"]
    BottomUp --> ParentAddition["Add Parent Locations"]
    ParentAddition --> FinalSigs["Final Function Signatures"]
```

1. **Top-Down Knowledge Propagation**: Determines which global variables are known to each function or its callers
2. **Bottom-Up Access Pattern Propagation**: Propagates access patterns from callees to callers
3. **Parent Location Addition**: Ensures parent locations of nested globals are included

This ensures that if a function and its callee both access the same global variable, the function knows how the callee might modify it. Global variables are only propagated if they are known to the caller.

Sources: [src/cwe_checker_lib/src/analysis/function_signature/global_var_propagation.rs:277-286]()

## Detection of Variadic Function Parameters

For variadic functions (like printf or sprintf), the analysis can extract parameter information from format strings:

```mermaid
flowchart TD
    FormatString["Format String Extraction"] --> ParseFormat["Parse Format Specifiers"]
    ParseFormat --> DetermineTypes["Determine Parameter Types"]
    DetermineTypes --> LocateParameters["Calculate Parameter Locations"]
    LocateParameters --> Parameters["Function Parameters"]
```

For functions like sprintf, the analysis:
1. Extracts the format string from memory
2. Parses format specifiers using regex
3. Determines parameter types based on specifiers
4. Calculates parameter locations (register or stack)

This allows detection of variable arguments based on format string content.

Sources: [src/cwe_checker_lib/src/utils/arguments.rs:102-142](), [src/cwe_checker_lib/src/utils/arguments.rs:56-100]()

## Integration with Other Analyses

Function signatures provide essential information to other CWE checkers:

```mermaid
flowchart LR
    FunctionSigs["Function Signatures"] --> PointInf["Pointer Inference"]
    FunctionSigs --> StringAbs["String Abstraction"]
    FunctionSigs --> CWECheckers["CWE Checkers"]
    
    subgraph "Security Check Examples"
        BufferCheck["Buffer Overflow Checks"]
        CommandCheck["Command Injection Checks"]
        TOCTOUCheck["TOCTOU Checks"]
    end
    
    CWECheckers --> SecurityCheck["Security Check Examples"]
```

By understanding how parameters and global variables are used across function boundaries, function signatures enable more precise analysis of potential vulnerabilities.

Sources: [src/cwe_checker_lib/src/analysis/function_signature/mod.rs:1-37]()

## Limitations

The function signature analysis has several known limitations:

| Limitation | Description |
|------------|-------------|
| Overapproximation | May generate more input parameters than actually exist |
| Parameter registers | Only registers in the standard calling convention are considered |
| Variadic functions | Parameters for some variadic functions may be missed |
| Floating point registers | Base registers may be incorrectly detected as parameters |
| Nested parameters | Tracking uses heuristics that may not always be sound |
| Recursion depth | Nesting depth is limited to avoid infinite recursion |
| Arrays | May generate parameters for individual array elements |

These limitations are documented in the module to set appropriate expectations for the analysis results.

Sources: [src/cwe_checker_lib/src/analysis/function_signature/mod.rs:14-36]()

## Function Signature Data Structure

The `FunctionSignature` structure contains two main components:

```
FunctionSignature
├── parameters: Map<AbstractLocation, AccessPattern>
└── global_parameters: Map<AbstractLocation, AccessPattern>
```

The `parameters` field maps parameter locations (register or stack) to their access patterns, while `global_parameters` tracks global memory locations accessed by the function.

Special handling is implemented for stack parameters, including sanitization to remove the return address and merging of intersecting parameters.

Sources: [src/cwe_checker_lib/src/analysis/function_signature/mod.rs:203-211](), [src/cwe_checker_lib/src/analysis/function_signature/mod.rs:285-301]()

---

# Page: CWE Checkers

# CWE Checkers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES.md](CHANGES.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [src/caller/Cargo.toml](src/caller/Cargo.toml)
- [src/caller/src/cfg_stats.rs](src/caller/src/cfg_stats.rs)
- [src/config.json](src/config.json)
- [src/cwe_checker_lib/Cargo.toml](src/cwe_checker_lib/Cargo.toml)
- [src/cwe_checker_lib/src/checkers.rs](src/cwe_checker_lib/src/checkers.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs](src/cwe_checker_lib/src/checkers/cwe_119/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_332.rs](src/cwe_checker_lib/src/checkers/cwe_332.rs)
- [src/cwe_checker_lib/src/checkers/cwe_337.rs](src/cwe_checker_lib/src/checkers/cwe_337.rs)
- [src/cwe_checker_lib/src/checkers/cwe_476.rs](src/cwe_checker_lib/src/checkers/cwe_476.rs)
- [src/cwe_checker_lib/src/checkers/cwe_78.rs](src/cwe_checker_lib/src/checkers/cwe_78.rs)
- [src/cwe_checker_lib/src/checkers/cwe_782.rs](src/cwe_checker_lib/src/checkers/cwe_782.rs)
- [src/cwe_checker_lib/src/lib.rs](src/cwe_checker_lib/src/lib.rs)
- [src/installer/Cargo.toml](src/installer/Cargo.toml)
- [test/Cargo.toml](test/Cargo.toml)

</details>



This document provides a detailed overview of the CWE (Common Weakness Enumeration) checker modules implemented in the cwe_checker system. These modules detect specific security vulnerabilities in binary code through various static analysis techniques. For information about the underlying analysis algorithms, see [Architecture](#2), and for information about implementing your own checker, see [Development and Testing](#5).

## Purpose and Scope

CWE checkers are specialized analysis modules that detect specific types of security vulnerabilities in binary code. Each checker is designed to identify a particular class of vulnerability or bug pattern as defined by the Common Weakness Enumeration (CWE) standard. The checkers utilize various core analyses, such as pointer inference and string abstraction, to detect potential security issues in binaries without requiring the source code.

## Architecture Overview

### CWE Checker Framework

```mermaid
graph TD
    subgraph "Analysis Pipeline"
        IR["Intermediate Representation"]
        CoreAnalyses["Core Analyses"]
        CWECheckers["CWE Checkers"]
        Results["Results Generation"]
    end

    IR --> CoreAnalyses
    CoreAnalyses --> CWECheckers
    CWECheckers --> Results

    subgraph "Core Analyses"
        PI["Pointer Inference"]
        SA["String Abstraction"]
        FS["Function Signatures"]
        CG["Call Graph"]
    end

    subgraph "CWE Modules" 
        CWE119["CWE-119: Buffer Overflow"]
        CWE476["CWE-476: NULL Pointer"]
        CWE78["CWE-78: Command Injection"]
        CWE416["CWE-416: Use After Free"]
        OtherCWEs["Other CWE Modules..."]
    end

    CoreAnalyses --> PI
    CoreAnalyses --> SA
    CoreAnalyses --> FS
    CoreAnalyses --> CG

    CWECheckers --> CWE119
    CWECheckers --> CWE476
    CWECheckers --> CWE78
    CWECheckers --> CWE416  
    CWECheckers --> OtherCWEs

    PI --> CWE119
    PI --> CWE476
    PI --> CWE416
    SA --> CWE78

    Config["Configuration File"] --> CWECheckers
```

Sources: [src/cwe_checker_lib/src/checkers.rs:100-123](), [src/cwe_checker_lib/src/lib.rs:1-87]()

### CWE Checker Module Structure

```mermaid
classDiagram
    class CweModule {
        +name: &str
        +version: &str
        +run: CweModuleFn
    }
    
    class CweWarning {
        +name: String
        +version: String
        +description: String
        +addresses: Vec~String~
        +tids: Vec~String~
        +symbols: Vec~String~
        +other: Vec~Vec~String~~
    }
    
    class CheckCWEFunction {
        +check_cwe(analysis_results, config, debug_settings): WithLogs~Vec~CweWarning~~
    }
    
    CweModule --> CheckCWEFunction: contains
    CheckCWEFunction --> CweWarning: generates
```

Sources: [src/cwe_checker_lib/src/checkers.rs:42-98]()

## Implemented CWE Checkers

The cwe_checker currently implements the following CWE checks:

| CWE ID | Description | Key Analysis Used | Configuration Parameter | 
|--------|-------------|-------------------|-------------------------|
| CWE-78 | OS Command Injection | String Abstraction | `system_symbols` |
| CWE-119 | Buffer Overflow | Pointer Inference | N/A |
| CWE-134 | Format String Vulnerability | String Abstraction | `format_string_symbols`, `format_string_index` |
| CWE-190 | Integer Overflow | Abstract Interpretation | `symbols` |
| CWE-215 | Information Exposure Through Debug Info | Symbol Analysis | `symbols` |
| CWE-243 | Chroot Jail Issues | Pattern Matching | `pairs`, `priviledge_dropping_functions` |
| CWE-252 | Unchecked Return Value | Static Analysis | `symbols`, `strict_symbols`, `strict_mode` |
| CWE-332 | Insufficient Entropy in PRNG | Pattern Matching | `pairs` |
| CWE-337 | Predictable Seed in PRNG | Taint Analysis | `sources`, `seeding_functions` |
| CWE-367 | TOCTOU Race Condition | Pattern Matching | `pairs` |
| CWE-416 | Use After Free | Pointer Inference | `deallocation_symbols` |
| CWE-426 | Untrusted Search Path | Pattern Matching | `symbols` |
| CWE-467 | Use of sizeof() on Pointer Type | Pattern Matching | `symbols` |
| CWE-476 | NULL Pointer Dereference | Taint Analysis | `symbols`, `parameters` |
| CWE-560 | Use of umask() with chmod-style Argument | Pattern Matching | N/A |
| CWE-676 | Use of Potentially Dangerous Function | Pattern Matching | `symbols` |
| CWE-782 | Exposed IOCTL with Insufficient Access Control | Pattern Matching | N/A |
| CWE-789 | Memory Allocation with Excessive Size Value | Pointer Inference | `stack_threshold`, `heap_threshold`, `symbols` |

Sources: [README.md:105-125](), [src/config.json:1-436](), [src/cwe_checker_lib/src/checkers.rs:16-33]()

### Checker Categories

The CWE checkers can be categorized based on the type of vulnerability they detect:

```mermaid
graph LR
    subgraph "CWE Checker Categories"
        direction TB
        
        subgraph "Memory Safety"
            CWE119["CWE-119: Buffer Overflow"]
            CWE416["CWE-416: Use After Free"]
            CWE476["CWE-476: NULL Pointer Dereference"]
            CWE789["CWE-789: Excessive Allocation Size"]
        end
        
        subgraph "Input Validation"
            CWE78["CWE-78: OS Command Injection"]
            CWE134["CWE-134: Format String Vulnerability"]
        end
        
        subgraph "Numeric Issues"
            CWE190["CWE-190: Integer Overflow"]
            CWE467["CWE-467: sizeof() on Pointer Type"]
        end
        
        subgraph "Crypto/RNG Issues"
            CWE332["CWE-332: Insufficient Entropy"]
            CWE337["CWE-337: Predictable PRNG Seed"]
        end
        
        subgraph "API Misuse"
            CWE243["CWE-243: Chroot Jail Issues"]
            CWE252["CWE-252: Unchecked Return Value"]
            CWE367["CWE-367: TOCTOU Race Condition"]
            CWE560["CWE-560: umask Misuse"]
            CWE676["CWE-676: Dangerous Function Use"]
            CWE782["CWE-782: Exposed IOCTL"]
        end
        
        subgraph "Information Disclosure"
            CWE215["CWE-215: Debug Information Exposure"]
            CWE426["CWE-426: Untrusted Search Path"]
        end
    end
```

Sources: [README.md:105-125](), [src/cwe_checker_lib/src/checkers.rs:16-33]()

## Configuration System

Each CWE checker is configured through the `config.json` file. The configuration options are structured by CWE ID, with specific parameters for each checker.

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        ConfigFile["config.json"] --> Parser["JSON Parser"]
        Parser --> CWEConfig["CWE-specific Configuration"]
        CWEConfig --> Checker["CWE Checker Module"]
        Checker --> Analysis["Analysis Execution"]
        Analysis --> Results["CWE Warnings"]
    end
```

Sources: [src/config.json:1-436](), [src/cwe_checker_lib/src/checkers/cwe_78.rs:77-82]()

### Example Configuration (CWE-78: OS Command Injection)

The configuration for the CWE-78 checker specifies the system symbols that should be checked for potential command injection vulnerabilities:

```json
"CWE78": {
  "system_symbols": [
    "system"
  ]
}
```

This tells the checker to analyze calls to the `system()` function for potential command injection vulnerabilities.

Sources: [src/config.json:2-6](), [src/cwe_checker_lib/src/checkers/cwe_78.rs:65-69]()

## Implementation Details

### Core Checker Structure

Each CWE checker follows a common pattern:

1. It uses the `cwe_module!` macro to define its metadata and configuration schema
2. It implements a `check_cwe` function that serves as the entry point
3. It returns a `WithLogs<Vec<CweWarning>>` containing detected issues and log messages

Example from CWE-78 implementation:

```mermaid
flowchart TD
    subgraph "CWE-78 Checker Implementation"
        Config["Parse Configuration"] --> StringAbstraction["Get String Abstraction Results"]
        StringAbstraction --> SystemSymbols["Find System Symbol Calls"]
        SystemSymbols --> CheckParameters["Check Call Parameters"]
        CheckParameters --> GenerateWarnings["Generate CWE Warnings"]
    end
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_78.rs:1-257]()

### Checker Registration

All CWE checkers are registered in the `get_modules()` function in the `checkers.rs` file, which returns a vector of all available checker modules:

```rust
pub fn get_modules() -> Vec<&'static CweModule> {
    vec![
        &crate::checkers::cwe_78::CWE_MODULE,
        &crate::checkers::cwe_119::CWE_MODULE,
        &crate::checkers::cwe_134::CWE_MODULE,
        // ...and more
    ]
}
```

Sources: [src/cwe_checker_lib/src/checkers.rs:100-123]()

### Checker Dependencies

Most CWE checkers depend on the results of core analyses such as:

- **Pointer Inference**: Tracks memory objects and pointer values
- **String Abstraction**: Tracks string values and operations
- **Function Signatures**: Models function behaviors
- **Call Graph**: Maps caller-callee relationships

The dependency pattern varies by checker:

```mermaid
flowchart LR
    subgraph "Analysis Dependencies"
        direction TB
        PointerInference["Pointer Inference"] --> CWE119["CWE-119: Buffer Overflow"]
        PointerInference --> CWE416["CWE-416: Use After Free"]
        PointerInference --> CWE476["CWE-476: NULL Pointer"]
        StringAbstraction["String Abstraction"] --> CWE78["CWE-78: Command Injection"]
        StringAbstraction --> CWE134["CWE-134: Format String"]
        FunctionSignatures["Function Signatures"] --> CWE367["CWE-367: TOCTOU"]
    end
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs:15-21](), [src/cwe_checker_lib/src/checkers/cwe_78.rs:12-18](), [src/cwe_checker_lib/src/checkers/cwe_476.rs:10-13]()

## Checker Execution Flow

The typical execution flow of a CWE checker is as follows:

```mermaid
sequenceDiagram
    participant MainPipeline as "Main Analysis Pipeline"
    participant CoreAnalyses as "Core Analyses"
    participant CWEChecker as "CWE Checker"
    participant Config as "Configuration"
    participant Results as "Results Collection"
    
    MainPipeline->>CoreAnalyses: Run core analyses
    CoreAnalyses-->>MainPipeline: Return analysis results
    MainPipeline->>CWEChecker: Call check_cwe()
    CWEChecker->>Config: Read checker configuration
    Config-->>CWEChecker: Return checker-specific config
    CWEChecker->>CoreAnalyses: Query analysis results
    CoreAnalyses-->>CWEChecker: Return requested data
    CWEChecker->>CWEChecker: Perform checker-specific analysis
    CWEChecker->>Results: Generate CWE warnings
    Results-->>MainPipeline: Return warnings with logs
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs:90-125](), [src/cwe_checker_lib/src/checkers/cwe_78.rs:72-146]()

## Special Case: Linux Kernel Module Support

The cwe_checker has specific support for analyzing Linux Kernel Modules (LKMs). Only a subset of CWE checkers are applicable for LKM analysis:

```
CWE134, CWE190, CWE215, CWE252, CWE416, CWE457, CWE467, CWE476, CWE676, CWE789
```

These checkers are configured with a separate configuration file (`lkm_config.json`).

Sources: [src/cwe_checker_lib/src/checkers.rs:10-14](), [src/cwe_checker_lib/src/lib.rs:33-36]()

## Warning Generation

CWE checkers generate standardized warning objects that contain:

- CWE name and version
- Description of the detected issue
- Addresses in the binary where the issue occurs
- TIDs (Term IDs) related to the issue
- Relevant symbol names and additional context information

This common warning format allows for consistent presentation of results across different output formats (CLI, JSON, Ghidra plugin, etc.).

Example warning structure from CWE-78:

```rust
CweWarning::new(
    String::from(CWE_MODULE.name),
    String::from(CWE_MODULE.version),
    description,
)
.addresses(vec![jmp_tid.address().to_string()])
.tids(vec![format!("{jmp_tid}")])
.symbols(vec![String::from(sub_name)])
.other(vec![vec![
    String::from("OS Command Injection"),
    symbol_name.to_string(),
]])
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_78.rs:239-257]()

## Summary

The CWE checkers form the core security analysis capabilities of the cwe_checker tool. Each checker implements detection logic for a specific vulnerability class, leveraging the results of common core analyses. The checkers are configured through a JSON configuration file, and their warnings are presented in a standardized format across different output interfaces.

Understanding the implementation of existing checkers provides the foundation for extending the cwe_checker with new vulnerability detection capabilities or improving the existing ones.

---

# Page: Memory Safety Checks

# Memory Safety Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/analysis/pointer_inference/context/mod.rs](src/cwe_checker_lib/src/analysis/pointer_inference/context/mod.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/context/tests.rs](src/cwe_checker_lib/src/analysis/pointer_inference/context/tests.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs](src/cwe_checker_lib/src/analysis/pointer_inference/context/trait_impls.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs](src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/state/access_handling.rs](src/cwe_checker_lib/src/analysis/pointer_inference/state/access_handling.rs)
- [src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs](src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs)
- [src/cwe_checker_lib/src/analysis/string_abstraction/context/symbol_calls.rs](src/cwe_checker_lib/src/analysis/string_abstraction/context/symbol_calls.rs)
- [src/cwe_checker_lib/src/analysis/string_abstraction/context/symbol_calls/sprintf.rs](src/cwe_checker_lib/src/analysis/string_abstraction/context/symbol_calls/sprintf.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/context/bounds_computation.rs](src/cwe_checker_lib/src/checkers/cwe_119/context/bounds_computation.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/context/mod.rs](src/cwe_checker_lib/src/checkers/cwe_119/context/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/context/param_replacement.rs](src/cwe_checker_lib/src/checkers/cwe_119/context/param_replacement.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/context/tests.rs](src/cwe_checker_lib/src/checkers/cwe_119/context/tests.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/context/trait_impls.rs](src/cwe_checker_lib/src/checkers/cwe_119/context/trait_impls.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/state.rs](src/cwe_checker_lib/src/checkers/cwe_119/state.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/stubs.rs](src/cwe_checker_lib/src/checkers/cwe_119/stubs.rs)
- [src/cwe_checker_lib/src/checkers/cwe_134.rs](src/cwe_checker_lib/src/checkers/cwe_134.rs)
- [src/cwe_checker_lib/src/checkers/cwe_190.rs](src/cwe_checker_lib/src/checkers/cwe_190.rs)
- [src/cwe_checker_lib/src/checkers/cwe_243.rs](src/cwe_checker_lib/src/checkers/cwe_243.rs)
- [src/cwe_checker_lib/src/checkers/cwe_252.rs](src/cwe_checker_lib/src/checkers/cwe_252.rs)
- [src/cwe_checker_lib/src/checkers/cwe_367.rs](src/cwe_checker_lib/src/checkers/cwe_367.rs)
- [src/cwe_checker_lib/src/checkers/cwe_416/context.rs](src/cwe_checker_lib/src/checkers/cwe_416/context.rs)
- [src/cwe_checker_lib/src/checkers/cwe_416/mod.rs](src/cwe_checker_lib/src/checkers/cwe_416/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_416/state.rs](src/cwe_checker_lib/src/checkers/cwe_416/state.rs)
- [src/cwe_checker_lib/src/checkers/cwe_426.rs](src/cwe_checker_lib/src/checkers/cwe_426.rs)
- [src/cwe_checker_lib/src/checkers/cwe_467.rs](src/cwe_checker_lib/src/checkers/cwe_467.rs)
- [src/cwe_checker_lib/src/checkers/cwe_560.rs](src/cwe_checker_lib/src/checkers/cwe_560.rs)
- [src/cwe_checker_lib/src/checkers/cwe_676.rs](src/cwe_checker_lib/src/checkers/cwe_676.rs)
- [src/cwe_checker_lib/src/checkers/cwe_789.rs](src/cwe_checker_lib/src/checkers/cwe_789.rs)
- [src/cwe_checker_lib/src/intermediate_representation/macros/mod.rs](src/cwe_checker_lib/src/intermediate_representation/macros/mod.rs)
- [src/cwe_checker_lib/src/pipeline/results.rs](src/cwe_checker_lib/src/pipeline/results.rs)

</details>



This page documents the memory safety checks implemented in cwe_checker, which detect potential memory-related vulnerabilities in binary code. These checks identify issues such as buffer overflows, use-after-free, NULL pointer dereferences, and other memory-related problems that could lead to application crashes or security vulnerabilities.

The memory safety checks analyze how a program accesses memory and interacts with memory management functions to identify potentially unsafe operations. These checks build upon the results of the [Pointer Inference analysis](#2.3) which tracks memory objects and pointer values throughout program execution.

## Memory Safety Check Overview

The cwe_checker implements several memory safety checks that detect different types of memory safety violations:

```mermaid
graph TD
    subgraph "Memory Safety Checks"
        direction LR
        CWE119["CWE-119: Buffer Overflow
        Detects out-of-bounds memory accesses"]
        CWE416["CWE-416: Use After Free
        Detects accesses to freed memory"]
        CWE476["CWE-476: NULL Pointer Dereference
        Detects dereferences of NULL pointers"]
        CWE134["CWE-134: Format String
        Detects externally controlled format strings"]
        CWE190["CWE-190: Integer Overflow
        Detects integer overflow in allocation size"]
        CWE789["CWE-789: Memory Allocation
        Detects excessive memory allocation"]
        CWE467["CWE-467: Sizeof Pointer
        Detects using sizeof on pointer types"]
    end
    
    PI["Pointer Inference Analysis
    Tracks memory objects and pointer values"] --> CWE119
    PI --> CWE416
    PI --> CWE476
    PI --> CWE134
    PI --> CWE190
    PI --> CWE789
    PI --> CWE467
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:1-43](), [src/cwe_checker_lib/src/checkers/cwe_119/context/mod.rs:1-20](), [src/cwe_checker_lib/src/checkers/cwe_416/mod.rs:1-73](), [src/cwe_checker_lib/src/checkers/cwe_134.rs:1-25](), [src/cwe_checker_lib/src/checkers/cwe_190.rs:1-31](), [src/cwe_checker_lib/src/checkers/cwe_789.rs:1-25](), [src/cwe_checker_lib/src/checkers/cwe_467.rs:1-24]()

## Pointer Inference Foundation

The memory safety checks rely on the Pointer Inference analysis, which tracks memory objects and pointers throughout program execution. This analysis provides essential information about memory allocations, object boundaries, and pointer targets, which is then used by the memory safety checks.

```mermaid
graph TD
    subgraph "Pointer Inference Analysis"
        direction TB
        PI["PointerInference"] --> State
        PI --> Object
        PI --> ObjectList
        
        State["State
        Tracks register values and memory objects"] 
        State --> Register["Register Map
        Variable → Data"]
        State --> Memory["Memory Objects
        AbstractIdentifier → AbstractObject"]
        
        Object["AbstractObject
        Represents a memory region"] --> MemRegion["Memory Region
        Offset → Value"]
        
        ObjectList["AbstractObjectList
        Manages collection of objects"]
    end
    
    PI --> CWE["Memory Safety Checks"]
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:27-68](), [src/cwe_checker_lib/src/analysis/pointer_inference/state/mod.rs:18-50](), [src/cwe_checker_lib/src/analysis/pointer_inference/object.rs]()

## Buffer Overflow Detection (CWE-119)

The Buffer Overflow checker detects potential out-of-bounds memory accesses by analyzing memory operations and comparing accessed memory regions with object boundaries. It tracks the bounds of memory objects and checks whether memory accesses stay within these bounds.

```mermaid
flowchart TD
    subgraph "CWE-119 Buffer Overflow Detection"
        MemAccess["Memory Access
        Load/Store instruction or function parameter"] --> CheckAccess
        
        CheckAccess["Check Address Access
        Compare access with object bounds"] --> ComputeBounds
        
        ComputeBounds["Compute Bounds
        Determine object size based on type"] --> HeapBounds["Heap Object Bounds
        Based on allocation size"]
        ComputeBounds --> StackBounds["Stack Object Bounds
        Based on function signature"]
        ComputeBounds --> GlobalBounds["Global Object Bounds
        Based on binary analysis"]
        
        CheckAccess --> OutOfBounds{{"Is access 
        out-of-bounds?"}}
        
        OutOfBounds -->|"Yes"| GenerateWarning["Generate CWE-119 warning"]
        OutOfBounds -->|"No"| Safe["Safe access"]
    end
```

When the checker detects a potential out-of-bounds memory access, it generates a CWE-119 warning with contextual information about the access, including:
- The memory location being accessed
- The boundaries of the memory object
- The size of the access
- The call path that led to the problem

Sources: [src/cwe_checker_lib/src/checkers/cwe_119/context/mod.rs:20-73](), [src/cwe_checker_lib/src/checkers/cwe_119/state.rs:14-50](), [src/cwe_checker_lib/src/checkers/cwe_119/context/bounds_computation.rs:1-39]()

### Memory Object Boundary Computation

The checker determines object boundaries based on the object type:

| Object Type | Lower Bound | Upper Bound Determination |
|-------------|-------------|---------------------------|
| Heap | 0 | Based on allocation size from malloc/calloc/realloc calls |
| Stack | Varies | Based on function parameter access patterns and calling convention |
| Global | 0 | Based on binary analysis and adjacent global variables |
| Parameter | 0 | Based on parameter size in function signature |

Sources: [src/cwe_checker_lib/src/checkers/cwe_119/context/bounds_computation.rs:39-180]()

### External Function Handling

The checker implements special handling for common C library functions that operate on memory buffers, including:

| Function Category | Examples | Checks Performed |
|-------------------|----------|------------------|
| String functions | `strcpy`, `strncpy`, `strncat` | Checks buffer sizes and string lengths |
| Memory functions | `memcpy`, `memset`, `memmove` | Checks buffer sizes against size parameters |
| I/O functions | `read`, `write`, `fread` | Checks buffer sizes against count parameters |
| Format functions | `sprintf`, `snprintf` | Checks buffer sizes against format constraints |

Sources: [src/cwe_checker_lib/src/checkers/cwe_119/stubs.rs:15-70]()

## Use After Free Detection (CWE-416)

The Use After Free checker tracks memory objects that have been freed and detects when they are accessed afterward, potentially leading to memory corruption or unexpected behavior.

```mermaid
flowchart TD
    subgraph "CWE-416 Use After Free Detection"
        FreeCall["Deallocation Call
        free(), delete, etc."] --> MarkObjects
        
        MarkObjects["Mark Objects as Dangling
        Track which objects are freed"] --> AccessCheck
        
        MemAccess["Memory Access or Function Parameter"] --> AccessCheck
        
        AccessCheck["Check for Dangling Access
        Is the accessed object dangling?"] --> IsDangling{{"Is object
        dangling?"}}
        
        IsDangling -->|"Yes"| GenerateWarning["Generate CWE-416 warning"]
        IsDangling -->|"No"| Safe["Safe access"]
    end
```

The checker maintains the following state:
- A list of memory objects that have been freed
- The path to the free site for each object
- A flag indicating whether a warning has already been generated for the object

When the checker detects a use after free, it generates a CWE-416 warning with contextual information, including:
- The memory location being accessed
- The location where the memory was freed
- The call path connecting the free and the access

Sources: [src/cwe_checker_lib/src/checkers/cwe_416/mod.rs:73-160](), [src/cwe_checker_lib/src/checkers/cwe_416/state.rs:14-85](), [src/cwe_checker_lib/src/checkers/cwe_416/context.rs:15-73]()

### Memory Object State Tracking

The checker tracks the state of memory objects:

```mermaid
stateDiagram-v2
    [*] --> Live: Object Allocated
    Live --> Dangling: Object Freed
    Dangling --> Flagged: Use After Free Detected
    Flagged --> Flagged: Subsequent Uses (No New Warnings)
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_416/state.rs:10-58]()

### Path-Sensitive Warnings

The checker maintains detailed path information to ensure precise warning generation:

```mermaid
graph TD
    subgraph "CWE-416 Warning Context"
        Warning["CWE Warning"] --> Object["Dangling Object ID"]
        Warning --> FreePath["Path to Free Site"]
        Warning --> RootFunction["Root Function"]
        Warning --> CallGraph["Relevant Call Graph"]
    end
```

This ensures that warnings provide sufficient context about how the use-after-free vulnerability occurs, making it easier to diagnose and fix the issue.

Sources: [src/cwe_checker_lib/src/checkers/cwe_416/mod.rs:165-296]()

## NULL Pointer Dereference (CWE-476)

The NULL Pointer Dereference check is integrated into the Pointer Inference analysis and detects potential dereferences of NULL pointers, which can cause program crashes.

```mermaid
flowchart TD
    subgraph "CWE-476 NULL Pointer Dereference Detection"
        MemAccess["Memory Access
        Load/Store instruction"] --> CheckNull
        
        CheckNull["Check for NULL Pointers
        Is the pointer potentially NULL?"] --> IsNull{{"Could pointer
        be NULL?"}}
        
        IsNull -->|"Yes"| GenerateWarning["Generate CWE-476 warning"]
        IsNull -->|"No"| Safe["Safe access"]
    end
```

Sources: [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:9-17](), [src/cwe_checker_lib/src/analysis/pointer_inference/context/mod.rs:295-310](), [src/cwe_checker_lib/src/analysis/pointer_inference/state/access_handling.rs:309-368]()

## Format String Vulnerability (CWE-134)

The Format String Vulnerability checker detects cases where a format string passed to functions like `printf` and `sprintf` may be externally controlled, which can lead to memory corruption or information disclosure.

```mermaid
flowchart TD
    subgraph "CWE-134 Format String Vulnerability Detection"
        FormatFunc["Format Function Call
        printf, sprintf, etc."] --> GetFormatString
        
        GetFormatString["Locate Format String Parameter"] --> CheckLocation
        
        CheckLocation["Check String Location
        Where is the format string stored?"] --> Location{{"String location?"}}
        
        Location -->|"Global Readable Memory"| Safe["Safe format string"]
        Location -->|"Global Writable Memory"| Warn["Potentially unsafe"]
        Location -->|"Non-global Memory"| Warn
        
        Warn --> GenerateWarning["Generate CWE-134 warning"]
    end
```

The checker categorizes the location of the format string into:
- Global readable memory (safe)
- Global writable memory (potentially unsafe)
- Non-global memory (potentially unsafe)

Sources: [src/cwe_checker_lib/src/checkers/cwe_134.rs:29-73](), [src/cwe_checker_lib/src/checkers/cwe_134.rs:127-190]()

## Other Memory Safety Checks

Several other memory safety checks are implemented:

### Integer Overflow in Allocations (CWE-190)

Detects potential integer overflows in memory allocation size calculations, which could lead to buffer overflows.

```mermaid
flowchart TD
    subgraph "CWE-190 Integer Overflow Detection"
        AllocationCall["Memory Allocation Call
        malloc, calloc, realloc"] --> FindMultiplication
        
        FindMultiplication["Check for Multiplication
        in Size Calculation"] --> HasMult{{"Contains
        multiplication?"}}
        
        HasMult -->|"Yes"| CheckOverflow["Check for Potential Overflow"]
        HasMult -->|"No"| Safe["No overflow risk"]
        
        CheckOverflow --> CanOverflow{{"Can
        overflow?"}}
        
        CanOverflow -->|"Yes"| GenerateWarning["Generate CWE-190 warning"]
        CanOverflow -->|"No"| Safe
    end
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_190.rs:31-73](), [src/cwe_checker_lib/src/checkers/cwe_190.rs:142-187]()

### Excessive Memory Allocation (CWE-789)

Detects potentially excessive memory allocations that could lead to resource exhaustion.

```mermaid
flowchart TD
    subgraph "CWE-789 Excessive Allocation Detection"
        AllocationCall["Memory Allocation
        malloc, stack allocation"] --> GetSize
        
        GetSize["Determine Allocation Size"] --> CheckThreshold
        
        CheckThreshold["Compare to Configured Threshold"] --> Excessive{{"Exceeds
        threshold?"}}
        
        Excessive -->|"Yes"| GenerateWarning["Generate CWE-789 warning"]
        Excessive -->|"No"| Safe["Reasonable allocation size"]
    end
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_789.rs:25-73](), [src/cwe_checker_lib/src/checkers/cwe_789.rs:129-201]()

### Sizeof on Pointer Type (CWE-467)

Detects cases where `sizeof(pointer)` might be used instead of `sizeof(pointee)` in memory allocation functions.

```mermaid
flowchart TD
    subgraph "CWE-467 Sizeof on Pointer Detection"
        AllocationCall["Memory Allocation Call
        malloc, calloc, etc."] --> CheckSize
        
        CheckSize["Check Size Parameter"] --> SizeValue{{"Size == 
        sizeof(void*)?"}}
        
        SizeValue -->|"Yes"| GenerateWarning["Generate CWE-467 warning"]
        SizeValue -->|"No"| Safe["Likely correct size"]
    end
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_467.rs:24-73](), [src/cwe_checker_lib/src/checkers/cwe_467.rs:109-128]()

## Implementation Architecture

The memory safety checks are implemented as modules that leverage the results of the Pointer Inference analysis. Each check follows a common pattern:

```mermaid
flowchart LR
    PI["Pointer Inference Results"] --> Checker["CWE Checker"]
    Checker --> Analysis["Analysis Logic"]
    Analysis --> Warning["Warning Generation"]
    
    subgraph "Checker Components"
        Config["Configuration
        From config.json"] --> Checker
        Context["Analysis Context
        Manages state and results"] --> Analysis
        State["Analysis State
        Tracks relevant information"] --> Analysis
    end
```

Each memory safety check module includes:
1. A context structure that maintains analysis state and references to required data
2. A state structure that tracks specific information needed for the check
3. Analysis logic that detects potential issues
4. Warning generation logic that creates appropriate CWE warnings

Sources: [src/cwe_checker_lib/src/checkers/cwe_119/context/mod.rs:10-40](), [src/cwe_checker_lib/src/checkers/cwe_416/mod.rs:80-100](), [src/cwe_checker_lib/src/analysis/pointer_inference/mod.rs:56-100]()

## Limitations and False Positives/Negatives

Each memory safety check has specific limitations and potential sources of false positives and negatives:

| Check | False Positives | False Negatives |
|-------|-----------------|-----------------|
| Buffer Overflow (CWE-119) | May report overflow for valid pointer arithmetic or safe cases with complex bounds | Limited tracking of array elements, infeasible paths |
| Use After Free (CWE-416) | Path-insensitive analysis may report UAF on infeasible paths | Arrays of memory objects not tracked, operations not recognized as deallocations |
| NULL Pointer (CWE-476) | Value analysis limitations may lead to false NULL detection | Analysis imprecision may miss NULL pointer cases |
| Format String (CWE-134) | Valid cases where format string is externally provided from trusted source | Format strings in complex control flow or data structures |
| Integer Overflow (CWE-190) | Safe operations with large values, false detection of multiplication | Integer overflow in addition/subtraction, complex expressions |

Sources: [src/cwe_checker_lib/src/checkers/cwe_416/mod.rs:40-72](), [src/cwe_checker_lib/src/checkers/cwe_119/context/bounds_computation.rs:150-190](), [src/cwe_checker_lib/src/checkers/cwe_190.rs:30-31]()

## Configuration

Memory safety checks are configurable through the configuration file, allowing customization of:

| Check | Configuration Options |
|-------|------------------------|
| CWE-119 (Buffer Overflow) | None (built into Pointer Inference) |
| CWE-416 (Use After Free) | `deallocation_symbols`: List of functions that free memory<br>`always_include_full_path_to_free_site`: Whether to include full path in warnings |
| CWE-134 (Format String) | `format_string_symbols`: List of functions taking format strings<br>`format_string_index`: Maps functions to parameter index of format string |
| CWE-190 (Integer Overflow) | `symbols`: List of allocation functions to check for integer overflow |
| CWE-789 (Excessive Allocation) | `stack_threshold`: Size threshold for stack allocations<br>`heap_threshold`: Size threshold for heap allocations<br>`symbols`: List of allocation functions to check |

Sources: [src/cwe_checker_lib/src/checkers/cwe_416/mod.rs:80-93](), [src/cwe_checker_lib/src/checkers/cwe_134.rs:43-53](), [src/cwe_checker_lib/src/checkers/cwe_789.rs:39-52]()

---

# Page: Input Validation Checks

# Input Validation Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/checkers/cwe_134.rs](src/cwe_checker_lib/src/checkers/cwe_134.rs)
- [src/cwe_checker_lib/src/checkers/cwe_190.rs](src/cwe_checker_lib/src/checkers/cwe_190.rs)
- [src/cwe_checker_lib/src/checkers/cwe_243.rs](src/cwe_checker_lib/src/checkers/cwe_243.rs)
- [src/cwe_checker_lib/src/checkers/cwe_252.rs](src/cwe_checker_lib/src/checkers/cwe_252.rs)
- [src/cwe_checker_lib/src/checkers/cwe_367.rs](src/cwe_checker_lib/src/checkers/cwe_367.rs)
- [src/cwe_checker_lib/src/checkers/cwe_416/mod.rs](src/cwe_checker_lib/src/checkers/cwe_416/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_426.rs](src/cwe_checker_lib/src/checkers/cwe_426.rs)
- [src/cwe_checker_lib/src/checkers/cwe_467.rs](src/cwe_checker_lib/src/checkers/cwe_467.rs)
- [src/cwe_checker_lib/src/checkers/cwe_560.rs](src/cwe_checker_lib/src/checkers/cwe_560.rs)
- [src/cwe_checker_lib/src/checkers/cwe_676.rs](src/cwe_checker_lib/src/checkers/cwe_676.rs)
- [src/cwe_checker_lib/src/checkers/cwe_789.rs](src/cwe_checker_lib/src/checkers/cwe_789.rs)
- [src/cwe_checker_lib/src/utils/binary.rs](src/cwe_checker_lib/src/utils/binary.rs)

</details>



This document describes the input validation checks implemented in the cwe_checker framework. These checks identify vulnerabilities where programs fail to properly validate input from external sources, leading to security issues such as command injection, format string vulnerabilities, and incorrect use of system calls.

For details on memory safety issues like buffer overflows and use-after-free vulnerabilities, see [Memory Safety Checks](#3.1).

## Overview of Input Validation Vulnerabilities

Input validation vulnerabilities occur when programs accept input from untrusted sources without properly verifying its content or format. The cwe_checker implements several checks to detect these vulnerabilities, focusing on patterns where malicious input could compromise system security.

```mermaid
flowchart TD
    subgraph "InputValidationVulnerabilities"
        FormatString["Format String\nVulnerabilities\n(CWE-134)"]
        UntrustedSearchPath["Untrusted Search Path\n(CWE-426)"]
        UncheckedReturnValue["Unchecked Return Value\n(CWE-252)"]
        TOCTOURace["Time-of-check Time-of-use\n(CWE-367)"]
        DangerousFunctions["Potentially Dangerous\nFunctions\n(CWE-676)"]
        UmaskArgs["Incorrect umask\nArguments\n(CWE-560)"]
        SizeofPointer["Sizeof on Pointer Type\n(CWE-467)"]
        ChrootIssues["Chroot Jail Issues\n(CWE-243)"]
    end

    Binary["Binary File"] --> DisassemblyEngine["Ghidra Disassembly"]
    DisassemblyEngine --> IntermediateRepresentation["Intermediate Representation"]
    IntermediateRepresentation --> CoreAnalyses["Core Analyses"]
    CoreAnalyses --> InputValidationVulnerabilities
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_134.rs:1-21](), [src/cwe_checker_lib/src/checkers/cwe_252.rs:1-36](, [src/cwe_checker_lib/src/checkers/cwe_367.rs:1-26]()

## Architecture of Input Validation Checks

The input validation checks in cwe_checker follow a consistent design pattern. Each check is implemented as a module that analyzes the intermediate representation (IR) of the binary code, often leveraging results from prior analyses like pointer inference.

```mermaid
classDiagram
    class CweModule {
        +name: String
        +version: String
        +check_function: fn
        +config: Config
    }
    
    class Config {
        +symbols: Vec~String~
        +additional_params: JSON
    }
    
    class CweWarning {
        +name: String
        +version: String
        +description: String
        +addresses: Vec~String~
        +tids: Vec~String~
        +symbols: Vec~String~
    }
    
    class AnalysisResults {
        +project: Project
        +pointer_inference: PointerInference
        +control_flow_graph: Graph
    }
    
    CweModule --> Config : "uses"
    CweModule --> AnalysisResults : "analyzes"
    CweModule --> CweWarning : "generates"
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_134.rs:44-53](, [src/cwe_checker_lib/src/checkers/cwe_252.rs:82-94]()

### Common Implementation Pattern

Most input validation checks follow a similar implementation pattern:

1. Define a module with a unique name and version
2. Specify configuration parameters (often including symbol names to check)
3. Implement a check function that:
   - Receives the analysis results and configuration
   - Identifies vulnerable patterns in the code
   - Generates warnings for detected vulnerabilities

The general flow for most checks involves:

```mermaid
flowchart TD
    Start["Initialize Check"] --> Config["Parse Configuration"]
    Config --> SymbolMap["Build Symbol Map"]
    SymbolMap --> AnalyzeCode["Analyze Code Patterns"]
    AnalyzeCode --> GenerateWarnings["Generate CWE Warnings"]
    GenerateWarnings --> DeduplicateWarnings["Deduplicate Warnings"]
    DeduplicateWarnings --> End["Return Results"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_676.rs:34-136](, [src/cwe_checker_lib/src/checkers/cwe_560.rs:39-144]()

## Format String Vulnerabilities (CWE-134)

This check detects code patterns where a format string for functions like `printf` or `sprintf` is controlled by external input rather than being a hardcoded string. This vulnerability could allow attackers to leak memory contents or execute arbitrary code.

### Implementation Details

The format string check works by:
1. Identifying calls to functions that take format strings (e.g., `printf`, `sprintf`)
2. Checking if the format string parameter points to read-only memory
3. Generating a warning if the format string could be externally controlled

```mermaid
flowchart TD
    CallSite["Call to printf/sprintf"] --> CheckArg["Check Format String Parameter"]
    CheckArg --> GlobalRead{"Is Global Read-Only?"}
    GlobalRead -->|Yes| Safe["Safe Usage"]
    GlobalRead -->|No| GlobalWrite{"Is Global Writeable?"}
    GlobalWrite -->|Yes| Warning["Generate Warning:\nExternally Controlled Format String"]
    GlobalWrite -->|No| NonGlobal{"Is Non-Global?"}
    NonGlobal -->|Yes| Warning
    NonGlobal -->|No| Unknown{"Is Unknown?"}
    Unknown -->|Yes| Log["Log: No PI Result"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_134.rs:72-126](, [src/cwe_checker_lib/src/checkers/cwe_134.rs:127-168]()

## Unchecked Return Value (CWE-252)

This check identifies instances where return values from critical functions are not checked before continuing execution. Ignoring return values from system calls can lead to security vulnerabilities if the program continues executing under the assumption that the call succeeded when it actually failed.

### Detection Approach

The check performs a taint analysis where:
1. Sources are return values from specified external functions
2. Taint propagation tracks how return values flow through the program
3. Taint is considered "checked" when it affects conditional control flow
4. Warnings are generated for unchecked return values

```mermaid
flowchart TD
    Call["Call to External Function"] --> ReturnValue["External Function Return Value"]
    ReturnValue --> TaintPropagation["Taint Propagation"]
    TaintPropagation --> Condition{"Used in Condition?"}
    Condition -->|Yes| SafeUse["Safe: Return Value Checked"]
    Condition -->|No| DisappearCheck{"Taint Disappears?"}
    DisappearCheck -->|Yes| Warning["Warning: Unchecked Return Value"]
    DisappearCheck -->|No| ReturnCheck{"Reaches Function Return?"}
    ReturnCheck -->|Yes, with taint| SafeBubble["Safe: Propagated to Caller"]
    ReturnCheck -->|Yes, no taint| Warning
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_252.rs:24-39](, [src/cwe_checker_lib/src/checkers/cwe_252.rs:105-126](), [src/cwe_checker_lib/src/checkers/cwe_252.rs:267-276]()

## Time-of-check Time-of-use Race Conditions (CWE-367)

This check identifies race conditions where a program verifies a condition (time-of-check) but the condition might change before the program uses the result of that check (time-of-use). This vulnerability is particularly common in file system operations.

### Detection Method

The TOCTOU check works by:
1. Identifying pairs of functions configured as check/use pairs (e.g., `access`/`open`)
2. Finding execution paths where a check function is called before a use function
3. Generating warnings for these potentially vulnerable sequences

```mermaid
flowchart LR
    subgraph "Configuration"
        CheckUsePairs[("Check-Use Pairs\n(e.g., access/open)")]
    end
    
    subgraph "Analysis"
        FindCheckCalls["Find Calls\nto Check Functions"]
        FindPathsToUseCalls["Find Paths to\nUse Function Calls"]
        GenerateWarnings["Generate TOCTOU\nWarnings"]
    end
    
    CheckUsePairs --> FindCheckCalls
    FindCheckCalls --> FindPathsToUseCalls
    FindPathsToUseCalls --> GenerateWarnings
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_367.rs:11-25](, [src/cwe_checker_lib/src/checkers/cwe_367.rs:37-48](), [src/cwe_checker_lib/src/checkers/cwe_367.rs:70-125]()

## Unsafe Uses of umask() (CWE-560)

This check detects incorrect use of the `umask()` system call where a chmod-style argument is provided. The `umask()` function uses the complement of what `chmod()` expects, so using chmod-style arguments with `umask()` could lead to incorrect permissions.

### Implementation Strategy

The check:
1. Identifies calls to `umask()`
2. Evaluates the argument value at the call site
3. Verifies if the argument appears to be a chmod-style permission value
4. Generates warnings for potentially incorrect `umask()` usage

```mermaid
flowchart TD
    FindUmaskCall["Find umask() Call"] --> EvaluateArg["Evaluate Argument Value"]
    EvaluateArg --> CheckArgValue{"Is Chmod-style Argument?"}
    CheckArgValue -->|Yes| GenerateWarning["Generate CWE Warning"]
    CheckArgValue -->|No| NoWarning["No Warning"]
    EvaluateArg --> Uncertain{"Unable to Determine Value?"}
    Uncertain -->|Yes| LogMessage["Log Message: Could not determine argument"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_560.rs:11-28](, [src/cwe_checker_lib/src/checkers/cwe_560.rs:50-78](), [src/cwe_checker_lib/src/checkers/cwe_560.rs:108-145]()

## Incorrect Use of sizeof() on Pointer Types (CWE-467)

This check identifies cases where the size of a pointer is used instead of the size of the data it points to, which is a common mistake in memory allocation and manipulation functions.

### Detection Method

The check:
1. Identifies calls to specified functions (typically memory allocation functions)
2. Examines parameter values to detect if any equal the size of a pointer (e.g., 4 or 8 bytes)
3. Generates warnings for suspicious pattern matches

```mermaid
flowchart TD
    FindCall["Find Call to Target Function"] --> ComputeState["Compute Block End State"]
    ComputeState --> CheckParameters["Check Parameter Values"]
    CheckParameters --> SizeCheck{"Parameter = sizeof(void*)?"}
    SizeCheck -->|Yes| GenerateWarning["Generate CWE Warning"]
    SizeCheck -->|No| NoWarning["No Warning"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_467.rs:9-24](, [src/cwe_checker_lib/src/checkers/cwe_467.rs:70-87](), [src/cwe_checker_lib/src/checkers/cwe_467.rs:109-128]()

## Unsafe Creation of chroot Jail (CWE-243)

This check detects unsafe creation of chroot jails where the working directory is not changed after calling `chroot()`, which could allow access to files outside the jail.

### Detection Strategy

The check looks for:
1. Calls to `chroot()` function
2. Whether a call to `chdir()` follows the `chroot()` call
3. Alternatively, whether privileged-dropping functions are called after a `chroot()` preceded by `chdir()`

```mermaid
flowchart TD
    FindChrootCall["Find chroot() Call"] --> ChdirCheck{"Is chdir() Called After?"}
    ChdirCheck -->|Yes| Safe["Safe Usage"]
    ChdirCheck -->|No| ChdirBeforeCheck{"Is chdir() Called Before?"}
    ChdirBeforeCheck -->|No| GenerateWarning["Generate CWE Warning"]
    ChdirBeforeCheck -->|Yes| PrivilegeCheck{"Are Privileges Dropped?"}
    PrivilegeCheck -->|Yes| Safe
    PrivilegeCheck -->|No| GenerateWarning
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_243.rs:10-28](, [src/cwe_checker_lib/src/checkers/cwe_243.rs:96-172]()

## Untrusted Search Path (CWE-426)

This check identifies programs that may be vulnerable to PATH manipulation when they call `system()` after changing privileges. This vulnerability can allow attackers to execute arbitrary code with elevated privileges.

### Detection Approach

The check looks for:
1. Functions that call a privilege-changing function (e.g., `setuid`, `setgid`)
2. And also call `system()`, which uses the PATH environment variable

```mermaid
flowchart TD
    FindFunction["Analyze Function"] --> CheckCalls{"Calls system()?"}
    CheckCalls -->|No| NoWarning["No Warning"]
    CheckCalls -->|Yes| PrivCheck{"Calls Privilege-Changing Function?"}
    PrivCheck -->|No| NoWarning
    PrivCheck -->|Yes| GenerateWarning["Generate CWE Warning"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_426.rs:11-35](, [src/cwe_checker_lib/src/checkers/cwe_426.rs:70-100]()

## Use of Potentially Dangerous Functions (CWE-676)

This check identifies calls to functions that are considered dangerous because they can easily lead to security vulnerabilities. The list of dangerous functions is configurable and typically includes functions like `gets`, `strcpy`, and others that are known to be prone to buffer overflows.

### Implementation Details

The check:
1. Uses a configurable list of dangerous function names
2. Identifies calls to these functions in the program
3. Generates warnings for each call to a dangerous function

```mermaid
flowchart TD
    Configuration["Dangerous Functions List"] --> FilterSymbols["Filter External Symbols"]
    FilterSymbols --> FindCalls["Find Function Calls"]
    FindCalls --> GenerateWarnings["Generate CWE Warnings"]
    GenerateWarnings --> DeduplicateWarnings["Deduplicate Warnings"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_676.rs:8-21](, [src/cwe_checker_lib/src/checkers/cwe_676.rs:104-136]()

## Integration with Analysis Pipeline

Input validation checks are integrated into the cwe_checker's analysis pipeline, leveraging the results of preceding analyses. Many of these checks depend on results from the pointer inference analysis to evaluate parameter values and track data flow.

```mermaid
flowchart TD
    Binary["Binary File"] --> IRGeneration["IR Generation"]
    IRGeneration --> CoreAnalyses["Core Analyses"]
    
    subgraph "Core Analyses"
        PointerInference["Pointer Inference"]
        ControlFlowGraph["Control Flow Graph"]
        CallGraph["Call Graph"]
    end
    
    CoreAnalyses --> InputValidationChecks["Input Validation Checks"]
    
    subgraph "InputValidationChecks"
        FormatString["CWE-134: Format String"]
        UncheckedReturn["CWE-252: Unchecked Return"]
        TOCTOU["CWE-367: TOCTOU"]
        Umask["CWE-560: umask()"]
        Sizeof["CWE-467: sizeof()"]
        Chroot["CWE-243: Chroot Jail"]
        SearchPath["CWE-426: Search Path"]
        DangerousFuncs["CWE-676: Dangerous Functions"]
    end
    
    PointerInference -.-> FormatString
    PointerInference -.-> UncheckedReturn
    PointerInference -.-> Umask
    PointerInference -.-> Sizeof
    
    ControlFlowGraph -.-> TOCTOU
    ControlFlowGraph -.-> Chroot
    
    CallGraph -.-> SearchPath
    CallGraph -.-> DangerousFuncs
    
    InputValidationChecks --> Results["Analysis Results"]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_134.rs:72-75](, [src/cwe_checker_lib/src/checkers/cwe_252.rs:137-140](), [src/cwe_checker_lib/src/checkers/cwe_560.rs:108-116]()

## Configuration and Customization

Each input validation check can be configured through the `config.json` file, allowing users to customize which functions to check and threshold values. Common configuration options include:

| Configuration Option | Description | Example Checks |
|----------------------|-------------|---------------|
| `symbols` | Function names to check | CWE-134, CWE-252, CWE-467, CWE-560, CWE-676 |
| `format_string_index` | Index of format string parameters | CWE-134 |
| `strict_mode` | Enable more comprehensive checking | CWE-252 |
| `pairs` | Source-sink function pairs | CWE-367 |
| `priviledge_dropping_functions` | Functions that drop privileges | CWE-243 |

### Example Configuration Snippets

Format String Vulnerability (CWE-134):
```
{
  "format_string_symbols": ["printf", "sprintf", "fprintf"],
  "format_string_index": {
    "printf": 0,
    "sprintf": 1,
    "fprintf": 1
  }
}
```

TOCTOU Race Conditions (CWE-367):
```
{
  "pairs": [
    ["access", "open"],
    ["stat", "open"],
    ["lstat", "open"]
  ]
}
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_134.rs:44-53](, [src/cwe_checker_lib/src/checkers/cwe_367.rs:37-48](), [src/cwe_checker_lib/src/checkers/cwe_252.rs:83-94](), [src/cwe_checker_lib/src/checkers/cwe_243.rs:37-45]()

---

# Page: Numeric Checks

# Numeric Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.json](src/config.json)
- [src/cwe_checker_lib/src/abstract_domain/character_inclusion.rs](src/cwe_checker_lib/src/abstract_domain/character_inclusion.rs)
- [src/cwe_checker_lib/src/abstract_domain/data/arithmetics.rs](src/cwe_checker_lib/src/abstract_domain/data/arithmetics.rs)
- [src/cwe_checker_lib/src/abstract_domain/data/conditional_specialization.rs](src/cwe_checker_lib/src/abstract_domain/data/conditional_specialization.rs)
- [src/cwe_checker_lib/src/abstract_domain/data/trait_impl.rs](src/cwe_checker_lib/src/abstract_domain/data/trait_impl.rs)
- [src/cwe_checker_lib/src/abstract_domain/domain_map.rs](src/cwe_checker_lib/src/abstract_domain/domain_map.rs)
- [src/cwe_checker_lib/src/abstract_domain/mod.rs](src/cwe_checker_lib/src/abstract_domain/mod.rs)
- [src/cwe_checker_lib/src/checkers.rs](src/cwe_checker_lib/src/checkers.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs](src/cwe_checker_lib/src/checkers/cwe_119/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_134.rs](src/cwe_checker_lib/src/checkers/cwe_134.rs)
- [src/cwe_checker_lib/src/checkers/cwe_190.rs](src/cwe_checker_lib/src/checkers/cwe_190.rs)
- [src/cwe_checker_lib/src/checkers/cwe_243.rs](src/cwe_checker_lib/src/checkers/cwe_243.rs)
- [src/cwe_checker_lib/src/checkers/cwe_252.rs](src/cwe_checker_lib/src/checkers/cwe_252.rs)
- [src/cwe_checker_lib/src/checkers/cwe_332.rs](src/cwe_checker_lib/src/checkers/cwe_332.rs)
- [src/cwe_checker_lib/src/checkers/cwe_337.rs](src/cwe_checker_lib/src/checkers/cwe_337.rs)
- [src/cwe_checker_lib/src/checkers/cwe_367.rs](src/cwe_checker_lib/src/checkers/cwe_367.rs)
- [src/cwe_checker_lib/src/checkers/cwe_416/mod.rs](src/cwe_checker_lib/src/checkers/cwe_416/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_426.rs](src/cwe_checker_lib/src/checkers/cwe_426.rs)
- [src/cwe_checker_lib/src/checkers/cwe_467.rs](src/cwe_checker_lib/src/checkers/cwe_467.rs)
- [src/cwe_checker_lib/src/checkers/cwe_476.rs](src/cwe_checker_lib/src/checkers/cwe_476.rs)
- [src/cwe_checker_lib/src/checkers/cwe_560.rs](src/cwe_checker_lib/src/checkers/cwe_560.rs)
- [src/cwe_checker_lib/src/checkers/cwe_676.rs](src/cwe_checker_lib/src/checkers/cwe_676.rs)
- [src/cwe_checker_lib/src/checkers/cwe_78.rs](src/cwe_checker_lib/src/checkers/cwe_78.rs)
- [src/cwe_checker_lib/src/checkers/cwe_782.rs](src/cwe_checker_lib/src/checkers/cwe_782.rs)
- [src/cwe_checker_lib/src/checkers/cwe_789.rs](src/cwe_checker_lib/src/checkers/cwe_789.rs)
- [src/cwe_checker_lib/src/lib.rs](src/cwe_checker_lib/src/lib.rs)

</details>



This page documents the numeric-related vulnerability checks implemented in the cwe_checker tool. These checks detect common programming errors related to numeric operations, such as integer overflows, incorrect size calculations, and excessive memory allocations that could lead to denial of service or exploitable security vulnerabilities.

## Overview

The cwe_checker implements several checks for numeric-related vulnerabilities, specifically:

1. **CWE-190: Integer Overflow or Wraparound** - Detects potential integer overflows, particularly when calculating memory allocation sizes
2. **CWE-467: Use of sizeof() on a Pointer Type** - Identifies misuse of pointer sizes that could lead to buffer overflows
3. **CWE-789: Memory Allocation with Excessive Size Value** - Identifies memory allocations that exceed configurable thresholds

These checks are all based on the results of the cwe_checker's pointer inference, value-set, and data flow analyses. They focus on detecting patterns in binary code that could lead to vulnerabilities, without requiring source code.

Sources: [src/cwe_checker_lib/src/checkers.rs:1-124](), [src/cwe_checker_lib/src/lib.rs:1-87]()

## Analysis Architecture

The following diagram illustrates how numeric checks fit into the overall analysis architecture of the cwe_checker:

```mermaid
flowchart TD
    subgraph "Binary Analysis Pipeline"
        direction LR
        Binary[Binary File] --> Disassembly[Ghidra Disassembly]
        Disassembly --> PCode[P-Code Extraction]
        PCode --> IR[IR Generation]
        IR --> PointerInference[Pointer Inference]
        
        PointerInference --> NumericChecks
    end

    subgraph "NumericChecks"
        direction TB
        CWE190["CWE-190: Integer Overflow"]
        CWE467["CWE-467: sizeof() on Pointer"]
        CWE789["CWE-789: Excessive Allocation"]
    end

    ConfigFile["config.json"] -->|Configuration| NumericChecks
    NumericChecks --> Warnings[CWE Warnings]
```

Sources: [src/cwe_checker_lib/src/checkers/cwe_190.rs:1-187](), [src/cwe_checker_lib/src/checkers/cwe_467.rs:1-128](), [src/cwe_checker_lib/src/checkers/cwe_789.rs:1-201]()

## Integer Overflow Detection (CWE-190)

The CWE-190 check detects potential integer overflows, particularly when calculating sizes for memory allocations. Integer overflows in allocation size calculations are a common source of vulnerabilities, as they can lead to smaller-than-intended allocations and subsequent buffer overflows.

### How It Works

```mermaid
flowchart TD
    CFG[Control Flow Graph] --> FunctionAnalysis[Analyze Each Function]
    FunctionAnalysis --> FindAllocCalls[Find Memory Allocation Calls]

    FindAllocCalls --> CheckBlock[Check Preceding Basic Block]
    CheckBlock --> ContainsMul{Contains Multiplication?}
    ContainsMul -->|Yes| CheckPointerInference[Check Pointer Inference Results]
    ContainsMul -->|No| NextCall[Check Next Call]

    CheckPointerInference --> IsTopValue{Is Value Top?}
    IsTopValue -->|Yes| GenerateWarning[Generate CWE Warning]
    IsTopValue -->|No| NextCall

    ConfigFile["config.json\nCWE190 configuration"] -->|Symbols list| FindAllocCalls
```

The check specifically:

1. Examines each call to configured memory allocation functions (e.g., `malloc`, `calloc`, `realloc`)
2. Checks if the basic block containing the call includes multiplication operations
3. Retrieves value analysis results from the pointer inference to determine if operands could potentially cause an overflow
4. For `calloc(nmemb, size)`, it analyzes the multiplication of both arguments
5. Generates warnings when potential overflows are detected

### Configuration

The check can be configured in `config.json` by specifying the memory allocation functions to check:

```json
"CWE190": {
  "symbols": [
    "xmalloc",
    "malloc",
    "realloc",
    "calloc"
  ]
}
```

### Limitations

- Only catches overflows due to multiplication, not addition
- Only checks basic blocks directly before calls to memory allocation functions
- May not catch sophisticated overflow conditions or those involving multiple operations

Sources: [src/cwe_checker_lib/src/checkers/cwe_190.rs:1-187](), [src/config.json:27-34]()

## Pointer Size Misuse Detection (CWE-467)

The CWE-467 check detects a common programming error where the size of a pointer (e.g., 4 bytes on 32-bit systems or 8 bytes on 64-bit systems) is used as an argument to functions like `malloc` instead of the size of the data being pointed to.

### How It Works

```mermaid
flowchart TD
    CFG[Control Flow Graph] --> FunctionAnalysis[Analyze Each Function]
    FunctionAnalysis --> FindConfiguredCalls[Find Calls to Configured Functions]
    
    FindConfiguredCalls --> ComputeState[Compute Block End State]
    ComputeState --> EvalArgs[Evaluate Function Arguments]
    
    EvalArgs --> CheckPointerSize{Argument = Pointer Size?}
    CheckPointerSize -->|Yes| GenerateWarning[Generate CWE Warning]
    CheckPointerSize -->|No| NextCall[Check Next Call]
    
    ConfigFile["config.json\nCWE467 configuration"] -->|Symbols list| FindConfiguredCalls
```

The check:

1. Uses a simplified version of the pointer inference state computation to evaluate the parameters of calls to configured functions
2. Checks if any parameter equals exactly the size of a pointer on the target architecture
3. Generates a warning if such a parameter is found, indicating potential misuse of `sizeof(pointer)` instead of `sizeof(*pointer)`

### Configuration

The check is configured in `config.json` by specifying the functions to check:

```json
"CWE467": {
  "symbols": [
    "strncmp", "malloc", "alloca", "_alloca", "strncat",
    "wcsncat", "strncpy", "wcsncpy", "stpncpy", "wcpncpy",
    "memcpy", "wmemcpy", "memmove", "wmemmove", "memcmp", "wmemcmp"
  ]
}
```

### Limitations

- May produce false positives if a pointer-sized argument is legitimately needed
- Only checks constant arguments computed within the analyzed basic block
- Cannot detect size misuse if the incorrect size was computed earlier and stored in a variable

Sources: [src/cwe_checker_lib/src/checkers/cwe_467.rs:1-128](), [src/config.json:267-287]()

## Excessive Allocation Detection (CWE-789)

The CWE-789 check identifies memory allocations that exceed configurable size thresholds, which could lead to resource exhaustion or denial of service attacks.

### How It Works

```mermaid
flowchart TD
    CFG[Control Flow Graph] --> FunctionAnalysis[Analyze Each Function]
    
    FunctionAnalysis --> StackChecks[Check Stack Allocations]
    StackChecks --> FindStackPointerMod[Find Stack Pointer Modifications]
    FindStackPointerMod --> EvalStackSize[Evaluate Allocation Size]
    EvalStackSize --> CompareStackThreshold{Size > Threshold?}
    CompareStackThreshold -->|Yes| GenerateStackWarning[Generate Stack CWE Warning]
    
    FunctionAnalysis --> HeapChecks[Check Heap Allocations]
    HeapChecks --> FindAllocationCalls[Find Memory Allocation Functions]
    FindAllocationCalls --> EvalHeapSize[Evaluate Allocation Size]
    EvalHeapSize --> CompareHeapThreshold{Size > Threshold?}
    CompareHeapThreshold -->|Yes| GenerateHeapWarning[Generate Heap CWE Warning]
    
    ConfigFile["config.json\nCWE789 configuration"] -->|Thresholds & Symbols| StackChecks
    ConfigFile -->|Thresholds & Symbols| HeapChecks
```

The check looks for two types of potentially excessive allocations:

1. **Stack allocations**: Instructions that modify the stack pointer register by large amounts
2. **Heap allocations**: Calls to memory allocation functions with large size arguments

For each detected allocation, the check compares the size with configurable thresholds and generates warnings for allocations exceeding these thresholds.

### Configuration

The check is configured in `config.json` with separate thresholds for stack and heap allocations:

```json
"CWE789": {
  "stack_threshold": 7500,
  "heap_threshold": 1000000,
  "symbols": [
    "xmalloc",
    "malloc",
    "realloc",
    "calloc"
  ]
}
```

### Limitations

- Thresholds are static and may need adjustment based on the target environment
- May miss dynamic allocations whose size cannot be precisely determined
- For each function, only one warning about stack memory allocation is generated, even if multiple vulnerabilities exist

Sources: [src/cwe_checker_lib/src/checkers/cwe_789.rs:1-201](), [src/config.json:378-387]()

## Abstract Domains for Numeric Analysis

The cwe_checker implements several abstract domains for approximating numeric values and ranges during analysis:

```mermaid
classDiagram
    AbstractDomain <|-- RegisterDomain
    RegisterDomain <|-- BitvectorDomain
    RegisterDomain <|-- IntervalDomain
    RegisterDomain <|-- DataDomain
    
    class AbstractDomain {
        +merge(other)
        +merge_with(other)
        +is_top()
    }
    
    class RegisterDomain {
        +bin_op(op, rhs)
        +un_op(op)
        +subpiece(low_byte, size)
        +cast(kind, width)
    }
    
    class BitvectorDomain {
        +Value(Bitvector)
        +Top(ByteSize)
    }
    
    class IntervalDomain {
        +Value(Interval)
        +Top(ByteSize)
    }
    
    class DataDomain {
        +absolute_value
        +relative_values
        +contains_top_values
        +add_offset(offset)
        +subtract_offset(offset)
    }
```

These abstract domains are used by the numeric checks to reason about the possible values that variables and expressions can take in the program:

1. **BitvectorDomain**: Represents either a concrete value or any possible value of a given size
2. **IntervalDomain**: Represents a range of possible values with upper and lower bounds
3. **DataDomain**: Represents values that can be absolute or relative to memory objects

The numeric checks leverage these domains to detect potential vulnerabilities by identifying when operations might overflow, when allocations might be too large, or when pointer sizes might be misused.

Sources: [src/cwe_checker_lib/src/abstract_domain/mod.rs:1-212](), [src/cwe_checker_lib/src/abstract_domain/data/arithmetics.rs:1-344](), [src/cwe_checker_lib/src/abstract_domain/data/conditional_specialization.rs:1-201]()

## Configuration Reference

Below is a reference of the configuration options available for the numeric checks in `config.json`:

| Check | Configuration Property | Description |
|-------|------------------------|-------------|
| CWE-190 | `symbols` | List of memory allocation function names to check for integer overflows |
| CWE-467 | `symbols` | List of function names to check for pointer size misuse |
| CWE-789 | `stack_threshold` | Maximum allowable stack allocation size in bytes |
| CWE-789 | `heap_threshold` | Maximum allowable heap allocation size in bytes |
| CWE-789 | `symbols` | List of heap allocation function names to check |

Example configuration:

```json
"CWE190": {
  "symbols": ["malloc", "calloc", "realloc", "xmalloc"]
},
"CWE467": {
  "symbols": ["memcpy", "malloc", "strncpy", /* ... */]
},
"CWE789": {
  "stack_threshold": 7500,
  "heap_threshold": 1000000,
  "symbols": ["malloc", "calloc", "realloc", "xmalloc"]
}
```

Sources: [src/config.json:27-34](), [src/config.json:267-287](), [src/config.json:378-387]()

## Integration with Analysis Pipeline

The numeric checks are integrated into the cwe_checker's analysis pipeline and use results from its core analyses:

```mermaid
flowchart LR
    subgraph "Core Analyses"
        PointerInference[Pointer Inference]
        VSAResults[Value Set Analysis]
    end
    
    subgraph "Numeric Checks"
        CWE190[CWE-190 Checker]
        CWE467[CWE-467 Checker]
        CWE789[CWE-789 Checker]
    end
    
    PointerInference --> CWE190
    PointerInference --> CWE467
    PointerInference --> CWE789
    
    VSAResults --> CWE190
    
    Config["config.json"] --> CWE190
    Config --> CWE467
    Config --> CWE789
    
    CWE190 --> Warnings[CWE Warnings]
    CWE467 --> Warnings
    CWE789 --> Warnings
```

All numeric checks utilize the results of the pointer inference analysis to reason about the possible values of variables and expressions. The CWE-190 check additionally uses value set analysis results to determine if multiplications could potentially overflow.

Sources: [src/cwe_checker_lib/src/checkers/cwe_190.rs:142-186](), [src/cwe_checker_lib/src/checkers/cwe_467.rs:109-127](), [src/cwe_checker_lib/src/checkers/cwe_789.rs:129-201]()

---

# Page: Other Security Checks

# Other Security Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.json](src/config.json)
- [src/cwe_checker_lib/src/checkers.rs](src/cwe_checker_lib/src/checkers.rs)
- [src/cwe_checker_lib/src/checkers/cwe_119/mod.rs](src/cwe_checker_lib/src/checkers/cwe_119/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_134.rs](src/cwe_checker_lib/src/checkers/cwe_134.rs)
- [src/cwe_checker_lib/src/checkers/cwe_190.rs](src/cwe_checker_lib/src/checkers/cwe_190.rs)
- [src/cwe_checker_lib/src/checkers/cwe_243.rs](src/cwe_checker_lib/src/checkers/cwe_243.rs)
- [src/cwe_checker_lib/src/checkers/cwe_252.rs](src/cwe_checker_lib/src/checkers/cwe_252.rs)
- [src/cwe_checker_lib/src/checkers/cwe_332.rs](src/cwe_checker_lib/src/checkers/cwe_332.rs)
- [src/cwe_checker_lib/src/checkers/cwe_337.rs](src/cwe_checker_lib/src/checkers/cwe_337.rs)
- [src/cwe_checker_lib/src/checkers/cwe_367.rs](src/cwe_checker_lib/src/checkers/cwe_367.rs)
- [src/cwe_checker_lib/src/checkers/cwe_416/mod.rs](src/cwe_checker_lib/src/checkers/cwe_416/mod.rs)
- [src/cwe_checker_lib/src/checkers/cwe_426.rs](src/cwe_checker_lib/src/checkers/cwe_426.rs)
- [src/cwe_checker_lib/src/checkers/cwe_467.rs](src/cwe_checker_lib/src/checkers/cwe_467.rs)
- [src/cwe_checker_lib/src/checkers/cwe_476.rs](src/cwe_checker_lib/src/checkers/cwe_476.rs)
- [src/cwe_checker_lib/src/checkers/cwe_560.rs](src/cwe_checker_lib/src/checkers/cwe_560.rs)
- [src/cwe_checker_lib/src/checkers/cwe_676.rs](src/cwe_checker_lib/src/checkers/cwe_676.rs)
- [src/cwe_checker_lib/src/checkers/cwe_78.rs](src/cwe_checker_lib/src/checkers/cwe_78.rs)
- [src/cwe_checker_lib/src/checkers/cwe_782.rs](src/cwe_checker_lib/src/checkers/cwe_782.rs)
- [src/cwe_checker_lib/src/checkers/cwe_789.rs](src/cwe_checker_lib/src/checkers/cwe_789.rs)
- [src/cwe_checker_lib/src/lib.rs](src/cwe_checker_lib/src/lib.rs)

</details>



This page documents the security checks in cwe_checker that don't fit into the categories of memory safety ([Memory Safety Checks](#3.1)), input validation ([Input Validation Checks](#3.2)), or numeric issues ([Numeric Checks](#3.3)). These checks identify security vulnerabilities related to access control, API usage patterns, randomness and entropy, race conditions, and resource usage.

## Checks Overview

The following security checks are covered in this document:

```mermaid
graph TD
    subgraph "Other Security Checks"
        CWE243["CWE-243: Unsafe chroot Jail"]
        CWE252["CWE-252: Unchecked Return Value"]
        CWE332["CWE-332: Insufficient Entropy in PRNG"]
        CWE337["CWE-337: Predictable PRNG Seed"]
        CWE367["CWE-367: TOCTOU Race Condition"]
        CWE426["CWE-426: Untrusted Search Path"]
        CWE467["CWE-467: Use of sizeof on Pointer Type"]
        CWE560["CWE-560: Incorrect umask Usage"]
        CWE676["CWE-676: Dangerous Function Usage"]
        CWE782["CWE-782: Exposed IOCTL"]
        CWE789["CWE-789: Excessive Memory Allocation"]
    end
```

Sources:
- [src/cwe_checker_lib/src/checkers.rs:11-14]()
- [src/cwe_checker_lib/src/checkers.rs:102-121]()

## Access Control Checks

### CWE-243: Creation of chroot Jail Without Changing Working Directory

This check identifies unsafe chroot jail implementations. When a process uses `chroot()` to isolate itself from the rest of the file system, it must also change its working directory to prevent escaping the jail.

The check verifies whether programs that call `chroot()` also call the necessary functions to properly secure the jail. According to best practices, a proper chroot jail implementation should either:
1. Call `chdir("/")` after `chroot()`, or
2. Call `chdir("/")` before `chroot()` and then drop privileges

```mermaid
flowchart TD
    Start --> Check{"Contains\nchroot call?"}
    Check -->|"No"| End["Safe"]
    Check -->|"Yes"| ChDirAfter{"Calls chdir\nafter chroot?"}
    ChDirAfter -->|"Yes"| End
    ChDirAfter -->|"No"| ChDirBefore{"Calls chdir before chroot\nAND drops privileges?"}
    ChDirBefore -->|"Yes"| End
    ChDirBefore -->|"No"| Flag["Flag CWE-243"]
    Flag --> End
```

Configuration available in `config.json`:
- `priviledge_dropping_functions`: List of functions used to drop privileges after chroot

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_243.rs:27-172]()
- [src/config.json:38-71]()

### CWE-426: Untrusted Search Path

This check identifies potentially dangerous use of search paths. It detects when a program:
1. Changes or drops privileges (using functions like `setuid`, `setgid`, etc.)
2. Also calls `system()` in the same function

This pattern may indicate a vulnerability to PATH manipulation where a privileged program executes commands via `system()` without fully qualifying paths.

```mermaid
flowchart LR
    Start --> Check{"Function calls\nprivilege-dropping\nfunction?"}
    Check -->|"No"| End
    Check -->|"Yes"| System{"Function also\ncalls system()?"}
    System -->|"No"| End
    System -->|"Yes"| Flag["Flag CWE-426"]
    Flag --> End
```

Configuration available in `config.json`:
- `symbols`: List of functions that change/drop privileges

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_426.rs:17-100]()
- [src/config.json:253-262]()

### CWE-782: Exposed IOCTL with Insufficient Access Control

This check identifies programs that use `ioctl()` calls which might be exposed with insufficient access control. The `ioctl()` system call allows direct communication with device drivers, which can be dangerous if not properly secured.

The check simply flags any call to `ioctl()`, requiring manual analysis to determine if proper access controls are in place.

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_782.rs:1-79]()

## API Usage Checks

### CWE-252: Unchecked Return Value

This check identifies instances where a program fails to check the return value of a critical function. Many API functions indicate success or failure through their return values, and ignoring these can lead to security issues.

The check performs a taint analysis where:
- Sources are return values from configured external functions
- Sinks are places where:
  - Taint vanishes (return value is lost/ignored)
  - Taint reaches a function return without being checked

```mermaid
flowchart TD
    Start --> CallList["Get list of calls\nto configured symbols"]
    CallList --> TaintTracking["For each call:\nCreate taint analysis\nstarting from return value"]
    TaintTracking --> CheckSinks{"Track taint flow:\nIs return value checked?"}
    CheckSinks -->|"Yes"| End
    CheckSinks -->|"No"| Flag["Flag CWE-252"]
    Flag --> End
```

Configuration available in `config.json`:
- `strict_mode`: Enable/disable strict checking mode
- `symbols`: List of functions whose return values must be checked
- `strict_symbols`: Additional functions checked only in strict mode

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_252.rs:1-277]()
- [src/config.json:76-217]()

### CWE-467: Use of sizeof() on a Pointer Type

This check identifies potential misuse of `sizeof()` on pointer types. A common error is using `sizeof(ptr)` when `sizeof(*ptr)` was intended, resulting in allocating or copying the wrong amount of memory.

The check looks for function calls to memory-related functions (like `memcpy`, `malloc`, etc.) that take a size parameter equal to the size of a pointer (e.g., 4 bytes on 32-bit systems or 8 bytes on 64-bit systems).

```mermaid
flowchart LR
    Start --> Functions["For each function\nin program"]
    Functions --> Calls["Find calls to\nconfigured symbols"]
    Calls --> Check{"Parameter equals\npointer size?"}
    Check -->|"No"| Continue["Continue"]
    Check -->|"Yes"| Flag["Flag CWE-467"]
    Continue --> End
    Flag --> End
```

Configuration available in `config.json`:
- `symbols`: Functions to check for pointer-sized arguments

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_467.rs:1-128]()
- [src/config.json:267-286]()

### CWE-560: Use of umask() with chmod-style Argument

This check identifies misuse of the `umask()` function by passing it chmod-style arguments. The `umask()` function uses a different interpretation of its argument than `chmod()`, and confusion between the two can lead to incorrect permissions.

The check looks for calls to `umask()` where the argument is:
- Greater than a reasonable value for umask (0o177)
- Not equal to 0o777 (which would be a valid umask value)

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_560.rs:1-145]()

### CWE-676: Use of Potentially Dangerous Function

This check identifies calls to functions that are considered dangerous from a security perspective. These include functions with known security issues like buffer overflow risks (e.g., `strcpy`, `gets`) or other unsafe behaviors.

The check simply flags calls to any function on a configurable list of dangerous functions.

Configuration available in `config.json`:
- `symbols`: List of functions considered dangerous

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_676.rs:1-136]()
- [src/config.json:323-373]()

## Resource Usage Checks

### CWE-789: Memory Allocation with Excessive Size Value

This check identifies excessive memory allocations that might lead to resource exhaustion. It looks for:
1. Stack allocations exceeding a configurable threshold
2. Heap allocations (via functions like `malloc`, `calloc`, etc.) exceeding a configurable threshold

```mermaid
flowchart TD
    Start --> Functions["For each function\nin program"]
    Functions --> CheckStack["Check stack pointer\nassignments"]
    Functions --> CheckHeap["Check allocation\nfunction calls"]
    CheckStack --> StackSize{"Size exceeds\nthreshold?"}
    CheckHeap --> HeapSize{"Size exceeds\nthreshold?"}
    StackSize -->|"Yes"| FlagStack["Flag stack CWE-789"]
    HeapSize -->|"Yes"| FlagHeap["Flag heap CWE-789"]
    StackSize -->|"No"| End
    HeapSize -->|"No"| End
    FlagStack --> End
    FlagHeap --> End
```

Configuration available in `config.json`:
- `stack_threshold`: Size in bytes for stack allocation warnings
- `heap_threshold`: Size in bytes for heap allocation warnings
- `symbols`: List of heap allocation functions to check

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_789.rs:1-201]()
- [src/config.json:378-386]()

## Randomness Checks

### CWE-332: Insufficient Entropy in PRNG

This check identifies use of pseudo-random number generator (PRNG) functions without proper initialization. Programs that use random number generators without seeding them properly can generate predictable sequences.

The check looks for pairs of functions (configurable in `config.json`) where one is a seeding function and the other is a random number generator. It flags cases where the program uses the random number generator but never calls the corresponding seeding function.

Configuration available in `config.json`:
- `pairs`: List of pairs in the form `[seed_function, random_function]`

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_332.rs:1-74]()
- [src/config.json:219-225]()

### CWE-337: Predictable Seed in PRNG

This check identifies cases where a PRNG is seeded with a predictable value. It uses taint analysis to track whether the output of predictable seed sources (like `time()`) flows into PRNG seeding functions (like `srand()`).

```mermaid
flowchart TD
    Start --> TaintTracking["Perform taint analysis:\nSources: time(), etc.\nSinks: srand(), etc."]
    TaintTracking --> Check{"Source output\nflows to sink?"}
    Check -->|"Yes"| Flag["Flag CWE-337"]
    Check -->|"No"| End
    Flag --> End
```

Configuration available in `config.json`:
- `sources`: Functions that provide predictable values
- `seeding_functions`: PRNG seeding functions to check

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_337.rs:1-232]()
- [src/config.json:227-234]()

## Race Condition Checks

### CWE-367: Time-of-check Time-of-use (TOCTOU) Race Condition

This check identifies potential time-of-check time-of-use (TOCTOU) race conditions. These occur when a program checks a property of a resource and then uses that resource with the assumption that the property hasn't changed, creating a time window for an attacker to manipulate the resource.

The check looks for specific patterns of function calls that are commonly associated with TOCTOU issues. It analyzes the program's control flow graph to find paths where a "check" function is followed by a corresponding "use" function.

```mermaid
flowchart TD
    Start --> CFG["Build control\nflow graph"]
    CFG --> Pairs["For each configured\ncheck-use pair"]
    Pairs --> FindCheck["Find calls to\ncheck function"]
    FindCheck --> Reachable{"Is use function\nreachable from check?"}
    Reachable -->|"Yes"| Flag["Flag CWE-367"]
    Reachable -->|"No"| Continue["Continue"]
    Continue --> End
    Flag --> End
```

Configuration available in `config.json`:
- `pairs`: List of `[check_function, use_function]` pairs to search for

Sources:
- [src/cwe_checker_lib/src/checkers/cwe_367.rs:1-125]()
- [src/config.json:236-241]()

## Implementation and Integration

### Check Registration

All security checks are registered in the cwe_checker system through the `get_modules()` function in [src/cwe_checker_lib/src/checkers.rs:100-123](). This ensures they are included in the analysis pipeline.

Each check is represented by a static `CWE_MODULE` instance created using the `cwe_module!` macro, which defines:
- The CWE identifier (e.g., "CWE243")
- The version of the check
- The entry point function
- Configuration parameters

```mermaid
classDiagram
    class CweModule {
        +name: &'static str
        +version: &'static str
        +run: CweModuleFn
    }
    
    class CweModuleFn {
        <<function>>
        fn(&AnalysisResults, &serde_json::Value, &debug::Settings) -> WithLogs<Vec<CweWarning>>
    }
    
    CweModule --> CweModuleFn : contains
```

Sources:
- [src/cwe_checker_lib/src/checkers.rs:44-98]()

### Analysis Architecture

The following diagram illustrates how the "Other Security Checks" fit into the overall cwe_checker's analysis pipeline:

```mermaid
flowchart TD
    BinaryFile["Binary File"] --> GhidraDisasm["Ghidra Disassembly"]
    GhidraDisasm --> PcodeExtr["P-Code Extraction"]
    PcodeExtr --> IRGen["IR Generation"]
    IRGen --> IROptimization["IR Optimization"]
    IROptimization --> CoreAnalyses["Core Analyses"]
    CoreAnalyses --> SecurityChecks["Security Checks"]
    
    subgraph SecurityChecks["Security Checks"]
        MemorySafety["Memory Safety Checks"]
        InputValidation["Input Validation Checks"]
        NumericChecks["Numeric Checks"]
        OtherChecks["Other Security Checks"]
    end
    
    subgraph OtherChecks["Other Security Checks"]
        CWE243["CWE-243: Unsafe chroot"]
        CWE252["CWE-252: Unchecked Return Value"]
        CWE332["CWE-332: Insufficient Entropy"]
        CWE337["CWE-337: Predictable PRNG Seed"]
        CWE367["CWE-367: TOCTOU Race Condition"]
        CWE426["CWE-426: Untrusted Search Path"]
        CWE467["CWE-467: sizeof on Pointer"]
        CWE560["CWE-560: Incorrect umask"]
        CWE676["CWE-676: Dangerous Function"]
        CWE782["CWE-782: Exposed IOCTL"]
        CWE789["CWE-789: Excessive Memory"]
    end
    
    SecurityChecks --> Results["Analysis Results"]
    Results --> Output["Output Formats"]
```

Sources:
- [src/cwe_checker_lib/src/lib.rs:1-86]()
- [src/cwe_checker_lib/src/checkers.rs:1-124]()

### Configuration

Most checks can be configured through the `config.json` file. The configuration for each check is typically located under a key matching the CWE identifier (e.g., "CWE243").

Common configuration patterns include:
- Lists of function symbols to check
- Threshold values for triggering warnings
- Function pairs to analyze
- Mode flags to adjust analysis strictness

Each check reads its configuration from the JSON file using the `serde_json` library, typically deserializing it into a strongly-typed `Config` struct.

| Check | Key Configuration Options |
| ----- | ------------------------- |
| CWE-243 | `priviledge_dropping_functions`: Functions that drop privileges |
| CWE-252 | `symbols`, `strict_symbols`, `strict_mode`: Return values to check |
| CWE-332 | `pairs`: [seed_function, random_function] pairs |
| CWE-337 | `sources`, `seeding_functions`: Predictable sources and sinks |
| CWE-367 | `pairs`: [check_function, use_function] TOCTOU pairs |
| CWE-467 | `symbols`: Functions to check for pointer-sized arguments |
| CWE-676 | `symbols`: Dangerous functions to flag |
| CWE-789 | `stack_threshold`, `heap_threshold`, `symbols`: Size thresholds |

Sources:
- [src/config.json:1-435]()

### Linux Kernel Module Support

Some of the security checks are also supported for analyzing Linux Kernel Modules (LKMs). These are listed in the `MODULES_LKM` constant in [src/cwe_checker_lib/src/checkers.rs:11-14]():

```rust
pub const MODULES_LKM: [&str; 10] = [
    "CWE134", "CWE190", "CWE215", "CWE252", "CWE416", "CWE457", "CWE467", "CWE476", "CWE676",
    "CWE789",
];
```

When analyzing LKMs, only this subset of checks is executed, using a separate configuration file at `src/lkm_config.json`.

Sources:
- [src/cwe_checker_lib/src/checkers.rs:11-14]()
- [src/cwe_checker_lib/src/lib.rs:33-37]()

---

# Page: IR Optimization

# IR Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/analysis/graph/call.rs](src/cwe_checker_lib/src/analysis/graph/call.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/control_flow_propagation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/control_flow_propagation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/intraprocedural_dead_block_elim.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/intraprocedural_dead_block_elim.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy/tests.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy/tests.rs)

</details>



This document describes the Intermediate Representation (IR) optimization passes in cwe_checker. These passes transform the initial IR generated from P-code into a more analyzable form by removing redundancies, dead code, and simplifying expressions. For information about the IR itself, see [Intermediate Representation](#2.1).

## Purpose of IR Optimization

The optimization passes serve several important goals:

1. **Improving analysis precision** - By removing unnecessary code and simplifying expressions, the subsequent analyses can make more precise determinations
2. **Reducing complexity** - Simplifying the IR makes the program easier to analyze
3. **Normalizing code patterns** - Different compilers and architectures produce different code patterns; optimization passes help normalize these patterns

Each pass focuses on a specific transformation type, and they work together in sequence to incrementally refine the IR.

```mermaid
flowchart LR
    IR[Initial IR] --> IEP["Input Expression Propagation"]
    IEP --> TES["Trivial Expression Substitution"]
    TES --> DVE["Dead Variable Elimination"]
    DVE --> CFP["Control Flow Propagation"]
    CFP --> DBE["Dead Block Elimination"]
    DBE --> SPA["Stack Pointer Alignment Substitution"]
    SPA --> Analyses["Core Analyses"]
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs:1-23]()

## Optimization Passes Overview

The table below summarizes the key optimization passes:

| Pass Name | Purpose | Key Functionality |
|---|---|---|
| Input Expression Propagation | Propagate expressions through variable assignments | Substitutes input variables with their defining expressions |
| Trivial Expression Substitution | Simplify expressions | Replaces expressions with simpler equivalents |
| Dead Variable Elimination | Remove unnecessary variable assignments | Eliminates assignments to variables that are never read |
| Control Flow Propagation | Simplify control flow | Eliminates unnecessary branches and merges blocks |
| Dead Block Elimination | Remove unreachable code | Eliminates blocks that cannot be reached |
| Stack Pointer Alignment Substitution | Normalize stack operations | Replaces AND operations on stack pointers with SUB operations |

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs:1-23]()

## Input Expression Propagation

This pass propagates expressions through variable assignments, substituting input variables with the expressions that define them. 

```mermaid
flowchart TD
    subgraph "Input Expression Propagation"
        direction TB
        IEP["Initial IR"]
        SAV["Same Var Assignments Merged"]
        CFG["Compute Control Flow Graph"]
        FPC["Fixpoint Computation"]
        PEX["Propagate Expressions"]

        IEP --> SAV
        SAV --> CFG
        CFG --> FPC
        FPC --> PEX
    end

    subgraph "Example"
        direction TB
        Original["Original IR:
        x = a + b
        y = x * 2"]
        
        Propagated["After Propagation:
        x = a + b
        y = (a + b) * 2"]
        
        Original --> Propagated
    end
```

Key components:
- **Merge same variable assignments**: Consecutive assignments to the same variable are merged
- **Expression propagation**: Variables are replaced with their defining expressions
- **Complexity limit**: A maximum recursion depth prevents expressions from becoming too complex

Benefits:
- Enables more dead code elimination by making variable dependencies explicit
- Simplifies expressions for subsequent analyses

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:1-276](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs:1-194]()

## Dead Variable Elimination

This pass performs a backward dataflow analysis to identify and remove assignments to variables that are not subsequently read before being overwritten.

```mermaid
flowchart TD
    subgraph "Dead Variable Elimination Process"
        direction TB
        DVE["Initial IR"]
        CFG["Compute and Reverse CFG"]
        FPC["Calculate Live Variables at Block Ends"]
        RDA["Remove Dead Assignments"]
        
        DVE --> CFG
        CFG --> FPC
        FPC --> RDA
    end
    
    subgraph "LiveVariable Analysis"
        direction TB
        ABlock["Basic Block End"]
        BVars["Vars Alive At End"]
        CDef["Process Def Backwards"]
        DKill["Kill Target If Written"]
        EGen["Generate If Read"]
        FRes["Vars Alive At Start"]
        
        ABlock --> BVars
        BVars --> CDef
        CDef --> DKill
        DKill --> EGen
        EGen --> FRes
    end
```

Characteristics:
- **Backward dataflow analysis**: Calculates variables that are "alive" at each program point
- **Physical registers handling**: All physical registers are considered alive at call sites and return sites
- **Intraprocedural analysis**: Operates within function boundaries

Example transformation:
```
Before:                          After:
x = a + b                        x = a + b
y = c - d                        y = c - d
z = x * y                        z = x * y
x = 5  // Will be removed        // Dead assignment removed
return z                         return z
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs:1-144](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs:1-468]()

## Control Flow Propagation

This pass simplifies control flow by removing redundant branches and merging basic blocks where possible.

```mermaid
flowchart TD
    subgraph "Control Flow Propagation"
        direction TB
        A["Initial CFG"]
        B["Find Retargetable Jumps"]
        C["Retarget Jumps"]
        D["Remove New Orphaned Blocks"]
        E["Simplified CFG"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "Example Transformation"
        direction TB
        F1["if (cond) {"]
        G1["  // Code that doesn't affect cond"]
        H1["  if (cond) {"]
        I1["    doA();"]
        J1["  } else {"]
        K1["    doB();"]
        L1["  }"]
        M1["}"]
        
        F2["if (cond) {"]
        G2["  // Code that doesn't affect cond"]
        I2["  doA();"]
        J2["} else {"]
        K2["  doB();"]
        L2["}"]
        
        F1 --> G1
        G1 --> H1
        H1 --> I1
        H1 --> J1
        J1 --> K1
        K1 --> L1
        I1 --> L1
        L1 --> M1
        
        F2 --> G2
        F2 --> J2
        G2 --> I2
        J2 --> K2
        I2 --> L2
        K2 --> L2
    end
```

Key features:
- **Branch retargeting**: Identifies branches that can skip over intermediary blocks
- **Conditional propagation**: Tracks conditions that are known to be true/false at certain program points
- **Dead block elimination**: Removes blocks that become unreachable after retargeting

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/control_flow_propagation.rs:1-815]()

## Stack Pointer Alignment Substitution

This pass specializes in handling stack pointer alignment operations, which are common in function prologues.

```mermaid
flowchart TD
    subgraph "Stack Pointer Alignment Substitution"
        direction TB
        A["Identify SP AND Operations"]
        B["Track SP Value Changes"]
        C["Calculate Alignment Offset"]
        D["Replace AND with SUB"]
        
        A --> B
        B --> C
        C --> D
    end
    
    subgraph "Example"
        E1["Initial:
        rsp = rsp - 8
        rsp = rsp & 0xFFFFFFFFFFFFFFF0  // 16-byte align"]
        
        E2["Transformed:
        rsp = rsp - 8
        rsp = rsp - 8  // Equivalent to 16-byte align"]
        
        E1 --> E2
    end
```

Features:
- **Architecture awareness**: Handles different alignment requirements for different architectures (x86-64, ARM)
- **Stack pointer tracking**: Journals changes to the stack pointer to calculate correct offsets
- **AND to SUB conversion**: Replaces logical AND operations with equivalent SUB operations

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution.rs:1-53](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy.rs:1-224]()

## Implementation Architecture

The IR optimization passes follow a common architectural pattern that facilitates their integration into the cwe_checker pipeline.

```mermaid
classDiagram
    class IrPass {
        <<interface>>
        +NAME: &'static str
        +DBG_IR_FORM: debug::IrForm
        +new(construction_input)
        +run(program): Vec~LogMessage~
        +assert_postconditions(construction_input, program)
    }
    
    class InputExpressionPropagationPass {
        -MAX_RECURSION_DEPTH: u64
        +run(program)
        -merge_same_var_assignments(p)
        -insert_expressions(insertables, program)
        -extend_expression(expression, insertable_expressions)
        -propagate_input_expressions(blk, apriori_insertable_expressions)
        -merge_def_assignments_to_same_var(b)
    }
    
    class DeadVariableElimPass {
        -all_phys_registers: BTreeSet~Variable~
        +run(program)
    }
    
    class ControlFlowPropagationPass {
        +run(program)
    }
    
    class StackPointerAlignmentSubstitutionPass {
        -stack_pointer_register: Variable
        -cpu_architecture: String
        +run(program)
    }
    
    class IntraproceduralDeadBlockElimPass {
        +run(program)
    }
    
    IrPass <|-- InputExpressionPropagationPass
    IrPass <|-- DeadVariableElimPass
    IrPass <|-- ControlFlowPropagationPass
    IrPass <|-- StackPointerAlignmentSubstitutionPass
    IrPass <|-- IntraproceduralDeadBlockElimPass
```

Each optimization pass:
1. Implements the `IrPass` trait
2. Has access to the entire program's IR
3. May perform fixpoint computations using dataflow analysis
4. Returns log messages for warnings and errors

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs:1-23]()

## Dataflow Analysis

Many of the optimization passes use dataflow analysis to compute properties of the program. Two main approaches are used:

```mermaid
flowchart TD
    subgraph "Dataflow Analysis Types"
        direction LR
        
        subgraph "Forward Analysis"
            direction TB
            FA["Entry"]
            FB["Compute IN from predecessors"]
            FC["Transfer function on block"]
            FD["Compute OUT"]
            FE["Propagate to successors"]
            
            FA --> FB
            FB --> FC
            FC --> FD
            FD --> FE
        end
        
        subgraph "Backward Analysis"
            direction TB
            BA["Exit"]
            BB["Compute OUT from successors"]
            BC["Transfer function on block"]
            BD["Compute IN"]
            BE["Propagate to predecessors"]
            
            BA --> BB
            BB --> BC
            BC --> BD
            BD --> BE
        end
    end
```

Specific implementations:
- **Forward Analysis**: Used by Input Expression Propagation (forward propagation)
- **Backward Analysis**: Used by Dead Variable Elimination (backward liveness analysis)

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs:1-468](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs:1-194]()

## Integration with Analysis Pipeline

The optimized IR is used by subsequent analyses to detect security vulnerabilities.

```mermaid
flowchart LR
    subgraph "cwe_checker Analysis Pipeline"
        direction LR
        Binary["Binary Input"] --> Ghidra["Ghidra P-code Extraction"]
        Ghidra --> IRGen["IR Generation"]
        IRGen --> IROptim["IR Optimization"]
        IROptim --> CoreAnalyses["Core Analyses"]
        CoreAnalyses --> CWECheckers["CWE Checkers"]
        CWECheckers --> Results["Results"]
    end
    
    subgraph "Optimization Impact"
        direction TB
        Opt1["Dead Code Eliminated"]
        Opt2["Expressions Simplified"]
        Opt3["Control Flow Normalized"]
        
        Ana1["More Precise Pointer Analysis"]
        Ana2["More Accurate String Analysis"]
        Ana3["Better Function Signatures"]
        
        Opt1 --> Ana1
        Opt2 --> Ana2
        Opt3 --> Ana3
    end
```

Benefits for the analysis pipeline:
- **Reduced complexity**: Simplified IR makes analysis more manageable
- **Improved precision**: Removed redundancy allows for more precise analyses
- **Normalized patterns**: Different code patterns are transformed into consistent forms

Sources: [src/cwe_checker_lib/src/analysis/graph/call.rs:1-326]()

## Conclusion

The IR optimization passes are a critical component of the cwe_checker analysis pipeline. By transforming the initial IR into a more analyzable form, they enable more precise and efficient vulnerability detection. Each pass tackles a specific aspect of optimization, and together they create a comprehensive approach to program simplification.

---

# Page: Dead Code Elimination

# Dead Code Elimination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/analysis/graph/call.rs](src/cwe_checker_lib/src/analysis/graph/call.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/control_flow_propagation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/control_flow_propagation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/intraprocedural_dead_block_elim.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/intraprocedural_dead_block_elim.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy/tests.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy/tests.rs)

</details>



## Purpose and Scope

This page documents the Dead Code Elimination (DCE) mechanism in the cwe_checker system. DCE is a crucial optimization pass in the intermediate representation (IR) processing pipeline that eliminates unnecessary code to improve analysis efficiency. Specifically, this optimization identifies and removes assignments to variables that are never used, which simplifies the IR and helps subsequent analysis passes.

For information about broader IR optimization strategies, see [IR Optimization](#4). For details about expression propagation (which works alongside DCE), see [Expression Propagation](#4.2).

## Overview of Dead Code Elimination

Dead Code Elimination in cwe_checker focuses primarily on eliminating dead variable assignments, which are assignments to variables whose values are never used before they are overwritten. This is an intraprocedural analysis that operates on the IR after it has been generated from Ghidra's P-code.

```mermaid
flowchart TD
    subgraph "Dead Code Elimination Process"
        direction LR
        IR["Program IR"] --> BuildCFG["Build Control Flow Graph"]
        BuildCFG --> ReverseCFG["Reverse CFG"]
        ReverseCFG --> IdentifyAliveVars["Identify Alive Variables"]
        IdentifyAliveVars --> RemoveDeadAssignments["Remove Dead Assignments"]
        RemoveDeadAssignments --> OptimizedIR["Optimized IR"]
    end
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs:41-89]()

## Key Concepts

### Alive and Dead Variables

The analysis uses two fundamental concepts:

1. **Alive Variable**: A variable is considered "alive" at a program point if there exists some path from that point to the end of the function where the variable may be read before it is overwritten.

2. **Dead Variable**: A variable is "dead" at a program point if it is not alive at that point.

Any assignment to a variable that is dead immediately after the assignment can be safely eliminated without affecting program behavior.

```mermaid
flowchart LR
    subgraph "Variable State Classification"
        direction TB
        Var["Variable x"] --> |"Assignment\nx = value"| Check{"Is x read\nbefore next\nassignment?"}
        Check -->|"Yes"| Alive["Alive Variable\n(Keep Assignment)"]
        Check -->|"No"| Dead["Dead Variable\n(Remove Assignment)"]
    end
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs:10-39]()

### Special Case Handling

The analysis applies special handling for function boundaries:

- **Call Sites**: All physical registers are considered alive, as the called function might read them
- **Return Sites**: All physical registers are considered alive, as the caller might read them
- **Temporary Registers**: Assumed to be inaccessible to callees and callers

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs:18-36]()

## Implementation Details

### DeadVariableElimPass Structure

The pass is implemented as a struct that implements the `IrPass` trait:

```mermaid
classDiagram
    class IrPass {
        <<trait>>
        +NAME: &'static str
        +DBG_IR_FORM: debug::IrForm
        +run(program: &mut Program) -> Vec<LogMessage>
    }
    
    class DeadVariableElimPass {
        +all_phys_registers: BTreeSet<Variable>
        +new(all_phys_registers: &BTreeSet<Variable>) -> Self
        +run(&mut self, program: &mut Program) -> Vec<LogMessage>
    }
    
    IrPass <|-- DeadVariableElimPass
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs:40-89]()

### Analysis Algorithm

The dead variable elimination process consists of two main phases:

1. **Computing Alive Variables**: A backward analysis that computes which variables are alive at each program point.
2. **Removing Dead Assignments**: Uses the alive variable information to remove assignments to dead variables.

```mermaid
flowchart TD
    subgraph "Dead Variable Elimination Analysis"
        direction TB
        Start["Start"] --> ReverseCFG["Reverse Control Flow Graph"]
        ReverseCFG --> BackwardPass["Backward Fixpoint Analysis"]
        BackwardPass --> CollectAliveVars["Collect Alive Variables at Block Ends"]
        CollectAliveVars --> ProcessBlocks["Process Each Block"]
        
        subgraph "For each block"
            ProcessDefs["Process Defs in Reverse Order"]
            CheckDef{"Is Assignment\nto Dead Var?"}
            RemoveDef["Remove Assignment"]
            UpdateAliveVars["Update Alive Variables Set"]
            KeepDef["Keep Assignment"]
            
            ProcessDefs --> CheckDef
            CheckDef -->|"Yes"| RemoveDef
            CheckDef -->|"No"| KeepDef
            KeepDef --> UpdateAliveVars
            UpdateAliveVars --> NextDef["Next Def"]
        end
        
        ProcessBlocks --> ProcessDefs
    end
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs:56-79](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs:344-467]()

## Alive Variable Computation

The computation of alive variables is performed using a backward interprocedural fixpoint computation. This efficiently propagates liveness information through the control flow graph.

### Context Structure

The analysis maintains a context structure that holds:

1. The reversed control flow graph
2. The set of all physical registers (assumed to be alive at calls/returns)
3. The set of all variables used by the program

```mermaid
classDiagram
    class Context {
        +graph: &Graph
        +all_phys_registers: AliveVariables
        +all_variables: BTreeSet<&Variable>
        +new(...) -> Context
    }
    
    class AliveVariables {
        +inner: Arc<AliveVariablesInner>
        +remove(var: &Variable)
        +contains(var: &Variable) -> bool
        +insert(var: &Variable)
        +to_owned() -> BTreeSet<&Variable>
    }
    
    class AliveVariablesInner {
        <<enum>>
        Top
        Vars(BTreeSet<&Variable>)
        Bottom
    }
    
    Context *-- AliveVariables
    AliveVariables *-- AliveVariablesInner
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs:60-92](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs:94-216]()

### Backward Propagation Rules

The analysis updates the set of alive variables based on different instruction types:

1. **For assignments** (`var = value`):
   - If `var` is alive after, remove it from alive set and add all variables used in `value`
   - If `var` is not alive after (dead assignment), do nothing

2. **For loads** (`var = *address`):
   - Remove `var` from alive set
   - Add all variables used in `address` to alive set

3. **For stores** (`*address = value`):
   - Add all variables used in `address` and `value` to alive set

4. **For jumps and branches**:
   - Add variables used in condition or jump target computation to alive set

5. **For call instructions**:
   - Consider all physical registers alive

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs:10-58](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs:234-341]()

## Integration with Other Passes

Dead Variable Elimination works most effectively when run after the Input Expression Propagation pass. This allows more assignments to be identified as dead.

```mermaid
flowchart LR
    subgraph "IR Optimization Pipeline"
        direction LR
        IR["Initial IR"] --> DeadBlockElim["Dead Block Elimination"]
        DeadBlockElim --> ExprProp["Input Expression Propagation"]
        ExprProp --> DeadVarElim["Dead Variable Elimination"]
        DeadVarElim --> CtrlFlowProp["Control Flow Propagation"]
        CtrlFlowProp --> SPAlign["Stack Pointer Alignment"]
        SPAlign --> OptimizedIR["Optimized IR"]
    end
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:129-132](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs:1-22]()

## Example: Dead Assignment Removal Process

Below is a simplified example of how the dead variable elimination works:

| Original Code | After Dead Variable Elimination | Explanation |
|---------------|----------------------------------|-------------|
| `B = A`       | `B = A`                         | Kept because B is used later |
| `C = B`       | `C = B`                         | Kept because C is used later |
| `RAX = C`     | Removed                         | Removed because RAX is overwritten before use |
| `RAX = B`     | `RAX = B`                       | Kept because RAX is used later |
| `RBX = C`     | `RBX = C`                       | Kept because RBX might be alive after function |
| `B = A`       | Removed                         | Removed because B is not used before reassignment |
| `C = B`       | Removed                         | Removed because C is not used after this point |

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs:91-144]()

## Performance Considerations

The dead variable elimination pass improves both the efficiency and the precision of subsequent analyses:

1. **Reduced IR Size**: By removing unnecessary assignments, the IR becomes smaller and faster to process
2. **Simplified Analysis**: Fewer variables and assignments make subsequent analyses more efficient
3. **Enhanced Precision**: By removing dead code, the signal-to-noise ratio for security analyses improves

The fixpoint computation is configured with a maximum of 100 steps to ensure termination, though in practice it should stabilize much faster.

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs:420-423]()

---

# Page: Expression Propagation

# Expression Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/analysis/graph/call.rs](src/cwe_checker_lib/src/analysis/graph/call.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/control_flow_propagation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/control_flow_propagation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/intraprocedural_dead_block_elim.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/intraprocedural_dead_block_elim.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy/tests.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy/tests.rs)

</details>



## Purpose and Overview

Expression Propagation is an optimization pass in cwe_checker's Intermediate Representation (IR) system that simplifies code by propagating expressions from their definition points to their usage points. This IR pass performs a forward dataflow analysis to identify input expressions that can be substituted into later expressions, reducing code complexity and enabling more effective dead variable elimination.

The Expression Propagation pass is specifically focused on finding opportunities to substitute variable references with the expressions that define those variables. Unlike simpler constant propagation, this pass can propagate complex expressions through the program, making the IR more amenable to subsequent analysis passes.

For information about dead code elimination which often works in conjunction with expression propagation, see [Dead Code Elimination](#4.1).

Sources:
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:9-25]()
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:131-132]()

## How Expression Propagation Works

Expression Propagation in cwe_checker operates as a forward gen-kill dataflow analysis that tracks mappings from variables to expressions throughout the program. This analysis is interprocedural, building a map of substitutable expressions at the beginning of each basic block.

### Dataflow Analysis Framework

```mermaid
flowchart TD
    subgraph "Expression Propagation Analysis"
        direction TB
        A["Control Flow Graph\nConstruction"] --> B["Forward Dataflow\nFixpoint Computation"]
        B --> C["Extract Expression Maps\nfor Basic Blocks"]
        C --> D["Apply Expression\nSubstitutions"]
    end
    
    subgraph "Substitution Process"
        direction TB
        E["For each Def/Jmp"] --> F["Check for\nsubstitution opportunities"]
        F --> G["Apply substitution\nif safe and beneficial"]
        G --> H["Update variable-to-expression\nmapping"]
    end
```

**Expression Propagation Dataflow Analysis:**
- **Direction**: Forward analysis
- **Strategy**: Must analysis (conservative)
- **Property Space**: Mappings from variables to expressions
- **GEN operation**: Assignments generate entries mapping variables to their defining expressions
- **KILL operation**: Assignments and loads kill entries whose expressions contain the assigned variable

Sources:
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:8-19]()
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs:10-15]()

### Algorithm Details

The algorithm operates in two main phases:

1. **Fixpoint Computation Phase**: Computes a mapping of variables to expressions at each program point through iterative dataflow analysis.
2. **Substitution Phase**: Applies the computed expression mappings to replace variable references with their defining expressions.

Additionally, before the main analysis, the pass performs a preparation step that merges consecutive assignments to the same variable to simplify the code further.

```mermaid
classDiagram
    class InputExpressionPropagationPass {
        +NAME: String
        +DBG_IR_FORM: debug::IrForm
        +new(construction_input: ())
        +run(program: Program)
        +assert_postconditions()
        -merge_same_var_assignments(program)
        -insert_expressions(insertables, program)
        -extend_expression(expression, insertable_expressions)
        -propagate_input_expressions(blk, apriori_insertable_expressions)
        -merge_def_assignments_to_same_var(block)
    }
    
    class Context {
        +graph: Graph
        +new(graph: Graph)
        +get_graph()
        +merge(value1, value2)
        +update_def(value, def)
        +update_call_stub(value_before_call, call)
        +update_jump(value, jump, untaken_conditional, target)
    }
    
    InputExpressionPropagationPass --> Context : uses
```

Sources:
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:27-52]()
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs:26-44]()

### Propagation Constraints and Safety

Expression propagation must adhere to certain constraints to maintain program correctness:

1. **Expression Complexity Limit**: The system enforces a maximum recursion depth of 10 for expressions to prevent excessive complexity growth.

2. **Variable Dependency Tracking**: Expressions dependent on variables that get redefined are no longer valid for propagation.

3. **Function Call Boundaries**: The propagation is primarily intraprocedural, with function calls acting as barriers that invalidate all propagation information.

When extending an expression by substituting a variable with its defining expression, the system checks:
- Whether the substitution would exceed the maximum recursion depth
- Whether the variable's defining expression is still valid (hasn't been invalidated by subsequent assignments)

Sources:
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:57-58]()
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:84-122]()
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs:117-129]()

## Implementation Details

### Merging Consecutive Assignments

Before the main analysis, the pass performs a preprocessing step that merges consecutive assignments to the same variable. This simplifies the IR by combining operations like:

```
x = a + b
x = x * c
```

into a single statement:

```
x = (a + b) * c
```

This is done by `merge_same_var_assignments` and `merge_def_assignments_to_same_var` functions, which iterate through all blocks in the program and consolidate consecutive assignments to the same variable when possible.

Sources:
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:60-65]()
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:216-276]()

### Expression Substitution Process

The core of the expression propagation happens in the `propagate_input_expressions` function, which:

1. Maintains a mapping of variables to their defining expressions
2. For each definition in a block:
   - If it's an assignment, tries to substitute the right-hand side with known expressions
   - Updates the mapping to include the new assignment
   - Removes mappings for variables that are no longer valid
3. For jumps, applies the same substitution logic to jump conditions or targets

```mermaid
flowchart TD
    subgraph "Expression Propagation in a Block"
        direction TB
        A["Initial variable-to-expression\nmapping"] --> B{"Process next instruction"}
        B -->|"Assignment"| C["Try to extend RHS expression\nby substituting variables"]
        C --> D["Update mapping:\nAdd new variable mapping\nRemove invalidated mappings"]
        B -->|"Load"| E["Try to extend address expression\nRemove variable from mapping"]
        B -->|"Store"| F["Try to extend address and value\nexpressions"]
        B -->|"Jump"| G["Try to extend jump condition\nor target expressions"]
        D --> H{"More instructions?"}
        E --> H
        F --> H
        G --> H
        H -->|"Yes"| B
        H -->|"No"| I["Propagation complete\nfor this block"]
    end
```

Sources:
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:132-214]()

### Fixpoint Computation

The interprocedural fixpoint computation for expression propagation:

1. Constructs a control flow graph for the program
2. Creates an initial state with no propagation information at entry points
3. Iteratively computes the fixpoint, merging information at control flow join points
4. Extracts the resulting variable-to-expression mappings for each basic block

The fixpoint computation conservatively merges information at join points by only keeping variable-to-expression mappings that are identical in all incoming paths.

Sources:
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs:164-193]()
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs:146-159]()

## Integration with Other Passes

Expression Propagation is designed to work in conjunction with other IR optimization passes in the cwe_checker system. The expression propagation pass is one of several IR optimization passes:

```mermaid
flowchart LR
    subgraph "IR Optimization Pipeline"
        direction LR
        A["Original IR"] --> B["Intraprocedural Dead\nBlock Elimination"]
        B --> C["Input Expression\nPropagation"]
        C --> D["Trivial Expression\nSubstitution"]
        D --> E["Dead Variable\nElimination"]
        E --> F["Control Flow\nPropagation"]
        F --> G["Stack Pointer\nAlignment Substitution"]
        G --> H["Optimized IR"]
    end
```

### Synergy with Dead Variable Elimination

The Expression Propagation pass has a particularly important relationship with the Dead Variable Elimination pass. By propagating expressions, more variables may become dead (no longer needed) because their values have been directly substituted at their use sites.

As noted in the code comments:

> The expression propagation allows more dead stores to be removed during [dead variable elimination].

This synergy makes the combination of these two passes particularly effective at simplifying the IR and removing unnecessary computation.

Sources:
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:131-132]()
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs:38-39]()

## Example of Expression Propagation

To illustrate how expression propagation works, consider this simplified example:

**Before Expression Propagation:**
```
def_1: B = A + 5
def_2: C = B * 2
def_3: D = C - 3
```

**After Expression Propagation:**
```
def_1: B = A + 5
def_2: C = (A + 5) * 2
def_3: D = ((A + 5) * 2) - 3
```

Note that in the actual implementation, there's a maximum recursion depth limit to prevent expressions from becoming too complex and unwieldy.

Sources:
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:57-58]()
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:107-113]()

## Summary

The Expression Propagation pass performs a forward dataflow analysis to identify opportunities to substitute variables with their defining expressions throughout the program. By propagating expressions from their definition points to their usage points, the pass simplifies the IR and enables more effective optimization by subsequent passes like Dead Variable Elimination.

The implementation carefully balances the benefits of expression propagation with constraints to prevent excessive expression complexity and maintain program correctness. The pass works synergistically with other optimization passes in the cwe_checker IR system to produce more analyzable code.

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/acceptance-tests.yml](.github/workflows/acceptance-tests.yml)
- [.github/workflows/codestyle_checks.yml](.github/workflows/codestyle_checks.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [test/artificial_samples/.dockerignore](test/artificial_samples/.dockerignore)
- [test/artificial_samples/SConstruct](test/artificial_samples/SConstruct)
- [test/artificial_samples/cwe_252.c](test/artificial_samples/cwe_252.c)
- [test/artificial_samples/install_cross_compilers.sh](test/artificial_samples/install_cross_compilers.sh)
- [test/lkm_samples/build.sh](test/lkm_samples/build.sh)
- [test/src/lib.rs](test/src/lib.rs)

</details>



This page documents the development workflow, build process, and testing infrastructure for the cwe_checker project. It covers setting up a development environment, building the project, running tests across multiple architectures, and understanding the continuous integration pipeline.

For information about building and running cwe_checker in a production environment, see [Installation and Setup](#1.1).

## Development Environment Setup

The cwe_checker project is written in Rust and uses Ghidra for binary analysis. To set up a development environment:

1. Install Rust using [rustup](https://rustup.rs/)
2. Install Ghidra
3. Clone the repository

```bash
# Install latest stable Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Clone the repository
git clone https://github.com/fkie-cad/cwe_checker.git
cd cwe_checker
```

Sources: [Dockerfile:1-8](), [Makefile:4-6]()

## Build System

The cwe_checker project uses Cargo (Rust's package manager and build tool) along with a Makefile for common operations. There are several ways to build the project:

### Local Build

```bash
# Build and install with default Ghidra path
make

# Or specify the Ghidra path
make GHIDRA_PATH=/path/to/ghidra
```

### Docker Build

For reproducible builds and to avoid setting up dependencies locally:

```bash
# Build Docker image
make docker

# Or manually build the Docker image
docker build -t cwe_checker .
```

### Diagram: Build Process Overview

```mermaid
flowchart TD
    subgraph "Development Environment"
        Source["Source Code"] --> CargoCheck["cargo check"]
        Source --> CargoBuild["cargo build"]
        CargoBuild --> BinaryArtifacts["cwe_checker binary"]
    end
    
    subgraph "Docker Build"
        DockerFile["Dockerfile"] --> BuildStage["Build Stage (rust:1.82-alpine)"]
        BuildStage --> RustBinary["Compiled x86_64-linux-musl Binary"]
        RustBinary --> RuntimeStage["Runtime Stage (ghidra_headless_base)"]
        RuntimeStage --> DockerImage["cwe_checker Docker Image"]
    end
    
    subgraph "Installation"
        BinaryArtifacts --> LocalInstall["Local Installation"]
        DockerImage --> ContainerRun["Container Runtime"]
    end
```

Sources: [Dockerfile:1-46](), [Makefile:4-7](), [Makefile:54-56]()

## Testing Framework

The cwe_checker has a comprehensive testing infrastructure that includes unit tests, integration tests, and acceptance tests across multiple architectures.

### Unit Tests

Unit tests verify individual components of the codebase:

```bash
# Run unit tests
cargo test --locked
```

### Acceptance Tests

Acceptance tests verify that cwe_checker correctly identifies vulnerabilities in specially crafted binaries. These tests are run against binaries compiled for different architectures and with different compilers.

```bash
# Run acceptance tests
make test
```

These tests require pre-compiled test binaries. You can compile them with:

```bash
# Compile test binaries
make compile_test_files
```

### Diagram: Testing Framework Architecture

```mermaid
flowchart TD
    subgraph "Test Source Files"
        TestSamples["Test C/C++ Files"] --> CrossCompile["Cross-Compilation (SCons)"]
        CrossCompile --> CompiledBinaries["Compiled Test Binaries"]
    end
    
    subgraph "Test Framework"
        TestCase["CweTestCase Struct"] --> TestFunctions["Test Functions"]
        TestFunctions --> TestRunner["Test Runner"]
    end
    
    subgraph "Test Execution"
        CompiledBinaries --> TestRunner
        TestRunner --> Docker["Docker Execution"]
        TestRunner --> Native["Native Execution"]
        Docker --> Results["Test Results"]
        Native --> Results
    end
    
    CompiledBinaries --> ArchitectureTests["Tests for Different Architectures"]
    ArchitectureTests --> Aarch64["aarch64"]
    ArchitectureTests --> Arm["arm"]
    ArchitectureTests --> Mips["mips/mips64"]
    ArchitectureTests --> X86_64["x86/x86_64"]
    ArchitectureTests --> PowerPC["ppc/ppc64"]
    ArchitectureTests --> RISCV["riscv64"]
```

Sources: [test/src/lib.rs:6-19](), [test/src/lib.rs:24-139](), [Makefile:8-18]()

### Test Case Structure

The testing framework is built around the `CweTestCase` struct, which represents an individual test case with specific architecture, compiler, and expected results.

```mermaid
classDiagram
    class CweTestCase {
        +String cwe
        +String architecture
        +String compiler
        +String check_name
        +bool skipped
        +bool is_lkm
        +get_filepath()
        +run_test()
    }
    
    CweTestCase --> TestExecution : uses
    
    class TestExecution {
        +execute_tests()
        +check_results()
        +report_errors()
    }
```

Sources: [test/src/lib.rs:24-39](), [test/src/lib.rs:51-139]()

### Supported Test Architectures and Compilers

The testing framework supports a wide range of architectures and compilers to ensure cwe_checker works correctly across different platforms:

| Architecture | Linux Compilers | Windows Compilers | LKM Support |
|--------------|-----------------|-------------------|-------------|
| x86_64       | gcc, clang      | mingw32-gcc       | No          |
| x86          | gcc, clang      | mingw32-gcc       | No          |
| arm          | gcc, clang      | -                 | No          |
| aarch64      | gcc, clang      | -                 | Yes         |
| mips/mipsel  | gcc, clang      | -                 | No          |
| mips64/mips64el | gcc, clang   | -                 | No          |
| ppc          | gcc             | -                 | No          |
| ppc64/ppc64le | gcc, clang     | -                 | No          |
| riscv64      | gcc, clang      | -                 | No          |

Sources: [test/src/lib.rs:6-22](), [test/artificial_samples/SConstruct:5-71]()

## Cross-Compilation Infrastructure

The test framework relies on cross-compilation to build test binaries for multiple architectures:

### Diagram: Cross-Compilation System

```mermaid
flowchart TD
    subgraph "Cross-Compilation Environment"
        TestSource["Test Source Files"] --> SCons["SCons Build Tool"]
        CompilerConfig["Architecture/Compiler Config"] --> SCons
    end
    
    subgraph "Compiler Infrastructure"
        GCCMulti["GCC Cross-Compilers"]
        Clang["Clang with Targets"]
        MinGW["MinGW for Windows"]
    end
    
    GCCMulti --> SCons
    Clang --> SCons
    MinGW --> SCons
    
    SCons --> TestBinaries["Test Binaries"]
    
    subgraph "Binary Types"
        ELF["ELF Binaries (Linux)"]
        PE["PE Binaries (Windows)"]
        LKM["Kernel Modules (.ko)"]
    end
    
    TestBinaries --> ELF
    TestBinaries --> PE
    TestBinaries --> LKM
```

Sources: [test/artificial_samples/SConstruct:1-165](), [test/artificial_samples/install_cross_compilers.sh:1-43](), [test/lkm_samples/build.sh:1-19]()

## Continuous Integration

The project uses GitHub Actions for continuous integration, with several workflows to ensure code quality and correctness:

### Diagram: CI/CD Pipeline

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        PR["Pull Request/Push"] --> CodeStyleChecks["Code Style Checks"]
        PR --> UnitTests["Unit Tests"]
        PR --> AcceptanceTests["Acceptance Tests"]
        
        CodeStyleChecks --> RustFmt["Rust Format Check"]
        CodeStyleChecks --> Clippy["Clippy Lints"]
        CodeStyleChecks --> Docs["Documentation Build"]
        
        AcceptanceTests --> CrossCompile["Cross-Compile Test Binaries"]
        CrossCompile --> DockerBuild["Docker Image Build"]
        DockerBuild --> TestRun["Run Tests in Docker"]
    end
    
    subgraph "Artifacts"
        TestRun --> TestBinaries["Test Binaries Archive"]
        DockerBuild --> DockerImage["Docker Image"]
    end
    
    subgraph "Results"
        RustFmt --> CodeQuality["Code Quality Status"]
        Clippy --> CodeQuality
        Docs --> CodeQuality
        UnitTests --> BuildStatus["Build Status"]
        TestRun --> BuildStatus
    end
```

Sources: [.github/workflows/codestyle_checks.yml:1-63](), [.github/workflows/unit-tests.yml:1-25](), [.github/workflows/acceptance-tests.yml:1-62]()

### CI Workflow Details

1. **Code Style Checks**:
   - Runs `rustfmt` to verify code formatting
   - Runs `clippy` to check for common coding mistakes and issues
   - Builds documentation to ensure it compiles without warnings

2. **Unit Tests**:
   - Runs unit tests across the codebase

3. **Acceptance Tests**:
   - Builds Docker image
   - Cross-compiles test binaries
   - Runs acceptance tests against the binaries
   - Archives test binaries as artifacts

Sources: [.github/workflows/codestyle_checks.yml:12-62](), [.github/workflows/unit-tests.yml:11-24](), [.github/workflows/acceptance-tests.yml:16-50]()

## Code Style and Quality

The project enforces code style and quality using several tools:

```bash
# Run code style and quality checks
make check
```

This runs:
- `cargo fmt -- --check`: Verifies code formatting
- `cargo clippy -- -D clippy::all -D missing_docs`: Checks for code issues and ensures documentation
- `cargo doc`: Builds documentation to verify it compiles without warnings

Sources: [Makefile:37-41](), [.github/workflows/codestyle_checks.yml:12-62]()

## Benchmarking

The project includes benchmarking capabilities to measure performance:

```bash
# Run benchmarks
make bench
```

This requires benchmark binaries in the `src/cwe_checker_lib/benches/_data/` directory.

Sources: [Makefile:30-35]()

## Test Case Details

Test cases are designed to validate cwe_checker's ability to detect specific vulnerabilities. Each test case targets a specific CWE (Common Weakness Enumeration) with known vulnerabilities.

### Example: CWE-252 Test Structure

The CWE-252 test file includes multiple test cases with different patterns:

```mermaid
flowchart TD
    subgraph "CWE-252 Test Structure"
        TestFile["cwe_252.c"] --> TestCases["Test Cases"]
        TestCases --> InterCaller["Inter-procedural Caller"]
        TestCases --> InterCallee["Inter-procedural Callee"]
        TestCases --> Intra["Intra-procedural Tests"]
        
        InterCaller --> VariousPatterns1["Different Storage Locations"]
        InterCallee --> VariousPatterns2["Different Return Methods"]
        Intra --> VariousPatterns3["Different Checking Patterns"]
    end
    
    subgraph "Test Execution"
        TestFile --> Compilation["Cross-Compilation"]
        Compilation --> Architectures["Multiple Architectures"]
        Compilation --> Compilers["Multiple Compilers"]
        Architectures --> TestBinaries["Test Binaries"]
        Compilers --> TestBinaries
        TestBinaries --> CweCheckerRun["cwe_checker Execution"]
        CweCheckerRun --> Results["Test Results Verification"]
    end
```

Sources: [test/artificial_samples/cwe_252.c:1-376](), [test/src/lib.rs:494-515]()

## Running the Tests

The project provides several ways to run tests:

### Command-Line Test Execution

```bash
# Run all tests
make test

# Run unit tests only
cargo test --locked

# Run acceptance tests with Docker
cargo test --locked --no-fail-fast -p acceptance_tests_ghidra -F docker -- --show-output --ignored
```

Tests are also run automatically in the CI/CD pipeline for each pull request and push to the master branch.

Sources: [Makefile:8-18](), [.github/workflows/acceptance-tests.yml:36-39]()

## Development Workflow

The recommended development workflow is:

1. Make code changes
2. Run unit tests: `cargo test`
3. Run code style checks: `make check`
4. Build and test locally: `make` and `make test`
5. If applicable, compile test files and run acceptance tests
6. Submit a pull request

Changes are verified by the CI/CD pipeline, which runs all tests and checks.

Sources: [Makefile:1-57](), [.github/workflows/unit-tests.yml:1-25](), [.github/workflows/codestyle_checks.yml:1-63](), [.github/workflows/acceptance-tests.yml:1-62]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/acceptance-tests.yml](.github/workflows/acceptance-tests.yml)
- [.github/workflows/codestyle_checks.yml](.github/workflows/codestyle_checks.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [src/cwe_checker_lib/benches/_data/.gitkeep](src/cwe_checker_lib/benches/_data/.gitkeep)
- [src/cwe_checker_lib/benches/benchmarks.rs](src/cwe_checker_lib/benches/benchmarks.rs)
- [test/lkm_samples/build.sh](test/lkm_samples/build.sh)

</details>



This document describes the build system architecture for the cwe_checker project, including the core build configurations, dependencies, Docker integration, and CI/CD workflows. For information about the testing framework, see [Testing Framework](#5.2).

## Overview

The cwe_checker build system is primarily based on Rust's Cargo build tool with additional support for Docker-based builds, cross-compilation, and CI/CD integration. The system enables building the main cwe_checker binary and related tools while supporting various development workflows including testing, benchmarking, and code quality checks.

```mermaid
flowchart TD
    subgraph "Build Methods"
        Native["Native Build\n(Cargo)"]
        Docker["Docker Build"]
    end

    subgraph "Build Artifacts"
        CWEChecker["cwe_checker Binary"]
        Config["Configuration Files"]
        PcodeExt["P-code Extractor"]
        InstallTool["cwe_checker_install"]
    end

    subgraph "Build Dependencies"
        Rust["Rust 1.82+"]
        Ghidra["Ghidra Headless"]
        MuslLib["musl-dev"]
    end

    subgraph "CI/CD Checks"
        UnitTests["Unit Tests"]
        CodeStyle["Code Style\n(rustfmt + clippy)"]
        AcceptTests["Acceptance Tests"]
        DocCheck["Documentation Check"]
    end

    Native --> CWEChecker
    Native --> InstallTool
    Docker --> CWEChecker
    Rust --> Native
    MuslLib --> Docker
    Ghidra --> PcodeExt
    
    CWEChecker --> AcceptTests
    Native --> UnitTests
    Native --> CodeStyle
    Native --> DocCheck
```

Sources: [Dockerfile:1-10](), [Makefile:1-10](), [.github/workflows/unit-tests.yml:10-24]()

## Environment and Dependencies

The cwe_checker build system requires the following key dependencies:

| Dependency | Required Version | Purpose |
|------------|------------------|---------|
| Rust       | 1.82.0+          | Main programming language and compiler |
| Cargo      | Matching Rust    | Build system and package manager |
| Ghidra     | 11.2+            | Required for P-code extraction |
| Docker     | Recent           | Alternative build method and testing |
| musl-dev   | Alpine 3.20      | For static linking (Docker builds) |

The system supports both native builds and Docker-based builds, with Docker being the recommended approach for consistent environments across development machines.

Sources: [Dockerfile:1-5](), [.github/workflows/unit-tests.yml:15-20](), [.github/workflows/acceptance-tests.yml:21-22]()

## Build Configuration

The build system uses several key configuration approaches:

1. **Cargo.toml files** - Define dependencies, build configurations, and project structure (not shown in provided files)
2. **Makefile targets** - Provide convenient shortcuts for common operations
3. **Docker multi-stage builds** - Create optimized images for runtime use
4. **GitHub Actions workflows** - Define CI/CD processes

```mermaid
flowchart TD
    subgraph "Configuration Files"
        CargoToml["Cargo.toml"]
        MakeFile["Makefile"]
        DockerFile["Dockerfile"]
        GHActions["GitHub Workflow YAMLs"]
    end

    subgraph "Build Targets"
        direction LR
        Debug["Debug Build"]
        Release["Release Build"]
        StaticBuild["Static musl Build"]
        DockerImage["Docker Image"]
    end

    subgraph "Build Commands"
        CargoBuild["cargo build"]
        CargoTest["cargo test"]
        CargoBench["cargo bench"]
        MakeAll["make all"]
        MakeDocker["make docker"]
    end

    CargoToml --> CargoBuild
    MakeFile --> MakeAll
    MakeFile --> MakeDocker
    DockerFile --> MakeDocker
    
    CargoBuild --> Debug
    CargoBuild --> Release
    MakeAll --> Release
    MakeDocker --> DockerImage
    DockerFile --> StaticBuild
    GHActions --> DockerImage
```

Sources: [Dockerfile:7-9](), [Makefile:1-56]()

## Native Build Process

When building natively with Cargo, the build system follows these steps:

1. Compiles the Rust code using `cargo build`
2. Uses a special installation tool (`cwe_checker_install`) to install the binary and associated files
3. Configures the integration with Ghidra based on the provided Ghidra path

The Makefile provides several targets for the native build workflow:

| Target | Description |
|--------|-------------|
| `all` | Builds the project and installs it with Ghidra integration |
| `clean` | Removes build artifacts |
| `uninstall` | Uninstalls the cwe_checker |
| `documentation` | Generates code documentation |
| `check` | Runs code style and format checks |

Sources: [Makefile:3-6](), [Makefile:43-52]()

## Docker-based Build Process

The Docker build uses a multi-stage approach that creates a lightweight runtime image:

```mermaid
flowchart TD
    subgraph "Builder Stage"
        direction TB
        RustImage["rust:1.82-alpine3.20"]
        MuslDev["musl-dev Installation"]
        CargoBuild["cargo build\n--target x86_64-unknown-linux-musl\n--locked"]
        StaticBinary["Static Binary"]
    end

    subgraph "Runtime Stage"
        direction TB
        GhidraBase["ghcr.io/fkie-cad/ghidra_headless_base:v11.2"]
        BashInstall["bash Installation"]
        UserSetup["Non-root User Setup"]
        CopyArtifacts["Copy Build Artifacts"]
        FinalImage["Final cwe_checker Image"]
    end

    RustImage --> MuslDev
    MuslDev --> CargoBuild
    CargoBuild --> StaticBinary
    
    GhidraBase --> BashInstall
    BashInstall --> UserSetup
    UserSetup --> CopyArtifacts
    StaticBinary --> CopyArtifacts
    CopyArtifacts --> FinalImage
```

The Docker build process:
1. Uses Rust Alpine image to build a statically linked binary
2. Creates a final image based on a minimal Ghidra headless base
3. Configures a non-root user for security
4. Copies only the necessary artifacts to the final image

Sources: [Dockerfile:1-46](), [Makefile:54-56]()

## Test Binary Compilation

The build system includes special processes for compiling test binaries across multiple architectures:

1. **Artificial Samples** - Built using a Docker-based cross-compilation environment
2. **Linux Kernel Modules (LKM)** - Built using a specialized build script

The cross-compilation environment enables testing cwe_checker against binaries for various architectures, which is essential for comprehensive testing.

```mermaid
flowchart TD
    subgraph "Cross-Compilation Environment"
        CrossCompDocker["cross_compiling Docker Image"]
        SCons["SCons Build System"]
        LKMBuild["LKM Build Script"]
    end

    subgraph "Test Binary Artifacts"
        ArtificalSamples["Artificial Samples\n(Multiple Architectures)"]
        LKMSamples["LKM Samples\n(Kernel Modules)"]
    end

    subgraph "Test Execution"
        AcceptanceTests["Acceptance Tests"]
    end

    CrossCompDocker --> SCons
    SCons --> ArtificalSamples
    LKMBuild --> LKMSamples
    
    ArtificalSamples --> AcceptanceTests
    LKMSamples --> AcceptanceTests
```

Sources: [Makefile:20-28](), [test/lkm_samples/build.sh:1-19](), [.github/workflows/acceptance-tests.yml:23-31]()

## Benchmarking Infrastructure

The build system includes a comprehensive benchmarking framework that:

1. Measures performance of various cwe_checker components
2. Supports comparison against baseline measurements
3. Uses test binaries across multiple architectures

The benchmarks are invoked via the `make bench` target, which runs the Criterion-based benchmarks defined in `benchmarks.rs`.

Key benchmark categories include:
- Interprocedural CFG construction
- IR optimization passes
- Core analyses performance
- Individual checker performance

Sources: [Makefile:30-35](), [src/cwe_checker_lib/benches/benchmarks.rs:1-98](), [src/cwe_checker_lib/benches/benchmarks.rs:833-868]()

## CI/CD Integration

The build system is integrated with GitHub Actions for continuous integration, providing automated:

1. Unit testing
2. Code style and format verification
3. Documentation checks
4. Acceptance testing

```mermaid
flowchart TD
    subgraph "GitHub Workflows"
        UnitTestCI["Unit Tests Workflow"]
        CodeStyleCI["Code Style Workflow"]
        AcceptanceCI["Acceptance Tests Workflow"]
    end

    subgraph "Jobs"
        UnitTest["cargo test --locked"]
        FmtCheck["cargo fmt -- --check"]
        ClippyCheck["cargo clippy"]
        DocCheck["cargo doc"]
        DockerBuild["docker build"]
        TestBinaries["Build Test Binaries"]
        RunAccept["Run Acceptance Tests"]
    end

    UnitTestCI --> UnitTest
    
    CodeStyleCI --> FmtCheck
    CodeStyleCI --> ClippyCheck
    CodeStyleCI --> DocCheck
    
    AcceptanceCI --> DockerBuild
    AcceptanceCI --> TestBinaries
    AcceptanceCI --> RunAccept
```

The CI workflows ensure code quality and functionality across different aspects of the project:

| Workflow | Purpose | Key Checks |
|----------|---------|------------|
| Unit Tests | Verify core functionality | `cargo test` |
| Code Style | Maintain code quality | rustfmt, clippy, doc warnings |
| Acceptance Tests | Verify end-to-end functionality | Tests with real binaries |

Sources: [.github/workflows/unit-tests.yml:1-24](), [.github/workflows/codestyle_checks.yml:1-63](), [.github/workflows/acceptance-tests.yml:1-62]()

## Build System Commands

The most common build commands are:

| Command | Description |
|---------|-------------|
| `make all` | Build and install cwe_checker |
| `make docker` | Build the Docker image |
| `make test` | Run all tests |
| `make bench` | Run benchmarks |
| `make check` | Run code quality checks |
| `cargo build` | Build the project without installing |
| `cargo test` | Run unit tests only |

Sources: [Makefile:3-56]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [src/cwe_checker_lib/benches/_data/.gitkeep](src/cwe_checker_lib/benches/_data/.gitkeep)
- [src/cwe_checker_lib/benches/benchmarks.rs](src/cwe_checker_lib/benches/benchmarks.rs)
- [test/artificial_samples/.dockerignore](test/artificial_samples/.dockerignore)
- [test/artificial_samples/SConstruct](test/artificial_samples/SConstruct)
- [test/artificial_samples/cwe_252.c](test/artificial_samples/cwe_252.c)
- [test/artificial_samples/install_cross_compilers.sh](test/artificial_samples/install_cross_compilers.sh)
- [test/src/lib.rs](test/src/lib.rs)

</details>



This document describes the testing framework used in the `cwe_checker` project. It covers the structure, organization, and execution of acceptance tests and benchmarks used to verify the functionality and performance of the cwe_checker tool. For information about the build system, see [Build System](#5.1).

## Overview

The `cwe_checker` testing framework consists of several components:

1. **Acceptance Tests**: Verify that the cwe_checker properly detects vulnerabilities in specially crafted test binaries
2. **Test Samples**: Cross-compiled artificial samples with known vulnerabilities
3. **Benchmarking**: Performance testing for various analyzers and checkers

The testing framework is designed to work across multiple CPU architectures and compiler combinations to ensure broad compatibility of the tool.

Sources: [test/src/lib.rs:1-23]()

## Test Architecture

The testing framework validates cwe_checker's ability to detect vulnerabilities across different architectures, compilers, and binary formats.

```mermaid
flowchart TD
    subgraph TestSamples["Test Sample Generation"]
        ArtificialSamples["Artificial Samples (.c)"]
        SConscript["SConstruct Build Script"]
        CrossCompilers["Cross-Compilers"]
        LKMSamples["Linux Kernel Module Samples"]
        
        ArtificialSamples --> SConscript
        LKMSamples --> SConscript
        CrossCompilers --> SConscript
        SConscript --> CompiledSamples["Compiled Test Binaries (.out/.ko)"]
    end
    
    subgraph TestFramework["Test Framework"]
        TestCases["CweTestCase Struct"]
        TestRun["run_test() Method"]
        TestResults["Test Results"]
        
        TestCases --> TestRun
        TestRun --> TestResults
    end
    
    subgraph TestTypes["Test Types"]
        AcceptanceTests["Acceptance Tests"]
        BenchmarkTests["Benchmark Tests"]
    end
    
    CompiledSamples --> TestCases
    TestResults --> AcceptanceTests
    TestResults --> BenchmarkTests
    
    CompiledSamples -.-> |"Tests Against"|cwe_checker["cwe_checker Execution"]
    cwe_checker -.-> |"Outputs"|TestRun
```

Sources: [test/src/lib.rs:24-50](), [test/artificial_samples/SConstruct:1-164]()

## Acceptance Testing Framework

The core of the testing framework is built around the `CweTestCase` struct, which represents an individual test case.

### Test Case Structure

```mermaid
classDiagram
    class CweTestCase {
        +String cwe
        +String architecture
        +String compiler
        +String check_name
        +bool skipped
        +bool is_lkm
        +get_filepath() String
        +run_test(search_string, num_expected_occurrences) Result~(), String~
    }
```

Each test case contains:
- **cwe**: The name of the CWE being tested
- **architecture**: CPU architecture the test case was compiled for
- **compiler**: Compiler used to compile the test
- **check_name**: The name of the cwe_checker module to execute
- **skipped**: Whether this test should be skipped
- **is_lkm**: Whether the test binary is a Linux kernel module

Sources: [test/src/lib.rs:24-39]()

### Test Execution Process

The `run_test` method:
1. Determines the filepath of the test binary
2. Skips the test if marked as skipped
3. Runs cwe_checker against the binary, either natively or via Docker
4. Analyzes the output for the expected number of CWE occurrences
5. Reports success or failure

Sources: [test/src/lib.rs:51-140]()

### Test Case Management

The testing framework provides utilities to:
- Mark tests as skipped based on architecture, compiler, or combinations
- Create test cases for Linux binaries, Windows binaries, or Linux kernel modules
- Print error messages for failed tests

Sources: [test/src/lib.rs:141-250]()

## Test Samples

### Supported Architectures and Compilers

```
Architectures: aarch64, arm, mips64, mips64el, mips, mipsel, ppc64, ppc64le, ppc, x64, x86, riscv64
Compilers: gcc, clang
Windows Architectures: x64, x86
Windows Compilers: mingw32-gcc
LKM Architectures: aarch64
LKM Compilers: clang
```

Sources: [test/src/lib.rs:6-22](), [test/artificial_samples/SConstruct:5-20]()

### Cross-Compilation

Test samples are cross-compiled for multiple architectures and compilers using a SCons build script. The script:
1. Defines supported architectures and compilers
2. Sets appropriate compilation flags for each target
3. Compiles C and C++ source files with the right compilers
4. Handles architecture-specific optimization and build settings

Supporting cross-compilation requires installing various compiler toolchains, which is facilitated by the `install_cross_compilers.sh` script.

Sources: [test/artificial_samples/SConstruct:1-164](), [test/artificial_samples/install_cross_compilers.sh:1-43]()

### Test Sample Format

Test samples are organized as C/C++ files with structured comments that indicate:
- Where CWE warnings should be triggered
- The reason for the warning
- The expected source and sink locations

The following example demonstrates the format:

```c
/* CWE_WARNING, 1 */  // Source location
...
/* CWE_WARNING, 2, reason=empty_state */  // Sink location
```

Sources: [test/artificial_samples/cwe_252.c:6-41]()

## Running Tests

Test execution is handled by the `run_tests!` macro, which:
1. Takes a list of test cases
2. Defines the expected number of occurrences for each architecture/compiler combination
3. Runs each test and collects errors
4. Prints detailed error reports if any tests fail

```mermaid
flowchart TD
    TestCase["CweTestCase"]
    TestExecution["run_test() Method"]
    CheckOutput["Check Expected Results"]
    
    subgraph DockerExecution["Docker Execution"]
        DockerSetup["Configure Docker"]
        RunInDocker["Run cwe_checker in Container"]
    end
    
    subgraph NativeExecution["Native Execution"]
        RunNative["Run cwe_checker Natively"]
    end
    
    TestCase --> |"If feature=docker"|DockerSetup
    TestCase --> |"If not feature=docker"|RunNative
    
    DockerSetup --> RunInDocker
    RunInDocker --> CheckOutput
    RunNative --> CheckOutput
    
    CheckOutput --> |"Success"|ReportSuccess["Print Success"]
    CheckOutput --> |"Failure"|ReportFailure["Collect Error"]
    ReportFailure --> PrintErrors["Print Detailed Errors"]
```

Sources: [test/src/lib.rs:252-325]()

## Benchmark Framework

In addition to functional tests, the cwe_checker includes a comprehensive benchmarking framework for performance testing.

### Benchmark Categories

The benchmarking framework tests:
1. **Core Analysis Performance**: CFG construction, function signatures, pointer inference, string abstractions
2. **IR Optimization Passes**: Dead block elimination, expression propagation, etc.
3. **CWE Checker Performance**: Individual checker modules

### Benchmark Execution

Benchmarks are run against standard inputs (ls, netfs.ko) for various architectures to provide consistent performance measurements across code changes.

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:1-54](), [src/cwe_checker_lib/benches/benchmarks.rs:98-114]()

### Benchmark Metrics

Benchmarks measure:
- Execution time (wall clock time)
- Throughput (elements processed per second)
- Performance improvements/regressions between code versions

The framework uses the Criterion.rs library for statistical analysis of benchmark results.

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:59-97]()

## Writing New Tests

### Adding a New CWE Test

To add a new CWE test:
1. Create a C/C++ file in `test/artificial_samples/` that demonstrates the vulnerability
2. Add a test function in `test/src/lib.rs` that:
   - Creates test cases using `all_test_cases()`
   - Marks specific architecture/compiler combinations to skip if needed
   - Uses the `run_tests!` macro to execute the tests
3. Annotate the test with `#[test]` and `#[ignore]` attributes

### Test Case Considerations

When creating test cases:
- Include examples of both vulnerable and safe code
- Support multiple architectures where possible
- Add clear comments indicating expected behavior
- Use the naming convention described in the samples

Sources: [test/src/lib.rs:326-721](), [test/artificial_samples/cwe_252.c:6-41]()

## CI/CD Integration

The testing framework integrates with CI/CD systems through:
- Docker containers for consistent test environments
- Support for both native and containerized test execution
- Specialized test skipping for platform-specific tests

The framework enables automated validation of cwe_checker functionality across multiple platforms and architectures.

Sources: [test/src/lib.rs:85-115](), [.dockerignore:1-4](), [test/artificial_samples/.dockerignore:1-3]()

## Test Organization

```mermaid
flowchart TD
    subgraph TestDirectory["test/"]
        AcceptanceLib["src/lib.rs"]
        
        subgraph Samples["Test Samples"]
            ArtificialDir["artificial_samples/"]
            LKMDir["lkm_samples/"]
            BareMetalDir["bare_metal_samples/"]
        end
        
        AcceptanceLib --> |"Uses"|Samples
    end
    
    subgraph Benchmarks["src/cwe_checker_lib/benches/"]
        BenchmarksSrc["benchmarks.rs"]
        BenchmarkData["_data/"]
    end
    
    TestDirectory --- Benchmarks
```

Sources: [test/src/lib.rs:1-723](), [src/cwe_checker_lib/benches/benchmarks.rs:1-54](), [src/cwe_checker_lib/benches/_data/.gitkeep:1]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/acceptance-tests.yml](.github/workflows/acceptance-tests.yml)
- [.github/workflows/codestyle_checks.yml](.github/workflows/codestyle_checks.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [src/cwe_checker_lib/benches/_data/.gitkeep](src/cwe_checker_lib/benches/_data/.gitkeep)
- [src/cwe_checker_lib/benches/benchmarks.rs](src/cwe_checker_lib/benches/benchmarks.rs)
- [test/lkm_samples/build.sh](test/lkm_samples/build.sh)

</details>



This document explains how to benchmark the cwe_checker's performance, interpret results, and use benchmarking during development. Benchmarking is crucial for monitoring performance impacts of code changes and ensuring that the cwe_checker remains efficient across different architectures and input programs.

## Overview

The cwe_checker includes a comprehensive benchmarking suite built using the Rust [Criterion](https://github.com/bheisler/criterion.rs) framework. Benchmarks measure performance across key components:

- Control Flow Graph (CFG) construction
- Call Graph (CG) construction 
- IR optimization passes
- Core analyses (function signatures, pointer inference, string abstractions)
- Individual CWE checkers

All benchmarks run against a variety of architectures using standard binary files as test inputs.

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:1-98]()

## Benchmark Architecture

The benchmarking system evaluates performance across multiple dimensions of the cwe_checker analysis pipeline.

```mermaid
flowchart TD
    subgraph "Benchmark Categories"
        direction LR
        CFG["CFG Construction"]
        CG["Call Graph Construction"]
        IRPasses["IR Optimization Passes"]
        CoreAnalyses["Core Analyses"]
        Checkers["CWE Checkers"]
    end

    subgraph "Binary Inputs"
        LS["ls Binaries\n(user applications)"]
        NETFS["netfs.ko Binaries\n(kernel modules)"]
    end

    subgraph "Target Architectures"
        ARCH["amd64, arm64, armel,\narmhf, hppa, m68k,\nmipsel, mips64el, ppc64el,\nriscv64, sh4, sparc64, x86"]
    end

    BinVer["P-code Extracted Files\n(pre-processed by Ghidra)"]
    
    LS --> BinVer
    NETFS --> BinVer
    ARCH --> BinVer
    
    BinVer --> CFG
    BinVer --> CG
    BinVer --> IRPasses
    BinVer --> CoreAnalyses
    BinVer --> Checkers
    
    Results["Benchmark Results\n(time measurements)"]

    CFG --> Results
    CG --> Results  
    IRPasses --> Results
    CoreAnalyses --> Results
    Checkers --> Results
```

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:118-176](), [src/cwe_checker_lib/benches/benchmarks.rs:738-782](), [src/cwe_checker_lib/benches/benchmarks.rs:784-831]()

## Benchmark Components

The benchmarking framework tests the following specific components:

```mermaid
flowchart LR
    subgraph "IR Optimization Passes"
        direction TB
        DBE["DeadBlockElimination"]
        IEP["InputExpressionPropagation"]
        TES["TrivialExpressionSubstitution"]
        DVE["DeadVariableElimination"]
        CFP["ControlFlowPropagation"]
        SPA["StackPointerAlignmentSubstitution"]
    end

    subgraph "Core Analyses"
        direction TB
        FS["FunctionSignatures"]
        PI["PointerInference"]
        SA["StringAbstraction"]
    end

    subgraph "CWE Checkers"
        direction TB
        CWE119["CWE119: BufferOverflow"]
        CWE134["CWE134: FormatString"]
        CWE190["CWE190: IntegerOverflow"]
        CWE215["CWE215: InfoExposure"]
        CWE243["CWE243: ResourcesExposure"]
        CWE252["CWE252: UncheckedReturn"]
        CWE332["CWE332: TimeOfCheck"]
        CWE337["CWE337: PredictableSeed"]
        CWE367["CWE367: TOCTOU"]
        CWE416["CWE416: UseAfterFree"]
        CWE426["CWE426: UntrustedSearch"]
        CWE467["CWE467: TypeSize"]
        CWE476["CWE476: NULLPointer"]
        CWE560["CWE560: UnsuitableCalls"]
        CWE676["CWE676: DangerousFunctions"]
        CWE782["CWE782: ExposedResource"]
        CWE789["CWE789: MemoryAllocation"]
    end
```

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:244-383](), [src/cwe_checker_lib/benches/benchmarks.rs:385-530](), [src/cwe_checker_lib/benches/benchmarks.rs:532-737]()

## Setting Up Benchmarks

Before running benchmarks, you need to download the benchmark input files. These include pre-processed binaries that have been run through Ghidra to extract P-code, which eliminates the need for a Ghidra installation during benchmarking and ensures consistent results.

### Obtaining Benchmark Binaries

The benchmark binaries are not included in the repository and must be downloaded separately:

1. Create the directory for benchmark data if it doesn't exist:
   ```
   mkdir -p src/cwe_checker_lib/benches/_data/
   ```

2. Download the benchmark binaries following the instructions in the benchmarks.rs file comments.

The benchmark inputs include:
- `ls` binary compiled for multiple architectures
- `netfs.ko` kernel module compiled for multiple architectures

These binaries are tested across 12+ different architectures including amd64, arm64, armel, armhf, hppa, m68k, mipsel, mips64el, ppc64el, riscv64, sh4, sparc64, and x86.

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:45-58](), [src/cwe_checker_lib/benches/_data/.gitkeep:1]()

## Running Benchmarks

You can run benchmarks using the Makefile or directly with cargo:

### Using Makefile

```bash
make bench
```

If the benchmark binaries have not been downloaded, you'll receive an error message with instructions for obtaining them.

Sources: [Makefile:30-35]()

### Using Cargo Directly

Run all benchmarks:
```bash
cargo bench --bench "benchmarks"
```

Run a specific benchmark category (e.g., only CFG construction):
```bash
cargo bench --bench "benchmarks" -- cfg_construction
```

Save a baseline for future comparison:
```bash
cargo bench --bench "benchmarks" -- --save-baseline <baseline_name>
```

Compare with a previously saved baseline:
```bash
cargo bench --bench "benchmarks" -- --baseline <baseline_name>
```

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:60-83]()

## Interpreting Results

Criterion generates comprehensive reports including:

1. Command-line summary statistics
2. HTML reports with detailed graphs located in `target/criterion/`

The results show:
- Mean execution time
- Standard deviation
- Throughput metrics based on graph size
- Comparison to baseline (if specified)

### Sample Output Format

When comparing to a baseline, output shows the percentage change in execution time, with negative values indicating performance improvements:

```
checker_x/arch_y
                        time:   [151.74 ms 152.93 ms 154.08 ms]
                        change: [-5.4220% -3.9768% -2.4028%] (p = 0.00 < 0.05)
                        Performance has improved.
```

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:833-868]()

## Performance Testing in Pull Requests

When submitting a pull request that might affect performance, you should:

1. Run benchmarks on the current master branch and save the results:
   ```bash
   git checkout master
   cargo bench --bench "benchmarks" -- --save-baseline master <affected_component>
   ```

2. Run benchmarks on your branch and compare:
   ```bash
   git checkout your_feature_branch
   cargo bench --bench "benchmarks" -- --verbose --baseline master <affected_component>
   ```

3. Include relevant performance changes in your PR description, especially if there are significant improvements or regressions.

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:69-83]()

## Best Practices for Reliable Results

For accurate and reliable benchmark results:

1. **System Setup**:
   - Ensure the system is idle with minimal background processes
   - Set CPU frequency scaling to 'performance'
   - For laptops, connect to power supply
   - Close other applications that may compete for resources

2. **Consistency**:
   - Run benchmarks multiple times and look for consistent results
   - Be wary of large variations in timing (high standard deviations)
   - Compare relative improvements rather than absolute timings

3. **Custom Benchmark Parameters**:
   - The benchmarks use different sample sizes and timing parameters for different components
   - More complex analyses use smaller sample sizes but longer measurement times
   - Some benchmarks are configured to use flat sampling mode for better stability

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:92-97](), [src/cwe_checker_lib/benches/benchmarks.rs:833-867]()

## Adding New Benchmarks

When adding new functionality to cwe_checker, consider adding corresponding benchmarks:

1. For new CWE checkers:
   - Follow the pattern in `bench_checker!` macro
   - Add the checker to the `criterion_group!` list

2. For new analysis components:
   - Create a new benchmark function in the appropriate module
   - Add it to the `criterion_group!` declaration

Sources: [src/cwe_checker_lib/benches/benchmarks.rs:85-87](), [src/cwe_checker_lib/benches/benchmarks.rs:306-336]()

## Continuous Integration

While the GitHub Actions CI workflows handle unit and acceptance tests, benchmarks are typically run manually rather than in CI due to:

1. The need for benchmark binaries that aren't included in the repository
2. Inconsistent performance in cloud CI environments
3. The time-consuming nature of benchmarks

For major performance-impacting changes, benchmarks should be run locally before and after changes.

Sources: [.github/workflows/unit-tests.yml:1-25](), [.github/workflows/acceptance-tests.yml:1-62]()

---

# Page: P-code Extraction

# P-code Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/caller/src/main.rs](src/caller/src/main.rs)
- [src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs](src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs)
- [src/cwe_checker_lib/src/ghidra_pcode/ir_passes/fn_start_blocks.rs](src/cwe_checker_lib/src/ghidra_pcode/ir_passes/fn_start_blocks.rs)
- [src/cwe_checker_lib/src/pipeline/mod.rs](src/cwe_checker_lib/src/pipeline/mod.rs)
- [src/cwe_checker_lib/src/utils/debug.rs](src/cwe_checker_lib/src/utils/debug.rs)
- [src/cwe_checker_lib/src/utils/ghidra.rs](src/cwe_checker_lib/src/utils/ghidra.rs)
- [src/cwe_checker_lib/src/utils/mod.rs](src/cwe_checker_lib/src/utils/mod.rs)
- [src/ghidra/p_code_extractor/PcodeExtractor.java](src/ghidra/p_code_extractor/PcodeExtractor.java)

</details>



This document details the P-code extraction process in the cwe_checker system. P-code (Processor code) is Ghidra's intermediate representation of machine instructions that serves as the foundation for cwe_checker's analysis pipeline. This document explains how the system extracts P-code from binary files using Ghidra and transforms it into cwe_checker's internal intermediate representation (IR).

For information about the subsequent transformation and optimization of this IR, see [IR Optimization](#4).

## Overview of P-code Extraction

P-code extraction is the initial phase in the cwe_checker analysis pipeline. It involves disassembling a binary file using Ghidra, extracting the P-code representation, and converting it to cwe_checker's internal IR format. This extracted P-code provides a processor-independent representation of the program that enables cross-architecture analysis.

```mermaid
flowchart LR
    BinaryFile["Binary File"] --> GhidraExecution["Ghidra Execution"]
    GhidraExecution --> PcodeExtraction["P-code Extraction Plugin"]
    PcodeExtraction --> FIFOPipe["FIFO Pipe (JSON)"]
    FIFOPipe --> PcodeDeserialization["P-code Deserialization"]
    PcodeDeserialization --> IRConversion["Conversion to IR"]
    IRConversion --> IROptimization["IR Optimization"]
    
    subgraph GhidraProcessing ["Ghidra Processing"]
        GhidraExecution
        PcodeExtraction
    end
    
    subgraph cwe_checker ["cwe_checker Processing"]
        PcodeDeserialization
        IRConversion
        IROptimization
    end
```

Sources: [src/cwe_checker_lib/src/utils/ghidra.rs:19-69](), [src/cwe_checker_lib/src/pipeline/mod.rs:18-57]()

## P-code Extraction Components

The P-code extraction process involves several key components that work together to extract and transform the P-code representation.

```mermaid
classDiagram
    class get_project_from_ghidra {
        + Executes Ghidra
        + Reads P-code output
        + Converts to IR Project
    }
    
    class PcodeExtractor {
        + Extracts P-code
        + Collects function data
        + Collects register properties
        + Outputs JSON data
    }
    
    class parse_pcode_project_to_ir_project {
        + Converts PcodeProject to IR
        + Handles base address
        + Sets up memory image
    }
    
    class disassemble_binary {
        + Coordinates extraction
        + Reads binary file
        + Optimizes IR
    }
    
    disassemble_binary --> get_project_from_ghidra : calls
    get_project_from_ghidra --> execute_ghidra : invokes
    execute_ghidra --> PcodeExtractor : uses Ghidra plugin
    get_project_from_ghidra --> parse_pcode_project_to_ir_project : converts P-code
```

Sources: [src/cwe_checker_lib/src/utils/ghidra.rs:19-69](), [src/cwe_checker_lib/src/utils/ghidra.rs:73-109](), [src/cwe_checker_lib/src/pipeline/mod.rs:18-57]()

## Ghidra Integration and Execution

The system integrates with Ghidra through a custom plugin called `PcodeExtractor.java`. This plugin is executed by Ghidra to extract the P-code representation of the binary.

### PcodeExtractor Plugin

The `PcodeExtractor.java` plugin is responsible for:

1. Extracting P-code from all functions in the binary
2. Collecting register properties (names, sizes, etc.)
3. Identifying CPU architecture details
4. Determining stack pointer information
5. Collecting calling convention details
6. Identifying external functions

The plugin outputs a JSON structure containing all this information, which is then read by cwe_checker.

```mermaid
flowchart TB
    subgraph "PcodeExtractor.java Execution"
        direction LR
        Plugin["PcodeExtractor Plugin"] --> Collect["Collect Data"]
        Collect --> Serialize["JSON Serialization"]
        
        subgraph "Data Collection"
            direction TB
            Functions["Extract Function P-code"]
            Registers["Collect Register Properties"]
            Arch["Identify CPU Architecture"]
            Stack["Determine Stack Pointer"]
            CallingConv["Collect Calling Conventions"]
            ExternFuncs["Identify External Functions"]
        end
        
        Collect --- Functions
        Collect --- Registers
        Collect --- Arch
        Collect --- Stack
        Collect --- CallingConv
        Collect --- ExternFuncs
    end
    
    Serialize --> FIFO["Write to FIFO"]
```

Sources: [src/ghidra/p_code_extractor/PcodeExtractor.java:34-308]()

### Ghidra Execution Process

The integration with Ghidra is handled by the `execute_ghidra` function in the `ghidra.rs` module. The process involves:

1. Creating a named pipe (FIFO) for communication
2. Executing Ghidra with the PcodeExtractor plugin in a separate thread
3. Reading the JSON output from the FIFO
4. Parsing the JSON into a `PcodeProject` struct

The command to execute Ghidra is constructed by the `generate_ghidra_call_command` function, which sets up the necessary parameters for Ghidra and the plugin.

| Parameter | Description |
|-----------|-------------|
| `-import` | Imports the binary file into Ghidra |
| `-postScript` | Executes the PcodeExtractor plugin after analysis |
| `-scriptPath` | Path to the plugin directory |
| `-deleteProject` | Deletes the temporary project after extraction |
| `-analysisTimeoutPerFile` | Sets a timeout for analysis (3600 seconds) |

Additional parameters are added for bare metal binaries, including the base address and processor type.

Sources: [src/cwe_checker_lib/src/utils/ghidra.rs:114-167](), [src/cwe_checker_lib/src/utils/ghidra.rs:170-217]()

## P-code to IR Conversion

After the P-code is extracted, it needs to be converted to cwe_checker's internal IR format. This conversion is performed by the `parse_pcode_project_to_ir_project` function.

The conversion process involves:

1. Determining the base address of the binary
2. Converting the `PcodeProject` to a `Project` (IR)
3. Setting up memory addresses and offsets

### Base Address Handling

The system attempts to determine the base address of the binary in several ways:

1. Using the binary file's metadata
2. Using a provided bare metal configuration
3. Falling back to the Ghidra-determined base address

This base address is critical for correctly mapping memory addresses in the analysis.

```mermaid
flowchart TD
    PcodeProject["PcodeProject"] --> BaseAddressDetection["Base Address Detection"]
    
    BaseAddressDetection --> BinaryMetadata["From Binary Metadata"]
    BaseAddressDetection --> BareMetalConfig["From Bare Metal Config"]
    BaseAddressDetection --> GhidraOutput["From Ghidra Output"]
    
    BinaryMetadata --> Conversion["Convert to IR Project"]
    BareMetalConfig --> Conversion
    GhidraOutput --> Conversion
    
    Conversion --> Project["IR Project"]
    Project --> RuntimeMemoryImage["Create Runtime Memory Image"]
    RuntimeMemoryImage --> AdjustAddresses["Adjust Memory Addresses"]
    AdjustAddresses --> FinalProject["Final IR Project"]
```

Sources: [src/cwe_checker_lib/src/utils/ghidra.rs:73-109](), [src/cwe_checker_lib/src/pipeline/mod.rs:42-54]()

## Debug Options for P-code Extraction

The system provides several debugging options for the P-code extraction process, defined in the `debug.rs` module. These options allow developers to:

1. Output the raw P-code JSON from Ghidra
2. Output the parsed P-code structures
3. Skip Ghidra execution by reading from a saved P-code file
4. Debug various stages of the IR generation process

### Debug Stages

The debug system defines several stages that can be targeted for debugging:

| Stage | Description |
|-------|-------------|
| `PcodeForm::Raw` | The raw JSON output from Ghidra |
| `PcodeForm::Parsed` | The parsed P-code structures |
| `IrForm::Early` | The initial IR representation |
| `IrForm::Optimized` | The final optimized IR |

These stages can be selected using the `--debug` command-line option.

### Using Saved P-code

For faster debugging, the system allows using previously extracted P-code instead of running Ghidra again. This is done using the `--pcode-raw` command-line option, which specifies a file containing the raw P-code output.

```mermaid
flowchart LR
    CLI["CLI Arguments"] --> CheckPcodeRaw["Check for --pcode-raw"]
    
    CheckPcodeRaw -- "Set" --> ReadSavedPcode["Read Saved P-code File"]
    CheckPcodeRaw -- "Not Set" --> RunGhidra["Run Ghidra Extraction"]
    
    ReadSavedPcode --> ParsePcode["Parse P-code to Project"]
    RunGhidra --> ParsePcode
    
    subgraph "Debug Outputs"
        PrintRawPcode["Print Raw P-code"]
        PrintParsedPcode["Print Parsed P-code"]
        PrintEarlyIR["Print Early IR"]
        PrintOptimizedIR["Print Optimized IR"]
    end
    
    ParsePcode --> CheckDebugStage["Check Debug Stage"]
    CheckDebugStage --> Debug
    
    Debug -- "PcodeForm::Raw" --> PrintRawPcode
    Debug -- "PcodeForm::Parsed" --> PrintParsedPcode
    Debug -- "IrForm::Early" --> PrintEarlyIR
    Debug -- "IrForm::Optimized" --> PrintOptimizedIR
```

Sources: [src/caller/src/main.rs:27-173](), [src/cwe_checker_lib/src/utils/debug.rs:1-247]()

## Command-line Interface for P-code Extraction

The P-code extraction process can be controlled through several command-line options provided by the cwe_checker tool:

| Option | Description |
|--------|-------------|
| `--pcode-raw <FILE>` | Read the saved output of the Pcode Extractor plugin from a file |
| `--debug <MODE>` | Output for debugging purposes (includes several P-code related modes) |
| `--bare-metal-config <FILE>` | Path to a configuration file for analysis of bare metal binaries |

These options are particularly useful for debugging the P-code extraction process and for handling special binary types like bare metal binaries.

Sources: [src/caller/src/main.rs:115-178]()

## Integration with the Analysis Pipeline

The P-code extraction is the first step in the cwe_checker analysis pipeline. After the P-code is extracted and converted to IR, the IR undergoes optimization and is then used for various analyses.

The function `disassemble_binary` in the `pipeline` module orchestrates this process:

1. Reads the binary file
2. Gets the P-code via Ghidra
3. Optimizes the resulting IR
4. Creates a runtime memory image representation
5. Returns the binary and IR project for further analysis

This function is called by the main function of the cwe_checker tool, which then proceeds with the actual security analysis.

Sources: [src/cwe_checker_lib/src/pipeline/mod.rs:18-57](), [src/caller/src/main.rs:226-249]()

## Conclusion

The P-code extraction process is a critical component of the cwe_checker system, providing the foundation for all subsequent analyses. It leverages Ghidra's powerful disassembly capabilities to generate an abstract representation of the program that is independent of the processor architecture.

By extracting P-code and converting it to cwe_checker's internal IR, the system can perform sophisticated security analyses across a wide range of binary formats and architectures.