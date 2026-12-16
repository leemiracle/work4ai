<!-- source: DeepWiki mcp.deepwiki.com · repo tinygo-org/tinygo · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [builder/build.go](builder/build.go)
- [builder/jobs.go](builder/jobs.go)
- [builder/library.go](builder/library.go)
- [compileopts/config.go](compileopts/config.go)
- [compileopts/options.go](compileopts/options.go)
- [compileopts/options_test.go](compileopts/options_test.go)
- [compileopts/target.go](compileopts/target.go)
- [compiler/interrupt.go](compiler/interrupt.go)
- [goenv/version.go](goenv/version.go)
- [goenv/version_test.go](goenv/version_test.go)
- [main.go](main.go)
- [main_test.go](main_test.go)
- [misspell.csv](misspell.csv)
- [src/examples/blinky1/blinky1.go](src/examples/blinky1/blinky1.go)
- [src/examples/blinky2/blinky2.go](src/examples/blinky2/blinky2.go)
- [src/examples/button/button.go](src/examples/button/button.go)
- [src/runtime/poll.go](src/runtime/poll.go)
- [src/runtime/runtime_nrf52840.go](src/runtime/runtime_nrf52840.go)
- [src/runtime/sync.go](src/runtime/sync.go)
- [src/sync/once.go](src/sync/once.go)
- [targets/wasi.json](targets/wasi.json)
- [targets/wasm.json](targets/wasm.json)
- [transform/interrupt.go](transform/interrupt.go)
- [transform/interrupt_test.go](transform/interrupt_test.go)

</details>



TinyGo is a Go compiler designed for small places. It targets embedded systems, WebAssembly, and other environments where code size and resource usage are critical constraints. This page provides a high-level overview of the TinyGo project, its components, and how they fit together.

## What is TinyGo?

TinyGo is an alternative Go compiler and runtime that prioritizes small binary size and resource efficiency while maintaining compatibility with the Go language. Its current version is [goenv/version.go:13](), which is `0.37.0`.

TinyGo enables Go programs to run on platforms that the standard Go compiler cannot target, such as:
- Microcontrollers with limited memory (Arduino, BBC micro:bit, etc.)
- WebAssembly for browsers and WASI environments
- Embedded Linux systems with size constraints

Unlike the standard Go compiler, TinyGo uses LLVM as its backend, which provides powerful optimization capabilities and supports a wide range of target architectures.

Sources: [goenv/version.go](), [compileopts/config.go](), [main.go]()

## Architecture Overview

### High-Level Architecture Diagram

```mermaid
graph TD
    User["User/Developer"] --> CLI["TinyGo CLI"]
    
    subgraph "Core Systems"
        CLI --> CompilerPipeline["Compiler Pipeline"]
        CompilerPipeline --> LLVM["LLVM Integration"]
        CompilerPipeline --> GC["Garbage Collection"]
        CompilerPipeline --> HAL["Hardware Abstraction Layer"]
        CompilerPipeline --> Runtime["Runtime Environment"]
    end
    
    CompilerPipeline --> BuildSystem["Build System"]
    HAL --> TargetHardware["Target Hardware"]
    Runtime --> ReflectionSystem["Reflection System"]
    
    BuildSystem --> Toolchain["External Tools"]
    BuildSystem --> DeviceGen["Device Generation"]
```

Sources: [main.go](), [builder/build.go](), [compileopts/config.go]()

TinyGo's architecture consists of several interconnected components:

1. **TinyGo CLI**: The command-line interface users interact with to compile, flash, debug, and run Go code.
2. **Compiler Pipeline**: Transforms Go source code into optimized machine code for the target platform.
3. **Hardware Abstraction Layer (HAL)**: Provides a uniform interface to diverse hardware platforms.
4. **Runtime Environment**: Implements Go's runtime features (GC, scheduling, etc.) adapted for resource-constrained environments.
5. **Build System**: Manages the compilation process, external tools, and target-specific configurations.

### Command Flow

```mermaid
flowchart LR
    A["tinygo command"] --> B{"Command Type"}
    B -->|"build"| C["Build()"]
    B -->|"run"| D["Run()"]
    B -->|"flash"| E["Flash()"]
    B -->|"debug"| F["Debug()"]
    B -->|"test"| G["Test()"]
    
    C --> H["builder.Build()"]
    D --> I["buildAndRun()"]
    E --> J["builder.Build() + Flash Hardware"]
    F --> K["builder.Build() + GDB/LLDB"]
    G --> L["Test Package + Run"]
```

Sources: [main.go:140-213](), [main.go:214-327](), [main.go:356-522](), [main.go:524-749](), [main.go:754-941]()

## Compilation Pipeline

The compilation pipeline is the core of TinyGo, transforming Go source code into executable binaries for the target platform.

