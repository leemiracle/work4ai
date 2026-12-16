<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/cwe_checker · page 1 Overview · fetched 2026-11-16 -->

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

