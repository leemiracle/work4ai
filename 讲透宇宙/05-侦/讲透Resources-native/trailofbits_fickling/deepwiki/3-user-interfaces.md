<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/fickling · page 3 User Interfaces · fetched 2026-11-16 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fickling/__init__.py](fickling/__init__.py)
- [fickling/cli.py](fickling/cli.py)

</details>



This document provides an overview of the different ways users can interact with fickling's pickle security analysis and manipulation capabilities. Fickling offers multiple interfaces designed for different use cases: a Python API for programmatic integration, a command-line interface for shell scripting and interactive use, and specialized tracing capabilities for detailed execution analysis.

For detailed API reference documentation, see [Python API](#3.1). For comprehensive CLI command documentation, see [Command Line Interface](#3.2). For information about the underlying security analysis system these interfaces expose, see [Security Analysis System](#2.2).

## Interface Architecture Overview

Fickling's user interfaces are organized in a layered architecture where higher-level interfaces build upon lower-level core functionality. The interfaces share common underlying systems while providing different access patterns for different user needs.

**Interface Architecture and Dependencies**
```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["__main__.py<br/>Python -m fickling"]
        DIRECT["Direct Python Import<br/>import fickling"]
    end
    
    subgraph "User Interface Layer"  
        CLI["cli.main()<br/>Command Line Interface"]
        PYTHON_API["__init__.py<br/>Python API"]
    end
    
    subgraph "Core Interface Functions"
        LOAD["loader.load()<br/>Safe Loading"]
        CHECK_SAFETY["context.check_safety()<br/>Safety Checking"]
        HOOKS["hook.always_check_safety()<br/>Runtime Protection"]
        ANALYSIS["analysis.is_likely_safe()<br/>Static Analysis"]
    end
    
    subgraph "Core Engine"
        FICKLE_CORE["fickle.StackedPickle<br/>fickle.Interpreter<br/>fickle.Pickled"]
        SECURITY_CORE["analysis.check_safety()<br/>analysis.Severity"]
        TRACE_CORE["tracing.Trace"]
    end
    
    MAIN --> CLI
    DIRECT --> PYTHON_API
    
    CLI --> FICKLE_CORE
    CLI --> SECURITY_CORE  
    CLI --> TRACE_CORE
    
    PYTHON_API --> LOAD
    PYTHON_API --> CHECK_SAFETY
    PYTHON_API --> HOOKS
    PYTHON_API --> ANALYSIS
    
    LOAD --> FICKLE_CORE
    CHECK_SAFETY --> SECURITY_CORE
    HOOKS --> FICKLE_CORE
    ANALYSIS --> SECURITY_CORE
    
    CLI --> LOAD
    CLI --> CHECK_SAFETY
```

Sources: [fickling/__init__.py:1-11](), [fickling/cli.py:1-198]()

## Entry Point System

Fickling provides multiple entry points to accommodate different usage patterns and integration scenarios. The entry point system is designed to provide consistent access to core functionality regardless of how users invoke the library.

**Entry Point Flow and Module Access**
```mermaid
graph LR
    subgraph "Command Line Entry"
        CMD_PYTHON["python -m fickling"]
        CMD_DIRECT["fickling (if installed)"]
    end
    
    subgraph "Python Import Entry"  
        IMPORT_DIRECT["import fickling"]
        IMPORT_FROM["from fickling import load"]
    end
    
    subgraph "Entry Point Processing"
        MAIN_MODULE["__main__.py"]
        INIT_MODULE["__init__.py"]
    end
    
    subgraph "Interface Dispatch"
        CLI_MAIN["cli.main()"]
        API_FUNCTIONS["load(), check_safety()"]
    end
    
    subgraph "Argument Processing"
        ARGV["sys.argv parsing"]
        ARGPARSER["ArgumentParser"]
    end
    
    CMD_PYTHON --> MAIN_MODULE
    CMD_DIRECT --> MAIN_MODULE
    IMPORT_DIRECT --> INIT_MODULE
    IMPORT_FROM --> INIT_MODULE
    
    MAIN_MODULE --> CLI_MAIN
    INIT_MODULE --> API_FUNCTIONS
    
    CLI_MAIN --> ARGV
    ARGV --> ARGPARSER
```

The entry point system handles version information, argument parsing, and routing to appropriate interface implementations. The [fickling/cli.py:96-101]() section demonstrates version handling that works both for interactive terminal use and programmatic access.

Sources: [fickling/cli.py:13-101]()

## Interface Comparison and Use Cases

Each interface is optimized for different usage patterns and provides access to different subsets of fickling's functionality. Understanding when to use each interface helps users choose the most appropriate access method for their needs.

| Interface | Primary Use Case | Key Features | Access Pattern |
|-----------|------------------|--------------|----------------|
| **Python API** | Programmatic integration | `load()`, `check_safety()`, context managers | Import-based, exception handling |
| **Command Line** | Shell scripting, interactive analysis | File I/O, safety checking, code injection | Argument-based, exit codes |
| **Tracing Interface** | Debugging, research, detailed analysis | Execution flow visualization | CLI flag or programmatic |

**Command Line Interface Operations**
```mermaid
graph TD
    subgraph "CLI Command Categories"
        ANALYSIS_CMDS["Analysis Commands<br/>--check-safety<br/>--json-output<br/>--print-results"]
        MANIPULATION_CMDS["Manipulation Commands<br/>--inject<br/>--create<br/>--inject-target"]
        DEBUG_CMDS["Debug Commands<br/>--trace<br/>--version"]
        IO_CMDS["I/O Options<br/>PICKLE_FILE<br/>STDIN/STDOUT"]
    end
    
    subgraph "CLI Processing Flow"
        ARGPARSE["ArgumentParser.parse_args()"]
        VALIDATION["Argument Validation"]
        DISPATCH["Command Dispatch"]
    end
    
    subgraph "Core Function Mapping"
        SAFETY_CHECK["check_safety() -> Severity"]
        CODE_INJECT["insert_python_eval()"]
        TRACE_RUN["Trace(interpreter).run()"]
        PICKLE_LOAD["StackedPickle.load()"]
    end
    
    ANALYSIS_CMDS --> ARGPARSE
    MANIPULATION_CMDS --> ARGPARSE  
    DEBUG_CMDS --> ARGPARSE
    IO_CMDS --> ARGPARSE
    
    ARGPARSE --> VALIDATION
    VALIDATION --> DISPATCH
    
    DISPATCH --> SAFETY_CHECK
    DISPATCH --> CODE_INJECT
    DISPATCH --> TRACE_RUN
    DISPATCH --> PICKLE_LOAD
```

The CLI interface supports both interactive use and automated scripting through consistent exit codes and structured output formats. The [fickling/cli.py:145-163]() section shows how safety checking results are communicated through both return codes and optional JSON output.

Sources: [fickling/cli.py:17-94](), [fickling/cli.py:145-174]()

## Interface Integration Points

The user interfaces share common integration points with fickling's core systems, ensuring consistent behavior and functionality across different access methods. These integration points handle error propagation, result formatting, and resource management.

**Shared Integration Architecture**
```mermaid
graph TB
    subgraph "Interface Layer Integration"
        CLI_ERROR["CLI Exception Handling"]
        API_ERROR["Python API Exceptions"]
        SHARED_EXCEPTIONS["fickle.PickleDecodeError<br/>analysis.UnsafeFileError"]
    end
    
    subgraph "Common Result Processing"
        SEVERITY_HANDLING["Severity.LIKELY_SAFE<br/>Severity.SUSPICIOUS<br/>Severity.LIKELY_UNSAFE"]
        JSON_OUTPUT["JSON Safety Results"]
        AST_OUTPUT["AST Code Generation"]
    end
    
    subgraph "Resource Management"
        FILE_HANDLING["File I/O Management"]
        STDIN_STDOUT["STDIN/STDOUT Handling"]
        BUFFER_MGMT["Binary Buffer Management"]
    end
    
    CLI_ERROR --> SHARED_EXCEPTIONS
    API_ERROR --> SHARED_EXCEPTIONS
    
    CLI_ERROR --> SEVERITY_HANDLING
    API_ERROR --> SEVERITY_HANDLING
    
    SEVERITY_HANDLING --> JSON_OUTPUT
    SEVERITY_HANDLING --> AST_OUTPUT
    
    CLI_ERROR --> FILE_HANDLING
    FILE_HANDLING --> STDIN_STDOUT
    STDIN_STDOUT --> BUFFER_MGMT
```

The interfaces implement consistent error handling patterns, as demonstrated in [fickling/cli.py:113-117]() where `PickleDecodeError` exceptions are caught and converted to appropriate exit codes for command-line use.

Sources: [fickling/cli.py:104-117](), [fickling/__init__.py:1-11]()

---

