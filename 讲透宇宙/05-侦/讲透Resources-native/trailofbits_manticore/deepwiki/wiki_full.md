# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.txt](docs/requirements.txt)
- [setup.py](setup.py)

</details>



Manticore is a symbolic execution tool for the analysis of smart contracts and binaries. It provides a powerful framework for automatically exploring program states, generating test cases, finding vulnerabilities, and verifying specific program properties through symbolic execution techniques.

## What is Manticore?

Manticore is an advanced symbolic execution framework that enables users to analyze three primary types of targets:

1. Ethereum smart contracts (EVM bytecode)
2. Linux ELF binaries (supporting x86, x86_64, aarch64, and ARMv7 architectures)
3. WebAssembly (WASM) modules

Through symbolic execution, Manticore can explore possible execution paths of a program by treating inputs as symbolic values (variables that can take any value) rather than concrete values. This approach allows Manticore to reason about multiple execution paths simultaneously and provide guarantees about program behavior under various conditions.

Sources: [README.md:24-39]()

## Core Capabilities

```mermaid
flowchart TD
    subgraph "Manticore Core Features"
        direction LR
        ProgramExploration["Program Exploration"] --> InputGeneration["Input Generation"]
        InputGeneration --> ErrorDiscovery["Error Discovery"]
        ErrorDiscovery --> Instrumentation["Instrumentation"]
        Instrumentation --> API["Programmatic Interface"]
    end

    subgraph "Target Platforms"
        direction TB
        Ethereum["Ethereum Smart Contracts"]
        ELF["Linux ELF Binaries"]
        WASM["WebAssembly Modules"]
    end

    Manticore[("Manticore")] --> "Manticore Core Features"
    "Manticore Core Features" --> "Target Platforms"
```

Manticore provides five key capabilities:

1. **Program Exploration**: Manticore executes programs with symbolic inputs to explore all possible states a program can reach.

2. **Input Generation**: It automatically produces concrete inputs that result in specific program states, which is useful for test case generation.

3. **Error Discovery**: Manticore can detect crashes, vulnerabilities, and other failure cases in binaries and smart contracts.

4. **Instrumentation**: The framework provides fine-grained control of state exploration through event callbacks and instruction hooks.

5. **Programmatic Interface**: Manticore exposes its analysis engine via a Python API for building custom analysis tools.

Sources: [README.md:26-32](), [setup.py:61-62]()

## High-Level Architecture

```mermaid
graph TD
    subgraph "Core Framework"
        ManticoreBase["ManticoreBase"] --> StateManagement["State Management"]
        ManticoreBase --> WorkspaceManagement["Workspace Management"]
        ManticoreBase --> PluginSystem["Plugin System"]
        StateManagement --> ConstraintSolving["Constraint Solving"]
        ConstraintSolving --- SMTSolvers["SMT Solvers (Z3, Yices, CVC4, Boolector)"]
    end
    
    subgraph "Execution Platforms"
        ManticoreBase --> ManticoreEVM["ManticoreEVM"]
        ManticoreBase --> ManticoreNative["Manticore Native"]
        ManticoreBase --> ManticoreWASM["ManticoreWASM"]
        
        ManticoreEVM --> EVMPlatform["EVM Platform"]
        ManticoreNative --> LinuxPlatform["Linux Platform"]
        ManticoreNative --> DecreePlatform["Decree Platform"]
        ManticoreWASM --> WASMPlatform["WASM Platform"]
    end
    
    subgraph "Analysis Tools"
        ManticoreEVM --> Detectors["EVM Vulnerability Detectors"]
        ManticoreEVM --> PropertyVerifier["Property Verifier"]
        ManticoreNative --> BinaryHooks["Binary Hooks"]
    end
    
    subgraph "Interfaces"
        CLI["Command Line Interface"] --> ManticoreBase
        PythonAPI["Python API"] --> ManticoreBase
        gRPCServer["gRPC Server"] --- ManticoreBase
    end
```

Manticore's architecture consists of four main components:

1. **Core Framework**: Provides the foundational components including state management, workspace management for storing analysis results, a plugin system for extensions, and constraint solving capabilities using SMT solvers.

2. **Execution Platforms**: Specialized modules for analyzing different types of targets:
   - ManticoreEVM for Ethereum smart contracts
   - ManticoreNative for Linux binaries
   - ManticoreWASM for WebAssembly modules

3. **Analysis Tools**: Platform-specific analysis capabilities:
   - Vulnerability detectors for Ethereum smart contracts
   - Property verification for smart contracts
   - Binary hooks for native code analysis

4. **Interfaces**: Multiple ways to use Manticore:
   - Command line interface
   - Python API
   - gRPC server for remote execution

Sources: [README.md:24-39](), [setup.py:60-91]()

## Symbolic Execution Process

```mermaid
flowchart TD
    Start["Initial State"] --> SymExec["Symbolic Execution"]
    SymExec --> |"Fork on Symbolic Branch"| State1["State 1"]
    SymExec --> |"Fork on Symbolic Branch"| State2["State 2"]
    State1 --> |"Continue Execution"| SymExec
    State2 --> |"Continue Execution"| SymExec
    SymExec --> |"Path Constraint"| ConstraintSet["Constraint Set"]
    ConstraintSet --> |"Solve"| SMTSolver["SMT Solver"]
    SMTSolver --> |"SAT/UNSAT"| SymExec
    SymExec --> |"Terminate State"| TestCase["Generate Testcase"]
    SMTSolver --> |"Concrete Values"| TestCase
```

At a high level, Manticore's symbolic execution process works as follows:

1. Start with an initial program state with symbolic inputs
2. Execute the program, forking the state when encountering conditional branches that depend on symbolic values
3. Add constraints to each path based on the conditions that must be true for that path
4. Use SMT solvers to determine if paths are feasible and to generate concrete values for symbolic inputs
5. Generate test cases for completed paths, which can be used to reproduce specific program behaviors

Sources: [README.md:26-27]()

## Interfaces

Manticore can be used through multiple interfaces:

### Command Line Interface

The CLI provides a straightforward way to perform basic symbolic analysis of binaries or smart contracts:

```
manticore [options] target
```

For example, to analyze a Solidity smart contract:

```
manticore examples/evm/umd_example.sol
```

Analysis results are placed in a workspace directory named `mcore_*`.

### Python API

Manticore exposes a Python API for creating custom analyses:

```python
# For Ethereum smart contracts
from manticore.ethereum import ManticoreEVM

# For native binaries
from manticore.native import Manticore

# For WebAssembly
from manticore.wasm import ManticoreWASM
```

This API allows for detailed control over the symbolic execution process, including setting initial conditions, adding custom hooks, and analyzing results.

### manticore-verifier

For Ethereum smart contracts, Manticore provides a specialized tool called `manticore-verifier` that simplifies contract testing and property verification.

Sources: [README.md:81-193]()

## Relationship to Other Systems

For more detailed information about specific components, refer to:

