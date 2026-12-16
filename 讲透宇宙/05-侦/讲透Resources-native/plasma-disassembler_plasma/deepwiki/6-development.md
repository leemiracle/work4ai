<!-- source: DeepWiki mcp.deepwiki.com · repo plasma-disassembler/plasma · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)

</details>



This page covers the development environment setup and workflow for PLASMA contributors. It provides an overview of the build system, testing framework, and development tools used to maintain and extend PLASMA's capabilities.

For detailed information about the build system and testing procedures, see [Build and Test System](#6.1). For project configuration and version control setup, see [Project Configuration](#6.2).

## Development Workflow Overview

PLASMA uses a test-driven development approach where C test programs are compiled, analyzed by PLASMA, and their output is validated against expected results. The development workflow integrates compilation, disassembly, and verification steps.

### Development Process Flow

```mermaid
graph TD
    DEV_START["Developer Creates/Modifies Code"]
    WRITE_TESTS["Write C Test Programs"]
    COMPILE["Compile Test Binaries"]
    RUN_PLASMA["Run PLASMA Analysis"]
    GENERATE_REV["Generate .rev Output Files"]
    VALIDATE["Validate Against Expected Output"]
    ANALYZER_TESTS["Run Analyzer Tests"]
    PYTHON_TESTS["Run Python Test Suite"]
    
    DEV_START --> WRITE_TESTS
    WRITE_TESTS --> COMPILE
    COMPILE --> RUN_PLASMA
    RUN_PLASMA --> GENERATE_REV
    GENERATE_REV --> VALIDATE
    VALIDATE --> ANALYZER_TESTS
    ANALYZER_TESTS --> PYTHON_TESTS
    
    VALIDATE -->|"Differences Found"| WRITE_TESTS
    PYTHON_TESTS -->|"Tests Pass"| DEV_COMPLETE["Development Complete"]
    PYTHON_TESTS -->|"Tests Fail"| DEV_START
```

Sources: [Makefile:24-26](), [Makefile:36-39]()

## Test System Architecture

The testing framework consists of multiple components that work together to validate PLASMA's analysis capabilities across different architectures and code patterns.

### Test Framework Components

```mermaid
graph TB
    subgraph "Test Orchestration"
        MAKEFILE["Makefile<br/>Build Coordination"]
        TEST_PLASMA["test_plasma.py<br/>Main Test Runner"]
        ANALYZER_RUNNER["tests/analyzer/run.sh<br/>Analyzer Test Suite"]
    end
    
    subgraph "Test Sources"
        C_TESTS["C Test Programs<br/>tests/*.c"]
        TEST_CONFIGS["Test Configuration<br/>FLAGS, SYMBOLS, OPTIONS"]
    end
    
    subgraph "Compilation"
        GCC_COMPILE["gcc Compilation<br/>with Specific Flags"]
        BIN_OUTPUT["Binary Output<br/>tests/*.bin"]
    end
    
    subgraph "Analysis Validation"
        PLASMA_ANALYSIS["PLASMA Analysis<br/>Disassembly & Decompilation"]
        REV_OUTPUT["Reverse Output<br/>tests/*.rev"]
        DIFF_CHECKER["tests/diff.sh<br/>Output Validation"]
    end
    
    MAKEFILE --> TEST_PLASMA
    MAKEFILE --> ANALYZER_RUNNER
    MAKEFILE --> C_TESTS
    MAKEFILE --> TEST_CONFIGS
    
    C_TESTS --> GCC_COMPILE
    TEST_CONFIGS --> GCC_COMPILE
    GCC_COMPILE --> BIN_OUTPUT
    
    BIN_OUTPUT --> PLASMA_ANALYSIS
    TEST_CONFIGS --> PLASMA_ANALYSIS
    PLASMA_ANALYSIS --> REV_OUTPUT
    REV_OUTPUT --> DIFF_CHECKER
    
    TEST_PLASMA --> PLASMA_ANALYSIS
    ANALYZER_RUNNER --> PLASMA_ANALYSIS
```

Sources: [Makefile:1-4](), [Makefile:7-11](), [Makefile:13-16](), [Makefile:24-26]()

## Test Configuration System

The Makefile defines specific compilation flags, symbols, and options for different test cases to ensure comprehensive coverage of PLASMA's analysis capabilities.

### Test Case Configuration

| Test File | Compilation Flags | Purpose |
|-----------|------------------|---------|
| `tests/server.c` | `-lpthread` | Multithreaded network server analysis |
| `tests/canary_plt.c` | `-fstack-protector` | Stack protection mechanism testing |
| `tests/strlen.c` | `-Os` | Size-optimized code analysis |
| `tests/andor5.c` | `-O3` | Heavily optimized code patterns |
| `tests/andor6.c` | `-O3` | Advanced optimization analysis |

Sources: [Makefile:7-11]()

### Symbol and Option Specifications

The test system defines specific symbols and analysis options for specialized test cases:

```mermaid
graph LR
    subgraph "Symbol Definitions"
        SERVER_SYMS["tests/server.rev<br/>main, connection_handler"]
        PENDU_SYMS["tests/pendu.rev<br/>_main, ___main, __imp___cexit"]
        SHELL_SYMS["tests/shellcode.rev<br/>0x0"]
        ENTRY_SYMS["tests/entryloop1.rev<br/>0x4041b0"]
    end
    
    subgraph "Analysis Options"
        SHELL_OPTS["tests/shellcode.rev<br/>--raw x86"]
        ENTRY_OPTS["tests/entryloop1.rev<br/>--raw x64 --rawbase 0x4041b0"]
    end
    
    subgraph "Test Types"
        STANDARD["Standard ELF/PE Analysis"]
        RAW_BINARY["Raw Binary Analysis"]
        SPECIFIC_ENTRY["Specific Entry Point Analysis"]
    end
    
    SERVER_SYMS --> STANDARD
    PENDU_SYMS --> STANDARD
    SHELL_SYMS --> RAW_BINARY
    ENTRY_SYMS --> SPECIFIC_ENTRY
    
    SHELL_OPTS --> RAW_BINARY
    ENTRY_OPTS --> SPECIFIC_ENTRY
```

Sources: [Makefile:13-19]()

## Development Commands

The build system provides several key commands for development and testing workflows.

### Primary Development Targets

| Command | Function | Description |
|---------|----------|-------------|
| `make` or `make all` | Run complete test suite | Executes both Python tests and analyzer tests |
| `make check` | Run validation tests | Primary testing command for development |
| `make compile` | Compile test binaries | Builds all test programs with appropriate flags |
| `make clean` | Clean temporary files | Removes temporary files from testing |

### Test Execution Flow

```mermaid
graph TD
    MAKE_CHECK["make check"]
    PYTHON_TESTS["python3 test_plasma.py<br/>Main Test Suite"]
    ANALYZER_TESTS["cd tests/analyzer && ./run.sh<br/>Analyzer Validation"]
    
    MAKE_CHECK --> PYTHON_TESTS
    PYTHON_TESTS --> ANALYZER_TESTS
    
    subgraph "Test Validation Process"
        DIFF_SH["tests/diff.sh<br/>Output Comparison"]
        REV_FILES["*.rev File Validation"]
        SYMBOL_CHECK["Symbol Analysis Verification"]
        OPTION_CHECK["Command Option Testing"]
    end
    
    ANALYZER_TESTS --> DIFF_SH
    DIFF_SH --> REV_FILES
    DIFF_SH --> SYMBOL_CHECK
    DIFF_SH --> OPTION_CHECK
```

Sources: [Makefile:21-26](), [Makefile:38-39]()

## Legacy Test System

The Makefile includes support for an older testing approach (`oldcheck` target) that maintains backward compatibility with existing test infrastructure.

### Legacy Workflow

The `oldcheck` target uses a pattern-based approach where `.rev` files are regenerated and compared against expected outputs. This system supports verbose mode for detailed diff output during debugging.

Key characteristics of the legacy system:
- Uses `FORCE` target to ensure tests always run
- Supports variable symbol sets per test file
- Includes verbose mode (`V=1`) for detailed output
- Requires manual `.rev` file creation with `-nc -ns` options

Sources: [Makefile:33-39]()

---

