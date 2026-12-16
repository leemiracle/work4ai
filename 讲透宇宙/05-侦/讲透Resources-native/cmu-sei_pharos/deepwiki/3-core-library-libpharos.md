<!-- source: DeepWiki mcp.deepwiki.com · repo cmu-sei/pharos · page 3 Core Library (libpharos) · fetched 2026-11-16 -->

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

