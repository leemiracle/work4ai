<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/cwe_checker · page 3 CWE Checkers · fetched 2026-11-16 -->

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

