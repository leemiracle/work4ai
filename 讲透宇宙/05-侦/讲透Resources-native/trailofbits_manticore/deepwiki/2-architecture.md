<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/manticore · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.txt](docs/requirements.txt)
- [manticore/__main__.py](manticore/__main__.py)
- [manticore/core/state.py](manticore/core/state.py)
- [manticore/core/workspace.py](manticore/core/workspace.py)
- [manticore/utils/helpers.py](manticore/utils/helpers.py)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of Manticore's architecture, explaining the key components and how they interact. Manticore is a symbolic execution framework designed for analyzing smart contracts and binaries by exploring program states symbolically.

For practical usage instructions, see [Using Manticore](#4). For platform-specific implementation details, see [Execution Platforms](#3).

## High-Level Architecture

Manticore follows a modular design that separates the core symbolic execution engine from platform-specific implementations. The architecture consists of several major components:

```mermaid
graph TD
    subgraph "Core Framework"
        CLI["CLI Entry Point"] --> ManticoreBase["ManticoreBase"]
        ManticoreBase --> StateManagement["State Management"]
        ManticoreBase --> WorkspaceManagement["Workspace Management"]
        ManticoreBase --> PluginSystem["Plugin System"]
        StateManagement --> ConstraintSet["Constraint Sets"]
        ConstraintSet <--> SMTSolver["SMT Solvers"]
    end
    
    subgraph "Execution Platforms"
        ManticoreBase --> ManticoreEVM["ManticoreEVM"]
        ManticoreBase --> ManticoreNative["ManticoreNative"]
        ManticoreBase --> ManticoreWASM["ManticoreWASM"]
        
        ManticoreEVM --> EVMPlatform["EVM Platform"]
        ManticoreNative --> LinuxPlatform["Linux Platform"]
        ManticoreNative --> DecreePlatform["Decree Platform"]
        ManticoreWASM --> WASMPlatform["WASM Platform"]
    end
    
    subgraph "Analysis Tools"
        ManticoreEVM --- Detectors["Vulnerability Detectors"]
        ManticoreEVM --- Verifier["Property Verifier"]
        ManticoreNative --- Hooks["Binary Hooks"]
    end
```

Sources: [manticore/__main__.py:28-48](), [README.md:24-39]()

### Key Components

1. **Core Framework**: The foundation of Manticore, including state management, workspace handling, constraint solving, and the plugin system.
2. **Execution Platforms**: Platform-specific implementations for different execution environments:
   - EVM for Ethereum smart contracts
   - Native for Linux/Decree binaries
   - WASM for WebAssembly
3. **Analysis Tools**: Built-in and extensible tools for detecting vulnerabilities, verifying properties, and instrumenting execution.

## Core Components

The core of Manticore consists of several key components that work together to perform symbolic execution.

### State Management

States in Manticore represent snapshots of program execution. Each state contains:

```mermaid
classDiagram
    class StateBase {
        +constraints: ConstraintSet
        +platform: Platform
        +input_symbols: list
        +context: dict
        +execute()
        +constrain()
        +fork()
        +new_symbolic_value()
        +new_symbolic_buffer()
        +solve_one()
        +can_be_true()
    }
    
    class Platform {
        +execute()
        +constraints: ConstraintSet
    }
    
    class ConstraintSet {
        +add()
        +can_be_true()
        +get_value()
    }
    
    StateBase --> Platform: contains
    StateBase --> ConstraintSet: references
```

Sources: [manticore/core/state.py:188-637]()

The `StateBase` class represents program state during symbolic execution:
- It maintains a constraint set tracking path conditions
- It references a platform-specific execution environment
- It tracks symbolic input variables
- It provides methods to fork execution paths, add constraints, and solve for concrete values

When execution encounters a symbolic branch condition, Manticore may fork the state to explore both paths:

```mermaid
flowchart TD
    Initial["Initial State"] --> SymExec["Symbolic Execution"]
    SymExec --> |"if(x > 5)"| Fork["Fork State"]
    Fork --> |"x > 5"| Path1["Path 1"]
    Fork --> |"x ≤ 5"| Path2["Path 2"]
    Path1 --> Continue1["Continue Execution"]
    Path2 --> Continue2["Continue Execution"]
```

Sources: [manticore/core/state.py:109-121]()

### State Classification

Manticore classifies states into different categories during execution:

- **Ready States**: States waiting to be executed
- **Busy States**: States currently being executed
- **Terminated States**: States that have completed execution
- **Killed States**: States that were forcibly terminated

State transitions between these categories happen during execution based on the execution results and user-defined termination criteria.

### Workspace Management

Manticore uses a workspace system to store execution artifacts, state snapshots, and test cases:

```mermaid
classDiagram
    class Store {
        +save_value()
        +load_value()
        +save_stream()
        +load_stream()
        +save_state()
        +load_state()
    }
    
    class FilesystemStore {
        +store_type: "fs"
    }
    
    class MemoryStore {
        +store_type: "mem"
    }
    
    class RedisStore {
        +store_type: "redis"
    }
    
    class Workspace {
        +save_state()
        +load_state()
        +rm_state()
    }
    
    class ManticoreOutput {
        +testcase()
        +save_testcase()
    }
    
    Store <|-- FilesystemStore
    Store <|-- MemoryStore
    Store <|-- RedisStore
    Workspace --> Store: uses
    ManticoreOutput --> Store: uses
```

Sources: [manticore/core/workspace.py:70-203](), [manticore/core/workspace.py:416-501](), [manticore/core/workspace.py:503-665]()

The workspace system supports multiple storage backends:
- `FilesystemStore`: Stores data on disk (default)
- `MemoryStore`: Keeps data in memory (for testing)
- `RedisStore`: Uses Redis for distributed storage

Test cases are generated when states terminate, capturing the inputs that led to that particular execution path along with other execution artifacts.

### SMT Solver Integration

Manticore relies on SMT (Satisfiability Modulo Theories) solvers to reason about symbolic values and path conditions:

```mermaid
graph TD
    subgraph "Symbolic Execution"
        State["State"] --> Constraints["Constraint Set"]
        SymbolicVariable["Symbolic Variable"] --> Expression["Symbolic Expression"]
        Expression --> Constraints
    end
    
    subgraph "Solver System"
        Constraints --> Simplification["Expression Simplification"]
        Simplification --> SMTLibTranslation["SMTLib Translation"]
        SMTLibTranslation --> SolverInterface["Solver Interface"]
        
        SolverInterface --> Z3["Z3 Solver"]
        SolverInterface --> Yices["Yices Solver"]
        SolverInterface --> CVC4["CVC4 Solver"]
        SolverInterface --> Boolector["Boolector Solver"]
    end
    
    SolverInterface --> Solution["Concrete Solution"]
    Solution --> TestCase["Test Case"]
```

Sources: [manticore/core/state.py:123-186](), [README.md:240-256]()

Manticore supports multiple solvers:
- Yices (default, faster)
- Z3 (widely used)
- CVC4, Boolector (alternatives)

The solver component:
- Determines if path conditions are satisfiable
- Finds concrete values for symbolic variables
- Generates test cases based on solver solutions
- Identifies when execution paths are infeasible

## Execution Platforms

Manticore supports multiple execution platforms, each specialized for a specific target:

### ManticoreEVM (Ethereum)

The Ethereum platform provides symbolic execution for EVM (Ethereum Virtual Machine) bytecode:

```mermaid
graph TD
    subgraph "ManticoreEVM"
        EVMCore["EVM Core"] --> EVMState["EVM State"]
        EVMCore --> WorldState["World State"]
        EVMCore --> Accounts["Contract & EOA Accounts"]
        
        WorldState --> Storage["Contract Storage"]
        WorldState --> Balances["Account Balances"]
        
        Execution["Execution Engine"] --> Instructions["EVM Instructions"]
        Execution --> ABI["ABI Decoder/Encoder"]
        
        Analysis["Analysis Tools"] --> Detectors["Vulnerability Detectors"]
        Analysis --> PropertyChecker["Property Verification"]
    end
```

Sources: [README.md:88-116]()

Key features:
- EVM bytecode execution
- Symbolic transaction generation
- Smart contract vulnerability detection
- Property verification

### ManticoreNative (Binaries)

The Native platform supports analysis of Linux and other binary formats:

```mermaid
graph TD
    subgraph "ManticoreNative"
        BinaryCore["Binary Core"] --> BinaryState["Native State"]
        BinaryCore --> Memory["Memory Management"]
        BinaryCore --> CPU["CPU Emulation"]
        
        CPU --> X86["x86/x86_64"]
        CPU --> ARM["ARM/AArch64"]
        
        OS["OS Emulation"] --> Linux["Linux Platform"]
        OS --> Decree["Decree Platform"]
        
        Linux --> Syscalls["System Call Modeling"]
        Linux --> FileSystem["File System Emulation"]
        Linux --> Sockets["Socket Emulation"]
        
        Analysis["Analysis Tools"] --> Hooks["Execution Hooks"]
        Analysis --> MemoryModels["Memory Models"]
    end
```

Sources: [README.md:119-129](), [manticore/__main__.py:44-48]()

Key features:
- Multiple CPU architecture support (x86, x86_64, ARM, AArch64)
- System call emulation
- Symbolic file and network I/O
- Memory safety analysis

### ManticoreWASM (WebAssembly)

The WASM platform enables analysis of WebAssembly modules:

```mermaid
graph TD
    subgraph "ManticoreWASM"
        WASMCore["WASM Core"] --> ModuleInstance["Module Instance"]
        WASMCore --> MemoryInstance["Memory Instance"]
        WASMCore --> Functions["Function Instance"]
        
        Execution["Execution Engine"] --> Instructions["WASM Instructions"]
        Execution --> StackMachine["Stack Machine"]
        
        Analysis["Analysis Tools"] --> FunctionAnalysis["Function Analysis"]
        Analysis --> InputGeneration["Input Generation"]
    end
```

Sources: [README.md:197-226]()

Key features:
- WebAssembly module analysis
- Function-level symbolic execution
- Symbolic input generation for WASM functions

## Execution Model

The execution model in Manticore revolves around state management and exploration:

```mermaid
flowchart TD
    Start["Start Execution"] --> InitialState["Create Initial State"]
    InitialState --> ReadyStates["Ready States"]
    
    ReadyStates --> |"Select State"| Execute["Execute State"]
    Execute --> |"Fork on Symbolic Branch"| Fork["Fork State"]
    Fork --> ReadyStates
    
    Execute --> |"Constraint Violated"| Terminate["Terminate State"]
    Execute --> |"Normal Return"| Terminate
    Execute --> |"Continue"| ReadyStates
    
    Terminate --> TestCase["Generate Test Case"]
    
    subgraph "State Selection Policies"
        Random["Random"]
        Depth["Depth-first"]
        Coverage["Coverage-oriented"]
    end
    
    ReadyStates --- StateSelection["State Selection Policy"]
    StateSelection --- Random
    StateSelection --- Depth
    StateSelection --- Coverage
```

Sources: [manticore/__main__.py:78-86]()

The execution process:
1. Create an initial state with the target program
2. Select a state from the ready list using a policy (random, depth-first, etc.)
3. Execute the state until it forks, terminates, or reaches an execution limit
4. When states terminate, generate test cases capturing the execution path
5. Continue until all states are explored or resources are exhausted

## Plugin System

Manticore is extensible through a plugin system that allows for custom analysis and instrumentation:

```mermaid
graph LR
    subgraph "Plugin System"
        Plugin["Plugin Base"]
        Plugin --> InstrumentationPlugin["Instrumentation Plugin"]
        Plugin --> DetectorPlugin["Vulnerability Detector"]
        Plugin --> AnalysisPlugin["Analysis Plugin"]
    end
    
    subgraph "Event System"
        Events["Event System"]
        Events --> ExecutionEvent["Execution Events"]
        Events --> StateEvent["State Events"]
        Events --> SolverEvent["Solver Events"]
    end
    
    Plugin --- Events
```

Sources: [manticore/__main__.py:96-101]()

Plugins can:
- Subscribe to events during execution
- Instrument specific instructions or addresses
- Analyze program state
- Inject custom logic into the execution process

For Ethereum analysis, built-in detector plugins check for common vulnerabilities like reentrancy, integer overflow, and uninitialized memory.

## Conclusion

Manticore's architecture is designed for flexibility and extensibility. The separation between core symbolic execution logic and platform-specific implementations allows for supporting different execution environments while sharing common infrastructure for constraint solving, state management, and workspace handling.

This modular design enables researchers and security analysts to leverage symbolic execution for different targets, from Ethereum smart contracts to native binaries and WebAssembly modules, all within a unified framework.

Sources: [README.md:1-293](), [manticore/__main__.py:1-267](), [manticore/core/state.py:1-637](), [manticore/core/workspace.py:1-665]()

---

