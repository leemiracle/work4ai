<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/manticore · page 1 Overview · fetched 2026-11-16 -->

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

