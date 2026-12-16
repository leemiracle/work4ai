<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/STrace · page 5 Rust Implementation · fetched 2026-11-16 -->

# Rust Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Rust/Driver/Cargo.lock](Rust/Driver/Cargo.lock)
- [Rust/Driver/Cargo.toml](Rust/Driver/Cargo.toml)
- [blog/STrace_StephenEckels_DEFCON.pptx](blog/STrace_StephenEckels_DEFCON.pptx)

</details>



This page provides an overview of the experimental Rust implementation of STrace, which uses WebAssembly (WASM) for plugins rather than DLLs. For information about the primary C++ implementation, see [Core Components](#2).

## Overview

The Rust implementation of STrace represents an alternative approach to the primary C++ driver. While both implementations provide the same core functionality of intercepting syscalls and ETW events, they differ significantly in their plugin architecture. The Rust driver replaces the DLL-based plugin system with a WebAssembly interpreter (WASMI) that can execute WASM scripts in the Windows kernel.

This approach more closely resembles the original DTrace implementation, which uses a VM to execute scripts, but with modern WebAssembly instead of the D scripting language. The WASM-based approach offers several advantages, including better sandbox isolation and cross-platform compatibility for plugins.

However, the Rust implementation is considered experimental and has performance limitations due to the overhead of interpreting WASM in the kernel without JIT capabilities.

Sources: [README.md:18-19]()

## Architecture Overview

The Rust implementation follows a similar high-level architecture to the C++ version but replaces the DLL plugin system with a WASM interpreter.

```mermaid
graph TD
    subgraph "User Mode"
        CLI["STraceCLI"]
        UserApp["User Applications"]
        WasmPlugins["WASM Plugins (.wasm files)"]
    end
    
    subgraph "Kernel Mode"
        RustDriver["Rust STrace Driver"]
        WasmiInterpreter["WASMI Interpreter"]
        TracingCore["Tracing Subsystem"]
        SyscallHook["Syscall Interception"]
        ETWHook["ETW Event Handling"]
    end
    
    UserApp --> RustDriver
    CLI --> RustDriver
    WasmPlugins --> CLI
    CLI --> WasmPlugins
    
    RustDriver --> WasmiInterpreter
    WasmiInterpreter --> WasmPlugins
    RustDriver --> TracingCore
    TracingCore --> SyscallHook
    TracingCore --> ETWHook
    SyscallHook --> WindowsSyscalls["Windows Syscall Interface"]
    ETWHook --> WindowsETW["Windows ETW Subsystem"]
```

**Architecture Diagram: Rust STrace Implementation Overview**

The architecture consists of:
- **STrace Rust Driver**: The kernel-mode driver written in Rust
- **WASMI Interpreter**: WebAssembly interpreter that runs WASM plugin code
- **Tracing Subsystem**: Core components for syscall and ETW interception
- **WASM Plugins**: WebAssembly modules that implement the plugin functionality

Sources: [README.md:18-19](), [Rust/Driver/Cargo.toml:1-59]()

## WASM Plugin System

The WASM plugin system is the most distinctive feature of the Rust implementation. Instead of loading DLL plugins directly into kernel space, it uses WebAssembly modules interpreted by the WASMI engine.

```mermaid
sequenceDiagram
    participant User as "User (STraceCLI)"
    participant Driver as "Rust STrace Driver"
    participant Interpreter as "WASMI Interpreter"
    participant Plugin as "WASM Plugin"
    
    User->>Driver: Load WASM Plugin
    Driver->>Interpreter: Initialize WASMI
    Driver->>Interpreter: Load WASM module
    Interpreter-->>Driver: Module loaded
    Driver->>Interpreter: Instantiate module
    Interpreter-->>Driver: Instance created
    
    Note over Driver,Plugin: Plugin now active
    
    Driver->>Interpreter: Call entry function for syscall/event
    Interpreter->>Plugin: Execute WASM code
    Plugin->>Interpreter: Return result
    Interpreter-->>Driver: Return to driver
    
    User->>Driver: Unload Plugin
    Driver->>Interpreter: Cleanup WASM instance
    Driver-->>User: Plugin unloaded
```

**Sequence Diagram: WASM Plugin Loading and Execution**

The system works as follows:
1. WASM plugins are compiled from languages that target WebAssembly (like Rust, C/C++, or AssemblyScript)
2. The plugins are loaded by the driver and passed to the WASMI interpreter
3. When syscalls or ETW events occur, the driver invokes the appropriate functions in the WASM module through the interpreter
4. The plugin executes its logic and returns control to the driver

This approach provides better isolation than the DLL-based system, as WASM modules run in a sandboxed environment with controlled memory access and no direct ability to call kernel functions except through exposed interfaces.

Sources: [Rust/Driver/Cargo.lock:303-324](), [README.md:18-19]()

## Component Architecture

The Rust implementation consists of two main crates:

1. **STrace Driver** - The main kernel driver that interfaces with Windows
2. **StraceCore** - Core functionality shared between the driver and plugins

```mermaid
graph TB
    subgraph "STrace Driver"
        DriverLib["Main Driver Library"]
        SyscallHooks["Syscall Hooks"]
        ETWHooks["ETW Hooks"]
        WasmiHost["WASMI Host Environment"]
    end
    
    subgraph "StraceCore"
        CoreLib["Core Library"]
        WasmBindings["WASM Interface Bindings"]
        PluginAPI["Plugin API Definitions"]
        Utilities["Utility Functions"]
    end
    
    subgraph "External Dependencies"
        WASMI["wasmi Interpreter"]
        NTAPI["ntapi Windows Kernel API"]
        Spin["spin Mutex Implementation"]
    end
    
    DriverLib --> SyscallHooks
    DriverLib --> ETWHooks
    DriverLib --> WasmiHost
    DriverLib --> CoreLib
    
    WasmiHost --> WASMI
    CoreLib --> WasmBindings
    WasmBindings --> WASMI
    
    DriverLib --> NTAPI
    DriverLib --> Spin
    
    CoreLib --> PluginAPI
    CoreLib --> Utilities
```

**Component Diagram: Rust STrace Implementation Components**

The driver uses several external crates:
- **wasmi** (0.9.1): WebAssembly interpreter for executing WASM code
- **ntapi** (0.4.1): Windows NT kernel API bindings
- **spin** (0.9.8): Mutex implementation for synchronization without standard library
- **utf16_lit** (2.0.2): Utilities for working with UTF-16 strings in Windows

Sources: [Rust/Driver/Cargo.toml:26-55](), [Rust/Driver/Cargo.lock:303-324]()

## WASM Plugin Development and Execution

WASM plugins can be developed in any language that compiles to WebAssembly, though Rust is the preferred language due to its safety guarantees and direct compatibility with the driver code.

The plugin development workflow is as follows:

```mermaid
graph LR
    subgraph "Development Environment"
        SourceCode["Plugin Source Code"]
        WasmCompiler["WebAssembly Compiler"]
        WasmModule["WASM Module"]
        TestEnvironment["Plugin Test Environment"]
    end
    
    subgraph "Deployment"
        STraceCLI["STrace CLI Tool"]
        KernelDriver["Kernel Driver"]
        WasmiInterpreter["WASMI Interpreter"]
    end
    
    SourceCode --> WasmCompiler
    WasmCompiler --> WasmModule
    WasmModule --> TestEnvironment
    TestEnvironment --> SourceCode
    
    WasmModule --> STraceCLI
    STraceCLI --> KernelDriver
    KernelDriver --> WasmiInterpreter
    WasmiInterpreter --> WasmModule
```

**Workflow Diagram: WASM Plugin Development and Deployment**

### Plugin Interface

The plugin interface exposes a set of functions that WASM plugins must implement:

| Function | Description |
|----------|-------------|
| `initialize` | Called when the plugin is loaded |
| `deinitialize` | Called when the plugin is unloaded |
| `syscall_entry` | Called before a system call is executed |
| `syscall_exit` | Called after a system call is executed |
| `etw_callback` | Called when an ETW event is received |

Plugins can also call host functions provided by the driver, such as:

| Host Function | Description |
|---------------|-------------|
| `log_message` | Logs a message to the kernel log |
| `get_syscall_parameters` | Gets the parameters of the current system call |
| `set_syscall_parameters` | Modifies the parameters of the current system call |
| `read_memory` | Reads memory from a user or kernel address |
| `write_memory` | Writes memory to a user or kernel address |

Sources: [README.md:18-19](), [Rust/Driver/Cargo.lock:253-259]()

## Performance Considerations

The Rust implementation with WASM plugins faces significant performance challenges that make it less practical for production use than the C++ implementation:

1. **Interpreter Overhead**: The WASMI interpreter executes WASM bytecode without just-in-time (JIT) compilation, resulting in slower execution compared to native code.

2. **Kernel Environment Limitations**: The Windows kernel environment places restrictions on what code can run, making it difficult to implement an efficient WASM JIT compiler.

3. **Context Switching**: Additional context switching between the driver and the WASM interpreter adds latency to system call interception.

```mermaid
graph TD
    subgraph "C++ Implementation"
        CPPSyscall["Syscall Invocation"]
        CPPHook["Syscall Hook"]
        DLLPlugin["Native DLL Plugin Code"]
        CPPContinue["Continue Execution"]
    end
    
    subgraph "Rust Implementation"
        RustSyscall["Syscall Invocation"]
        RustHook["Syscall Hook"]
        WasmiSetup["WASMI Setup"]
        WasmExecution["WASM Bytecode Interpretation"]
        RustContinue["Continue Execution"]
    end
    
    CPPSyscall -->|"1. Intercept"| CPPHook
    CPPHook -->|"2. Call Plugin"| DLLPlugin
    DLLPlugin -->|"3. Return"| CPPContinue
    
    RustSyscall -->|"1. Intercept"| RustHook
    RustHook -->|"2. Setup Interpreter"| WasmiSetup
    WasmiSetup -->|"3. Execute WASM"| WasmExecution
    WasmExecution -->|"4. Return"| RustContinue
    
    style CPPSyscall fill:#f9f9f9,stroke:#333,stroke-width:1px
    style RustSyscall fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Comparison Diagram: Performance Pathway Comparison between C++ and Rust Implementations**

Despite these limitations, the WASM-based approach offers valuable benefits such as improved security isolation and the ability to write plugins in multiple languages.

Sources: [README.md:18-19]()

## Comparison with C++ Implementation

The following table compares the key differences between the Rust and C++ implementations:

| Feature | Rust Implementation | C++ Implementation |
|---------|-------------------|-------------------|
| Status | Experimental | Primary, Production-Ready |
| Plugin System | WASM-based | DLL-based |
| Plugin Runtime | WASMI Interpreter | Native Code Execution |
| Plugin Languages | Any that compiles to WASM | C/C++ |
| Performance | Lower due to interpretation | Higher with native code |
| Security Isolation | High (WASM sandbox) | Limited (direct kernel access) |
| Development Complexity | Higher for driver, lower for plugins | Lower for driver, higher for plugins |
| Portability | Plugins are portable across platforms | Windows-specific plugins |

Despite the performance disadvantages, the Rust implementation demonstrates an innovative approach that could become more viable with future improvements in WASM execution technology, particularly if an efficient kernel-mode JIT compiler for WASM becomes available.

Sources: [README.md:18-19](), [README.md:22-29]()

## Future Directions

While the Rust implementation is currently limited by performance concerns, several potential improvements could make it more viable for production use:

1. **JIT Compilation**: Development of a kernel-compatible WASM JIT compiler would significantly improve performance.

2. **Optimized Interpreter**: Further optimization of the WASMI interpreter for kernel-specific use cases.

3. **Hybrid Approach**: A hybrid approach where frequently-used plugins could be pre-compiled to native code while maintaining WASM for flexibility.

4. **User-mode Processing**: Offloading some plugin processing to user-mode components when real-time performance isn't critical.

The Rust implementation serves as a valuable proof-of-concept that demonstrates the potential of WASM for extending kernel functionality with improved safety guarantees.

Sources: [README.md:18-19]()

## Conclusion

The Rust implementation of STrace with WASM plugins represents an experimental but forward-looking approach to kernel extension. While not currently suitable for production use due to performance limitations, it offers several architectural advantages over the traditional DLL-based approach, particularly in terms of security isolation and plugin portability.

The implementation demonstrates the potential for modern language features and WebAssembly to improve kernel extension development, even if current performance limitations prevent widespread adoption. As WebAssembly technology continues to evolve, particularly with respect to JIT compilation in restricted environments, this approach may become increasingly viable for production use.

Sources: [README.md:18-19](), [README.md:22-29]()

---