- For architecture details, see [Architecture](#2)
- For execution platform specifics, see [Execution Platforms](#3)
- For usage guides, see [Using Manticore](#4)
- For advanced features, see [Advanced Features](#5)

## Maintenance Status

Manticore is currently in maintenance mode. While it is no longer internally developed by Trail of Bits, the community can still submit bug fixes and minor enhancements through pull requests.

Sources: [README.md:1-5]()

---

# Page: Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manticore/__main__.py](manticore/__main__.py)
- [manticore/core/state.py](manticore/core/state.py)
- [manticore/core/workspace.py](manticore/core/workspace.py)
- [manticore/utils/helpers.py](manticore/utils/helpers.py)

</details>



This document explains the core components that form the foundation of Manticore's symbolic execution framework. We'll cover state representation, workspace management, and the executor system that enables Manticore to analyze different platforms. For detailed information about state management specifically, see [State Management](#2.2).

## Overview of Core Components

Manticore's architecture is built around several critical core components that work together to provide symbolic execution capabilities across different platforms (EVM, native binaries, and WASM).

```mermaid
graph TD
    subgraph "Core Components"
        ManticoreBase["ManticoreBase"]
        StateBase["StateBase"]
        Workspace["Workspace"]
        Store["Store"]
        ManticoreOutput["ManticoreOutput"]
    end
    
    ManticoreBase --> StateBase
    ManticoreBase --> Workspace
    StateBase --> ConstraintSet["ConstraintSet"]
    StateBase --> Platform["Platform"]
    
    Workspace --> Store
    Store --> FilesystemStore["FilesystemStore"]
    Store --> MemoryStore["MemoryStore"]
    Store --> RedisStore["RedisStore"]
    
    ManticoreBase --> ManticoreOutput
    ManticoreOutput --> Testcase["Testcase"]
```

Sources: 
- [manticore/__main__.py:11-12]()
- [manticore/core/state.py:188-205]()
- [manticore/core/workspace.py:416-500]()

## State Representation

The `StateBase` class forms the foundation of state representation in Manticore, capturing the execution state of the program being analyzed.

### StateBase Class

A `StateBase` instance encapsulates:
- A constraint set defining the path conditions
- Platform-specific execution context
- Symbolic variables and their constraints
- Context dictionary for arbitrary data

```mermaid
classDiagram
    class StateBase {
        +_constraints: ConstraintSet
        +_platform: Platform
        +_input_symbols: List
        +_context: Dict
        +_solver: EventSolver
        +constrain(constraint)
        +new_symbolic_value(nbits, label, taint)
        +new_symbolic_buffer(nbytes, options)
        +concretize(symbolic, policy, maxcount)
        +solve_one(expr, constrain)
        +solve_one_n(exprs, constrain)
    }
    
    StateBase --> "1" ConstraintSet: constraints
    StateBase --> "1" Platform: platform
    StateBase --> "1" EventSolver: _solver
    
    class EventSolver {
        +can_be_true(constraints, expression)
        +get_all_values(constraints, expression)
        +get_value(constraints, expression)
        +max(constraints, expression)
        +min(constraints, expression)
    }
```

Sources:
- [manticore/core/state.py:188-205]()
- [manticore/core/state.py:123-185]()

### Key State Operations

The `StateBase` class provides several important operations:

1. **Creating symbolic values**:
   ```python
   # Create a symbolic value of specific bit width
   sym_val = state.new_symbolic_value(32, label="my_value")
   
   # Create a symbolic buffer of specific length
   sym_buf = state.new_symbolic_buffer(10, label="my_buffer")
   ```

2. **Adding constraints**:
   ```python
   # Constrain a symbolic value to be less than 100
   state.constrain(sym_val < 100)
   ```

3. **Solving for concrete values**:
   ```python
   # Get a concrete value satisfying constraints
   concrete_val = state.solve_one(sym_val)
   ```

4. **State forking**:
   ```python
   # Create a new state with copied constraints
   with state as new_state:
       new_state.constrain(sym_val > 50)
   ```

Sources:
- [manticore/core/state.py:329-385]()
- [manticore/core/state.py:314-320]()
- [manticore/core/state.py:479-519]()
- [manticore/core/state.py:252-274]()

### State Control Flow Exceptions

Manticore uses exceptions to control execution flow during symbolic execution:

```mermaid
classDiagram
    class StateException {
        "Base class for all state exceptions"
    }
    
    class TerminateState {
        +testcase: bool
        "Terminates current state"
    }
    
    class AbandonState {
        "Abandons state (no testcase)"
    }
    
    class Concretize {
        +expression
        +setstate
        +policy: str
        +values: List
        "Triggers concretization"
    }
    
    class ForkState {
        "Specialized concretization for Bool expressions"
    }
    
    StateException <|-- TerminateState
    TerminateState <|-- AbandonState
    StateException <|-- Concretize
    Concretize <|-- ForkState
```

Sources:
- [manticore/core/state.py:23-33]()
- [manticore/core/state.py:35-42]()
- [manticore/core/state.py:44-87]()
- [manticore/core/state.py:109-120]()

## Workspace Management

Workspace management handles the storage and retrieval of states, test cases, and analysis results.

### Store Hierarchy

The `Store` class hierarchy provides different backends for storage:

```mermaid
classDiagram
    class Store {
        +uri: str
        +save_value(key, value)
        +load_value(key, binary)
        +save_stream(key, binary)
        +load_stream(key, binary)
        +save_state(state, key)
        +load_state(key, delete)
        +rm(key)
        +ls(glob_str)
    }
    
    class FilesystemStore {
        +store_type = "fs"
        +_uri_of_key(key)
    }
    
    class MemoryStore {
        +store_type = "mem"
        +_data: Dict
    }
    
    class RedisStore {
        +store_type = "redis"
        +_client
    }
    
    Store <|-- FilesystemStore
    Store <|-- MemoryStore
    Store <|-- RedisStore
```

Sources:
- [manticore/core/workspace.py:70-113]()
- [manticore/core/workspace.py:205-315]()
- [manticore/core/workspace.py:318-362]()
- [manticore/core/workspace.py:365-413]()

### Storage Implementations

Each store implementation provides different characteristics:

| Store Type | Description | Use Case |
|------------|-------------|----------|
| FilesystemStore | Stores data as files on disk | Persistent storage across runs |
| MemoryStore | Stores data in memory | Fast access, testing, experimentation |
| RedisStore | Stores data in Redis | Distributed execution |

The `Store` class provides a factory method for creating storage implementations:

```python
# Create a store based on a descriptor
store = Store.fromdescriptor("fs:/tmp/workspace")
store = Store.fromdescriptor("mem:")
store = Store.fromdescriptor("redis:localhost:6379")
```

Sources:
- [manticore/core/workspace.py:82-99]()

### Workspace and Output

The `Workspace` class manages state storage while `ManticoreOutput` handles output generation:

```mermaid
classDiagram
    class Workspace {
        +_store: Store
        +_serializer: StateSerializer
        +_prefix: str
        +_suffix: str
        +load_state(state_id, delete)
        +save_state(state, state_id)
        +rm_state(state_id)
    }
    
    class ManticoreOutput {
        +_store: Store
        +_descriptor: str
        +testcase(prefix)
        +save_testcase(state, testcase, message)
    }
    
    class Testcase {
        +_num: int
        +_prefix: str
        +_ws: ManticoreOutput
        +open_stream(suffix, binary)
    }
    
    Workspace --> "1" Store: _store
    ManticoreOutput --> "1" Store: _store
    ManticoreOutput --> "*" Testcase: creates
```

The `Workspace` class handles:
- Loading and saving states
- Assigning unique IDs to states
- Managing state storage and retrieval

The `ManticoreOutput` class handles:
- Generating testcases
- Saving execution traces
- Creating output files with execution results

Sources:
- [manticore/core/workspace.py:416-500]()
- [manticore/core/workspace.py:503-617]()
- [manticore/core/workspace.py:47-67]()

## State Serialization

State serialization enables Manticore to save and restore execution states during analysis.

```mermaid
classDiagram
    class StateSerializer {
        "Abstract serializer interface"
        +serialize(state, f)
        +deserialize(f)
    }
    
    class PickleSerializer {
        +DEFAULT_RECURSION: int
        +MAX_RECURSION: int
        +COMPRESSION_LEVEL: int
        +serialize(state, f)
        +deserialize(f)
    }
    
    StateSerializer <|-- PickleSerializer
```

The `PickleSerializer` class uses Python's pickle mechanism with gzip compression to efficiently store and retrieve states:

```mermaid
graph TD
    State["State Object"] --> Serializer["PickleSerializer.serialize()"]
    Serializer --> GzipCompression["Gzip Compression"]
    GzipCompression --> Storage["Storage (File/Memory/Redis)"]
    
    Storage --> GzipDecompression["Gzip Decompression"]
    GzipDecompression --> Deserializer["PickleSerializer.deserialize()"]
    Deserializer --> RestoredState["Restored State Object"]
```

Sources:
- [manticore/utils/helpers.py:84-98]()
- [manticore/utils/helpers.py:100-134]()

## Integration with CLI

The core components are integrated with the CLI to provide a command-line interface for symbolic execution:

```mermaid
graph TD
    CLI["CLI (__main__.py)"] --> ArgumentParsing["Argument Parsing"]
    ArgumentParsing --> PlatformDetection["Platform Detection"]
    
    PlatformDetection -->|".sol file"| EthereumMain["ethereum_main()"]
    PlatformDetection -->|".wasm file"| WasmMain["wasm_main()"]
    PlatformDetection -->|"binary"| NativeMain["native_main()"]
    
    EthereumMain --> ManticoreEVM["ManticoreEVM"]
    WasmMain --> ManticoreWASM["ManticoreWASM"]
    NativeMain --> ManticoreNative["ManticoreNative"]
    
    ManticoreEVM --> ManticoreBase["ManticoreBase"]
    ManticoreWASM --> ManticoreBase
    ManticoreNative --> ManticoreBase
```

The CLI entry point:
1. Parses command-line arguments including workspace location
2. Detects target platform based on file extension or format
3. Dispatches to platform-specific main function
4. Creates and configures appropriate Manticore instance

Sources:
- [manticore/__main__.py:28-48]()
- [manticore/__main__.py:51-252]()

## Component Interactions

The core components interact during symbolic execution as shown below:

```mermaid
sequenceDiagram
    participant CLI as "CLI (__main__.py)"
    participant MB as "ManticoreBase"
    participant State as "StateBase"
    participant Workspace as "Workspace" 
    participant Store as "Store"
    participant Output as "ManticoreOutput"
    
    CLI->>MB: Initialize
    MB->>State: Create initial state
    MB->>Workspace: Initialize
    Workspace->>Store: Initialize backend storage
    MB->>Output: Initialize
    
    loop Symbolic Execution
        MB->>State: Execute state
        State-->>State: Handle symbolic branches
        State-->>MB: Fork new states if needed
        
        alt State Terminated
            MB->>Output: Generate testcase
            Output->>Store: Save outputs
        else State Active
            MB->>Workspace: Save state
            Workspace->>Store: Serialize and store state
        end
    end
    
    MB->>Output: Generate final reports
```

This diagram shows how Manticore:
1. Initializes components during startup
2. Executes states and handles symbolic branches
3. Manages state storage and retrieval during analysis
4. Generates testcases and reports based on execution results

Sources:
- [manticore/__main__.py:28-48]()
- [manticore/core/state.py:252-274]()
- [manticore/core/workspace.py:476-492]()
- [manticore/core/workspace.py:591-617]()

## Summary

Manticore's core components work together to provide a flexible and powerful symbolic execution framework:

- **StateBase**: Represents execution states with constraints and symbolic values
- **Workspace**: Manages state storage and retrieval
- **Store hierarchy**: Provides different storage backends (file, memory, Redis)
- **ManticoreOutput**: Generates testcases and analysis results
- **PickleSerializer**: Efficiently serializes and deserializes states

These components form the foundation that enables Manticore to analyze different target platforms (EVM, native binaries, and WebAssembly) and find vulnerabilities and bugs through symbolic execution.

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manticore/__main__.py](manticore/__main__.py)
- [manticore/core/state.py](manticore/core/state.py)
- [manticore/core/workspace.py](manticore/core/workspace.py)
- [manticore/native/cli.py](manticore/native/cli.py)
- [manticore/native/manticore.py](manticore/native/manticore.py)
- [manticore/native/state.py](manticore/native/state.py)
- [manticore/platforms/platform.py](manticore/platforms/platform.py)
- [manticore/utils/helpers.py](manticore/utils/helpers.py)
- [tests/ethereum/test_sha3.py](tests/ethereum/test_sha3.py)
- [tests/native/test_cpu_automatic.py](tests/native/test_cpu_automatic.py)
- [tests/native/test_cpu_manual.py](tests/native/test_cpu_manual.py)
- [tests/native/test_manticore.py](tests/native/test_manticore.py)
- [tests/native/test_memory.py](tests/native/test_memory.py)
- [tests/native/test_state.py](tests/native/test_state.py)

</details>



## Introduction

State management is a fundamental component of Manticore's symbolic execution engine. In symbolic execution, a program is analyzed by treating certain inputs as symbolic values—placeholders that can represent many possible concrete values—rather than concrete fixed values. This allows Manticore to explore multiple execution paths simultaneously.

A "state" in Manticore represents a point in the execution path of a program, encapsulating all information needed to continue execution from that point, including:

- Program counter
- Register values
- Memory contents
- Path constraints (logical conditions that must be true for this execution path)
- Platform-specific data

This page details how Manticore represents states, manages their lifecycle, handles constraints, and provides facilities for state serialization and manipulation.

For information about constraint solving, which is closely related to state management, see [SMT Solver Integration](#2.3).

Sources: [manticore/core/state.py](), [manticore/native/state.py]()

## State Representation Hierarchy

Manticore uses a class hierarchy for representing states, with a base class that provides common functionality and platform-specific subclasses that extend it.

```mermaid
graph TD
    subgraph "Core State Representation"
        StateBase["StateBase\n(core/state.py)"]
    end
    
    subgraph "Platform-Specific States"
        NativeState["State\n(native/state.py)"]
        EVMState["EVMState\n(ethereum)"]
        WASMState["WASMState\n(wasm)"]
    end
    
    StateBase --> NativeState
    StateBase --> EVMState
    StateBase --> WASMState
```

### StateBase Class

The `StateBase` class in [manticore/core/state.py:188-597]() is the foundation of state management in Manticore. It provides core functionality for all states, regardless of the platform being analyzed.

Key components of `StateBase` include:

| Component | Description |
|-----------|-------------|
| `_platform` | The execution platform (e.g., Linux, EVM) |
| `_constraints` | Set of conditions that must be true for this execution path |
| `_input_symbols` | List of symbols representing program inputs |
| `_context` | Dictionary for arbitrary data storage |
| `_solver` | Interface to the SMT solver |
| `_terminated_by` | Reason for termination, if applicable |

Key methods provided by `StateBase`:

| Method | Description |
|--------|-------------|
| `constrain(constraint)` | Add a constraint to the state |
| `execute()` | Perform a single step of execution |
| `new_symbolic_buffer(nbytes)` | Create a symbolic buffer of specified length |
| `new_symbolic_value(nbits)` | Create a symbolic value of specified bit width |
| `solve_one(expr)` | Find one solution for the given expression |
| `solve_n(expr, nsolves)` | Find n solutions for the given expression |
| `solve_buffer(addr, nbytes)` | Concretize a symbolic buffer in memory |
| `abandon()` | Terminate the current state |

Additionally, `StateBase` implements the context manager protocol through `__enter__` and `__exit__` methods [manticore/core/state.py:251-274](), which facilitate state forking.

Sources: [manticore/core/state.py:188-597]()

### Platform-Specific State Classes

For native binary analysis, the `State` class in [manticore/native/state.py:23-362]() extends `StateBase` with platform-specific functionality.

Additional features in the native `State` class:

| Feature | Description |
|---------|-------------|
| `cpu` property | Access to CPU state (registers, flags, etc.) |
| `mem` property | Access to memory |
| `add_hook()` | Register callback for a specific instruction or syscall |
| `remove_hook()` | Remove a previously registered hook |
| `_update_state_descriptor()` | Update execution statistics |

Sources: [manticore/native/state.py:23-362]()

## State Lifecycle

States in Manticore go through several stages during their lifecycle, from creation to termination.

```mermaid
stateDiagram-v2
    [*] --> "Created"
    "Created" --> "Ready": Initialization
    "Ready" --> "Executing": Scheduler selection
    "Executing" --> "Ready": Step completed
    "Executing" --> "Forked": Symbolic branch
    "Forked" --> "Ready": New states
    "Executing" --> "Terminated": End condition
    "Terminated" --> [*]
```

### Creation and Initialization

States are created when Manticore starts execution or when an existing state is forked. For native binary analysis, the initial state is created by `_make_initial_state()` in [manticore/native/manticore.py:416-427](), which:

1. Identifies the binary type (ELF, CGC, etc.)
2. Creates the appropriate platform (Linux, Decree, etc.)
3. Initializes a state with that platform

For Linux binaries, additional setup includes:
- Setting up command-line arguments
- Setting environment variables
- Mapping files
- Setting up standard input

Sources: [manticore/native/manticore.py:416-427](), [manticore/native/manticore.py:445-505]()

### Execution

The `execute()` method in `StateBase` [manticore/core/state.py:307-313]() performs a single step of execution, delegating to the platform to execute the next instruction or system call. It also maintains execution counters and triggers periodic events.

The native `State` class overrides this method [manticore/native/state.py:287-332]() to handle platform-specific exceptions, particularly related to concretization of symbolic values.

```mermaid
sequenceDiagram
    participant "Manticore" as M
    participant "State" as S
    participant "Platform" as P
    participant "CPU" as C
    
    M->>S: "execute()"
    S->>S: "Update counters"
    S->>P: "execute()"
    P->>C: "execute_instruction()"
    
    alt Symbolic branch
        C-->>P: "Raise ConcretizeRegister/Memory"
        P-->>S: "Propagate exception"
        S-->>M: "Raise Concretize"
    else No branch
        C-->>P: "Return result"
        P-->>S: "Return result"
        S-->>M: "Return result"
    end
```

Sources: [manticore/core/state.py:307-313](), [manticore/native/state.py:287-332]()

### Forking

State forking occurs when execution encounters a symbolic branch, such as a conditional jump with a symbolic condition. This is facilitated by:

1. `__enter__` and `__exit__` methods in `StateBase` [manticore/core/state.py:251-274]()
2. The `Concretize` exception hierarchy [manticore/core/state.py:44-121]()
3. The `ForkState` specialized concretization class [manticore/core/state.py:109-121]()

When a state is forked:
1. A new state is created with its own set of constraints
2. The platform and all its components are linked to the new state's constraints
3. The new state gets a copy of the parent's context and input symbols
4. The parent-child relationship is tracked for proper cleanup

Sources: [manticore/core/state.py:251-274](), [manticore/core/state.py:44-121]()

### Termination

States can be terminated for various reasons:

- Normal termination (program end)
- Exception conditions
- User-triggered termination

The `abandon()` method [manticore/core/state.py:326-327]() allows programmatic termination of a state, raising an `AbandonState` exception. The `TerminateState` and `AbandonState` classes [manticore/core/state.py:27-42]() provide different termination mechanisms, with `TerminateState` allowing an option to generate a testcase.

Sources: [manticore/core/state.py:27-42](), [manticore/core/state.py:326-327]()

## Constraints and Solving

### Adding Constraints

Constraints are conditions that must be true for the current execution path. They are added to a state using the `constrain()` method [manticore/core/state.py:314-320](), which adds a constraint to the state's constraint set. 

Before adding, constraints are migrated to the state's constraint domain using `migrate_expression()` [manticore/core/state.py:452-460]() to ensure proper variable mapping.

Sources: [manticore/core/state.py:314-320](), [manticore/core/state.py:452-460]()

### Solving Constraints

When decisions need to be made, Manticore uses constraint solving to find valid concrete values for symbolic expressions. Key solving methods include:

| Method | Description | Source |
|--------|-------------|--------|
| `solve_one(expr)` | Find one solution | [manticore/core/state.py:479-483]() |
| `solve_one_n(*exprs)` | Find one solution for multiple expressions | [manticore/core/state.py:485-495]() |
| `solve_n(expr, nsolves)` | Find multiple solutions | [manticore/core/state.py:521-531]() |
| `solve_min/max(expr)` | Find minimum/maximum solution | [manticore/core/state.py:533-559]() |
| `solve_minmax(expr)` | Find both min and max values | [manticore/core/state.py:561-573]() |

These methods ultimately delegate to the SMT solver through the `_solver` interface.

Sources: [manticore/core/state.py:479-573]()

### Concretization

Concretization is the process of finding concrete values for symbolic expressions. It is often triggered by external requirements (e.g., system calls that cannot handle symbolic data) or by the need to fork state.

The `concretize()` method [manticore/core/state.py:387-450]() implements different concretization policies:

| Policy | Description |
|--------|-------------|
| `MINMAX` | Use minimum and maximum possible values |
| `MIN` | Use only the minimum possible value |
| `MAX` | Use only the maximum possible value |
| `SAMPLED` | Use a strategic sample of values |
| `ONE` | Use a single valid value |
| `OPTIMISTIC` | Prefer `True` when concretizing a condition |
| `PESSIMISTIC` | Prefer `False` when concretizing a condition |
| `EXPLICIT` | Use explicitly provided values |
| `ALL` | Use all possible values (up to a limit) |

The `Concretize` exception [manticore/core/state.py:44-86]() triggers concretization with a specific policy, and can include a callback (`setstate`) to update the state with the chosen concrete value.

Sources: [manticore/core/state.py:387-450](), [manticore/core/state.py:44-86]()

## Serialization and Workspace

Manticore supports saving states to persistent storage and loading them later, enabling long-running analyses to be paused and resumed.

### State Serialization

The serialization of states is handled by the `Workspace` class [manticore/core/workspace.py:416-502]() in conjunction with various `Store` implementations [manticore/core/workspace.py:70-414]().

```mermaid
graph TD
    subgraph "Workspace Architecture"
        Workspace["Workspace\n(workspace.py)"] --> Store["Store\n(Abstract Base)"]
        Store --> FilesystemStore["FilesystemStore"]
        Store --> MemoryStore["MemoryStore"]
        Store --> RedisStore["RedisStore"]
    end
    
    Workspace -- "save_state()" --> StateSerializer["StateSerializer\n(helpers.py)"]
    Workspace -- "load_state()" --> StateSerializer
    
    StateSerializer --> PickleSerializer["PickleSerializer"]
```

The actual serialization is performed by the `PickleSerializer` [manticore/utils/helpers.py:100-134](), which handles compressing and storing the state, as well as managing recursion limits during serialization.

Sources: [manticore/core/workspace.py:416-502](), [manticore/utils/helpers.py:84-134]()

### Testcase Generation

When a state reaches a condition of interest (e.g., finding a bug), Manticore can generate a testcase that captures the input values needed to reach that state. For native analysis, this is handled by the `save_testcase()` method in `ManticoreOutput` [manticore/core/workspace.py:591-617](), which saves:

1. Command-line summary information
2. Execution trace
3. Constraint set
4. Input symbol values
5. Platform-specific files

The `Testcase` class [manticore/core/workspace.py:47-68]() provides a wrapper for testcase-related operations.

Sources: [manticore/core/workspace.py:591-617](), [manticore/core/workspace.py:47-68]()

## State Hooks and Manipulation

### Hooks

Hooks allow for registering callbacks that are called at specific points during execution. The native `State` class provides methods for adding and removing hooks for both instructions and system calls.

The `add_hook()` method [manticore/native/state.py:140-176]() registers a callback to be invoked:
- Before or after (`after` parameter) 
- For a specific instruction/syscall or for all (`pc_or_sys` parameter)
- For instructions or system calls (`syscall` parameter)

```python
# Example: Hook all instructions
state.add_hook(None, callback_function)

# Example: Hook a specific address after execution
state.add_hook(0x400e42, callback_function, after=True)

# Example: Hook a system call by name
state.add_hook("sys_read", callback_function, syscall=True)
```

Sources: [manticore/native/state.py:140-176](), [manticore/native/state.py:98-139]()

### State Context

Each state has a `context` dictionary [manticore/core/state.py:279-281]() that can be used to store arbitrary data. This is useful for maintaining state-specific information across hooks or execution steps.

The context is copied when a state is forked, allowing child states to inherit but not affect their parent's context.

Sources: [manticore/core/state.py:279-281](), [manticore/core/state.py:258-259]()

### Symbolic Creation APIs

Manticore provides APIs for creating symbolic values and buffers, which are then tracked by the state:

| Method | Description | Source |
|--------|-------------|--------|
| `new_symbolic_value(nbits)` | Create a symbolic value of specified bit width | [manticore/core/state.py:364-385]() |
| `new_symbolic_buffer(nbytes)` | Create a symbolic buffer of specified length | [manticore/core/state.py:329-362]() |
| `symbolicate_buffer(data)` | Mark parts of a buffer as symbolic | [manticore/core/state.py:598-637]() |

These methods create symbolic expressions and add them to the state's list of input symbols, allowing Manticore to track and solve for these values later.

Sources: [manticore/core/state.py:329-385](), [manticore/core/state.py:598-637]()

## Conclusion

State management is at the core of Manticore's symbolic execution capabilities. By maintaining detailed state information, handling constraint solving, and supporting forking at symbolic branches, Manticore can systematically explore program behavior across a wide range of inputs.

The modular design, with a platform-agnostic base and platform-specific extensions, allows Manticore to support various types of analysis, from native binaries to Ethereum smart contracts. The serialization capabilities enable long-running analyses, while hooks provide flexibility for monitoring and manipulating execution.

Understanding state management is key to effectively using Manticore for program analysis, vulnerability discovery, and test generation.

Sources: [manticore/core/state.py](), [manticore/native/state.py](), [manticore/core/workspace.py]()

---

# Page: SMT Solver Integration

# SMT Solver Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manticore/core/smtlib/constraints.py](manticore/core/smtlib/constraints.py)
- [manticore/core/smtlib/expression.py](manticore/core/smtlib/expression.py)
- [manticore/core/smtlib/operators.py](manticore/core/smtlib/operators.py)
- [manticore/core/smtlib/solver.py](manticore/core/smtlib/solver.py)
- [manticore/core/smtlib/visitors.py](manticore/core/smtlib/visitors.py)
- [tests/other/test_smtlibv2.py](tests/other/test_smtlibv2.py)

</details>



This document explains how Manticore integrates with SMT (Satisfiability Modulo Theories) solvers for constraint solving during symbolic execution. SMT solvers are essential components that determine whether a set of constraints has a solution, helping Manticore explore program states and find potential bugs or vulnerabilities.

For information on how constraints are managed within Manticore's state management system, see [State Management](#2.2).

## Overview

Manticore uses SMT solvers to reason about symbolic expressions and constraints during program analysis. It provides a common interface to several backend SMT solvers with a translational layer that converts Manticore's internal representation of expressions to SMT-LIB v2 format.

```mermaid
flowchart TD
    subgraph "Manticore Core"
        CS["ConstraintSet"]
        Expr["Symbolic Expressions\n(Bool, BitVec, Array)"]
        SolverInterface["Solver Interface"]
    end
    
    subgraph "Translational Layer"
        Translator["SMT-LIB Translator"]
        Visitors["Expression Visitors\n(Simplification, Translation)"]
    end
    
    subgraph "SMT Solvers"
        Z3["Z3 Solver"]
        Yices["Yices Solver"]
        CVC4["CVC4 Solver"]
        Boolector["Boolector Solver"]
        Portfolio["Portfolio Solver"]
    end
    
    CS --> Expr
    Expr --> Translator
    Translator --> Visitors
    SolverInterface --> Z3
    SolverInterface --> Yices
    SolverInterface --> CVC4
    SolverInterface --> Boolector
    SolverInterface --> Portfolio
    Visitors --> SolverInterface
```

Sources: [manticore/core/smtlib/solver.py:1-50](), [manticore/core/smtlib/expression.py:1-20]()

## Solver Interface and Implementation

Manticore defines a common solver interface that abstracts the interaction with various external SMT solvers. These solvers are invoked as external processes, and Manticore communicates with them through standard input/output.

```mermaid
classDiagram
    class Solver {
        <<abstract>>
        +optimize(constraints, X, operation, M) bool
        +check(constraints) bool
        +can_be_true(constraints, expression) bool
        +must_be_true(constraints, expression) bool
        +get_all_values(constraints, x, maxcnt, silent) list
        +get_value(constraints, expression) value
        +max(constraints, X, M) value
        +min(constraints, X, M) value
        +minmax(constraints, x, iters) tuple
    }
    
    class SMTLIBSolver {
        <<abstract>>
        -_smtlib: SmtlibProc
        -_init: tuple
        -_support_minmax: bool
        -_support_reset: bool
        -_support_pushpop: bool
        -_multiple_check: bool
        +command() str
        +inits() list
        +_reset(constraints)
        +_is_sat() bool
        +_assert(expression)
        +_getvalue(expression) value
        +_push()
        +_pop()
    }
    
    class Z3Solver {
        +sname: "z3"
        +ncores: int
        +version: Version
        +command() str
        +inits() list
    }
    
    class YicesSolver {
        +sname: "yices"
        +ncores: int
        +command() str
        +inits() list
    }
    
    class CVC4Solver {
        +sname: "cvc4"
        +ncores: int
        +command() str
        +inits() list
    }
    
    class BoolectorSolver {
        +sname: "boolector"
        +ncores: int
        +command() str
        +inits() list
    }
    
    class PortfolioSolver {
        +sname: "portfolio"
        +command() str
        +inits() list
    }
    
    class SmtlibProc {
        -_proc: Popen
        -_command: str
        -_debug: bool
        -_last_buf: str
        +start()
        +stop()
        +send(cmd)
        +recv(wait) str
        +_restart()
        +is_started() bool
        +clear_buffers()
    }
    
    Solver <|-- SMTLIBSolver
    SMTLIBSolver <|-- Z3Solver
    SMTLIBSolver <|-- YicesSolver
    SMTLIBSolver <|-- CVC4Solver
    SMTLIBSolver <|-- BoolectorSolver
    SMTLIBSolver <|-- PortfolioSolver
    SMTLIBSolver --> SmtlibProc : uses
```

Sources: [manticore/core/smtlib/solver.py:126-193](), [manticore/core/smtlib/solver.py:329-400](), [manticore/core/smtlib/solver.py:796-868](), [manticore/core/smtlib/solver.py:871-893](), [manticore/core/smtlib/solver.py:896-911](), [manticore/core/smtlib/solver.py:914-928](), [manticore/core/smtlib/solver.py:1023-1051]()

### Solver Process Interaction

The `SmtlibProc` class encapsulates the interaction with an external SMT solver process. It manages process spawning, communication, and termination.

```mermaid
sequenceDiagram
    participant M as "Manticore"
    participant SP as "SmtlibProc"
    participant S as "SMT Solver Process"
    
    M->>SP: start()
    SP->>S: spawn process
    
    M->>SP: send("(declare-fun x () Bool)")
    SP->>S: command
    
    M->>SP: send("(assert (= x true))")
    SP->>S: command
    
    M->>SP: send("(check-sat)")
    SP->>S: command
    S-->>SP: "sat"
    SP-->>M: "sat"
    
    M->>SP: send("(get-value (x))")
    SP->>S: command
    S-->>SP: "((x true))"
    SP-->>M: "((x true))"
    
    M->>SP: stop()
    SP->>S: close stdin/stdout
    SP->>S: kill process
```

Sources: [manticore/core/smtlib/solver.py:196-327]()

## Expression System

Manticore uses a rich expression system to represent symbolic values and operations. These expressions form the core of constraint solving.

```mermaid
classDiagram
    class Expression {
        <<abstract>>
        +_taint: frozenset
        +is_tainted: bool
        +taint: frozenset
    }
    
    class Bool {
        <<abstract>>
        +cast(value) Bool
        +__invert__() Bool
        +__eq__(other) Bool
        +__ne__(other) Bool
        +__and__(other) Bool
        +__or__(other) Bool
        +__xor__(other) Bool
        +__bool__() bool
    }
    
    class BitVec {
        <<abstract>>
        +size: int
        +mask: int
        +signmask: int
        +cast(value) BitVec
        +__add__(other) BitVec
        +__sub__(other) BitVec
        +__mul__(other) BitVec
        +__and__(other) BitVec
        +__or__(other) BitVec
        +ugt(other) Bool
        +uge(other) Bool
        +ult(other) Bool
        +ule(other) Bool
    }
    
    class Array {
        <<abstract>>
        +_index_bits: int
        +_index_max: int
        +_value_bits: int
        +index_bits: int
        +value_bits: int
        +index_max: int
        +select(index) BitVec
        +store(index, value) Array
        +write(offset, buf) Array
        +read(offset, size) Array
    }
    
    class Variable {
        <<abstract>>
    }
    
    class BoolVariable {
        +_name: str
        +name: str
        +declaration: str
    }
    
    class BitVecVariable {
        +_name: str
        +name: str
        +declaration: str
    }
    
    class ArrayVariable {
        +_name: str
        +name: str
        +declaration: str
    }
    
    class Constant {
        <<abstract>>
    }
    
    class BoolConstant {
        +_value: bool
        +value: bool
    }
    
    class BitVecConstant {
        +_value: int
        +value: int
        +signed_value: int
    }
    
    Expression <|-- Bool
    Expression <|-- BitVec
    Expression <|-- Array
    
    Bool <|-- BoolVariable
    Bool <|-- BoolConstant
    Bool <|-- BoolOperation
    
    BitVec <|-- BitVecVariable
    BitVec <|-- BitVecConstant
    BitVec <|-- BitVecOperation
    
    Array <|-- ArrayVariable
    Array <|-- ArrayOperation
    
    Variable <|-- BoolVariable
    Variable <|-- BitVecVariable
    Variable <|-- ArrayVariable
    
    Constant <|-- BoolConstant
    Constant <|-- BitVecConstant
```

Sources: [manticore/core/smtlib/expression.py:75-146](), [manticore/core/smtlib/expression.py:174-226](), [manticore/core/smtlib/expression.py:312-516](), [manticore/core/smtlib/expression.py:734-887]()

## Constraint Management

Constraints are managed through the `ConstraintSet` class, which represents a set of logical conditions on symbolic variables.

```mermaid
classDiagram
    class ConstraintSet {
        +_constraints: list
        +_parent: ConstraintSet
        +_sid: int
        +_declarations: dict
        +_child: ConstraintSet
        +__enter__() ConstraintSet
        +__exit__(ty, value, traceback)
        +__len__() int
        +add(constraint)
        +_get_sid() int
        +related_to(*related_to) ConstraintSet
        +to_string(replace_constants) str
        +_declare(var)
        +get_declared_variables()
        +get_variable(name)
        +declarations
        +constraints
        +is_declared(expression_var) bool
        +migrate(expression, name_migration_map)
        +new_bool(name, taint, avoid_collisions) BoolVariable
        +new_bitvec(size, name, taint, avoid_collisions) BitVecVariable
        +new_array(index_bits, name, index_max, value_bits, taint, avoid_collisions, default) ArrayProxy
    }
```

Sources: [manticore/core/smtlib/constraints.py:43-442]()

## Constraint Solving Process

The constraint solving process involves several steps, from creating symbolic variables to querying the SMT solver for solutions.

```mermaid
flowchart TD
    subgraph "1. Creating Symbolic Variables"
        CreateVars["Create Symbolic Variables\ncs.new_bitvec(), cs.new_bool(), cs.new_array()"]
    end
    
    subgraph "2. Building Expressions & Constraints"
        BuildExpr["Create Expressions\nUsing operators like +, ==, >, <"]
        AddConst["Add Constraints\ncs.add(expression)"]
    end
    
    subgraph "3. Translating to SMT-LIB"
        Translate["Translate to SMT-LIB\ntranslate_to_smtlib(expression)"]
        Simplify["Simplify Expressions\nsimplify(expression)"]
    end
    
    subgraph "4. Solving Constraints"
        Check["Check Satisfiability\nsolver.check(cs)"]
        GetValue["Get Concrete Values\nsolver.get_value(cs, expression)"]
        GetAllValues["Get All Possible Values\nsolver.get_all_values(cs, expression)"]
        MinMax["Find Min/Max Values\nsolver.min(cs, expression)\nsolver.max(cs, expression)"]
    end
    
    CreateVars --> BuildExpr
    BuildExpr --> AddConst
    AddConst --> Translate
    Translate --> Simplify
    Simplify --> Check
    Check --> GetValue
    Check --> GetAllValues
    Check --> MinMax
```

Sources: [manticore/core/smtlib/solver.py:142-162](), [manticore/core/smtlib/solver.py:400-442](), [manticore/core/smtlib/solver.py:504-518](), [manticore/core/smtlib/solver.py:604-669](), [manticore/core/smtlib/solver.py:704-793]()

## Solver Methods

The solver interface provides several methods for interacting with the constraint system:

| Method | Description |
|--------|-------------|
| `check(constraints)` | Checks if the given constraints are satisfiable |
| `can_be_true(constraints, expression)` | Checks if the expression could be true under the given constraints |
| `must_be_true(constraints, expression)` | Checks if the expression must be true under the given constraints |
| `get_value(constraints, expression)` | Gets a single concrete value for the expression that satisfies the constraints |
| `get_all_values(constraints, expression, maxcnt)` | Gets all possible concrete values for the expression (up to maxcnt) |
| `min(constraints, expression)` | Finds the minimum possible value for the expression |
| `max(constraints, expression)` | Finds the maximum possible value for the expression |
| `minmax(constraints, expression)` | Returns both the minimum and maximum values |

Sources: [manticore/core/smtlib/solver.py:142-190]()

## SMT-LIB Translation

Manticore translates its internal expression representation to SMT-LIB format using visitor patterns. This translation allows for communication with external SMT solvers.

```mermaid
sequenceDiagram
    participant MC as "Manticore Core"
    participant TS as "TranslatorSmtlib"
    participant SV as "Solver"
    
    MC->>TS: translate_to_smtlib(expression)
    activate TS
    TS->>TS: visit(expression)
    
    loop For each subexpression
        TS->>TS: visit_{ExpressionType}(expression)
    end
    
    TS-->>MC: SMT-LIB string
    deactivate TS
    
    MC->>SV: send SMT-LIB string
```

Sources: [manticore/core/smtlib/visitors.py:122-139]()

## Expression Simplification

Manticore implements several simplification strategies to optimize expressions before sending them to the solver:

```mermaid
flowchart LR
    subgraph "Expression Simplification"
        Original["Original Expression"]
        ConstFolder["Constant Folding\nconstant_folder()"]
        ArithSimp["Arithmetic Simplification\narithmetic_simplify()"]
        Final["Simplified Expression"]
    end
    
    Original --> ConstFolder
    ConstFolder --> ArithSimp
    ArithSimp --> Final
```

Sources: [manticore/core/smtlib/visitors.py:281-423](), [manticore/core/smtlib/visitors.py:425-855]()

### Constant Folding

Constant folding evaluates operations on constant values at translation time, rather than leaving them for the solver.

```python
# Example of constant folding
x = BitVecConstant(size=32, value=10)
y = BitVecConstant(size=32, value=20)
z = x + y  # Before folding: BitVecAdd(a=x, b=y)
z_folded = constant_folder(z)  # After folding: BitVecConstant(size=32, value=30)
```

Sources: [manticore/core/smtlib/visitors.py:281-423]()

### Arithmetic Simplification

Arithmetic simplification applies algebraic rules to simplify expressions:

```python
# Example of arithmetic simplification
a = BitVecVariable(size=32, name="a")
expr = a - a  # Before simplification: BitVecSub(a=a, b=a)
expr_simplified = arithmetic_simplify(expr)  # After simplification: BitVecConstant(size=32, value=0)
```

Sources: [manticore/core/smtlib/visitors.py:425-855]()

## Portfolio Solver

The `PortfolioSolver` is a specialized solver that runs multiple SMT solvers in parallel and uses the result from the first one to complete:

```mermaid
flowchart TD
    subgraph "PortfolioSolver"
        PS["Portfolio Solver"]
        PS --> Z3["Z3 Process"]
        PS --> Yices["Yices Process"]
        PS --> CVC4["CVC4 Process"]
        PS --> Boolector["Boolector Process"]
    end
    
    Z3 -.-> Result["First Result"]
    Yices -.-> Result
    CVC4 -.-> Result
    Boolector -.-> Result
    
    Result --> Stop["Stop Other Solvers"]
    Stop --> Return["Return Result"]
```

Sources: [manticore/core/smtlib/solver.py:931-1051](), [manticore/core/smtlib/solver.py:1023-1051]()

## Configuration Options

Manticore provides several configuration options for its SMT solver integration:

| Option | Default | Description |
|--------|---------|-------------|
| `timeout` | 120 | Timeout in seconds for each solver invocation |
| `memory` | 8192 | Maximum memory in MB for the solver to use |
| `maxsolutions` | 10000 | Maximum solutions to provide when solving for all values |
| `z3_bin` | "z3" | Path to Z3 solver binary |
| `cvc4_bin` | "cvc4" | Path to CVC4 solver binary |
| `yices_bin` | "yices-smt2" | Path to Yices solver binary |
| `boolector_bin` | "boolector" | Path to Boolector solver binary |
| `defaultunsat` | True | Consider solver timeouts as unsat |
| `optimize` | True | Use optimize commands for min/max when available |
| `solver` | auto | Default solver to use (z3, yices, cvc4, boolector, portfolio, auto) |

Sources: [manticore/core/smtlib/solver.py:35-84]()

## Example Workflow

Here's a typical workflow for using the SMT solver in Manticore:

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant CS as "ConstraintSet"
    participant S as "Solver"
    
    APP->>CS: cs = ConstraintSet()
    APP->>CS: x = cs.new_bitvec(32)
    APP->>CS: y = cs.new_bitvec(32)
    APP->>CS: cs.add(x + y > 100)
    APP->>CS: cs.add(x < 50)
    
    APP->>S: solver.check(cs)
    S-->>APP: True (Satisfiable)
    
    APP->>S: solver.get_value(cs, y)
    S-->>APP: 51
    
    APP->>S: solver.min(cs, y)
    S-->>APP: 51
    
    APP->>S: solver.max(cs, y)
    S-->>APP: (2^32 - 1)
```

Sources: [tests/other/test_smtlibv2.py:334-347](), [tests/other/test_smtlibv2.py:634-679]()

## Conclusion

SMT solver integration is a core component of Manticore's symbolic execution engine. It provides the ability to reason about symbolic expressions and constraints, allowing Manticore to systematically explore different execution paths through a program. The abstracted solver interface makes it possible to use different backend solvers while maintaining a consistent API, and the expression system provides a rich set of operations for building constraints.

---

# Page: Execution Platforms

# Execution Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.txt](docs/requirements.txt)
- [manticore/core/manticore.py](manticore/core/manticore.py)
- [manticore/ethereum/manticore.py](manticore/ethereum/manticore.py)
- [manticore/native/plugins.py](manticore/native/plugins.py)
- [manticore/platforms/evm.py](manticore/platforms/evm.py)
- [manticore/platforms/linux.py](manticore/platforms/linux.py)
- [manticore/platforms/linux_syscall_stubs.py](manticore/platforms/linux_syscall_stubs.py)
- [setup.py](setup.py)
- [tests/ethereum/test_general.py](tests/ethereum/test_general.py)
- [tests/native/binaries/epoll](tests/native/binaries/epoll)
- [tests/native/binaries/epoll.c](tests/native/binaries/epoll.c)
- [tests/native/test_syscalls.py](tests/native/test_syscalls.py)

</details>



This page documents the different execution platforms supported by Manticore for symbolic execution analysis. Execution platforms are the core components that implement the execution environment for different target types, providing abstraction layers that simulate operating systems, virtual machines, or runtime environments while enabling symbolic execution.

## Overview

Manticore supports three primary execution platforms, each tailored to analyze different types of programs:

1. **Linux Platform**: For analyzing native ELF binaries on Linux (x86, x86_64, ARM, AArch64)
2. **EVM Platform**: For analyzing Ethereum smart contracts (EVM bytecode)
3. **WASM Platform**: For analyzing WebAssembly modules

Each platform implements the common `Platform` interface while providing specialized functionality specific to its target environment. Platforms manage program state, execute instructions, handle system calls or opcodes, and enable symbolic analysis within their respective domains.

```mermaid
graph TD
    subgraph "Manticore Core"
        Core["ManticoreBase"] --> StateManager["State Management"]
        Core --> Solver["SMT Solver"]
        Core --> WorkspaceManager["Workspace Management"]
    end
    
    Core --> PlatformSelection["Platform Selection"]
    
    PlatformSelection --> Linux["Linux Platform"]
    PlatformSelection --> EVM["EVM Platform"]
    PlatformSelection --> WASM["WASM Platform"]
    
    subgraph "Platform Implementations"
        Linux --> CPU["CPU Emulation"]
        Linux --> Memory["Memory Management"]
        Linux --> Syscalls["System Call Emulation"]
        Linux --> FdTable["File Descriptor Management"]
        
        EVM --> EVMExecution["Bytecode Execution"]
        EVM --> Accounts["Account Management"]
        EVM --> Transactions["Transaction Processing"]
        
        WASM --> WASMExecution["WASM Execution"]
        WASM --> ModuleInstance["Module Instance"]
    end
```

Sources: [README.md:34-38](), [manticore/platforms/linux.py:945-1057](), [manticore/platforms/evm.py:641-757]()

## Platform Base Class and Common Interfaces

All execution platforms in Manticore extend the abstract `Platform` class, which defines a common interface for platform-specific implementations. This allows the core Manticore engine to interact with different execution environments in a uniform way.

### Key Platform Responsibilities

1. **Code Loading and Execution**: Loading program code and executing instructions
2. **State Management**: Maintaining and updating program state
3. **Memory Management**: Providing memory models for the target environment
4. **Event Generation**: Producing events that plugins can hook into for analysis

```mermaid
classDiagram
    class Platform {
        <<abstract>>
        +load(program)
        +execute()
        +syscall(number, args)
        +generate_workspace_files()
    }
    
    Platform <|-- Linux
    Platform <|-- EVM
    Platform <|-- WASM
    
    class Linux {
        -procs: List[Cpu]
        -fd_table: FdTable
        +sys_*(): syscall implementations
    }
    
    class EVM {
        -accounts
        -transactions
        -memory
        -gas
        +execute_instruction()
        +create_transaction()
    }
    
    class WASM {
        -module
        -memory
        -functions
        +execute_function()
    }
    
    Linux --> FdTable
    Linux --> Cpu
    EVM --> EVMWorld
    EVM --> EVMAccount
```

Sources: [manticore/platforms/linux.py:945-970](), [manticore/platforms/evm.py:641-650]()

## Linux Platform

The Linux platform emulates the Linux operating system environment for analyzing native binaries. It is implemented in the `Linux` class in [manticore/platforms/linux.py]().

### Architecture

The Linux platform consists of several key components:

1. **CPU Emulation**: Supports x86, x86_64, ARM, and AArch64 architectures
2. **Memory Management**: Provides memory models for different architectures
3. **Process Management**: Handles process creation and execution
4. **System Call Emulation**: Implements Linux system calls
5. **File Descriptor Management**: Manages file operations and I/O

```mermaid
graph TD
    subgraph "Linux Platform Architecture"
        LinuxPlatform["Linux Class"] --> CPUFactory["CPU Factory"]
        LinuxPlatform --> MemoryModel["Memory Model (32/64-bit)"]
        LinuxPlatform --> FdTable["File Descriptor Table"]
        LinuxPlatform --> SyscallImpl["System Call Implementations"]
        
        CPUFactory --> CPU["CPU (x86/x64/ARM/AArch64)"]
        
        FdTable --> FdLike["FdLike Interface"]
        FdLike --> File["File"]
        FdLike --> Socket["Socket"]
        FdLike --> SymbolicFile["SymbolicFile"]
        FdLike --> SymbolicSocket["SymbolicSocket"]
        FdLike --> Directory["Directory"]
        
        SyscallImpl --> SyscallStubs["Syscall Stubs"]
    end
```

### File Descriptor Management

The Linux platform implements an extensive file descriptor management system, allowing it to handle file operations, sockets, pipes, and symbolic I/O. The `FdTable` class maintains a mapping of file descriptors to various `FdLike` objects, which can represent regular files, directories, sockets, and symbolic variants.

### System Call Emulation

System calls are implemented as methods prefixed with `sys_` on the `Linux` class. The platform supports over 100 Linux system calls, including file operations, socket operations, process management, and more. Unimplemented system calls are handled by the `SyscallStubs` class.

```mermaid
sequenceDiagram
    participant Program
    participant LinuxPlatform
    participant FdTable
    participant FileSystem
    
    Program->>LinuxPlatform: Execute syscall (e.g., open)
    LinuxPlatform->>LinuxPlatform: sys_open()
    LinuxPlatform->>FileSystem: Open file
    FileSystem-->>LinuxPlatform: File handle
    LinuxPlatform->>FdTable: Add entry
    FdTable-->>LinuxPlatform: File descriptor
    LinuxPlatform-->>Program: Return file descriptor
```

Sources: [manticore/platforms/linux.py:945-1162](), [manticore/platforms/linux.py:173-225](), [manticore/platforms/linux.py:231-308](), [manticore/platforms/linux_syscall_stubs.py:11-56]()

## EVM Platform

The EVM (Ethereum Virtual Machine) platform provides symbolic execution capabilities for Ethereum smart contracts. It is implemented in the `EVM` class in [manticore/platforms/evm.py]().

### Architecture

The EVM platform consists of these key components:

1. **Bytecode Execution**: Executes EVM instructions with symbolic state
2. **Account Management**: Manages contract and user accounts, their balances, and storage
3. **Transaction Processing**: Handles contract creation and message calls
4. **Gas Calculation**: Models gas consumption (can be configured to different modes)

```mermaid
graph TD
    subgraph "EVM Platform Architecture"
        EVMPlatform["EVM Class"] --> Memory["EVM Memory"]
        EVMPlatform --> Stack["EVM Stack"]
        EVMPlatform --> Storage["EVM Storage"]
        
        EVMPlatform --> Transaction["Transaction"]
        Transaction --> Accounts["Account Management"]
        
        EVMPlatform --> GasCalculation["Gas Calculation"]
        EVMPlatform --> Bytecode["Bytecode Execution"]
        
        Bytecode --> Instructions["EVM Instructions"]
        Bytecode --> EventSystem["Event System"]
    end
```

### Transaction Model

The EVM platform models Ethereum transactions through the `Transaction` class, which represents both external transactions initiated by users and internal message calls between contracts. It tracks transaction parameters like gas, value, sender, recipient, and execution results.

### Gas Handling

The EVM platform supports different modes for gas calculation, from pedantic (fully faithful) to optimistic or ignored, allowing users to balance between execution fidelity and analysis performance.

```mermaid
sequenceDiagram
    participant User
    participant ManticoreEVM
    participant EVMPlatform
    participant Accounts
    participant SMTSolver
    
    User->>ManticoreEVM: create_contract(source)
    ManticoreEVM->>EVMPlatform: execute_transaction(CREATE)
    EVMPlatform->>Accounts: create_account()
    EVMPlatform->>EVMPlatform: execute_bytecode()
    
    loop Symbolic Execution
        EVMPlatform->>EVMPlatform: execute_instruction()
        EVMPlatform->>SMTSolver: solve constraints
        alt Path fork
            SMTSolver-->>EVMPlatform: Multiple solutions
            EVMPlatform->>EVMPlatform: Fork state
        end
    end
    
    EVMPlatform-->>ManticoreEVM: Contract created
    ManticoreEVM-->>User: Contract account
```

Sources: [manticore/platforms/evm.py:641-757](), [manticore/platforms/evm.py:141-198](), [manticore/ethereum/manticore.py:100-175]()

## WASM Platform

The WASM (WebAssembly) platform provides symbolic execution capabilities for WebAssembly modules. Although this platform is mentioned in the documentation and setup files, its implementation details are not fully covered in the provided files.

### Architecture

Based on the available information, the WASM platform likely consists of:

1. **Module Loading**: Loads and parses WebAssembly modules
2. **Function Execution**: Executes WebAssembly functions with symbolic inputs
3. **Memory Management**: Manages WebAssembly linear memory
4. **Type System**: Handles WebAssembly's type system for symbolic execution

```mermaid
graph TD
    subgraph "WASM Platform Architecture"
        WASMPlatform["ManticoreWASM Class"] --> ModuleLoader["Module Loader"]
        WASMPlatform --> FunctionExecutor["Function Executor"]
        WASMPlatform --> MemoryManager["Memory Manager"]
        
        ModuleLoader --> WASMModule["WASM Module"]
        FunctionExecutor --> Instructions["WASM Instructions"]
        MemoryManager --> LinearMemory["Linear Memory"]
    end
```

Sources: [README.md:196-225](), [setup.py:79]()

## Platform Selection and Initialization

Manticore selects the appropriate execution platform based on the type of input file:

1. **Solidity Files (.sol)** or **EVM Bytecode**: Uses the EVM platform via `ManticoreEVM`
2. **ELF Binaries**: Uses the Linux platform via `Manticore` (native)
3. **WASM Files (.wasm)**: Uses the WASM platform via `ManticoreWASM`

The platform initialization process typically involves:

1. Loading the program code
2. Setting up the initial state (memory, registers, accounts, etc.)
3. Configuring platform-specific settings
4. Starting the symbolic execution

```mermaid
flowchart TD
    Start["Manticore Initialization"] --> FileType{"Input File Type"}
    
    FileType -->|".sol or EVM bytecode"| EVM["Initialize EVM Platform"]
    FileType -->|"ELF binary"| Linux["Initialize Linux Platform"]
    FileType -->|".wasm"| WASM["Initialize WASM Platform"]
    
    EVM --> SetupEVM["Setup EVM State\n- Create accounts\n- Load bytecode\n- Set constraints"]
    Linux --> SetupLinux["Setup Linux State\n- Load ELF\n- Setup memory/CPU\n- Initialize FDs"]
    WASM --> SetupWASM["Setup WASM State\n- Load module\n- Setup memory\n- Initialize functions"]
    
    SetupEVM --> Execute["Begin Symbolic Execution"]
    SetupLinux --> Execute
    SetupWASM --> Execute
```

Sources: [manticore/ethereum/manticore.py:406-436](), [manticore/core/manticore.py:209-399](), [README.md:134-167]()

## Platform-Specific Features

Each platform provides specialized features tailored to its target environment:

### Linux Platform
- Process creation and forking
- File system emulation
- Network socket support
- Symbolic file and socket input
- System call hooking

### EVM Platform
- Smart contract creation and interaction
- Transaction modeling
- Gas calculation
- Blockchain state modeling
- ABI encoding/decoding

### WASM Platform
- WebAssembly function execution
- Symbolic argument generation
- Memory manipulation
- Type-safe interaction with WASM modules

## Platform Usage Examples

Each platform has different usage patterns, reflecting the different analysis targets:

**Linux Platform (Native Binary Analysis)**
```python
from manticore.native import Manticore

# Initialize Manticore for a Linux binary
m = Manticore('./binary')

# Add a hook at a specific address
@m.hook(0x400ca0)
def hook(state):
    cpu = state.cpu
    print('Register value:', cpu.EAX)

# Run the analysis
m.run()
```

**EVM Platform (Smart Contract Analysis)**
```python
from manticore.ethereum import ManticoreEVM

# Initialize ManticoreEVM
m = ManticoreEVM()

# Create accounts
user_account = m.create_account(balance=10**18)
contract_account = m.solidity_create_contract('./contract.sol', owner=user_account)

# Make a symbolic input
symbolic_value = m.make_symbolic_value()
m.transaction(caller=user_account, address=contract_account, data=m.make_symbolic_buffer(320))

# Run the analysis
m.run()
```

**WASM Platform (WebAssembly Analysis)**
```python
from manticore.wasm import ManticoreWASM

# Initialize ManticoreWASM with a WASM module
m = ManticoreWASM("module.wasm")

# Create symbolic arguments
def arg_gen(state):
    arg = state.new_symbolic_value(32, "input")
    return [arg]

# Run a specific function with symbolic input
m.invoke_function("function_name", arg_gen)
```

Sources: [README.md:134-225]()

## Conclusion

Manticore's multiple execution platforms provide a flexible framework for symbolically analyzing different types of programs. Each platform implements a common interface while providing specialized functionality for its target environment, enabling the analysis of a wide range of software including Linux binaries, Ethereum smart contracts, and WebAssembly modules.

The platform abstraction allows Manticore to maintain a consistent API for common operations while accommodating the unique requirements of each execution environment. This architecture facilitates the addition of new platforms and the extension of existing ones to support new features and target types.

---

# Page: EVM (Ethereum Virtual Machine)

# EVM (Ethereum Virtual Machine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manticore/core/manticore.py](manticore/core/manticore.py)
- [manticore/ethereum/__init__.py](manticore/ethereum/__init__.py)
- [manticore/ethereum/abi.py](manticore/ethereum/abi.py)
- [manticore/ethereum/account.py](manticore/ethereum/account.py)
- [manticore/ethereum/detectors.py](manticore/ethereum/detectors.py)
- [manticore/ethereum/manticore.py](manticore/ethereum/manticore.py)
- [manticore/ethereum/solidity.py](manticore/ethereum/solidity.py)
- [manticore/platforms/evm.py](manticore/platforms/evm.py)
- [tests/ethereum/test_general.py](tests/ethereum/test_general.py)

</details>



This page describes Manticore's implementation of the Ethereum Virtual Machine (EVM), which enables symbolic execution of Ethereum smart contracts. For information about other execution platforms supported by Manticore, see [Execution Platforms](#3).

## Purpose and Role

The EVM implementation in Manticore is a symbolic execution engine for Ethereum smart contracts. It's designed to:

1. Execute EVM bytecode instructions with concrete and symbolic values
2. Support symbolic state exploration for vulnerability discovery
3. Enable comprehensive smart contract analysis
4. Provide a foundation for transaction simulation and property verification

Sources: [manticore/platforms/evm.py:1-1](), [manticore/ethereum/manticore.py:101-124]()

## Architecture Overview

The EVM implementation in Manticore consists of several key components working together to provide symbolic execution capabilities for Ethereum smart contracts.

```mermaid
graph TD
    subgraph "Core EVM Components"
        EVMClass["EVM Class"]
        EVMWorld["EVMWorld"]
        Transaction["Transaction"]
        
        EVMClass -->|"contains"| Memory["Memory (symbolic array)"]
        EVMClass -->|"contains"| Stack["Stack"]
        EVMClass -->|"references"| EVMWorld
        EVMClass -->|"executes"| Bytecode["Contract Bytecode"]
        EVMClass -->|"tracks"| GasRemaining["Gas Remaining"]
    end
    
    subgraph "Integration Points"
        ManticoreEVM["ManticoreEVM"]
        Detectors["Vulnerability Detectors"]
        ABI["ABI Interface"]
        Solver["SMT Solver"]
    end
    
    ManticoreEVM -->|"creates"| EVMWorld
    ManticoreEVM -->|"initiates"| Transaction
    EVMWorld -->|"instantiates"| EVMClass
    EVMClass -->|"solves constraints via"| Solver
    ManticoreEVM -->|"uses"| ABI
    ManticoreEVM -->|"registers"| Detectors
    Detectors -->|"analyze"| EVMClass
```

Sources: [manticore/platforms/evm.py:641-835](), [manticore/ethereum/manticore.py:406-417]()

## EVM State Representation

The EVM state in Manticore includes:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Stack | LIFO structure for operations (max 1024 items) | Array in `EVM` class |
| Memory | Byte-addressable array for temporary storage | Symbolic array in `EVM` class |
| Storage | Persistent contract storage | Maintained in `EVMWorld` |
| Program Counter (PC) | Current instruction pointer | Property in `EVM` class |
| Gas | Remaining computational resource | 512-bit value in `EVM` class |

Sources: [manticore/platforms/evm.py:790-830]()

## Symbolic Execution Model

Manticore's EVM enables symbolic execution through:

```mermaid
flowchart TD
    subgraph "Symbolic Execution Flow"
        Start["Contract Invocation"] -->|"with symbolic inputs"| Execution["EVM Execution"]
        Execution -->|"encounter symbolic branch"| Branch{"Symbolic Branch Point"}
        Branch -->|"condition = True"| TruePath["Execute True Path"]
        Branch -->|"condition = False"| FalsePath["Execute False Path"] 
        TruePath --> NewStates1["Generate New State"]
        FalsePath --> NewStates2["Generate New State"]
        NewStates1 --> EndPoints["Terminal States"]
        NewStates2 --> EndPoints
        EndPoints -->|"solve constraints"| TestCases["Generate Test Cases"]
    end
    
    subgraph "Key EVM Functions"
        fork["_fork()"]
        execute["JUMPI, CALL, etc."]
        solve["SMT Solver"]
    end
    
    Branch -.->|"implemented by"| fork
    Execution -.->|"uses"| execute
    EndPoints -.->|"uses"| solve
```

Sources: [manticore/platforms/evm.py:983-1031](), [manticore/platforms/evm.py:483-516]()

## Transaction Handling

The EVM implementation includes a comprehensive transaction model that captures all aspects of Ethereum transactions:

### Transaction Class

```mermaid
classDiagram
    class Transaction {
        +sort: str (CREATE, CALL, etc.)
        +address: int
        +price: int
        +data: bytes/symbolic array
        +caller: int
        +value: int/BitVec
        +depth: int
        +gas: int/BitVec
        +_return_data: bytes/symbolic array
        +_result: str
        +_used_gas: int/BitVec
        +set_result(result, return_data, used_gas)
        +return_value: int
        +is_human: bool
    }
    
    Transaction --> ManticoreEVM: "used by"
    Transaction --> EVM: "executed in"
```

Sources: [manticore/platforms/evm.py:141-447]()

## Gas Handling

Manticore's EVM implementation supports configurable gas handling modes to balance analysis precision and performance:

| Mode | Description |
|------|-------------|
| `pedantic` | Faithful gas accounting and checking at instruction level |
| `complete` | Gas checked at basic block limits |
| `concrete` | Concretizes symbolic gas values |
| `optimistic` | Assumes sufficient gas when possible |
| `pessimistic` | Assumes insufficient gas when possible |
| `ignore` | Does not track gas consumption |

Sources: [manticore/platforms/evm.py:44-55](), [manticore/platforms/evm.py:70-81](), [manticore/platforms/evm.py:934-1092]()

## Instruction Execution

The EVM implements the complete Ethereum instruction set. Instruction execution follows this pattern:

```mermaid
sequenceDiagram
    participant VM as "EVM"
    participant Stack
    participant Memory
    participant Storage
    participant World as "EVMWorld"
    
    VM->>VM: Fetch instruction at PC
    VM->>VM: Calculate gas cost
    
    alt Stack instruction
        VM->>Stack: Push/Pop values
    else Memory instruction
        VM->>Memory: Read/Write memory
        VM->>VM: Allocate memory if needed
    else Storage instruction
        VM->>World: Read/Write storage
    else Control flow
        VM->>VM: Update PC
        Note over VM: May fork state if symbolic condition
    end
    
    VM->>VM: Consume gas
    VM->>VM: Update PC to next instruction
```

Sources: [manticore/platforms/evm.py:983-1031](), [manticore/platforms/evm.py:1058-1071]()

## Integration with ManticoreEVM

The `ManticoreEVM` class provides a high-level interface to Manticore's EVM implementation:

### Key Components

```mermaid
graph TD
    subgraph "ManticoreEVM Interface"
        API["Python API"]
        ContractCreation["Contract Creation"]
        TransactionExecution["Transaction Execution"]
        DetectorSystem["Vulnerability Detectors"]
    end
    
    API -->|"exposes"| ContractCreation
    API -->|"exposes"| TransactionExecution
    API -->|"integrates"| DetectorSystem
    
    ContractCreation -->|"uses"| solidity_create_contract["solidity_create_contract()"]
    ContractCreation -->|"uses"| create_contract["create_contract()"]
    TransactionExecution -->|"uses"| transaction["transaction()"]
    
    solidity_create_contract -->|"compiles via"| CryticCompile["CryticCompile"]
    solidity_create_contract -->|"creates"| EVMContract["EVMContract"]
    
    transaction -->|"initiates in"| EVMWorld["EVMWorld"]
    EVMWorld -->|"uses"| EVM["EVM"]
```

Sources: [manticore/ethereum/manticore.py:100-175](), [manticore/ethereum/manticore.py:541-736]()

## Contract Analysis Capabilities

Manticore's EVM implementation enables various types of smart contract analysis:

1. **Vulnerability detection** - Using built-in detectors for issues like integer overflow, reentrancy, etc.
2. **Property verification** - Checking that contracts satisfy specified properties
3. **Test generation** - Creating concrete test cases for different execution paths
4. **Coverage analysis** - Measuring which parts of a contract are executed

Sources: [manticore/ethereum/detectors.py:21-35](), [manticore/ethereum/manticore.py:427-440]()

## ABI Handling

The EVM implementation includes robust ABI (Application Binary Interface) handling for encoding and decoding transaction data:

```mermaid
graph TD
    subgraph "ABI Functions"
        serialize["ABI.serialize()"]
        deserialize["ABI.deserialize()"]
        function_call["ABI.function_call()"]
        function_selector["ABI.function_selector()"]
    end
    
    serialize -->|"encodes"| Parameters["Function Parameters"]
    deserialize -->|"decodes"| CallData["Transaction Call Data"]
    function_call -->|"creates"| TransactionData["Complete Transaction Data"]
    function_selector -->|"creates"| FunctionID["4-byte Function ID"]
    
    subgraph "Contract Interaction"
        EVMContract["EVMContract"]
        ManticoreEVM["ManticoreEVM"]
    end
    
    EVMContract -->|"uses"| function_call
    EVMContract -->|"uses"| function_selector
    ManticoreEVM -->|"uses"| serialize
    ManticoreEVM -->|"uses"| deserialize
```

Sources: [manticore/ethereum/abi.py:23-392](), [manticore/ethereum/account.py:56-154]()

## EVM Events and Hooks

The EVM implementation provides an event system for monitoring and customizing execution:

| Event | Description |
|-------|-------------|
| `evm_execute_instruction` | Fired when an instruction is executed |
| `evm_read_storage` | Fired when contract storage is read |
| `evm_write_storage` | Fired when contract storage is written |
| `evm_read_memory` | Fired when EVM memory is read |
| `evm_write_memory` | Fired when EVM memory is written |
| `evm_read_code` | Fired when contract code is read |
| `evm_write_code` | Fired when contract code is written |

Sources: [manticore/platforms/evm.py:651-662]()

## Exception Handling

The EVM implementation includes a comprehensive exception system for handling different error conditions:

| Exception | Description |
|-----------|-------------|
| `EVMException` | Base exception for all EVM errors |
| `ConcretizeArgument` | Raised when a symbolic argument needs to be concretized |
| `ConcretizeFee` | Raised when a symbolic gas fee needs to be concretized |
| `ConcretizeGas` | Raised when symbolic gas needs to be concretized |
| `StartTx` | Raised when a new transaction is started |
| `EndTx` | Raised when a transaction ends |
| `Throw` | Raised for THROW operations |
| `InvalidOpcode` | Raised for invalid opcodes |
| `StackOverflow` | Raised when stack exceeds 1024 items |
| `StackUnderflow` | Raised when popping from an empty stack |
| `NotEnoughGas` | Raised when there's insufficient gas |

Sources: [manticore/platforms/evm.py:451-577]()

## Conclusion

Manticore's EVM implementation provides a powerful platform for analyzing Ethereum smart contracts through symbolic execution. By supporting both concrete and symbolic values, it enables comprehensive contract analysis, finding vulnerabilities and edge cases that might be missed by traditional testing approaches.

---

# Page: Linux Platform

# Linux Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [manticore/native/cpu/cpufactory.py](manticore/native/cpu/cpufactory.py)
- [manticore/native/plugins.py](manticore/native/plugins.py)
- [manticore/platforms/linux.py](manticore/platforms/linux.py)
- [manticore/platforms/linux_syscall_stubs.py](manticore/platforms/linux_syscall_stubs.py)
- [manticore/platforms/linux_syscalls.py](manticore/platforms/linux_syscalls.py)
- [manticore/utils/fallback_emulator.py](manticore/utils/fallback_emulator.py)
- [scripts/extract_syscalls.py](scripts/extract_syscalls.py)
- [tests/native/binaries/epoll](tests/native/binaries/epoll)
- [tests/native/binaries/epoll.c](tests/native/binaries/epoll.c)
- [tests/native/test_linux.py](tests/native/test_linux.py)
- [tests/native/test_syscalls.py](tests/native/test_syscalls.py)

</details>



The Linux Platform in Manticore provides a simulated Linux operating system environment for symbolic execution of binary programs. It implements core Linux functionality including system calls, file operations, memory management, and process emulation, enabling the analysis of Linux ELF binaries. This component bridges the CPU emulation layer and the symbolic execution engine, intercepting and handling system calls during binary execution.

For information about CPU emulation in Manticore, see [CPU Emulation](#3.3).

## Architecture

The Linux Platform is implemented as a class hierarchy with `Linux` as the main class. It integrates with other Manticore components to provide a complete execution environment for Linux binaries.

```mermaid
graph TD
    subgraph "Platform Integration"
        ManticoreBase["ManticoreBase"]
        Platform["Platform (Abstract)"]
        Linux["Linux"]
        SLinux["SLinux (Symbolic)"]
        
        ManticoreBase --> Platform
        Platform --> Linux
        Linux --> SLinux
    end

    subgraph "CPU Integration"
        Linux --> CPUFactory["CpuFactory"]
        CPUFactory --> X86CPU["X86 CPU"]
        CPUFactory --> ARMCPU["ARM CPU"]
        CPUFactory --> AArch64CPU["AArch64 CPU"]
    end

    subgraph "System Call Handling"
        Linux --> SyscallStubs["SyscallStubs"]
        Linux --> LinuxSyscalls["linux_syscalls.py"]
    end
```

Sources: [manticore/platforms/linux.py:944-1120](manticore/platforms/linux.py:944-1120), [manticore/native/cpu/cpufactory.py:1-49]()

## Key Components

### File System Emulation

The Linux Platform implements a file system emulation through a hierarchy of classes that represent different types of file descriptors. This allows binaries to perform file operations during symbolic execution.

```mermaid
classDiagram
    class FdLike {
        <<interface>>
        +read(size: int)
        +write(buf): int
        +close(): None
        +seek(offset, whence): int
        +ioctl(request, argp): int
        +stat(): StatResult
        +poll(): int
        +closed: bool
    }
    
    class File {
        +file: IO
        +read(size): bytes
        +write(buf): int
        +close(): None
    }
    
    class SymbolicFile {
        +constraints
        +array: ArrayProxy
        +max_size: int
        +read(count): List
        +write(data): None
    }
    
    class Socket {
        +buffer: Deque
        +peer: Socket
        +net: bool
        +read(size): List
        +write(buf): int
    }
    
    class SymbolicSocket {
        +symb_name: str
        +max_recv_symbolic: int
        +_symb_len: Optional[int]
        +receive(size): Union[ArrayProxy, List]
    }
    
    FdLike <|-- File
    FdLike <|-- Socket
    File <|-- SymbolicFile
    Socket <|-- SymbolicSocket
```

Sources: [manticore/platforms/linux.py:173-942](manticore/platforms/linux.py:173-942)

### File Descriptor Table

The `FdTable` class manages file descriptors and their associated `FdLike` objects, providing the core functionality for file descriptor operations.

```mermaid
classDiagram
    class FdTable {
        -_mapping: Dict[int, FdTableEntry]
        +max_fd(): Optional[int]
        +entries(): Iterable[FdTableEntry]
        +has_entry(fd: int): bool
        +add_entry(f: FdLike): int
        +add_entry_at(f: FdLike, fd: int): None
        +remove_entry(fd: int): None
        +get_fdlike(fd: int): FdLike
        +get_rwaiters(fd: int): Set[int]
        +get_twaiters(fd: int): Set[int]
    }
    
    class FdTableEntry {
        +fdlike: FdLike
        +rwaiters: Set[int]
        +twaiters: Set[int]
    }
    
    FdTable -- FdTableEntry
```

Sources: [manticore/platforms/linux.py:231-307](manticore/platforms/linux.py:231-307)

### System Call Implementation

The Linux Platform implements system calls as methods of the `Linux` class with names like `sys_read`, `sys_write`, etc. These methods handle the operations requested by the binary and interact with the file descriptor table, memory, and other components.

```mermaid
sequenceDiagram
    participant Binary
    participant CPU
    participant SyscallABI
    participant Linux
    participant FdTable
    
    Binary->>CPU: Execute syscall instruction
    CPU->>SyscallABI: Process syscall
    SyscallABI->>Linux: syscall()
    Linux->>Linux: Determine syscall number
    Linux->>Linux: Call sys_X handler method
    Linux->>FdTable: Perform file operation
    FdTable-->>Linux: Return operation result
    Linux-->>SyscallABI: Return syscall result
    SyscallABI-->>CPU: Update registers
    CPU-->>Binary: Resume execution
```

Sources: [manticore/platforms/linux.py:1122-1170](manticore/platforms/linux.py:1122-1170), [manticore/platforms/linux_syscalls.py:1-370](manticore/platforms/linux_syscalls.py:1-370)

## Symbolic Files and Sockets

A key feature of the Linux Platform is its support for symbolic input through `SymbolicFile` and `SymbolicSocket` classes. These classes introduce symbolic variables when read, enabling Manticore to explore different execution paths based on the binary's interaction with input.

```mermaid
graph TD
    subgraph "Symbolic Execution Flow"
        Binary["ELF Binary"] -->|"sys_read/sys_recv"| SymbolicInput
        SymbolicInput -->|"Creates symbolic variables"| Constraints
        Constraints -->|"Forking on conditions"| StateBranching
        StateBranching -->|"Multiple execution paths"| Binary
    end
    
    subgraph "Symbolic Input Sources"
        SymbolicInput["Symbolic Input"]
        SymbolicFile["SymbolicFile"]
        SymbolicSocket["SymbolicSocket"]
        
        SymbolicInput --- SymbolicFile
        SymbolicInput --- SymbolicSocket
    end
    
    subgraph "Constraint Management"
        Constraints["Constraint Set"]
        SMTSolver["SMT Solver"]
        
        Constraints --> SMTSolver
    end
```

Sources: [manticore/platforms/linux.py:550-942](manticore/platforms/linux.py:550-942), [tests/native/test_syscalls.py:406-461](tests/native/test_syscalls.py:406-461)

## Binary Loading and Execution

The Linux Platform loads ELF binaries, sets up the initial process state (including memory mappings, stack, arguments, and environment variables), and manages execution:

1. It parses the ELF file to determine architecture and entry point
2. It initializes the appropriate CPU for the architecture
3. It sets up the memory layout according to Linux conventions
4. It loads the program code and data into memory
5. It initializes standard file descriptors (stdin, stdout, stderr)
6. It prepares the stack with argv and envp
7. It begins execution at the entry point

```mermaid
graph TD
    Linux["Linux.__init__"] -->|"Load program"| LoadBinary["Load ELF binary"]
    LoadBinary --> InitCPU["_init_cpu"]
    InitCPU --> InitFDs["_init_std_fds"]
    InitFDs --> Execve["_execve"]
    Execve --> SetupMemory["Set up memory layout"]
    SetupMemory --> SetupStack["Setup stack with argv/envp"]
    SetupStack --> Ready["Ready for execution"]
```

Sources: [manticore/platforms/linux.py:958-1111](manticore/platforms/linux.py:958-1111)

## System Call Interception

The Linux Platform intercepts system calls made by the binary and dispatches them to the appropriate handler methods. This is a core aspect of the platform's functionality.

When a binary executes a system call instruction (e.g., `syscall` on x86_64), the CPU emulator transfers control to the Linux Platform's `syscall` method. This method determines the system call number from the CPU's registers and dispatches to the appropriate handler method.

The Linux Platform implements a wide range of system calls, including:

- File operations: `read`, `write`, `open`, `close`, `stat`, etc.
- Process management: `fork`, `execve`, `exit`, etc.
- Memory management: `brk`, `mmap`, `munmap`, etc.
- Network operations: `socket`, `connect`, `bind`, `accept`, etc.

When a system call is not implemented, the platform can be configured to either fail the call or simulate success through the `SyscallStubs` class.

Sources: [manticore/platforms/linux.py:1122-1170](manticore/platforms/linux.py:1122-1170), [manticore/platforms/linux_syscall_stubs.py:11-45](manticore/platforms/linux_syscall_stubs.py:11-45)

## Support for Multiple Architectures

The Linux Platform supports multiple CPU architectures, allowing it to analyze binaries for different platforms:

- x86 (32-bit)
- x86_64 (64-bit)
- ARM (32-bit)
- AArch64 (64-bit)

Each architecture has its own system call table and ABI (Application Binary Interface) implementation. The platform detects the architecture from the ELF binary and initializes the appropriate CPU emulator.

Sources: [manticore/native/cpu/cpufactory.py:14-49](manticore/native/cpu/cpufactory.py:14-49), [manticore/platforms/linux.py:1000-1005](manticore/platforms/linux.py:1000-1005)

## Symbolic Execution Capabilities

The Linux Platform enables symbolic execution of Linux binaries through several mechanisms:

1. **Symbolic Files**: Files whose contents can be symbolic variables, allowing exploration of different possible inputs
2. **Symbolic Sockets**: Network sockets that provide symbolic data, simulating different network inputs
3. **Symbolic System Call Arguments**: Support for symbolic arguments to system calls, enabling exploration of different system call behaviors
4. **Memory Management**: Coordination with the CPU's memory model to handle symbolic memory accesses

When a binary reads from a symbolic source, the read operation returns symbolic variables instead of concrete values. These symbolic variables can then be constrained by the program's execution paths. For example, if the program branches based on a byte read from a symbolic file, Manticore will fork the state and explore both execution paths.

Sources: [manticore/platforms/linux.py:550-674](manticore/platforms/linux.py:550-674), [manticore/platforms/linux.py:835-942](manticore/platforms/linux.py:835-942), [tests/native/test_syscalls.py:25-64](tests/native/test_syscalls.py:25-64)

## Usage Example

The Linux Platform is typically used through Manticore's high-level API. Here's a simplified example:

```python
from manticore.native import Manticore

# Create a Manticore instance for a Linux binary
m = Manticore('/path/to/binary', argv=['arg1', 'arg2'])

# Add a symbolic file for input
m.add_symbolic_file('input.txt')

# Add a hook to observe execution at a specific address
@m.hook(0x400c00)
def hook(state):
    # Access the Linux Platform
    platform = state.platform
    
    # Get file descriptor information
    fd = 3  # Assuming fd 3 is our symbolic file
    file = platform.fd_table.get_fdlike(fd)
    
    # Examine CPU state
    print(f"PC: {state.cpu.PC:#x}")
    print(f"Registers: {state.cpu.registers}")

# Run the analysis
m.run()
```

Sources: [tests/native/test_linux.py:425-444](tests/native/test_linux.py:425-444)

## Summary

The Linux Platform in Manticore is a critical component that enables symbolic execution of Linux binaries. By providing a simulated Linux environment, it allows Manticore to analyze how binaries behave under different inputs and execution conditions. This capability is essential for tasks such as vulnerability discovery, understanding program behavior, and generating test cases.

The platform's support for symbolic files, sockets, and system call arguments makes it a powerful tool for comprehensive program analysis, while its modular design allows for extension and customization to handle a wide range of analysis scenarios.

Sources: [manticore/platforms/linux.py:944-1170](manticore/platforms/linux.py:944-1170)

---

# Page: CPU Emulation

# CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manticore/native/cpu/aarch64.py](manticore/native/cpu/aarch64.py)
- [manticore/native/cpu/abstractcpu.py](manticore/native/cpu/abstractcpu.py)
- [manticore/native/cpu/arm.py](manticore/native/cpu/arm.py)
- [manticore/native/cpu/bitwise.py](manticore/native/cpu/bitwise.py)
- [manticore/native/cpu/register.py](manticore/native/cpu/register.py)
- [manticore/native/cpu/x86.py](manticore/native/cpu/x86.py)
- [manticore/native/memory.py](manticore/native/memory.py)
- [manticore/utils/emulate.py](manticore/utils/emulate.py)
- [tests/native/binaries/rusticorn](tests/native/binaries/rusticorn)
- [tests/native/test_aarch64cpu.py](tests/native/test_aarch64cpu.py)
- [tests/native/test_aarch64rf.py](tests/native/test_aarch64rf.py)
- [tests/native/test_armv7cpu.py](tests/native/test_armv7cpu.py)
- [tests/native/test_armv7unicorn.py](tests/native/test_armv7unicorn.py)
- [tests/native/test_register.py](tests/native/test_register.py)
- [tests/native/test_unicorn_concrete.py](tests/native/test_unicorn_concrete.py)
- [tests/native/test_x86.py](tests/native/test_x86.py)

</details>



This page explains how Manticore emulates different CPU architectures, allowing it to execute and analyze binary code during symbolic execution. For memory management details, see [Memory Management](#3.2), and for specific platform implementations like EVM, see [Execution Platforms](#3).

## Overview

Manticore's CPU emulation system is responsible for modeling the behavior of different processor architectures. It provides a framework for:

1. Executing instructions (both concretely and symbolically)
2. Managing CPU state (registers, flags)
3. Interacting with memory
4. Switching between symbolic and concrete execution modes

The CPU emulation architecture follows an object-oriented design with an abstract base `Cpu` class and architecture-specific implementations for x86/AMD64, ARM, and AArch64.

## CPU Architecture

The CPU emulation system is built around these key components:

```mermaid
classDiagram
    class Cpu {
        <<abstract>>
        +RegisterFile regfile
        +Memory memory
        +execute()
        +read_register()
        +write_register()
        +read_int()
        +write_int()
        +decode_instruction()
        +emulate_until()
    }
    
    class X86Cpu {
        +canonicalize_instruction_name()
        +instruction implementations
    }
    
    class Armv7Cpu {
        +canonicalize_instruction_name()
        +instruction implementations
    }
    
    class Aarch64Cpu {
        +canonicalize_instruction_name()
        +instruction implementations
    }
    
    class RegisterFile {
        <<abstract>>
        +read()
        +write()
        +all_registers
        +canonical_registers
    }
    
    class Operand {
        <<abstract>>
        +type
        +size
        +read()
        +write()
    }
    
    class ConcreteUnicornEmulator {
        +emulate()
        +sync_unicorn_to_manticore()
    }
    
    Cpu <|-- X86Cpu
    Cpu <|-- Armv7Cpu
    Cpu <|-- Aarch64Cpu
    
    Cpu *-- RegisterFile
    Cpu o-- ConcreteUnicornEmulator
    
    Cpu --> Operand: uses
    
    Memory <-- Cpu: accesses
```

Sources: [manticore/native/cpu/abstractcpu.py:498-1150](), [manticore/native/cpu/x86.py:852-1123](), [manticore/native/cpu/arm.py:180-1100](), [manticore/native/cpu/aarch64.py:280-390]()

### Abstract CPU Base Class

The abstract `Cpu` class (defined in `abstractcpu.py`) serves as the foundation for all architecture-specific implementations. It defines the interface for CPU operations:

```mermaid
classDiagram
    class Cpu {
        <<abstract>>
        +RegisterFile regfile
        +Memory memory
        +PC: program counter
        +SP: stack pointer
        +execute()
        +decode_instruction()
        +read_register(reg)
        +write_register(reg, value)
        +read_int(addr, size)
        +write_int(addr, value, size)
        +read_bytes(addr, size)
        +write_bytes(addr, data)
        +push_int(value)
        +pop_int()
        +emulate_until(target)
    }
    
    class Eventful {
        +_publish(event, *args)
        +subscribe(event, callback)
    }
    
    Eventful <|-- Cpu
```

Sources: [manticore/native/cpu/abstractcpu.py:498-585](), [manticore/native/cpu/abstractcpu.py:601-629](), [manticore/native/cpu/abstractcpu.py:702-878]()

Key features of the abstract CPU:

1. **Event System**: CPUs can publish events like `read_register`, `write_memory`, etc., allowing subscribers to monitor CPU operations.
2. **Register Access**: Standardized methods to read/write registers.
3. **Memory Access**: Methods to read/write memory at different granularities.
4. **Instruction Execution**: Methods to decode and execute instructions.
5. **Stack Operations**: Helper methods for stack manipulation.
6. **Unicorn Integration**: Support for concrete execution via Unicorn emulator.

## Register System

The register system consists of:

1. The abstract `RegisterFile` class, which defines the interface for register access.
2. Architecture-specific implementations (e.g., `AMD64RegFile`, `Armv7RegisterFile`, `Aarch64RegisterFile`).
3. Individual `Register` objects that store register values.

```mermaid
classDiagram
    class RegisterFile {
        <<abstract>>
        +read(register): value
        +write(register, value)
        +all_registers: list
        +canonical_registers: list
    }
    
    class AMD64RegFile {
        -_table: register definitions
        -_registers: register values
        -_aliases: register aliases
        +read(register): value
        +write(register, value)
    }
    
    class Register {
        +width: bit size
        +value: stored value
        +read(): value
        +write(val)
    }
    
    RegisterFile <|-- AMD64RegFile
    AMD64RegFile o-- Register
```

Sources: [manticore/native/cpu/abstractcpu.py:214-276](), [manticore/native/cpu/x86.py:147-769](), [manticore/native/cpu/register.py:6-33]()

The `RegisterFile` handles the complexities of CPU registers, including:

1. **Register Aliases**: Mapping alternative names to registers (e.g., `PC` → `RIP` in x86-64).
2. **Register Dependencies**: Managing how writing to one register affects others (e.g., writing to `EAX` affects `RAX`).
3. **Special Registers**: Handling CPU flags and other special registers.

## Instruction Operands

Instructions operate on operands, which can be registers, memory locations, or immediate values. The `Operand` class provides a consistent interface for accessing these different types of operands.

```mermaid
classDiagram
    class Operand {
        <<abstract>>
        +cpu: Cpu
        +op: instruction operand
        +type: operand type
        +size: operand size
        +read(): value
        +write(value)
    }
    
    class AMD64Operand {
        +type: "register"|"memory"|"immediate"
        +size: bit size
        +read(): value
        +write(value)
        +address(): memory address
    }
    
    Operand <|-- AMD64Operand
```

Sources: [manticore/native/cpu/abstractcpu.py:121-211](), [manticore/native/cpu/x86.py:772-842]()

The operand system abstracts away the details of different operand types, allowing instruction implementations to work with them uniformly.

## Instruction Execution

The CPU emulation system follows this execution flow:

```mermaid
sequenceDiagram
    participant Executor
    participant CPU
    participant Instruction
    participant RegisterFile
    participant Memory
    
    Executor->>CPU: execute()
    CPU->>CPU: get current PC
    CPU->>CPU: decode_instruction(PC)
    
    alt Symbolic condition
        CPU->>CPU: fork state or concretize
    else Concrete condition
        CPU->>CPU: determine if instruction should execute
        
        alt Should execute
            CPU->>CPU: get instruction implementation
            
            alt Concrete execution (Unicorn)
                CPU->>CPU: emulate(instruction)
            else Symbolic execution
                CPU->>CPU: execute instruction implementation
                CPU->>RegisterFile: read/write registers
                CPU->>Memory: read/write memory
            end
        end
    end
    
    CPU->>CPU: update PC
    CPU-->>Executor: return
```

Sources: [manticore/native/cpu/abstractcpu.py:1010-1073]()

The key steps in instruction execution are:

1. **Fetch**: Read instruction bytes from memory.
2. **Decode**: Interpret the instruction bytes.
3. **Execute**: Perform the instruction's operations.
4. **Update PC**: Move to the next instruction.

## Concrete Execution with Unicorn

For performance reasons, Manticore can switch to concrete execution using the Unicorn emulator when dealing with concrete values.

```mermaid
classDiagram
    class Cpu {
        +emulate_until(target_addr)
        +concrete: bool
    }
    
    class ConcreteUnicornEmulator {
        +emu: Unicorn instance
        +emulate(instruction)
        +load_state_from_manticore()
        +sync_unicorn_to_manticore()
        +write_back_memory()
        +write_back_register()
    }
    
    Cpu o-- ConcreteUnicornEmulator
```

Sources: [manticore/utils/emulate.py:67-506](), [manticore/native/cpu/abstractcpu.py:683-696]()

The `ConcreteUnicornEmulator` class:

1. Provides methods to synchronize state between Manticore and Unicorn.
2. Handles Unicorn callbacks for memory accesses, system calls, etc.
3. Allows execution to run until a target address is reached.

This two-way synchronization allows Manticore to efficiently:
- Switch from symbolic to concrete execution for speed
- Switch back to symbolic execution when needed (e.g., when encountering symbolic data or a system call)

## Architecture-Specific Implementations

Manticore supports multiple CPU architectures through specialized implementations:

### X86/AMD64 CPU

The `X86Cpu` class implements x86 and AMD64 instructions. It handles:
- x86-specific instruction semantics
- x86 calling conventions
- x86 system calls

Sources: [manticore/native/cpu/x86.py:852-1123]()

### ARM CPUs

Two implementations handle ARM architectures:
- `Armv7Cpu`: 32-bit ARM instructions
- `Aarch64Cpu`: 64-bit ARM (AArch64) instructions

These implementations handle ARM-specific features like:
- Conditional execution
- Different instruction modes (ARM/Thumb)
- ARM system calls

Sources: [manticore/native/cpu/arm.py:180-1100](), [manticore/native/cpu/aarch64.py:280-390]()

## Putting It All Together

The CPU emulation system plays a crucial role in Manticore's architecture:

```mermaid
flowchart TB
    subgraph "CPU Emulation"
        AbstractCpu["Abstract CPU"]
        X86Cpu["X86/AMD64 CPU"]
        ArmCpu["ARM CPU"]
        Aarch64Cpu["AArch64 CPU"]
        RegisterFile["Register File"]
        ConcreteExec["Concrete Execution<br>(Unicorn)"]
        
        AbstractCpu --- X86Cpu & ArmCpu & Aarch64Cpu
        X86Cpu & ArmCpu & Aarch64Cpu --- RegisterFile
        X86Cpu & ArmCpu & Aarch64Cpu --- ConcreteExec
    end
    
    Memory["Memory System"] --- AbstractCpu
    
    subgraph "Higher Level"
        Platform["Platform (Linux/Windows)"]
        State["Execution State"]
        Executor["Symbolic Executor"]
    end
    
    Platform --- X86Cpu & ArmCpu & Aarch64Cpu
    State --- Platform
    Executor --- State
    
    subgraph "Analysis"
        Plugins["Plugin System"]
    end
    
    Plugins --- Executor
```

Sources: [manticore/native/cpu/abstractcpu.py:498-1150](), [manticore/native/cpu/x86.py:852-1123](), [manticore/native/cpu/arm.py:180-1100](), [manticore/native/cpu/aarch64.py:280-390]()

## Key Takeaways

1. Manticore's CPU emulation provides a flexible framework for executing instructions on different architectures.
2. The abstract `Cpu` class defines common operations, while architecture-specific implementations handle the details.
3. The system supports both symbolic execution (for exploring program paths) and concrete execution (for performance).
4. The register and operand systems abstract away architecture-specific details.
5. Integration with the Unicorn emulator allows for efficient execution of concrete code.

This architecture allows Manticore to analyze binaries across different platforms while maintaining the ability to reason about symbolic values and explore multiple execution paths.

---

# Page: WASM Support

# WASM Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manticore/platforms/wasm.py](manticore/platforms/wasm.py)
- [manticore/wasm/executor.py](manticore/wasm/executor.py)
- [manticore/wasm/manticore.py](manticore/wasm/manticore.py)
- [manticore/wasm/structure.py](manticore/wasm/structure.py)
- [tests/wasm/generate_tests.sh](tests/wasm/generate_tests.sh)
- [tests/wasm_sym/generate_symbolic_tests.sh](tests/wasm_sym/generate_symbolic_tests.sh)

</details>



## Introduction

This document details Manticore's support for analyzing WebAssembly (WASM) modules through symbolic execution. WebAssembly is a binary instruction format designed as a portable compilation target for high-level languages, enabling deployment on the web. Manticore's WASM support allows for symbolic execution of WASM binaries, enabling security analysis similar to what Manticore provides for EVM and native binaries.

For information about other execution platforms in Manticore, see [Execution Platforms](#3) and for CPU emulation details, see [CPU Emulation](#3.3).

Sources: [manticore/wasm/manticore.py:15-22](), [manticore/platforms/wasm.py:1-5]()

## WASM Platform Architecture

The WASM support in Manticore follows the WebAssembly specification closely, implementing the core components needed for symbolic execution of WASM binaries.

```mermaid
flowchart TD
    subgraph "User API"
        ManticoreWASM["ManticoreWASM"] --> ManticoreBase["ManticoreBase"]
        ManticoreWASM --> |"invoke(), run()"| WASMWorld
    end
    
    subgraph "Platform Implementation"
        WASMWorld["WASMWorld"] --> |"extends"| Platform["Platform"]
        WASMWorld --> |"manages"| Store["Store"]
        WASMWorld --> |"manages"| Stack["Stack"]
        WASMWorld --> |"instantiates"| ModuleInstance["ModuleInstance"]
    end
    
    subgraph "WASM Execution"
        ModuleInstance --> |"executes"| Instruction["Instructions"]
        Executor["Executor"] --> |"implements"| Instruction
        Store --> |"contains"| FuncsTablesMemsGlobals["Functions, Tables, Memory, Globals"]
        Module["Module"] --> |"loaded from"| WASMBinary["WASM Binary"]
        ModuleInstance --> |"instantiates"| Module
    end
    
    subgraph "Symbolic Execution"
        WASMState["State"] --> |"contains"| ConstraintSet["ConstraintSet"]
        WASMState --> |"uses"| WASMWorld
        Instruction --> |"may create"| SymbolicValues["Symbolic Values"]
        SymbolicValues --> |"solved by"| SMTSolver["SMT Solver"]
    end
```

Sources: [manticore/wasm/manticore.py:15-22](), [manticore/platforms/wasm.py:36-43](), [manticore/wasm/structure.py:738-798]()

## Core Components

Manticore's WASM support consists of several key components that work together to enable symbolic execution of WebAssembly modules:

### 1. Module and ModuleInstance

The `Module` class represents a WebAssembly module loaded from a binary file, containing all its functions, tables, memories, globals, imports, and exports. The `ModuleInstance` is a runtime instance of a module that handles execution.

```mermaid
classDiagram
    class Module {
        +types: List[FunctionType]
        +funcs: List[Function]
        +tables: List[Table]
        +mems: List[Memory]
        +globals: List[Global]
        +elem: List[Elem]
        +data: List[Data]
        +imports: List[Import]
        +exports: List[Export]
        +load(filename): Module
    }
    
    class ModuleInstance {
        +types: List[FunctionType]
        +funcaddrs: List[FuncAddr]
        +tableaddrs: List[TableAddr]
        +memaddrs: List[MemAddr]
        +globaladdrs: List[GlobalAddr]
        +exports: List[ExportInst]
        +instantiate(store, module, extern_vals)
        +exec_instruction(store, stack)
        +invoke(stack, func_addr, store, args)
    }
    
    Module --> ModuleInstance: instantiates
```

Sources: [manticore/wasm/structure.py:269-339](), [manticore/wasm/structure.py:738-854]()

### 2. Store

The `Store` is a runtime structure that holds all runtime instances of functions, tables, memories, and globals. It acts as a heap for the WebAssembly execution.

```mermaid
classDiagram
    class Store {
        +funcs: List[ProtoFuncInst]
        +tables: List[TableInst]
        +mems: List[MemInst]
        +globals: List[GlobalInst]
    }
    
    class MemInst {
        +npages: int
        +max: Optional[U32]
        +read_int(base, size): int
        +write_int(base, expression, size)
        +read_bytes(base, size): List
        +write_bytes(base, data)
        +grow(n): bool
    }
    
    class TableInst {
        +elem: List[FuncElem]
        +max: Optional[U32]
    }
    
    class GlobalInst {
        +value: Value
        +mut: bool
    }
    
    Store o-- MemInst: contains
    Store o-- TableInst: contains
    Store o-- GlobalInst: contains
    Store o-- "FuncInst/HostFunc": contains
```

Sources: [manticore/wasm/structure.py:695-729](), [manticore/wasm/structure.py:519-524](), [manticore/wasm/structure.py:526-667](), [manticore/wasm/structure.py:670-681]()

### 3. Executor

The `Executor` class implements the execution semantics of WebAssembly instructions. It maps opcodes to their implementations and handles all non-control-flow instructions.

```mermaid
classDiagram
    class Executor {
        +_mapping: Dict[int, function]
        +dispatch(inst, store, stack)
        +unreachable(store, stack)
        +nop(store, stack)
        +i32_add(store, stack)
        +i32_sub(store, stack)
        +i32_mul(store, stack)
        +...
    }
    
    class ModuleInstance {
        +executor: Executor
        +exec_instruction(store, stack)
    }
    
    ModuleInstance --> Executor: uses
```

Sources: [manticore/wasm/executor.py:35-45](), [manticore/wasm/executor.py:48-221]()

### 4. WASMWorld

The `WASMWorld` class is the platform interface that Manticore uses to interact with WebAssembly. It manages the global environment for WASM execution, including modules, store, and stack.

```mermaid
classDiagram
    class WASMWorld {
        +store: Store
        +stack: Stack
        +modules: List[(Module, ModuleInstance)]
        +instantiate(env_import_dict, supplemental_env, exec_start, stub_missing)
        +invoke(name, argv, module)
        +register_module(name, filename_or_alias)
        +import_module(module_name, exec_start, stub_missing)
    }
    
    class Platform {
        +execute(current_state)
    }
    
    WASMWorld --|> Platform: extends
    WASMWorld o-- Store: contains
    WASMWorld o-- "Stack": contains
    WASMWorld o-- "(Module, ModuleInstance)": manages
```

Sources: [manticore/platforms/wasm.py:36-96](), [manticore/platforms/wasm.py:304-336]()

### 5. ManticoreWASM

The `ManticoreWASM` class is the main user interface for WASM symbolic execution. It extends `ManticoreBase` and provides methods for loading, invoking, and analyzing WebAssembly modules.

```mermaid
classDiagram
    class ManticoreBase {
        +run()
        +finalize()
    }
    
    class ManticoreWASM {
        +exported_functions: List[str]
        +invoke(name, argv_generator)
        +default_invoke(func_name)
        +collect_returns(n)
    }
    
    ManticoreWASM --|> ManticoreBase: extends
```

Sources: [manticore/wasm/manticore.py:15-22](), [manticore/wasm/manticore.py:43-103](), [manticore/wasm/manticore.py:125-155]()

## WASM Execution Model

Manticore executes WebAssembly modules by following these steps:

1. **Module Loading**: The WebAssembly binary is loaded and parsed into a `Module` object
2. **Instantiation**: The module is instantiated to create a `ModuleInstance`, resolving imports and initializing memory, globals, etc.
3. **Symbolic Execution**: The module's functions are executed with concrete or symbolic inputs
4. **State Management**: The execution may fork and create multiple states when symbolic conditions are encountered
5. **Result Analysis**: The resulting states are analyzed to generate test cases or find security issues

The execution of WASM instructions follows the WebAssembly specification's execution model, with extensions for symbolic values.

```mermaid
sequenceDiagram
    participant User
    participant ManticoreWASM
    participant WASMWorld
    participant Module
    participant ModuleInstance
    participant Store
    participant Executor
    
    User->>ManticoreWASM: create(path_to_wasm)
    ManticoreWASM->>WASMWorld: new(path_to_wasm)
    WASMWorld->>Module: load(path_to_wasm)
    ManticoreWASM->>WASMWorld: instantiate(imports)
    WASMWorld->>ModuleInstance: instantiate(store, module, imports)
    
    User->>ManticoreWASM: invoke(function_name, symbolic_args)
    ManticoreWASM->>WASMWorld: invoke(function_name, args)
    
    User->>ManticoreWASM: run()
    loop until termination
        ManticoreWASM->>WASMWorld: execute(state)
        WASMWorld->>ModuleInstance: exec_instruction(store, stack)
        ModuleInstance->>Executor: dispatch(instruction, store, stack)
        Executor-->>ModuleInstance: result (may fork state)
    end
    
    ManticoreWASM-->>User: test cases / results
```

Sources: [manticore/wasm/manticore.py:87-97](), [manticore/wasm/structure.py:862-956](), [manticore/platforms/wasm.py:380-400]()

## Memory Model

The WebAssembly memory model in Manticore is implemented by the `MemInst` class, which represents a linear memory instance. Memory in WASM is divided into pages of 65,536 bytes (64 KB) each.

```mermaid
classDiagram
    class MemInst {
        -_pages: Dict[int, List[int]]
        -_current_size: int
        +max: Optional[U32]
        +read_int(base, size): int
        +write_int(base, expression, size)
        +read_bytes(base, size): List
        +write_bytes(base, data)
        +grow(n): bool
    }
    
    class Store {
        +mems: List[MemInst]
    }
    
    Store o-- MemInst: contains
```

The memory model currently doesn't support symbolic indexing, although it can read and write symbolic values. This is noted as a TODO in the code and would be a potential area for future enhancement.

Sources: [manticore/wasm/structure.py:526-538](), [manticore/wasm/structure.py:592-668]()

## Using WASM Support

### Basic Usage

```python
# Create a ManticoreWASM instance with a WASM binary
m = ManticoreWASM("example.wasm")

# Optionally provide environment imports
m = ManticoreWASM("example.wasm", env={"print_i32": my_print_function})

# Invoke a specific function with arguments
m.invoke("example_function", lambda state: [state.new_symbolic_value(32, "input")])

# Or use the shorthand syntax
m.example_function(lambda state: [state.new_symbolic_value(32, "input")])

# Run the analysis
m.run()
```

### Handling Imports

WebAssembly modules can import functions, memories, tables, and globals from the environment. Manticore allows you to provide these imports through the `env` and `sup_env` parameters:

```python
# Provide environment functions
def env_function(state, value):
    return value * 2

m = ManticoreWASM("example.wasm", env={
    "env_function": env_function,
    "memory": some_memory_instance,
})

# For modules other than "env"
m = ManticoreWASM("example.wasm", sup_env={
    "other_module": {
        "some_function": some_function,
    }
})
```

If imports are not provided, Manticore can either stub them (returning zero values) or raise an error, depending on the `stub_missing` parameter.

Sources: [manticore/wasm/manticore.py:20-22](), [manticore/platforms/wasm.py:304-336]()

## Symbolic Execution of WASM

Manticore's WASM support enables symbolic execution of WebAssembly modules. It allows you to:

1. Provide symbolic inputs to functions
2. Explore different execution paths based on symbolic conditions
3. Generate test cases for each path
4. Find security vulnerabilities or verify correctness

```mermaid
flowchart TD
    subgraph "Symbolic Execution Flow"
        Start["Start"] --> Load["Load WASM Module"]
        Load --> Instantiate["Instantiate Module"]
        Instantiate --> InvokeWithSymbolic["Invoke Function with Symbolic Input"]
        InvokeWithSymbolic --> ExecuteInstruction["Execute Instruction"]
        
        ExecuteInstruction --> IsSymbolicBranch{"Is Symbolic\nBranch?"}
        IsSymbolicBranch -->|"No"| NextInstruction["Next Instruction"]
        NextInstruction --> MoreInstructions{"More\nInstructions?"}
        MoreInstructions -->|"Yes"| ExecuteInstruction
        MoreInstructions -->|"No"| TerminateState["Terminate State"]
        
        IsSymbolicBranch -->|"Yes"| ForkState["Fork State"]
        ForkState --> TrueBranch["Add Constraint: Condition = True"]
        ForkState --> FalseBranch["Add Constraint: Condition = False"]
        TrueBranch --> NextInstructionTrue["Next Instruction (True Path)"]
        FalseBranch --> NextInstructionFalse["Next Instruction (False Path)"]
        
        NextInstructionTrue --> MoreInstructions
        NextInstructionFalse --> MoreInstructions
        
        TerminateState --> GenerateTestcase["Generate Testcase"]
    end
```

When the execution encounters a symbolic branch condition, Manticore forks the state and follows both paths, adding the appropriate constraints to each state.

Sources: [manticore/wasm/manticore.py:87-97](), [manticore/wasm/manticore.py:125-155]()

## Limitations and Future Work

The current implementation of WASM support in Manticore has some limitations:

1. **Symbolic Memory Model**: The memory model doesn't support symbolic indexing, as noted in the code: "TODO - Implement a symbolic memory model".

2. **Float Operations**: Floating-point operations are implemented but have limitations in the symbolic context.

3. **Imported Functions**: While Manticore provides stubs for missing imports, ideally these would return symbolic values instead of concrete zeros.

Future work in these areas would enhance Manticore's capabilities for WASM analysis.

Sources: [manticore/wasm/structure.py:537-538](), [manticore/wasm/executor.py:350-353](), [manticore/platforms/wasm.py:30-33]()

## Testing WASM Support

Manticore includes extensive test suites for its WASM support, located in the `tests/wasm/` and `tests/wasm_sym/` directories. These tests cover various aspects of the WebAssembly specification and symbolic execution capabilities.

The test generation scripts (`generate_tests.sh` and `generate_symbolic_tests.sh`) create test cases from the official WebAssembly specification test suite, ensuring compatibility with the WASM standard.

Sources: [tests/wasm/generate_tests.sh:1-50](), [tests/wasm_sym/generate_symbolic_tests.sh:1-48]()

## Conclusion

Manticore's WASM support provides powerful symbolic analysis capabilities for WebAssembly modules. By implementing the WebAssembly specification and extending it with symbolic execution, Manticore enables security researchers to find vulnerabilities and verify properties of WASM code.

This complements Manticore's existing capabilities for analyzing EVM smart contracts and native binaries, creating a comprehensive suite of symbolic execution tools for different execution platforms.

---

# Page: Using Manticore

# Using Manticore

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



This page provides a comprehensive guide on how to use Manticore, a symbolic execution tool for analyzing smart contracts and binaries. It covers Manticore's various interfaces including the command line interface (CLI), Python API for smart contracts (EVM), Python API for binary analysis, and property verification.

For information about Manticore's architecture and components, see [Architecture](#2). For platform-specific details, see [Execution Platforms](#3).

## Overview of Manticore Usage

Regardless of which interface you use, working with Manticore typically involves these core steps:

```mermaid
flowchart LR
    Load["Load Target<br>Program/Contract"] --> SymbInput["Define Symbolic<br>Inputs"]
    SymbInput --> Exec["Execute<br>Symbolically"]
    Exec --> Analyze["Analyze<br>Results"]
    Exec -- "Path Forking" --> Exec
```

Sources: [README.md:24-32](), [manticore/core/state.py:188-216]()

## Installation

Manticore can be installed through various methods:

```bash
# Basic installation
pip install manticore

# With native binary analysis support
pip install "manticore[native]"

# Development build
pip install --pre "manticore[native]"

# From source
git clone https://github.com/trailofbits/manticore.git
cd manticore
pip install -e ".[native]"

# Via Docker
docker pull trailofbits/manticore
```

For Ethereum smart contracts analysis, you'll need the Solidity compiler (`solc`) in your PATH.

Sources: [README.md:40-69](), [setup.py:58-92]()

## Command Line Interface

The Manticore CLI provides a quick way to analyze binaries and smart contracts without writing Python code.

```bash
manticore [options] <program> [program_args]
```

Manticore automatically detects the input type:
- `.sol` or `.vy` files → Ethereum smart contracts
- `.wasm` or `.wat` files → WebAssembly modules
- Other files → Native binaries

### Common CLI Options

| Option | Description |
|--------|-------------|
| `-v` | Increase verbosity (can be stacked, e.g., `-vvv`) |
| `--workspace <path>` | Directory for output (default: mcore_??????) |
| `--coverage <file>` | Where to write coverage data (default: visited.txt) |
| `--policy <policy>` | Search policy (random, adhoc, uncovered, etc.) |
| `--config <file>` | Custom configuration file |

### Platform-Specific Options

#### Ethereum Options
| Option | Description |
|--------|-------------|
| `--contract <name>` | Specify contract to analyze when source has multiple contracts |
| `--txlimit <n>` | Maximum number of symbolic transactions to run |
| `--list-detectors` | List available vulnerability detectors |
| `--exclude <detectors>` | Exclude specific detectors from analysis |
| `--thorough-mode` | Enable more exhaustive exploration |

#### Native Binary Options
| Option | Description |
|--------|-------------|
| `--entrysymbol <symbol>` | Use specific symbol as entry point |
| `--data <data>` | Initial concrete data for symbolic buffer |
| `--file <path>` | Specify symbolic input file ('+' marks symbolic bytes) |
| `--env <var=value>` | Add environment variable |
| `--pure-symbolic` | Treat all writable memory as symbolic |

### CLI Examples

```bash
# Analyze a smart contract
manticore example.sol

# Analyze a binary with symbolic input file
manticore --file "+++++" ./program

# Analyze a binary with thorough detection
manticore --thorough-mode MyContract.sol
```

Sources: [manticore/__main__.py:28-262](), [README.md:83-87]()

## API Architecture and Components

The following diagram shows the main classes used when working with Manticore programmatically:

```mermaid
classDiagram
    class ManticoreBase {
        +ready_states
        +terminated_states
        +run()
        +finalize()
    }
    
    class ManticoreEVM {
        +create_account()
        +solidity_create_contract()
        +make_symbolic_value()
        +transaction()
    }
    
    class Manticore {
        +stdin_size
        +hook()
        +add_symbolic_file()
    }
    
    class ManticoreWASM {
        +load_module()
        +invoke_function()
    }
    
    class StateBase {
        +constraints
        +platform
        +context
        +new_symbolic_value()
        +constrain()
        +solve_one()
    }
    
    class Workspace {
        +save_state()
        +load_state()
    }
    
    ManticoreBase <|-- ManticoreEVM
    ManticoreBase <|-- Manticore
    ManticoreBase <|-- ManticoreWASM
    ManticoreBase o-- StateBase: manages
    ManticoreBase o-- Workspace: uses
```

Sources: [manticore/core/state.py:188-297](), [manticore/core/workspace.py:416-502]()

## Python API - Common Patterns

When using Manticore's Python API, you'll typically follow this pattern:

```python
# Import appropriate class
from manticore.ethereum import ManticoreEVM  # For Ethereum
# or
from manticore.native import Manticore  # For native binaries
# or
from manticore.wasm import ManticoreWASM  # For WebAssembly

# Initialize Manticore
m = ManticoreEVM()  # or Manticore('./binary') or ManticoreWASM()

# Set up execution environment
# ...

# Create symbolic values
symbolic_value = m.make_symbolic_value(name="input")

# Run symbolic execution
m.run()

# Process results
for state in m.ready_states:
    # Extract information from the state
    # ...

# Generate test cases
m.finalize()  # Important! Don't forget this step
```

Sources: [README.md:135-165]()

## Python API for Smart Contracts (EVM)

### Creating an Instance

```python
from manticore.ethereum import ManticoreEVM

# Create an instance with a workspace
m = ManticoreEVM(workspace="./my_workspace")
```

### Setting Up Accounts and Contracts

```python
# Create user accounts
user_account = m.create_account(balance=10000000)
attacker_account = m.create_account(balance=10000000)

# Deploy a contract from Solidity source
contract_source = """
contract Example {
    function add(uint a, uint b) public pure returns (uint) {
        return a + b;
    }
}
"""
contract = m.solidity_create_contract(contract_source, owner=user_account)

# Or load from a file
contract = m.solidity_create_contract_from_file("Example.sol", owner=user_account)
```

### Creating Symbolic Transactions

```python
# Create a symbolic value
symbolic_value = m.make_symbolic_value()

# Call a contract function with symbolic value
contract.add(symbolic_value, 10)

# Run a symbolic transaction
m.transaction(
    caller=user_account,
    address=contract.address,
    value=0,
    data=m.make_symbolic_buffer(320)
)
```

### Analyzing Results

```python
# Run symbolic execution
m.run()

# Check if a condition is possible
for state in m.ready_states:
    if state.can_be_true(symbolic_value > 100):
        print("Value can be greater than 100")
        
        # Generate a test case for this condition
        m.generate_testcase(
            state,
            "Value greater than 100",
            only_if=symbolic_value > 100
        )
```

### Complete EVM Example

```python
from manticore.ethereum import ManticoreEVM

# Initialize
m = ManticoreEVM()

# Create accounts
user = m.create_account(balance=10000000)
attacker = m.create_account(balance=10000000)

# Deploy contract
source = '''
contract Vulnerable {
    mapping(address => uint) public balances;
    
    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }
    
    function withdraw(uint amount) public {
        require(balances[msg.sender] >= amount);
        
        // Vulnerable to reentrancy
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success);
        
        balances[msg.sender] -= amount;
    }
}
'''
contract = m.solidity_create_contract(source, owner=user)

# Make a deposit
contract.deposit(caller=attacker, value=100)

# Try to withdraw with a symbolic amount
symbolic_amount = m.make_symbolic_value()
m.constrain(symbolic_amount <= 100)
contract.withdraw(symbolic_amount, caller=attacker)

# Run
m.run()

# Generate test cases
m.finalize()
```

Sources: [README.md:140-151]()

## Python API for Binary Analysis

### Creating an Instance

```python
from manticore.native import Manticore

# Load a binary
m = Manticore('./program')

# Or with command-line arguments ('+' indicates symbolic bytes)
m = Manticore('./program', ['arg1', 'arg2', '++++'])
```

### Creating Symbolic Input

```python
# Make stdin symbolic (first 100 bytes)
m.stdin_size = 100

# Create a symbolic file
symbolic_file = m.add_symbolic_file('/tmp/input', size=64)

# Add an environment variable with symbolic contents
m.env['USER'] = '+++++'  # 5 symbolic bytes
```

### Setting Hooks

Hooks allow executing custom code at specific points during execution:

```python
@m.hook(0x400c10)  # Address to hook
def hook_function(state):
    cpu = state.cpu
    
    # Read register value
    eax_value = cpu.EAX
    
    # Read memory
    buffer = cpu.read_bytes(cpu.ESP, 16)
    
    # Print information
    print(f"EAX: {eax_value}")
    
    # Modify state if needed
    cpu.RAX = 0x41424344
```

### Controlling Execution

```python
# Run until completion
m.run()

# Run with timeout (seconds)
m.run(timeout=30)

# Run until a specific address is reached
m.run(until=0x400c10)
```

### Analyzing Native Binary Results

```python
# Check results
for idx, state in enumerate(m.terminated_states):
    # Check if a certain condition is possible
    if state.can_be_true(state.cpu.RAX == 0x41414141):
        print("RAX can be 0x41414141")
        
        # Solve for input that satisfies this condition
        filename = f"input_{idx}.bin"
        with open(filename, 'wb') as f:
            f.write(bytes(state.solve_buffer(state.input_symbols[0])))
        print(f"Generated input: {filename}")

# Generate all test cases
m.finalize()
```

### Complete Native Example

```python
from manticore.native import Manticore

# Initialize with binary
m = Manticore('./vulnerable_program')

# Create symbolic input
m.stdin_size = 256

# Monitor potentially vulnerable function
@m.hook(0x400c10)
def check_buffer_overflow(state):
    # Check return address on stack
    cpu = state.cpu
    return_address = cpu.read_int(cpu.RSP)
    
    # If return address can be controlled
    if state.can_be_true(return_address != 0x400d10):  # Expected return address
        print("Potential buffer overflow detected!")
        m.generate_testcase(state, "Buffer overflow")

# Run analysis
m.run()
m.finalize()
```

Sources: [README.md:172-193]()

## Working with States

Manticore represents each execution path as a state object, which contains:

```mermaid
graph TB
    subgraph "StateBase"
        Constraints["Constraints<br>(Path Conditions)"]
        Platform["Platform<br>(CPU/Memory/etc)"]
        InputSymbols["Input Symbols<br>(Symbolic Variables)"]
        Context["Context<br>(Execution Metadata)"]
    end
```

### Key State Operations

```python
# Create symbolic values
symbolic_value = state.new_symbolic_value(32, "my_variable")
symbolic_buffer = state.new_symbolic_buffer(64, "my_buffer")

# Check if a condition is possible
if state.can_be_true(symbolic_value > 10):
    # Condition is satisfiable

# Get a concrete solution
concrete_value = state.solve_one(symbolic_value)

# Add a constraint
state.constrain(symbolic_value < 100)

# Check if state is still feasible (constraints are satisfiable)
if state.is_feasible():
    # State is feasible
```

Sources: [manticore/core/state.py:298-596]()

## Workspace and Output

Manticore saves execution results in a workspace directory:

### Workspace Structure

| Component | Description |
|-----------|-------------|
| `test_XXXXXXXX.*` | Test cases for different execution paths |
| `global.summary` | Summary of the execution |
| `visited.txt` | Code coverage information |

### Test Case Files

Each test case includes several files:

| Extension | Content |
|-----------|---------|
| `.messages` | Human-readable summary |
| `.trace` | Execution trace |
| `.input` | Concrete input values |
| `.smt` | SMT constraints |
| `.tx` | Transaction data (EVM only) |

### Accessing the Workspace

```python
# Specify a custom workspace
m = ManticoreEVM(workspace="./my_workspace")

# The workspace path is available at
workspace_path = m.workspace
```

Sources: [manticore/core/workspace.py:503-665]()

## Execution Flow Diagram

The following diagram shows the execution flow when using Manticore:

```mermaid
graph TB
    subgraph "Manticore Execution Flow"
        Init["Initialize<br>m = ManticoreEVM()"] --> Setup["Set Up Environment<br>create_account()"]
        Setup --> SymbInput["Create Symbolic Inputs<br>make_symbolic_value()"]
        SymbInput --> RunExec["Run Execution<br>m.run()"]
        RunExec --> StateQueue["State Queue<br>ready_states/busy_states"]
        StateQueue --> StateSelect["State Selection<br>policy.choose_state()"]
        StateSelect --> SymbExec["Symbolic Execution<br>state.execute()"]
        SymbExec --> ConstraintSolve["Constraint Solving<br>solver.solve_one()"]
        SymbExec -- "Fork State" --> StateQueue
        ConstraintSolve --> TestGen["Test Case Generation<br>m.finalize()"]
    end
```

Sources: [manticore/core/state.py:307-313](), [README.md:135-165]()

## Best Practices and Tips

### Performance Considerations

1. **Constrain Symbolic Values**: Limit the range of symbolic values to avoid state explosion.
   ```python
   # Better than unconstrained
   symbolic_value = m.make_symbolic_value()
   m.constrain(symbolic_value < 100)
   ```

2. **Use Appropriate Search Policies**: Different search policies can dramatically affect performance.
   ```python
   # From command line
   manticore --policy=uncovered ./program
   ```

3. **Solver Configuration**: Adjust solver settings for better performance.
   ```python
   from manticore.utils import config
   config.get_group("smt").timeout = 120  # seconds
   config.get_group("smt").solver = "yices"  # or "z3", "cvc4", "boolector"
   ```

### Common Pitfalls

1. **Forgetting `finalize()`**: Always call this method to generate test cases.

2. **Unbounded Symbolic Execution**: Set concrete limits on symbolic values and execution steps.

3. **Not Checking Feasibility**: Always verify if constraints are satisfiable before analyzing a state.

4. **Memory Management**: For large analyses, consider:
   - Running with fewer symbolic variables
   - Using more focused exploration strategies
   - Increasing memory limits or using checkpointing

Sources: [manticore/utils/helpers.py:19-25]()

## Example-Driven Workflow

```mermaid
graph LR
    subgraph "1. Define Target"
        def1["Load Binary/Contract"]
        def2["Identify Entry Points"]
        def3["Determine Analysis Goals"]
    end
    
    subgraph "2. Initial Setup"
        setup1["Create Manticore Instance"]
        setup2["Define Symbolic Inputs"]
        setup3["Set Up Hooks/Detectors"]
    end
    
    subgraph "3. Execute & Analyze"
        exec1["Run Symbolic Execution"]
        exec2["Monitor State Exploration"]
        exec3["Generate Test Cases"]
    end
    
    subgraph "4. Refine Analysis"
        refine1["Adjust Constraints"]
        refine2["Modify Search Strategy"]
        refine3["Focus on Interesting Paths"]
    end
    
    def1 --> def2 --> def3
    def3 --> setup1 --> setup2 --> setup3
    setup3 --> exec1 --> exec2 --> exec3
    exec3 --> refine1 --> refine2 --> refine3
    refine3 -.-> setup2
```

## Conclusion

This guide covered the basics of using Manticore through its various interfaces. For more specific information about platform support, see [EVM (Ethereum Virtual Machine)](#3.1), [Linux Platform](#3.2), or [WASM Support](#3.4). For advanced features like plugins, see [Plugin System](#5.1).

Remember that Manticore is a powerful but complex tool. Start with small examples, gradually building up to more complex analyses as you become familiar with its behavior and capabilities.

Sources: [README.md:40-272](), [manticore/__main__.py:28-262](), [manticore/core/state.py:188-596](), [manticore/core/workspace.py:416-665]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manticore/__main__.py](manticore/__main__.py)
- [manticore/core/state.py](manticore/core/state.py)
- [manticore/core/workspace.py](manticore/core/workspace.py)
- [manticore/utils/helpers.py](manticore/utils/helpers.py)

</details>



This page documents Manticore's command line interface, which provides a way to analyze binaries, smart contracts, and WebAssembly files directly from the command line without writing Python code. For information on using Manticore programmatically, see [Python API for Smart Contracts](#4.2) and [Python API for Binary Analysis](#4.3).

## Overview

Manticore's command line interface serves as the entry point for running symbolic analysis on:
- Ethereum smart contracts (Solidity files or compiled EVM bytecode)
- Native binaries (ELF executables)
- WebAssembly modules (WASM and WAT files)

The CLI detects the type of input file automatically and dispatches to the appropriate execution engine, configuring it with options specified on the command line.

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        Input["Input Arguments"] --> Main["main()"]
        Main --> ParseArgs["parse_arguments()"]
        ParseArgs --> Dispatch["Dispatch by file type"]
        
        Dispatch -->|".sol or supported contract"| EthMain["ethereum_main()"]
        Dispatch -->|".wasm or .wat"| WasmMain["wasm_main()"]
        Dispatch -->|"other files"| NativeMain["native_main()"]
        
        EthMain --> ManticoreEVM["ManticoreEVM"]
        WasmMain --> ManticoreWASM["ManticoreWASM"]
        NativeMain --> ManticoreNative["ManticoreNative"]
    end
```

Sources: [manticore/__main__.py:28-48]()

## Basic Usage

The basic syntax for using Manticore from the command line is:

```
manticore [options] <file> [file arguments]
```

Where:
- `[options]` are Manticore-specific configuration options
- `<file>` is the target file to analyze
- `[file arguments]` are arguments passed to the target program (for native binaries)

Manticore determines which engine to use based on the file extension or format:
- `.sol` files or files recognized by the crytic-compile library are analyzed as Ethereum smart contracts
- `.wasm` or `.wat` files are analyzed as WebAssembly modules
- All other files are analyzed as native binaries

## Workspace and Output

Manticore creates a workspace directory to store analysis results, including:
- Generated test cases
- Execution traces
- Coverage information
- Discovered vulnerabilities (for smart contracts)

By default, the workspace is created in the current directory with a name like `mcore_XXXXXX`, where `XXXXXX` is a random identifier. You can specify a custom workspace with the `--workspace` option.

```mermaid
flowchart TD
    subgraph "Workspace Management"
        CLI["CLI Arguments"] --> InitWorkspace["Initialize Workspace"]
        InitWorkspace --> FileStore["FilesystemStore"]
        FileStore --> TestCases["Testcase Generation"]
        FileStore --> CoverageData["Coverage Information"]
        FileStore --> StateStorage["State Storage"]
        
        TestCases --> TestcaseFiles["testcase_XXXXXXXX.{input,trace,smt,...}"]
        CoverageData --> CoverageFile["visited.txt"]
        StateStorage --> StateFiles["state_XXXXXXXX.pkl"]
    end
```

Sources: [manticore/core/workspace.py:196-316](), [manticore/core/workspace.py:503-617]()

## Common Options

These options apply to all analysis types:

| Option | Description | Default |
|--------|-------------|---------|
| `--workspace` | Specify a workspace directory | `mcore_XXXXXX` in current directory |
| `-v` | Verbosity level (from `-v` to `-vvvv`) | `-v` |
| `--no-colors` | Disable ANSI color escape sequences in output | Colors enabled |
| `--coverage` | Where to write the coverage data | `visited.txt` |
| `--policy` | Search policy (random, adhoc, uncovered, etc.) | `random` |
| `--config` | Manticore config file (YAML) to use | None |
| `--version` | Show program version information | N/A |

Sources: [manticore/__main__.py:51-116]()

## Ethereum Smart Contract Analysis

### Options for Ethereum Analysis

| Option | Description |
|--------|-------------|
| `--txlimit` | Maximum number of symbolic transactions to run |
| `--contract` | Contract name to analyze (in case of multiple contracts) |
| `--txnocoverage` | Do not use coverage as stopping criteria |
| `--txnoether` | Do not attempt to send ether to contract |
| `--txaccount` | Account used as caller in the symbolic transactions |
| `--avoid-constant` | Avoid exploring constant functions for human transactions |
| `--limit-loops` | Limit loops depth |
| `--thorough-mode` | More exhaustive exploration |
| `--list-detectors` | List available detectors |
| `--exclude` | Comma-separated list of detectors to exclude |
| `--exclude-all` | Exclude all detectors |

### Ethereum Analysis Example

Analyze a smart contract with default settings:
```
manticore example.sol
```

Analyze with a specific transaction limit:
```
manticore example.sol --txlimit 3
```

Sources: [manticore/__main__.py:148-235]()

## Native Binary Analysis

### Options for Native Binary Analysis

| Option | Description |
|--------|-------------|
| `--entrysymbol` | Symbol to use as entry point |
| `--data` | Initial concrete data for the input symbolic buffer |
| `--file` | Specify symbolic input file (use '+' to mark symbolic bytes) |
| `--env` | Add an environment variable (use '+' for symbolic bytes) |
| `--pure-symbolic` | Treat all writable memory as symbolic |

### Symbolic Arguments and Files

To mark parts of command-line arguments as symbolic, use the `+` character:

```
manticore ./binary "concrete+++symbolic"
```

This will create an argument with the first 8 bytes concrete and the next 3 bytes symbolic.

For symbolic files, use the `--file` option:
```
manticore ./binary --file="input.txt:++++"
```

This creates a file `input.txt` with 4 symbolic bytes.

Sources: [manticore/__main__.py:118-146]()

## WebAssembly Analysis

Manticore can also analyze WebAssembly modules (`.wasm` or `.wat` files). The WebAssembly support shares many of the common options with other analysis types but may have specific behavior tailored to WebAssembly execution.

```
manticore example.wasm
```

## Input Identification and Engine Selection

Manticore automatically selects the appropriate analysis engine based on the input file:

```mermaid
flowchart TD
    subgraph "Engine Selection"
        InputFile["Input File"] --> CheckType["Check File Type"]
        
        CheckType --> IsSol{"Is .sol file or\nsupported by\ncrytic-compile?"}
        IsSol -->|"Yes"| EVMEngine["Use EVM Engine\n(ethereum_main)"]
        
        IsSol -->|"No"| IsWasm{"Is .wasm or\n.wat file?"}
        IsWasm -->|"Yes"| WasmEngine["Use WASM Engine\n(wasm_main)"]
        
        IsWasm -->|"No"| NativeEngine["Use Native Engine\n(native_main)"]
        
        EVMEngine --> ManticoreEVM["ManticoreEVM"]
        WasmEngine --> ManticoreWASM["ManticoreWASM"]
        NativeEngine --> ManticoreNative["ManticoreNative"]
    end
```

Sources: [manticore/__main__.py:42-48]()

## Search Policies

Manticore supports various state exploration policies that determine which states to analyze next:

| Policy | Description |
|--------|-------------|
| `random` | Pick states randomly (default) |
| `adhoc` | Custom exploration policy |
| `uncovered` | Prioritize states that may cover new code |
| `dicount` | Prioritize states by discount (for RL) |
| `icount` | Prioritize states by instruction count |
| `syscount` | Prioritize states by system call count |
| `depth` | Prioritize states by execution depth |

You can specify the order with `+` (max) or `-` (min), e.g., `+random`.

Sources: [manticore/__main__.py:78-86]()

## State Management and Concretization

When Manticore encounters symbolic values during execution, it needs to concretize them according to various policies. The state management system handles these concretizations:

```mermaid
flowchart TD
    subgraph "State Management and Concretization"
        SymbolicValue["Symbolic Value"] --> Fork{"Need to Fork?"}
        
        Fork -->|"Yes"| ConcretizePolicies["Concretization Policies"]
        ConcretizePolicies --> MIN["MIN\n(Minimum value)"]
        ConcretizePolicies --> MAX["MAX\n(Maximum value)"]
        ConcretizePolicies --> MINMAX["MINMAX\n(Min and Max values)"]
        ConcretizePolicies --> ALL["ALL\n(All possible values)"]
        ConcretizePolicies --> ONE["ONE\n(One arbitrary value)"]
        ConcretizePolicies --> SAMPLED["SAMPLED\n(Representative values)"]
        
        MIN --> Solver["SMT Solver"]
        MAX --> Solver
        MINMAX --> Solver
        ALL --> Solver
        ONE --> Solver
        SAMPLED --> Solver
        
        Solver --> ConcreteValues["Concrete Values"]
        ConcreteValues --> StateForking["State Forking"]
    end
```

Sources: [manticore/core/state.py:23-121](), [manticore/core/state.py:387-450]()

## Using Detectors for Smart Contracts

For Ethereum smart contracts, Manticore includes built-in detectors for common vulnerabilities. You can list available detectors with:

```
manticore --list-detectors
```

To exclude specific detectors:

```
manticore example.sol --exclude=detector1,detector2
```

To exclude all detectors:

```
manticore example.sol --exclude-all
```

Sources: [manticore/__main__.py:184-204]()

## Advanced Features

### Thorough Mode

For smart contract analysis, Manticore provides a thorough mode that enables more exhaustive exploration:

```
manticore example.sol --thorough-mode
```

This mode:
- Evaluates gas consumption
- Generates testcases for dead states
- Explores constant functions
- Runs a suite of security detectors

Sources: [manticore/__main__.py:230-235]()

### Custom Workspaces

By default, Manticore uses temporary directories for workspaces. For a persistent workspace:

```
manticore example.sol --workspace=/path/to/workspace
```

This allows you to inspect results later or resume analysis.

Sources: [manticore/__main__.py:99-103](), [manticore/core/workspace.py:210-225]()

## Conclusion

The Manticore command line interface provides a flexible and powerful way to analyze different types of programs without writing Python code. By automatically detecting the type of input and providing platform-specific options, it makes symbolic execution accessible for various use cases.

For more advanced use cases or custom analyses, consider using the Python API directly as described in [Python API for Smart Contracts](#4.2) and [Python API for Binary Analysis](#4.3).

---

# Page: Python API for Smart Contracts

# Python API for Smart Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/evm/coverage.py](examples/evm/coverage.py)
- [examples/evm/minimal.py](examples/evm/minimal.py)
- [examples/evm/reentrancy_concrete.py](examples/evm/reentrancy_concrete.py)
- [examples/evm/reentrancy_symbolic.py](examples/evm/reentrancy_symbolic.py)
- [examples/evm/simple_mapping.py](examples/evm/simple_mapping.py)
- [manticore/ethereum/__init__.py](manticore/ethereum/__init__.py)
- [manticore/ethereum/abi.py](manticore/ethereum/abi.py)
- [manticore/ethereum/account.py](manticore/ethereum/account.py)
- [manticore/ethereum/detectors.py](manticore/ethereum/detectors.py)
- [manticore/ethereum/solidity.py](manticore/ethereum/solidity.py)

</details>



This document provides an in-depth guide to using Manticore's Python API for analyzing Ethereum smart contracts. For information about analyzing native binaries with Manticore, see [Python API for Binary Analysis](#4.3).

## Overview

Manticore's Python API for smart contracts enables symbolic execution of Ethereum smart contracts to discover vulnerabilities, generate test cases, and verify functional correctness. It provides a programmatic interface to Manticore's EVM implementation, allowing security researchers and developers to:

- Automatically explore contract execution paths
- Discover vulnerabilities using built-in detectors
- Symbolically analyze smart contract behavior
- Verify specific properties of smart contracts

Sources: [manticore/ethereum/__init__.py:1-26]()

## Core Components

```mermaid
graph TD
    subgraph "Smart Contract API Components"
        ManticoreEVM["ManticoreEVM"] --> EVMAccounts["Accounts System"]
        ManticoreEVM --> ABI["ABI System"]
        ManticoreEVM --> Detectors["Vulnerability Detectors"]
        ManticoreEVM --> SolMeta["Solidity Metadata"]
        EVMAccounts --> EVMAccount["EVMAccount"]
        EVMAccounts --> EVMContract["EVMContract"]
    end
    
    subgraph "Core Manticore"
        ManticoreBase["ManticoreBase"]
        StateManagement["State Management"]
        Solver["SMT Solver Integration"]
    end
    
    ManticoreEVM -->|"extends"| ManticoreBase
    ManticoreBase --> StateManagement
    StateManagement --> Solver
    
    style ManticoreEVM fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ABI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EVMContract fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Detectors fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### ManticoreEVM

The central class in the API is `ManticoreEVM`, which serves as the main interface for symbolic execution of Ethereum smart contracts. It manages accounts, transactions, and execution states.

### Accounts

Ethereum accounts are represented by two main classes:

- `EVMAccount`: Base class for all Ethereum accounts, with address and balance
- `EVMContract`: Represents contract accounts and provides dynamic method dispatch for calling contract functions

### ABI System

The `ABI` class handles encoding and decoding of data according to Ethereum's Application Binary Interface specification, enabling:

- Serialization and deserialization of data types
- Function signature generation
- Transaction data preparation

### Solidity Metadata

The `SolidityMetadata` class provides access to:

- Contract source code
- Function signatures and selectors
- Source mapping between bytecode and source code

### Detectors

Manticore includes various built-in vulnerability detectors that can be registered with a `ManticoreEVM` instance to automatically identify common security issues.

Sources: [manticore/ethereum/__init__.py:1-26](), [manticore/ethereum/account.py:1-155](), [manticore/ethereum/abi.py:1-393](), [manticore/ethereum/solidity.py:1-348]()

## Basic Usage

```mermaid
sequenceDiagram
    participant User as "Python Script"
    participant Manticore as "ManticoreEVM"
    participant Accounts as "Accounts"
    participant Contracts as "Contracts"
    participant States as "Execution States"
    
    User->>Manticore: create ManticoreEVM()
    User->>Accounts: create_account(balance)
    User->>Contracts: solidity_create_contract(source_code)
    User->>Contracts: contract.function_name(args)
    Contracts->>Manticore: transaction(caller, address, data)
    Manticore->>States: generate execution states
    User->>States: analyze results
    User->>Manticore: finalize()
    
```

### Creating a ManticoreEVM Instance

To start using the API, first create a `ManticoreEVM` instance:

```python
from manticore.ethereum import ManticoreEVM
m = ManticoreEVM()
```

You can set verbosity level to control log output:

```python
m.verbosity(2)  # 0=silent, 1=minimal, 2=default, 3=verbose
```

### Creating Accounts

Create user accounts with specific balances:

```python
user_account = m.create_account(balance=1000000000000000000, name="user_account")
```

The `balance` parameter can be concrete or symbolic:

```python
symbolic_balance = m.make_symbolic_value()
user_account = m.create_account(balance=symbolic_balance, name="user_account")
```

### Creating Contracts

You can create contract accounts directly from Solidity source code:

```python
contract_account = m.solidity_create_contract(
    source_code, 
    owner=user_account,
    name="contract_account"
)
```

Or from compiled bytecode:

```python
bytecode = m.compile(source_code)
contract_account = m.create_contract(owner=user_account, balance=0, init=bytecode)
```

### Calling Contract Functions

Contract functions can be called directly through the contract object:

```python
contract_account.function_name(arg1, arg2, value=10)
```

If a function has multiple signatures with the same name, specify the signature:

```python
contract_account.function_name(arg1, arg2, signature="(uint256,address)")
```

### Making Raw Transactions

For lower-level control, create raw transactions:

```python
m.transaction(
    caller=user_account,
    address=contract_account, 
    value=100, 
    data=data
)
```

Sources: [examples/evm/minimal.py:1-48](), [examples/evm/coverage.py:1-38]()

## Symbolic Execution

```mermaid
graph TD
    subgraph "Symbolic Execution Flow"
        Start["Start Analysis"]
        Create["Create ManticoreEVM instance"]
        Accounts["Create accounts"]
        Contracts["Create contracts"]
        SymValues["Create symbolic values/buffers"]
        SymTx["Make symbolic transactions"]
        StateExploration["State exploration"]
        Analysis["Analyze results"]
        
        Start --> Create
        Create --> Accounts
        Accounts --> Contracts
        Contracts --> SymValues
        SymValues --> SymTx
        SymTx --> StateExploration
        StateExploration --> Analysis
    end
    
    subgraph "State Management"
        ActiveStates["Active states"]
        TerminatedStates["Terminated states"]
        TestCases["Generated test cases"]
        
        StateExploration --> ActiveStates
        StateExploration --> TerminatedStates
        TerminatedStates --> TestCases
    end
    
    style SymValues fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SymTx fill:#f9f9f9,stroke:#333,stroke-width:2px
    style StateExploration fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Creating Symbolic Values and Buffers

To explore multiple execution paths through a contract, create symbolic values and buffers:

```python
# Create a symbolic 256-bit value
symbolic_value = m.make_symbolic_value(name="VALUE")

# Create a symbolic buffer of specified size (in bytes)
symbolic_data = m.make_symbolic_buffer(size=4, name="DATA")
```

### Making Symbolic Transactions

Using symbolic values in transactions allows Manticore to explore all possible execution paths:

```python
m.transaction(
    caller=user_account,
    address=contract_account,
    value=symbolic_value,
    data=symbolic_data
)
```

You can also use symbolic values as function arguments:

```python
symbolic_address = m.make_symbolic_value(name="ADDRESS")
contract_account.function_name(symbolic_address)
```

### Analyzing Results

After executing transactions, finalize the analysis:

```python
m.finalize()
```

This stops further transactions and generates reports in the workspace directory:

```python
print(f"Results are in {m.workspace}")
```

For more detailed analysis, examine the states:

```python
print(f"There are {m.count_busy_states()} active states")
print(f"There are {m.count_terminated_states()} terminated states")

# Get code coverage information
print(m.global_coverage(contract_account))
```

Sources: [examples/evm/minimal.py:36-43](), [examples/evm/reentrancy_symbolic.py:111-127](), [examples/evm/simple_mapping.py:35-42]()

## ABI Handling

The `ABI` class provides methods for encoding and decoding data according to Ethereum's Application Binary Interface specification.

### Function Selectors

Generate a function selector (4-byte signature) from a function signature:

```python
from manticore.ethereum import ABI

# Get the 4-byte function selector
selector = ABI.function_selector("transfer(address,uint256)")
```

### Building Transaction Data

Create calldata for a function call:

```python
# Generate transaction data for a function call
calldata = ABI.function_call("transfer(address,uint256)", 
                             0x1234567890123456789012345678901234567890, 
                             100)
```

### Serializing and Deserializing Data

Encode and decode data according to Ethereum types:

```python
# Serialize data
encoded = ABI.serialize("(uint256,address)", 100, 0x1234567890123456789012345678901234567890)

# Deserialize data
decoded = ABI.deserialize("(uint256,address)", encoded)
```

Sources: [manticore/ethereum/abi.py:22-393](), [examples/evm/reentrancy_concrete.py:101-125]()

## Working with Contract Accounts

```mermaid
classDiagram
    class EVMAccount {
        +address
        +_name
        +__init__(address, manticore, name)
        +name_()
    }
    
    class EVMContract {
        +__default_caller
        +__hashes
        +__initialized
        +__init__(default_caller, **kwargs)
        +add_function(signature)
        +__init_hashes()
        +__getattr__(name)
    }
    
    EVMAccount <|-- EVMContract
    
    note for EVMContract "Dynamic method dispatch for contract functions"
```

The `EVMContract` class provides dynamic method dispatch to call contract functions easily:

### Contract Methods

Contract functions are automatically accessible as methods on the contract object:

```python
# Call a function on the contract
result = contract_account.transfer(user_account, 100)
```

### Function Resolution

For functions with multiple signatures, specify the signature:

```python
# Call a function with a specific signature
contract_account.transfer(user_account, 100, signature="(address,uint256)")
```

### Adding Custom Functions

Manually add functions to a contract:

```python
contract_account.add_function("customFunction(uint256,address)")
```

Sources: [manticore/ethereum/account.py:56-155]()

## Vulnerability Detection

```mermaid
graph TD
    subgraph "Detector Architecture"
        BaseDetector["Detector Base Class"]
        Subclasses["Specialized Detectors"]
        Callbacks["Callback Methods"]
        Findings["Vulnerability Findings"]
        
        BaseDetector --> Subclasses
        Subclasses --> Callbacks
        Callbacks --> Findings
    end
    
    subgraph "Built-in Detectors"
        ReentrancyDetector["DetectReentrancySimple/Advanced"]
        IntOverflow["DetectIntegerOverflow"]
        InvalidInstr["DetectInvalid"]
        SuicidalContract["DetectSuicidal"]
        Uninit["DetectUninitializedStorage/Memory"]
        ExtCall["DetectExternalCallAndLeak"]
        EnvInstr["DetectEnvInstruction"]
        DelegateCall["DetectDelegatecall"]
        
        Subclasses --> ReentrancyDetector
        Subclasses --> IntOverflow
        Subclasses --> InvalidInstr
        Subclasses --> SuicidalContract
        Subclasses --> Uninit
        Subclasses --> ExtCall
        Subclasses --> EnvInstr
        Subclasses --> DelegateCall
    end
    
    style BaseDetector fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Callbacks fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Findings fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Manticore includes built-in detectors for common smart contract vulnerabilities.

### Available Detectors

| Detector | Description | Impact | Confidence |
|----------|-------------|--------|------------|
| `DetectReentrancySimple` | Simple reentrancy bug detection | HIGH | HIGH |
| `DetectReentrancyAdvanced` | More thorough reentrancy detection | HIGH | HIGH |
| `DetectIntegerOverflow` | Integer overflow/underflow | HIGH | HIGH |
| `DetectInvalid` | INVALID instruction detection | LOW | HIGH |
| `DetectSuicidal` | Unprotected selfdestruct | MEDIUM | HIGH |
| `DetectUnusedRetVal` | Unused internal tx return values | LOW | HIGH |
| `DetectDelegatecall` | Dangerous delegatecall usage | HIGH | HIGH |
| `DetectExternalCallAndLeak` | Ether leaks to arbitrary addresses | MEDIUM | HIGH |
| `DetectEnvInstruction` | Dangerous environmental instructions | MEDIUM | HIGH |
| `DetectUninitializedMemory` | Uninitialized memory usage | MEDIUM | HIGH |
| `DetectUninitializedStorage` | Uninitialized storage usage | MEDIUM | HIGH |
| `DetectRaceCondition` | Transaction order dependency | LOW | LOW |
| `DetectManipulableBalance` | Manipulable balance checks | MEDIUM | MEDIUM |

### Enabling Built-in Detectors

Enable detectors when creating the ManticoreEVM instance:

```python
from manticore.ethereum import ManticoreEVM, Detector
from manticore.ethereum.detectors import DetectReentrancySimple, DetectIntegerOverflow

# Enable all detectors
m = ManticoreEVM()
m.register_detector(DetectReentrancySimple())
m.register_detector(DetectIntegerOverflow())
```

Or use the command-line argument patterns:

```python
# Enable detectors by their argument name
m = ManticoreEVM(detect_reentrancy=True, detect_overflow=True)
```

### Creating Custom Detectors

Create a custom detector by extending the `Detector` class:

```python
from manticore.ethereum.detectors import Detector
from manticore.utils.enums import DetectorClassification

class MyCustomDetector(Detector):
    ARGUMENT = "my-detector"  # CLI argument name
    HELP = "My custom vulnerability detector"
    IMPACT = DetectorClassification.HIGH
    CONFIDENCE = DetectorClassification.MEDIUM
    
    def will_evm_execute_instruction_callback(self, state, instruction, arguments):
        # Check for specific conditions
        if instruction.semantics == "SSTORE":
            # Add finding if vulnerability is detected
            self.add_finding_here(state, "Found a vulnerability")
```

Sources: [manticore/ethereum/detectors.py:21-74](), [manticore/ethereum/__init__.py:5-20](), [manticore/ethereum/detectors.py:113-739]()

## Example Workflow

Here's a complete example showing a typical workflow for analyzing a smart contract:

```python
from manticore.ethereum import ManticoreEVM
from manticore.ethereum.detectors import DetectReentrancySimple, DetectIntegerOverflow

# Initialize Manticore
m = ManticoreEVM()

# Register detectors
m.register_detector(DetectReentrancySimple())
m.register_detector(DetectIntegerOverflow())

# Create accounts
user_account = m.create_account(balance=10000000000000000000, name="user")

# Load contract from source code
source_code = """
pragma solidity ^0.4.24;
contract SimpleBank {
    mapping(address => uint) private balances;
    
    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }
    
    function withdraw(uint amount) public {
        require(balances[msg.sender] >= amount);
        
        // Vulnerable to reentrancy
        msg.sender.call.value(amount)("");
        
        balances[msg.sender] -= amount;
    }
}
"""

# Create the contract
contract = m.solidity_create_contract(source_code, owner=user_account)

# Make a couple of concrete transactions
contract.deposit(value=1000)

# Now explore with symbolic inputs
symbolic_address = m.make_symbolic_value(name="CALLER")
symbolic_value = m.make_symbolic_value(name="VALUE") 
symbolic_data = m.make_symbolic_buffer(4)  # Function selector size

# Symbolic transaction
m.transaction(
    caller=symbolic_address,
    address=contract.address,
    value=symbolic_value,
    data=symbolic_data
)

# Finalize and print results
m.finalize()
print(f"Results in {m.workspace}")
```

Sources: [examples/evm/minimal.py:1-48](), [examples/evm/reentrancy_symbolic.py:5-128]()

## Advanced Features

### Transaction State Inspection

Access detailed information about transaction states:

```python
# Iterate through all states
for state_id in m.all_states:
    state = m.get_state(state_id)
    world = state.platform
    
    # Get all transactions in this state
    for tx in world.all_transactions:
        print(f"Transaction {tx.id} from {tx.caller} to {tx.address}")
        print(f"Data: {tx.data}")
        print(f"Value: {tx.value}")
```

### Working with Solidity Metadata

Access and use source code information:

```python
# Get metadata for a contract
metadata = m.get_metadata(contract_account.address)

# Get source code for a specific instruction
pc = 0x123  # Program counter
source_code_snippet = metadata.get_source_for(pc)
print(source_code_snippet)

# Get function signature for a selector
function_selector = bytes.fromhex("a9059cbb")
signature = metadata.get_func_signature(function_selector)
print(signature)  # e.g., "transfer(address,uint256)"
```

### Constraint Manipulation

Work directly with symbolic constraints:

```python
# Get the current state
state = m.get_state(state_id)

# Create a constraint
constraint = state.solver.can_be_true(contract_balance > 0)

# Fork state based on constraint
if constraint:
    condition = contract_balance > 0
    m.fork(state_id, condition)
```

Sources: [manticore/ethereum/solidity.py:8-322]()

## Conclusion

Manticore's Python API for Smart Contracts provides a powerful framework for analyzing Ethereum contracts through symbolic execution. By combining the capabilities of ManticoreEVM with the flexibility of Python, you can create sophisticated analysis scripts to discover vulnerabilities, verify properties, and understand smart contract behavior.

For more information about using Manticore for property verification, see [Property Verification](#4.4). For information about extending Manticore's functionality, see [Plugin System](#5.1).

---

# Page: Python API for Binary Analysis

# Python API for Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manticore/binary/binary.py](manticore/binary/binary.py)
- [manticore/native/cli.py](manticore/native/cli.py)
- [manticore/native/manticore.py](manticore/native/manticore.py)
- [manticore/native/state.py](manticore/native/state.py)
- [manticore/platforms/platform.py](manticore/platforms/platform.py)
- [tests/ethereum/test_sha3.py](tests/ethereum/test_sha3.py)
- [tests/native/test_cpu_automatic.py](tests/native/test_cpu_automatic.py)
- [tests/native/test_cpu_manual.py](tests/native/test_cpu_manual.py)
- [tests/native/test_manticore.py](tests/native/test_manticore.py)
- [tests/native/test_memory.py](tests/native/test_memory.py)
- [tests/native/test_state.py](tests/native/test_state.py)

</details>



This document explains how to use Manticore's Python API for analyzing native binaries. If you're looking for information about analyzing Ethereum smart contracts, see [Python API for Smart Contracts](#4.2) instead.

## Overview

Manticore's binary analysis API allows you to:
- Load and execute native binaries (Linux ELF, CGC Decree)
- Hook into execution at specific addresses or syscalls
- Access and manipulate CPU state and memory
- Create and solve symbolic constraints
- Generate test cases for different execution paths

The API is designed for programmatic control of Manticore's symbolic execution engine for binary analysis.

```mermaid
graph TB
    subgraph "User API Layer"
        ManticoreAPI["Manticore"]
        LinuxAPI["Manticore.linux()"]
        DecreeAPI["Manticore.decree()"]
    end
    
    subgraph "Core Analysis Components"
        State["State"]
        CPU["CPU State (state.cpu)"]
        Memory["Memory (state.mem)"]
        Hooks["Hooks System"]
        Solver["Constraint Solver"]
    end
    
    subgraph "Execution Platforms"
        Linux["Linux Platform"]
        Decree["Decree Platform"]
    end
    
    ManticoreAPI --> State
    LinuxAPI --> Linux
    DecreeAPI --> Decree
    
    State --> CPU
    State --> Memory
    State --> Solver
    
    Hooks --> State
    
    Linux --> State
    Decree --> State
```

Sources: [manticore/native/manticore.py:26-411](), [manticore/native/state.py:23-67]()

## Initializing Manticore

There are three main ways to create a Manticore instance for binary analysis:

### 1. General Constructor

```python
m = Manticore(binary_path, argv=None, workspace_url=None, policy="random")
```

This constructor automatically detects the binary format and initializes the appropriate platform.

### 2. Linux-specific Constructor

```python
m = Manticore.linux(
    path,
    argv=None,
    envp=None,
    entry_symbol=None,
    symbolic_files=None,
    concrete_start="",
    pure_symbolic=False,
    stdin_size=None
)
```

This specialized constructor provides Linux-specific options:
- `argv`: Command line arguments
- `envp`: Environment variables
- `entry_symbol`: Alternative entry point
- `symbolic_files`: Files to treat as symbolic
- `concrete_start`: Concrete stdin data before symbolic input
- `pure_symbolic`: Use purely symbolic memory (experimental)
- `stdin_size`: Size of symbolic stdin (default 256 bytes)

### 3. Decree-specific Constructor

```python
m = Manticore.decree(path, concrete_start="")
```

For Decree/CGC binaries.

Sources: [manticore/native/manticore.py:31-166]()

## Architecture and Main Components

The binary analysis API consists of several key components that work together:

```mermaid
classDiagram
    class Manticore {
        +binary_path
        +all_states
        +ready_states
        +_hooks
        +_after_hooks
        +_sys_hooks
        +_sys_after_hooks
        +_init_hooks
        +add_hook()
        +hook()
        +init()
        +resolve()
        +run()
    }
    
    class State {
        +cpu
        +mem
        +constraints
        +_hooks
        +_after_hooks
        +_sys_hooks
        +_sys_after_hooks
        +add_hook()
        +remove_hook()
        +solve_one()
        +solve_n()
        +solve_min()
        +solve_max()
        +new_symbolic_value()
        +new_symbolic_buffer()
        +execute()
    }
    
    class Platform {
        +current
        +constraints
        +execute()
        +invoke_model()
    }
    
    Manticore "1" --> "*" State: manages
    State "1" --> "1" Platform: has
    Platform --> "1" CPU: current
    Platform --> "*" Memory: has
```

Sources: [manticore/native/manticore.py:26-50](), [manticore/native/state.py:23-67](), [manticore/platforms/platform.py:46-67]()

## Hooking Into Execution

Hooks are one of the most powerful features of Manticore's API, allowing you to execute custom code at specific points during execution.

### Types of Hooks

1. **Instruction Hooks**: Execute at specific instruction addresses
2. **Syscall Hooks**: Execute before or after specific syscalls
3. **Init Hooks**: Execute once before analysis begins

### Adding Hooks

You can add hooks using either decorators or direct method calls:

#### Decorator Syntax

```python
# Hook an instruction address
@m.hook(0x400c10)
def hook_function(state):
    print(f"Execution reached address 0x400c10, PC = {state.cpu.PC}")

# Hook before a syscall
@m.hook("sys_read", syscall=True)
def hook_syscall(state):
    print(f"sys_read called with arguments: {state.cpu.RDI}, {state.cpu.RSI}, {state.cpu.RDX}")

# Hook after an instruction
@m.hook(0x400c10, after=True)
def hook_after(state):
    print(f"Instruction at 0x400c10 executed, next PC = {state.cpu.PC}")

# Init hook (runs before analysis starts)
@m.init
def initialize(state):
    print(f"Analysis is about to start, entry point: {state.cpu.PC}")
```

#### Method Call Syntax

```python
def callback_function(state):
    print(f"Execution at {state.cpu.PC}")

# Add hook at a specific address
m.add_hook(0x400c10, callback_function)

# Add hook to every instruction
m.add_hook(None, callback_function)

# Add hook to a specific state
m.add_hook(0x400c10, callback_function, state=specific_state)
```

Sources: [manticore/native/manticore.py:214-367](), [manticore/native/state.py:140-176]()

## State Management

The `State` class represents the state of execution and provides methods for manipulating and exploring it.

### Accessing State Components

```python
# Access CPU registers
pc = state.cpu.PC
rax = state.cpu.RAX

# Read memory
data = state.mem[address:address+size]

# Write memory
state.mem[address] = data

# Check if address is mapped
if address in state.mem:
    # do something
```

### Forking and Constraints

States can be forked to explore different execution paths:

```python
# Fork a state and add a constraint in the child state
with state as new_state:
    new_state.constrain(condition)
    # Further operations on new_state
```

Sources: [manticore/native/state.py:23-362]()

## Symbolic Values and Constraint Solving

Manticore excels at creating symbolic values and exploring their possible concrete values.

### Creating Symbolic Values

```python
# Create a symbolic 32-bit value
sym_val = state.new_symbolic_value(32)

# Create a symbolic buffer of size 100
sym_buffer = state.new_symbolic_buffer(100)

# Symbolicate an existing buffer with a label
sym_data = state.symbolicate_buffer(concrete_data, label="input")
```

### Solving Constraints

```python
# Get one possible solution
concrete_value = state.solve_one(sym_val)

# Get multiple solutions
solutions = state.solve_n(sym_val, 10)

# Find minimum and maximum values
min_val = state.solve_min(sym_val)
max_val = state.solve_max(sym_val)
min_max = state.solve_minmax(sym_val)
```

Sources: [manticore/native/state.py:80-147]()

## Symbol Resolution

You can resolve function symbols to their addresses in the binary:

```python
# Find the address of a function by name
address = m.resolve("malloc")

# Hook the resolved address
@m.hook(m.resolve("malloc"))
def malloc_hook(state):
    print(f"malloc called at {state.cpu.PC}")
```

This is useful for hooking library functions or specific functions in the binary.

Sources: [manticore/native/manticore.py:373-402]()

## Running Analysis

To start the analysis:

```python
# Run with default settings
m.run()

# Run with a timeout (in seconds)
m.run(timeout=60)
```

After running, you can access test cases and other artifacts in the workspace directory.

Sources: [manticore/native/manticore.py:404-414]()

## Workflow Example

Here's a complete example showing a typical binary analysis workflow:

```python
from manticore.native import Manticore

# Initialize
m = Manticore.linux('./binary', ['arg1', 'arg2'])

# Add hooks
@m.hook(0x400A00)
def hook_main(state):
    # Add a constraint on a register
    state.constrain(state.cpu.RAX != 0)

@m.hook(None, syscall=True)
def hook_all_syscalls(state):
    syscall_num = state.platform.current.SYSCALL_REGISTER
    print(f"Syscall {syscall_num} invoked")

# Find a symbol and hook it
try:
    strcmp_addr = m.resolve("strcmp")
    @m.hook(strcmp_addr)
    def hook_strcmp(state):
        print(f"strcmp called with arguments: {state.cpu.RDI}, {state.cpu.RSI}")
except ValueError:
    print("strcmp not found in binary")

# Run analysis
m.run(timeout=600)

# Process results
for state in m.terminated_states:
    if state.is_error():
        print(f"Found crash at {state.cpu.PC:#x}")
```

## Working with State Snapshots

Manticore allows you to create and restore state snapshots for more efficient exploration:

```mermaid
graph TD
    S0["Initial State"] --> |"fork()"| S1["State 1"]
    S0 --> |"fork()"| S2["State 2"]
    
    S1 --> |"constrain(x > 10)"| S1C["State 1 with constraint"]
    S2 --> |"constrain(x <= 10)"| S2C["State 2 with constraint"]
    
    S1C --> |"execute()"| S1E["State 1 after execution"]
    S2C --> |"execute()"| S2E["State 2 after execution"]
    
    subgraph "with state as forked_state:"
        S0 --> |"context manager fork"| SF["Forked state"]
        SF --> |"add constraints"| SFC["Constrained fork"]
        SFC --> |"on context exit"| S0
    end
```

The context manager pattern is particularly useful:

```python
with state as forked_state:
    # This creates a fork of the state
    # Changes to forked_state don't affect the original state
    forked_state.constrain(forked_state.cpu.RAX > 10)
    # When exiting the context, forked_state is either saved
    # as a new state or discarded
```

Sources: [manticore/native/state.py:47-66]()

## CPU and Memory Access

The State object provides access to the CPU and memory through the `cpu` and `mem` properties:

```python
# CPU register access
eax = state.cpu.EAX
state.cpu.EBX = 0x41414141

# CPU flags
if state.cpu.ZF:  # Zero flag
    # Do something

# Memory access
byte = state.mem[address]
word = state.cpu.read_int(address, 16)  # 16-bit word
state.cpu.write_int(address, value, 32)  # 32-bit word
```

The CPU object exposes all the registers available on the platform architecture (x86, x86-64, etc.).

Sources: [manticore/native/state.py:265-277]()

## Best Practices

1. **Use Selective Hooks**: Avoid hooking every instruction unless necessary, as it can slow down analysis significantly.

2. **Constrain Early**: Add constraints as early as possible to reduce the state space.

3. **Use Timeouts**: Always set a timeout to prevent infinite exploration.

4. **Check for Unreachable States**: After adding constraints, verify they can be satisfied:
   ```python
   if not state.can_be_true(condition):
       print("Constraint cannot be satisfied")
   ```

5. **Manage Memory Usage**: Use `m.kill_state(state)` to remove states you're no longer interested in.

6. **Use Concrete Values When Possible**: Pure symbolic execution can be expensive, so use concrete values when appropriate.

Sources: [manticore/native/manticore.py:100-166](), [manticore/native/state.py:140-263]()

## Limitations and Considerations

1. **Performance**: Symbolic execution is computationally expensive. Complex binaries with many paths can take a long time to analyze.

2. **External Environment**: Interactions with the network, filesystem, or other external resources are modeled and may not behave exactly like a real system.

3. **State Explosion**: The number of states can grow exponentially with each symbolic branch. Use constraints and hooks to focus the analysis.

4. **Library Functions**: System libraries are emulated by Manticore and may not have complete implementations.

5. **Floating-Point Operations**: Symbolic execution of floating-point operations has limitations.

---

# Page: Property Verification

# Property Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gotchas.rst](docs/gotchas.rst)
- [docs/index.rst](docs/index.rst)
- [docs/verifier.rst](docs/verifier.rst)
- [manticore/__init__.py](manticore/__init__.py)
- [manticore/ethereum/verifier.py](manticore/ethereum/verifier.py)
- [scripts/run_tests.sh](scripts/run_tests.sh)
- [tests/ethereum/test_regressions.py](tests/ethereum/test_regressions.py)

</details>



## Introduction

Property verification is a feature in Manticore that enables formal verification of smart contract properties through symbolic execution. This feature allows developers to define specific properties that a smart contract should always satisfy, and then use Manticore to systematically explore possible contract states to verify whether these properties can be violated.

Unlike standard testing which examines specific inputs, Manticore's property verification examines all possible execution paths, identifying edge cases that might otherwise be missed. The verification process attempts to find counter-examples by exploring the contract's state space and checking if properties can be violated under any conditions.

For binary analysis features, see [Python API for Binary Analysis](#4.3).

Sources: [docs/verifier.rst:1-11](), [manticore/ethereum/verifier.py:1-4]()

## The Manticore Verifier Tool

Manticore provides a dedicated command-line tool called `manticore-verifier` for property-based symbolic execution. This tool is installed alongside Manticore and can be run as follows:

```
$ manticore-verifier your_contract.sol --contract_name ContractName
```

The verifier initializes an emulated blockchain environment with configurable accounts and sends various symbolic transactions to the target contract, trying to find ways to break the specified properties.

```mermaid
flowchart TD
    subgraph "Manticore Verifier Workflow"
        direction TB
        Input["Input Contract with Properties"] --> Verifier["manticore-verifier"]
        Verifier --> Setup["Setup Environment"]
        Setup --> Deploy["Deploy Contract"]
        Deploy --> ExploreState["Explore Contract State"]
        ExploreState --> SendTx["Send Symbolic Transaction"]
        SendTx --> CheckProperty["Test Properties"]
        CheckProperty -->|"Found violation?"| Report["Generate Counter-example"]
        CheckProperty -->|"No violation"| Continue["Continue Exploration"]
        Continue --> |"Stop condition met?"| StopExploration["Stop Exploration"]
        Continue --> |"Stop condition not met"| SendTx
        StopExploration --> GenerateReport["Generate Final Report"]
    end
```

Sources: [manticore/ethereum/verifier.py:47-117](), [docs/verifier.rst:1-11]()

## Writing Properties in Smart Contracts

Properties are written directly in the smart contract as special methods. By default, the verifier identifies property methods by names matching the regular expression `crytic_.*`.

### Normal Properties

Normal properties are methods that should always return `true` under all valid contract states. They are used to express invariants or post-conditions that the contract must maintain. If the verifier finds a way to make a normal property return `false`, it reports the property as failing.

Example of a normal property:

```solidity
function crytic_test_balance() view public returns (bool) {
    return balances[msg.sender] <= 10000; // Ensure no one can have more than 10000 tokens
}
```

### Reverting Properties

Reverting properties are methods that should always revert under all valid contract states. These properties are identified by having "revert" in their name. If the verifier finds a way to execute a reverting property without it reverting, it reports the property as failing.

Example of a reverting property:

```solidity
function crytic_test_must_always_revert() view public returns (bool) {
    // This function should never be callable
    return true;
}
```

Sources: [docs/verifier.rst:13-47](), [manticore/ethereum/verifier.py:290-324]()

## Verifier Execution Model

The following diagram illustrates how the verifier executes properties to check for violations:

```mermaid
sequenceDiagram
    participant User
    participant Verifier as "manticore-verifier"
    participant Contract as "Target Contract"
    participant Oracle as "Property Oracle"
    
    User->>Verifier: Run verification
    Verifier->>Contract: Deploy contract
    loop Exploration
        Verifier->>Contract: Send symbolic transaction
        Contract-->>Verifier: Update contract state
        Note over Verifier: Create snapshot of current states
        Verifier->>Oracle: Check all properties
        Oracle-->>Verifier: Property results
        Note over Verifier: Restore states from snapshot
        Verifier->>Verifier: Check stopping conditions
    end
    Verifier->>User: Report verification results
```

The key components of the execution model include:

1. **Deployment**: The contract is deployed to an emulated blockchain environment.

2. **Exploration**: The verifier sends symbolic transactions to explore the contract's state space, creating new states when branches are encountered.

3. **Property Testing**: For each explored state, all properties are checked:
   - Normal properties are expected to return `true`
   - Reverting properties are expected to revert

4. **Counter-example Generation**: When a property violation is found, a testcase is generated that provides the exact sequence of transactions needed to reproduce the violation.

5. **Stopping Conditions**: The exploration stops when any of these conditions are met:
   - Maximum number of transactions reached
   - Desired code coverage achieved
   - No coverage progress in the last transaction
   - Maximum number of failing properties found
   - Timeout reached

Sources: [manticore/ethereum/verifier.py:183-236](), [manticore/ethereum/verifier.py:242-329]()

## Configuration Options

The verifier can be configured with various command-line options:

| Option | Description |
|--------|-------------|
| `--contract_name CONTRACT_NAME` | The target contract name defined in the source code |
| `--propre PROPRE` | A regular expression for selecting properties (default: `crytic_.*`) |
| `--maxt MAXT` | Maximum transaction count to explore (default: 3) |
| `--maxcov MAXCOV` | Stop after reaching this code coverage percentage (default: 100) |
| `--maxfail MAXFAIL` | Stop after this many properties fail (default: all properties) |
| `--timeout TIMEOUT` | Exploration timeout in seconds (default: 240) |
| `--deployer DEPLOYER` | Address of account used to deploy the contract |
| `--senders SENDERS` | Comma-separated list of addresses for sending transactions |
| `--psender PSENDER` | Address from where properties are tested |

These options can be used to control the scope and depth of the verification process.

Sources: [manticore/ethereum/verifier.py:355-438](), [docs/verifier.rst:49-111]()

## User Accounts in Property Verification

The verifier uses different accounts for different roles in the verification process:

```mermaid
graph LR
    subgraph "Accounts in Property Verification"
        Deployer["Deployer Account<br/>(Contract Creator)"]
        Senders["Sender Accounts<br/>(Transaction Senders)"]
        PChecker["Property Checker Account<br/>(Property Tester)"]
        
        Deployer -->|"deploys"| Contract["Target Contract"]
        Senders -->|"send transactions to"| Contract
        Contract -->|"explores state space"| States["Contract States"]
        PChecker -->|"checks properties on"| States
    end
```

1. **Deployer Account**: Used to deploy the target contract. This account typically holds special privileges in the contract, such as admin or owner rights.

2. **Sender Accounts**: Used to send symbolic transactions to the contract, exploring its state space. These accounts represent normal users interacting with the contract.

3. **Property Checker Account**: Used to test property methods after each state transition. This is typically a separate account to ensure properties are tested from a neutral perspective.

You can specify these accounts using command-line options or a YAML configuration file.

Sources: [manticore/ethereum/verifier.py:144-171](), [docs/verifier.rst:57-83]()

## Implementation Details

The property verification system implements a multi-stage process:

1. **Setup Phase**:
   - Create the Manticore EVM instance
   - Register plugins to filter function calls
   - Create accounts for deployers, senders, and property checkers
   - Deploy the target contract

2. **Exploration Phase**:
   - Filter out property methods during state exploration
   - Send symbolic transactions to the contract
   - Monitor coverage and state growth
   - Take snapshots of the explored states

3. **Property Checking Phase**:
   - Filter to include only property methods
   - Call property methods on all explored states
   - For each property method:
     - Check if it returns the expected value (true for normal properties)
     - Check if it reverts (for reverting properties)
   - Generate testcases for failing properties

4. **Reporting Phase**:
   - Summarize the results for each property
   - Display failing properties with testcase references
   - Report coverage statistics

Sources: [manticore/ethereum/verifier.py:242-352]()

## Understanding Property Verification Results

When the verifier completes its execution, it produces a table showing the status of each property:

```
+-------------------------+------------+
|      Property Named     |   Status   |
+-------------------------+------------+
|   crytic_test_balance   | failed (0) |
| crytic_test_must_revert |   passed   |
+-------------------------+------------+
```

For failing properties, the number in parentheses indicates the testcase number that demonstrates the violation. You can examine the testcase files in the workspace directory to understand the exact sequence of transactions that led to the property violation.

The verifier also generates detailed execution traces and test cases in the workspace directory, which can be used to understand and fix the issues identified during verification.

Sources: [manticore/ethereum/verifier.py:330-353](), [docs/verifier.rst:112-166]()

## Example Workflow

Here's a typical workflow for property verification with Manticore:

1. Write a smart contract with property methods that express desired invariants.
2. Run `manticore-verifier` on the contract.
3. Examine the results to identify failing properties.
4. Study the generated testcases to understand how the properties can be violated.
5. Fix the contract code to prevent the violations.
6. Re-run verification to confirm the fixes.

This iterative process helps ensure that your smart contracts behave as expected under all possible conditions.

Sources: [docs/verifier.rst:113-166]()

## Integration with Manticore Core

The property verifier is integrated with the core Manticore framework, leveraging its symbolic execution capabilities. The diagram below shows how the verifier relates to other components in Manticore:

```mermaid
graph TD
    subgraph "Manticore Framework"
        ManticoreBase["ManticoreBase"]
        ManticoreEVM["ManticoreEVM"]
        SMTSolver["SMT Solver"]
        State["State Management"]
        
        ManticoreBase --> ManticoreEVM
        ManticoreEVM --> State
        State --> SMTSolver
    end
    
    subgraph "Property Verification"
        Verifier["manticore-verifier"]
        PropertyMethods["Property Methods"]
        TestcaseGen["Testcase Generator"]
        
        Verifier --> ManticoreEVM
        Verifier --> PropertyMethods
        Verifier --> TestcaseGen
    end
    
    subgraph "User Interface"
        CLI["Command Line Interface"]
        Reports["Verification Reports"]
        
        CLI --> Verifier
        Verifier --> Reports
    end
```

The verifier uses the ManticoreEVM class from the core framework to create and manipulate execution states. It also utilizes the constraint solving capabilities to determine if properties can be violated.

Sources: [manticore/ethereum/verifier.py:124-126](), [manticore/__init__.py:1-21]()

## Limitations and Considerations

When using property verification, keep these considerations in mind:

1. **Execution Depth**: The verifier is bounded by the maximum transaction count. Complex vulnerabilities that require many transactions might not be detected.

2. **Coverage Limits**: The verifier stops when no new coverage is gained, which might not explore all relevant states.

3. **Timeout**: Long-running verifications might be terminated by the timeout, potentially missing violations.

4. **Contract Size**: Large contracts with complex logic might lead to state explosion, making verification challenging.

5. **External Dependencies**: Contracts that interact with external contracts or oracles might not be fully verifiable without modeling those dependencies.

By understanding these limitations, you can design more effective property tests and interpret verification results appropriately.

Sources: [manticore/ethereum/verifier.py:184-197](), [docs/verifier.rst:84-111]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/requirements.txt](docs/requirements.txt)
- [setup.py](setup.py)

</details>



This document provides an overview of Manticore's advanced capabilities that extend beyond basic symbolic execution. These features enable more complex analysis scenarios, performance optimizations, and integration with external tools. For specific details about the Plugin System, see [Plugin System](#5.1), for Concolic Execution see [Concolic Execution](#5.2), and for the Manticore Server see [Manticore Server](#5.3).

## Multiple SMT Solver Integration

Manticore supports multiple SMT (Satisfiability Modulo Theories) solvers for constraint solving during symbolic execution. This flexibility allows you to choose the most appropriate solver for your specific analysis needs or leverage multiple solvers simultaneously.

```mermaid
flowchart TD
    subgraph "Constraint Management"
        SymState["Symbolic State"] --> Constraints["Constraint Set"]
        Constraints --> |"Translate to SMTLIB"| SolverInterface["Solver Interface"]
        
        SolverInterface --> Z3["Z3 Solver"]
        SolverInterface --> Yices["Yices Solver"]
        SolverInterface --> CVC4["CVC4 Solver"]
        SolverInterface --> Boolector["Boolector Solver"]
        SolverInterface --> Portfolio["Portfolio Solver"]
        
        Z3 --> |"SAT/UNSAT"| Result["Solving Result"]
        Yices --> |"SAT/UNSAT"| Result
        CVC4 --> |"SAT/UNSAT"| Result
        Boolector --> |"SAT/UNSAT"| Result
        Portfolio --> |"Fastest Result"| Result
        
        Result --> SymState
    end
```

### Supported Solvers

- **Z3**: Microsoft's high-performance theorem prover
- **Yices**: SRI's solver (default as of version 0.3.5)
- **CVC4**: Automated reasoning tool from Stanford
- **Boolector**: Specialized for bit-vectors and arrays

### Portfolio Solver

The Portfolio solver is a significant performance optimization that runs multiple SMT solvers in parallel and uses the result from whichever solver finishes first.

```python
# Setting solver via configuration
from manticore.core.smtlib.solver import Z3Solver, YicesSolver
solver = Z3Solver.instance()  # Get solver instance
```

Sources: [setup.py:72-77](), [CHANGELOG.md:51-55]()

## Snapshot System

Manticore's snapshot system allows saving and restoring execution state, enabling efficient exploration of complex programs by avoiding redundant analysis of common prefixes.

```mermaid
sequenceDiagram
    participant User
    participant Manticore
    participant State
    participant Storage
    
    User->>Manticore: Create snapshot
    Manticore->>State: Capture current state
    State->>Storage: Serialize state data
    Storage-->>Manticore: Snapshot ID
    Manticore-->>User: Snapshot ID
    
    Note over User,Storage: Later in execution
    
    User->>Manticore: Restore snapshot(ID)
    Manticore->>Storage: Retrieve state data
    Storage-->>Manticore: Serialized state
    Manticore->>State: Restore execution state
    Manticore-->>User: Restored execution
```

### API Usage

The snapshot system provides a way to save a state at a specific point and return to it later, which is particularly useful for deep state exploration or testing alternate execution paths.

Sources: [CHANGELOG.md:126]()

## State Serialization

Manticore provides a streamlined state serialization interface that allows for efficient storage and transfer of execution states. This feature is critical for saving execution progress, enabling distributed analysis, and supporting the snapshot system.

### Features

- Transparent compression for state files to reduce storage requirements
- Support for different serialization backends, including file system and Redis
- API for user-defined serializers and storage backends

Sources: [CHANGELOG.md:126-128](), [CHANGELOG.md:161-162]()

## Fork Policies

Fork policies provide fine-grained control over how Manticore handles state forking during symbolic execution. They can significantly improve performance by reducing unnecessary state explosion.

```mermaid
graph TD
    subgraph "Fork Policy System"
        SymExec["Symbolic Execution"]
        CondBranch["Conditional Branch"]
        ForkPolicy["Fork Policy"]
        
        SymExec --> CondBranch
        CondBranch --> ForkPolicy
        ForkPolicy --> |"Fork"| MultipleStates["Create Multiple States"]
        ForkPolicy --> |"Don't Fork"| SingleState["Continue with Single State"]
        ForkPolicy --> |"Explicit Values"| ExplicitValues["Provide Specific Values"]
        
        MultipleStates --> SymExec
        SingleState --> SymExec
        ExplicitValues --> SymExec
    end
```

### Available Policies

- **Explicit values**: Provide specific values for symbolic variables to constrain exploration
- **Fast fail**: Exit after first state exception to quickly identify issues

Sources: [CHANGELOG.md:26-27](), [CHANGELOG.md:31-33]()

## Parallel Processing

Manticore supports parallel processing for faster analysis, utilizing multiple cores to explore different states simultaneously.

```mermaid
graph TD
    subgraph "Parallel Execution"
        Manticore["ManticoreBase"]
        WorkerPool["Worker Pool"]
        
        Manticore --> |"Distribute States"| WorkerPool
        
        WorkerPool --> Worker1["Worker 1"]
        WorkerPool --> Worker2["Worker 2"]
        WorkerPool --> WorkerN["Worker N"]
        
        Worker1 --> |"Explore States"| Results1["Results 1"]
        Worker2 --> |"Explore States"| Results2["Results 2"] 
        WorkerN --> |"Explore States"| ResultsN["Results N"]
        
        Results1 --> |"Aggregate"| FinalResults["Aggregate Results"]
        Results2 --> |"Aggregate"| FinalResults
        ResultsN --> |"Aggregate"| FinalResults
    end
```

### Configuration Options

- Threading (default as of version 0.3.5)
- Multiprocessing
- Control over the number of parallel workers

Sources: [CHANGELOG.md:85-86]()

## Advanced Memory Models

Manticore includes specialized memory models to handle different analysis scenarios, particularly for symbolic memory operations.

### LazySMemory

A research-oriented memory model that allows for symbolic memory indexing without concretization, enabling more thorough analysis of programs with complex memory access patterns.

Sources: [CHANGELOG.md:368-369]()

## Integration with External Tools

Manticore can be integrated with various external tools and services to extend its capabilities or incorporate it into larger analysis pipelines.

```mermaid
graph TB
    subgraph "Manticore External Integration"
        Manticore["Manticore Core"]
        
        subgraph "External Services"
            GRPC["gRPC Server"]
            Verifier["manticore-verifier"]
            REST["REST API (MATE)"]
        end
        
        subgraph "Development Tools"
            Coverage["Coverage Reports"]
            BinaryNinja["Binary Ninja"]
        end
        
        subgraph "Solvers"
            Z3["Z3"]
            Yices["Yices"]
            CVC4["CVC4"]
            Boolector["Boolector"]
        end
        
        Manticore <--> GRPC
        Manticore <--> Verifier
        Manticore <--> REST
        
        Manticore --> Coverage
        Manticore <--> BinaryNinja
        
        Manticore <--> Z3
        Manticore <--> Yices
        Manticore <--> CVC4
        Manticore <--> Boolector
    end
```

### Notable Integrations

- **manticore-verifier**: Tool for checking properties of smart contracts
- **MATE**: Merged Analysis To prevent Exploits, providing REST API interaction with Manticore
- **Binary visualization**: Support for using Binary Ninja for visualization

Sources: [README.md:287-293](), [CHANGELOG.md:98](), [CHANGELOG.md:719]()

## Performance Optimization Features

Manticore includes several features designed specifically to improve performance during symbolic execution.

### Constant Folding

Optimizes expression evaluation by pre-computing constant expressions, reducing the complexity of queries sent to the SMT solver.

### Expression Simplification

Automatically simplifies symbolic expressions before sending them to the solver, improving solving speed and reducing memory usage.

### Memory Optimizations

- Use of `__slots__` to reduce memory usage in the expression system
- Improved array serialization performance
- Optimized expression management

Sources: [CHANGELOG.md:27-29](), [CHANGELOG.md:86-87](), [CHANGELOG.md:129](), [CHANGELOG.md:135-138]()

## Testcase Generation and Analysis

Manticore provides advanced features for generating and analyzing testcases from symbolic execution.

### Input Generation

- Automatic production of concrete inputs that result in specific program states
- Support for generating inputs that satisfy specific constraints
- API for extracting test cases with specific properties

```mermaid
graph LR
    subgraph "Testcase Generation"
        SymExec["Symbolic Execution"]
        Path["Execution Path"]
        Constraints["Path Constraints"]
        Solver["SMT Solver"]
        TestCase["Concrete Testcase"]
        
        SymExec --> Path
        Path --> Constraints
        Constraints --> Solver
        Solver --> |"Satisfying Solution"| TestCase
    end
```

### Property Verification

The `manticore-verifier` tool allows for property-based verification of smart contracts, enabling formal verification of security properties.

Sources: [README.md:29-30](), [CHANGELOG.md:98](), [README.md:111-117]()

## Configuration System

Manticore includes a robust configuration system that allows customization of various aspects of its behavior.

### Features

- Configuration via file or API
- Context managers for temporary configurations
- Support for solver parameters (timeout, memory limits)
- Platform-specific configuration options

```python
# Example of using configuration context manager
from manticore.utils.config import config

with config.copy(core.timeout = 30):
    # Operations with 30-second timeout
    pass
```

Sources: [CHANGELOG.md:332-333](), [CHANGELOG.md:416-418]()

## Advanced Ethereum Features

For Ethereum smart contract analysis, Manticore includes several advanced features to improve effectiveness and performance.

### Symbolic SHA3 Strategies

Multiple strategies for handling SHA3 operations symbolically, allowing for more thorough analysis of contracts that use cryptographic hashing.

### Gas Modeling

Configurable gas calculation to balance between analysis accuracy and performance.

Sources: [CHANGELOG.md:100](), [CHANGELOG.md:177-178](), [CHANGELOG.md:326-327]()

## Customizable Execution Hooks

Manticore provides a powerful system of execution hooks that allow fine-grained control and instrumentation of the analysis process.

### Types of Hooks

- Instruction-level hooks (pre and post execution)
- State-specific hooks
- Syscall-specific hooks
- Memory access hooks

```python
# Example of using hooks
@m.hook(0x400ca0)
def hook(state):
    cpu = state.cpu
    print('Register value:', cpu.EAX)
```

Sources: [README.md:183-189](), [CHANGELOG.md:152](), [CHANGELOG.md:46](), [CHANGELOG.md:191]()

## Conclusion

Manticore's advanced features provide powerful capabilities for extending and customizing symbolic execution analysis. By leveraging these features, users can adapt Manticore to a wide range of analysis scenarios, optimize performance for specific use cases, and integrate with other tools in a larger security analysis workflow.

The combination of these advanced features makes Manticore a highly flexible and powerful tool for binary and smart contract analysis, capable of addressing complex security challenges through customizable symbolic execution.

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manticore/core/plugin.py](manticore/core/plugin.py)
- [manticore/ethereum/cli.py](manticore/ethereum/cli.py)
- [manticore/ethereum/plugins.py](manticore/ethereum/plugins.py)
- [manticore/platforms/decree.py](manticore/platforms/decree.py)
- [tests/ethereum/test_detectors.py](tests/ethereum/test_detectors.py)

</details>



The Plugin System is a core extension mechanism in Manticore that allows customizing its behavior without modifying the framework itself. This page explains how the plugin architecture works, the built-in plugins available, and how to create custom plugins.

## Overview

Manticore's plugin system provides a standardized way to hook into various events during execution. Plugins can monitor state changes, manipulate execution flow, collect data, generate reports, and implement custom analysis logic.

```mermaid
flowchart TD
    subgraph "Manticore Core"
        ManticoreBase["ManticoreBase"]
        EventSystem["Event System"]
        StateManager["State Management"]
    end
    
    subgraph "Plugin System"
        PluginRegistry["Plugin Registry"]
        Plugin["Base Plugin Class"]
        Callbacks["Event Callbacks"]
        Context["Plugin Context"]
    end
    
    subgraph "Concrete Plugins"
        CorePlugins["Core Plugins\n(Tracer, Profiler, etc.)"]
        EVMPlugins["EVM Plugins\n(FilterFunctions, etc.)"]
        DetectorPlugins["Detector Plugins"]
        CustomPlugins["Custom Plugins"]
    end
    
    ManticoreBase --> EventSystem
    EventSystem --> Callbacks
    Plugin --> Callbacks
    ManticoreBase --> PluginRegistry
    PluginRegistry --> Plugin
    Plugin --> Context
    Plugin --> CorePlugins
    Plugin --> EVMPlugins
    Plugin --> DetectorPlugins
    Plugin --> CustomPlugins
    StateManager --> EventSystem
```

Sources: [manticore/core/plugin.py:37-100]()

## Plugin Architecture

### The Plugin Base Class

All plugins in Manticore inherit from the `Plugin` base class, which provides the core functionality for interacting with Manticore:

```mermaid
classDiagram
    class Plugin {
        +manticore: ManticoreBase
        -_enabled_key: str
        -_plugin_context_name: str
        +__init__()
        +enable()
        +disable()
        +is_enabled()
        +name() str
        +unique_name() str
        +locked_context()
        +context
        +on_register()
        +on_unregister()
        +generate_testcase()
        +[various callbacks]()
    }
    
    Plugin <|-- Tracer
    Plugin <|-- Profiler
    Plugin <|-- Visited
    Plugin <|-- InstructionCounter
    Plugin <|-- ExamplePlugin
```

The `Plugin` base class uses a metaclass called `DecorateAllMeta` that automatically wraps all callback methods to check if the plugin is enabled before executing them.

Sources: [manticore/core/plugin.py:17-34](), [manticore/core/plugin.py:37-105]()

### Plugin Context

Plugins have access to a shared context mechanism that allows storing and retrieving data, even in parallel execution environments:

1. **Global Context**: Shared across all plugins through `manticore.context`
2. **Plugin-specific Context**: Each plugin has its own namespace in the context through `plugin.context` or `plugin.locked_context()`

The `locked_context()` method provides thread-safe access to the plugin's context, which is crucial for proper operation in parallel execution environments.

Sources: [manticore/core/plugin.py:69-84](), [manticore/core/plugin.py:86-92]()

### Plugin Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Manticore
    participant Plugin
    participant EventSystem

    User->>Manticore: Create Manticore instance
    User->>Manticore: register_plugin(plugin)
    Manticore->>Plugin: Set manticore reference
    Manticore->>Plugin: on_register()
    Manticore->>EventSystem: Register plugin callbacks
    
    User->>Manticore: run()
    Manticore->>Plugin: will_run_callback()
    loop Execution
        EventSystem->>Plugin: Various event callbacks
    end
    Manticore->>Plugin: did_run_callback()
    
    User->>Manticore: unregister_plugin(plugin)
    Manticore->>Plugin: on_unregister()
    Manticore->>EventSystem: Unregister plugin callbacks
```

1. **Registration**: When a plugin is registered with Manticore, its `manticore` attribute is set, and its `on_register()` method is called.
2. **Execution**: During execution, various callbacks are triggered based on execution events.
3. **Unregistration**: When a plugin is unregistered, its `on_unregister()` method is called.

Sources: [manticore/core/plugin.py:94-100](), [manticore/ethereum/cli.py:91-153]()

### Event Callbacks

The Plugin system provides numerous callback methods that plugins can implement to respond to various events during execution. These callbacks serve as hooks into different stages of the symbolic execution process:

| Callback Category | Example Callbacks | Purpose |
|-------------------|-------------------|---------|
| Execution | `will_execute_instruction_callback`, `did_execute_instruction_callback` | Track instruction execution |
| Memory | `will_read_memory_callback`, `did_read_memory_callback` | Monitor memory access |
| State | `will_fork_state_callback`, `did_fork_state_callback` | Track state forking |
| Lifecycle | `will_run_callback`, `did_run_callback` | Hook into execution lifecycle |
| Transaction | `will_open_transaction_callback`, `will_close_transaction_callback` | Monitor transactions (for EVM) |
| Solver | `will_solve_callback`, `did_solve_callback` | Track constraint solving |

The extensive callback system allows plugins to observe virtually every aspect of symbolic execution.

Sources: [manticore/core/plugin.py:347-414]()

## Built-in Plugins

Manticore includes several built-in plugins for common tasks:

### Core Plugins

| Plugin | Purpose |
|--------|---------|
| `Tracer` | Records execution trace (PCs visited) |
| `ExtendedTracer` | Records detailed execution trace including register values |
| `Visited` | Tracks visited program locations |
| `InstructionCounter` | Counts executed instructions |
| `Profiler` | Profiles Manticore execution |

Sources: [manticore/core/plugin.py:126-345]()

### Ethereum Platform Plugins

| Plugin | Purpose |
|--------|---------|
| `FilterFunctions` | Constrains transactions to specific contract functions |
| `LoopDepthLimiter` | Prevents infinite loops by limiting execution depth |
| `VerboseTrace` | Generates detailed execution traces for EVM |
| `KeepOnlyIfStorageChanges` | Discards states where storage doesn't change |
| `SkipRevertBasicBlocks` | Avoids exploring basic blocks that end in REVERT |

Sources: [manticore/ethereum/plugins.py:15-272]()

### Example Plugin Usage

Manticore typically registers plugins during initialization or before starting the analysis:

```python
from manticore.ethereum import ManticoreEVM
from manticore.ethereum.plugins import FilterFunctions
from manticore.core.plugin import Profiler

# Create Manticore instance
m = ManticoreEVM()

# Register plugins
m.register_plugin(Profiler())
m.register_plugin(FilterFunctions(depth='human', mutability='constant', include=False))

# Run analysis
m.multi_tx_analysis('contract.sol')
```

Sources: [manticore/ethereum/cli.py:89-128]()

## Writing Custom Plugins

Creating a custom plugin involves subclassing the `Plugin` base class and implementing the desired callbacks:

### Basic Plugin Structure

```python
from manticore.core.plugin import Plugin

class MyPlugin(Plugin):
    def will_run_callback(self, state):
        """Called at the beginning of execution"""
        print("Starting execution")

    def did_execute_instruction_callback(self, state, prev_pc, target_pc, instruction):
        """Called after each instruction execution"""
        # Track or modify execution here
        pass
    
    def generate_testcase(self, state, testcase, message):
        """Called when generating a testcase"""
        # Add custom data to the testcase
        with testcase.open_stream("my_data") as f:
            f.write("Custom testcase data")
```

### Storing Data in Plugin Context

Custom plugins can use the context mechanism to store data:

```python
def will_run_callback(self, state):
    # Initialize data in the plugin's context
    with self.locked_context() as context:
        context['counter'] = 0

def did_execute_instruction_callback(self, state, prev_pc, target_pc, instruction):
    # Update data in the plugin's context
    with self.locked_context() as context:
        context['counter'] += 1
        
    # Access data in the plugin's context (non-thread-safe)
    counter = self.context.get('counter', 0)
```

### Enable/Disable Plugin

Plugins can be enabled or disabled dynamically:

```python
# Disable the plugin temporarily
plugin.disable()

# Enable the plugin again
plugin.enable()

# Check if the plugin is enabled
if plugin.is_enabled():
    # Do something
```

Sources: [manticore/core/plugin.py:37-100]()

## Advanced Example: ExamplePlugin

The `ExamplePlugin` class demonstrates all the available callbacks in the plugin system:

```mermaid
flowchart TD
    subgraph "Plugin Events Flow"
        direction TB
        Start["Start Analysis"]
        End["End Analysis"]
        
        Start --> will_run["will_run_callback"]
        will_run --> Execution["Execution Loop"]
        
        subgraph "Execution Loop"
            direction LR
            will_decode["will_decode_instruction_callback"]
            will_execute["will_execute_instruction_callback"]
            did_execute["did_execute_instruction_callback"]
            
            will_read_reg["will_read_register_callback"]
            did_read_reg["did_read_register_callback"]
            
            will_write_reg["will_write_register_callback"]
            did_write_reg["did_write_register_callback"]
            
            will_read_mem["will_read_memory_callback"]
            did_read_mem["did_read_memory_callback"]
            
            will_write_mem["will_write_memory_callback"]
            did_write_mem["did_write_memory_callback"]
            
            will_fork["will_fork_state_callback"]
            did_fork["did_fork_state_callback"]
        end
        
        Execution --> did_run["did_run_callback"]
        did_run --> End
    end
```

The example plugin logs all events during execution, making it a valuable reference for understanding the order and context of callback invocations.

Sources: [manticore/core/plugin.py:347-414]()

## Integration with Other Systems

The plugin system integrates with other Manticore components through various mechanisms:

1. **State Management**: Plugins can observe and manipulate states through state-related callbacks
2. **Workspace**: Plugins can access the workspace to save results
3. **Solver Integration**: Plugins can observe and interact with the constraint-solving process
4. **Platform-specific Features**: Platform-specific plugins can access platform-specific functionality

For example, the `IntrospectionAPIPlugin` provides detailed information about state transitions, enabling external tools to track the execution progress.

Sources: [manticore/core/plugin.py:417-703]()

## Summary

Manticore's plugin system provides a flexible and powerful way to extend and customize the symbolic execution engine. By implementing the appropriate callbacks, plugins can observe and modify every aspect of the execution process, from instruction execution to state forking and constraint solving.

The system follows a consistent pattern where each event in the execution process has corresponding "will_" and "did_" callbacks, allowing plugins to act both before and after the event occurs. This design, combined with the context mechanism for storing data, enables the development of sophisticated analysis tools and extensions.

---

# Page: Concolic Execution

# Concolic Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/script/concolic.py](examples/script/concolic.py)
- [tests/README.md](tests/README.md)

</details>



## Purpose and Scope

This document describes Manticore's implementation of concolic execution, a hybrid approach combining concrete execution with symbolic execution. Concolic execution (a blend of the words "concrete" and "symbolic") helps discover program paths by using concrete inputs to guide symbolic exploration, enabling more efficient test generation and bug finding.

## Introduction to Concolic Execution

Concolic execution combines concrete and symbolic execution to leverage the strengths of both approaches. It begins with concrete inputs, executes the program, and then uses symbolic execution along the same path to gather constraints. These constraints are then manipulated to generate new inputs that explore different execution paths.

```mermaid
flowchart TD
    subgraph "Concolic Execution Workflow"
        A["Initial Concrete Input"] --> B["Concrete Execution"]
        B --> C["Collect Execution Trace"]
        C --> D["Symbolic Execution\nalong Trace"]
        D --> E["Extract Path Constraints"]
        E --> F["Generate New Inputs\nby Flipping Constraints"]
        F --> G["Add New Inputs to Queue"]
        G --> |"Next input from queue"| B
    end
```

Sources: [examples/script/concolic.py:302-329]()

## Implementation in Manticore

Manticore's implementation of concolic execution is available as an example script that demonstrates how to combine Manticore's concrete and symbolic execution capabilities. The implementation has some limitations but serves as a practical demonstration of the concept.

```mermaid
graph TD
    subgraph "Manticore Concolic Execution Components"
        CI["ConcreteInput"] --> CR["ConcreteRun\nExtendedTracer"]
        CR --> TR["TraceCollection"]
        TR --> SR["SymbolicRun\nFollower"]
        SR --> CS["ConstraintSolver"]
        CS --> CP["ConstraintPermutation"]
        CP --> NI["NewInputs"]
        NI --> |"Queue"| CI
    end
```

Sources: [examples/script/concolic.py:47-65](), [examples/script/concolic.py:176-191](), [examples/script/concolic.py:193-219]()

### Key Components

1. **Trace Collection**: Uses ExtendedTracer plugin to record the execution trace during concrete runs
2. **Symbolic Execution**: Uses the Follower plugin to guide symbolic execution along a concrete trace
3. **Constraint Manipulation**: Flips constraints to generate new inputs that explore different paths
4. **Queue Management**: Maintains a queue of inputs to explore

Sources: [examples/script/concolic.py:47-65](), [examples/script/concolic.py:193-219]()

### Workflow in Detail

1. **Start with a Concrete Input**

The process begins with an initial concrete input that is used to execute the program.

```python
# Initial concrete input (example uses 3 integers as input)
stdin = ints2inp(0, 5, 0)
```

2. **Execute Concretely and Collect Trace**

The program is executed with the concrete input, and a trace of the execution is collected using the ExtendedTracer plugin.

```python
def concrete_run_get_trace(inp):
    m1 = Manticore.linux(prog, concrete_start=inp, workspace_url="mem:")
    t = ExtendedTracer()
    m1.register_plugin(t)
    m1.run()
    for st in m1.all_states:
        return t.get_trace(st)
```

3. **Run Symbolic Execution Following the Trace**

A symbolic execution is then performed along the same path using the Follower plugin.

```python
def symbolic_run_get_cons(trace):
    m2 = Manticore.linux(prog, workspace_url="mem:")
    f = Follower(trace)
    m2.register_plugin(f)
    # ... (collect constraints and input data)
    return constraints, datas
```

4. **Generate New Inputs by Manipulating Constraints**

The constraints collected during symbolic execution are manipulated to generate new inputs that explore different paths.

```mermaid
flowchart TD
    subgraph "Constraint Manipulation Process"
        A["Original Constraints"] --> B["Identify New Constraints"]
        B --> C["Generate Permutations\nby Flipping Constraints"]
        C --> D["Check Satisfiability"]
        D --> E["Queue Satisfiable\nConstraint Sets"]
        E --> F["Solve for Concrete Inputs"]
    end
```

Sources: [examples/script/concolic.py:67-89](), [examples/script/concolic.py:113-156](), [examples/script/concolic.py:233-259]()

5. **Continue Exploration Until Queue is Empty**

New inputs are added to a queue, and the process repeats until the queue is empty, which means all feasible paths have been explored.

```python
while not q.empty():
    log(f"get constraint set from queue, queue size: {q.qsize()}")
    cons = q.get()
    inp = input_from_cons(cons, datas)
    to_queue, new_datas = concrete_input_to_constraints(inp, cons)
    # ... (add new constraint sets to queue)
```

Sources: [examples/script/concolic.py:317-326]()

## Constraint Manipulation

A key aspect of concolic execution is how constraints are manipulated to generate new inputs. In Manticore's implementation, this is done by:

1. **Identifying New Constraints**: Determining which constraints were added in the most recent execution
2. **Flipping Constraints**: Negating or modifying constraints to force exploration of different branches
3. **Checking Satisfiability**: Ensuring that the new constraint sets are satisfiable before queueing them

### Constraint Flipping

The `flip` function is used to negate constraints, typically changing branch conditions to force exploration of different paths:

```python
def flip(constraint):
    """flips a constraint (Equal)"""
    equal = copy.copy(constraint)
    assert len(equal.operands) == 2
    # assume they are the equal -> ite form that we produce on standard branches
    ite, forcepc = equal.operands
    if not (isinstance(ite, BitVecITE) and isinstance(forcepc, BitVecConstant)):
        return constraint
    # ... (flip the constraint)
    return equal
```

Sources: [examples/script/concolic.py:67-89]()

### Permuting Constraints

The `perm` function generates permutations of constraints by selectively flipping different combinations:

```python
def perm(lst, func):
    """Produce permutations of `lst`, where permutations are mutated by `func`"""
    for i in range(1, 2 ** len(lst)):
        yield [func(item) if (1 << j) & i else item for (j, item) in enumerate(lst)]
```

Sources: [examples/script/concolic.py:113-139]()

## Integration with Manticore

Concolic execution integrates with Manticore's core components, particularly:

1. **State Management**: Uses Manticore's state representation for both concrete and symbolic execution
2. **Plugin System**: Leverages plugins like ExtendedTracer and Follower
3. **Constraint Solving**: Utilizes Manticore's constraint solving capabilities through Z3Solver

```mermaid
graph TD
    subgraph "Manticore Integration"
        CE["ConcolicExecution"] --> |"uses"| M["Manticore"]
        M --> |"provides"| P["PluginSystem"]
        P --> ET["ExtendedTracer"]
        P --> FO["Follower"]
        M --> |"provides"| CS["ConstraintSolver"]
        M --> |"provides"| SM["StateManagement"]
        
        CE --> |"uses"| ET
        CE --> |"uses"| FO
        CE --> |"uses"| CS
        CE --> |"uses"| SM
    end
```

Sources: [examples/script/concolic.py:20-30](), [examples/script/concolic.py:176-219]()

## Limitations and Considerations

The current implementation has several limitations:

1. Limited testing (primarily on the simpleassert example program)
2. Works only for a specific input format (3 integers from stdin)
3. May break if newly discovered branches require additional input
4. Possibility of unnecessary deep copies

```
Limitations
- tested only on the simpleassert example program in examples/
- only works for 3 ints of stdin

Bugs
- Will probably break if a newly discovered branch gets more input/does another read(2)
- possibly unnecessary deepcopies
```

Sources: [examples/script/concolic.py:3-14]()

## Practical Example

A typical usage of concolic execution in Manticore might look like:

1. Define an initial input (e.g., three integers for a program reading from stdin)
2. Run the concolic execution process
3. Collect and analyze the discovered paths

```python
# Define initial input
stdin = ints2inp(0, 5, 0)  # Pack three integers as binary input

# Run concolic execution
to_queue, datas = concrete_input_to_constraints(stdin)
for each in to_queue:
    q.put(each)

# Process queue until empty (explore all paths)
while not q.empty():
    cons = q.get()
    inp = input_from_cons(cons, datas)
    to_queue, new_datas = concrete_input_to_constraints(inp, cons)
    # Add new constraint sets to queue
```

Sources: [examples/script/concolic.py:302-329]()

## Summary

Concolic execution in Manticore combines concrete and symbolic execution to efficiently explore program paths. While the current implementation has limitations, it demonstrates the core concepts and provides a foundation for more advanced implementations.

The approach:
1. Uses concrete execution to obtain real execution traces
2. Applies symbolic execution to generate path constraints
3. Manipulates constraints to generate new inputs
4. Explores paths systematically using a queue-based approach

This technique is particularly useful for binary analysis and finding complex bugs that might be difficult to discover through purely concrete or purely symbolic approaches.

---

# Page: Manticore Server

# Manticore Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/.gitignore](server/.gitignore)
- [server/README.md](server/README.md)
- [server/justfile](server/justfile)
- [server/manticore_server/ManticoreServer.proto](server/manticore_server/ManticoreServer.proto)
- [server/manticore_server/ManticoreServer_pb2.py](server/manticore_server/ManticoreServer_pb2.py)
- [server/manticore_server/ManticoreServer_pb2.pyi](server/manticore_server/ManticoreServer_pb2.pyi)
- [server/manticore_server/ManticoreServer_pb2_grpc.py](server/manticore_server/ManticoreServer_pb2_grpc.py)
- [server/manticore_server/__init__.py](server/manticore_server/__init__.py)
- [server/manticore_server/evm_utils.py](server/manticore_server/evm_utils.py)
- [server/manticore_server/introspect_plugin.py](server/manticore_server/introspect_plugin.py)
- [server/manticore_server/manticore_server.py](server/manticore_server/manticore_server.py)
- [server/manticore_server/native_utils.py](server/manticore_server/native_utils.py)
- [server/pyproject.toml](server/pyproject.toml)
- [server/setup.py](server/setup.py)
- [server/tests/test_ethereum.py](server/tests/test_ethereum.py)
- [server/tests/test_native.py](server/tests/test_native.py)

</details>



The Manticore Server is a gRPC service that provides remote access to the Manticore symbolic execution framework. It allows clients to start, monitor, and control Manticore analysis sessions for both native binaries and Ethereum smart contracts without needing to directly use the Python API.

## Purpose and Scope

This document covers the architecture and functionality of the Manticore Server, including its API, core components, and usage patterns. The server is designed to enable remote interaction with Manticore, making it accessible to non-Python applications or distributed systems. It's particularly useful for creating graphical user interfaces, remote analysis systems, or integrating Manticore into tools written in other languages.

## Architecture Overview

Manticore Server uses gRPC as its communication protocol, providing a language-agnostic interface to Manticore's symbolic execution capabilities.

### System Architecture

```mermaid
graph TD
    subgraph "Client Applications"
        UI["User Interface"]
        RemoteTools["Remote Tools"]
        OtherLangs["Non-Python Clients"]
    end
    
    subgraph "ManticoreServer"
        gRPCService["gRPC Service Interface"]
        ManticoreServicer["ManticoreServicer"]
        InstanceManager["Instance Management"]
    end
    
    subgraph "Instances"
        Wrapper1["ManticoreWrapper UUID1"]
        Wrapper2["ManticoreWrapper UUID2"]
        Wrapper1 -->|"runs"| MCore1["Manticore Instance"]
        Wrapper2 -->|"runs"| MCore2["Manticore Instance"]
    end
    
    UI -->|"gRPC requests"| gRPCService
    RemoteTools -->|"gRPC requests"| gRPCService
    OtherLangs -->|"gRPC requests"| gRPCService
    
    gRPCService -->|"forwards"| ManticoreServicer
    ManticoreServicer -->|"manages"| InstanceManager
    InstanceManager -->|"creates/tracks"| Wrapper1
    InstanceManager -->|"creates/tracks"| Wrapper2
```

Sources: [server/manticore_server/manticore_server.py:87-89](), [server/manticore_server/manticore_server.py:43-86]()

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Server as "ManticoreServer Service"
    participant Servicer as "ManticoreServicer"
    participant Wrapper as "ManticoreWrapper"
    participant Manticore as "Manticore Instance"
    
    Client->>Server: StartNative/StartEVM request
    Server->>Servicer: Forward request
    Servicer->>Manticore: Create new instance
    Servicer->>Wrapper: Create wrapper for instance
    Wrapper->>Wrapper: Start execution thread
    Servicer->>Client: Return instance UUID
    
    Client->>Server: GetStateList request (UUID)
    Server->>Servicer: Forward request
    Servicer->>Wrapper: Get states for UUID
    Wrapper->>Manticore: introspect()
    Manticore->>Wrapper: Return state data
    Wrapper->>Servicer: Format state data
    Servicer->>Client: Return state list
```

Sources: [server/manticore_server/manticore_server.py:132-246](), [server/manticore_server/manticore_server.py:349-405]()

## Core Components

### ManticoreServicer

The `ManticoreServicer` class is the primary implementation of the gRPC service. It handles all client requests and manages Manticore instances.

Key responsibilities:
- Managing multiple concurrent Manticore instances
- Implementing all RPC methods defined in the protocol buffer specification
- Routing log messages from Manticore to clients
- Tracking and controlling execution states

```mermaid
classDiagram
    class ManticoreServicer {
        +Dict[str, ManticoreWrapper] manticore_instances
        +Event stop_event
        +StartNative(NativeArguments) ManticoreInstance
        +StartEVM(EVMArguments) ManticoreInstance
        +Terminate(ManticoreInstance) TerminateResponse
        +GetStateList(ManticoreInstance) ManticoreStateList
        +GetMessageList(ManticoreInstance) ManticoreMessageList
        +CheckManticoreRunning(ManticoreInstance) ManticoreRunningStatus
        +ControlState(ControlStateRequest) ControlStateResponse
        +StopServer(StopServerRequest) StopServerResponse
        -log_callback(str)
    }
```

Sources: [server/manticore_server/manticore_server.py:87-538]()

### ManticoreWrapper

The `ManticoreWrapper` class encapsulates a Manticore instance with additional functionality for remote management:

```mermaid
classDiagram
    class ManticoreWrapper {
        +str uuid
        +Manticore manticore_object
        +deque log_queue
        +Set[int] paused_states
        +Dict[int, StateDescriptor] final_states
        +Dict[int, Set[Callable]] state_callbacks
        +Thread thread
        +start()
        +append_log(str)
    }
```

Key features:
- Unique UUID for instance identification
- Log queue for collecting and retrieving Manticore log messages
- Thread management for asynchronous execution
- State tracking and control (paused states, callbacks)

Sources: [server/manticore_server/manticore_server.py:43-86]()

### Protocol Buffer Messages

The Manticore Server's API is defined using Protocol Buffers. Key message types include:

| Message Type | Description |
|--------------|-------------|
| `ManticoreInstance` | Represents a running Manticore instance with a UUID |
| `NativeArguments` | Arguments for starting native binary analysis |
| `EVMArguments` | Arguments for starting Ethereum smart contract analysis |
| `ManticoreStateList` | Lists states by category (active, waiting, paused, etc.) |
| `ManticoreState` | Information about a specific execution state |
| `ControlStateRequest` | Request for controlling state execution (pause/resume/kill) |
| `Hook` | Definition for execution hooks (find/avoid/custom) |

Sources: [server/manticore_server/ManticoreServer.proto:16-107]()

## API Services

The gRPC service exposes several methods for interacting with Manticore:

```mermaid
graph LR
    subgraph "ManticoreServer Service"
        Start["StartNative / StartEVM"]
        Monitor["GetStateList / GetMessageList / CheckManticoreRunning"]
        Control["Terminate / ControlState / StopServer"]
    end
    
    Client["gRPC Client"] --> Start
    Client --> Monitor
    Client --> Control
    
    Start --> Instances["Manticore Instances"]
    Monitor --> Instances
    Control --> Instances
```

Sources: [server/manticore_server/ManticoreServer.proto:5-14]()

### Starting Analysis

#### StartNative

Starts a Manticore instance to analyze a native binary.

- **Request**: `NativeArguments` - Includes program path, arguments, environment variables, and hooks
- **Response**: `ManticoreInstance` - Contains the UUID of the created instance

The `StartNative` method handles initialization of a Manticore instance for native binary analysis, setting up appropriate plugins and hooks, and launching the analysis in a separate thread.

#### StartEVM

Starts a Manticore instance to analyze an Ethereum smart contract.

- **Request**: `EVMArguments` - Includes contract path, contract name, Solidity compiler path
- **Response**: `ManticoreInstance` - Contains the UUID of the created instance

Sources: [server/manticore_server/manticore_server.py:132-246](), [server/manticore_server/manticore_server.py:247-329]()

### Monitoring Execution

#### GetStateList

Retrieves the current execution states for a specified Manticore instance.

- **Request**: `ManticoreInstance` - The UUID of the instance
- **Response**: `ManticoreStateList` - Contains categorized lists of execution states

States are categorized into:
- Active states (currently executing)
- Waiting states (waiting for solver or worker)
- Paused states (paused by user)
- Forked states (created through state forking)
- Errored states (terminated due to errors)
- Complete states (finished execution)

#### GetMessageList

Retrieves log messages from a Manticore instance.

- **Request**: `ManticoreInstance` - The UUID of the instance
- **Response**: `ManticoreMessageList` - Contains log messages since the last request

#### CheckManticoreRunning

Checks if a Manticore instance is still running.

- **Request**: `ManticoreInstance` - The UUID of the instance
- **Response**: `ManticoreRunningStatus` - Contains boolean flag indicating if the instance is running

Sources: [server/manticore_server/manticore_server.py:349-405](), [server/manticore_server/manticore_server.py:416-433](), [server/manticore_server/manticore_server.py:435-446]()

### Controlling Execution

#### Terminate

Terminates a running Manticore instance.

- **Request**: `ManticoreInstance` - The UUID of the instance to terminate
- **Response**: `TerminateResponse`

#### ControlState

Provides fine-grained control over individual execution states.

- **Request**: `ControlStateRequest` - Contains instance UUID, state ID, and action (PAUSE/RESUME/KILL)
- **Response**: `ControlStateResponse`

This allows pausing an active state, resuming a paused state, or killing a specific state.

#### StopServer

Stops the Manticore server, terminating all instances.

- **Request**: `StopServerRequest`
- **Response**: `StopServerResponse`

Sources: [server/manticore_server/manticore_server.py:331-347](), [server/manticore_server/manticore_server.py:470-537](), [server/manticore_server/manticore_server.py:448-468]()

## State Management

Manticore Server provides sophisticated state management capabilities, allowing clients to monitor and control the execution of symbolic states.

```mermaid
stateDiagram-v2
    [*] --> Running: StartNative/StartEVM
    Running --> Paused: ControlState(PAUSE)
    Paused --> Running: ControlState(RESUME)
    Running --> Terminated: ControlState(KILL) or Terminate
    Paused --> Terminated: ControlState(KILL) or Terminate
    Terminated --> [*]
```

State lifecycle management includes:
- Creating and tracking states during symbolic execution
- Pausing active states for inspection
- Resuming paused states
- Killing specific states
- Categorizing states based on their status

Sources: [server/manticore_server/manticore_server.py:470-537]()

## Custom Execution Hooks

Manticore Server supports four types of hooks for controlling execution:

| Hook Type | Description |
|-----------|-------------|
| `FIND` | Marks addresses where execution should stop and generate test cases |
| `AVOID` | Marks addresses to avoid during execution |
| `CUSTOM` | User-defined custom execution hooks at specific addresses |
| `GLOBAL` | User-defined global hooks that apply throughout execution |

Example of a custom hook in the protocol buffer:

```python
Hook(
    type=Hook.HookType.CUSTOM,
    func_text="global m, addr\ndef hook(state):\n    m.test_attribute = addr\n    m.kill()\nm.hook(addr)(hook)",
    address=0x400FDC
)
```

Sources: [server/manticore_server/ManticoreServer.proto:50-62](), [server/manticore_server/manticore_server.py:198-207]()

## Installation and Usage

### Installation

The Manticore Server can be installed from source:

```bash
# Create a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install from source
cd manticore/server
pip install .
```

Sources: [server/setup.py:31-65](), [server/README.md:8-16]()

### Running the Server

Start the server using the command-line entry point:

```bash
manticore_server
```

The server runs on port 50010 by default.

Sources: [server/README.md:16-17](), [server/manticore_server/manticore_server.py:540-552]()

### Client Connections

Clients connect to the server using gRPC client libraries in their preferred language. The protocol buffer specification in `ManticoreServer.proto` defines the service interface and message formats.

Sources: [server/README.md:18-20]()

## Integration with External Tools

The primary purpose of Manticore Server is to enable integration with other tools and systems. This includes:

- GUI applications for visual analysis of execution
- Remote/cloud-based analysis systems
- Language bindings for non-Python applications
- Integration with CI/CD pipelines

One notable integration is with [Manticore User Interface (MUI)](https://github.com/trailofbits/ManticoreUI), which provides a graphical interface for analyzing and visualizing Manticore's symbolic execution.

Sources: [server/README.md:1-4]()

## Conclusion

Manticore Server provides a powerful remote interface to Manticore's symbolic execution capabilities. Through its gRPC API, it enables diverse applications to leverage Manticore for program analysis without direct Python integration. The server architecture supports multiple concurrent analysis sessions, detailed state inspection and control, and custom execution hooks, making it a flexible foundation for building advanced program analysis tools.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/pip-audit.yml](.github/workflows/pip-audit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [mypy.ini](mypy.ini)
- [tests/other/test_tui_api.py](tests/other/test_tui_api.py)

</details>



This page provides information for developers who want to contribute to Manticore. It covers development environment setup, building and testing procedures, continuous integration workflows, and best practices for contributing to the project. For information about using Manticore's features, see [Using Manticore](#4).

## Development Environment Setup

Setting up a development environment for Manticore requires installing dependencies and configuring the development tools. Manticore supports Python 3.7 and above.

```mermaid
flowchart TD
    subgraph "Development Environment Setup"
        direction LR
        A["Clone Repository"] --> B["Install Dependencies"]
        B --> C["Configure Development Tools"]
        C --> D["Setup SMT Solvers"]
    end
    
    subgraph "Install Dependencies"
        B --> B1["pip install -e .[dev]"]
        B --> B2["pip install -e .[dev-noks]"]
    end
    
    subgraph "Development Tools"
        C --> C1["mypy - Type Checking"]
        C --> C2["black - Code Formatting"]
    end
    
    subgraph "SMT Solvers"
        D --> D1["Z3"]
        D --> D2["CVC4"]
        D --> D3["Yices"]
        D --> D4["Boolector"]
    end
```

### Basic Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/trailofbits/manticore.git
   cd manticore
   ```

2. Install Manticore in development mode:
   ```bash
   # Install with development dependencies
   pip install -e ".[dev]"
   
   # For environments without a KS library
   pip install -e ".[dev-noks]"
   ```

3. Install SMT solvers:
   - Z3 (required)
   - CVC4 (optional)
   - Yices (optional)
   - Boolector (optional)

4. For Ethereum smart contract analysis, install Solidity compiler:
   ```bash
   # Install a specific version of solc
   sudo wget -O /usr/bin/solc https://github.com/ethereum/solidity/releases/download/v0.4.24/solc-static-linux
   sudo chmod +x /usr/bin/solc
   ```

Sources: [.github/workflows/ci.yml:56-93]()

## Building and Testing

Manticore uses a comprehensive test suite to ensure the reliability of the system. The tests are organized into different categories based on the component being tested.

### Test Categories

The test suite is divided into the following categories:

| Test Category | Description |
|---------------|-------------|
| ethereum_truffle | Tests for Truffle integration |
| ethereum_bench | Performance benchmarks for Ethereum |
| examples | Tests for examples provided in the repo |
| ethereum | General Ethereum tests |
| ethereum_vm | Ethereum VM-specific tests |
| native | Tests for native binary analysis |
| wasm | WebAssembly tests |
| wasm_sym | WebAssembly symbolic execution tests |
| other | Miscellaneous tests |

### Running Tests

Tests can be run using the provided script:

```bash
./scripts/run_tests.sh
```

To run a specific test category:

```bash
TEST_TYPE=ethereum ./scripts/run_tests.sh
```

```mermaid
flowchart TD
    subgraph "Testing Process"
        direction TB
        A["run_tests.sh"] --> B{"Test Type?"}
        B --> C["ethereum"]
        B --> D["native"]
        B --> E["wasm"]
        B --> F["other"]
        C --> G["Execute Tests"]
        D --> G
        E --> G
        F --> G
        G --> H["Generate Coverage"]
    end
    
    subgraph "Test Execution"
        G --> G1["pytest"]
        G1 --> G2["Unit Tests"]
        G1 --> G3["Integration Tests"]
    end
```

### MyPy Type Checking

Manticore uses MyPy for static type checking. The configuration is defined in `mypy.ini`. To run type checking:

```bash
mypy
```

Sources: [.github/workflows/ci.yml:37-40](), [mypy.ini:1-12]()

## Continuous Integration

Manticore uses GitHub Actions for continuous integration. The CI workflow is defined in `.github/workflows/ci.yml`.

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        direction TB
        A["Push to master/PR"] --> B["Lint"]
        A --> C["Run Tests"]
        C --> C1["ethereum_truffle"]
        C --> C2["ethereum_bench"]
        C --> C3["examples"]
        C --> C4["ethereum"]
        C --> C5["ethereum_vm"]
        C --> C6["native"]
        C --> C7["wasm"]
        C --> C8["wasm_sym"]
        C --> C9["other"]
        C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 & C9 --> D["Coverage Report"]
        C1 & C2 & C3 & C4 & C5 & C6 & C7 & C8 & C9 --> E["Upload to PyPI"]
    end
    
    subgraph "Lint Process"
        B --> B1["black - Code Formatting"]
        B --> B2["mypy - Type Checking"]
    end
```

### CI Workflow Components

The CI workflow includes the following components:

1. **Linting**: Checks code formatting using `black` and type checking using `mypy`.
2. **Tests**: Runs all test categories.
3. **Coverage**: Collects and reports test coverage.
4. **Upload**: Uploads build artifacts to PyPI (only on scheduled runs).

Additionally, there are separate workflows for:

- MacOS testing (`osx.yml`)
- Dependency vulnerability scanning (`pip-audit.yml`)
- Release publishing (`release.yml`)

Sources: [.github/workflows/ci.yml:1-177](), [.github/workflows/pip-audit.yml:1-26](), [.github/workflows/osx.yml:1-47](), [.github/workflows/release.yml:1-79]()

## Cross-Platform Support

Manticore supports development on multiple platforms, with specific workflows for Linux and macOS.

```mermaid
flowchart LR
    subgraph "Platform Support"
        direction TB
        A["Manticore Development"] --> B["Linux"]
        A --> C["macOS"]
        
        B --> B1["Primary Development Platform"]
        B --> B2["Full CI Testing"]
        
        C --> C1["Daily Testing"]
        C --> C2["Limited Native Binary Support"]
    end
```

### macOS Development

For macOS development, additional steps are required:

```bash
# Install dependencies with Homebrew
brew install bash wabt
brew install SRI-CSL/sri-csl/yices2
brew tap cvc4/cvc4
brew install cvc4/cvc4/cvc4

# Install and configure solc
pip install solc-select
solc-select install 0.4.26
solc-select use 0.4.26
```

Sources: [.github/workflows/osx.yml:31-40]()

## Manticore Server Development

Manticore includes a gRPC server component that allows remote execution. Testing for this component is handled separately in the CI pipeline.

```mermaid
flowchart TD
    subgraph "Manticore Server Components"
        direction TB
        A["gRPC Server"] --> B["State Management API"]
        A --> C["Log Management API"]
        
        B --> D["StateList Protocol Buffer"]
        C --> E["MessageList Protocol Buffer"]
        
        F["Client"] --> |"Connect to PORT"| C
        F --> |"Connect to PORT+1"| B
    end
    
    subgraph "Server Testing"
        G["test_tui_api.py"] --> H["Start Manticore Process"]
        G --> I["Connect to Server"]
        I --> J["Verify Logs"]
        I --> K["Verify State Updates"]
    end
```

The server component is tested in `tests/other/test_tui_api.py`, which verifies that state updates and logs are correctly transmitted through the gRPC interface.

For more detailed information about the Manticore Server, see [Manticore Server](#5.3).

Sources: [tests/other/test_tui_api.py:1-144](), [.github/workflows/ci.yml:119-146]()

## Release Process

Manticore releases follow a standardized process defined in `.github/workflows/release.yml`. The release workflow is triggered automatically when a new release is published on GitHub.

```mermaid
flowchart TD
    subgraph "Release Process"
        direction TB
        A["Release Published on GitHub"] --> B["Run Test Suite"]
        B --> C["Build Distribution Packages"]
        C --> D["Upload to PyPI"]
    end
    
    subgraph "Distribution Packages"
        C --> C1["Source Distribution (sdist)"]
        C --> C2["Wheel Distribution (bdist_wheel)"]
    end
```

### Creating a Release

To create a new release:

1. Update version information in the codebase
2. Create a new release on GitHub
3. The workflow will automatically:
   - Run all tests to verify the release
   - Build distribution packages
   - Upload packages to PyPI

Sources: [.github/workflows/release.yml:1-79]()

## Development Best Practices

When contributing to Manticore, follow these best practices:

1. **Code Formatting**: Use `black` for code formatting.
2. **Type Annotations**: Use type annotations and verify with `mypy`.
3. **Testing**: Add tests for new features and ensure existing tests pass.
4. **Documentation**: Update documentation to reflect changes.
5. **PR Guidelines**: Keep pull requests focused on a single topic.

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        direction TB
        A["Fork Repository"] --> B["Create Feature Branch"]
        B --> C["Implement Changes"]
        C --> D["Run Tests"]
        D --> E["Format Code"]
        E --> F["Type Check"]
        F --> G["Create Pull Request"]
    end
```

Sources: [.github/workflows/ci.yml:14-40](), [mypy.ini:1-12]()

## Debugging Manticore

Manticore provides a logging system for debugging purposes. For detailed information on logging and debugging capabilities, see [Logging and Debugging](#6.2).

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/pip-audit.yml](.github/workflows/pip-audit.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/gotchas.rst](docs/gotchas.rst)
- [docs/index.rst](docs/index.rst)
- [docs/verifier.rst](docs/verifier.rst)
- [manticore/__init__.py](manticore/__init__.py)
- [manticore/ethereum/verifier.py](manticore/ethereum/verifier.py)
- [mypy.ini](mypy.ini)
- [scripts/run_tests.sh](scripts/run_tests.sh)
- [tests/ethereum/test_regressions.py](tests/ethereum/test_regressions.py)
- [tests/other/test_tui_api.py](tests/other/test_tui_api.py)

</details>



This page provides detailed instructions for building Manticore from source and running its test suite. It covers development environment setup, installation methods, and various testing approaches for developers who want to contribute to or modify Manticore. For information about logging and debugging, see [Logging and Debugging](#6.2).

## Prerequisites

Before building or testing Manticore, ensure your system meets the following requirements:

```mermaid
flowchart TD
    subgraph "System Requirements"
        Python["Python 3.7+"] --> Manticore
        
        subgraph "SMT Solvers"
            Z3["Z3 Solver"] --> Manticore
            Yices["Yices Solver"] --> Manticore
            CVC4["CVC4 Solver"] --> Manticore
            Boolector["Boolector Solver"] --> Manticore
        end
        
        subgraph "Platform-Specific"
            Solc["Solidity Compiler"] --> EthereumTests["Ethereum Tests"]
            NPM["Node.js/NPM"] --> EthereumTests
            Wabt["WebAssembly Binary Toolkit"] --> WasmTests["WebAssembly Tests"]
        end
        
        OS["Linux (primary)
        macOS (experimental)"] --> Manticore
    end
```

Sources: [.github/workflows/ci.yml:47-92](), [.github/workflows/osx.yml:31-40](), [manticore/__init__.py:1-6]()

### Python Requirements

Manticore requires Python 3.7 or higher. The project uses type hints and features introduced in Python 3.7.

### SMT Solvers

Manticore relies on SMT solvers for constraint solving. The following solvers are supported:

- Z3 (primary)
- Yices
- CVC4
- Boolector

While Z3 is the default solver, others can be used through configuration options.

### Platform-Specific Tools

- **For Ethereum tests**: Solidity compiler (`solc`) version 0.4.24
- **For WebAssembly tests**: WebAssembly Binary Toolkit (`wabt`)
- **For Truffle tests**: Node.js and NPM with Truffle installed

## Installation for Development

### Standard Development Installation

```bash
# Clone the repository
git clone https://github.com/trailofbits/manticore
cd manticore

# Install in development mode with all dependencies
pip install -e ".[dev]"
```

### Installation Options

Manticore provides several installation extras for different use cases:

| Extra | Description |
|-------|-------------|
| `dev` | All development dependencies including linting tools |
| `dev-noks` | Development dependencies without Z3 (when installing Z3 separately) |
| `lint` | Only linting tools (black, mypy) |

Sources: [.github/workflows/ci.yml:27-29]()

## Building and Testing Architecture

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        direction LR
        PyTest["pytest"] --> TestCategories["Test Categories"]
        
        TestCategories --> EthereumTests["Ethereum Tests"]
        TestCategories --> NativeTests["Native Binary Tests"]
        TestCategories --> WasmTests["WebAssembly Tests"]
        TestCategories --> OtherTests["Other Tests"]
        
        EthereumTests --> EVMTests["EVM Tests"]
        EthereumTests --> TruffleTests["Truffle Tests"]
        EthereumTests --> BenchTests["Benchmark Tests"]
        
        PyTest --> Coverage["Coverage Tracking"]
        
        Coverage --> Coveralls["Coveralls Report"]
    end
    
    subgraph "CI Pipeline"
        direction LR
        GithubActions["GitHub Actions"] --> Workflows
        
        Workflows --> LinuxCI["Linux CI"]
        Workflows --> MacOSCI["MacOS CI"]
        Workflows --> LintCI["Linting"]
        Workflows --> SecurityCI["Security Audit"]
        
        LinuxCI --> TestMatrix["Test Matrix"]
        MacOSCI --> MacTestMatrix["MacOS Test Matrix"]
        
        TestMatrix --> EVMCITests["ethereum_vm"]
        TestMatrix --> EthCITests["ethereum"]
        TestMatrix --> NativeCITests["native"]
        TestMatrix --> WasmCITests["wasm"]
        TestMatrix --> WasmSymCITests["wasm_sym"]
        TestMatrix --> TruffleCITests["ethereum_truffle"]
        TestMatrix --> BenchCITests["ethereum_bench"]
        TestMatrix --> ExampleCITests["examples"]
        TestMatrix --> OtherCITests["other"]
    end
```

Sources: [.github/workflows/ci.yml:12-147](), [scripts/run_tests.sh:1-147]()

## Running Tests

Manticore organizes tests into several categories based on the target platform and test type. Tests are executed using pytest with optional parallelization.

### Test Categories

| Category | Description |
|----------|-------------|
| `ethereum_vm` | Low-level EVM virtual machine tests |
| `ethereum` | Ethereum smart contract analysis tests |
| `ethereum_truffle` | Tests for Truffle integration |
| `ethereum_bench` | Performance benchmarks for Ethereum |
| `native` | Tests for native binary analysis |
| `wasm` | Tests for WebAssembly support |
| `wasm_sym` | Symbolic tests for WebAssembly |
| `examples` | Tests for examples in the codebase |
| `other` | Miscellaneous tests |

Sources: [.github/workflows/ci.yml:45-45](), [scripts/run_tests.sh:148-176]()

### Running Specific Test Categories

The `scripts/run_tests.sh` script is used to run tests for specific categories:

```bash
# Set the test category
export TEST_TYPE=ethereum_vm
# Run the tests
./scripts/run_tests.sh
```

For more granular control, you can use pytest directly:

```bash
# Run Ethereum tests with parallel execution
pytest --cov=manticore -n auto tests/ethereum
```

Sources: [scripts/run_tests.sh:120-127]()

## Testing WebAssembly Support

The WebAssembly tests require additional setup. The test scripts automatically generate test cases when needed:

```mermaid
flowchart LR
    subgraph "WebAssembly Test Generation"
        direction TD
        WasmTestGen["generate_tests.sh"] --> WasmTests["WASM Tests"]
        WasmSymTestGen["generate_symbolic_tests.sh"] --> WasmSymTests["Symbolic WASM Tests"]
        
        WasmTests --> PyTest["pytest"]
        WasmSymTests --> PyTest
    end
```

Sources: [scripts/run_tests.sh:75-95]()

## Ethereum Testing

Ethereum tests include several different types:

1. **VM Tests**: Low-level tests for EVM execution
2. **Truffle Tests**: Integration tests with Truffle framework
3. **Contract Tests**: Tests for contract analysis capabilities

### Running Ethereum VM Tests

The VM tests are automatically generated from the Ethereum test suite:

```bash
export TEST_TYPE=ethereum_vm
./scripts/run_tests.sh
```

Sources: [scripts/run_tests.sh:60-73]()

### Running Truffle Tests

Truffle tests require NPM and Truffle to be installed:

```bash
# Install Truffle globally
npm install -g truffle

# Run Truffle tests
export TEST_TYPE=ethereum_truffle
./scripts/run_tests.sh
```

Sources: [scripts/run_tests.sh:97-118]()

## Continuous Integration

Manticore uses GitHub Actions for continuous integration. The CI pipeline runs on multiple platforms with various test configurations.

### CI Workflow

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        PR["Pull Request"] --> Lint["Code Linting"]
        PR --> Tests["Test Matrix"]
        Master["Master Branch Push"] --> Tests
        Cron["Daily Cron Job"] --> Tests
        
        Tests --> CoverageFinish["Coverage Report"]
        
        Release["Release Tag"] --> ReleaseTests["Test Matrix"]
        ReleaseTests --> Upload["PyPI Upload"]
    end
    
    subgraph "Code Quality Checks"
        Lint --> Black["Black Formatter"]
        Lint --> MyPy["Type Checking"]
        
        Black --> FormatCheck["Format Check"]
        MyPy --> TypeCheck["Type Verification"]
    end
```

Sources: [.github/workflows/ci.yml:3-10](), [.github/workflows/release.yml:1-78]()

### Linting and Type Checking

Manticore uses:
- **Black** for code formatting
- **MyPy** for type checking

To run linting locally:

```bash
# Install linting tools
pip install -e ".[lint]"

# Run Black formatter
black --diff --check .

# Run MyPy type checker
mypy
```

The MyPy configuration is defined in `mypy.ini`:

```
[mypy]
python_version = 3.7
files = manticore, tests
ignore_missing_imports = True
```

Sources: [.github/workflows/ci.yml:14-40](), [mypy.ini:1-11]()

## Cross-Platform Testing

While Manticore primarily targets Linux, it also has experimental support for macOS. The project includes macOS-specific CI workflows.

### MacOS Testing

The macOS tests use a similar configuration to Linux tests but with platform-specific dependency installation:

```bash
# MacOS-specific dependencies
brew install bash
brew install wabt
brew install SRI-CSL/sri-csl/yices2
brew tap cvc4/cvc4
brew install cvc4/cvc4/cvc4
pip install solc-select
solc-select install 0.4.26
solc-select use 0.4.26
```

Sources: [.github/workflows/osx.yml:31-40]()

## Security Testing

Manticore includes a security audit workflow using `pip-audit` to check for vulnerable dependencies:

```bash
# Run pip-audit manually
pip install pip-audit
pip-audit
```

Sources: [.github/workflows/pip-audit.yml:1-26]()

## Release Process

When creating a new release of Manticore, the following process is used:

1. Tag the repository with a new version
2. GitHub Actions automatically:
   - Runs the full test suite
   - Builds distribution packages (wheel and source)
   - Uploads to PyPI

The release workflow is triggered by the creation of a new release on GitHub.

Sources: [.github/workflows/release.yml:61-78]()

## Examples

The "examples" test category tests the examples provided in the Manticore repository:

```bash
export TEST_TYPE=examples
./scripts/run_tests.sh
```

This runs various example scripts and verifies they execute correctly.

Sources: [scripts/run_tests.sh:129-145]()

## Verifier Testing

Manticore includes a property verification tool for smart contracts (`manticore-verifier`). Tests ensure the verifier can correctly identify property violations in smart contracts.

Sources: [manticore/ethereum/verifier.py:1-510](), [docs/verifier.rst:1-185]()

---

# Page: Logging and Debugging

# Logging and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/utilities.rst](docs/utilities.rst)
- [manticore/core/worker.py](manticore/core/worker.py)
- [manticore/utils/log.py](manticore/utils/log.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This document describes the logging and debugging capabilities available in Manticore. It covers how to configure the logging system, understand the different verbosity levels, access logs, and effectively debug Manticore execution.

## 1. Logging System Overview

Manticore provides a comprehensive logging system that captures information about the execution of symbolic analysis. The logging system is designed to be configurable, with different verbosity levels to control the amount of information produced.

### Logging System Architecture

```mermaid
graph TD
    subgraph "Logging Configuration"
        init["init_logging()"] --> handler["default_handler()"]
        init --> verbosity["set_verbosity()"]
        verbosity --> levels["get_levels()"]
    end
    
    subgraph "Log Processing"
        handler --> contextFilter["ManticoreContextFilter"]
        contextFilter --> formatting["Log Formatting"]
        contextFilter --> coloring["Log Coloring"]
        contextFilter --> filtering["Log Filtering"]
    end
    
    subgraph "Output Destinations"
        handler --> stdout["Standard Output"]
        callback["register_log_callback()"] --> customDest["Custom Destinations"]
        callback --> logCapture["LogCaptureWorker"]
        logCapture --> tcpServer["TCP Server"]
    end
    
    subgraph "Log Consumers"
        stdout --> user["User Terminal"]
        tcpServer --> remoteClient["Remote Client"]
        customDest --> plugins["Plugins"]
    end
```

Sources: [manticore/utils/log.py:1-188](), [manticore/core/worker.py:294-349]()

## 2. Initializing and Configuring Logging

### Basic Initialization

Manticore's logging system must be initialized before use. This is typically done automatically when starting Manticore, but can also be done manually:

```python
from manticore.utils.log import init_logging

# Initialize with default settings
init_logging()

# Or with a custom handler
from logging import FileHandler
init_logging(FileHandler('manticore.log'))
```

Sources: [manticore/utils/log.py:171-187](), [tests/conftest.py:1-10]()

### Setting Verbosity Levels

Manticore uses a global verbosity setting (0-5) that controls the detail level of logs:

```mermaid
graph LR
    subgraph "Verbosity Levels"
        v0["Level 0: DEFAULT"] -->|"Set with"| setVerbosity["set_verbosity(0)"]
        v1["Level 1: BASIC INFO"] -->|"Set with"| setVerbosity1["set_verbosity(1)"]
        v2["Level 2: COMPONENT DEBUG"] -->|"Set with"| setVerbosity2["set_verbosity(2)"]
        v3["Level 3: CPU DEBUG"] -->|"Set with"| setVerbosity3["set_verbosity(3)"]
        v4["Level 4: DETAILED DEBUG"] -->|"Set with"| setVerbosity4["set_verbosity(4)"]
        v5["Level 5: COMPREHENSIVE"] -->|"Set with"| setVerbosity5["set_verbosity(5)"]
    end
```

Sources: [manticore/utils/log.py:79-118](), [manticore/utils/log.py:144-153]()

## 3. Verbosity Levels Explained

Manticore's logging system has 6 verbosity levels (0-5), each providing more detailed information:

| Level | Command Line | Description | Key Components Logged |
|-------|-------------|-------------|------------------------|
| 0 | (default) | Default WARNING level | All loggers at WARNING level |
| 1 | -v | Basic information | main, ethereum, native, core.manticore at INFO |
| 2 | -vv | Component-level detail | platforms, ethereum, core.plugin, wasm at DEBUG/INFO |
| 3 | -vvv | CPU and WASM details | native.cpu, wasm at DEBUG |
| 4 | -vvvv | Very detailed execution | memory, cpu, registers, plugin at DEBUG |
| 5 | -vvvvv | Comprehensive debug | core.manticore, ethereum, native, smtlib at DEBUG |

Each level includes all the logs from previous levels plus the additional information specific to that level.

Sources: [manticore/utils/log.py:79-118]()

## 4. Log Formatting and Filtering

### Log Format

Manticore uses a consistent log format that includes timestamp, process ID, module name, and log level:

```
%(asctime)s: [%(process)d] %(name)s:%(levelname)s %(message)s
```

For example:
```
2023-06-15 14:23:45: [1234] m.c.executor:INFO Starting analysis
```

Notice how module names are summarized (e.g., `manticore.core.executor` becomes `m.c.executor`).

### ManticoreContextFilter

The `ManticoreContextFilter` class enhances log readability by:
1. Summarizing module names (e.g., `manticore.core.executor` → `m.c.executor`)
2. Coloring log levels (can be disabled with `disable_colors()`)
3. Filtering logs to only include those from Manticore

Sources: [manticore/utils/log.py:26-72](), [manticore/utils/log.py:75-76]()

## 5. Remote Logging and Monitoring

Manticore provides capabilities for remote access to logs and state information through TCP servers.

### Log Capture and Remote Access

```mermaid
graph TD
    subgraph "Log Capture System"
        app["Manticore Application"] --> logger["Logger"]
        logger --> callback["Log Callback"]
        callback --> queue["Log Queue"]
        logWorker["LogCaptureWorker"] --> queue
        logWorker --> tcpServer["TCP Server on PORT"]
    end
    
    subgraph "State Monitoring System"
        app --> stateManager["State Management"]
        stateManager --> introspect["m.introspect()"]
        stateMonitor["state_monitor"] --> introspect
        stateMonitor --> render["render_state_descriptors"]
        render --> tcpServer2["TCP Server on PORT+1"]
    end
    
    subgraph "Remote Clients"
        client1["Client"] --> tcpServer
        client2["Client"] --> tcpServer2
    end
```

The `LogCaptureWorker` captures logs and makes them available through a TCP server, while the `state_monitor` provides information about execution states.

Sources: [manticore/core/worker.py:294-349](), [manticore/core/worker.py:351-412]()

## 6. Debugging Techniques

### Increasing Verbosity for Detailed Information

When debugging issues, increase the verbosity level to get more detailed information:

```python
from manticore.utils.log import set_verbosity

# For detailed debugging of CPU execution
set_verbosity(3)  # Equivalent to -vvv on command line

# For comprehensive debugging
set_verbosity(5)  # Equivalent to -vvvvv on command line
```

### Registering Custom Log Handlers

You can register custom log handlers to process log messages in custom ways:

```python
from manticore.utils.log import register_log_callback

def my_log_handler(message):
    # Process log message
    print(f"Custom handler: {message}")

register_log_callback(my_log_handler)
```

### Using Fast Fail for Finding Issues

When debugging, you can enable the `fast_fail` configuration option to make Manticore terminate immediately if any state encounters an exception:

```python
from manticore.utils import config

consts = config.get_group("core")
consts.fast_fail = True
```

This is useful for catching and debugging issues as soon as they occur.

Sources: [manticore/core/worker.py:17-24](), [manticore/core/worker.py:196-199]()

## 7. Debugging Process Flow

```mermaid
flowchart TD
    start["Start Debugging"] --> config["Configure Logging\nset_verbosity()"]
    config --> run["Run Manticore"]
    run --> monitor{"Monitor Execution"}
    
    monitor -->|"Issue Detected"| increaseVerbosity["Increase Verbosity\nset_verbosity(level+1)"]
    increaseVerbosity --> rerun["Re-run with New Settings"]
    
    monitor -->|"Need More Data"| enableFastFail["Enable Fast Fail\nconfig.core.fast_fail = True"]
    enableFastFail --> rerun
    
    monitor -->|"Remote Debugging"| connectServer["Connect to TCP Server\nPORT or PORT+1"]
    
    rerun --> analyze["Analyze Logs"]
    connectServer --> analyze
    
    analyze --> resolve["Resolve Issue"]
```

Sources: [manticore/utils/log.py:144-153](), [manticore/core/worker.py:17-24](), [manticore/core/worker.py:294-349]()

## Summary

Manticore's logging and debugging capabilities allow for detailed inspection of execution at various levels of detail. By understanding and properly configuring the logging system, you can effectively debug issues and gain insight into the symbolic execution process.

Key features include:
- Configurable verbosity levels (0-5)
- Formatted and colored logs
- Remote access to logs and state information
- Custom log handlers
- Fast fail option for quick identification of issues

For more information about the overall architecture of Manticore, see [Architecture](#2).