```mermaid
flowchart TB
    GoSource["Go Source Files"] --> Parser["Go Parser"]
    Parser --> SSA["SSA Generation"]
    SSA --> Compiler["IR Generation"]
    Compiler --> LLVMIR["LLVM IR"]
    LLVMIR --> Optimizer["LLVM Optimization"]
    Optimizer --> CodeGen["Code Generation"]
    CodeGen --> Binary["Target Binary"]
    
    subgraph "Key Transformations"
        InterruptLowering["Interrupt Lowering"]
        InterfaceImplementation["Interface Implementation"]
        GarbageCollection["GC Implementation"]
        DeferHandling["Defer Handling"]
    end
    
    Compiler --- InterruptLowering
    Compiler --- InterfaceImplementation
    Compiler --- GarbageCollection
    Compiler --- DeferHandling
```

Sources: [builder/build.go:100-213](), [compileopts/config.go](), [transform/interrupt.go]()

The compilation process involves these key steps:

1. **Package Loading**: TinyGo first loads and parses the Go source files into an AST representation.
2. **SSA Generation**: The AST is converted into Static Single Assignment (SSA) form.
3. **IR Generation**: The SSA code is transformed into LLVM Intermediate Representation (IR).
4. **Optimization**: The LLVM IR undergoes various optimization passes.
5. **Code Generation**: The optimized IR is used to generate target-specific machine code.
6. **Binary Generation**: The final executable is created in the appropriate format for the target.

### Target Configuration

TinyGo supports a wide range of targets through JSON configuration files. These define the hardware characteristics, compilation options, and platform-specific settings.

```mermaid
flowchart LR
    TargetSpec["TargetSpec"] --> Triple["LLVM Triple"]
    TargetSpec --> Features["CPU Features"]
    TargetSpec --> GOOS["GOOS/GOARCH"]
    TargetSpec --> GC["GC Strategy"]
    TargetSpec --> Scheduler["Scheduler Type"]
    TargetSpec --> BuildFlags["Build Flags"]
    TargetSpec --> FlashMethod["Flash Method"]
```

Sources: [compileopts/target.go:25-70](), [targets/wasm.json](), [targets/wasi.json]()

Target specifications include:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `llvm-target` | The LLVM target triple | `wasm32-unknown-wasi` |
| `cpu` | Target CPU architecture | `generic`, `cortex-m4` |
| `features` | CPU-specific features | `+bulk-memory,+mutable-globals` |
| `goos`/`goarch` | Go OS and architecture | `js`/`wasm` |
| `gc` | Garbage collection strategy | `conservative`, `precise` |
| `scheduler` | Goroutine scheduler implementation | `asyncify`, `tasks` |
| `buildmode` | Default build mode | `c-shared` |

Sources: [compileopts/target.go](), [compileopts/config.go]()

## Build System

The build system orchestrates the entire compilation process. It manages dependencies, caching, and ensures all components are properly linked.

```mermaid
flowchart TB
    Config["CompileOpts Config"] --> LoadTarget["Load Target Spec"]
    LoadTarget --> MachineInit["Initialize Target Machine"]
    MachineInit --> PackageLoad["Load Go Packages"]
    PackageLoad --> BuildSteps["Compile Packages"]
    BuildSteps --> LinkIR["Link IR Files"]
    LinkIR --> Optimize["Optimize Program"]
    Optimize --> GenerateBinary["Generate Binary"]
    
    subgraph "Build Jobs"
        CompileJob["compileJob Struct"]
        JobDependencies["Job Dependencies"]
        JobExecution["Parallel Execution"]
    end
    
    BuildSteps --- CompileJob
    CompileJob --- JobDependencies
    CompileJob --- JobExecution
```

Sources: [builder/build.go:100-213](), [builder/jobs.go](), [main.go:140-213]()

The build system uses a job-based approach:

1. **Job Creation**: Each compilation step (package compilation, linking, etc.) is represented as a `compileJob`.
2. **Dependency Management**: Jobs declare their dependencies on other jobs.
3. **Parallel Execution**: Independent jobs can be executed in parallel to speed up compilation.
4. **Caching**: Compiled packages are cached to avoid redundant work in subsequent builds.

## Hardware Abstraction Layer (HAL)

The Hardware Abstraction Layer provides a consistent interface to different hardware platforms, allowing Go code to be portable across diverse microcontrollers and systems.

```mermaid
flowchart TB
    HAL["Hardware Abstraction Layer"] --> CommonInterfaces["Common Interfaces"]
    CommonInterfaces --> GPIO["GPIO/Pin Control"]
    CommonInterfaces --> UART["Serial Communication"]
    CommonInterfaces --> SPI["SPI Protocol"]
    CommonInterfaces --> I2C["I2C Protocol"]
    CommonInterfaces --> PWM["PWM Control"]
    CommonInterfaces --> ADC["Analog Input"]
    
    HAL --> TargetImpl["Platform Implementations"]
    TargetImpl --> AVR["AVR"]
    TargetImpl --> ARM["ARM (nRF/ATSAMD)"]
    TargetImpl --> RISC["RISC-V"]
    TargetImpl --> ESP["ESP32/8266"]
    TargetImpl --> WASM["WebAssembly"]
```

