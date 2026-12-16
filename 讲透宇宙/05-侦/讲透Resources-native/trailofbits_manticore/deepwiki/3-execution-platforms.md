<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/manticore · page 3 Execution Platforms · fetched 2026-11-16 -->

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