Sources: [src/examples/blinky1/blinky1.go](), [src/examples/blinky2/blinky2.go](), [src/examples/button/button.go](), [src/runtime/runtime_nrf52840.go]()

Key HAL interfaces include:

- **GPIO**: Digital input/output pin control
- **UART/Serial**: Asynchronous serial communication
- **SPI**: Serial Peripheral Interface protocol
- **I2C**: Inter-Integrated Circuit protocol
- **PWM**: Pulse Width Modulation for analog-like output
- **ADC**: Analog-to-Digital Conversion

These interfaces are implemented differently for each supported platform, but present a unified API to user code.

## Runtime System

TinyGo implements a lightweight Go runtime that supports essential Go features while minimizing resource usage.

```mermaid
flowchart TB
    Runtime["TinyGo Runtime"] --> GC["Garbage Collection"]
    Runtime --> Scheduler["Goroutine Scheduler"]
    Runtime --> Panic["Panic/Recover"]
    Runtime --> Reflection["Reflection"]
    Runtime --> Interfaces["Interface Implementation"]
    Runtime --> Syscalls["System Calls"]
    
    GC --> GCTypes["GC Strategies"]
    GCTypes --> None["None"]
    GCTypes --> Leaking["Leaking"]
    GCTypes --> Conservative["Conservative"]
    GCTypes --> Precise["Precise"]
    GCTypes --> Boehm["Boehm"]
    
    Scheduler --> SchedulerTypes["Scheduler Types"]
    SchedulerTypes --> SchedNone["None"]
    SchedulerTypes --> Tasks["Tasks"]
    SchedulerTypes --> Asyncify["Asyncify"]
```

Sources: [compileopts/options.go:12](), [src/sync/once.go](), [src/runtime/sync.go](), [src/runtime/poll.go]()

Key runtime features:

1. **Garbage Collection**: Multiple GC strategies are available to suit different platforms:
   - `none`: No garbage collection (manual memory management)
   - `leaking`: Simple GC that never frees memory
   - `conservative`: Conservative mark-and-sweep GC
   - `precise`: Precise GC with accurate pointer tracking
   - `boehm`: Boehm-Demers-Weiser GC

2. **Goroutine Schedulers**:
   - `none`: No scheduler (no concurrency)
   - `tasks`: Cooperative task-based scheduler
   - `asyncify`: WebAssembly-specific scheduler using Asyncify

3. **Additional Features**:
   - Limited reflection support
   - Panic and recover mechanisms
   - Interface implementation
   - Basic synchronization primitives

## Supported Platforms

TinyGo supports a wide range of platforms through its target system. For a comprehensive list of supported platforms, see [Supported Platforms](#1.2).

| Category | Examples |
|----------|----------|
| **Microcontrollers** | Arduino, BBC micro:bit, Adafruit boards, STM32, ESP32, etc. |
| **SBCs** | Raspberry Pi Pico, TinyS3, etc. |
| **WebAssembly** | Browser (wasm), WASI, wasip1, wasip2 |
| **Operating Systems** | Linux, macOS, Windows |

Sources: [compileopts/target.go](), [targets/wasm.json](), [targets/wasi.json]()

## Command-Line Interface

The TinyGo command-line interface provides several commands for working with TinyGo projects:

```mermaid
flowchart TD
    CLI["tinygo"] --> Build["build: Compile Go program"]
    CLI --> Run["run: Compile and run program"]
    CLI --> Flash["flash: Compile and flash to device"]
    CLI --> Debug["debug: Compile and start debugger"]
    CLI --> Test["test: Run Go tests"]
    
    Build --> Flags["Common Flags"]
    Flags --> Target["-target: Specify target platform"]
    Flags --> GC["-gc: Garbage collection strategy"]
    Flags --> Scheduler["-scheduler: Scheduler implementation"]
    Flags --> Opt["-opt: Optimization level"]
```

Sources: [main.go](), [compileopts/options.go]()

Common usage patterns:

```
tinygo build -target=pico -o firmware.uf2 main.go
tinygo flash -target=arduino main.go
tinygo run main.go
tinygo test ./...
```

## Development and Extension

TinyGo is actively developed and continues to gain support for new platforms and Go language features. The project maintains compatibility with the latest Go releases while focusing on size and performance optimizations for embedded systems.

For information on extending TinyGo or contributing to the project, see the project's GitHub repository and accompanying documentation.

Sources: [CHANGELOG.md]()

---

