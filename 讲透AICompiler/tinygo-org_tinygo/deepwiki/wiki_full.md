# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/build.go](builder/build.go)
- [builder/jobs.go](builder/jobs.go)
- [builder/library.go](builder/library.go)
- [compileopts/config.go](compileopts/config.go)
- [compileopts/options.go](compileopts/options.go)
- [compileopts/options_test.go](compileopts/options_test.go)
- [compileopts/target.go](compileopts/target.go)
- [main.go](main.go)
- [main_test.go](main_test.go)
- [src/examples/blinky1/blinky1.go](src/examples/blinky1/blinky1.go)
- [src/examples/blinky2/blinky2.go](src/examples/blinky2/blinky2.go)
- [src/examples/button/button.go](src/examples/button/button.go)
- [src/runtime/poll.go](src/runtime/poll.go)
- [src/runtime/sync.go](src/runtime/sync.go)
- [src/sync/once.go](src/sync/once.go)
- [targets/wasi.json](targets/wasi.json)
- [targets/wasm.json](targets/wasm.json)

</details>



This page provides a practical introduction to TinyGo - a Go compiler designed for small places like embedded systems, WebAssembly, and resource-constrained environments. You'll learn how to use the TinyGo command-line interface, understand its configuration options, and run your first programs on various targets.

For information about supported hardware platforms, see [Supported Platforms](#1.2).

## TinyGo Command-Line Interface

TinyGo comes with a comprehensive command-line interface that enables you to build, run, flash, test, and debug your Go code for various targets.

**TinyGo Command Workflow**

```mermaid
flowchart TD
    User["User/Developer"] --> CLI["TinyGo CLI"]
    
    CLI --> Build["tinygo build\nCompiles Go code for target"]
    CLI --> Run["tinygo run\nCompiles and runs Go code"]
    CLI --> Flash["tinygo flash\nCompiles and uploads to device"]
    CLI --> Test["tinygo test\nRuns tests for package"]
    CLI --> Debug["tinygo debug\nCompiles and starts debugger"]
    
    Build --> Output["Output Binary (.exe, .wasm, .hex, .elf, etc.)"]
    Run --> Execution["Program Execution"]
    Flash --> Device["Microcontroller/Device"]
    Test --> Results["Test Results"]
    Debug --> Debugger["Debugger (GDB/LLDB)"]
```

Sources:
- [main.go:140-213]() - Build function
- [main.go:356-522]() - Flash function
- [main.go:754-765]() - Run function
- [main.go:215-327]() - Test function
- [main.go:524-749]() - Debug function

### Build Command

The `build` command compiles your Go code for a specified target:

```
tinygo build -target=<target> -o output.bin path/to/main.go
```

Key parameters:
- `-target`: Specifies the target platform (arduino, pico, wasm, etc.)
- `-o`: Output file path (optional)

### Flash Command

The `flash` command compiles and uploads code to a connected microcontroller:

```
tinygo flash -target=<target> path/to/main.go
```

The flash process:
1. Determines appropriate file format (.hex, .elf, .bin, etc.)
2. Compiles the code
3. Uses the configured flash method to upload to the device

### Run Command

The `run` command compiles and executes your program:

```
tinygo run [-target=<target>] path/to/main.go
```

For microcontrollers, this uses the emulator specified in the target configuration.

### Test Command

The `test` command runs the tests in your package:

```
tinygo test [-target=<target>] path/to/package
```

### Debug Command

The `debug` command compiles your code and starts a debugger:

```
tinygo debug -target=<target> path/to/main.go
```

## Configuration Options

TinyGo provides numerous configuration options to customize compilation for different environments.

```mermaid
graph TD
    Config["Configuration Options"] --> Target["Target Selection\n-target=xxx"]
    Config --> GC["Garbage Collection\n-gc=xxx"]
    Config --> Scheduler["Scheduler\n-scheduler=xxx"]
    Config --> Opt["Optimization Level\n-opt=xxx"]
    Config --> BuildMode["Build Mode\n-buildmode=xxx"]
    Config --> PanicStrategy["Panic Strategy\n-panic=xxx"]
    
    Target --> Micro["Microcontrollers\n(arduino, pico, etc.)"]
    Target --> WASM["WebAssembly\n(wasm, wasip1)"]
    Target --> OS["Operating Systems\n(linux, windows, darwin)"]
    
    GC --> None["none"]
    GC --> Leaking["leaking"]
    GC --> Conservative["conservative"]
    GC --> Precise["precise"]
    GC --> Boehm["boehm"]
    
    Scheduler --> SchedNone["none"]
    Scheduler --> Tasks["tasks"]
    Scheduler --> Asyncify["asyncify"]
    
    Opt --> O0["0/none\n(minimal)"]
    Opt --> O1["1\n(basic)"]
    Opt --> O2["2\n(maximum speed)"]
    Opt --> Os["s\n(small)"]
    Opt --> Oz["z\n(smallest)"]
```

Sources:
- [compileopts/options.go:11-17]() - Valid configuration option values
- [compileopts/config.go:165-182]() - Optimization level implementation
- [compileopts/options.go:64-126]() - Option validation

### Target Selection

The most important configuration option is the target, specifying what platform your code will run on.

Available targets can be listed by running:
```
tinygo targets
```

Targets are defined in JSON files in the `targets/` directory. For example, the WebAssembly target is defined in [targets/wasm.json:1-30]() and includes settings for the LLVM target triple, CPU type, features, and default configuration values.

### Garbage Collection Options

Select a garbage collection strategy with the `-gc` flag:

```
tinygo build -gc=conservative path/to/main.go
```

Available options, as defined in [compileopts/options.go:12]():
- `none`: No garbage collection
- `leaking`: Objects are never freed
- `conservative`: Standard GC for most targets
- `precise`: More accurate GC used for WebAssembly
- `boehm`: Uses the Boehm GC library (Linux)

### Scheduler Options

Control goroutine management with the `-scheduler` flag:

```
tinygo build -scheduler=tasks path/to/main.go
```

Available options, as defined in [compileopts/options.go:13]():
- `none`: No scheduler, only one goroutine
- `tasks`: Cooperative multitasking for concurrency
- `asyncify`: Used primarily for WebAssembly targets

### Optimization Levels

Control compilation optimization with the `-opt` flag:

```
tinygo build -opt=z path/to/main.go
```

Available options, as defined in [compileopts/options.go:17]():
- `0` or `none`: No optimization
- `1`: Basic optimizations
- `2`: More aggressive optimizations
- `s`: Optimize for size
- `z`: Optimize for minimum size (default)

## TinyGo Build Process

The diagram below illustrates how TinyGo compiles Go code to machine code:

```mermaid
flowchart TD
    Source["Go Source Code"] --> Loader["Package Loader\nloader.Load()"]
    Loader --> SSA["SSA Generation\nprogram.LoadSSA()"]
    SSA --> Compiler["TinyGo Compiler\ncompiler.CompilePackage()"]
    Compiler --> LLVM["LLVM IR"]
    LLVM --> Opt["LLVM Optimization\ntransform.OptimizePackage()"]
    Opt --> Backend["Target Backend\n(machine.EmitToMemoryBuffer())"]
    Backend --> Binary["Output Binary"]
    
    subgraph "Configuration"
        Target["Target Specification\ncompilopts.TargetSpec"]
        GC["GC Strategy\nconfig.GC()"]
        Scheduler["Scheduler\nconfig.Scheduler()"]
        OptLevel["Optimization Level\nconfig.OptLevel()"]
    end
    
    Target --> Compiler
    GC --> Compiler
    Scheduler --> Compiler
    OptLevel --> Opt
```

Sources:
- [builder/build.go:96-213]() - Build function implementation 
- [main.go:140-213]() - Top-level build command
- [compileopts/config.go:18-213]() - Configuration structure

The build process:
1. Load Go source files and dependencies
2. Generate Static Single Assignment (SSA) form
3. Compile Go SSA to LLVM Intermediate Representation (IR)
4. Apply LLVM optimizations based on target and optimization level
5. Generate machine code for the target platform

## Your First TinyGo Program

Let's start with a simple LED blinking example, which is the "Hello World" of embedded programming:

```go
package main

import (
    "machine"
    "time"
)

func main() {
    led := machine.LED
    led.Configure(machine.PinConfig{Mode: machine.PinOutput})
    for {
        led.Low()
        time.Sleep(time.Millisecond * 500)
        led.High()
        time.Sleep(time.Millisecond * 500)
    }
}
```

This example is from [src/examples/blinky1/blinky1.go:1-21]().

To build and flash this program to a supported board:

```
tinygo flash -target=<your-board> blinky1.go
```

Sources:
- [src/examples/blinky1/blinky1.go:1-21]() - Simple LED blinking example

### A More Advanced Example

For a more advanced example with multiple goroutines, you can use the second blinky example:

```go
package main

import (
    "machine"
    "time"
)

func main() {
    go led1()
    led2()
}

func led1() {
    led := machine.LED1
    led.Configure(machine.PinConfig{Mode: machine.PinOutput})
    for {
        println("+")
        led.Low()
        time.Sleep(time.Millisecond * 1000)

        println("-")
        led.High()
        time.Sleep(time.Millisecond * 1000)
    }
}

func led2() {
    led := machine.LED2
    led.Configure(machine.PinConfig{Mode: machine.PinOutput})
    for {
        println("  +")
        led.Low()
        time.Sleep(time.Millisecond * 420)

        println("  -")
        led.High()
        time.Sleep(time.Millisecond * 420)
    }
}
```

Source: [src/examples/blinky2/blinky2.go:1-45]()

### WebAssembly Example

To build for WebAssembly:

```
tinygo build -target=wasm -o main.wasm main.go
```

For WASI (WebAssembly System Interface):

```
tinygo build -target=wasip1 -o main.wasm main.go
```

The WebAssembly target configuration is defined in [targets/wasm.json:1-30]() and WASI inherits from it as shown in [targets/wasi.json:1-3]().

## Common Workflows

### Microcontroller Development Workflow

1. Write your Go code using the `machine` package for hardware access
2. Build and flash to your device:
   ```
   tinygo flash -target=<your-board> main.go
   ```
3. Debug if needed:
   ```
   tinygo debug -target=<your-board> main.go
   ```

### WebAssembly Development Workflow

1. Write your Go code
2. Build for WebAssembly:
   ```
   tinygo build -target=wasm -o main.wasm main.go
   ```
3. Use the generated `.wasm` file in your web projects

## Next Steps

Now that you're familiar with TinyGo basics:

1. Explore more examples in the TinyGo repository
2. Learn about the `machine` package for hardware access
3. Experiment with different targets and configuration options
4. Try more advanced features like:
   - Hardware communication protocols (I2C, SPI, UART)
   - External peripheral integration
   - Goroutines and channels for concurrent programming

For more detailed information, see:
- [Compiler Architecture](#2) - Deep dive into how TinyGo compiles code
- [Runtime System](#3) - Learn about memory management and goroutines
- [Hardware Abstraction Layer](#4) - Details on hardware support

---

# Page: Supported Platforms

# Supported Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/machine/board_arduino_mkrwifi1010.go](src/machine/board_arduino_mkrwifi1010.go)
- [src/machine/board_arduino_nano33.go](src/machine/board_arduino_nano33.go)
- [src/machine/board_circuitplay_express.go](src/machine/board_circuitplay_express.go)
- [src/machine/board_fe310.go](src/machine/board_fe310.go)
- [src/machine/board_feather-m0.go](src/machine/board_feather-m0.go)
- [src/machine/board_grandcentral-m4.go](src/machine/board_grandcentral-m4.go)
- [src/machine/board_hifive1b.go](src/machine/board_hifive1b.go)
- [src/machine/board_itsybitsy-m0.go](src/machine/board_itsybitsy-m0.go)
- [src/machine/board_p1am-100.go](src/machine/board_p1am-100.go)
- [src/machine/board_qtpy.go](src/machine/board_qtpy.go)
- [src/machine/board_trinket.go](src/machine/board_trinket.go)
- [src/machine/board_wioterminal.go](src/machine/board_wioterminal.go)
- [src/machine/board_xiao.go](src/machine/board_xiao.go)
- [src/machine/machine_atsamd21.go](src/machine/machine_atsamd21.go)
- [src/machine/machine_atsamd51.go](src/machine/machine_atsamd51.go)
- [src/machine/machine_esp32.go](src/machine/machine_esp32.go)
- [src/machine/machine_esp32c3_spi.go](src/machine/machine_esp32c3_spi.go)
- [src/machine/machine_esp8266.go](src/machine/machine_esp8266.go)
- [src/machine/machine_fe310.go](src/machine/machine_fe310.go)
- [src/machine/machine_generic.go](src/machine/machine_generic.go)
- [src/machine/machine_k210.go](src/machine/machine_k210.go)
- [src/machine/machine_nrf.go](src/machine/machine_nrf.go)
- [src/runtime/runtime.go](src/runtime/runtime.go)
- [src/runtime/runtime_arm7tdmi.go](src/runtime/runtime_arm7tdmi.go)
- [src/runtime/runtime_atsamd21.go](src/runtime/runtime_atsamd21.go)
- [src/runtime/runtime_atsamd51.go](src/runtime/runtime_atsamd51.go)
- [src/runtime/runtime_cortexm.go](src/runtime/runtime_cortexm.go)
- [src/runtime/runtime_cortexm_qemu.go](src/runtime/runtime_cortexm_qemu.go)
- [src/runtime/runtime_fe310.go](src/runtime/runtime_fe310.go)
- [src/runtime/runtime_fe310_baremetal.go](src/runtime/runtime_fe310_baremetal.go)
- [src/runtime/runtime_fe310_qemu.go](src/runtime/runtime_fe310_qemu.go)
- [src/runtime/runtime_nrf.go](src/runtime/runtime_nrf.go)
- [src/runtime/runtime_stm32.go](src/runtime/runtime_stm32.go)
- [src/runtime/runtime_unix.go](src/runtime/runtime_unix.go)

</details>



This document provides an overview of the hardware and software platforms supported by TinyGo. It covers microcontroller families, development boards, and runtime targets like WebAssembly that are compatible with the TinyGo compiler.

## Platform Categories

TinyGo supports a variety of target platforms, organized into three main categories:

```mermaid
graph TD
    TinyGo["TinyGo Compiler"]
    
    TinyGo --> Baremetal["Baremetal Targets"]
    TinyGo --> WASM["WebAssembly Targets"]
    TinyGo --> OS["Operating System Targets"]
    
    Baremetal --> ARM["ARM Microcontrollers
    Cortex-M0, M4, etc."]
    Baremetal --> RISCV["RISC-V Microcontrollers
    FE310, K210"]
    Baremetal --> ESP["Espressif Microcontrollers
    ESP32, ESP8266"]
    
    WASM --> Browser["Browser WebAssembly"]
    WASM --> WASI["WASI
    (WebAssembly System Interface)"]
    
    OS --> Linux["Linux"]
    OS --> Darwin["macOS/Darwin"]
    
    ARM --> Boards["Development Boards
    Arduino, Adafruit, etc."]
```

Sources: [src/machine/machine_atsamd51.go](), [src/machine/machine_atsamd21.go](), [src/machine/machine_nrf.go](), [src/machine/machine_k210.go](), [src/machine/machine_fe310.go](), [src/machine/machine_esp32.go](), [src/runtime/runtime_unix.go]()

## Microcontroller Support

TinyGo supports several families of microcontrollers, each with their own architecture and peripherals.

### ARM Cortex-M

TinyGo provides robust support for ARM Cortex-M microcontrollers, particularly:

- **ATSAMD21 (Cortex-M0+)**: Used in many Adafruit and Arduino boards
- **ATSAMD51 (Cortex-M4F)**: Higher performance ARM microcontroller
- **Nordic nRF52 series**: Bluetooth-capable microcontrollers
- **STM32 series**: Various STM32F and STM32L microcontrollers

These processors are supported through architecture-specific implementations in the machine package, with files like `machine_atsamd21.go` and `machine_atsamd51.go` providing the hardware abstraction layer.

Sources: [src/machine/machine_atsamd51.go](), [src/machine/machine_atsamd21.go](), [src/runtime/runtime_atsamd51.go](), [src/runtime/runtime_atsamd21.go]()

### RISC-V

TinyGo supports RISC-V microcontrollers, including:

- **SiFive FE310**: Found in HiFive1 and similar boards
- **Kendryte K210**: Dual-core RISC-V processor with AI acceleration

RISC-V support is implemented in files like `machine_fe310.go` and `machine_k210.go`, which define the platform-specific hardware interfaces.

Sources: [src/machine/machine_fe310.go](), [src/machine/machine_k210.go](), [src/runtime/runtime_fe310.go]()

### Espressif

TinyGo supports several Espressif microcontrollers:

- **ESP32**: Dual-core Wi-Fi and Bluetooth SoC
- **ESP8266**: Low-cost Wi-Fi microcontroller
- **ESP32-C3**: RISC-V based Wi-Fi and Bluetooth LE SoC

Each Espressif chip has its own implementation in the machine package, such as `machine_esp32.go` and `machine_esp8266.go`.

Sources: [src/machine/machine_esp32.go](), [src/machine/machine_esp32c3_spi.go](), [src/machine/machine_esp8266.go]()

## Development Board Support

TinyGo provides out-of-the-box support for popular development boards through board-specific configuration files.

### Supported Boards

| Manufacturer | Board Models |
|--------------|--------------|
| Adafruit     | Circuit Playground Express, Feather M0, ItsyBitsy M0, Trinket M0, QT Py |
| Arduino      | Nano 33 IoT, Nano 33 BLE, Uno, MKR series |
| Seeed Studio | Wio Terminal, XIAO |
| Nordic       | nRF52840-DK, nRF52833-DK |
| Sipeed       | MAix Bit (K210) |
| SiFive       | HiFive1 (FE310) |
| Others       | PyBadge, PyPortal, various STM32 boards |

Board support is implemented as pin mappings and configurations in board-specific files like `board_itsybitsy-m0.go` or `board_arduino_nano33.go`.

```mermaid
graph TD
    Machine["machine Package"]
    
    Machine --> PinMappings["Pin Mappings"]
    Machine --> Peripherals["Peripheral Configurations"]
    
    PinMappings --> BoardDefs["Board Definition Files"]
    Peripherals --> BoardDefs
    
    BoardDefs --> ItsyBitsy["ItsyBitsy M0
    board_itsybitsy-m0.go"]
    BoardDefs --> CPX["Circuit Playground Express
    board_circuitplay_express.go"]
    BoardDefs --> Nano33["Arduino Nano 33
    board_arduino_nano33.go"]
    BoardDefs --> Feather["Feather M0
    board_feather-m0.go"]
    BoardDefs --> WioTerminal["Wio Terminal
    board_wioterminal.go"]
    BoardDefs --> Others["Other Boards..."]
```

Sources: [src/machine/board_itsybitsy-m0.go](), [src/machine/board_circuitplay_express.go](), [src/machine/board_arduino_nano33.go](), [src/machine/board_feather-m0.go](), [src/machine/board_wioterminal.go](), [src/machine/board_trinket.go](), [src/machine/board_qtpy.go](), [src/machine/board_xiao.go]()

## WebAssembly Targets

TinyGo can compile Go code to WebAssembly, targeting:

- **Browser WebAssembly**: For running Go code in web browsers
- **WASI (WebAssembly System Interface)**: For server-side WebAssembly environments

WebAssembly support is provided through a different compilation path than microcontroller targets, but still uses TinyGo's efficient code generation and small runtime.

## Operating System Targets

TinyGo can also compile for conventional operating systems:

- **Linux**: Both x86_64 and ARM variants
- **macOS**: Darwin-based systems
- **Windows**: Limited support compared to Unix-like OSes

OS targeting is implemented in files like `runtime_unix.go`, which provides the necessary runtime support for operating system environments.

Sources: [src/runtime/runtime_unix.go]()

## Hardware Abstraction Layer

TinyGo's platform support is built on a hardware abstraction layer that provides a consistent API across different platforms while allowing for platform-specific optimizations.

```mermaid
graph TD
    GoApp["Go Application Code"]
    
    GoApp --> MachineAPI["machine Package API
    GPIO, SPI, I2C, UART, etc."]
    
    MachineAPI --> PlatformMachine["Platform-specific Machine Implementation
    machine_nrf.go, machine_atsamd21.go, etc."]
    
    PlatformMachine --> BoardSupport["Board-specific Support
    board_itsybitsy-m0.go, board_arduino_nano33.go, etc."]
    
    GoApp --> RuntimeAPI["runtime Package
    GC, Scheduling, etc."]
    
    RuntimeAPI --> PlatformRuntime["Platform-specific Runtime Implementation
    runtime_nrf.go, runtime_atsamd51.go, etc."]
    
    BoardSupport --> Hardware["Hardware Peripherals"]
    PlatformRuntime --> Hardware
```

Sources: [src/runtime/runtime.go](), [src/machine/machine_atsamd51.go](), [src/machine/machine_atsamd21.go](), [src/machine/machine_nrf.go](), [src/machine/board_itsybitsy-m0.go]()

### Common Hardware Interfaces

The `machine` package defines common interfaces for hardware peripherals:

| Interface | Description | Typical Implementation |
|-----------|-------------|------------------------|
| `Pin` | GPIO pin control | Platform-specific pin drivers |
| `ADC` | Analog-to-digital conversion | Platform-specific ADC controllers |
| `UART` | Serial communication | Platform-specific UART peripherals |
| `I2C` | I2C bus communication | Platform-specific I2C controllers |
| `SPI` | SPI bus communication | Platform-specific SPI controllers |
| `PWM` | Pulse width modulation | Platform-specific timers |

Each platform implements these interfaces according to its hardware capabilities, providing a consistent API for developers while allowing for platform-specific optimizations.

Sources: [src/machine/machine_atsamd51.go:74-205](), [src/machine/machine_nrf.go:43-62](), [src/machine/machine_k210.go:20-48]()

## Implementation Architecture

TinyGo's platform support is implemented through a layered architecture:

```mermaid
graph TD
    Machine["machine Package"]
    
    Machine --> CommonInterfaces["Common Hardware Interfaces
    Pin, UART, SPI, I2C, etc."]
    
    CommonInterfaces --> ArchSpecific["Architecture-specific Implementations"]
    
    ArchSpecific --> ARM["ARM Implementations
    machine_atsamd21.go, machine_atsamd51.go"]
    ArchSpecific --> RISCV["RISC-V Implementations
    machine_fe310.go, machine_k210.go"]
    ArchSpecific --> ESP["Espressif Implementations
    machine_esp32.go, machine_esp8266.go"]
    ArchSpecific --> Generic["Generic Implementation
    machine_generic.go"]
    
    ARM --> ARMBoards["ARM Board Definitions
    board_itsybitsy-m0.go, board_arduino_nano33.go, etc."]
```

Key components include:

1. **Device Packages**: For each microcontroller family, TinyGo includes a `device` package generated from vendor-provided SVD files.

2. **Machine Package**: Provides hardware abstraction with:
   - Common interfaces for hardware peripherals
   - Platform-specific implementations for each microcontroller family
   - Board-specific pin mappings and configurations

3. **Runtime Package**: Implements platform-specific runtime functions:
   - Memory management and garbage collection
   - Timing and scheduling
   - Initialization and startup code

Sources: [src/machine/machine_atsamd51.go](), [src/machine/machine_nrf.go](), [src/machine/machine_generic.go](), [src/runtime/runtime.go](), [src/runtime/runtime_nrf.go]()

## Adding New Platform Support

To support a new platform in TinyGo, several components are needed:

1. **Device Package**: Generated from SVD files for the microcontroller
2. **Machine Implementation**: Platform-specific implementation of the hardware interfaces
3. **Runtime Implementation**: Necessary runtime functions for the platform
4. **Board Definitions**: Pin mappings and configurations for specific boards

Support for new platforms typically starts with microcontroller family support and then expands to include specific development boards.

---

# Page: Compiler Architecture

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/build.go](builder/build.go)
- [builder/jobs.go](builder/jobs.go)
- [builder/library.go](builder/library.go)
- [cgo/cgo.go](cgo/cgo.go)
- [cgo/cgo_test.go](cgo/cgo_test.go)
- [cgo/const.go](cgo/const.go)
- [cgo/const_test.go](cgo/const_test.go)
- [cgo/libclang.go](cgo/libclang.go)
- [cgo/libclang_stubs.c](cgo/libclang_stubs.c)
- [cgo/testdata/basic.out.go](cgo/testdata/basic.out.go)
- [cgo/testdata/const.go](cgo/testdata/const.go)
- [cgo/testdata/const.out.go](cgo/testdata/const.out.go)
- [cgo/testdata/errors.go](cgo/testdata/errors.go)
- [cgo/testdata/errors.out.go](cgo/testdata/errors.out.go)
- [cgo/testdata/flags.out.go](cgo/testdata/flags.out.go)
- [cgo/testdata/symbols.go](cgo/testdata/symbols.go)
- [cgo/testdata/symbols.out.go](cgo/testdata/symbols.out.go)
- [cgo/testdata/types.go](cgo/testdata/types.go)
- [cgo/testdata/types.out.go](cgo/testdata/types.out.go)
- [compileopts/config.go](compileopts/config.go)
- [compileopts/options.go](compileopts/options.go)
- [compileopts/options_test.go](compileopts/options_test.go)
- [compileopts/target.go](compileopts/target.go)
- [compiler/calls.go](compiler/calls.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/defer.go](compiler/defer.go)
- [compiler/func.go](compiler/func.go)
- [compiler/gc.go](compiler/gc.go)
- [compiler/interface.go](compiler/interface.go)
- [loader/loader.go](loader/loader.go)
- [main.go](main.go)
- [main_test.go](main_test.go)
- [targets/wasi.json](targets/wasi.json)
- [targets/wasm.json](targets/wasm.json)
- [testdata/calls.go](testdata/calls.go)
- [testdata/calls.txt](testdata/calls.txt)
- [testdata/cgo/extra.go](testdata/cgo/extra.go)
- [testdata/cgo/test.h](testdata/cgo/test.h)
- [testdata/interface.go](testdata/interface.go)
- [testdata/interface.txt](testdata/interface.txt)

</details>



This document explains the architecture of the TinyGo compiler, which transforms Go source code into executables for various targets including microcontrollers, WebAssembly, and conventional operating systems. It details the compilation pipeline, key components, and how they interact to produce efficient binaries optimized for small places.

For information about runtime features like garbage collection and scheduler implementation, see [Runtime System](#3). For hardware abstraction details, see [Hardware Abstraction Layer](#4).

## Overview

TinyGo's compiler is designed around a multi-stage compilation pipeline that leverages LLVM as its backend. The compiler takes Go source code, transforms it through multiple intermediate representations, and ultimately produces target-specific binaries. The architecture emphasizes code size optimization while maintaining Go language compatibility.

```mermaid
flowchart TB
    Go["Go Source Code"] --> Loader["Package Loader"]
    Loader --> CGo["CGo Processing"]
    CGo --> SSA["SSA Generation"]
    SSA --> LLVM["LLVM IR Generation"]
    LLVM --> Optimize["LLVM Optimization"]
    Optimize --> CodeGen["Target Code Generation"]
    CodeGen --> Binary["Output Binary"]
    
    subgraph "Compiler Config"
        Config["CompileOpts Config"]
        Target["Target Specification"]
    end
    
    Config --> Loader
    Target --> Loader
    Config --> Optimize
    Target --> CodeGen
    
    style LLVM fill:#f5f5f5,stroke:#333,stroke-width:2px
    style SSA fill:#f5f5f5,stroke:#333,stroke-width:2px
```

**Diagram: TinyGo Compiler Architecture**

Sources: [compiler/compiler.go:92-135](compiler/compiler.go:92-135), [builder/build.go:100-218](builder/build.go:100-218), [compileopts/config.go:18-23](compileopts/config.go:18-23)

## Configuration System

TinyGo's compiler is highly configurable, allowing it to target a wide range of platforms with different requirements.

### CompileOpts Configuration

The `compileopts.Config` struct represents the complete configuration for a compilation:

```mermaid
classDiagram
    class Config {
        Options *Options
        Target *TargetSpec
        GoMinorVersion int
        TestConfig TestConfig
        Triple() string
        CPU() string
        Features() string
        ABI() string
        GOOS() string
        GOARCH() string
        BuildTags() []string
        GC() string
        OptLevel() (level string, speedLevel, sizeLevel int)
        PanicStrategy() string
    }
    
    class Options {
        GOOS string
        GOARCH string
        Target string
        Opt string
        GC string
        PanicStrategy string
        Scheduler string
        Debug bool
        Tags []string
        GlobalValues map[string]map[string]string
    }
    
    class TargetSpec {
        Triple string
        CPU string
        Features string
        ABI string
        GOOS string
        GOARCH string
        BuildTags []string
        GC string
        Scheduler string
        Libc string
        BuildMode string
        DefaultStackSize uint64
    }
    
    Config *-- Options
    Config *-- TargetSpec
```

**Diagram: Compiler Configuration**

Sources: [compileopts/config.go:18-62](compileopts/config.go:18-62), [compileopts/options.go:22-62](compileopts/options.go:22-62), [compileopts/target.go:25-69](compileopts/target.go:25-69)

The `Config` consolidates user options with target specifications to determine:
- Target platform triple (e.g., `wasm32-unknown-wasi`)
- CPU architecture
- Optimization levels
- Garbage collection strategy
- Scheduler implementation
- Build tags to include

Target specifications can be loaded from JSON files, allowing for inheritance and specialized configurations for different platforms.

Sources: [compileopts/target.go:179-203](compileopts/target.go:179-203)

## Compilation Pipeline

TinyGo's compilation process follows a series of well-defined stages:

```mermaid
flowchart TB
    Input["Input: Package Name/Files"] --> LoadPkg["Load Packages"]
    LoadPkg --> ParseAST["Parse Go AST"]
    ParseAST --> CGo{"CGo Used?"}
    CGo -->|Yes| CGoParse["Process CGo Declarations"]
    CGo -->|No| SSAGen["Generate SSA IR"]
    CGoParse --> SSAGen
    SSAGen --> LLVMIR["Generate LLVM IR"]
    LLVMIR --> Interp["Partial Evaluation"]
    Interp --> Optimize["Optimize"]
    Optimize --> Target{"Target Format?"}
    Target -->|Object| Object["Output .o File"]
    Target -->|Binary| Binary["Output Binary"]
    Target -->|WebAssembly| Wasm["Output .wasm File"]
    
    subgraph "Package Loading"
        LoadPkg
        ParseAST
        CGoParse
    end
    
    subgraph "IR Generation"
        SSAGen
        LLVMIR
        Interp
    end
    
    subgraph "Backend"
        Optimize
        Object
        Binary
        Wasm
    end
```

**Diagram: Compilation Pipeline**

Sources: [builder/build.go:96-356](builder/build.go:96-356), [compiler/compiler.go:276-356](compiler/compiler.go:276-356)

### Package Loading

The first stage of compilation is loading the necessary packages:

1. **Package Resolution**: Using the Go module system to resolve dependencies
2. **File Collection**: Gathering all Go source files for each package
3. **CGo Processing** (if needed): Processing C code embedded in Go files

TinyGo uses a custom package loader (`loader.Load`) that works with the standard Go build system to resolve dependencies while honoring build tags appropriate for the target platform.

Sources: [loader/loader.go:106-265](loader/loader.go:106-265)

### CGo Processing

When a package uses CGo (via `import "C"`), TinyGo processes the C code using libclang:

1. Extract C preamble (code before `import "C"`)
2. Parse the C code to extract types, functions, and constants
3. Generate Go stubs for C functions and types

The CGo processor transforms C declarations into Go declarations that can be understood by the Go type checker and later converted to appropriate LLVM calls.

Sources: [cgo/cgo.go:124-145](cgo/cgo.go:124-145), [cgo/libclang.go:113-115](cgo/libclang.go:113-115)

### SSA Generation

Go source code is transformed into Static Single Assignment (SSA) form, an intermediate representation where each variable is assigned exactly once:

1. Parse Go files into AST
2. Type check using Go's standard type checker
3. Convert to SSA using Go's standard SSA package
4. Build SSA for the entire program

The SSA representation makes optimizations and analysis easier for subsequent compilation stages.

Sources: [compiler/compiler.go:283-299](compiler/compiler.go:283-299)

### LLVM IR Generation

The TinyGo compiler converts SSA to LLVM Intermediate Representation (IR):

1. Translate Go packages to LLVM modules
2. Implement Go-specific features (interfaces, defer, etc.)
3. Generate special runtime calls as needed

This stage handles the mapping between Go's semantics and LLVM's lower-level representation.

Sources: [compiler/compiler.go:385-390](compiler/compiler.go:385-390)

### Optimization

TinyGo performs several optimization passes:

1. **Partial Evaluation**: Evaluates package initialization at compile time when possible
2. **LLVM Optimizations**: Standard optimizations based on the configured level
3. **Size Optimizations**: Special passes to reduce binary size

The optimization level can be configured via the `-opt` flag, with options ranging from minimal (`0`) to size-optimized (`z`).

Sources: [compileopts/config.go:165-182](compileopts/config.go:165-182), [builder/build.go:483](builder/build.go:483)

## Key Subsystems

### Interface Implementation

Go interfaces pose a unique challenge for a compiler targeting small devices. TinyGo implements interfaces efficiently:

```mermaid
flowchart TB
    subgraph "Runtime Type System"
        TypeCode["Type Codes (Metadata)"]
        ItfTable["Interface Tables"]
    end
    
    subgraph "Interface Value"
        TypePtr["Type Pointer"]
        DataPtr["Data Pointer"]
    end
    
    subgraph "Interface Operations"
        TypeAssert["Type Assertions"]
        Method["Method Dispatch"]
    end
    
    TypeCode --> TypePtr
    ItfTable --> Method
    TypePtr --> TypeAssert
    DataPtr --> Method
```

**Diagram: Interface System**

Sources: [compiler/interface.go:77-85](compiler/interface.go:77-85), [compiler/interface.go:123-169](compiler/interface.go:123-169)

Interfaces are represented as a two-field structure:
- Type code pointer: Points to compile-time generated type information
- Value pointer: Points to the actual data

Type information is generated at compile time with details about methods, field layouts, and type identity, allowing efficient runtime operations like type assertions and method dispatching.

### Defer Implementation

The `defer` mechanism is implemented through a linked list of defer frames:

```mermaid
flowchart LR
    subgraph "Function Entry"
        DeferPtr["Defer List Pointer\n(Initially null)"]
    end
    
    subgraph "Defer Statement"
        Frame1["Defer Frame 1"]
        Frame2["Defer Frame 2"]
        Frame3["Defer Frame 3"]
    end
    
    subgraph "Function Exit"
        RunDefers["runtime.rundefers()"]
    end
    
    DeferPtr --> Frame1
    Frame1 --> Frame2
    Frame2 --> Frame3
    RunDefers --> Frame1
```

**Diagram: Defer Mechanism**

Sources: [compiler/defer.go:63-76](compiler/defer.go:63-76)

When a `defer` statement is encountered:
1. A new defer frame is allocated
2. Function pointer and arguments are stored in the frame
3. The frame is linked to the previous defer frame
4. The list head is updated

At function exit, `runtime.rundefers` is called to execute deferred functions in reverse order.

### Function Calling Convention

TinyGo implements an efficient calling convention for Go functions:

```mermaid
flowchart TB
    subgraph "Go Function"
        FnPtr["Function Pointer"]
        Context["Context Pointer"]
    end
    
    subgraph "Parameters"
        RegularParams["Regular Parameters"]
        ContextParam["Context Parameter"]
    end
    
    FnPtr --> Call["Function Call"]
    Context --> ContextParam
    RegularParams --> Call
    Call --> Result["Return Values"]
```

**Diagram: Function Calling Convention**

Sources: [compiler/calls.go:38-54](compiler/calls.go:38-54), [compiler/func.go:15-22](compiler/func.go:15-22)

Function values in TinyGo consist of two parts:
- Function pointer: Points to the actual code
- Context pointer: Used for closures (or null for regular functions)

All function calls include an implicit context parameter, enabling efficient closures and consistent ABI across different platforms.

### Special Target Support

TinyGo includes specialized support for WebAssembly and other targets:

```mermaid
flowchart TB
    subgraph "WebAssembly"
        WASM["WebAssembly Target"]
        WASI["WASI Target"]
    end
    
    subgraph "Features"
        Scheduler["Asyncify Scheduler"]
        Exports["WASM Exports"]
        WT["wasm-tools Integration"]
    end
    
    WASM --> Scheduler
    WASM --> Exports
    WASI --> Exports
    WASI --> WT
    
    subgraph "Libc Support"
        WASILibc["WASI-libc"]
        WASMBuiltins["WASM Builtins"]
    end
    
    WASI --> WASILibc
    WASM --> WASMBuiltins
```

**Diagram: WebAssembly Support**

Sources: [targets/wasm.json:1-30](targets/wasm.json:1-30)

WebAssembly support includes:
- WASI support for filesystem and other OS interfaces
- JavaScript interoperability
- Asyncify scheduler for goroutines
- WASM export annotations for exposing Go functions

## Build System Integration

The compiler integrates with a build system that manages the compilation process:

```mermaid
flowchart TB
    Command["TinyGo Command"] --> Build["Build Function"]
    Build --> Config["Load Config"]
    Config --> Machine["Create Target Machine"]
    Machine --> LoadPkgs["Load Packages"]
    LoadPkgs --> BuildPkgs["Build Packages"]
    
    subgraph "Package Jobs"
        BuildPkgs --> PackageJob1["Package 1"]
        BuildPkgs --> PackageJob2["Package 2"]
        BuildPkgs --> PackageJobN["Package N"]
    end
    
    PackageJob1 --> Link["Link Packages"]
    PackageJob2 --> Link
    PackageJobN --> Link
    
    Link --> Format["Format Output"]
    Format --> Binary["Final Binary"]
    
    subgraph "Libc Integration"
        LibC["Libc Selection"]
        LibMusl["musl"]
        LibPico["picolibc"]
        WASI["wasi-libc"]
    end
    
    Config --> LibC
    LibC --> LibMusl
    LibC --> LibPico
    LibC --> WASI
    LibC --> BuildPkgs
```

**Diagram: Build System Integration**

Sources: [builder/build.go:100-150](builder/build.go:100-150), [builder/library.go:50-76](builder/library.go:50-76)

The build system:
1. Parses and validates configuration options
2. Sets up a build cache to speed up incremental builds
3. Creates parallel compilation jobs for each package
4. Manages dependencies between packages
5. Handles C library integration (musl, picolibc, wasi-libc, etc.)
6. Performs linking and final binary generation

## Conclusion

TinyGo's compiler architecture is designed to efficiently translate Go code to a variety of target platforms with minimal overhead. By leveraging LLVM's optimization infrastructure and implementing specialized handling for Go-specific features like interfaces and defers, TinyGo achieves the goal of "Go for small places."

The compiler's modular design separates concerns like configuration, package loading, and code generation, making it extensible for new targets and language features. The focus on size optimization and careful memory management makes TinyGo suitable for constrained environments like microcontrollers and WebAssembly.

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/build.go](builder/build.go)
- [builder/jobs.go](builder/jobs.go)
- [builder/library.go](builder/library.go)
- [compileopts/config.go](compileopts/config.go)
- [compileopts/options.go](compileopts/options.go)
- [compileopts/options_test.go](compileopts/options_test.go)
- [compileopts/target.go](compileopts/target.go)
- [compiler/calls.go](compiler/calls.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/defer.go](compiler/defer.go)
- [compiler/func.go](compiler/func.go)
- [compiler/gc.go](compiler/gc.go)
- [compiler/interface.go](compiler/interface.go)
- [compiler/llvm.go](compiler/llvm.go)
- [interp/README.md](interp/README.md)
- [interp/compiler.go](interp/compiler.go)
- [interp/errors.go](interp/errors.go)
- [interp/interp.go](interp/interp.go)
- [interp/interpreter.go](interp/interpreter.go)
- [interp/memory.go](interp/memory.go)
- [interp/testdata/basic.ll](interp/testdata/basic.ll)
- [interp/testdata/basic.out.ll](interp/testdata/basic.out.ll)
- [main.go](main.go)
- [main_test.go](main_test.go)
- [targets/wasi.json](targets/wasi.json)
- [targets/wasm.json](targets/wasm.json)
- [testdata/calls.go](testdata/calls.go)
- [testdata/calls.txt](testdata/calls.txt)
- [testdata/interface.go](testdata/interface.go)
- [testdata/interface.txt](testdata/interface.txt)

</details>



This page describes the TinyGo compilation pipeline, explaining how Go source code is transformed into executable binaries for various targets including microcontrollers and WebAssembly. For information about the overall architecture of TinyGo, see [Compiler Architecture](#2).

## Overview

TinyGo compiles Go code through a series of transformations, ultimately using LLVM as its backend compiler infrastructure. This multi-stage process allows TinyGo to compile Go programs for resource-constrained environments while maintaining compatibility with the Go language.

```mermaid
flowchart TD
    Source["Go Source Files"] --> Loader["Package Loader"]
    Loader --> SSA["SSA Generation"]
    SSA --> Compiler["TinyGo Compiler"]
    Compiler --> LLVMIR["LLVM IR"]
    LLVMIR --> Optimizer["Optimization Passes"]
    Optimizer --> FinalIR["Optimized LLVM IR"]
    FinalIR --> CodeGen["Code Generation"]
    CodeGen --> Binary["Output Binary"]
    
    Interp["Partial Evaluator"] -- "Execute init code" --> Compiler
    Config["Target Configuration"] --> Compiler
    Config --> Optimizer
    Config --> CodeGen
```

Sources: [builder/build.go:96-357](), [compiler/compiler.go:276-357]()

## Configuration and Target Setup

The compilation process begins with processing command-line arguments and loading a target specification. TinyGo supports a wide range of target platforms, from microcontrollers to WebAssembly, and each target has specific configuration options.

```mermaid
flowchart LR
    CLI["Command Line Interface"] --> Options["CompileOpts Options"]
    Options --> Config["Config Creation"]
    Options --> Target["Target Specification"]
    Target --> Config
    Config --> Compiler["Compiler Configuration"]
```

The target specification defines important properties:
- LLVM target triple (e.g., `wasm32-unknown-wasi` for WebAssembly)
- CPU architecture and features
- Operating system (GOOS) and architecture (GOARCH)
- Memory model, garbage collection strategy
- Scheduler implementation
- Default stack size and other configuration parameters

Sources: [compileopts/config.go:18-89](), [compileopts/target.go:25-70](), [main.go:140-213]()

## Program Loading

After configuration, TinyGo loads the Go source files and parses them. This process is handled by the `loader` package, which:

1. Loads the entry point package (specified by the user)
2. Resolves and loads all dependencies recursively
3. Parses all Go source files into Abstract Syntax Trees (ASTs)
4. Performs type checking to ensure type correctness

```mermaid
flowchart TD
    PkgName["Package Name Input"] --> LoadPkg["Load Main Package"]
    LoadPkg --> LoadDeps["Load Dependencies"]
    LoadDeps --> ParseGo["Parse Go Files"]
    ParseGo --> AST["Abstract Syntax Tree"]
    AST --> TypeCheck["Type Checking"]
    TypeCheck --> TypedAST["Typed AST"]
```

Sources: [builder/build.go:231-236]()

## Static Single Assignment (SSA) Generation

Once the code is loaded and type-checked, TinyGo converts it to Static Single Assignment (SSA) form. SSA is an intermediate representation where each variable is assigned exactly once, making it easier to analyze and optimize the code.

This conversion is performed using Go's standard `go/ssa` package, which transforms the typed AST into SSA form. The `LoadSSA()` function creates a program in SSA form, which is then used by the compiler.

Sources: [builder/build.go:260]()

## Package Compilation

The heart of the TinyGo compiler is the `compiler` package, which translates Go's SSA representation into LLVM IR (Intermediate Representation). This is done on a per-package basis:

```mermaid
flowchart TD
    SSA["SSA Program"] --> CompilePackages["Compile Each Package"]
    
    subgraph "Per Package Compilation"
        SSABuild["Build SSA for Package"]
        SSAtoLLVM["Convert SSA to LLVM IR"]
        HandleTypes["Process Types/Methods"]
        HandleFuncs["Compile Functions"]
        HandleGlobals["Process Globals"]
        InterpInit["Interpret Initializers"]
        OptimizePackage["Optimize Package"]
        SerializeBitcode["Serialize to Bitcode"]
    end
    
    CompilePackages --> "Per Package Compilation"
    SSABuild --> SSAtoLLVM
    SSAtoLLVM --> HandleTypes
    SSAtoLLVM --> HandleFuncs
    SSAtoLLVM --> HandleGlobals
    HandleFuncs --> InterpInit
    HandleTypes --> OptimizePackage
    HandleGlobals --> OptimizePackage
    InterpInit --> OptimizePackage
    OptimizePackage --> SerializeBitcode
```

The `CompilePackage` function handles this transformation for a single package. It:

1. Creates a compiler context with the target machine and configuration
2. Builds SSA representation for the package
3. Initializes debug information if requested
4. Loads AST comments like `//go:extern` on globals
5. Compiles all functions, methods, and global variables
6. Transforms Go-specific features like interfaces, defer, etc.
7. Serializes the LLVM module as bitcode for caching

Sources: [compiler/compiler.go:276-357](), [compiler/compiler.go:804-931]()

## Special Go Feature Handling

TinyGo implements several Go language features that require special handling:

### Interfaces

Go interfaces are implemented using a two-part structure:
- A typecode that describes the concrete type
- A value pointer that points to the actual data

Interface operations (type assertions, method calls) are translated into appropriate runtime calls.

Sources: [compiler/interface.go:72-85]()

### Defer

The `defer` keyword is implemented by transforming functions:
- Creating an alloca in the entry block for a linked list of defer frames
- Adding code to create new defer frames when `defer` statements execute
- Adding runtime calls to execute deferred functions on return

Sources: [compiler/defer.go:51-66]()

## Partial Evaluation

A unique feature of TinyGo is its partial evaluator (the `interp` package), which interprets code at compile time when possible. This is especially useful for package initialization code:

```mermaid
flowchart LR
    SSA["Package Initializer"] --> Interpreter["Partial Evaluator"]
    Interpreter -- "Constants and computed values" --> Compiler["Compiler"]
    Interpreter -- "Runtime code for dynamic parts" --> Compiler
```

The partial evaluator:
1. Executes parts of the program deterministically at compile time
2. Pre-computes constants and initialization code
3. Optimizes away code that doesn't need to run at runtime
4. Falls back to runtime execution for code that can't be evaluated statically

Sources: [interp/interpreter.go:14-38](), [compiler/compiler.go:469-481]()

## Linking and Optimization

After all packages are compiled to LLVM bitcode, they are linked together into a single LLVM module. This linked module undergoes additional optimization passes:

```mermaid
flowchart TD
    Packages["Package Bitcode Files"] --> LinkModules["Link Modules"]
    LinkModules --> GlobalOpt["Global Optimizations"]
    InterpAll["Interpret initAll"] --> GlobalOpt
    GlobalOpt --> FinalOpt["Final Optimization Passes"]
    FinalOpt --> OptimizedIR["Optimized LLVM IR"]
```

TinyGo performs several optimization passes:
1. Link-time optimization across package boundaries
2. Dead code elimination
3. Function inlining
4. Size optimizations (especially important for embedded targets)

Sources: [builder/build.go:519-670]()

## Code Generation

The final stage is code generation, where the optimized LLVM IR is transformed into machine code for the target platform. Depending on the target, this may involve:

1. Generating native machine code (for microcontrollers or desktop platforms)
2. Generating WebAssembly for browser or WASI targets
3. Creating appropriate binary formats (ELF, hex, UF2, etc.)
4. Adding any required runtime components

```mermaid
flowchart TD
    OptimizedIR["Optimized LLVM IR"] --> Generate["Code Generation"]
    Generate --> BinaryFormat["Binary Format Conversion"]
    BinaryFormat --> FinalBinary["Final Binary"]
    
    Target["Target Specification"] --> Generate
    Target --> BinaryFormat
```

Sources: [builder/build.go:671-859](), [compileopts/config.go:457-489]()

## Cache Management

To improve compilation speed for incremental builds, TinyGo implements a caching system:

1. Each package compilation is cached based on a hash of its source files, imports, and configuration
2. Cached bitcode files are reused when possible
3. The cache is stored in the Go cache directory (or a temporary directory if caching is disabled)

Sources: [builder/build.go:119-133](), [builder/build.go:377-405]()

## Compilation Drivers

The entire compilation pipeline is orchestrated by:

- The `Build` function in the `builder` package for the high-level process
- The `CompilePackage` function in the `compiler` package for per-package compilation
- Various specialized components for interfaces, defer handling, garbage collection, etc.

Sources: [builder/build.go:96-357](), [compiler/compiler.go:276-357]()

## Example Compilation Flow

To illustrate the entire process, here's an example of how a simple Go program is compiled for WebAssembly:

```mermaid
flowchart TD
    Source["main.go"] --> Configuration["Configure for WASM"]
    Configuration --> Parse["Parse Go Source"]
    Parse --> TypeCheck["Type Checking"]
    TypeCheck --> SSA["Generate SSA"]
    SSA --> LLVMIR["Convert to LLVM IR"]
    LLVMIR --> WASMSpecific["WASM-specific Transformations"]
    WASMSpecific --> Optimize["Optimize"]
    Optimize --> EmitWASM["Emit WebAssembly"]
    EmitWASM --> WasmFile["main.wasm"]
    
    subgraph "WASM-specific Transformations"
        ImportSetup["Set up WASM Imports"]
        ExportSetup["Set up WASM Exports"]
        MemorySetup["Configure WASM Memory"]
    end
```

Sources: [targets/wasm.json:1-30](), [compiler/compiler.go:276-357]()

## Conclusion

The TinyGo compilation pipeline transforms Go source code to efficient machine code through multiple stages of representation and optimization. By leveraging LLVM as a backend and implementing custom handling for Go language features, TinyGo enables Go programming on constrained platforms that would otherwise be inaccessible.

This compilation approach allows TinyGo to:
- Target a wide range of platforms from microcontrollers to WebAssembly
- Optimize aggressively for code size and performance
- Support Go language features within resource constraints
- Maintain compatibility with standard Go where possible

---

# Page: Interface and Defer Handling

# Interface and Defer Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/calls.go](compiler/calls.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/defer.go](compiler/defer.go)
- [compiler/func.go](compiler/func.go)
- [compiler/gc.go](compiler/gc.go)
- [compiler/interface.go](compiler/interface.go)
- [compiler/map.go](compiler/map.go)
- [src/runtime/hashmap.go](src/runtime/hashmap.go)
- [testdata/calls.go](testdata/calls.go)
- [testdata/calls.txt](testdata/calls.txt)
- [testdata/interface.go](testdata/interface.go)
- [testdata/interface.txt](testdata/interface.txt)
- [testdata/map.go](testdata/map.go)
- [testdata/map.txt](testdata/map.txt)

</details>



This document explains how TinyGo implements interfaces and defer statements, two of Go's more complex language features. TinyGo uses specialized implementations optimized for embedded systems and other constrained environments while maintaining standard Go semantics.

For related topics, see [Memory Management and Garbage Collection](#3.1) and [Error Handling and Panics](#3.2).

## Interface Implementation

TinyGo's interfaces are implemented differently from the standard Go compiler to optimize for code size and efficiency in constrained environments.

### Interface Structure

In TinyGo, an interface value is represented as a 2-field structure named `_interface`:

```mermaid
graph TD
    Interface["Interface Value (_interface)"] 
    TypeCode["Type Code (typecode)"]
    Value["Value Pointer (value)"]
    
    Interface -->|"field 0"| TypeCode
    Interface -->|"field 1"| Value
    
    TypeCode -->|contains| Methods["Method Table"]
    TypeCode -->|contains| TypeKind["Type Kind (uint8)"]
    TypeCode -->|contains| TypeInfo["Type Information"]
```

The `createMakeInterface` function creates this 2-field structure with:
- A type code - a pointer to type metadata
- A value reference - either a pointer to the actual value or the value packed directly

Sources: [compiler/interface.go:78-85]()

### Type Code System

Each Go type has a unique type code - a pointer to a global constant structure describing the type:

```mermaid
graph LR
    subgraph "Type Code Repository"
        Basic["Basic Types"]
        Named["Named Types"]
        Struct["Struct Types"]
        Interface["Interface Types"]
        Pointer["Pointer Types"]
        Slice["Slice Types"]
        Map["Map Types"]
        Channel["Channel Types"]
    end
    
    TypeCode["getTypeCode()"] --> Basic
    TypeCode --> Named
    TypeCode --> Struct
    TypeCode --> Interface
    TypeCode --> Pointer
    TypeCode --> Slice
    TypeCode --> Map
    TypeCode --> Channel
    
    Basic -->|contains| BasicInfo["Kind, PtrTo"]
    Named -->|contains| NamedInfo["NumMethods, PtrTo, Underlying, PkgPath, Name"]
    Struct -->|contains| StructInfo["NumMethods, PtrTo, PkgPath, Size, Fields[]"]
    Interface -->|contains| InterfaceInfo["PtrTo, (Methods)"]
    Pointer -->|contains| PointerInfo["NumMethods, ElementType"]
    Slice -->|contains| SliceInfo["NumMethods, PtrTo, ElementType"]
    Map -->|contains| MapInfo["NumMethods, PtrTo, ElementType, KeyType"]
    Channel -->|contains| ChannelInfo["Direction, PtrTo, ElementType"]
```

The `getTypeCode` function generates type metadata which includes:
- Type kind (int, string, struct, etc.)
- Methods the type implements
- Type-specific information (fields, element types, etc.)

Sources: [compiler/interface.go:124-461]()

### Type Assertions

Type assertions check if an interface value contains a specific type or implements a specific interface:

```mermaid
flowchart TD
    A["Type Assert: x.(T)"] --> B{"Is T an interface?"}
    B -->|"Yes"| C["Check if value's type implements T"]
    B -->|"No"| D["Check if value's type equals T"]
    C -->|"Success"| E["Return interface value"]
    C -->|"Failure"| F["Panic or return zero, ok=false"]
    D -->|"Success"| G["Extract value from interface"]
    D -->|"Failure"| H["Panic or return zero, ok=false"]
```

Type assertions are implemented in `createTypeAssert`, which:
- For concrete types: Compares the type code and extracts the value if matched
- For interface types: Checks if the value's type implements the interface

Sources: [compiler/interface.go:683-771]()

## Defer Implementation

The TinyGo `defer` statement is implemented using a linked list of deferred calls executed when a function returns.

### Defer Structure

Each defer statement creates a frame in a linked list:

```mermaid
graph LR
    FunctionEntry["Function Entry Block"] --> DeferPtr["deferPtr (alloca)"]
    DeferPtr -->|"points to"| Defer1["Defer Frame 1"]
    Defer1 -->|"next"| Defer2["Defer Frame 2"]
    Defer2 -->|"next"| Defer3["Defer Frame 3"]
    Defer3 -->|"next"| Null["nil"]
    
    Defer1 -->|"contains"| Callback1["Callback ID 1"]
    Defer1 -->|"contains"| Args1["Arguments 1"]
    
    Defer2 -->|"contains"| Callback2["Callback ID 2"]
    Defer2 -->|"contains"| Args2["Arguments 2"]
    
    Defer3 -->|"contains"| Callback3["Callback ID 3"]
    Defer3 -->|"contains"| Args3["Arguments 3"]
```

The `deferInitFunc` initializes this structure at the beginning of a function that contains defers, creating a null-initialized pointer to the defer list head.

Sources: [compiler/defer.go:55-82]()

### Defer Execution Flow

When a function returns, all deferred calls are executed in LIFO order (Last In, First Out):

```mermaid
sequenceDiagram
    participant F as "Function"
    participant D as "Defer List"
    participant R as "runtime.rundefers"
    
    F->>F: Function body executes
    F->>D: Add defer 1 to list (createDefer)
    F->>D: Add defer 2 to list (createDefer)
    F->>D: Add defer 3 to list (createDefer)
    F->>R: Call runtime.rundefers at return
    R->>D: Pop defer 3 from list
    R->>D: Execute defer 3
    R->>D: Pop defer 2 from list
    R->>D: Execute defer 2
    R->>D: Pop defer 1 from list
    R->>D: Execute defer 1
    R-->>F: Return to function
    F-->>: Function return completes
```

The creation of each defer happens in `createDefer`, which builds the defer frame and adds it to the list. The execution is handled by `createRunDefers`, which creates a loop to execute all deferred calls.

Sources: [compiler/defer.go:272-421](), [compiler/defer.go:424-475]()

### Panic and Recover

For functions that contain recover statements, TinyGo adds code to handle panics:

```mermaid
flowchart TD
    A["Function with defer/recover"] --> B["Create defer frame and landingpad"]
    B --> C["Set up invoke checkpoints"]
    C --> D["Function body executes"]
    D --> E{"Panic occurs?"}
    E -->|"No"| F["Run defers normally"]
    E -->|"Yes"| G["Jump to landing pad"]
    G --> H["Run defers"]
    H --> I{"Recover called?"}
    I -->|"Yes"| J["Return to normal execution"]
    I -->|"No"| K["Continue propagating panic"]
```

The checkpoint mechanism for detecting panics uses architecture-specific inline assembly that performs similarly to `setjmp`/`longjmp` in C. This saves the current execution state before potentially-panicking operations.

Sources: [compiler/defer.go:89-104](), [compiler/defer.go:109-229]()

## Defer Types

TinyGo handles several types of deferred calls:

| Defer Type | Description | Implementation |
|------------|-------------|----------------|
| Regular Function | A named function call | Stores function pointer and arguments |
| Method | A method on a concrete type | Stores receiver and method pointer |
| Interface Method | A method call on an interface | Stores interface value and method information |
| Closure | An anonymous function | Stores closure context and function pointer |
| Builtin | A builtin function (e.g., `close`) | Special handling for each builtin |

Different defer types are handled in `createDefer` with specialized code paths for each case.

Sources: [compiler/defer.go:275-392]()

## Platform Support

Not all platforms support the full interface and defer functionality:

- **Recover Support:** 
  - WebAssembly: No recover support (needs exception handling proposal)
  - RISC-V, Xtensa: No recover support yet (pending implementation)
  - Other architectures: Full support

- **Architecture-specific Implementation:** Different CPU architectures require custom implementations for the setjmp-like functionality, with specific code for x86, ARM, MIPS, etc.

The architecture-specific support is determined in `supportsRecover`.

Sources: [compiler/defer.go:28-41](), [compiler/defer.go:109-229]()

## Optimization Details

TinyGo applies several optimizations to make interfaces and defers efficient:

### Interface Optimizations

1. **Type Code Caching:** Type codes are cached to avoid redundant generation
2. **Binary Key Detection:** Hash tables detect when keys can be compared with memequal
3. **Interface Tables:** Precomputed method lookup tables for better performance

Sources: [compiler/interface.go:124-173](), [compiler/map.go:250-271]()

### Defer Optimizations

1. **Stack vs Heap Allocation:** Defer frames are allocated on the stack when possible, but use heap allocation in loops:

```mermaid
flowchart TD
    A["Defer statement"] --> B{"Is in loop?"}
    B -->|"No"| C["Use stack allocation (llvmutil.CreateEntryBlockAlloca)"]
    B -->|"Yes"| D["Use heap allocation (runtime.alloc)"]
    C --> E["Store callback and arguments"]
    D --> E
    E --> F["Add to defer list"]
```

2. **Loop Detection:** The `isInLoop` function detects when defer statements are in loops using a breadth-first search through the block graph.

Sources: [compiler/defer.go:403-416](), [compiler/defer.go:232-263]()

This page provides a high-level overview of interface and defer handling in TinyGo. For more detailed information, see the source code implementation.

---

# Page: CGo Support

# CGo Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/commands.go](builder/commands.go)
- [builder/error.go](builder/error.go)
- [builder/tools.go](builder/tools.go)
- [cgo/cgo.go](cgo/cgo.go)
- [cgo/cgo_test.go](cgo/cgo_test.go)
- [cgo/const.go](cgo/const.go)
- [cgo/const_test.go](cgo/const_test.go)
- [cgo/libclang.go](cgo/libclang.go)
- [cgo/libclang_stubs.c](cgo/libclang_stubs.c)
- [cgo/testdata/basic.out.go](cgo/testdata/basic.out.go)
- [cgo/testdata/const.go](cgo/testdata/const.go)
- [cgo/testdata/const.out.go](cgo/testdata/const.out.go)
- [cgo/testdata/errors.go](cgo/testdata/errors.go)
- [cgo/testdata/errors.out.go](cgo/testdata/errors.out.go)
- [cgo/testdata/flags.out.go](cgo/testdata/flags.out.go)
- [cgo/testdata/symbols.go](cgo/testdata/symbols.go)
- [cgo/testdata/symbols.out.go](cgo/testdata/symbols.out.go)
- [cgo/testdata/types.go](cgo/testdata/types.go)
- [cgo/testdata/types.out.go](cgo/testdata/types.out.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [loader/loader.go](loader/loader.go)
- [testdata/cgo/extra.go](testdata/cgo/extra.go)
- [testdata/cgo/test.h](testdata/cgo/test.h)
- [testdata/errors/linker-flashoverflow.go](testdata/errors/linker-flashoverflow.go)
- [testdata/errors/linker-ramoverflow.go](testdata/errors/linker-ramoverflow.go)
- [testdata/errors/linker-undefined.go](testdata/errors/linker-undefined.go)

</details>



## Overview

This page documents TinyGo's implementation of CGo, which enables calling C code from Go. Unlike the standard Go compiler which uses a preprocessing step, TinyGo implements CGo by directly modifying the Abstract Syntax Tree (AST) during compilation. This approach preserves better debug information while providing comprehensive support for C types, functions, and constants.

```mermaid
flowchart TD
    subgraph "CGo Processing Flow"
        direction LR
        GoSource["Go Source with\nimport \"C\""] --> Parser["Go Parser"]
        Parser --> ExtractCCode["Extract C Code\nfrom Comments"]
        ExtractCCode --> ProcessDirectives["Process #cgo\nDirectives"]
        ProcessDirectives --> ParseCCode["Parse C Code\nwith libclang"]
        ParseCCode --> GenerateBindings["Generate Go\nBindings"]
        GenerateBindings --> MergeAST["Merge into\nGo AST"]
        MergeAST --> CompileCode["TinyGo\nCompiler"]
    end
    
    style GoSource fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CompileCode fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [cgo/cgo.go:256-432](), [cgo/libclang.go:113-209]()

## Implementation Approach

TinyGo's CGo implementation modifies the AST directly instead of using a preprocessing step, offering several advantages:

1. Debug information is preserved as much as possible
2. Source locations are maintained for better error messages
3. Integration with TinyGo's compilation pipeline is more direct

```mermaid
graph TB
    subgraph "CGo Implementation Components"
        direction LR
        cgoPackage["cgoPackage\nContainer"] --> cgoFile["cgoFile\nPer-file Processing"]
        cgoFile --> LibClang["libclang Integration"]
        cgoFile --> ConstParser["C Constant Parser"]
        cgoPackage --> ASTManipulation["AST Manipulation"]
        
        LibClang --> TypeConversion["Type Conversion"]
        LibClang --> FunctionHandler["Function Handler"]
        LibClang --> MacroHandler["Macro Handler"]
    end
```

Sources: [cgo/cgo.go:34-52](), [cgo/cgo.go:56-62](), [cgo/libclang.go:87-101]()

## CGo Processing Pipeline

The CGo support in TinyGo follows these key steps:

1. **Identifying CGo Imports**: Locates `import "C"` statements in Go source files
2. **Extracting C Code**: Parses the comments above the import statement which contain C code
3. **Processing CGo Directives**: Handles `#cgo` directives for compiler and linker flags
4. **C Code Parsing**: Uses libclang to parse C code fragments
5. **Go Binding Generation**: Creates Go declarations corresponding to C types, functions, and variables
6. **AST Modification**: Integrates the generated code into the Go AST

```mermaid
sequenceDiagram
    participant Loader as "Package Loader"
    participant CGo as "CGo Processor"
    participant LibClang as "libclang"
    participant AST as "AST Processor"
    
    Loader->>CGo: Process([]*ast.File)
    CGo->>CGo: Extract CGo comments
    CGo->>CGo: Parse #cgo directives
    CGo->>LibClang: Parse C code
    LibClang->>CGo: Return C declarations
    CGo->>AST: Generate Go bindings
    CGo->>AST: Modify AST
    CGo->>Loader: Return modified AST
```

Sources: [cgo/cgo.go:256-432](), [loader/loader.go:484-499]()

## Type Handling and Conversions

TinyGo's CGo implementation handles various C types and converts them to appropriate Go types:

| C Type | Go Representation | Notes |
|--------|-------------------|-------|
| Basic types (int, char, etc.) | Corresponding Go types | Maps to types like `_Cgo_int`, `_Cgo_char`, etc. |
| Struct | Go struct | Field names are preserved; reserved words are prefixed |
| Union | Go struct with accessors | Implemented as a struct with a single field and accessor methods |
| Enum | Integer constants | Each enum value becomes a named constant |
| Function | Go function | With `//export` comment to make it callable from C |
| Function pointer | Array of byte | Compatible with gc compiler approach |
| void* | unsafe.Pointer | Direct mapping |
| Bitfields | Accessor methods | Generated getters and setters for each bitfield |

Sources: [cgo/libclang.go:746-871](), [cgo/cgo.go:582-615](), [cgo/testdata/types.out.go:43-166]()

### C Structure and Type Handling

```mermaid
graph LR
    subgraph "C to Go Type Conversion"
        CBasicType["C Basic Type"] -->|"Maps to"| GoBasicType["Go Basic Type\n_Cgo_int, _Cgo_char, etc."]
        CStruct["C struct"] -->|"Maps to"| GoStruct["Go struct"]
        CUnion["C union"] -->|"Special handling"| GoUnionStruct["Go struct + accessor methods"]
        CEnum["C enum"] -->|"Maps to"| GoConstants["Go constants"]
        CFunction["C function"] -->|"Maps to"| GoFunction["Go function with //export"]
        CBitfield["C bitfield"] -->|"Special handling"| GoBitfieldAccessors["Go accessor methods"]
    end
```

Sources: [cgo/libclang.go:746-871](), [cgo/cgo.go:755-753]()

## Special Features

### Union Handling

TinyGo's CGo implementation provides special handling for C unions:

1. A union is represented as a Go struct with a single field (`$union`)
2. The size of this field matches the size of the largest union member
3. For each union member, an accessor method is generated
4. The accessor methods provide type-safe access to the union members

```go
// C union:
typedef union {
    int i;
    double d;
} MyUnion;

// Generated Go code:
type _Cgo_union_MyUnion struct{ $union uint64 }

func (union *_Cgo_union_MyUnion) unionfield_i() *_Cgo_int {
    return (*_Cgo_int)(unsafe.Pointer(&union.$union))
}

func (union *_Cgo_union_MyUnion) unionfield_d() *float64 {
    return (*float64)(unsafe.Pointer(&union.$union))
}
```

Sources: [cgo/cgo.go:582-626](), [cgo/testdata/types.out.go:73-95]()

### Bitfield Support

For C structs with bitfields, TinyGo generates accessor methods:

1. The bitfield is stored in a regular field (usually prefixed with `__bitfield_`)
2. Getter and setter methods are generated for each bitfield
3. These methods handle the bit manipulation to access/modify the specific bits

```go
// C struct with bitfields:
typedef struct {
    unsigned char a : 5;
    unsigned char b : 1;
    unsigned char c : 2;
} BitField;

// Generated Go code:
type _Cgo_struct_BitField struct {
    __bitfield_1 _Cgo_uchar
}

func (s *_Cgo_struct_BitField) bitfield_a() _Cgo_uchar { 
    return s.__bitfield_1 & 0x1f 
}

func (s *_Cgo_struct_BitField) set_bitfield_a(value _Cgo_uchar) {
    s.__bitfield_1 = s.__bitfield_1&^0x1f | value&0x1f<<0
}
```

Sources: [cgo/testdata/types.out.go:141-164](), [cgo/cgo.go:755-854]()

## Constant and Macro Support

TinyGo's CGo implementation handles C constants and macros:

1. **Simple Constants**: Direct translation to Go constants
2. **Macro Functions**: Handled as constant expressions with parameter substitution
3. **Complex Expressions**: Parsed into equivalent Go expressions

The constant parser supports:
- Basic arithmetic operations (+, -, *, /, %, &, |, ^, <<, >>)
- Parenthesized expressions
- Integer, float, and string literals
- Macro function calls with argument substitution

Sources: [cgo/const.go:57-134](), [cgo/const.go:135-161](), [cgo/testdata/const.out.go:56-63]()

## Pragma and Directive Support

TinyGo's CGo implementation handles various CGo directives:

| Directive | Purpose | Example |
|-----------|---------|---------|
| `#cgo CFLAGS` | C compiler flags | `#cgo CFLAGS: -I/usr/include` |
| `#cgo LDFLAGS` | Linker flags | `#cgo LDFLAGS: -lpthread` |
| `#cgo noescape` | Mark function as non-escaping | `#cgo noescape: myfunc` |
| `//export` | Export Go function to C | `//export myfunc` |
| `//go:extern` | Import C variable | `//go:extern c_var` |
| `//go:variadic` | Mark C function as variadic | `//go:variadic` |

Sources: [cgo/cgo.go:472-576](), [cgo/testdata/symbols.out.go:56-84]()

## CGo Runtime Functions

TinyGo provides runtime functions for interacting with C code:

```go
// Convert Go string to C string
func C.CString(string) *C.char

// Convert C string to Go string
func C.GoString(*C.char) string

// Convert C string with length to Go string
func C.GoStringN(*C.char, C.int) string

// Convert C data to Go bytes
func C.GoBytes(unsafe.Pointer, C.int) []byte

// Convert Go bytes to C data
func C.CBytes([]byte) unsafe.Pointer
```

Sources: [cgo/cgo.go:144-179](), [cgo/testdata/basic.out.go:8-40]()

## Implementation Details and Components

### Main Components

1. **CGo Package** (`cgo/cgo.go`): Core functionality for CGo processing
2. **libclang Integration** (`cgo/libclang.go`): Interface with libclang for C parsing
3. **Constant Parser** (`cgo/const.go`): Parse C constants and expressions
4. **Loader Integration** (`loader/loader.go`): Integration with TinyGo's package loader

```mermaid
classDiagram
    class cgoPackage {
        +packageName: string
        +cgoFiles: []*ast.File
        +definedGlobally: map[string]ast.Node
        +cflags: []string
        +ldflags: []string
        +Process()
        +parseCGoPreprocessorLines()
        +makeUnionField()
        +createUnionAccessor()
        +createBitfieldGetter()
    }
    
    class cgoFile {
        +file: *ast.File
        +names: map[string]clangCursor
        +defined: map[string]ast.Node
        +readNames()
        +createASTNode()
        +makeASTType()
        +getUnnamedDeclName()
    }
    
    cgoPackage --> cgoFile : contains
    
    class libclang {
        +storedRefs: refMap
        +clangCursor: C.GoCXCursor
        +getString()
        +tinygo_clang_globals_visitor()
        +makeDecayingASTType()
    }
    
    class constParser {
        +tokenizer: struct
        +parseConst()
        +parseConstExpr()
        +parseIdent()
        +parseBinaryExpr()
    }
    
    cgoFile --> libclang : uses
    cgoFile --> constParser : uses
```

Sources: [cgo/cgo.go:34-52](), [cgo/cgo.go:56-62](), [cgo/libclang.go:101-102]()

### libclang Integration

TinyGo uses libclang to parse C code:

1. C code is passed to libclang for parsing
2. Libclang parses the code into an AST
3. TinyGo visits the AST nodes to extract type information
4. This information is used to generate Go declarations

The integration includes special handling for:
- C structs and their fields
- C unions and their members
- C enums and enum values
- C functions and their parameters
- C types and typedefs
- C macros and constants

Sources: [cgo/libclang.go:113-209](), [cgo/libclang.go:539-579](), [cgo/libclang_stubs.c:1-91]()

## Limitations and Best Practices

### Limitations

1. **Completeness**: Some advanced C features may not be fully supported
2. **Variadic Functions**: Require special handling with `//go:variadic` comment
3. **Complex Macros**: Not all C preprocessor macros are supported
4. **CGo Cost**: As with standard Go, there's overhead in crossing the Go/C boundary

### Best Practices

1. **Keep C Code Simple**: Prefer simple C interfaces that map well to Go types
2. **Minimize Boundary Crossings**: Avoid frequent calls across the Go/C boundary
3. **Use Appropriate Types**: Match C types with appropriate Go types
4. **Avoid Complex Macros**: Prefer C functions over complex macros
5. **Be Careful with Memory**: Explicitly manage memory for C allocations

Sources: [cgo/testdata/errors.out.go:1-22](), [cgo/cgo.go:472-576]()

## Conclusion

TinyGo's CGo implementation provides a comprehensive way to interface with C code. By directly modifying the AST instead of using a preprocessing step, it preserves better debug information and integrates more seamlessly with the TinyGo compiler.

The implementation handles a wide range of C features, including structs, unions, enums, bitfields, and functions. It also provides special handling for platform-specific issues and C runtime functions.

For more information about the TinyGo compiler architecture, see [Compiler Architecture](#2).

---

# Page: Symbol Management

# Symbol Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/commands.go](builder/commands.go)
- [builder/error.go](builder/error.go)
- [builder/tools.go](builder/tools.go)
- [compiler/symbol.go](compiler/symbol.go)
- [compiler/testdata/errors.go](compiler/testdata/errors.go)
- [compiler/testdata/pragma.go](compiler/testdata/pragma.go)
- [compiler/testdata/pragma.ll](compiler/testdata/pragma.ll)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [testdata/errors/linker-flashoverflow.go](testdata/errors/linker-flashoverflow.go)
- [testdata/errors/linker-ramoverflow.go](testdata/errors/linker-ramoverflow.go)
- [testdata/errors/linker-undefined.go](testdata/errors/linker-undefined.go)
- [testdata/wasmexport-noscheduler.go](testdata/wasmexport-noscheduler.go)
- [testdata/wasmexport.go](testdata/wasmexport.go)
- [transform/testdata/allocs2.go](transform/testdata/allocs2.go)

</details>



Symbol management in TinyGo deals with how the compiler handles function and global variable symbols during compilation and linking. This includes processing special compiler directives (pragmas), determining appropriate link names, setting symbol attributes, and handling exports and imports across module boundaries. Understanding symbol management is crucial for interfacing with external code, controlling optimization behavior, and diagnosing linking errors.

For information about the broader compilation pipeline, see [Compilation Pipeline](#2.1).

## Overview

TinyGo's symbol management system is responsible for:

1. Processing Go pragmas that control symbol behavior (like `//go:export`, `//go:linkname`)
2. Managing function and global variable symbols for linking
3. Configuring memory alignment and code section placement
4. Handling WebAssembly imports and exports
5. Supporting special optimization attributes

```mermaid
flowchart TD
    subgraph "Symbol Management System"
        FunctionSymbols["Function Symbol Management"]
        GlobalSymbols["Global Variable Symbol Management"]
        PragmaProcessing["Pragma Processing"]
        LLVMAttributes["LLVM Attribute Management"]
        WebAssemblySupport["WebAssembly Support"]
    end

    SSA["SSA IR"] --> PragmaProcessing
    PragmaProcessing --> FunctionSymbols
    PragmaProcessing --> GlobalSymbols
    FunctionSymbols --> LLVMAttributes
    GlobalSymbols --> LLVMAttributes
    FunctionSymbols --> WebAssemblySupport
    LLVMAttributes --> LLVMIR["LLVM IR"]
    WebAssemblySupport --> LLVMIR
```

Sources: [compiler/symbol.go:1-742]()

## Function Symbol Management

TinyGo manages function symbols through the `functionInfo` struct, which stores metadata about each function, including its link name, export status, and optimization preferences. This information is collected from pragma directives and used during LLVM IR generation.

### Function Information Structure

The `functionInfo` struct contains fields that control various aspects of a function's behavior:

```mermaid
classDiagram
    class "functionInfo" {
        linkName: string
        wasmModule: string
        wasmName: string
        wasmExport: string
        section: string
        exported: bool
        interrupt: bool
        nobounds: bool
        noescape: bool
        variadic: bool
        inline: inlineType
    }
    
    class "inlineType" {
        inlineDefault
        inlineHint
        inlineNone
    }
    
    "functionInfo" -- "inlineType"
```

Sources: [compiler/symbol.go:21-39](), [compiler/symbol.go:41-58]()

### Function Symbol Resolution

When a function is needed during compilation, TinyGo resolves its symbol through the following process:

```mermaid
sequenceDiagram
    participant Compiler as "Compiler"
    participant GFI as "getFunctionInfo()"
    participant PP as "parsePragmas()"
    participant GF as "getFunction()"
    participant LLVM as "LLVM Module"

    Compiler->>GF: Request function symbol
    GF->>GFI: Get function info
    GFI->>PP: Parse function pragmas
    PP-->>GFI: Return pragma info
    GFI-->>GF: Return functionInfo
    GF->>LLVM: Create or get LLVM function
    GF->>LLVM: Set function attributes
    LLVM-->>GF: Return LLVM function
    GF-->>Compiler: Return function
```

Sources: [compiler/symbol.go:71-238](), [compiler/symbol.go:266-297]()

### Supported Function Pragmas

TinyGo supports several pragmas that affect function symbols:

| Pragma | Purpose | Example |
|--------|---------|---------|
| `//export` or `//go:export` | Exports a function with specified name | `//export my_func` |
| `//go:linkname` | Sets a function's link name | `//go:linkname localName remoteName` |
| `//go:section` | Places function in specific object file section | `//go:section .text.special` |
| `//go:inline` | Provides hint to inline the function | `//go:inline` |
| `//go:noinline` | Prevents function inlining | `//go:noinline` |
| `//go:interrupt` | Marks function as interrupt handler | `//go:interrupt` |
| `//go:nobounds` | Disables bounds checking in function | `//go:nobounds` |
| `//go:noescape` | Prevents pointer parameters from escaping | `//go:noescape` |
| `//go:wasmimport` | Imports a WebAssembly function | `//go:wasmimport module name` |
| `//go:wasmexport` | Exports a function to WebAssembly | `//go:wasmexport name` |

Sources: [compiler/symbol.go:299-441](), [compiler/testdata/pragma.go:20-117]()

## Global Variable Symbol Management

Global variables are managed similarly to functions, with their own information structure and pragma handling system.

### Global Information Structure

The `globalInfo` struct contains metadata about global variables:

```mermaid
classDiagram
    class "globalInfo" {
        linkName: string
        extern: bool
        align: int
        section: string
    }
```

Sources: [compiler/symbol.go:604-610]()

### Global Variable Resolution

Global variables are resolved through a process similar to functions:

```mermaid
sequenceDiagram
    participant Compiler as "Compiler"
    participant GGI as "getGlobalInfo()"
    participant PP as "parsePragmas()"
    participant GG as "getGlobal()"
    participant LLVM as "LLVM Module"

    Compiler->>GG: Request global variable
    GG->>GGI: Get global info
    GGI->>PP: Parse global pragmas
    PP-->>GGI: Return pragma info
    GGI-->>GG: Return globalInfo
    GG->>LLVM: Create or get LLVM global
    GG->>LLVM: Set alignment and other attributes
    LLVM-->>GG: Return LLVM global
    GG-->>Compiler: Return global
```

Sources: [compiler/symbol.go:639-680](), [compiler/symbol.go:683-694]()

### Supported Global Pragmas

TinyGo supports these pragmas for global variables:

| Pragma | Purpose | Example |
|--------|---------|---------|
| `//go:extern` | Marks global as external, optionally with name | `//go:extern ext_name` |
| `//go:align` | Sets memory alignment for global | `//go:align 16` |
| `//go:section` | Places global in specific object file section | `//go:section .data.special` |

Sources: [compiler/symbol.go:698-721](), [compiler/testdata/pragma.go:5-108]()

## LLVM Attribute Management

TinyGo sets various LLVM attributes on functions and their parameters based on the information gathered from pragmas and the function's characteristics.

### Function Attributes

Function attributes control optimization, code generation, and runtime behavior:

```mermaid
flowchart TD
    subgraph "Function Attributes"
        OptSize["optsize/minsize\nSize optimization level"]
        Target["target-cpu/target-features\nTarget specifications"]
        NoUnwind["nounwind\nNo exceptions"]
        UWTable["uwtable\nUnwind tables (x86_64)"]
        Special["Special attributes\n(noreturn, allockind, etc.)"]
    end

    FunctionInfo["functionInfo"] -->|Applied to| LLVM["LLVM Function"]
    OptSize -->|Set on| LLVM
    Target -->|Set on| LLVM
    NoUnwind -->|Set on| LLVM
    UWTable -->|Set on| LLVM
    Special -->|Set on| LLVM
```

Sources: [compiler/symbol.go:554-600]()

### Parameter Attributes

Parameter attributes provide information about how parameters are used:

- `nocapture`: Parameter is not captured or stored
- `readonly`: Parameter is only read, not written
- `dereferenceable_or_null`: Parameter points to a certain number of valid bytes
- `writeonly`: Parameter is only written, not read

These attributes help the optimizer make better decisions about code generation.

Sources: [compiler/symbol.go:130-146](), [compiler/symbol.go:177-197]()

## WebAssembly Support

TinyGo has special symbol management features for WebAssembly targets, enabling imports from and exports to the JavaScript environment.

### WebAssembly Import/Export

```mermaid
flowchart LR
    subgraph "Go Code"
        GoFunction["Go Function"]
    end
    
    subgraph "WebAssembly Module"
        WasmImport["Imported Function\nwasm-import-module\nwasm-import-name"]
        WasmExport["Exported Function\nwasm-export-name"]
    end
    
    subgraph "External Environment"
        JSFunction["JavaScript Function"]
    end
    
    GoFunction -->|"//go:wasmexport"| WasmExport
    WasmImport -->|"//go:wasmimport"| GoFunction
    JSFunction --- WasmImport
    WasmExport --- JSFunction
```

Sources: [compiler/symbol.go:216-224](), [compiler/symbol.go:352-392]()

### Type Validation for WebAssembly

Not all Go types can be directly used in WebAssembly imports/exports. TinyGo validates types used in WebAssembly interfaces:

| Supported Types | Notes |
|-----------------|-------|
| Basic types (bool, int32, int64, etc.) | Direct mapping to WebAssembly types |
| Pointers | For data exchange with JavaScript |
| Structs with `structs.HostLayout` | For structured data exchange |
| Unsafe pointers | For raw memory access |

Types like channels, slices, maps, and most structs are not directly supported in WebAssembly interfaces.

Sources: [compiler/symbol.go:443-469](), [compiler/symbol.go:478-528](), [compiler/testdata/errors.go:27-107]()

## Linking and Error Handling

TinyGo's symbol management system plays a crucial role in the linking process, helping resolve symbols and providing meaningful error messages.

### Common Linking Errors

```mermaid
flowchart TD
    subgraph "Symbol-Related Linking Errors"
        Undefined["Undefined Symbol\nMissing implementation"]
        FlashOverflow["Flash Overflow\nProgram too large"]
        RAMOverflow["RAM Overflow\nToo much static data"]
    end
    
    Undefined -->|"Reports"| SourceLocation["Source Location\nWhere symbol is used"]
    FlashOverflow -->|"Reports"| SizeInfo["Size Information\nHow many bytes over"]
    RAMOverflow -->|"Reports"| SizeInfo
```

Sources: [builder/tools.go:85-181](), [testdata/errors/linker-undefined.go:1-12](), [testdata/errors/linker-flashoverflow.go:1-22](), [testdata/errors/linker-ramoverflow.go:1-9]()

### Error Handling and Reporting

TinyGo translates low-level linker errors into more user-friendly messages:

1. Undefined symbols are reported with their source location
2. Flash overflow errors include guidance on optimization
3. RAM overflow errors specify by how many bytes the limit was exceeded

This helps developers quickly identify and fix symbol-related issues.

Sources: [builder/tools.go:85-181](), [builder/error.go:1-41]()

## Best Practices for Symbol Management

When working with TinyGo, consider these symbol management best practices:

1. **Use appropriate pragmas** to control function and global behavior
2. **Verify WebAssembly type compatibility** when using `//go:wasmimport` or `//go:wasmexport`
3. **Consider alignment requirements** for optimal performance on your target platform
4. **Place critical code in specific sections** using `//go:section` when needed for embedded targets
5. **Use `//go:noinline` sparingly** as it can significantly impact code size and performance
6. **Only use unsafe pragmas** (`//go:nobounds`, etc.) in packages that import "unsafe" and understand the risks

Following these practices will help ensure smooth compilation and linking of your TinyGo programs.

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/asserts.go](compiler/asserts.go)
- [compiler/map.go](compiler/map.go)
- [src/internal/gclayout/gclayout.go](src/internal/gclayout/gclayout.go)
- [src/internal/task/task.go](src/internal/task/task.go)
- [src/internal/task/task_asyncify.go](src/internal/task/task_asyncify.go)
- [src/internal/task/task_stack.go](src/internal/task/task_stack.go)
- [src/runtime/hashmap.go](src/runtime/hashmap.go)
- [src/runtime/panic.go](src/runtime/panic.go)
- [src/runtime/runtime.go](src/runtime/runtime.go)
- [src/runtime/runtime_arm7tdmi.go](src/runtime/runtime_arm7tdmi.go)
- [src/runtime/runtime_atsamd21.go](src/runtime/runtime_atsamd21.go)
- [src/runtime/runtime_atsamd51.go](src/runtime/runtime_atsamd51.go)
- [src/runtime/runtime_cortexm.go](src/runtime/runtime_cortexm.go)
- [src/runtime/runtime_cortexm_qemu.go](src/runtime/runtime_cortexm_qemu.go)
- [src/runtime/runtime_fe310.go](src/runtime/runtime_fe310.go)
- [src/runtime/runtime_fe310_baremetal.go](src/runtime/runtime_fe310_baremetal.go)
- [src/runtime/runtime_fe310_qemu.go](src/runtime/runtime_fe310_qemu.go)
- [src/runtime/runtime_nrf.go](src/runtime/runtime_nrf.go)
- [src/runtime/runtime_stm32.go](src/runtime/runtime_stm32.go)
- [src/runtime/runtime_unix.go](src/runtime/runtime_unix.go)
- [src/runtime/scheduler.go](src/runtime/scheduler.go)
- [src/runtime/scheduler_cooperative.go](src/runtime/scheduler_cooperative.go)
- [src/runtime/scheduler_none.go](src/runtime/scheduler_none.go)
- [src/runtime/slice.go](src/runtime/slice.go)
- [src/runtime/time.go](src/runtime/time.go)
- [testdata/map.go](testdata/map.go)
- [testdata/map.txt](testdata/map.txt)
- [testdata/slice.go](testdata/slice.go)
- [testdata/slice.txt](testdata/slice.txt)

</details>



The TinyGo Runtime System provides the core runtime functionality needed to execute Go programs on constrained environments. It manages memory, handles errors, schedules goroutines, and interacts with platform-specific hardware. Unlike the standard Go runtime, TinyGo's runtime is optimized for small memory footprints and efficient operation on embedded systems and WebAssembly targets. For more information about memory management and garbage collection specifically, see [Memory Management and Garbage Collection](#3.1).

## Runtime System Architecture

```mermaid
graph TD
    subgraph "TinyGo Runtime System"
        Runtime["Core Runtime"]
        Memory["Memory Management"]
        ErrorHandling["Error Handling"]
        Scheduler["Scheduler"]
        PlatformRT["Platform-specific Runtime"]
        
        Runtime --- Memory
        Runtime --- ErrorHandling
        Runtime --- Scheduler
        Runtime --- PlatformRT
        
        Memory --> HashMap["HashMap Implementation"]
        Memory --> MemOps["Memory Operations"]
        
        ErrorHandling --> Panic["Panic Mechanism"]
        ErrorHandling --> Defer["Defer/Recover"]
        
        Scheduler --> TaskMgmt["Task Management"]
        Scheduler --> Goroutines["Goroutine Implementation"]
        
        PlatformRT --> TimeManagement["Time Management"]
        PlatformRT --> HardwareInit["Hardware Initialization"]
    end
    
    Runtime -.-> Hardware["Hardware"]
    PlatformRT -.-> Hardware
```

Sources: [src/runtime/runtime.go](), [src/runtime/panic.go](), [src/runtime/scheduler.go](), [src/runtime/hashmap.go]()

## Core Runtime Functions

The core TinyGo runtime implements essential low-level functionality needed by all Go programs, regardless of target platform:

```mermaid
graph LR
    subgraph "Core Runtime Functions"
        direction LR
        MemCpy["memcpy()"]
        MemMove["memmove()"]
        MemZero["memzero()"]
        MemEqual["memequal()"]
        SystemInfo["GOMAXPROCS/GOROOT"]
        Time["Time Functions"]
    end
```

### Memory Operations

The runtime provides fundamental memory operations required for Go programs:

- **memcpy**: Copies memory from src to dst (non-overlapping regions)
- **memmove**: Moves memory from src to dst (handles overlapping regions)
- **memzero**: Sets memory to zero
- **memequal**: Compares memory regions for equality

These operations serve as the building blocks for higher-level memory management functions used throughout the compiler.

Sources: [src/runtime/runtime.go:29-64]()

### System Information

The runtime provides basic system information functions:

- `GOMAXPROCS`: Returns the maximum number of processors (always 1 in TinyGo)
- `GOROOT`: Returns the Go root directory
- `nanotime`: Returns the current time in nanoseconds

Sources: [src/runtime/runtime.go:18-26](), [src/runtime/runtime.go:67-69]()

## Memory Management

### Hash Map Implementation

TinyGo implements its own hash map type to support Go's `map` type. The implementation is optimized for small memory footprints and efficiency.

```mermaid
classDiagram
    class hashmap {
        +unsafe.Pointer buckets
        +uintptr seed
        +uintptr count
        +uintptr keySize
        +uintptr valueSize
        +uint8 bucketBits
        +func keyEqual
        +func keyHash
    }
    
    class hashmapBucket {
        +[8]uint8 tophash
        +*hashmapBucket next
        +// followed by keys and values
    }
    
    class hashmapIterator {
        +unsafe.Pointer buckets
        +uintptr numBuckets
        +uintptr bucketNumber
        +uintptr startBucket
        +*hashmapBucket bucket
        +uint8 bucketIndex
        +uint8 startIndex
        +bool wrapped
    }
    
    hashmap --> hashmapBucket : contains
    hashmap --> hashmapIterator : iterates
```

The hash map supports different key types with specialized implementations:

1. **Binary keys**: For simple comparable types (integers, pointers)
2. **String keys**: Optimized for string keys (common case)
3. **Interface keys**: For complex or non-comparable types

Key operations include:
- **Set**: Add or update a key-value pair
- **Get**: Retrieve a value by key
- **Delete**: Remove a key-value pair
- **Next**: Iterate over map entries

Sources: [src/runtime/hashmap.go:15-653](), [compiler/map.go:12-337]()

## Error Handling System

TinyGo's error handling system implements Go's panic, defer, and recover mechanisms with optimizations for constrained environments.

```mermaid
sequenceDiagram
    participant App as "Go Code"
    participant Panic as "Panic System"
    participant DeferFrame as "Defer Frame"
    participant Runtime as "Runtime System"
    
    Note over App: Error occurs
    App->>Panic: panic(value)
    
    alt supports recover
        Panic->>DeferFrame: Check for defer frame
        alt defer frame exists
            Panic->>DeferFrame: Store panic value
            Panic->>DeferFrame: Set Panicking=true
            Panic->>DeferFrame: Jump to defer frame
            DeferFrame->>App: Execute deferred functions
            
            opt recover called
                App->>DeferFrame: _recover()
                DeferFrame->>App: Return panic value
                DeferFrame->>App: Resume normal execution
            end
        else no defer frame
            Panic->>Runtime: Print panic message
            Runtime->>Runtime: abort()
        end
    else no recover support
        Panic->>Runtime: Print panic message
        Runtime->>Runtime: abort()
    end
```

### Panic Mechanism

The panic system (`_panic`) handles runtime errors and explicit panics:

1. When a panic occurs, it checks if recover is supported and not in an interrupt
2. If a defer frame exists, it stores the panic value and jumps to the defer frame
3. Otherwise, it prints the panic message and aborts

Different panic strategies are supported based on compilation flags:
- **Print**: Default strategy that prints the error and aborts
- **Trap**: Generates a trap instruction for debugging

Sources: [src/runtime/panic.go:53-82](), [src/runtime/panic.go:179-228]()

### Defer and Recover

The defer/recover system uses a linked list of defer frames:

- **Defer frames**: Stack-allocated structures containing information about deferred calls
- **setupDeferFrame**: Called at the start of functions with defers
- **destroyDeferFrame**: Called before returning from functions with defers
- **_recover**: Implements the recover() builtin to catch panics

Sources: [src/runtime/panic.go:36-176]()

## Scheduler System

TinyGo supports different scheduler implementations based on target requirements:

```mermaid
graph TD
    subgraph "Scheduler System"
        SchConfig["Scheduler Configuration"]
        SchConfig -->|"-scheduler=none"| NoScheduler["No Scheduler"]
        SchConfig -->|"-scheduler=tasks"| TaskScheduler["Cooperative Task Scheduler"]
        SchConfig -->|"-scheduler=asyncify"| AsyncifyScheduler["Asyncify Scheduler"]
        
        TaskScheduler --> RunQueue["Run Queue"]
        TaskScheduler --> SleepQueue["Sleep Queue"]
        TaskScheduler --> TimerQueue["Timer Queue"]
        
        AsyncifyScheduler --> AsyncifyStack["Asyncify Stack Management"]
    end
```

### No Scheduler

The simplest configuration is no scheduler (`scheduler.none`), which runs the program directly without goroutine support:

- Calls `initAll()` and `main()` directly
- No concurrency support
- Minimal runtime overhead

Sources: [src/runtime/scheduler_none.go:12-22]()

### Cooperative Scheduler

For targets supporting lightweight concurrency, TinyGo provides a cooperative round-robin scheduler:

- **Task management**: Goroutines are represented as tasks
- **Run queue**: Tasks ready to execute
- **Sleep queue**: Tasks waiting for a specific time
- **Timer queue**: Timers waiting to execute

Tasks can:
- Be scheduled for execution
- Sleep for a duration
- Yield to other tasks
- Block on operations

Sources: [src/runtime/scheduler_cooperative.go:8-257](), [src/internal/task/task.go:7-58](), [src/internal/task/task_stack.go:12-116]()

## Platform-specific Runtime

TinyGo's runtime system includes platform-specific implementations for different hardware targets:

```mermaid
graph LR
    subgraph "Platform-specific Runtime"
        direction LR
        Time["Time Management"]
        Init["Platform Initialization"]
        IO["I/O Handling"]
    end
    
    subgraph "Platforms"
        Unix["Unix/Linux"]
        CortexM["Cortex-M"]
        NRF["Nordic nRF"]
        ATSAMD["ATSAMD21/51"]
        RISCV["RISC-V/FE310"]
    end
    
    Time --> Unix
    Time --> CortexM
    Time --> NRF
    Time --> ATSAMD
    Time --> RISCV
    
    Init --> Unix
    Init --> CortexM
    Init --> NRF
    Init --> ATSAMD
    Init --> RISCV
    
    IO --> Unix
    IO --> CortexM
    IO --> NRF
    IO --> ATSAMD
    IO --> RISCV
```

### Time Management

Each platform implements time-related functions with platform-appropriate mechanisms:

| Function | Purpose |
|----------|---------|
| `ticks()` | Returns monotonically increasing time value |
| `sleepTicks(d)` | Sleeps for the specified duration |
| `ticksToNanoseconds()` | Converts platform ticks to nanoseconds |
| `nanosecondsToTicks()` | Converts nanoseconds to platform ticks |

Sources: [src/runtime/runtime_nrf.go:69-130](), [src/runtime/runtime_atsamd51.go:251-266](), [src/runtime/runtime_unix.go:220-271](), [src/runtime/runtime_fe310.go:125-145]()

### Platform Initialization

Each platform implements initialization code that runs before the Go program:

- **Clock configuration**: Sets up system clocks
- **Memory setup**: Initializes .data and .bss sections
- **Peripheral initialization**: Configures hardware peripherals
- **Timer setup**: Initializes timing functionality

Sources: [src/runtime/runtime_nrf.go:20-47](), [src/runtime/runtime_atsamd51.go:16-38](), [src/runtime/runtime_fe310.go:19-47](), [src/runtime/runtime_cortexm.go:24-40]()

### I/O Functions

Basic I/O operations are platform-specific:

- **putchar**: Outputs a single byte (typically to UART)
- **getchar**: Reads a single byte (typically from UART)
- **buffered**: Returns the number of bytes available to read

Sources: [src/runtime/runtime_nrf.go:64-78](), [src/runtime/runtime_atsamd51.go:36-51](), [src/runtime/runtime_fe310.go:107-121]()

## Integration with TinyGo Components

The Runtime System integrates with other core components of TinyGo:

```mermaid
graph TD
    subgraph "TinyGo Architecture"
        Compiler["Compiler Pipeline"]
        Runtime["Runtime System"]
        GC["Garbage Collection"]
        HAL["Hardware Abstraction Layer"]
        BuildSystem["Build System"]
        
        Compiler --> Runtime
        Runtime --> GC
        Runtime --> HAL
        BuildSystem --> Runtime
        
        Runtime --> MapSupport["Map Support"]
        Runtime --> ErrorHandling["Error Handling"]
        Runtime --> TaskSystem["Task/Goroutine System"]
        Runtime --> TimeManagement["Time Management"]
    end
```

The runtime system provides the foundation for TinyGo programs by managing:

1. **Memory**: Allocation, deallocation, map operations
2. **Errors**: Panic, defer, recover mechanisms
3. **Concurrency**: Goroutine scheduling and synchronization
4. **Time**: Sleep, timing, and delays
5. **Platform interface**: Hardware interactions

Sources: Architecture Overview Diagrams

## Summary

The TinyGo Runtime System is a lightweight, efficient implementation of the Go runtime designed for constrained environments. It provides the essential functionality needed by Go programs while maintaining a small memory footprint and efficient execution. The runtime adapts to different platforms and scheduler configurations, enabling TinyGo to target a wide range of embedded systems, WebAssembly, and other environments where code size and resource usage are critical.

Sources: [src/runtime/runtime.go](), [src/runtime/panic.go](), [src/runtime/scheduler.go](), [src/runtime/hashmap.go](), [src/runtime/runtime_unix.go]()

---

# Page: Memory Management and Garbage Collection

# Memory Management and Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/sizes_test.go](builder/sizes_test.go)
- [compiler/map.go](compiler/map.go)
- [src/examples/memstats/memstats.go](src/examples/memstats/memstats.go)
- [src/runtime/gc_blocks.go](src/runtime/gc_blocks.go)
- [src/runtime/gc_conservative.go](src/runtime/gc_conservative.go)
- [src/runtime/gc_custom.go](src/runtime/gc_custom.go)
- [src/runtime/gc_globals.go](src/runtime/gc_globals.go)
- [src/runtime/gc_leaking.go](src/runtime/gc_leaking.go)
- [src/runtime/gc_none.go](src/runtime/gc_none.go)
- [src/runtime/hashmap.go](src/runtime/hashmap.go)
- [src/runtime/mstats.go](src/runtime/mstats.go)
- [src/runtime/os_windows.go](src/runtime/os_windows.go)
- [testdata/map.go](testdata/map.go)
- [testdata/map.txt](testdata/map.txt)

</details>



This document explains TinyGo's memory management system and garbage collection strategies. It covers how memory is allocated, managed, and reclaimed in TinyGo applications, which is particularly important given TinyGo's focus on resource-constrained environments.

## Overview

TinyGo's memory management system is designed for embedded systems, WebAssembly, and other constrained environments where code size and memory usage are critical considerations. The system provides multiple garbage collection strategies with different trade-offs between memory efficiency, determinism, and code size.

## Heap Structure and Organization

TinyGo's main memory allocator uses a block-based heap organization, where memory is divided into fixed-size blocks and managed through metadata.

```mermaid
graph TB
    subgraph "Heap Memory Layout"
        direction TB
        heapStart["heapStart"]
        heapMemory["Heap Memory\n(Allocated Objects)"]
        metadataStart["metadataStart"]
        metadata["Metadata\n(Block State Information)"]
        heapEnd["heapEnd"]
        
        heapStart --> heapMemory
        heapMemory --> metadataStart
        metadataStart --> metadata
        metadata --> heapEnd
    end
    
    subgraph "Block States"
        direction LR
        free["Free (00)"]
        head["Head (01)"]
        tail["Tail (10)"]
        mark["Mark (11)"]
    end
    
    subgraph "Object Layout"
        obj1["Object 1"]
        obj2["Object 2"]
        obj3["Object 3"]
        
        obj1 --> |"consists of"| headBlock["Head Block"]
        obj1 --> |"followed by"| tailBlocks1["Tail Blocks"]
        obj2 --> |"consists of"| headBlock2["Head Block"]
        obj3 --> |"consists of"| headBlock3["Head Block"]
        obj3 --> |"followed by"| tailBlocks3["Tail Blocks"]
    end
```

Key components:
- **Blocks**: Fixed-size units of memory (typically 4 pointers in size)
- **Block States**:
  - **Free (00)**: Available for allocation
  - **Head (01)**: First block of an allocated object
  - **Tail (10)**: Continuation blocks of an allocated object
  - **Mark (11)**: Marked during garbage collection

Sources: [src/runtime/gc_blocks.go:9-21](), [src/runtime/gc_blocks.go:44-50](), [src/runtime/gc_blocks.go:70-78]()

## Garbage Collection Strategies

TinyGo offers multiple garbage collection strategies that can be selected based on application requirements:

```mermaid
flowchart LR
    GC["Garbage Collection\nStrategies"]
    
    Conservative["Conservative GC\n(gc.conservative)"]
    Precise["Precise GC\n(gc.precise)"]
    Leaking["Leaking GC\n(gc.leaking)"]
    None["No GC\n(gc.none)"]
    Custom["Custom GC\n(gc.custom)"]
    
    GC --> Conservative
    GC --> Precise
    GC --> Leaking
    GC --> None
    GC --> Custom
    
    Conservative --> |"identifies"| PotentialPointers["Any value that looks\nlike a pointer"]
    Precise --> |"identifies"| ExactPointers["Only actual pointers\nbased on type info"]
    Leaking --> |"strategy"| AllocOnly["Only allocates,\nnever frees memory"]
    None --> |"strategy"| NoAlloc["No dynamic allocation,\ncompile-time error"]
    Custom --> |"allows"| ExternalGC["External GC\nimplementation"]
```

### Conservative Garbage Collection

The conservative GC treats any value that could potentially be a pointer as a pointer to a heap object. This is simple but may retain objects longer than necessary.

```go
// From gc_conservative.go
func (scanner gcObjectScanner) nextIsPointer(ptr, parent, addrOfWord uintptr) bool {
    return isOnHeap(ptr)
}
```

Sources: [src/runtime/gc_conservative.go:1-29]()

### Leaking Garbage Collector

The leaking GC is the simplest possible allocator - it only allocates memory and never frees it. This can be useful in systems with extreme memory constraints or for short-lived applications.

```go
// From gc_leaking.go
func alloc(size uintptr, layout unsafe.Pointer) unsafe.Pointer {
    // Allocate memory but never free it
    // ...
}

func free(ptr unsafe.Pointer) {
    // Memory is never freed
}
```

Sources: [src/runtime/gc_leaking.go:1-119]()

### No Garbage Collection

The "none" GC strategy provides no memory allocation at all. This can be useful to detect where memory is being allocated or for extremely constrained systems.

Sources: [src/runtime/gc_none.go:1-42]()

### Custom Garbage Collection

The custom GC interface allows integrating external garbage collectors with TinyGo by implementing specific functions.

Sources: [src/runtime/gc_custom.go:1-66]()

## Mark-Sweep Garbage Collection Process

TinyGo's block-based GC uses a classic mark-sweep algorithm:

```mermaid
sequenceDiagram
    participant Heap as "Heap"
    participant GC as "Garbage Collector"
    participant Roots as "Root Scanner"
    
    Note over GC: GC Triggered
    GC->>Roots: Mark Stack & Globals
    Roots->>Heap: Find All Reachable Blocks
    
    loop Mark Phase
        Heap->>Heap: Set Head Blocks to "Mark" State
        Heap->>Heap: Traverse Child Pointers
    end
    
    Note over GC: Mark Phase Complete
    
    loop Sweep Phase
        Heap->>Heap: Find Unmarked Objects
        Heap->>Heap: Free Unmarked Blocks
        Heap->>Heap: Reset Marked to Head
    end
    
    Note over GC: Sweep Phase Complete
```

The garbage collection process consists of two main phases:

1. **Mark Phase**:
   - Start with roots (stack, globals)
   - Mark blocks containing reachable objects
   - Recursively mark all referenced objects

2. **Sweep Phase**:
   - Iterate through all blocks
   - Free unmarked blocks
   - Convert marked blocks back to "head" state

Sources: [src/runtime/gc_blocks.go:449-504](), [src/runtime/gc_blocks.go:526-535](), [src/runtime/gc_blocks.go:665-696]()

## Memory Allocation Process

The memory allocation process in TinyGo:

```mermaid
flowchart TD
    Start["alloc() Called"] --> ZeroSize{"Size == 0?"}
    ZeroSize -->|"Yes"| ReturnZero["Return zeroSizedAlloc"]
    ZeroSize -->|"No"| CalculateBlocks["Calculate Needed Blocks"]
    
    CalculateBlocks --> FindFree["Find Free Block Sequence"]
    FindFree --> FoundSpace{"Found Space?"}
    
    FoundSpace -->|"No"| RunGC["Run Garbage Collection"]
    RunGC --> CheckAgain{"Found Space\nAfter GC?"}
    
    CheckAgain -->|"No"| TryGrow["Try to Grow Heap"]
    TryGrow --> GrowSuccess{"Growth\nSuccessful?"}
    GrowSuccess -->|"No"| OutOfMemory["Panic: Out of Memory"]
    GrowSuccess -->|"Yes"| FindFree
    
    CheckAgain -->|"Yes"| FoundSpace
    FoundSpace -->|"Yes"| MarkBlocks["Mark Blocks as Allocated"]
    
    MarkBlocks --> ZeroMemory["Zero Memory"]
    ZeroMemory --> ReturnPointer["Return Pointer"]
```

Sources: [src/runtime/gc_blocks.go:307-417]()

## Hashmap Implementation

TinyGo's hashmap implementation (used for Go's `map` type) uses specialized memory management for different key types:

```mermaid
classDiagram
    class hashmap {
        buckets: unsafe.Pointer
        seed: uintptr
        count: uintptr
        keySize: uintptr
        valueSize: uintptr
        bucketBits: uint8
        keyEqual: function
        keyHash: function
    }
    
    class hashmapBucket {
        tophash[8]: uint8
        next: *hashmapBucket
        // followed by keys and values
    }
    
    hashmap --> hashmapBucket: contains
    
    class KeyTypes {
        <<enumeration>>
        Binary
        String
        Interface
    }
    
    hashmap --> KeyTypes: specialized handling
```

The hashmap implementation uses:
- Buckets as containers for key/value pairs
- Special handling for different key types:
  - Binary keys (direct comparison)
  - String keys (string comparison)
  - Interface keys (more complex comparison)
- Memory is allocated in blocks with room for 8 key/value pairs per bucket

Sources: [src/runtime/hashmap.go:14-35](), [compiler/map.go:17-84]()

## Memory Statistics

TinyGo provides memory statistics through the `runtime.MemStats` structure to help developers understand memory usage and behavior:

```go
type MemStats struct {
    // General statistics
    Alloc      uint64  // Bytes allocated and not yet freed
    Sys        uint64  // Total memory obtained from OS
    
    // Heap statistics
    HeapAlloc   uint64  // Bytes allocated on the heap
    HeapSys     uint64  // Total heap memory from OS
    HeapIdle    uint64  // Bytes in idle (unused) blocks
    HeapInuse   uint64  // Bytes in in-use blocks
    HeapReleased uint64 // Bytes returned to the OS
    
    // Allocation counts
    TotalAlloc uint64  // Cumulative bytes allocated
    Mallocs    uint64  // Cumulative count of allocations
    Frees      uint64  // Cumulative count of deallocations
    
    // GC statistics
    GCSys      uint64  // Memory used for GC metadata
}
```

Statistics can be accessed using the `runtime.ReadMemStats()` function:

```go
var ms runtime.MemStats
runtime.ReadMemStats(&ms)
println("Heap in use:", ms.HeapInuse)
```

Sources: [src/runtime/mstats.go:1-78](), [src/examples/memstats/memstats.go:9-20]()

## Garbage Collection Implementation Details

### Block Management

The block-based GC implementation uses a set of states for each memory block:

| Block State | Binary Value | Description |
|-------------|--------------|-------------|
| Free        | 00           | Available for allocation |
| Head        | 01           | First block of an allocated object |
| Tail        | 10           | Continuation blocks of an allocated object |
| Mark        | 11           | Marked during garbage collection |

The metadata is stored at the end of the heap, with 2 bits per block to track its state.

Sources: [src/runtime/gc_blocks.go:70-85]()

### Mark Phase Implementation

The mark phase uses a non-recursive algorithm to avoid stack overflow:

1. Start with root objects (stack, globals)
2. Use a mark stack to track objects to scan
3. For each object, scan all contained pointers
4. When the stack is full, set a flag to rescan all marked objects
5. Continue until no new objects are marked

Sources: [src/runtime/gc_blocks.go:548-641]()

### Sweep Phase Implementation

The sweep phase iterates through all blocks and:

1. Frees unmarked head blocks and their following tail blocks
2. Converts marked blocks back to head state
3. Counts freed blocks and bytes

Sources: [src/runtime/gc_blocks.go:665-696]()

## Selecting a Garbage Collection Strategy

The appropriate GC strategy depends on application requirements:

| GC Strategy   | Build Tag      | Best For                                       | Trade-offs                          |
|---------------|----------------|------------------------------------------------|------------------------------------|
| Conservative  | gc.conservative | General-purpose use, maximum compatibility     | May retain unnecessary objects      |
| Precise       | gc.precise     | Efficient memory use, predictable behavior     | Larger code size for type metadata  |
| Leaking       | gc.leaking     | Very constrained systems or short-lived apps   | Memory grows continuously           |
| No GC         | gc.none        | Static allocation only, strict memory control  | No dynamic allocation possible      |
| Custom        | gc.custom      | Special requirements or external GC integration| Implementation complexity           |

To select a GC strategy, use the appropriate build tag when compiling with TinyGo:

```
tinygo build -tags=gc.leaking -o program.wasm main.go
```

## Optimizing Memory Usage

To minimize memory usage in TinyGo applications:

1. **Avoid unnecessary allocations**: Reuse buffers where possible
2. **Use appropriate data structures**: Choose data structures that minimize heap allocations
3. **Consider pre-allocation**: Use `make()` with capacity hints for slices and maps
4. **Monitor memory usage**: Use `runtime.ReadMemStats()` to track memory behavior
5. **Select the appropriate GC**: Choose a GC strategy that matches your application's needs

## Conclusion

TinyGo's memory management system is designed for flexibility across a wide range of environments, from microcontrollers to WebAssembly. By understanding the available garbage collection strategies and memory management techniques, developers can create efficient applications that make optimal use of limited resources.

---

# Page: Error Handling and Panics

# Error Handling and Panics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/asserts.go](compiler/asserts.go)
- [compiler/calls.go](compiler/calls.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/defer.go](compiler/defer.go)
- [compiler/func.go](compiler/func.go)
- [compiler/gc.go](compiler/gc.go)
- [compiler/interface.go](compiler/interface.go)
- [src/internal/gclayout/gclayout.go](src/internal/gclayout/gclayout.go)
- [src/internal/task/task.go](src/internal/task/task.go)
- [src/internal/task/task_asyncify.go](src/internal/task/task_asyncify.go)
- [src/internal/task/task_stack.go](src/internal/task/task_stack.go)
- [src/runtime/panic.go](src/runtime/panic.go)
- [src/runtime/scheduler.go](src/runtime/scheduler.go)
- [src/runtime/scheduler_cooperative.go](src/runtime/scheduler_cooperative.go)
- [src/runtime/scheduler_none.go](src/runtime/scheduler_none.go)
- [src/runtime/slice.go](src/runtime/slice.go)
- [src/runtime/time.go](src/runtime/time.go)
- [testdata/calls.go](testdata/calls.go)
- [testdata/calls.txt](testdata/calls.txt)
- [testdata/interface.go](testdata/interface.go)
- [testdata/interface.txt](testdata/interface.txt)
- [testdata/slice.go](testdata/slice.go)
- [testdata/slice.txt](testdata/slice.txt)

</details>



This page documents TinyGo's implementation of Go's error handling, panic, and recovery mechanisms. It covers how panics are triggered, propagated, and recovered, focusing on the internal implementation details and platform-specific considerations.

## Overview of Error Handling in TinyGo

TinyGo implements Go's standard error handling mechanisms with adaptations for embedded and resource-constrained environments. Like standard Go, TinyGo supports:

1. Traditional error return values
2. The `panic`/`recover` mechanism for exceptional conditions
3. Deferred function execution for cleanup

However, TinyGo's implementation includes optimizations and limitations specific to microcontrollers and other constrained environments.

```mermaid
graph TD
    subgraph "Error Handling Architecture"
        ErrorHandling["Application Code"] --> ReturnErrors["Return Error Values"]
        ErrorHandling --> PanicMechanism["panic() Mechanism"]
        PanicMechanism --> DeferMechanism["defer Mechanism"]
        DeferMechanism --> RecoverMechanism["recover() Mechanism"]
        
        PanicMechanism --> RuntimePanics["Runtime-Generated Panics"]
        PanicMechanism --> UserPanics["User-Defined Panics"]
        
        RuntimePanics --> BoundsCheck["Bounds Checking"]
        RuntimePanics --> NilChecks["Nil Pointer Checks"]
        RuntimePanics --> DivideByZero["Divide by Zero"]
        
        RecoverMechanism --> ContinueExecution["Continue Execution"]
        PanicMechanism -->|"No recovery"| Abort["Abort Program"]
    end
```

Sources: [src/runtime/panic.go:53-82](), [compiler/defer.go:97-229]()

## Panic Mechanism

### Panic Strategies

TinyGo supports different panic strategies that can be selected at compile time using the `-panic` flag:

```mermaid
flowchart TD
    PanicCall["panic() called"] --> CheckStrategy["Check Panic Strategy"]
    CheckStrategy -->|"PanicStrategyTrap"| Trap["trap()/abort()"]
    CheckStrategy -->|"Other strategies"| CheckRecover["Check if recover is supported"]
    CheckRecover -->|"No support/in interrupt"| PrintMsg["Print message + abort()"]
    CheckRecover -->|"Support available"| DeferFrame["Get current defer frame"]
    DeferFrame -->|"Frame exists"| SetPanic["Set panic state + value"]
    DeferFrame -->|"No frame"| PrintMsg
    SetPanic --> Longjmp["longjmp to defer frame"]
    Longjmp --> RunDefers["Run deferred functions"]
    RunDefers --> CheckPanic["Check if still panicking"]
    CheckPanic -->|"Yes"| Repanic["Re-raise panic"]
    CheckPanic -->|"No"| Continue["Continue execution"]
```

The core implementation is found in the `_panic` and `panicOrGoexit` functions:

Sources: [src/runtime/panic.go:53-82](), [compiler/compiler.go:61-62]()

### Panic States

TinyGo uses a `panicState` enum to track different states during panic propagation:

```go
type panicState uint8

const (
    panicFalse panicState = iota  // Not panicking
    panicTrue                    // Panicking
    panicGoexit                   // In Goexit
)
```

The panic state is stored in the defer frame and checked at various points during execution.

Sources: [src/runtime/panic.go:45-51]()

### Runtime-Generated Panics

TinyGo automatically generates panics for various runtime conditions:

| Panic Function | Cause | Message |
|----------------|-------|---------|
| `nilPanic` | Nil pointer dereference | "nil pointer dereference" |
| `lookupPanic` | Array/slice index out of bounds | "index out of range" |
| `slicePanic` | Slice operation out of bounds | "slice out of range" |
| `divideByZeroPanic` | Division by zero | "divide by zero" |
| `negativeShiftPanic` | Negative shift value | "negative shift" |
| `nilMapPanic` | Operation on nil map | "assignment to entry in nil map" |
| `chanMakePanic` | Channel buffer too large | "new channel is too big" |
| `sliceToArrayPointerPanic` | Invalid slice-to-array conversion | "slice smaller than array" |
| `unsafeSlicePanic` | Invalid unsafe.Slice/String arguments | "unsafe.Slice/String: len out of range" |

These panic functions are called from compiler-generated code when runtime checks fail.

Sources: [src/runtime/panic.go:179-228](), [compiler/asserts.go:19-276]()

## Defer Mechanism

TinyGo implements the defer mechanism by transforming functions at compile-time:

```mermaid
flowchart TD
    subgraph "Defer Implementation"
        Defer["defer statement"] --> CreateDeferFrame["Create defer frame"]
        CreateDeferFrame --> PushList["Push to defer list"]
        PushList --> FunctionReturn["Function returns normally"]
        FunctionReturn --> RunDefers["Run deferred functions"]
        
        PanicOccurs["Panic occurs"] --> GetDeferFrame["Get current defer frame"]
        GetDeferFrame --> SetPanicState["Set panic state in frame"]
        SetPanicState --> JumpToDeferHandler["Jump to defer handler"]
        JumpToDeferHandler --> RunDefers
        
        RunDefers --> CheckPanicking["Check if still panicking"]
        CheckPanicking -->|"Yes"| RePanic["Re-raise panic"]
        CheckPanicking -->|"No"| NormalReturn["Normal function return"]
    end
```

For each function that contains deferred calls, TinyGo:

1. Creates an alloca in the entry block for the defer frame pointer
2. Creates a linked list of defer frames for each `defer` statement
3. On function return, calls runtime functions to execute the deferred functions
4. After executing deferred functions, checks the panic state and re-raises if necessary

Sources: [compiler/defer.go:96-175](), [src/runtime/panic.go:106-140]()

### Defer Frame Structure

The defer frame is a key data structure for both defer and panic/recover:

```go
type deferFrame struct {
    JumpSP     unsafe.Pointer                 // stack pointer to return to
    JumpPC     unsafe.Pointer                 // pc to return to
    ExtraRegs  [deferExtraRegs]unsafe.Pointer // extra registers (architecture dependent)
    Previous   *deferFrame                    // previous defer frame
    Panicking  panicState                     // current panic state
    PanicValue interface{}                    // panic value
}
```

Each goroutine maintains a pointer to its current defer frame in `task.Current().DeferFrame`.

Sources: [src/runtime/panic.go:36-43](), [src/internal/task/task.go:29]()

## Recovery Mechanism

The recovery mechanism is implemented through the `recover()` built-in function:

```mermaid
flowchart TD
    RecoverCall["recover() called"] --> CheckSupport["Check if recover is supported"]
    CheckSupport -->|"Not supported"| ReturnNil1["Return nil"]
    CheckSupport -->|"Supported"| GetDeferFrame["Get current defer frame"]
    GetDeferFrame --> CheckPanicState["Check panic state"]
    CheckPanicState -->|"Not panicking"| ReturnNil2["Return nil"]
    CheckPanicState -->|"In Goexit"| ReturnNil3["Return nil"]
    CheckPanicState -->|"Panicking"| ClearPanicState["Clear panic state"]
    ClearPanicState --> ReturnPanicValue["Return panic value"]
```

Key considerations for recovery:

1. Recovery is only effective when called from a deferred function
2. Only the first recovery in a given panic propagation returns the panic value
3. Recovery is not supported on all platforms or in all contexts

Sources: [src/runtime/panic.go:146-176](), [compiler/defer.go:28-41]()

### Platform Support for Recovery

TinyGo's recovery mechanism has platform-specific limitations:

```go
func (b *builder) supportsRecover() bool {
    switch b.archFamily() {
    case "wasm32":
        // Not supported on WebAssembly
        return false
    case "riscv64", "xtensa":
        // Not implemented on these architectures yet
        return false
    default:
        return true
    }
}
```

On platforms where recovery is supported, it's implemented using a setjmp/longjmp mechanism.

Sources: [compiler/defer.go:28-41](), [compiler/defer.go:109-229]()

## Runtime Checks and Assertions

TinyGo implements various runtime checks that can trigger panics. These are important for ensuring memory safety and detecting programming errors.

### Bounds Checking

Array and slice bounds checking is implemented by the compiler:

```go
func (b *builder) createLookupBoundsCheck(arrayLen, index llvm.Value) {
    if b.info.nobounds {
        // The //go:nobounds pragma was added to the function to avoid bounds checking.
        return
    }
    
    // Extend arrayLen if necessary
    if index.Type().IntTypeWidth() > arrayLen.Type().IntTypeWidth() {
        arrayLen = b.CreateZExt(arrayLen, index.Type(), "")
    }
    
    // Check: index >= arrayLen
    outOfBounds := b.CreateICmp(llvm.IntUGE, index, arrayLen, "")
    b.createRuntimeAssert(outOfBounds, "lookup", "lookupPanic")
}
```

Similar checks are implemented for slice operations, nil pointer dereferences, divide-by-zero, and other runtime conditions.

Sources: [compiler/asserts.go:19-77](), [compiler/asserts.go:197-203]()

### Runtime Assertions

Runtime assertions use the `createRuntimeAssert` function to conditionally call panic functions:

```go
func (b *builder) createRuntimeAssert(assert llvm.Value, blockPrefix, assertFunc string) {
    // Skip if assertion is constant false
    if !assert.IsAConstantInt().IsNil() && assert.ZExtValue() == 0 {
        return
    }
    
    // Create blocks for the failure and success paths
    faultBlock := b.ctx.AddBasicBlock(b.llvmFn, blockPrefix+".throw")
    nextBlock := b.insertBasicBlock(blockPrefix + ".next")
    
    // Branch based on assertion condition
    b.CreateCondBr(assert, faultBlock, nextBlock)
    
    // Failure path: call the panic function
    b.SetInsertPointAtEnd(faultBlock)
    b.createRuntimeCall(assertFunc, nil, "")
    b.CreateUnreachable()
    
    // Success path: continue execution
    b.SetInsertPointAtEnd(nextBlock)
}
```

Sources: [compiler/asserts.go:233-260]()

## Practical Considerations

### Performance Optimizations

TinyGo allows disabling bounds checks for performance-critical code using the `//go:nobounds` pragma. This disables runtime checks that would otherwise be inserted by the compiler.

```go
//go:nobounds
func performanceCriticalFunction() {
    // No bounds checking will be performed in this function
}
```

Sources: [compiler/asserts.go:20-24](), [compiler/asserts.go:46-50]()

### Interrupt Handlers

Defer, panic, and recover have limitations in interrupt handlers:

```go
func setupDeferFrame(frame *deferFrame, jumpSP unsafe.Pointer) {
    if interrupt.In() {
        // Defer is not currently allowed in interrupts.
        runtimePanicAt(returnAddress(0), "defer in interrupt")
    }
    // ...
}

func _recover(useParentFrame bool) interface{} {
    if !supportsRecover() || interrupt.In() {
        // Not supported in interrupts
        return nil
    }
    // ...
}
```

As shown above, defer is explicitly disallowed in interrupt handlers, and recover is a no-op in this context.

Sources: [src/runtime/panic.go:114-119](), [src/runtime/panic.go:147-153]()

### Scheduler Interactions

TinyGo's panic mechanism interacts with the scheduler when determining how to handle a panic:

```go
func panicOrGoexit(message interface{}, panicking panicState) {
    // ...
    if panicking == panicGoexit {
        // Call to Goexit() instead of a panic.
        // Exit the goroutine instead of printing a panic message.
        deadlock()
    }
    // ...
}
```

In the case of `Goexit()`, the goroutine is terminated using a scheduler-specific mechanism.

Sources: [src/runtime/panic.go:73-76](), [src/runtime/scheduler.go:30-33]()

## Conclusion

TinyGo implements Go's error handling and panic mechanisms with adaptations for resource-constrained environments. While the core concepts are the same as standard Go, there are important platform-specific limitations and optimizations to be aware of when developing with TinyGo.

For information about memory management and how garbage collection interacts with error handling, see [Memory Management and Garbage Collection](#3.1).

For details on the file system abstractions and system calls, which can be sources of errors, see [File System and Syscalls](#3.4).

Sources: [src/runtime/panic.go](), [compiler/defer.go](), [compiler/asserts.go]()

---

# Page: Reflection System

# Reflection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/sizes.go](compiler/sizes.go)
- [src/reflect/all_test.go](src/reflect/all_test.go)
- [src/reflect/benchmark_test.go](src/reflect/benchmark_test.go)
- [src/reflect/export_test.go](src/reflect/export_test.go)
- [src/reflect/internal/example1/example.go](src/reflect/internal/example1/example.go)
- [src/reflect/internal/example2/example.go](src/reflect/internal/example2/example.go)
- [src/reflect/swapper.go](src/reflect/swapper.go)
- [src/reflect/tostring_test.go](src/reflect/tostring_test.go)
- [src/reflect/type.go](src/reflect/type.go)
- [src/reflect/value.go](src/reflect/value.go)
- [src/reflect/value_test.go](src/reflect/value_test.go)
- [src/runtime/interface.go](src/runtime/interface.go)
- [testdata/reflect.go](testdata/reflect.go)
- [testdata/reflect.txt](testdata/reflect.txt)

</details>



The TinyGo Reflection System provides runtime introspection capabilities for Go code running in embedded systems and other resource-constrained environments. It allows programs to examine and manipulate types and values at runtime, similar to Go's standard reflection package but with optimizations for smaller binary sizes and reduced memory usage. This document explains the architecture, implementation, and usage of TinyGo's reflection system.

## Architecture Overview

TinyGo's reflection implementation follows a layered architecture that balances functionality with size constraints. The system is split into a public API in the `reflect` package, which closely mimics the standard Go API for compatibility, and an internal implementation in `internal/reflectlite` that handles the core functionality.

```mermaid
flowchart TD
    subgraph "Public API"
        Type["reflect.Type Interface"]
        Value["reflect.Value Struct"]
        TypeOf["reflect.TypeOf()"]
        ValueOf["reflect.ValueOf()"]
        MethodsT["Type methods\n(Field, Elem, etc.)"]
        MethodsV["Value methods\n(Int, SetInt, etc.)"]
    end

    subgraph "Internal Implementation"
        RawType["reflectlite.RawType"]
        RawValue["reflectlite.Value"]
    end

    subgraph "Runtime Type Information"
        RTInfo["Runtime Type Metadata"]
        TypeKind["Type Kind + Flags"]
        TypeFields["Type-specific Fields"]
    end

    Type -->|"wraps"| RawType
    Value -->|"wraps"| RawValue
    TypeOf -->|"creates"| Type
    ValueOf -->|"creates"| Value
    RawType -->|"references"| RTInfo
    RTInfo -->|"includes"| TypeKind
    RTInfo -->|"includes"| TypeFields
    MethodsT -->|"implemented by"| RawType
    MethodsV -->|"implemented by"| RawValue
```

Sources: [src/reflect/value.go:8-10](), [src/reflect/type.go:340-342]()

The reflection system is designed to provide comprehensive type and value information while minimizing the binary size impact, which is crucial for TinyGo's target environments.

## Type System

The type system represents Go types at runtime through the `reflect.Type` interface, which provides methods for introspection and manipulation of type information.

### Type Representation

TinyGo stores runtime type information in an optimized structure that captures essential type data while minimizing memory usage. This representation is detailed in the comments at the top of the type.go file.

```mermaid
classDiagram
    class "reflect.Type" {
        <<interface>>
        +Kind() Kind
        +Name() string
        +PkgPath() string
        +Size() uintptr
        +String() string
        +Elem() Type
        +Field(i int) StructField
        +NumField() int
        +Key() Type
        +Len() int
        +...()
    }

    class "rawType" {
        -RawType reflectlite.RawType
        +Kind() Kind
        +Name() string
        +...()
    }

    class "Runtime Type Info" {
        meta uint8 (kind + flags)
        ptrTo *typeStruct
        elementType *typeStruct (for some types)
        ...various type-specific fields
    }

    "reflect.Type" <|-- "rawType" : implements
    "rawType" --> "Runtime Type Info" : references
```

Sources: [src/reflect/type.go:34-63](), [src/reflect/type.go:134-338](), [src/reflect/type.go:340-353]()

Type information in TinyGo is stored efficiently based on the kind of type:

- Basic types (int, bool, etc.) include metadata and a pointer to their pointer type
- Composite types (slices, maps, structs) include additional type-specific information
- Pointer types avoid infinite recursion by not storing their own pointer type
- Struct types store field information including name, type, and offset

The system has special handling for different type kinds to balance functionality with memory usage.

## Value System

The `reflect.Value` type represents runtime values that can be examined and modified through reflection. TinyGo's implementation wraps the internal `reflectlite.Value` type, delegating most operations to it.

```mermaid
flowchart LR
    subgraph "User Code"
        UserOps["Value Operations\n(Int, SetInt, etc.)"]
    end
    
    subgraph "reflect Package"
        Value["reflect.Value\n{reflectlite.Value}"]
        ValueMethods["Methods\n(Int, SetInt, Field, etc.)"]
    end

    subgraph "reflectlite Package"
        RValue["reflectlite.Value"]
        RValueImpl["Implementation Logic"]
    end

    UserOps -->|"calls"| Value
    Value -->|"delegates to"| ValueMethods
    ValueMethods -->|"wraps calls to"| RValue
    RValue -->|"implements"| RValueImpl
```

Sources: [src/reflect/value.go:8-10](), [src/reflect/value.go:12-106]()

The Value system provides methods for:

1. **Value Creation**: Creating reflect.Value objects from Go values
2. **Value Access**: Reading values of various types (Int(), Bool(), etc.)
3. **Value Modification**: Modifying values when possible (SetInt(), SetBool(), etc.)
4. **Value Navigation**: Accessing fields, elements, and methods

### Value Operations

Here's a table of common Value operations supported in TinyGo:

| Operation Category | Methods | Purpose |
|-------------------|---------|---------|
| Creation | ValueOf(), New(), Zero() | Create reflect.Value objects |
| Type Access | Type() | Get the type of a value |
| Value Access | Int(), Bool(), Float(), etc. | Get the underlying value |
| Value Modification | SetInt(), SetBool(), Set(), etc. | Modify the underlying value |
| Struct Navigation | Field(), FieldByName() | Access struct fields |
| Collection Access | Index(), MapIndex(), Len() | Access collection elements |
| Pointer/Interface | Elem(), Addr() | Dereference or get address |
| Collection Modification | SetMapIndex(), Append() | Modify collections |

Sources: [src/reflect/value.go:12-135]()

## Type and Value Interaction

The reflection system's two main components—Type and Value—work together to provide a complete reflection API. Types describe the structure of data, while Values hold actual data instances that can be examined and modified.

```mermaid
flowchart TD
    subgraph "Type System"
        Type["reflect.Type"]
        TypeOf["TypeOf()"]
        KindFunc["Kind()"]
        Fields["Field(), NumField()"]
        Elements["Elem(), Len()"]
    end
    
    subgraph "Value System"
        Value["reflect.Value"]
        ValueOf["ValueOf()"]
        GetValue["Int(), Bool(), etc."]
        SetValue["SetInt(), SetBool(), etc."]
        Navigate["Field(), Index(), etc."]
    end

    TypeOf -->|"produces"| Type
    ValueOf -->|"produces"| Value
    Value -->|"has a"| Type
    Value -.->|"accesses type info via"| Type.Type()
    Navigate -.->|"uses type info for"| Fields
    Navigate -.->|"uses type info for"| Elements
```

Sources: [src/reflect/value.go:20-22](), [src/reflect/type.go:356-357]()

A key feature of the reflection system is the ability to:
1. Get a Value's Type with `Value.Type()`
2. Create a new Value of a given Type with `reflect.New(type)`
3. Create a zero Value of a Type with `reflect.Zero(type)`

## Implementation Details

### Type Metadata Layout

TinyGo uses a compact representation for type metadata as described in the comments at the top of the type.go file. Every type starts with a metadata byte containing the kind and flags, followed by type-specific information.

```mermaid
classDiagram
    class "Basic Type" {
        meta uint8
        ptrTo *typeStruct
    }

    class "Slice/Channel Type" {
        meta uint8
        nmethods uint16
        ptrTo *typeStruct
        elementType *typeStruct
    }

    class "Struct Type" {
        meta uint8
        nmethods uint16
        ptrTo *typeStruct
        size uint32
        pkgpath *byte
        numField uint16
        fields [...]structField
    }

    class "Pointer Type" {
        meta uint8
        nmethods uint16
        elementType *typeStruct
    }
```

Sources: [src/reflect/type.go:14-62]()

This memory-efficient layout is crucial for TinyGo's target environments where memory constraints are significant.

### Size Optimizations

TinyGo's reflection system includes several optimizations to reduce binary size:

1. **Layered Architecture**: The separation between the public API and internal implementation allows for code size optimization
2. **Selective Implementation**: Some complex or rarely-used reflection features are not implemented
3. **Compact Type Information**: Type information is stored in a memory-efficient format
4. **Delegation Pattern**: Much functionality is delegated to the underlying reflectlite implementation

The reflection system also carefully handles memory alignment and struct field layout to ensure correct operation while minimizing overhead.

Sources: [compiler/sizes.go:19-66](), [compiler/sizes.go:96-163]()

## Reflection Operations

### Creating Reflection Values

To create a reflection Value, use the `ValueOf` function:

```go
v := reflect.ValueOf(42)          // Create a Value representing int 42
t := v.Type()                     // Get the Value's Type (int)
```

Sources: [src/reflect/value.go:16-18](), [src/reflect/type.go:356-357]()

### Type Introspection

The `Type` interface provides methods to examine type information:

```go
type MyStruct struct {
    Field1 int
    Field2 string
}

t := reflect.TypeOf(MyStruct{})
numFields := t.NumField()         // 2
field := t.Field(0)               // Information about Field1
field.Name                        // "Field1"
```

Sources: [src/reflect/type.go:258-267](), [src/reflect/type.go:300-302](), [src/reflect/type.go:407-415]()

### Value Examination and Modification

The `Value` type provides methods to get and set values:

```go
var x int = 42
v := reflect.ValueOf(&x).Elem()   // Get addressable Value for x
v.Int()                           // 42
v.SetInt(100)                     // Modify x to 100
```

Sources: [src/reflect/value.go:36-38](), [src/reflect/value.go:88-90]()

### Working with Collections

TinyGo's reflection supports operations on slices, arrays, and maps:

```go
// Slices and arrays
s := []int{1, 2, 3}
v := reflect.ValueOf(s)
len := v.Len()                    // 3
elem := v.Index(1)                // Value representing int 2

// Maps
m := map[string]int{"a": 1, "b": 2}
v := reflect.ValueOf(m)
keys := v.MapKeys()               // Values for keys
```

Sources: [src/reflect/value.go:45-47](), [src/reflect/value.go:49-52]()

## Limitations and Differences

TinyGo's reflection implementation has some limitations compared to standard Go:

1. **Function Handling**: Several function-related methods are not implemented (Call, CallSlice)
2. **Channel Operations**: Some channel operations are not supported (Send, Recv, Close)
3. **Method Access**: Method access (Method, MethodByName) is unimplemented
4. **Select**: The Select function for select operations is not implemented

These limitations help maintain TinyGo's small binary size while still providing the most commonly used reflection capabilities.

Sources: [src/reflect/value.go:174-215](), [src/reflect/type.go:443-448]()

## Practical Usage Examples

The reflection system is used in various scenarios in TinyGo applications:

1. **JSON Serialization**: Examining struct fields and their tags for serialization
2. **Configuration Systems**: Populating structs from configuration sources
3. **Testing Frameworks**: Introspecting test structures
4. **Generic Data Handling**: Working with data of unknown type at compile time

While reflection should be used judiciously due to its runtime cost, TinyGo's optimized implementation makes it viable even in constrained environments.

Sources: [testdata/reflect.go:451-493](), [src/reflect/value_test.go:445-490]()

## Conclusion

TinyGo's reflection system provides a powerful set of tools for runtime type information and value manipulation while maintaining the small binary sizes essential for embedded applications. Through careful optimization and selective implementation, it balances functionality with performance and resource usage.

---

# Page: File System and Syscalls

# File System and Syscalls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/os/dir_wasi.go](src/os/dir_wasi.go)
- [src/os/file.go](src/os/file.go)
- [src/os/file_anyos.go](src/os/file_anyos.go)
- [src/os/file_anyos_test.go](src/os/file_anyos_test.go)
- [src/os/file_other.go](src/os/file_other.go)
- [src/os/file_unix.go](src/os/file_unix.go)
- [src/os/file_windows.go](src/os/file_windows.go)
- [src/os/filesystem.go](src/os/filesystem.go)
- [src/os/os_test.go](src/os/os_test.go)
- [src/syscall/syscall_libc.go](src/syscall/syscall_libc.go)
- [src/syscall/syscall_libc_nintendoswitch.go](src/syscall/syscall_libc_nintendoswitch.go)
- [src/syscall/syscall_libc_wasi.go](src/syscall/syscall_libc_wasi.go)
- [src/syscall/syscall_nonhosted.go](src/syscall/syscall_nonhosted.go)

</details>



This page documents TinyGo's implementation of file system operations and system calls across its various supported platforms. It covers how TinyGo provides file access abstractions similar to standard Go while adapting to the constraints of embedded systems, WebAssembly environments, and traditional operating systems.

## Overview

TinyGo implements a layered approach to file systems and syscalls that provides consistent APIs while accommodating platform differences. The implementation spans from full OS-level file access down to minimal stdio functionality for bare metal platforms.

```mermaid
graph TD
    subgraph "File System Architecture"
        Application["Application Code"] --> OS["os Package"]
        OS --> FS["Filesystem Interface"]
        OS --> FH["FileHandle Interface"]
        FS --> PlatformFS["Platform-specific\nFilesystem Implementations"]
        FH --> PlatformFH["Platform-specific\nFileHandle Implementations"]
        OS --> SC["syscall Package"]
        SC --> PlatformSC["Platform-specific\nSyscall Implementations"]
    end
```

Sources: [src/os/file.go:13-17](), [src/os/filesystem.go:1-97]()

## File System Abstraction

The `os` package provides a filesystem abstraction layer that allows multiple filesystem implementations to be mounted at different paths. This architecture enables TinyGo to support both real operating system file access and simulated file systems.

```mermaid
graph TD
    subgraph "Filesystem Interface"
        OS["os Package"] --> FSInterface["Filesystem Interface"]
        FSInterface --> |"Implemented by"| UnixFS["unixFilesystem"]
        
        OS --> Mount["Mount() Function"]
        Mount --> MountPoints["mounts[]"]
        MountPoints --> |"contains"| MP["mountPoint"]
        MP --> |"prefix"| Path["Path String"]
        MP --> |"implementation"| FSInterface
        
        OS --> FindMount["findMount() Function"]
        FindMount --> |"Returns"| FSPair["Filesystem + Relative Path"]
        
        FSInterface --> OpenFile["OpenFile()"]
        FSInterface --> Mkdir["Mkdir()"]
        FSInterface --> Remove["Remove()"]
    end
```

Sources: [src/os/filesystem.go:9-97](), [src/os/file_anyos.go:14-18]()

### File and FileHandle

The `os.File` type in TinyGo follows a similar pattern to standard Go, wrapping a platform-specific file handle implementation:

```mermaid
graph TD
    subgraph "File Abstraction"
        File["os.File"] --> |"contains"| FileImpl["file struct"]
        FileImpl --> |"handle"| FH["FileHandle interface"]
        FileImpl --> |"name"| String["string"]
        FileImpl --> |"appendMode"| Bool["bool"]
        
        FH --> |"Implemented by"| UnixFH["unixFileHandle"]
        FH --> |"Implemented by"| StdioFH["stdioFileHandle"]
        
        FH --> Read["Read()"]
        FH --> Write["Write()"]
        FH --> Seek["Seek()"]
        FH --> Close["Close()"]
        FH --> ReadAt["ReadAt()"]
        FH --> WriteAt["WriteAt()"]
        FH --> Sync["Sync()"]
    end
```

Sources: [src/os/file.go:79-81](), [src/os/file_unix.go:37-45](), [src/os/file_other.go:23-35]()

## Platform Implementations

TinyGo supports file operations across multiple platforms with varying capabilities:

### Unix/Linux Implementation

The Unix/Linux implementation provides complete file system operations using system calls:

```mermaid
flowchart TD
    subgraph "Unix File Operations"
        File["os.File"] -->|"Method call"| FileMethod["File method"]
        FileMethod -->|"Delegates to"| Handle["unixFileHandle"]
        Handle -->|"Uses"| Syscall["syscall.Read/Write/etc"]
        Syscall -->|"Returns"| Result["Result + Error"]
        
        UnixFS["unixFilesystem"] -->|"Implementation"| OpenFile["OpenFile() → syscall.Open()"]
        UnixFS -->|"Implementation"| Mkdir["Mkdir() → syscall.Mkdir()"]
        UnixFS -->|"Implementation"| Remove["Remove() → syscall.Unlink/Rmdir()"]
    end
```

Sources: [src/os/file_unix.go:1-271](), [src/os/file_anyos.go:49-215]()

### WebAssembly System Interface (WASI)

For WebAssembly targets, TinyGo uses WASI libc bindings:

```mermaid
flowchart TD
    subgraph "WASI Implementation"
        Syscall["syscall package"] -->|"Uses"| LibcBindings["libc function bindings"]
        LibcBindings -->|"Exports"| LibcOpen["libc_open()"]
        LibcBindings -->|"Exports"| LibcRead["libc_read()"]
        LibcBindings -->|"Exports"| LibcWrite["libc_write()"]
        LibcBindings -->|"Exports"| LibcClose["libc_close()"]
        
        Error["Error handling"] -->|"Uses"| GetErrno["getErrno()"]
        GetErrno -->|"Accesses"| LibcErrno["libcErrno"]
        
        Dirent["Directory entries"] -->|"Uses"| Readdir["Readdir()"]
        Readdir -->|"Calls"| LibcReaddir["libc_readdir()"]
    end
```

Sources: [src/syscall/syscall_libc.go:1-425](), [src/syscall/syscall_libc_wasi.go:1-500](), [src/os/dir_wasi.go:1-115]()

### Bare Metal Implementation

For environments without an operating system, TinyGo provides minimal stdio operations:

```mermaid
flowchart TD
    subgraph "Bare Metal Implementation"
        File["os.File"] -->|"Uses"| StdioHandle["stdioFileHandle"]
        StdioHandle -->|"Read implementation"| Read["Read() function"]
        Read -->|"Calls"| Buffered["buffered()"]
        Read -->|"Calls"| GetChar["getchar()"]
        
        StdioHandle -->|"Write implementation"| Write["Write() function"]
        Write -->|"Calls"| PutChar["putchar()"]
        
        StdioHandle -->|"Other operations"| Stubs["Function stubs"]
        Stubs -->|"Return"| Errors["ErrNotImplemented/\nErrUnsupported"]
    end
```

Sources: [src/os/file_other.go:1-169](), [src/syscall/syscall_nonhosted.go:1-179]()

## Syscalls Implementation

The `syscall` package provides the low-level interface to operating system functionality, with different implementations for various platforms:

```mermaid
flowchart TD
    subgraph "Syscall Implementations"
        Syscall["syscall package"] -->|"Platform-specific"| Implementations["Implementations"]
        
        Implementations -->|"For Unix/Linux"| UnixImpl["Direct system calls"]
        Implementations -->|"For WASI/JS"| LibcImpl["libc wrapper functions"]
        Implementations -->|"For bare metal"| StubImpl["Stub implementations"]
        
        LibcImpl -->|"Exports"| LibcFile["File operations"]
        LibcFile -->|"Contains"| Open["Open()"]
        LibcFile -->|"Contains"| Read["Read()"]
        LibcFile -->|"Contains"| Write["Write()"]
        
        LibcImpl -->|"Exports"| LibcDir["Directory operations"]
        LibcDir -->|"Contains"| Mkdir["Mkdir()"]
        LibcDir -->|"Contains"| Readdir["Readdir()"]
    end
```

Sources: [src/syscall/syscall_libc.go:1-425](), [src/syscall/syscall_nonhosted.go:1-179](), [src/syscall/syscall_libc_wasi.go:1-500]()

### WASI Libc Integration

TinyGo's WASI implementation wraps libc functions to provide system calls:

```mermaid
sequenceDiagram
    participant Go as "Go Code"
    participant SC as "syscall Package"
    participant LC as "libc Bindings"
    participant Lib as "WASI libc"
    
    Go->>SC: syscall.Open(path, flags, mode)
    SC->>LC: libc_open(&path[0], flags, mode)
    LC->>Lib: wasi-libc open function
    Lib-->>LC: file descriptor or -1
    LC->>SC: Check for error
    SC->>SC: getErrno() if result < 0
    SC-->>Go: fd, error
```

Sources: [src/syscall/syscall_libc.go:74-81](), [src/syscall/syscall_libc_wasi.go:372-389]()

## File Operations

The file operations in TinyGo follow standard Go patterns but with platform-specific implementations:

### Opening and Creating Files

```mermaid
flowchart TD
    subgraph "File Open Process"
        Open["os.Open/Create/OpenFile"] -->|"Calls"| FindMount["findMount(path)"]
        FindMount -->|"Returns"| FSPath["filesystem, relativePath"]
        Open -->|"Calls"| FSOpenFile["filesystem.OpenFile(relativePath, flag, perm)"]
        FSOpenFile -->|"Platform-specific implementation"| PlatformOpen["Platform open call"]
        PlatformOpen -->|"Returns"| FD["File descriptor/handle"]
        Open -->|"Creates"| FileObj["*File object"]
        FileObj -->|"Contains"| FileStruct["file struct with handle"]
    end
```

Sources: [src/os/file.go:83-107](), [src/os/filesystem.go:68-84]()

### Reading and Writing

TinyGo implements standard read and write operations with appropriate error handling:

```mermaid
flowchart TD
    subgraph "Read/Write Operations"
        ReadWrite["Read/Write methods"] -->|"Check"| HandleNull["if handle == nil"]
        HandleNull -->|"If true"| ErrClosed["Return ErrClosed"]
        HandleNull -->|"If false"| CallHandle["Call handle.Read/Write"]
        CallHandle -->|"Platform-specific implementation"| PlatformIO["Platform I/O syscall"]
        PlatformIO -->|"Returns"| Result["n, err"]
        ReadWrite -->|"If error"| WrapError["Wrap in *PathError"]
        ReadWrite -->|"Returns"| FinalResult["n, err to caller"]
    end
```

Sources: [src/os/file.go:109-174](), [src/os/file_unix.go:190-208](), [src/os/file_other.go:61-100]()

## Error Handling

TinyGo uses a consistent error handling approach for file operations:

```mermaid
flowchart TD
    subgraph "Error Handling"
        OpError["Operation error"] -->|"Platform-dependent"| Handling["Error handling"]
        
        Handling -->|"Unix/WASI"| SyscallErr["syscall error"]
        SyscallErr -->|"Convert to"| ErrnoObj["Errno object"]
        
        Handling -->|"Bare metal"| SpecificErr["Specific error constants"]
        
        OpError -->|"Wrap in"| PathError["*PathError"]
        PathError -->|"Contains"| Op["Operation name"]
        PathError -->|"Contains"| Path["File path"]
        PathError -->|"Contains"| Err["Underlying error"]
    end
```

Sources: [src/os/file.go:116-121](), [src/os/file_anyos.go:185-199](), [src/syscall/syscall_libc_wasi.go:133-146]()

## Directory Operations

Directory operations are implemented with platform-specific variations:

```mermaid
flowchart TD
    subgraph "Directory Operations"
        DirOps["Directory Operations"] -->|"mkdir"| Mkdir["os.Mkdir()"]
        DirOps -->|"readdir"| Readdir["file.readdir()"]
        DirOps -->|"remove"| Remove["os.Remove()"]
        
        Mkdir -->|"Calls"| FindMountMkdir["findMount(path)"]
        FindMountMkdir -->|"Calls"| FsMkdir["filesystem.Mkdir()"]
        
        Readdir -->|"Platform-specific"| PlatformReaddir["Platform readdir implementation"]
        PlatformReaddir -->|"WASI"| WASIReaddir["WASI readdir using libc"]
        
        Remove -->|"Calls"| FindMountRemove["findMount(path)"]
        FindMountRemove -->|"Calls"| FsRemove["filesystem.Remove()"]
    end
```

Sources: [src/os/file.go:43-76](), [src/os/dir_wasi.go:19-114](), [src/os/file_anyos.go:53-85]()

## Platform-Specific Constants

TinyGo defines various constants for file operations across platforms:

| Constant Type | Description | Examples |
|---------------|-------------|----------|
| Open Flags | File open mode flags | `O_RDONLY`, `O_WRONLY`, `O_RDWR`, `O_APPEND`, `O_CREATE` |
| File Modes | File permission and type flags | `ModeDir`, `ModeSymlink`, `ModePerm` |
| Seek Whence | Position reference for seek | `SEEK_SET` (io.SeekStart), `SEEK_CUR` (io.SeekCurrent), `SEEK_END` (io.SeekEnd) |
| Error Constants | Standard error values | `ErrNotExist`, `ErrExist`, `ErrClosed` |

Sources: [src/os/file.go:350-358](), [src/os/file.go:523-544](), [src/syscall/syscall_libc_wasi.go:47-91](), [src/syscall/syscall_nonhosted.go:53-72]()

## Standard I/O Files

TinyGo provides standard input, output, and error files for all platforms:

```mermaid
flowchart TD
    subgraph "Standard I/O"
        StdIO["Standard I/O Files"] -->|"For Unix/Linux/WASI"| UnixStdIO["File descriptors 0, 1, 2"]
        StdIO -->|"For Bare Metal"| BMStdIO["stdioFileHandle implementations"]
        
        UnixStdIO -->|"Creates"| Stdin["os.Stdin"]
        UnixStdIO -->|"Creates"| Stdout["os.Stdout"]
        UnixStdIO -->|"Creates"| Stderr["os.Stderr"]
        
        BMStdIO -->|"Read implementation"| StdinRead["Read using getchar()"]
        BMStdIO -->|"Write implementation"| StdoutWrite["Write using putchar()"]
    end
```

Sources: [src/os/file_anyos.go:22-26](), [src/os/file_other.go:9-15]()

## WASI File and Directory Support

For WebAssembly targets, TinyGo provides WASI-specific implementations for file and directory operations:

```mermaid
flowchart TD
    subgraph "WASI File Operations"
        WASI["WASI Environment"] -->|"File Operations"| Libc["libc Integration"]
        
        Libc -->|"Functions"| Open["libc_open"]
        Libc -->|"Functions"| Read["libc_read"]
        Libc -->|"Functions"| Write["libc_write"]
        Libc -->|"Functions"| Close["libc_close"]
        
        WASI -->|"Directory Operations"| DirFunc["Directory Functions"]
        DirFunc -->|"Uses"| Fdopendir["Fdopendir()"]
        DirFunc -->|"Uses"| ReadDir["Readdir()"]
        DirFunc -->|"Uses"| Fdclosedir["Fdclosedir()"]
        
        WASI -->|"Error Handling"| Errno["errno Handling"]
        Errno -->|"Uses"| LibcErrno["libcErrno"]
        Errno -->|"Function"| GetErrno["getErrno()"]
    end
```

Sources: [src/syscall/syscall_libc_wasi.go:132-149](), [src/syscall/syscall_libc_wasi.go:298-370](), [src/os/dir_wasi.go:19-114]()

## Cross-Platform Abstraction Design

The overall design of TinyGo's file system and syscall implementation emphasizes cross-platform compatibility while allowing platform-specific optimizations:

```mermaid
flowchart TD
    subgraph "Cross-Platform Design"
        App["Application"] -->|"Uses"| OSPackage["os Package APIs"]
        
        OSPackage -->|"Common APIs"| CommonOps["Common operations"]
        CommonOps -->|"Includes"| FileOps["File operations"]
        CommonOps -->|"Includes"| DirOps["Directory operations"]
        CommonOps -->|"Includes"| PathOps["Path operations"]
        
        OSPackage -->|"Platform detection"| BuildTags["Build tags"]
        BuildTags -->|"Select implementation"| ImplSelect["Implementation selection"]
        
        ImplSelect -->|"GOOS=linux"| LinuxImpl["Linux implementation"]
        ImplSelect -->|"GOOS=windows"| WindowsImpl["Windows implementation"]
        ImplSelect -->|"wasip1/wasip2"| WASIImpl["WASI implementation"]
        ImplSelect -->|"baremetal"| BaremetalImpl["Bare Metal implementation"]
        
        ImplSelect -->|"Feature detection"| FeatureFlags["Feature flags"]
        FeatureFlags -->|"Example: isOS"| IsOS["isOS constant"]
    end
```

Sources: [src/os/file.go:1-18](), [src/os/file_anyos.go:1-2](), [src/os/file_unix.go:1-5](), [src/os/file_other.go:1-2](), [src/syscall/syscall_libc.go:1-2](), [src/syscall/syscall_nonhosted.go:1-2]()

## Summary

TinyGo's file system and syscall implementation provides a flexible architecture that adapts to various target platforms while maintaining compatibility with standard Go APIs where possible. The design allows for:

1. Consistent APIs across platforms with varying capabilities
2. Efficient implementations for resource-constrained environments
3. Support for both hosted operating systems and bare metal environments
4. WebAssembly/WASI integration for browser and server-less environments
5. Extensibility through the filesystem abstraction layer

This architecture enables TinyGo applications to use familiar file I/O patterns while targeting a wide range of platforms from microcontrollers to WebAssembly environments.

---

# Page: Hardware Abstraction Layer

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/machine/board_arduino_mkrwifi1010.go](src/machine/board_arduino_mkrwifi1010.go)
- [src/machine/board_arduino_nano33.go](src/machine/board_arduino_nano33.go)
- [src/machine/board_circuitplay_express.go](src/machine/board_circuitplay_express.go)
- [src/machine/board_fe310.go](src/machine/board_fe310.go)
- [src/machine/board_feather-m0.go](src/machine/board_feather-m0.go)
- [src/machine/board_grandcentral-m4.go](src/machine/board_grandcentral-m4.go)
- [src/machine/board_hifive1b.go](src/machine/board_hifive1b.go)
- [src/machine/board_itsybitsy-m0.go](src/machine/board_itsybitsy-m0.go)
- [src/machine/board_p1am-100.go](src/machine/board_p1am-100.go)
- [src/machine/board_qtpy.go](src/machine/board_qtpy.go)
- [src/machine/board_trinket.go](src/machine/board_trinket.go)
- [src/machine/board_wioterminal.go](src/machine/board_wioterminal.go)
- [src/machine/board_xiao.go](src/machine/board_xiao.go)
- [src/machine/machine_atsamd21.go](src/machine/machine_atsamd21.go)
- [src/machine/machine_atsamd51.go](src/machine/machine_atsamd51.go)
- [src/machine/machine_esp32.go](src/machine/machine_esp32.go)
- [src/machine/machine_esp32c3_spi.go](src/machine/machine_esp32c3_spi.go)
- [src/machine/machine_esp8266.go](src/machine/machine_esp8266.go)
- [src/machine/machine_fe310.go](src/machine/machine_fe310.go)
- [src/machine/machine_generic.go](src/machine/machine_generic.go)
- [src/machine/machine_k210.go](src/machine/machine_k210.go)
- [src/machine/machine_nrf.go](src/machine/machine_nrf.go)

</details>



The Hardware Abstraction Layer (HAL) in TinyGo provides a unified interface for interacting with hardware peripherals across different microcontroller platforms. It enables developers to write platform-agnostic code that can run on various supported hardware targets while abstracting away the complexities and differences between specific hardware implementations.

For information about specific hardware targets and their capabilities, see [Supported Platforms](#1.2). For details on the runtime environment that works alongside the HAL, see [Runtime System](#3).

## Architecture Overview

The HAL is implemented in the `machine` package and consists of several core components that work together to provide hardware abstraction:

```mermaid
flowchart TD
    subgraph "TinyGo Hardware Abstraction Layer"
        direction LR
        Common["Common Interfaces
        (machine package)"]
        Platform["Platform-Specific
        Implementations"]
        Board["Board-Specific
        Definitions"]
        
        Common --> Platform
        Platform --> Board
    end

    User["User Application"] --> Common
    Board --> Hardware["Physical Hardware"]
    
    style Common stroke-width:2px
    style Platform stroke-width:2px
    style Board stroke-width:2px
```

The HAL architecture follows a layered approach:

1. **Common Interfaces**: Defines standardized APIs for interacting with hardware peripherals
2. **Platform-Specific Implementations**: Provides concrete implementations for each supported microcontroller family
3. **Board-Specific Definitions**: Maps logical pins to physical pins and configures defaults for specific development boards

Sources: [src/machine/machine_atsamd21.go](). [src/machine/machine_atsamd51.go](). [src/machine/machine_nrf.go](). [src/machine/machine_esp32.go](). [src/machine/board_arduino_nano33.go]().

## Core Components

The HAL provides abstraction for the following hardware components:

```mermaid
flowchart TD
    HAL["Hardware Abstraction Layer"]
    
    HAL --> GPIO["GPIO (Pin)
    - Digital I/O
    - Pin Modes
    - Interrupts"]
    
    HAL --> Communications["Communication Protocols
    - UART (Serial)
    - SPI
    - I2C
    - I2S"]
    
    HAL --> Analog["Analog Interfaces
    - ADC
    - DAC
    - PWM"]
    
    HAL --> Other["Other Peripherals
    - Flash Memory
    - RTC
    - Random Number Gen"]
    
    style HAL stroke-width:2px
```

Sources: [src/machine/machine_atsamd21.go](). [src/machine/machine_atsamd51.go](). [src/machine/machine_nrf.go](). [src/machine/machine_esp32.go]().

### Pin Abstraction

The foundation of the HAL is the `Pin` type, which represents a GPIO pin on the microcontroller:

```mermaid
classDiagram
    class Pin {
        <<numeric type>>
        +Configure(config PinConfig)
        +Set(high bool)
        +Get() bool
        +PortMaskSet() (*uint32, uint32)
        +PortMaskClear() (*uint32, uint32)
        +SetInterrupt(change PinChange, callback func(Pin)) error
    }
    
    class PinConfig {
        +Mode PinMode
    }
    
    class PinMode {
        <<enumeration>>
        PinInput
        PinOutput
        PinInputPullup
        PinInputPulldown
        PinSPI
        PinI2C
        PinPWM
        PinUART
    }
    
    class PinChange {
        <<enumeration>>
        PinRising
        PinFalling
        PinToggle
    }
    
    Pin -- PinConfig : configured with
    PinConfig -- PinMode : contains
    Pin -- PinChange : interrupts on
```

Sources: [src/machine/machine_atsamd21.go:24-37](). [src/machine/machine_atsamd51.go:28-52](). [src/machine/machine_nrf.go:43-47](). [src/machine/machine_esp32.go:26-31]().

### Communication Interfaces

The HAL provides abstractions for common communication protocols:

```mermaid
classDiagram
    class UART {
        +Bus platform-specific
        +Buffer *RingBuffer
        +Configure(config UARTConfig)
        +WriteByte(b byte) error
        +Write(data []byte) (n int, err error)
        +Read(data []byte) (n int, err error)
        +ReadByte() (byte, error)
        +Buffered() int
    }
    
    class SPI {
        +Bus platform-specific
        +Configure(config SPIConfig)
        +Transfer(w byte) (byte, error)
        +Tx(w, r []byte) error
    }
    
    class I2C {
        +Bus platform-specific
        +Configure(config I2CConfig)
        +Tx(addr uint16, w, r []byte) error
        +SetBaudRate(br uint32) error
    }
    
    class UARTConfig {
        +BaudRate uint32
        +TX Pin
        +RX Pin
        +RTS Pin
        +CTS Pin
    }
    
    class SPIConfig {
        +Frequency uint32
        +SCK Pin
        +SDO Pin
        +SDI Pin
        +LSBFirst bool
        +Mode uint8
    }
    
    class I2CConfig {
        +Frequency uint32
        +SCL Pin
        +SDA Pin
    }
    
    UART -- UARTConfig : configured with
    SPI -- SPIConfig : configured with
    I2C -- I2CConfig : configured with
```

Sources: [src/machine/machine_atsamd21.go:504-666](). [src/machine/machine_nrf.go:160-225](). [src/machine/machine_fe310.go:74-122]().

### Analog Interfaces

The HAL provides abstraction for analog-to-digital conversion:

```mermaid
classDiagram
    class ADC {
        +Pin Pin
        +Configure(config ADCConfig)
        +Get() uint16
    }
    
    class ADCConfig {
        +Reference uint32
        +Resolution uint32
        +Samples uint32
    }
    
    ADC -- ADCConfig : configured with
```

Sources: [src/machine/machine_atsamd21.go:287-449](). [src/machine/machine_atsamd51.go:686-898]().

## Implementation Approach

The TinyGo HAL is implemented using conditional compilation to include platform-specific code for each target. The implementation follows these principles:

1. **Common Interface**: All platforms implement the same interface, ensuring consistent API across targets
2. **Platform Specialization**: Each platform provides optimized implementations using the specific hardware features
3. **Board Adaptability**: Board-specific files define pin mappings and default configurations

```mermaid
flowchart TD
    subgraph "Hardware Abstraction Layer Implementation"
        Interface["Common Interface Definitions
        (machine package)"]

        subgraph "Platform Implementations"
            ARM["ARM Implementations
            - ATSAMD21 (M0+)
            - ATSAMD51 (M4F)
            - nRF (Nordic)"]
            
            RISCV["RISC-V Implementations
            - FE310 (SiFive)
            - K210 (Kendryte)"]
            
            ESP["ESP Implementations
            - ESP32
            - ESP8266"]
            
            Generic["Generic Implementation
            (non-baremetal fallback)"]
        end

        subgraph "Board Definitions"
            Arduino["Arduino Boards
            - Nano33
            - MKR WiFi 1010"]
            
            Adafruit["Adafruit Boards
            - Feather M0
            - ItsyBitsy M0
            - CircuitPlay Express
            - Trinket M0
            - QT Py"]
            
            Other["Other Boards
            - XIAO
            - Wio Terminal
            - HiFive1B
            - P1AM-100"]
        end

        Interface --> ARM
        Interface --> RISCV
        Interface --> ESP
        Interface --> Generic

        ARM --> Arduino
        ARM --> Adafruit
        ARM --> Other
        RISCV --> Other
    end
```

Sources: [src/machine/machine_atsamd21.go](). [src/machine/machine_atsamd51.go](). [src/machine/machine_nrf.go](). [src/machine/machine_esp32.go](). [src/machine/machine_k210.go](). [src/machine/machine_fe310.go](). [src/machine/machine_generic.go](). [src/machine/board_arduino_nano33.go](). [src/machine/board_feather-m0.go]().

## Platform-Specific Implementations

Each supported microcontroller platform has its own implementation of the HAL interfaces, tailored to the specific hardware characteristics:

### ARM-based Implementations

#### ATSAMD21 (Cortex-M0+)

The ATSAMD21 implementation provides access to the following peripherals:
- GPIO pins with various modes (input, output, pullup, pulldown)
- UART via SERCOM peripherals
- SPI via SERCOM peripherals
- I2C via SERCOM peripherals
- ADC for analog input
- Timer control for PWM

Key parts of the implementation include:
- Finding pin pad mappings for SERCOM peripherals
- Configuring clocks for peripherals
- Managing interrupts via the External Interrupt Controller (EIC)

Sources: [src/machine/machine_atsamd21.go](). [src/machine/board_feather-m0.go](). [src/machine/board_itsybitsy-m0.go](). [src/machine/board_trinket.go](). [src/machine/board_qtpy.go](). [src/machine/board_xiao.go]().

#### ATSAMD51 (Cortex-M4F)

Similar to the ATSAMD21 but with additional features to support the more powerful ATSAMD51:
- Higher clock speeds
- More SERCOM peripherals
- Enhanced ADC capabilities

Sources: [src/machine/machine_atsamd51.go](). [src/machine/board_wioterminal.go](). [src/machine/board_grandcentral-m4.go]().

#### Nordic nRF

The Nordic nRF implementation supports:
- GPIO with input/output modes and interrupts
- UART communication
- SPI and I2C peripherals
- Flash memory access
- Temperature measurement
- Random number generation

Sources: [src/machine/machine_nrf.go](). [src/machine/board_arduino_nano33.go]().

### RISC-V Implementations

#### FE310 (SiFive)

The SiFive FE310 implementation includes:
- GPIO control
- UART via the UART0 peripheral
- SPI via the QSPI controller
- I2C communication

Sources: [src/machine/machine_fe310.go](). [src/machine/board_hifive1b.go]().

#### K210 (Kendryte)

The Kendryte K210 implementation provides:
- GPIO with the Field Programmable IO Array (FPIOA)
- UART, SPI, and I2C interfaces
- Interrupt handling

Sources: [src/machine/machine_k210.go]().

### ESP Implementations

#### ESP32

The ESP32 implementation includes:
- GPIO pin control through GPIO matrix routing
- UART via the UART0/UART1/UART2 peripherals
- SPI communication
- I2C interface

Sources: [src/machine/machine_esp32.go](). [src/machine/machine_esp32c3_spi.go]().

#### ESP8266

The ESP8266 implementation supports:
- GPIO pin control
- UART communication
- Basic SPI and I2C functionality

Sources: [src/machine/machine_esp8266.go]().

### Generic Implementation

For non-baremetal environments (such as simulations or WebAssembly), TinyGo provides a generic implementation that forwards hardware requests to the host environment:

- Calls out to external functions for GPIO operations
- Simulates UART, SPI, I2C, and other peripherals
- Supports testing and development on non-embedded platforms

Sources: [src/machine/machine_generic.go]().

## Board Support

Board-specific files define the mapping between logical pin names and physical pins for specific development boards:

```mermaid
flowchart TB
    subgraph "Board Support Example (Arduino Nano 33 IoT)"
        LogicalPins["Logical Pin Names
        - D2, D3, D4, ...
        - A0, A1, A2, ...
        - LED, RX0, TX1
        - SDA_PIN, SCL_PIN
        - SPI0_SCK_PIN, ..."]
        
        PhysicalPins["Physical Pin Assignments
        - D2 = PB10
        - D3 = PB11
        - A0 = PA02
        - LED = PA17
        - SDA_PIN = A4
        - SCL_PIN = A5
        - etc."]
        
        Peripherals["Peripheral Definitions
        - UART1 (NINA-W102)
        - UART2 (TX/RX pins)
        - SPI0 (main SPI bus)
        - SPI1 (NINA SPI)
        - I2C0"]
        
        LogicalPins --> PhysicalPins
        PhysicalPins --> Peripherals
    end
```

Board-specific files typically define:
1. The mapping between logical pin names (D0, A0, LED, etc.) and physical pins
2. Default pins for peripherals (UART, SPI, I2C)
3. Special hardware configurations (like WiFi modules, LEDs, buttons)
4. USB identifiers for boards with USB capability

Sources: [src/machine/board_arduino_nano33.go](). [src/machine/board_feather-m0.go](). [src/machine/board_itsybitsy-m0.go](). [src/machine/board_circuitplay_express.go]().

## Using the HAL

Here's how to use various components of the HAL in your TinyGo code:

### GPIO Operations

```go
// Configure a pin for output
led := machine.LED
led.Configure(machine.PinConfig{Mode: machine.PinOutput})

// Set a pin high or low
led.Set(true)  // high
led.Set(false) // low

// Configure a pin for input
button := machine.BUTTON
button.Configure(machine.PinConfig{Mode: machine.PinInputPullup})

// Read the state of a pin
if button.Get() {
    // Button is pressed
}

// Set up an interrupt
button.SetInterrupt(machine.PinFalling, func(p machine.Pin) {
    // This will be called when the button is pressed
})
```

### UART Communication

```go
// Configure UART
uart := machine.UART1
uart.Configure(machine.UARTConfig{
    BaudRate: 115200,
})

// Write data
uart.Write([]byte("Hello, TinyGo!"))

// Read data
buf := make([]byte, 64)
n, _ := uart.Read(buf)
```

### SPI Communication

```go
// Configure SPI
spi := machine.SPI0
spi.Configure(machine.SPIConfig{
    Frequency: 4000000, // 4MHz
    SCK:       machine.SPI0_SCK_PIN,
    SDO:       machine.SPI0_SDO_PIN,
    SDI:       machine.SPI0_SDI_PIN,
})

// Transfer a byte
received, _ := spi.Transfer(0x42)

// Transfer multiple bytes
tx := []byte{0x01, 0x02, 0x03}
rx := make([]byte, len(tx))
spi.Tx(tx, rx)
```

### I2C Communication

```go
// Configure I2C
i2c := machine.I2C0
i2c.Configure(machine.I2CConfig{
    Frequency: 400000, // 400KHz
})

// Communicate with a device
addr := uint16(0x42)
tx := []byte{0x01, 0x02}
rx := make([]byte, 2)
i2c.Tx(addr, tx, rx)
```

### ADC Reading

```go
// Configure ADC
adc := machine.ADC{Pin: machine.A0}
adc.Configure(machine.ADCConfig{})

// Read analog value
value := adc.Get()
```

Sources: [src/machine/machine_atsamd21.go](). [src/machine/machine_nrf.go](). [src/machine/machine_esp32.go]().

## Platform-Specific Hardware Access

While the HAL provides a consistent interface across platforms, you can also access platform-specific features when needed:

```go
// Example for Nordic nRF chips: reading temperature
temp := machine.ReadTemperature()

// Example for ESP32: configuring a pin with the GPIO matrix
pin := machine.GPIO16
pin.configure(config, signal) // Lower-level configure function

// Example for K210: setting FPIOA function
pin := machine.Pin(10)
pin.SetFPIOAFunction(machine.FUNC_GPIOHS10)
```

Sources: [src/machine/machine_nrf.go:345-354](). [src/machine/machine_esp32.go:85-141](). [src/machine/machine_k210.go:69-77]().

## Extending the HAL

When adding support for new hardware, the HAL needs to be extended in several ways:

1. **Platform Support**: Implement the common interfaces for the new microcontroller family
2. **Board Definitions**: Create board-specific files mapping logical pins to physical pins
3. **Register Definitions**: Ensure proper register definitions are available in the `device` package

The modular architecture of the HAL makes it relatively straightforward to add support for new hardware by following the patterns established in existing implementations.

## Summary

The Hardware Abstraction Layer in TinyGo provides a consistent interface for interacting with hardware peripherals across different microcontrollers and platforms. It enables developers to write portable code that can run on a wide range of supported hardware while taking advantage of platform-specific features when needed.

The HAL is implemented in the `machine` package and follows a layered approach, with common interfaces, platform-specific implementations, and board-specific definitions working together to provide hardware abstraction. This architecture makes TinyGo code highly portable while still maintaining efficient use of hardware resources.

---

# Page: Pin and GPIO Management

# Pin and GPIO Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/machine/board_arduino_mkrwifi1010.go](src/machine/board_arduino_mkrwifi1010.go)
- [src/machine/board_arduino_nano33.go](src/machine/board_arduino_nano33.go)
- [src/machine/board_circuitplay_express.go](src/machine/board_circuitplay_express.go)
- [src/machine/board_fe310.go](src/machine/board_fe310.go)
- [src/machine/board_feather-m0.go](src/machine/board_feather-m0.go)
- [src/machine/board_grandcentral-m4.go](src/machine/board_grandcentral-m4.go)
- [src/machine/board_hifive1b.go](src/machine/board_hifive1b.go)
- [src/machine/board_itsybitsy-m0.go](src/machine/board_itsybitsy-m0.go)
- [src/machine/board_p1am-100.go](src/machine/board_p1am-100.go)
- [src/machine/board_qtpy.go](src/machine/board_qtpy.go)
- [src/machine/board_trinket.go](src/machine/board_trinket.go)
- [src/machine/board_wioterminal.go](src/machine/board_wioterminal.go)
- [src/machine/board_xiao.go](src/machine/board_xiao.go)
- [src/machine/machine_atsamd21.go](src/machine/machine_atsamd21.go)
- [src/machine/machine_atsamd51.go](src/machine/machine_atsamd51.go)
- [src/machine/machine_esp32.go](src/machine/machine_esp32.go)
- [src/machine/machine_esp32c3_spi.go](src/machine/machine_esp32c3_spi.go)
- [src/machine/machine_esp8266.go](src/machine/machine_esp8266.go)
- [src/machine/machine_fe310.go](src/machine/machine_fe310.go)
- [src/machine/machine_generic.go](src/machine/machine_generic.go)
- [src/machine/machine_k210.go](src/machine/machine_k210.go)
- [src/machine/machine_nrf.go](src/machine/machine_nrf.go)

</details>



This document explains how TinyGo manages hardware pins and GPIO (General Purpose Input/Output) across various supported microcontroller platforms. It covers the architecture, pin representation, configuration, operations, and platform-specific implementations for GPIO in the TinyGo framework. For information about serial communication protocols that use pins (such as SPI, I2C, UART), see [Communication Protocols (UART, SPI, I2C)](#4.2).

## GPIO Architecture Overview

TinyGo provides a consistent interface for GPIO operations across different microcontroller architectures through its machine package. The architecture follows a layered approach that abstracts hardware-specific implementations.

```mermaid
flowchart TD
    subgraph "Application Code"
        UserCode["User Application"]
    end

    subgraph "Platform Abstraction"
        BoardDefs["Board Definitions\n(e.g., Arduino Nano33)"]
        MachineAPI["Machine API\n(Pin, Configure, Set, Get)"]
    end

    subgraph "Platform Implementation"
        ATSAMImpl["ATSAMD Implementation"]
        NRFImpl["nRF Implementation"]
        ESP32Impl["ESP32 Implementation"]
        RISCVImpl["RISC-V Implementation"]
        OtherImpl["Other MCU Implementations"]
    end

    subgraph "Hardware Layer"
        GPIORegs["GPIO Hardware Registers"]
    end

    UserCode --> BoardDefs
    UserCode --> MachineAPI
    BoardDefs --> MachineAPI
    MachineAPI --> ATSAMImpl
    MachineAPI --> NRFImpl
    MachineAPI --> ESP32Impl
    MachineAPI --> RISCVImpl
    MachineAPI --> OtherImpl
    ATSAMImpl --> GPIORegs
    NRFImpl --> GPIORegs
    ESP32Impl --> GPIORegs
    RISCVImpl --> GPIORegs
    OtherImpl --> GPIORegs
```

Sources: [src/machine/machine_atsamd51.go]()/[src/machine/machine_nrf.go]()/[src/machine/machine_k210.go]()/[src/machine/machine_fe310.go]()/[src/machine/machine_esp32.go]()

## Pin Representation

In TinyGo, hardware pins are represented by the `Pin` type, which is typically an alias for a numeric type (usually `uint8` or similar) representing the pin number in the microcontroller's GPIO system. This representation provides a consistent way to refer to pins across different platforms.

```mermaid
classDiagram
    class Pin {
        +Configure(config PinConfig)
        +Set(high bool)
        +Get() bool
        +Toggle()
        +PortMaskSet() (*uint32, uint32)
        +PortMaskClear() (*uint32, uint32)
        +SetInterrupt(change PinChange, callback func(Pin)) error
    }

    class PinConfig {
        +Mode PinMode
    }

    class PinMode {
        PinInput
        PinOutput
        PinInputPullup
        PinInputPulldown
        PinAnalog
        PinSERCOM
        PinSERCOMAlt
        ...and other platform-specific modes
    }

    class PinChange {
        PinRising
        PinFalling
        PinToggle
    }

    Pin --> PinConfig : uses
    PinConfig --> PinMode : contains
    Pin --> PinChange : uses for interrupts
```

Sources: [src/machine/machine_atsamd51.go:25-51]()/[src/machine/machine_nrf.go:42-46]()/[src/machine/machine_esp32.go:26-31]()

## Board Pin Definitions

Board definition files map user-friendly pin names (like `D0`, `A0`, or `LED`) to the corresponding hardware pins for specific development boards. This allows users to write portable code using common pin names that will work on different boards.

Table: Example of pin definitions from different boards

| Board | LED Pin | UART TX | UART RX | SPI SCK | I2C SDA | I2C SCL |
|-------|---------|---------|---------|---------|---------|---------|
| ItsyBitsy M0 | PA17 (D13) | PA10 (D1) | PA11 (D0) | PB11 | PA22 | PA23 |
| Arduino Nano33 | PA17 (D13) | PB22 | PB23 | PA17 (D13) | A4 | A5 |
| Feather M0 | D13 | D10 | D11 | PB11 | PA22 | PA23 |
| Circuit Playground Express | D13 | PB08 | PB09 | PA21 | PB02 | PB03 |

Sources: [src/machine/board_itsybitsy-m0.go:9-24]()/[src/machine/board_arduino_nano33.go:11-47]()/[src/machine/board_feather-m0.go:9-35]()/[src/machine/board_circuitplay_express.go:8-94]()

## Pin Configuration

Pins must be configured before use to set their direction (input/output), pull-up/pull-down resistors, and other options. This is done using the `Configure` method with a `PinConfig` structure.

The available pin modes vary by platform but typically include:

- `PinInput`: Configure pin as input
- `PinOutput`: Configure pin as output
- `PinInputPullup`: Input with internal pull-up resistor enabled
- `PinInputPulldown`: Input with internal pull-down resistor enabled
- Platform-specific modes like `PinAnalog`, `PinSERCOM`, etc.

Example of pin configuration across platforms:

```mermaid
flowchart LR
    subgraph "Pin Configuration"
        direction TB
        PinConfig["PinConfig{Mode: ...}"]
        Configure["pin.Configure()"]
        
        PinConfig --> Configure
    end

    subgraph "ATSAMD51"
        direction TB
        SAMDConfigure["Configure():565-650"]
        SAMDPort["PORT.GROUP[group]"]
        SAMDPinCfg["setPinCfg()"]
        SAMDPMux["setPMux()"]
        
        SAMDConfigure --> SAMDPort
        SAMDConfigure --> SAMDPinCfg
        SAMDConfigure --> SAMDPMux
    end

    subgraph "nRF"
        direction TB
        NRFConfigure["Configure():62-66"]
        NRFPinCNF["PIN_CNF[pin].Set()"]
        
        NRFConfigure --> NRFPinCNF
    end

    subgraph "ESP32"
        direction TB
        ESPConfigure["Configure():72-141"]
        ESPMux["mux().Set()"]
        ESPEnable["GPIO.ENABLE_W1TS/TC.Set()"]
        ESPFunc["outFunc().Set()"]
        
        ESPConfigure --> ESPMux
        ESPConfigure --> ESPEnable
        ESPConfigure --> ESPFunc
    end

    Configure --> SAMDConfigure
    Configure --> NRFConfigure
    Configure --> ESPConfigure
```

Sources: [src/machine/machine_atsamd51.go:564-650]()/[src/machine/machine_nrf.go:62-66]()/[src/machine/machine_esp32.go:72-141]()

## GPIO Operations

TinyGo provides a consistent API for basic GPIO operations across all platforms:

### Setting Pin State

The `Set` method sets a pin high (true) or low (false):

```
pin.Set(true)  // Set pin high
pin.Set(false) // Set pin low
```

Implementation details vary by platform but typically involve writing to specific GPIO registers:

- ATSAMD51: Uses `PORT.GROUP[group].OUTSET/OUTCLR`
- nRF: Uses `port.OUTSET/OUTCLR`
- ESP32: Uses `GPIO.OUT_W1TS/OUT_W1TC`

### Reading Pin State

The `Get` method returns the current state of a pin (high/low):

```
value := pin.Get() // Returns true if pin is high, false if low
```

Implementation varies by platform:
- ATSAMD51: Reads from `PORT.GROUP[group].IN`
- nRF: Reads from `port.IN`
- ESP32: Reads from `GPIO.IN/IN1`

### Toggling Pins

Some platforms provide a `Toggle` method to switch a pin's state:

```
pin.Toggle() // Changes pin from high to low or low to high
```

### Port Masking for Bit-Banging

For efficient bit-banging operations, TinyGo provides `PortMaskSet` and `PortMaskClear` methods that return pointers to registers and masks for directly setting or clearing pins:

```
reg, mask := pin.PortMaskSet()
*reg = mask  // Set the pin high

reg, mask = pin.PortMaskClear()
*reg = mask  // Set the pin low
```

Sources: [src/machine/machine_atsamd51.go:525-562]()/[src/machine/machine_nrf.go:68-91]()/[src/machine/machine_esp32.go:155-209]()

## Interrupt Handling

TinyGo supports pin change interrupts on most platforms, allowing code to respond to changes in pin state (rising edge, falling edge, or both).

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Pin as "Pin Object"
    participant Interrupt as "Interrupt Subsystem"
    participant Handler as "Interrupt Handler"
    participant HW as "Hardware GPIO"
    
    App->>Pin: SetInterrupt(PinRising, callback)
    Pin->>Interrupt: Register interrupt for pin
    Pin->>HW: Configure pin for interrupt detection
    Note over HW: Pin state changes (rising edge)
    HW->>Interrupt: Trigger interrupt
    Interrupt->>Handler: Execute handler function
    Handler->>App: Call registered callback
```

The `SetInterrupt` method registers a callback function to be called when a pin changes state:

```
pin.SetInterrupt(machine.PinRising, func(p machine.Pin) {
    // Interrupt handler code
})
```

The implementation varies significantly by platform:

- ATSAMD51: Uses the External Interrupt Controller (EIC)
- nRF: Uses the GPIOTE (GPIO Tasks and Events) peripheral
- ESP32: Uses GPIO matrix and interrupt system
- K210: Uses dedicated GPIO interrupts per pin

Sources: [src/machine/machine_atsamd51.go:367-523]()/[src/machine/machine_nrf.go:100-158]()/[src/machine/machine_k210.go:182-341]()

## Platform-Specific Considerations

### ATSAMD21/ATSAMD51 (ARM Cortex-M0+/M4)

- Organizes pins into port groups (PORT A, PORT B, etc.)
- Uses complex pin function mapping for peripherals
- Pin configuration involves both PINCFG and PMUX registers
- Has a mapping system for special functions (SERCOM, etc.)

### nRF (Nordic Semiconductor)

- Simpler GPIO structure
- Direct register access for pin operations
- Efficient interrupt handling through GPIOTE

### ESP32/ESP8266

- Uses a GPIO matrix for flexible pin routing
- Peripheral function selection through special registers
- Pin operations involve setting/clearing specific bits in registers

### RISC-V (FE310/K210)

- Different approaches to pin configuration
- GPIO operations through memory-mapped registers
- Some have dedicated interrupt handlers per pin

Sources: [src/machine/machine_atsamd51.go]()/[src/machine/machine_atsamd21.go]()/[src/machine/machine_nrf.go]()/[src/machine/machine_esp32.go]()/[src/machine/machine_k210.go]()/[src/machine/machine_fe310.go]()

## Using GPIO in TinyGo Programs

Here's a typical pattern for using GPIO in TinyGo programs:

1. Define the pin you want to use (often using board-specific constants)
2. Configure the pin with the desired mode
3. Perform operations on the pin

Example for controlling an LED:

```go
package main

import (
    "machine"
    "time"
)

func main() {
    led := machine.LED // Most boards define this constant
    led.Configure(machine.PinConfig{Mode: machine.PinOutput})
    
    for {
        led.Set(true)
        time.Sleep(time.Millisecond * 500)
        led.Set(false)
        time.Sleep(time.Millisecond * 500)
    }
}
```

Example for reading a button with interrupt:

```go
package main

import (
    "machine"
    "time"
)

func main() {
    button := machine.D2
    led := machine.LED
    
    button.Configure(machine.PinConfig{Mode: machine.PinInputPullup})
    led.Configure(machine.PinConfig{Mode: machine.PinOutput})
    
    button.SetInterrupt(machine.PinFalling, func(p machine.Pin) {
        led.Toggle()
    })
    
    for {
        time.Sleep(time.Hour)
    }
}
```

## Conclusion

TinyGo's GPIO system provides a consistent abstraction over different hardware platforms, allowing portable code to be written for various microcontrollers. The key components are:

1. The `Pin` type for representing hardware pins
2. The `Configure` method for setting pin modes
3. The `Set` and `Get` methods for basic GPIO operations
4. The `SetInterrupt` method for handling pin change events

Platform-specific implementations handle the details of interacting with the hardware, while board definitions provide user-friendly pin mappings. This architecture allows TinyGo to support a wide range of microcontrollers while maintaining a consistent API for developers.

---

# Page: Communication Protocols (UART, SPI, I2C)

# Communication Protocols (UART, SPI, I2C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/machine/board_arduino_mkrwifi1010.go](src/machine/board_arduino_mkrwifi1010.go)
- [src/machine/board_arduino_nano33.go](src/machine/board_arduino_nano33.go)
- [src/machine/board_circuitplay_express.go](src/machine/board_circuitplay_express.go)
- [src/machine/board_fe310.go](src/machine/board_fe310.go)
- [src/machine/board_feather-m0.go](src/machine/board_feather-m0.go)
- [src/machine/board_grandcentral-m4.go](src/machine/board_grandcentral-m4.go)
- [src/machine/board_hifive1b.go](src/machine/board_hifive1b.go)
- [src/machine/board_itsybitsy-m0.go](src/machine/board_itsybitsy-m0.go)
- [src/machine/board_p1am-100.go](src/machine/board_p1am-100.go)
- [src/machine/board_qtpy.go](src/machine/board_qtpy.go)
- [src/machine/board_trinket.go](src/machine/board_trinket.go)
- [src/machine/board_wioterminal.go](src/machine/board_wioterminal.go)
- [src/machine/board_xiao.go](src/machine/board_xiao.go)
- [src/machine/machine_atsamd21.go](src/machine/machine_atsamd21.go)
- [src/machine/machine_atsamd51.go](src/machine/machine_atsamd51.go)
- [src/machine/machine_esp32.go](src/machine/machine_esp32.go)
- [src/machine/machine_esp32c3_spi.go](src/machine/machine_esp32c3_spi.go)
- [src/machine/machine_esp8266.go](src/machine/machine_esp8266.go)
- [src/machine/machine_fe310.go](src/machine/machine_fe310.go)
- [src/machine/machine_generic.go](src/machine/machine_generic.go)
- [src/machine/machine_k210.go](src/machine/machine_k210.go)
- [src/machine/machine_nrf.go](src/machine/machine_nrf.go)

</details>



This page documents the implementation and usage of common communication protocols (UART, SPI, I2C) in TinyGo. These protocols form the foundation for connecting microcontrollers to various peripherals, sensors, and other devices.

For information about interrupt handling, which is closely related to communication protocols, see [Interrupt Handling](#4.3).

## Overview

TinyGo provides hardware abstraction layers for three primary communication protocols:

1. **UART** (Universal Asynchronous Receiver/Transmitter): Serial communication for point-to-point connections
2. **SPI** (Serial Peripheral Interface): Synchronous communication for connecting to multiple devices
3. **I2C** (Inter-Integrated Circuit): Two-wire synchronous communication for connecting multiple devices

Each protocol is implemented as a common interface with platform-specific implementations to handle the differences between microcontrollers.

```mermaid
flowchart TD
    User["Application Code"] --> Communication["Communication Protocols"]
    
    subgraph Communication["Communication Protocols"]
        UART["UART Interface"] 
        SPI["SPI Interface"]
        I2C["I2C Interface"]
    end
    
    Communication --> HAL["Hardware Abstraction Layer"]
    
    subgraph HAL["Hardware Abstraction Layer"]
        ATSAMD["ATSAMD21/51 Implementation"]
        NRF["nRF Implementation"]
        ESP["ESP32 Implementation"]
        Riscv["RISC-V Implementation"]
        Other["Other MCUs"]
    end
    
    HAL --> Hardware["Hardware Peripherals"]
```

Sources: [src/machine/machine_atsamd21.go], [src/machine/machine_atsamd51.go], [src/machine/machine_nrf.go], [src/machine/machine_esp32.go], [src/machine/machine_fe310.go]

## Common Design Patterns

All three protocols follow similar design patterns:

1. A struct representing the peripheral
2. A configuration struct for setup options
3. Methods for initializing, transmitting, and receiving data
4. Board-specific pin definitions

```mermaid
classDiagram
    class UART {
        +Buffer *RingBuffer
        +Bus *peripheral_specific_type
        +Configure(config UARTConfig) error
        +writeByte(c byte) error
        +Receive(data byte)
    }
    
    class SPI {
        +Bus *peripheral_specific_type
        +Configure(config SPIConfig) error
        +Transfer(w byte) (byte, error)
        +Tx(w, r []byte) error
    }
    
    class I2C {
        +Bus *peripheral_specific_type
        +Configure(config I2CConfig) error
        +Tx(addr uint16, w, r []byte) error
    }
    
    class UARTConfig {
        +BaudRate uint32
        +TX Pin
        +RX Pin
        +RTS Pin
        +CTS Pin
    }
    
    class SPIConfig {
        +Frequency uint32
        +SCK Pin
        +SDO Pin
        +SDI Pin
        +LSBFirst bool
        +Mode uint8
    }
    
    class I2CConfig {
        +Frequency uint32
        +SCL Pin
        +SDA Pin
    }
    
    UART -- UARTConfig
    SPI -- SPIConfig
    I2C -- I2CConfig
```

Sources: [src/machine/machine_atsamd21.go:504-516], [src/machine/machine_atsamd21.go:672-684], [src/machine/machine_atsamd21.go:678-704], [src/machine/machine_nrf.go:161-169], [src/machine/machine_nrf.go:236-243], [src/machine/machine_esp32.go:294-308]

## UART Implementation

UART (Universal Asynchronous Receiver/Transmitter) provides asynchronous serial communication between devices.

### Structure

The UART implementation consists of a `UART` struct that contains:

- `Buffer`: A ring buffer for receiving data
- `Bus`: A pointer to the hardware peripheral
- `SERCOM` (on SAMD devices): The SERCOM number
- `Interrupt`: An interrupt for handling reception

### Configuration

UART is configured using a `UARTConfig` struct:

```go
type UARTConfig struct {
    BaudRate uint32 // Communication speed (e.g., 9600, 115200)
    TX       Pin    // Transmit pin
    RX       Pin    // Receive pin
    RTS      Pin    // Request to Send pin (optional)
    CTS      Pin    // Clear to Send pin (optional)
}
```

When configuring UART, pins are mapped to the appropriate hardware peripheral pads:

```mermaid
flowchart LR
    User["User Code"] --> Configure["uart.Configure()"]
    Configure --> FindPins["Find Pin-Pad Mapping"]
    FindPins --> SetPins["Configure Pins"]
    SetPins --> ConfigBus["Configure UART Bus"]
    ConfigBus --> SetBaud["Set Baud Rate"]
    SetBaud --> Enable["Enable TX/RX"]
    Enable --> SetInterrupt["Set RX Interrupt"]
```

Sources: [src/machine/machine_atsamd21.go:517-637], [src/machine/machine_atsamd51.go:967-1064], [src/machine/machine_nrf.go:172-198]

### Data Transmission and Reception

UART data transmission is straightforward, while reception uses an interrupt-driven approach:

1. **Transmission**: Data is written to the TX register when the TX buffer is empty
2. **Reception**: An interrupt handler receives data and places it in a ring buffer

```mermaid
sequenceDiagram
    participant App as Application
    participant UART
    participant HW as Hardware Peripheral
    participant IRQ as Interrupt Handler
    participant Buffer as Ring Buffer
    
    App->>UART: Write(data)
    loop For each byte
        UART->>HW: Wait for TX ready
        UART->>HW: Write byte
    end
    
    HW-->>IRQ: RX interrupt
    IRQ->>HW: Read byte
    IRQ->>Buffer: Store byte
    App->>Buffer: Read()
    Buffer-->>App: Return data
```

Sources: [src/machine/machine_atsamd21.go:653-662], [src/machine/machine_atsamd21.go:666-671], [src/machine/machine_atsamd51.go:1177-1184], [src/machine/machine_nrf.go:215-223]

### Platform-Specific Implementations

UART implementations vary by platform:

1. **SAMD21/51**: Uses SERCOM peripherals with pad mapping
2. **nRF**: Uses dedicated UART peripheral with direct pin assignments
3. **ESP32**: Uses UART peripherals with GPIO matrix routing

Sources: [src/machine/machine_atsamd21.go:504-671], [src/machine/machine_atsamd51.go:967-1184], [src/machine/machine_nrf.go:161-232], [src/machine/machine_esp32.go:294-329]

## SPI Implementation

SPI (Serial Peripheral Interface) enables synchronous serial communication with multiple devices using a master-slave architecture.

### Structure

The SPI implementation consists of an `SPI` struct that contains:
- `Bus`: A pointer to the hardware peripheral

### Configuration

SPI is configured using an `SPIConfig` struct:

```go
type SPIConfig struct {
    Frequency uint32 // Communication speed
    SCK       Pin    // Clock pin
    SDO       Pin    // Data Out (MOSI) pin
    SDI       Pin    // Data In (MISO) pin
    LSBFirst  bool   // LSB first (default is MSB first)
    Mode      uint8  // SPI mode (0-3)
}
```

The configuration process maps pins to the appropriate hardware peripheral and sets up timing, modes, and data format:

```mermaid
flowchart LR
    User["User Code"] --> Configure["spi.Configure()"]
    Configure --> SetPins["Configure Pins"]
    SetPins --> SetClock["Set Clock Frequency"]
    SetClock --> SetMode["Set SPI Mode"]
    SetMode --> SetFormat["Set Data Format"]
    SetFormat --> Enable["Enable SPI"]
```

Sources: [src/machine/machine_atsamd21.go:673-704], [src/machine/machine_fe310.go:142-196], [src/machine/machine_esp32.go:347-425]

### Data Transfer

SPI data transfer can be done in two ways:

1. **Single Byte**: Using the `Transfer` method
2. **Multiple Bytes**: Using the `Tx` method for buffer-based transfers

```mermaid
sequenceDiagram
    participant App as Application
    participant SPI
    participant HW as Hardware Peripheral
    
    Note over App,HW: Single Byte Transfer
    App->>SPI: Transfer(byte)
    SPI->>HW: Write byte
    SPI->>HW: Wait for completion
    HW-->>SPI: Received byte
    SPI-->>App: Return byte
    
    Note over App,HW: Buffer Transfer
    App->>SPI: Tx(txData, rxData)
    loop For each byte
        SPI->>HW: Write byte
        SPI->>HW: Wait for completion
        HW-->>SPI: Read byte to rxData
    end
    SPI-->>App: Complete
```

Sources: [src/machine/machine_atsamd21.go:724-798], [src/machine/machine_fe310.go:199-216], [src/machine/machine_esp32c3_spi.go:359-432]

### Platform-Specific Implementations

SPI implementations vary by platform:

1. **SAMD21/51**: Uses SERCOM peripherals with pad mapping
2. **nRF**: Uses dedicated SPI peripheral with direct pin assignments
3. **ESP32**: Uses dedicated SPI controllers with GPIO matrix routing
4. **RISC-V**: Uses platform-specific SPI interfaces

Sources: [src/machine/machine_atsamd21.go:673-798], [src/machine/machine_fe310.go:126-216], [src/machine/machine_esp32c3_spi.go:48-432]

## I2C Implementation

I2C (Inter-Integrated Circuit) is a two-wire bus used to connect multiple low-speed peripherals.

### Structure

The I2C implementation consists of an `I2C` struct that contains:
- `Bus`: A pointer to the hardware peripheral

### Configuration

I2C is configured using an `I2CConfig` struct:

```go
type I2CConfig struct {
    Frequency uint32 // Communication speed (typically 100KHz or 400KHz)
    SCL       Pin    // Clock pin
    SDA       Pin    // Data pin
}
```

The configuration process maps pins to the appropriate hardware peripheral and sets up timing:

```mermaid
flowchart LR
    User["User Code"] --> Configure["i2c.Configure()"]
    Configure --> FindPins["Find Pin-Pad Mapping"]
    FindPins --> SetPins["Configure Pins"]
    SetPins --> SetBaudRate["Set Baud Rate"]
    SetBaudRate --> Enable["Enable I2C"]
```

Sources: [src/machine/machine_atsamd21.go:704-757], [src/machine/machine_nrf.go:244-285], [src/machine/machine_fe310.go:236-252]

### Data Transmission

I2C combines writing and reading in a single `Tx` method:

```mermaid
sequenceDiagram
    participant App as Application
    participant I2C
    participant HW as Hardware Peripheral
    participant Dev as I2C Device
    
    App->>I2C: Tx(address, writeData, readData)
    
    opt Writing Data
        I2C->>HW: Send START
        I2C->>HW: Send Address (write mode)
        HW-->>I2C: ACK/NACK
        loop For each write byte
            I2C->>HW: Send byte
            HW-->>I2C: ACK/NACK
        end
    end
    
    opt Reading Data
        I2C->>HW: Send START (restart)
        I2C->>HW: Send Address (read mode)
        HW-->>I2C: ACK/NACK
        loop For each read byte
            HW->>Dev: Request byte
            Dev-->>HW: Send byte
            I2C->>HW: Read byte
            
            alt Not last byte
                I2C->>HW: Send ACK
            else Last byte
                I2C->>HW: Send NACK
            end
        end
    end
    
    I2C->>HW: Send STOP
    I2C-->>App: Complete
```

Sources: [src/machine/machine_atsamd21.go:769-846], [src/machine/machine_nrf.go:336-403], [src/machine/machine_fe310.go:272-342]

### Platform-Specific Implementations

I2C implementations vary by platform:

1. **SAMD21/51**: Uses SERCOM peripherals with pad mapping
2. **nRF**: Uses dedicated I2C peripheral (TWI)
3. **ESP32**: Uses dedicated I2C controllers with GPIO matrix routing
4. **RISC-V**: Uses platform-specific I2C interfaces

Sources: [src/machine/machine_atsamd21.go:672-922], [src/machine/machine_nrf.go:235-404], [src/machine/machine_fe310.go:218-370]

## Pin Mapping System

A critical aspect of the communication protocols is the pin mapping system, which maps physical pins to the peripheral functions.

### SAMD21/51 Pin Mapping

SAMD microcontrollers use a sophisticated pin mapping system to route peripherals to pins:

```mermaid
flowchart TD
    Pin["Pin (e.g., PA08)"] --> FindMapping["Find Pin-Pad Mapping"]
    FindMapping --> pinPadMapping["pinPadMapping Table"]
    FindMapping --> Peripheral["SERCOM Peripheral"]
    FindMapping --> PadNumber["Pad Number (0-3)"]
    
    Peripheral --> Configure["Configure Peripheral"]
    PadNumber --> Configure
    Configure --> EnablePin["Enable Pin with Proper Function"]
```

The SAMD pin mapping system uses lookup tables to determine which pins can be used for which functions:

| Pin | SERCOM (Main) | SERCOM (Alt) | Other Functions |
|-----|---------------|--------------|-----------------|
| PA08 | SERCOM0/PAD0 | SERCOM2/PAD0 | ADC, TCC |
| PA09 | SERCOM0/PAD1 | SERCOM2/PAD1 | ADC, TCC |
| ... | ... | ... | ... |

Sources: [src/machine/machine_atsamd21.go:88-137], [src/machine/machine_atsamd21.go:143-175], [src/machine/machine_atsamd51.go:207-273], [src/machine/machine_atsamd51.go:332-366]

### ESP32 Pin Mapping

ESP32 uses a GPIO matrix that allows flexible routing of peripheral functions to pins:

```mermaid
flowchart TD
    Pin["Pin (e.g., GPIO14)"] --> Configure["pin.configure()"]
    Configure --> MuxConfig["Set IO_MUX Configuration"]
    Configure --> Direction["Set Direction (Input/Output)"]
    
    Direction --> Input["Input Mode"]
    Direction --> Output["Output Mode"]
    
    Input --> Signal["Connect to Signal (e.g., UART_RX)"]
    Output --> Signal
    
    Signal --> Matrix["GPIO Matrix"]
    Matrix --> Peripheral["Peripheral Function"]
```

Sources: [src/machine/machine_esp32.go:71-141], [src/machine/machine_esp32c3_spi.go:74-145]

## Board-Specific Definitions

Each board defines its own pin constants for the communication protocols:

### Example: Feather M0

```mermaid
flowchart LR
    Board["Feather M0"] --> UART["UART: D10 (TX), D11 (RX)"]
    Board --> SPI["SPI: PB11 (SCK), PB10 (SDO), PA12 (SDI)"]
    Board --> I2C["I2C: PA22 (SDA), PA23 (SCL)"]
```

Sources: [src/machine/board_feather-m0.go:46-50], [src/machine/board_feather-m0.go:56-60], [src/machine/board_feather-m0.go:66-70]

### Example: Arduino Nano33

```mermaid
flowchart LR
    Board["Arduino Nano33"] --> UART["UART: PA22 (TX), PA23 (RX)"]
    Board --> SPI["SPI: D13 (SCK), D11 (SDO), D12 (SDI)"]
    Board --> I2C["I2C: A4 (SDA), A5 (SCL)"]
```

Sources: [src/machine/board_arduino_nano33.go:54-58], [src/machine/board_arduino_nano33.go:70-74], [src/machine/board_arduino_nano33.go:80-85]

## Usage Examples

### UART Example

```go
// Configure UART with default pins at 115200 baud
uart := machine.UART1
uart.Configure(machine.UARTConfig{
    BaudRate: 115200,
})

// Send data
uart.Write([]byte("Hello, TinyGo!"))

// Read data (assuming buffer has been filled by interrupts)
buffer := make([]byte, 32)
n, _ := uart.Read(buffer)
```

### SPI Example

```go
// Configure SPI with default pins at 4MHz
spi := machine.SPI0
spi.Configure(machine.SPIConfig{
    Frequency: 4000000,
    Mode: 0,
})

// Single byte transfer
response, _ := spi.Transfer(0x42)

// Buffer transfer
txData := []byte{0x01, 0x02, 0x03}
rxData := make([]byte, len(txData))
spi.Tx(txData, rxData)
```

### I2C Example

```go
// Configure I2C with default pins at 100KHz
i2c := machine.I2C0
i2c.Configure(machine.I2CConfig{
    Frequency: 100 * machine.KHz,
})

// Write to register 0x42 on device with address 0x50
writeData := []byte{0x42, 0x10}
i2c.Tx(0x50, writeData, nil)

// Read 2 bytes from register 0x42 on device with address 0x50
registerAddr := []byte{0x42}
readData := make([]byte, 2)
i2c.Tx(0x50, registerAddr, readData)
```

## Cross-Platform Compatibility

While the interfaces are consistent across platforms, there are platform-specific considerations:

- **SAMD21/51**: Uses SERCOM peripherals with complex pin mapping
- **nRF**: Simpler peripheral model with direct pin assignments
- **ESP32**: Uses a GPIO matrix for flexible routing
- **RISC-V**: Various implementations depending on the chip

Creating portable code requires sticking to the common interfaces and using board-specific pin constants.

Sources: [src/machine/machine_atsamd21.go], [src/machine/machine_nrf.go], [src/machine/machine_esp32.go], [src/machine/machine_fe310.go]

---

# Page: Interrupt Handling

# Interrupt Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [compiler/interrupt.go](compiler/interrupt.go)
- [goenv/version.go](goenv/version.go)
- [goenv/version_test.go](goenv/version_test.go)
- [misspell.csv](misspell.csv)
- [src/machine/board_fe310.go](src/machine/board_fe310.go)
- [src/machine/board_hifive1b.go](src/machine/board_hifive1b.go)
- [src/machine/machine_atsamd51.go](src/machine/machine_atsamd51.go)
- [src/machine/machine_esp32.go](src/machine/machine_esp32.go)
- [src/machine/machine_esp32c3_spi.go](src/machine/machine_esp32c3_spi.go)
- [src/machine/machine_esp8266.go](src/machine/machine_esp8266.go)
- [src/machine/machine_fe310.go](src/machine/machine_fe310.go)
- [src/machine/machine_generic.go](src/machine/machine_generic.go)
- [src/machine/machine_k210.go](src/machine/machine_k210.go)
- [src/machine/machine_nrf.go](src/machine/machine_nrf.go)
- [src/runtime/runtime_nrf52840.go](src/runtime/runtime_nrf52840.go)
- [transform/interrupt.go](transform/interrupt.go)
- [transform/interrupt_test.go](transform/interrupt_test.go)

</details>



This page documents TinyGo's interrupt handling system, which enables microcontroller applications to respond to hardware events. The interrupt system bridges the gap between Go's high-level programming model and the low-level hardware interrupts used in embedded systems.

For information about communication protocols like UART, SPI, and I2C, see [Communication Protocols (UART, SPI, I2C)](#4.2).

## Overview of Interrupt Handling

TinyGo's interrupt handling system allows you to write interrupt service routines (ISRs) in idiomatic Go code. At compile time, these routines are transformed into efficient, low-level interrupt handlers suitable for constrained embedded environments.

The system consists of several components:
1. A user-facing API provided by the `runtime/interrupt` package
2. A compiler transformation phase that lowers high-level interrupts to hardware-specific implementations
3. Platform-specific implementations in the `machine` package

```mermaid
flowchart TD
    subgraph "User Code"
        UserCode["User Application Code"]
        UserCode --> |"interrupt.New(id, handler)"| InterruptObj
        InterruptObj["interrupt.Interrupt object"]
    end

    subgraph "Compiler & Transformation"
        InterruptObj --> |"compilation"| InterruptHandle["runtime/interrupt.handle"]
        InterruptHandle --> |"LowerInterrupts() transform"| HardwareHandler["Hardware-specific interrupt handler"]
    end

    subgraph "Hardware Abstraction"
        HardwareHandler --> |"registers with"| HardwareVectoring["Hardware interrupt controller"]
        HardwareVectoring --> |"triggers"| UserHandler["User's handler function"]
    end

    subgraph "Hardware" 
        ExternalEvent["Physical event (pin change, timer, etc.)"]
        ExternalEvent --> |"triggers"| HardwareVectoring
    end
```

Sources: [compiler/interrupt.go:1-97](), [transform/interrupt.go:1-166]()

## Using Interrupts in TinyGo

### Basic Interrupt Creation

To create an interrupt handler in TinyGo, use the `interrupt.New` function:

```go
import "runtime/interrupt"

// Create and enable an interrupt
intr := interrupt.New(interruptID, func(interrupt.Interrupt) {
    // Handler code here
})
intr.Enable()
```

The `interruptID` is platform-specific and corresponds to hardware interrupt numbers defined in the device register files.

Sources: [compiler/interrupt.go:16-97]()

### Pin Change Interrupts

For GPIO pins, the `machine` package provides a convenient `SetInterrupt` method:

```go
import "machine"

// Configure pin as input with pull-up
pin.Configure(machine.PinConfig{Mode: machine.PinInputPullup})

// Set interrupt handler for falling edge
pin.SetInterrupt(machine.PinFalling, func(p machine.Pin) {
    // Handler code runs when pin changes from high to low
})
```

The available pin change types depend on the hardware platform but typically include:

| Pin Change Type | Description |
|-----------------|-------------|
| `PinRising`     | Triggers on low-to-high transition |
| `PinFalling`    | Triggers on high-to-low transition |
| `PinToggle`     | Triggers on any state change |

Sources: [src/machine/machine_atsamd51.go:56-523](), [src/machine/machine_nrf.go:49-158](), [src/machine/machine_k210.go:20-341]()

## Interrupt Architecture

TinyGo implements a two-phase approach to interrupts:

1. **Compilation Phase**: Creates abstract interrupt objects that store the handler function and interrupt ID
2. **Transformation Phase**: Lowers these abstractions to hardware-specific implementations

```mermaid
flowchart TD
    subgraph "Compilation Phase"
        InterruptNew["interrupt.New(id, handler)"] --> GlobalVar["Create global var of type runtime/interrupt.handle"]
        GlobalVar --> StoreData["Store interrupt ID and handler function"]
    end

    subgraph "Transformation Phase"
        StoreData --> CollectHandles["Collect interrupt handle objects"]
        CollectHandles --> GenHandlers["Generate hardware-specific handlers"]
        GenHandles --> ReplaceCall["Replace calls to runtime/interrupt.callHandlers"]
        ReplaceCall --> OptimizeOut["Remove unused handlers"]
    end

    subgraph "Hardware Interaction"
        OptimizeOut --> RegisterHandler["Register handler with interrupt controller"]
        RegisterHandler --> WaitForEvent["Wait for interrupt event"]
        WaitForEvent --> ExecuteHandler["Execute user handler function"]
    end
```

Sources: [compiler/interrupt.go:16-97](), [transform/interrupt.go:10-162]()

### Compilation Process

During compilation, the `createInterruptGlobal` function in the compiler creates a global variable of type `runtime/interrupt.handle` with:
- The interrupt ID (must be a compile-time constant)
- The handler function (must be a constant function value)
- Debug information if available

Sources: [compiler/interrupt.go:16-97]()

### Transformation Process

The `LowerInterrupts` transformation:
1. Collects all interrupt handle objects that couldn't be optimized away
2. Replaces calls to `runtime/interrupt.callHandlers` with actual handler calls
3. Removes unused handlers
4. Optimizes the final code for the target platform

Sources: [transform/interrupt.go:10-162](), [transform/interrupt_test.go:1-22]()

## Platform-Specific Implementations

TinyGo supports interrupts on multiple microcontroller families, each with their own implementation. This section covers the major differences between platforms.

```mermaid
flowchart TD
    subgraph "Common Interface"
        SetInterrupt["Pin.SetInterrupt(change, callback)"]
    end

    subgraph "Platform-Specific Implementations"
        ATSAMD51["ATSAMD51 (EIC)"]
        NRF["Nordic nRF (GPIOTE)"]
        K210["Kendryte K210 (GPIOHS)"]
        ESP32["ESP32 (GPIO Matrix)"]
    end

    SetInterrupt --> ATSAMD51
    SetInterrupt --> NRF
    SetInterrupt --> K210
    SetInterrupt --> ESP32

    subgraph "Interrupt Controller Configuration"
        ATSAMD51 --> |"configures"| EIC["External Interrupt Controller"]
        NRF --> |"configures"| GPIOTE["GPIO Tasks and Events"]
        K210 --> |"configures"| GPIOHS["High-Speed GPIO"]
        ESP32 --> |"configures"| GPIOMatrix["GPIO Interrupt Matrix"]
    end

    subgraph "Hardware Event Processing"
        EIC --> |"triggers"| ATCallback["Callback execution"]
        GPIOTE --> |"triggers"| NRFCallback["Callback execution"]
        GPIOHS --> |"triggers"| K210Callback["Callback execution"]
        GPIOMatrix --> |"triggers"| ESPCallback["Callback execution"]
    end
```

Sources: [src/machine/machine_atsamd51.go:367-523](), [src/machine/machine_nrf.go:100-158](), [src/machine/machine_k210.go:182-341](), [src/machine/machine_esp32.go:1-462]()

### ARM (ATSAMD51)

On ARM Cortex-M microcontrollers like the ATSAMD51:
- Uses the External Interrupt Controller (EIC)
- Maps pins to EIC channels (EXTINT values)
- Configures the sense mode (rising, falling, or both)
- Uses the NVIC (Nested Vectored Interrupt Controller) to manage priorities

Key features:
- Supports up to 16 external interrupt channels
- Can handle multiple pins sharing the same EIC channel
- Interrupt handlers run at configurable priority levels

Sources: [src/machine/machine_atsamd51.go:367-523]()

### Nordic nRF

On Nordic nRF microcontrollers:
- Uses GPIOTE (GPIO Tasks and Events) controller
- Configures the polarity (rising, falling, or toggle)
- Maps pins to GPIOTE channels

Key features:
- Limited number of GPIOTE channels (typically 8)
- Can only configure one pin per channel
- Prevents multiple pins from sharing the same channel

Sources: [src/machine/machine_nrf.go:100-158](), [src/runtime/runtime_nrf52840.go:50-65]()

### Kendryte K210

On K210 RISC-V microcontrollers:
- Uses GPIOHS (High-Speed GPIO) controller
- Each pin has a dedicated interrupt vector
- Configures the edge sensitivity (rising, falling, or both)

Key features:
- Up to 32 individual GPIO interrupts
- More direct mapping between pins and interrupts
- More complex implementation to handle the large number of interrupt vectors

Sources: [src/machine/machine_k210.go:182-341]()

## Best Practices and Limitations

### Interrupt Safety

Interrupt handlers in TinyGo have some important limitations:

1. **No Goroutines**: You cannot start a new goroutine in an interrupt handler
2. **No Blocking**: You cannot use channel operations or other blocking calls
3. **No Defer**: The `defer` statement cannot be used in interrupt handlers
4. **Minimal Processing**: Keep interrupt handlers short and fast

### Performance Considerations

For best performance:

1. **Minimize Work**: Do minimal processing in the interrupt handler itself
2. **Use Flag Variables**: Set flags or variables that are checked in the main loop
3. **Consider Buffers**: Use ring buffers for transferring data from interrupt handlers to the main program
4. **Configure Priorities**: Set appropriate priorities for time-critical interrupts

Sources: [src/runtime/runtime_nrf52840.go:1-150]()

### Common Usage Patterns

The most common patterns for using interrupts in TinyGo:

1. **Pin Change Monitoring**: Detecting external input signals
   ```go
   button.SetInterrupt(machine.PinFalling, func(p machine.Pin) {
       buttonPressed = true
   })
   ```

2. **Timer-Based Operations**: Performing periodic tasks
   ```go
   timer := interrupt.New(deviceTimerInterrupt, func(interrupt.Interrupt) {
       counter++
   })
   ```

3. **Communication Events**: Handling UART, SPI, or I2C events
   ```go
   // UART receive handling (simplified pseudocode)
   uart.Configure(machine.UARTConfig{...})
   // The UART driver internally registers an interrupt for data reception
   ```

## Example: Pin Interrupt

Here's a complete example that demonstrates handling a button press via an interrupt:

```go
package main

import (
    "machine"
    "time"
)

var buttonPressed bool

func main() {
    // Configure LED
    led := machine.LED
    led.Configure(machine.PinConfig{Mode: machine.PinOutput})
    
    // Configure button with pull-up
    button := machine.BUTTON
    button.Configure(machine.PinConfig{Mode: machine.PinInputPullup})
    
    // Set up interrupt on falling edge (button press)
    button.SetInterrupt(machine.PinFalling, func(p machine.Pin) {
        buttonPressed = true
    })
    
    for {
        if buttonPressed {
            // Button was pressed, toggle LED
            led.Set(!led.Get())
            buttonPressed = false
            
            // Debounce
            time.Sleep(50 * time.Millisecond)
        }
        
        // Can do other tasks here, interrupt will set buttonPressed
        time.Sleep(10 * time.Millisecond)
    }
}
```

## Debugging Interrupt Issues

If you encounter issues with interrupts:

1. **Check Error Returns**: Always check the error returned by `SetInterrupt`
2. **Verify Pin Configuration**: Ensure pins are configured correctly before setting interrupts
3. **Monitor Priorities**: Check for priority conflicts between interrupts
4. **Simplified Test**: Try a minimal test case to isolate the issue
5. **Hardware Datasheet**: Consult the microcontroller datasheet for specific limitations

## Summary

TinyGo's interrupt system provides a powerful way to handle hardware events while maintaining an idiomatic Go programming style. The system automatically performs the necessary transformations to map high-level Go code to efficient low-level interrupt handlers.

By understanding both the common API and the platform-specific implementations, you can write portable code that takes advantage of hardware interrupts across different microcontroller families.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/llvm.yml](.github/workflows/llvm.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [GNUmakefile](GNUmakefile)
- [README.md](README.md)
- [builder/builtins.go](builder/builtins.go)
- [builder/commands.go](builder/commands.go)
- [builder/config.go](builder/config.go)
- [builder/error.go](builder/error.go)
- [builder/mingw-w64.go](builder/mingw-w64.go)
- [builder/musl.go](builder/musl.go)
- [builder/picolibc.go](builder/picolibc.go)
- [builder/tools.go](builder/tools.go)
- [compiler/syscall.go](compiler/syscall.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [lib/picolibc-stdio.c](lib/picolibc-stdio.c)
- [src/runtime/debug/debug.go](src/runtime/debug/debug.go)
- [testdata/errors/linker-flashoverflow.go](testdata/errors/linker-flashoverflow.go)
- [testdata/errors/linker-ramoverflow.go](testdata/errors/linker-ramoverflow.go)
- [testdata/errors/linker-undefined.go](testdata/errors/linker-undefined.go)

</details>



The TinyGo build system is responsible for compiling the TinyGo compiler, its dependencies, libraries, and toolchain. It orchestrates the entire build process from fetching source code to producing installable binaries for various platforms and targets. This document explains the architecture and components of the build system, and how they work together to create TinyGo.

For information about the compiler's internal architecture and how the code is transformed, see [Compiler Architecture](#2).

## Architecture Overview

TinyGo's build system is primarily implemented using GNU Make, with supporting code in Go. The build system handles various aspects including LLVM integration, library management, cross-compilation support, and device-specific code generation.

Diagram: Build System Architecture
```mermaid
graph TD
    User["User"] -->|"make tinygo"| Makefile["GNUmakefile"]
    
    Makefile --> LLVM["LLVM Build"]
    Makefile --> Libraries["Libraries"]
    Makefile --> TinyGo["TinyGo Compiler"]
    Makefile --> Tests["Tests"]
    
    LLVM --> LLVMSource["Fetch LLVM Source"]
    LLVM --> LLVMBuild["Build LLVM/Clang/LLD"]
    
    Libraries --> CompilerRT["compiler-rt"]
    Libraries --> Picolibc["picolibc"]
    Libraries --> WASILibc["wasi-libc"]
    Libraries --> MinGW["MinGW-w64"]
    Libraries --> Musl["musl"]
    
    TinyGo --> GenDevice["Generate Device Code"]
    TinyGo --> BuildCompiler["Build Compiler"]
    
    Tests --> UnitTests["Unit Tests"]
    Tests --> StdlibTests["Standard Library Tests"]
    Tests --> SmokeTests["Smoke Tests"]
```

Sources: [GNUmakefile], [.github/workflows/linux.yml], [.github/workflows/windows.yml], [.github/workflows/build-macos.yml]

## Build Process

The TinyGo build process consists of several steps, managed by the GNUmakefile. The process is designed to handle different operating systems, architectures, and target platforms.

Diagram: Build Process Flow
```mermaid
flowchart TD
    Start["Start Build"] --> LLVMSource["Fetch LLVM Source\nmake llvm-source"]
    LLVMSource --> LLVMBuild["Build LLVM/Clang/LLD\nmake llvm-build"]
    LLVMBuild --> Binaryen["Build Binaryen\nmake binaryen"]
    Binaryen --> WASILibc["Build wasi-libc\nmake wasi-libc"]
    WASILibc --> GenDevice["Generate Device Code\nmake gen-device"]
    GenDevice --> BuildTinyGo["Build TinyGo Compiler\nmake tinygo"]
    BuildTinyGo --> Tests["Run Tests\nmake test"]
    Tests --> Release["Create Release Artifacts\nmake release"]
```

Sources: [GNUmakefile:3-10], [GNUmakefile:293-297]

### Prerequisites

To build TinyGo, you need:

- Go 1.19-1.24 (supported version range)
- Git (for submodules)
- CMake and Ninja (for LLVM build)
- Python 3 (for LLVM build scripts)
- Appropriate C/C++ toolchain for your platform

### Main Build Commands

| Command | Description |
|---------|-------------|
| `make` or `make all` | Build the TinyGo compiler |
| `make llvm-source` | Fetch LLVM source code |
| `make llvm-build` | Build LLVM, Clang, and LLD |
| `make binaryen` | Build Binaryen WebAssembly optimizer |
| `make wasi-libc` | Build wasi-libc sysroot |
| `make gen-device` | Generate device-specific code |
| `make test` | Run unit tests |
| `make tinygo-test` | Test standard library packages |
| `make smoketest` | Run smoke tests |
| `make release` | Create release artifacts |

Sources: [GNUmakefile:3-4], [GNUmakefile:293-297], [builder/config.go:27-36]

## LLVM Integration

TinyGo relies heavily on LLVM for code generation and optimization. The build system manages LLVM integration through several key mechanisms.

Diagram: LLVM Component Integration
```mermaid
graph TD
    TinyGo["TinyGo Compiler"] --> LLVM["LLVM Infrastructure"]
    
    LLVM --> LLVMCore["LLVM Core"]
    LLVM --> ClangLibs["Clang Libraries"]
    LLVM --> LLDLibs["LLD Libraries"]
    
    LLVMCore --> CodeGen["Code Generation"]
    LLVMCore --> Optimization["Optimization Passes"]
    LLVMCore --> BackendTargets["Backend Targets"]
    
    ClangLibs --> CGo["CGo Processing"]
    
    LLDLibs --> Linking["Linking"]
    
    BackendTargets --> x86["X86"]
    BackendTargets --> ARM["ARM/AArch64"]
    BackendTargets --> AVR["AVR"]
    BackendTargets --> RISCV["RISC-V"]
    BackendTargets --> WASM["WebAssembly"]
    BackendTargets --> Xtensa["Xtensa"]
```

Sources: [GNUmakefile:114], [GNUmakefile:246-247]

### LLVM Source and Build Management

TinyGo uses a fork of LLVM that includes support for the Xtensa architecture (used in ESP32 chips). The build system:

1. Clones the LLVM repository with Xtensa support:
   ```makefile
   $(LLVM_PROJECTDIR)/llvm:
       git clone -b xtensa_release_19.1.2 --depth=1 https://github.com/espressif/llvm-project $(LLVM_PROJECTDIR)
   ```

2. Configures LLVM with specific options for TinyGo:
   ```makefile
   $(LLVM_BUILDDIR)/build.ninja:
       mkdir -p $(LLVM_BUILDDIR) && cd $(LLVM_BUILDDIR) && cmake -G Ninja $(TINYGO_SOURCE_DIR)/$(LLVM_PROJECTDIR)/llvm "-DLLVM_TARGETS_TO_BUILD=X86;ARM;AArch64;AVR;Mips;RISCV;WebAssembly" "-DLLVM_EXPERIMENTAL_TARGETS_TO_BUILD=Xtensa" -DCMAKE_BUILD_TYPE=Release -DLIBCLANG_BUILD_STATIC=ON [...additional options...]
   ```

3. Builds only the necessary LLVM components:
   ```makefile
   NINJA_BUILD_TARGETS = clang llvm-config llvm-ar llvm-nm lld $(addprefix lib/lib,$(addsuffix .a,$(LIB_NAMES)))
   ```

Sources: [GNUmakefile:240-250], [GNUmakefile:169]

### LLVM Version Management

TinyGo supports multiple versions of LLVM (15-19), with a preference for newer versions. The build system autodetects available LLVM versions:

```makefile
LLVM_VERSIONS = 19 18 17 16 15
findLLVMTool = $(call detect,$(1),$(abspath llvm-build/bin/$(1)) $(foreach ver,$(LLVM_VERSIONS),$(call toolSearchPathsVersion,$(1),$(ver))) $(1))
CLANG ?= $(call findLLVMTool,clang)
LLVM_AR ?= $(call findLLVMTool,llvm-ar)
LLVM_NM ?= $(call findLLVMTool,llvm-nm)
```

Sources: [GNUmakefile:11-27]

## Library Management

TinyGo includes several libraries that provide essential functionality for different platforms. These libraries are built as part of the build process.

Diagram: Library Management
```mermaid
graph TD
    Libraries["Libraries"] --> CompilerRT["compiler-rt\n(LLVM Runtime)"]
    Libraries --> Picolibc["picolibc\n(Embedded C Library)"]
    Libraries --> WASILibc["wasi-libc\n(WebAssembly)"]
    Libraries --> MinGW["MinGW-w64\n(Windows)"]
    Libraries --> Musl["musl\n(Linux)"]
    
    CompilerRT --> GenericBuiltins["Generic Builtins"]
    CompilerRT --> ArchSpecificBuiltins["Architecture-Specific\nBuiltins"]
    
    Picolibc --> EmbeddedLibC["Embedded C Library"]
    Picolibc --> StringFunctions["String Functions"]
    Picolibc --> MathFunctions["Math Functions"]
    
    WASILibc --> WASISyscalls["WASI Syscalls"]
    MinGW --> WindowsAPIs["Windows APIs"]
    Musl --> LinuxLibC["Linux C Library"]
```

Sources: [builder/builtins.go], [builder/picolibc.go], [builder/musl.go], [builder/mingw-w64.go]

### Library Building Process

Each library is managed using a common `Library` interface in the Go code:

```go
type Library struct {
    name            string
    makeHeaders     func(target, includeDir string) error
    cflags          func(target, headerPath string) []string
    sourceDir       func() string
    librarySources  func(target string) ([]string, error)
    crt1Source      string
}
```

The library building process typically involves:

1. **Making Headers**: Creating necessary header files for the library
2. **Setting Compiler Flags**: Configuring the compiler with appropriate flags
3. **Selecting Sources**: Determining which source files to compile based on the target
4. **Compiling**: Building the library with the configured flags and sources

Sources: [builder/builtins.go:209-235], [builder/picolibc.go:13-59], [builder/musl.go:15-197]

### Key Libraries

1. **compiler-rt**: Provides runtime support functions required by LLVM-compiled code, such as 64-bit arithmetic on 32-bit platforms
   ```go
   var libCompilerRT = Library{
       name: "compiler-rt",
       // Configuration...
       librarySources: func(target string) ([]string, error) {
           builtins := append([]string{}, genericBuiltins...) // copy genericBuiltins
           switch compileopts.CanonicalArchName(target) {
           case "arm":
               builtins = append(builtins, aeabiBuiltins...)
           case "avr":
               builtins = append(builtins, avrBuiltins...)
           case "x86_64", "aarch64", "riscv64": // any 64-bit arch
               builtins = append(builtins, genericBuiltins128...)
           }
           return builtins, nil
       },
   }
   ```

2. **picolibc**: A compact C library for embedded systems
   ```go
   var libPicolibc = Library{
       name: "picolibc",
       // Configuration...
       librarySources: func(target string) ([]string, error) {
           sources := append([]string(nil), picolibcSources...)
           if !strings.HasPrefix(target, "avr") {
               // Small chips without long jumps can't compile many files
               sources = append(sources, picolibcSourcesLarge...)
           }
           return sources, nil
       },
   }
   ```

3. **wasi-libc**: Provides C library support for WebAssembly System Interface
   ```makefile
   wasi-libc: lib/wasi-libc/sysroot/lib/wasm32-wasi/libc.a
   lib/wasi-libc/sysroot/lib/wasm32-wasi/libc.a:
       @if [ ! -e lib/wasi-libc/Makefile ]; then echo "Submodules have not been downloaded. Please download them using:\n  git submodule update --init"; exit 1; fi
       cd lib/wasi-libc && $(MAKE) -j4 EXTRA_CFLAGS="-O2 -g -DNDEBUG -mnontrapping-fptoint -msign-ext" MALLOC_IMPL=none CC="$(CLANG)" AR=$(LLVM_AR) NM=$(LLVM_NM)
   ```

Sources: [builder/builtins.go:209-235], [builder/picolibc.go:13-59], [GNUmakefile:262-267]

## Device Code Generation

TinyGo supports a wide range of microcontrollers by generating device-specific code from SVD (System View Description) files provided by chip manufacturers.

Diagram: Device Code Generation Process
```mermaid
graph TD
    GenDevice["gen-device"] --> SVDFiles["SVD Files"]
    GenDevice --> GoCode["Device Go Code"]
    
    SVDFiles --> NRF["Nordic nRF"]
    SVDFiles --> STM32["STM32"]
    SVDFiles --> ESP["ESP32"]
    SVDFiles --> SAM["SAMD/SAME"]
    SVDFiles --> AVR["AVR"]
    SVDFiles --> RISCV["RISC-V"]
    SVDFiles --> RP["Raspberry Pi RP2040"]
    
    GoCode --> PeripheralDefinitions["Peripheral Definitions"]
    GoCode --> RegisterDefinitions["Register Definitions"]
    GoCode --> InterruptDefinitions["Interrupt Definitions"]
```

Sources: [GNUmakefile:188-238]

### Device Generation Tool

The device generation is performed by the `gen-device-svd` tool:

```makefile
build/gen-device-svd: ./tools/gen-device-svd/*.go
    $(GO) build -o $@ ./tools/gen-device-svd/

gen-device-nrf: build/gen-device-svd
    ./build/gen-device-svd -source=https://github.com/NordicSemiconductor/nrfx/tree/master/mdk lib/nrfx/mdk/ src/device/nrf/
    GO111MODULE=off $(GO) fmt ./src/device/nrf
```

The device generation process:
1. Parses SVD files that describe hardware registers and peripherals
2. Generates Go code with constants, structs, and functions for accessing hardware
3. Creates interrupt handlers and register manipulation code
4. Formats the generated code

Sources: [GNUmakefile:200-238]

## Cross-compilation Support

TinyGo supports cross-compilation for various targets, including microcontrollers, WebAssembly, and different operating systems.

Diagram: Cross-compilation Architecture
```mermaid
graph TD
    CrossCompilation["Cross-Compilation"] --> ToolchainSetup["Toolchain Setup"]
    CrossCompilation --> TargetSpecific["Target-Specific Code"]
    
    ToolchainSetup --> CROSS["CROSS Variable"]
    ToolchainSetup --> CompilerFlags["Compiler Flags"]
    ToolchainSetup --> LinkerFlags["Linker Flags"]
    
    TargetSpecific --> ARM["ARM Support"]
    TargetSpecific --> AArch64["AArch64 Support"]
    TargetSpecific --> WASM["WebAssembly Support"]
    TargetSpecific --> Windows["Windows Support"]
    
    CROSS --> ARMLinux["arm-linux-gnueabihf"]
    CROSS --> AArch64Linux["aarch64-linux-gnu"]
```

Sources: [GNUmakefile:80-110], [.github/workflows/linux.yml:282-413]

### Cross-compilation Configuration

Cross-compilation is configured through the `CROSS` variable in the GNUmakefile:

```makefile
ifneq ($(CROSS),)
    CC = $(CROSS)-gcc
    CXX = $(CROSS)-g++
    LLVM_OPTION += \
        -DCMAKE_C_COMPILER=$(CC) \
        -DCMAKE_CXX_COMPILER=$(CXX) \
        -DLLVM_DEFAULT_TARGET_TRIPLE=$(CROSS) \
        -DCROSS_TOOLCHAIN_FLAGS_NATIVE="-UCMAKE_C_COMPILER;-UCMAKE_CXX_COMPILER"
    ifeq ($(CROSS), arm-linux-gnueabihf)
        # Assume we're building on a Debian-like distro, with QEMU installed.
        LLVM_CONFIG_PREFIX = qemu-arm -L /usr/arm-linux-gnueabihf/
        # The CMAKE_SYSTEM_NAME flag triggers cross compilation mode.
        LLVM_OPTION += \
            -DCMAKE_SYSTEM_NAME=Linux \
            -DLLVM_TARGET_ARCH=ARM
        GOENVFLAGS = GOARCH=arm CC=$(CC) CXX=$(CXX) CGO_ENABLED=1
        BINARYEN_OPTION += -DCMAKE_C_COMPILER=$(CC) -DCMAKE_CXX_COMPILER=$(CXX)
    else ifeq ($(CROSS), aarch64-linux-gnu)
        # Similar configuration for AArch64
    else
        $(error Unknown cross compilation target: $(CROSS))
    endif
endif
```

Sources: [GNUmakefile:80-110]

### CI/CD Integration

The CI/CD workflows demonstrate how cross-compilation is used to build TinyGo for different platforms:

```yaml
build-linux-cross:
  # Build ARM Linux binaries, ready for release.
  strategy:
    matrix:
      goarch: [ arm, arm64 ]
      include:
        - goarch: arm64
          toolchain: aarch64-linux-gnu
          libc: arm64
        - goarch: arm
          toolchain: arm-linux-gnueabihf
          libc: armhf
```

Sources: [.github/workflows/linux.yml:282-413]

## Tool Chain Integration

The build system integrates with various external tools, primarily from the LLVM toolchain, configuring and invoking them as needed.

Diagram: Tool Chain Integration
```mermaid
graph TD
    ToolChain["Tool Chain"] --> Detection["Tool Detection"]
    ToolChain --> Invocation["Tool Invocation"]
    
    Detection --> CommandsMap["Commands Map"]
    CommandsMap --> ClangCmd["clang-{version}"]
    CommandsMap --> LLDCmd["ld.lld-{version}"]
    CommandsMap --> WasmLDCmd["wasm-ld-{version}"]
    
    Invocation --> RunCCompiler["runCCompiler()"]
    Invocation --> Link["link()"]
    
    RunCCompiler --> BuiltinOrExternal["Builtin or External Clang"]
    Link --> LinkerFlags["Linker Flags and Options"]
```

Sources: [builder/commands.go], [builder/tools.go]

### Tool Detection and Configuration

The build system detects and configures tools like Clang, LLD, and wasm-ld, with fallbacks for different platforms:

```go
func init() {
    llvmMajor := strings.Split(llvm.Version, ".")[0]
    commands["clang"] = []string{"clang-" + llvmMajor}
    commands["ld.lld"] = []string{"ld.lld-" + llvmMajor, "ld.lld"}
    commands["wasm-ld"] = []string{"wasm-ld-" + llvmMajor, "wasm-ld"}
    commands["lldb"] = []string{"lldb-" + llvmMajor, "lldb"}
    // Add the path to a Homebrew-installed LLVM for ease of use
    if runtime.GOOS == "darwin" {
        var prefix string
        switch runtime.GOARCH {
        case "amd64":
            prefix = "/usr/local/opt/llvm@" + llvmMajor + "/bin/"
        case "arm64":
            prefix = "/opt/homebrew/opt/llvm@" + llvmMajor + "/bin/"
        }
        commands["clang"] = append(commands["clang"], prefix+"clang-"+llvmMajor)
        // Additional tool configurations...
    }
    // Platform-specific paths...
}
```

Sources: [builder/commands.go:19-60]

### Tool Invocation

The build system provides functions to invoke tools with the appropriate settings:

```go
func runCCompiler(flags ...string) error {
    // Find the right command to run Clang.
    var cmd *exec.Cmd
    if hasBuiltinTools {
        // Compile this with the internal Clang compiler.
        cmd = exec.Command(os.Args[0], append([]string{"clang"}, flags...)...)
    } else {
        // Compile this with an external invocation of the Clang compiler.
        name, err := LookupCommand("clang")
        if err != nil {
            return err
        }
        cmd = exec.Command(name, flags...)
    }
    
    // Configure environment and run command...
}

func link(linker string, flags ...string) error {
    // We only support LLD.
    if linker != "ld.lld" && linker != "wasm-ld" {
        return fmt.Errorf("unexpected: linker %s should be ld.lld or wasm-ld", linker)
    }
    
    // Create and run command...
}
```

Sources: [builder/tools.go:15-56], [builder/tools.go:58-88]

## Testing Infrastructure

TinyGo includes a comprehensive testing infrastructure to validate the compiler, standard library, and programs across different platforms.

Diagram: Testing Infrastructure
```mermaid
graph TD
    Testing["Testing Infrastructure"] --> TestTypes["Test Types"]
    Testing --> Platforms["Test Platforms"]
    
    TestTypes --> UnitTests["Unit Tests\nmake test"]
    TestTypes --> StdlibTests["Standard Library Tests\nmake tinygo-test"]
    TestTypes --> SmokeTests["Smoke Tests\nmake smoketest"]
    TestTypes --> CorpusTests["External Corpus Tests\nmake test-corpus"]
    
    Platforms --> NativePlatform["Native Platform"]
    Platforms --> WASM["WebAssembly/WASI"]
    Platforms --> Baremetal["Baremetal/QEMU"]
    
    StdlibTests --> FastTests["Fast Tests"]
    StdlibTests --> SlowTests["Slow Tests"]
    
    SmokeTests --> ExamplePrograms["Example Programs"]
    SmokeTests --> BoardTargets["Target Boards"]
```

Sources: [GNUmakefile:297-531]

### Test Commands and Packages

The build system defines various test targets and package sets to test different components:

```makefile
# Test known-working standard library packages.
tinygo-test:
    $(TINYGO) test $(TEST_PACKAGES_HOST) $(TEST_PACKAGES_SLOW)
    @# io/fs requires os.ReadDir, not yet supported on windows or wasi. It also
    @# requires a large stack-size. Hence, io/fs is only run conditionally.
ifeq ($(TEST_IOFS),true)
    $(TINYGO) test -stack-size=6MB io/fs
endif

tinygo-test-fast:
    $(TINYGO) test $(TEST_PACKAGES_HOST)
    
# Test on WebAssembly and WASI
tinygo-test-wasm:
    $(TINYGO) test -target wasm $(TEST_PACKAGES_WASM)
tinygo-test-wasi:
    $(TINYGO) test -target wasip1 $(TEST_PACKAGES_FAST) $(TEST_PACKAGES_SLOW) ./tests/runtime_wasi
```

The standard library packages to test are defined based on the platform:

```makefile
# Standard library packages that pass tests quickly on the current platform
ifeq ($(shell uname),Darwin)
TEST_PACKAGES_HOST := $(TEST_PACKAGES_FAST) $(TEST_PACKAGES_DARWIN)
TEST_IOFS := true
endif
ifeq ($(shell uname),Linux)
TEST_PACKAGES_HOST := $(TEST_PACKAGES_FAST) $(TEST_PACKAGES_LINUX)
TEST_IOFS := true
endif
ifeq ($(OS),Windows_NT)
TEST_PACKAGES_HOST := $(TEST_PACKAGES_FAST) $(TEST_PACKAGES_WINDOWS)
TEST_IOFS := false
endif
```

Sources: [GNUmakefile:467-497], [GNUmakefile:452-463]

### Smoke Testing

Smoke tests verify that TinyGo can compile and run basic programs for various targets:

```makefile
.PHONY: smoketest
smoketest: testchdir
    $(TINYGO) version
    $(TINYGO) targets > /dev/null
    # regression test for #2892
    cd tests/testing/recurse && ($(TINYGO) test ./... > recurse.log && cat recurse.log && test $$(wc -l < recurse.log) = 2 && rm recurse.log)
    # compile-only platform-independent examples
    cd tests/text/template/smoke && $(TINYGO) test -c && rm -f smoke.test
    # regression test for #2563
    cd tests/os/smoke && $(TINYGO) test -c -target=pybadge && rm smoke.test
    # test all examples (except pwm)
    $(TINYGO) build -size short -o test.hex -target=pga2350             examples/echo
    @$(MD5SUM) test.hex
    # Many more test targets...
```

Sources: [GNUmakefile:543-823]

## Error Handling

The build system includes robust error handling, particularly for linker errors that are parsed and presented in a more user-friendly way.

```go
func parseLLDErrors(text string) error {
    // Parse linker errors...
    
    if flashOverflow > 0 {
        linkErrors = append(linkErrors, LinkerError{
            Msg: fmt.Sprintf("program too large for this chip (flash overflowed by %d bytes)\n\toptimization guide: https://tinygo.org/docs/guides/optimizing-binaries/", flashOverflow),
        })
    }
    if ramOverflow > 0 {
        linkErrors = append(linkErrors, LinkerError{
            Msg: fmt.Sprintf("program uses too much static RAM on this chip (RAM overflowed by %d bytes)", ramOverflow),
        })
    }

    return newMultiError(linkErrors, "")
}
```

Common error types include:
1. **Flash Overflow**: When the compiled program is too large for the target device's flash memory
2. **RAM Overflow**: When the program uses too much static RAM for the target device
3. **Undefined Symbols**: When the linker cannot find required symbols

Sources: [builder/tools.go:92-181], [builder/error.go], [testdata/errors/linker-flashoverflow.go], [testdata/errors/linker-ramoverflow.go], [testdata/errors/linker-undefined.go]

## CI/CD Pipeline Integration

TinyGo's build system is tightly integrated with CI/CD pipelines for automated testing and releases across platforms.

Diagram: CI/CD Integration
```mermaid
graph TD
    CICD["CI/CD Pipelines"] --> LinuxWorkflow["Linux Workflow"]
    CICD --> WindowsWorkflow["Windows Workflow"]
    CICD --> MacOSWorkflow["macOS Workflow"]
    CICD --> DockerWorkflow["Docker Workflow"]
    
    LinuxWorkflow --> BuildLinux["Build Linux"]
    LinuxWorkflow --> TestLinux["Test Linux"]
    LinuxWorkflow --> CrossCompile["Cross-compile ARM/ARM64"]
    
    WindowsWorkflow --> BuildWindows["Build Windows"]
    WindowsWorkflow --> TestWindows["Test Windows"]
    
    MacOSWorkflow --> BuildMacAMD64["Build macOS AMD64"]
    MacOSWorkflow --> BuildMacARM64["Build macOS ARM64"]
    MacOSWorkflow --> TestMacOS["Test macOS"]
    
    DockerWorkflow --> BuildImage["Build Docker Image"]
    DockerWorkflow --> PublishImage["Publish Image"]
```

Sources: [.github/workflows/linux.yml], [.github/workflows/windows.yml], [.github/workflows/build-macos.yml], [.github/workflows/docker.yml]

The CI/CD workflows use the same build system as local development, ensuring consistency across environments. They perform:

1. **Dependency Caching**: LLVM source, LLVM build, and other dependencies are cached to speed up builds
2. **Cross-Platform Testing**: Tests run on Linux, macOS, and Windows
3. **Release Artifact Creation**: Builds installable packages for various platforms
4. **Docker Image Publishing**: Creates and publishes Docker images for development

## Conclusion

The TinyGo build system is a comprehensive infrastructure that manages the complex task of building a Go compiler and runtime for resource-constrained environments. It handles LLVM integration, cross-compilation, library management, and testing across a wide range of platforms and architectures.

Understanding the build system is essential for contributing to TinyGo development, extending support for new platforms, and debugging build issues.

Sources: [GNUmakefile], [builder/*.go], [.github/workflows/*.yml]

---

# Page: LLVM Integration

# LLVM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/llvm.yml](.github/workflows/llvm.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [builder/commands.go](builder/commands.go)
- [builder/config.go](builder/config.go)
- [builder/error.go](builder/error.go)
- [builder/tools.go](builder/tools.go)
- [compiler/calls.go](compiler/calls.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/defer.go](compiler/defer.go)
- [compiler/func.go](compiler/func.go)
- [compiler/gc.go](compiler/gc.go)
- [compiler/interface.go](compiler/interface.go)
- [compiler/syscall.go](compiler/syscall.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [testdata/calls.go](testdata/calls.go)
- [testdata/calls.txt](testdata/calls.txt)
- [testdata/errors/linker-flashoverflow.go](testdata/errors/linker-flashoverflow.go)
- [testdata/errors/linker-ramoverflow.go](testdata/errors/linker-ramoverflow.go)
- [testdata/errors/linker-undefined.go](testdata/errors/linker-undefined.go)
- [testdata/interface.go](testdata/interface.go)
- [testdata/interface.txt](testdata/interface.txt)

</details>



This page documents how the TinyGo compiler integrates with LLVM (Low-Level Virtual Machine) to generate optimized code for various platforms. LLVM serves as the backbone of TinyGo's compilation pipeline, providing the infrastructure needed to transform Go code into efficient binaries for microcontrollers, WebAssembly, and other target platforms.

For information on the overall build system, see [Build System](#5). For details on cross-compilation, refer to [Cross-Compilation](#5.2).

## LLVM Integration Overview

TinyGo relies on LLVM for code generation, optimization, and targeting different platforms. The compiler uses a custom Go binding to LLVM (`tinygo.org/x/go-llvm`) to interact with the LLVM infrastructure.

The high-level workflow integrating TinyGo with LLVM includes:

1. Initializing LLVM components at startup
2. Creating LLVM target machines based on compilation configuration
3. Transforming Go code to LLVM IR (Intermediate Representation)
4. Applying LLVM optimization passes
5. Generating machine code through LLVM backend

```mermaid
flowchart LR
    Go["Go Source Code"] --> SSA["Go SSA IR"]
    SSA --> LLVMIR["LLVM IR"]
    LLVMIR --> Optimized["Optimized LLVM IR"]
    Optimized --> Binary["Target Binary"]
    
    subgraph "TinyGo Compiler"
        SSA
    end
    
    subgraph "LLVM Integration"
        LLVMIR
        Optimized
    end
    
    subgraph "LLVM Backend"
        Binary
    end
```

Sources: [compiler/compiler.go:1-38](), [compiler/compiler.go:206-244](), [README.md:1-10]()

## LLVM Initialization and Setup

TinyGo initializes all required LLVM components at startup through the init function in the compiler package. This includes registering all targets, machine codes, target information, assembly parsers, and printers.

```mermaid
flowchart TD
    Init["init()"] --> IT["InitializeAllTargets()"]
    Init --> IMC["InitializeAllTargetMCs()"]
    Init --> ITI["InitializeAllTargetInfos()"]
    Init --> IAP["InitializeAllAsmParsers()"]
    Init --> IAPR["InitializeAllAsmPrinters()"]
    
    subgraph "compiler.go"
        Init
    end
    
    subgraph "LLVM Initialization"
        IT
        IMC
        ITI
        IAP
        IAPR
    end
```

The compiler creates an LLVM target machine based on the provided configuration using `NewTargetMachine`. This function sets up the target triple, CPU features, code model, and relocation mode to match the desired target platform.

Sources: [compiler/compiler.go:26-32](), [compiler/compiler.go:206-244]()

## Target Machine Configuration

The `NewTargetMachine` function creates an LLVM target machine configured for the specific target platform:

```mermaid
flowchart TD
    NTM["NewTargetMachine"] --> GTT["GetTargetFromTriple"]
    NTM --> CM["SetCodeModel"]
    NTM --> RM["SetRelocationModel"]
    NTM --> CTM["CreateTargetMachine"]
    
    GTT --> CTM
    CM --> CTM
    RM --> CTM
    
    subgraph "Config Parameters"
        Triple["Target Triple"]
        CPU["CPU Features"]
        CodeModel["Code Model"]
        RelocationModel["Relocation Model"]
    end
    
    Triple --> GTT
    CPU --> CTM
    CodeModel --> CM
    RelocationModel --> RM
```

The target machine is responsible for target-specific optimizations and code generation. The configuration includes:

- **Target Triple**: Specifies the architecture, vendor, and operating system (e.g., `arm-none-eabi`)
- **CPU Features**: Target-specific CPU features to enable or disable
- **Code Model**: Memory model for position-independent code
- **Relocation Model**: How references are resolved in the binary

Sources: [compiler/compiler.go:206-244](), [.circleci/config.yml:10-25]()

## Compiler Context and Module Creation

TinyGo creates a compiler context to manage the LLVM compilation process. This context includes:

- LLVM context and module
- Target data (for layout information)
- Builder for creating LLVM IR instructions
- Type mappings from Go to LLVM
- Debug information builder (if enabled)

```mermaid
flowchart TD
    CC["compilerContext"] --> Context["LLVM Context"]
    CC --> Module["LLVM Module"]
    CC --> Builder["LLVM Builder"]
    CC --> TargetData["LLVM TargetData"]
    CC --> DIBuilder["Debug Info Builder"]
    CC --> TypeMaps["Type Mappings"]
    
    subgraph "LLVM Components"
        Context
        Module
        Builder
        TargetData
        DIBuilder
    end
    
    subgraph "TinyGo Components"
        TypeMaps
    end
```

The compiler context is created by `newCompilerContext` and is used throughout the compilation process to manage LLVM state and TinyGo-specific data.

Sources: [compiler/compiler.go:64-94](), [compiler/compiler.go:96-138]()

## Type Mapping System

One of the core aspects of LLVM integration is mapping Go types to LLVM types. TinyGo implements this through the `getLLVMType` function and its supporting code.

```mermaid
flowchart LR
    GT["Go Type"] --> GLLVMT["getLLVMType()"]
    GLLVMT --> Cache{"In Cache?"}
    Cache -->|Yes| Return["Return Cached Type"]
    Cache -->|No| Create["makeLLVMType()"]
    Create --> Store["Store in Cache"]
    Store --> Return
    
    subgraph "Type Mapping Process"
        GLLVMT
        Cache
        Create
        Store
    end
    
    subgraph "Type Handlers"
        Basic["Basic Types"]
        Struct["Struct Types"]
        Array["Array Types"]
        Interface["Interface Types"]
        Pointer["Pointer Types"]
        Slice["Slice Types"]
        Signature["Function Types"]
    end
    
    Create --> Basic
    Create --> Struct
    Create --> Array
    Create --> Interface
    Create --> Pointer
    Create --> Slice
    Create --> Signature
```

The type mapping system handles:

- Basic types (integers, floats, booleans)
- Composite types (structs, arrays)
- Reference types (pointers, slices, interfaces)
- Function types (signatures)

These mappings ensure that Go types are correctly represented in LLVM IR.

Sources: [compiler/compiler.go:373-471](), [compiler/interface.go:72-86]()

## Compilation Pipeline

The `CompilePackage` function ties everything together, transforming a Go package into an LLVM module:

```mermaid
flowchart TD
    CP["CompilePackage"] --> CC["Create Compiler Context"]
    CC --> SSA["Convert AST to SSA"]
    SSA --> DI["Initialize Debug Info"]
    DI --> CL["Load AST Comments"]
    CL --> CP2["Compile Package Contents"]
    CP2 --> FI["Finalize Debug Info"]
    FI --> Return["Return LLVM Module"]
    
    subgraph "Package Contents"
        Functions["Functions"]
        Methods["Methods"]
        Globals["Global Variables"]
    end
    
    CP2 --> Functions
    CP2 --> Methods
    CP2 --> Globals
```

The compilation process includes:

1. Creating a compiler context with LLVM components
2. Converting Go AST to SSA (Static Single Assignment) form
3. Setting up debug information if enabled
4. Loading AST comments (e.g., for linking directives)
5. Compiling functions, methods, and global variables
6. Finalizing debug information

Sources: [compiler/compiler.go:276-357](), [compiler/compiler.go:804-931]()

## Debug Information Integration

TinyGo leverages LLVM's debug information capabilities to generate DWARF debug info for compiled programs:

```mermaid
flowchart LR
    DI["Debug Info Enabled?"] -->|Yes| DIB["Create DIBuilder"]
    DI -->|No| Skip["Skip Debug Info"]
    
    DIB --> CU["Create Compile Unit"]
    CU --> Files["Track Source Files"]
    Files --> Types["Create DITypes"]
    Types --> Functions["Attach to Functions"]
    Functions --> Locals["Create Local Variables"]
    Locals --> Locations["Set Debug Locations"]
    
    subgraph "Debug Information Process"
        DIB
        CU
        Files
        Types
        Functions
        Locals
        Locations
    end
```

Debug information generation includes:

- Creating a DWARF compile unit
- Tracking source files and locations
- Generating debug types that match Go types
- Attaching debug info to functions and variables
- Setting debug locations for instructions

This allows for source-level debugging of TinyGo programs.

Sources: [compiler/compiler.go:289-342](), [compiler/compiler.go:484-665](), [compiler/compiler.go:668-710](), [compiler/compiler.go:752-804]()

## LLVM Toolchain in the Build System

TinyGo's build system integrates with various LLVM components:

```mermaid
flowchart TD
    Build["TinyGo Build"] --> Clang["Clang C/C++ Compiler"]
    Build --> LLD["LLD Linker"]
    Build --> Opt["LLVM Optimizer"]
    Build --> LLC["LLVM Static Compiler"]
    
    subgraph "LLVM Toolchain"
        Clang
        LLD
        Opt
        LLC
    end
    
    Clang --> CObj["C Object Files"]
    Build --> GoObj["Go Object Files"]
    
    CObj --> LLD
    GoObj --> LLD
    LLD --> Binary["Final Binary"]
```

The build system uses:

- **Clang**: For compiling C/C++ code (e.g., for CGo support)
- **LLD**: For linking object files into the final binary
- **LLVM Optimizer**: For applying optimization passes
- **LLVM Static Compiler**: For generating target-specific machine code

Sources: [builder/tools.go:1-56](), [builder/commands.go:1-52](), [.github/workflows/linux.yml:1-56]()

## Cross-Platform Support through LLVM

LLVM enables TinyGo to support multiple target platforms through its target infrastructure:

```mermaid
flowchart TD
    LLVM["LLVM Infrastructure"] --> Targets["Target Backends"]
    
    subgraph "Target Architectures"
        ARM["ARM/Cortex-M"]
        RISCV["RISC-V"]
        X86["x86/x86_64"]
        WASM["WebAssembly"]
        AVR["AVR"]
        Others["Other Targets"]
    end
    
    Targets --> ARM
    Targets --> RISCV
    Targets --> X86
    Targets --> WASM
    Targets --> AVR
    Targets --> Others
    
    subgraph "TinyGo Compilation"
        Config["Target Configuration"]
        IR["LLVM IR Generation"]
        TargetOpt["Target-Specific Optimizations"]
    end
    
    Config --> IR
    IR --> TargetOpt
    TargetOpt --> Targets
```

TinyGo leverages LLVM's target backends to:

- Generate code for different CPU architectures
- Apply target-specific optimizations
- Handle platform-specific calling conventions
- Manage different memory layouts and constraints

Sources: [compiler/compiler.go:206-244](), [compiler/syscall.go:1-60](), [compiler/calls.go:38-70]()

## CI/CD Integration

TinyGo's continuous integration system builds LLVM from source to ensure compatibility:

```mermaid
flowchart TD
    CI["CI/CD Workflow"] --> Cache{"LLVM Cache Available?"}
    Cache -->|Yes| Restore["Restore LLVM Cache"]
    Cache -->|No| Build["Build LLVM"]
    
    Build --> Source["Fetch LLVM Source"]
    Source --> Configure["Configure LLVM Build"]
    Configure --> Compile["Compile LLVM"]
    Compile --> SaveCache["Save LLVM Cache"]
    
    Restore --> Next["Continue Build"]
    SaveCache --> Next
    
    subgraph "LLVM Build Configuration"
        Target["Target Platform"]
        Assertions["Assertions Mode"]
        Static["Static/Dynamic Linking"]
    end
    
    Target --> Configure
    Assertions --> Configure
    Static --> Configure
```

The CI/CD system:

- Builds LLVM with specific configurations for each platform
- Caches LLVM builds to speed up CI/CD runs
- Ensures consistent LLVM versions across all builds
- Configures LLVM for cross-compilation

Sources: [.circleci/config.yml:10-101](), [.github/workflows/linux.yml:10-100](), [.github/workflows/windows.yml:15-100](), [.github/workflows/build-macos.yml:14-80]()

## Docker Integration

TinyGo's Docker setup includes a multi-stage build process for LLVM:

```mermaid
flowchart TD
    Base["Base Image"] --> LLVM["LLVM Source Stage"]
    LLVM --> LLVMBuild["LLVM Build Stage"]
    LLVMBuild --> CompilerBuild["TinyGo Compiler Build"]
    CompilerBuild --> Final["Final Image"]
    
    subgraph "Docker Build Process"
        LLVM
        LLVMBuild
        CompilerBuild
    end
    
    subgraph "LLVM Integration"
        FetchSource["Fetch LLVM Source"]
        BuildLLVM["Build LLVM"]
        UseBuiltLLVM["Use Built LLVM"]
    end
    
    LLVM --> FetchSource
    LLVMBuild --> BuildLLVM
    CompilerBuild --> UseBuiltLLVM
```

The Docker build:

1. Fetches LLVM source code in a dedicated stage
2. Builds LLVM with specific configurations
3. Uses the built LLVM toolchain for TinyGo compilation
4. Creates a final image with only the necessary components

Sources: [Dockerfile:1-43](), [.github/workflows/docker.yml:1-65](), [.github/workflows/llvm.yml:1-48]()

## Size Optimization with LLVM

TinyGo leverages LLVM's optimization capabilities to produce compact binaries for resource-constrained environments:

```mermaid
flowchart LR
    IR["LLVM IR"] --> Passes["Optimization Passes"]
    Passes --> Sized["Size-Optimized IR"]
    Sized --> Binary["Compact Binary"]
    
    subgraph "Size Optimization Flags"
        Oz["Optimize for Size (-Oz)"]
        O2["Balance Size/Speed (-O2)"]
        GlobalDCE["Dead Code Elimination"]
        Inlining["Function Inlining"]
    end
    
    Passes --> Oz
    Passes --> O2
    Passes --> GlobalDCE
    Passes --> Inlining
```

Size optimization techniques include:

- Aggressive dead code elimination
- Function inlining decisions based on code size
- Constant folding and propagation
- Target-specific size optimizations

These optimizations are crucial for targeting microcontrollers with limited flash memory.

Sources: [compiler/compiler.go:40-62](), [testdata/errors/linker-flashoverflow.go:1-22]()

## LLVM Error Handling

TinyGo processes and improves LLVM error messages to provide better diagnostics:

```mermaid
flowchart TD
    Compile["Compilation Process"] --> Error{"Error Occurred?"}
    Error -->|Yes| Type{"Error Type"}
    Error -->|No| Success["Successful Compilation"]
    
    Type -->|Linker Error| ParseLinker["Parse Linker Error"]
    Type -->|Compiler Error| FormatError["Format Compiler Error"]
    Type -->|Flash Overflow| SizeError["Create Size Error"]
    
    ParseLinker --> Present["Present to User"]
    FormatError --> Present
    SizeError --> Present
    
    subgraph "Error Handling Process"
        Type
        ParseLinker
        FormatError
        SizeError
    end
```

The error handling system:

- Parses complex LLVM error messages
- Formats errors for better readability
- Provides specific suggestions for common errors
- Handles specialized errors like flash/RAM overflow

Sources: [builder/error.go:1-42](), [builder/tools.go:88-140](), [testdata/errors/linker-undefined.go:1-12](), [testdata/errors/linker-ramoverflow.go:1-9]()

## Conclusion

TinyGo's LLVM integration forms the foundation of its ability to target diverse platforms with optimized code. By leveraging LLVM's infrastructure, TinyGo can compile Go code to efficient binaries for microcontrollers, WebAssembly, and other platforms while maintaining a consistent compilation pipeline.

The integration touches many aspects of the compiler and build system:

1. Initializing and configuring LLVM components
2. Mapping Go types to LLVM types
3. Generating and optimizing LLVM IR
4. Producing debug information
5. Building and integrating LLVM in the CI/CD process
6. Optimizing for code size and performance
7. Handling errors and diagnostics

This comprehensive LLVM integration enables TinyGo to fulfill its mission of bringing Go to small places.

---

# Page: Cross-Compilation

# Cross-Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/llvm.yml](.github/workflows/llvm.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [GNUmakefile](GNUmakefile)
- [README.md](README.md)
- [builder/build.go](builder/build.go)
- [builder/builtins.go](builder/builtins.go)
- [builder/config.go](builder/config.go)
- [builder/jobs.go](builder/jobs.go)
- [builder/library.go](builder/library.go)
- [builder/mingw-w64.go](builder/mingw-w64.go)
- [builder/musl.go](builder/musl.go)
- [builder/picolibc.go](builder/picolibc.go)
- [compileopts/config.go](compileopts/config.go)
- [compileopts/options.go](compileopts/options.go)
- [compileopts/options_test.go](compileopts/options_test.go)
- [compileopts/target.go](compileopts/target.go)
- [compiler/syscall.go](compiler/syscall.go)
- [lib/picolibc-stdio.c](lib/picolibc-stdio.c)
- [main.go](main.go)
- [main_test.go](main_test.go)
- [src/runtime/debug/debug.go](src/runtime/debug/debug.go)
- [targets/wasi.json](targets/wasi.json)
- [targets/wasm.json](targets/wasm.json)

</details>



Cross-compilation is a core feature of TinyGo that allows developers to build Go programs for platforms different from the host system. This capability enables compiling code for microcontrollers, WebAssembly environments, and various operating systems from a single development machine. This page describes TinyGo's cross-compilation architecture, supported targets, and how to use it effectively.

For information about LLVM integration (which underlies the cross-compilation system), see [LLVM Integration](#5.1).

## Overview of TinyGo's Cross-Compilation System

TinyGo's cross-compilation system is designed to provide a consistent build experience across diverse target platforms. It uses target specifications to define platform-specific build settings, integrates with various C libraries appropriate for each target, and leverages LLVM's cross-compilation capabilities.

```mermaid
graph TD
    User[Developer] --> CLI["TinyGo CLI"]
    CLI --> CompileOptions["Compile Options Parser"]
    CompileOptions --> TargetLoader["Target Spec Loader"]
    TargetLoader --> TargetSpec["Target Specification"]
    CompileOptions --> BuildConfig["Build Configuration"]
    BuildConfig --> Builder["Builder"]
    Builder --> LibC["Target-specific LibC"]
    Builder --> LinkProcess["Linking Process"]
    Builder --> Executable["Output Executable"]
    
    TargetSpec -.-> |"Configures"| BuildConfig
    LibC --> |"Depends on"| TargetSpec
    
    subgraph "Target"
        TargetSpec
        subgraph "Target-specific Components"
            LibC
        end
    end
```

Sources: [compileopts/target.go:179-203](), [builder/build.go:100-213](), [main.go:140-213]()

## Supported Target Platforms

TinyGo supports cross-compilation to multiple platform categories:

1. **Microcontrollers**: ARM Cortex-M, RISC-V, AVR, etc.
2. **WebAssembly**: WASM and WASI targets
3. **Operating Systems**: Linux, macOS, Windows

The target platform is specified through the `-target` flag when running TinyGo commands, which loads a particular target specification.

```mermaid
flowchart LR
    TinyGo --> Microcontrollers
    TinyGo --> WebAssembly
    TinyGo --> OperatingSystems
    
    subgraph "Microcontrollers"
        ARM["ARM Cortex-M Series"]
        RISCV["RISC-V"]
        AVR["AVR"]
    end
    
    subgraph "WebAssembly"
        WASM["WASM (Browsers)"]
        WASI["WASI (Server-side)"]
    end
    
    subgraph "OperatingSystems"
        Linux
        macOS
        Windows
    end
```

Sources: [targets/wasm.json:1-31](), [README.md:74-97](), [compileopts/target.go:206-241]()

## Target Specifications

TinyGo uses JSON-based target specifications to define how to compile for different platforms. These specifications include information such as:

- LLVM target triple
- CPU architecture and features
- Operating system compatibility (GOOS/GOARCH)
- Linker and build flags
- C library dependencies
- Flash and debug configurations

Target specifications can inherit from other specifications, allowing for modular and reusable configurations.

```mermaid
classDiagram
    class TargetSpec {
        +String Triple
        +String CPU
        +String Features
        +String GOOS
        +String GOARCH
        +String GC
        +String Scheduler
        +String Libc
        +[]String BuildTags
        +[]String CFlags
        +[]String LDFlags
        +String LinkerScript
        +String Emulator
        +loadFromGivenStr(string)
        +resolveInherits()
    }
    
    TargetSpec "1" --> "0..*" TargetSpec : inherits
```

Sources: [compileopts/target.go:24-70](), [compileopts/target.go:135-176](), [targets/wasm.json:1-31](), [targets/wasi.json:1-4]()

### Example Target Specification

Below is an example of a WebAssembly target specification (extracted from `targets/wasm.json`):

| Property | Value | Purpose |
|----------|-------|---------|
| llvm-target | wasm32-unknown-wasi | Specifies the LLVM target triple |
| goos | js | Go OS target |
| goarch | wasm | Go architecture target |
| gc | precise | Garbage collection strategy |
| scheduler | asyncify | Goroutine scheduling strategy |
| libc | wasi-libc | C library to link against |
| emulator | node {root}/targets/wasm_exec.js {} | How to run the output |

Sources: [targets/wasm.json:1-31]()

## Cross-Compilation Build Process

The cross-compilation process involves several steps to transform Go source code into a binary for the target platform.

```mermaid
flowchart TD
    Source["Go Source Code"] --> Loader["Package Loader"]
    Loader --> SSA["SSA Generation"]
    SSA --> LLVMIR["LLVM IR Generation"]
    LLVMIR --> |"Based on Target"| Optimization["Target-specific Optimization"]
    Optimization --> |"Based on Target"| CodeGen["Code Generation"]
    CodeGen --> Linking["Target-specific Linking"]
    Linking --> Binary["Target Binary"]
    
    TargetSpec["Target Specification"] -.-> |"Influences"| LLVMIR
    TargetSpec -.-> |"Influences"| Optimization
    TargetSpec -.-> |"Influences"| CodeGen
    TargetSpec -.-> |"Influences"| Linking
```

Sources: [builder/build.go:100-213](), [builder/build.go:230-340](), [main.go:140-213]()

### Key Phases of Cross-Compilation

1. **Configuration**: Load target specifications and set up the compiler configuration.
2. **Package Loading**: Load and parse Go packages.
3. **SSA Generation**: Convert Go AST to SSA (Static Single Assignment) form.
4. **LLVM IR Generation**: Generate LLVM Intermediate Representation.
5. **Platform-Specific Optimization**: Apply optimizations tailored to the target.
6. **Linking**: Link with target-specific libraries (libc, compiler-rt, etc.).
7. **Binary Generation**: Produce a binary in the appropriate format for the target.

Sources: [builder/build.go:100-519]()

## C Library Integration

TinyGo integrates with different C libraries depending on the target platform, which is crucial for cross-compilation. The system automatically selects and builds the appropriate C library based on the target specification.

```mermaid
flowchart TD
    Config["Build Configuration"] --> LibSelection["Library Selection"]
    
    LibSelection --> |"GOOS=js\nGOARCH=wasm"| WASILibC["WASI LibC"]
    LibSelection --> |"Bare Metal"| PicoLibC["Pico LibC"]
    LibSelection --> |"Linux"| MuslLibC["Musl LibC"]
    LibSelection --> |"Windows"| MinGW["MinGW-w64"]
    LibSelection --> |"macOS"| DarwinLib["Darwin libSystem"]
    
    WASILibC --> WebAssembly["WebAssembly Target"]
    PicoLibC --> Microcontroller["Microcontroller Target"]
    MuslLibC --> LinuxTarget["Linux Target"]
    MinGW --> WindowsTarget["Windows Target"]
    DarwinLib --> MacOSTarget["macOS Target"]
```

Sources: [builder/build.go:144-196](), [builder/library.go:1-69](), [compileopts/config.go:243-280]()

TinyGo supports the following C libraries:

| Library | Used For | Description |
|---------|----------|-------------|
| wasi-libc | WebAssembly | C library for WebAssembly System Interface (WASI) |
| picolibc | Microcontrollers | Small C library for embedded systems |
| musl | Linux | Lightweight alternative to glibc |
| mingw-w64 | Windows | MinGW-w64 for Windows targets |
| darwin-libSystem | macOS | macOS system libraries |

Sources: [builder/build.go:144-196](), [compileopts/config.go:352-408]()

## Using Cross-Compilation

The most common way to use cross-compilation in TinyGo is through the `-target` flag, which specifies the target platform.

### Basic Cross-Compilation Command

```
tinygo build -target=<target-name> -o output.bin main.go
```

Target names can be:
- Board names (e.g., `arduino`, `pico`)
- Platform names (e.g., `wasm`, `wasip1`)
- Operating system/architecture combinations (e.g., `linux/arm64`)

Sources: [main.go:140-213](), [README.md:35-38](), [README.md:56-67]()

### Cross-Compilation for WebAssembly Example

```
tinygo build -buildmode=c-shared -o add.wasm -target=wasip1 add.go
```

Or using Go 1.24+ syntax:

```
GOARCH=wasip1 GOOS=wasm tinygo build -buildmode=c-shared -o add.wasm add.go
```

Sources: [README.md:56-67]()

### Cross-Compilation for Microcontrollers Example

```
tinygo flash -target arduino examples/blinky1
```

This command compiles and flashes the code to an Arduino board.

Sources: [README.md:35-38](), [main.go:356-521]()

## Advanced Cross-Compilation Options

TinyGo provides several advanced options for cross-compilation:

| Option | Description | Example |
|--------|-------------|---------|
| `-gc` | Garbage collection strategy | `-gc=conservative` |
| `-scheduler` | Scheduler implementation | `-scheduler=tasks` |
| `-opt` | Optimization level | `-opt=z` |
| `-buildmode` | Build mode | `-buildmode=c-shared` |
| `-stack-size` | Stack size for goroutines | `-stack-size=4KB` |

Sources: [compileopts/options.go:1-136](), [main.go:140-213]()

## Cross-Compilation in CI/CD

TinyGo's CI/CD system extensively tests cross-compilation for various targets to ensure consistency across platforms. The CI workflows use caching mechanisms to speed up LLVM builds and test cross-compilation capabilities across different environments.

Key cross-compilation CI processes include:
- Building for Linux, Windows, and macOS
- Testing WebAssembly and WASI targets
- Building and testing on ARM and RISC-V emulated environments

Sources: [.github/workflows/linux.yml:1-350](), [.github/workflows/windows.yml:1-230](), [.github/workflows/build-macos.yml:1-155]()

## Docker-Based Cross-Compilation

TinyGo provides Docker containers that include all necessary tools for cross-compilation, making it easy to build for any supported target without installing the toolchain locally.

```
docker run --rm -v $PWD:/src tinygo/tinygo:latest tinygo build -o /src/output -target=<target> /src/main.go
```

Sources: [Dockerfile:1-44](), [.github/workflows/docker.yml:1-62]()

## Troubleshooting Cross-Compilation

Common issues and solutions when cross-compiling with TinyGo:

1. **Missing libraries**: Ensure the required C libraries are installed or built.
2. **Unsupported features**: Check if the target platform supports all used Go features.
3. **Cache issues**: Try clearing the build cache with `-work` flag.
4. **LLVM version mismatches**: Ensure LLVM version is compatible with your TinyGo version.

Sources: [builder/build.go:107-114](), [main.go:61-69](), [builder/config.go:32-44]()

## Conclusion

TinyGo's cross-compilation system provides a powerful and flexible way to build Go programs for a wide range of target platforms, from tiny microcontrollers to WebAssembly environments. By understanding the target specification system and build process, developers can effectively leverage TinyGo's cross-compilation capabilities for their projects.

---

# Page: CI/CD System

# CI/CD System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/llvm.yml](.github/workflows/llvm.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [GNUmakefile](GNUmakefile)
- [README.md](README.md)
- [builder/builtins.go](builder/builtins.go)
- [builder/config.go](builder/config.go)
- [builder/mingw-w64.go](builder/mingw-w64.go)
- [builder/musl.go](builder/musl.go)
- [builder/picolibc.go](builder/picolibc.go)
- [compiler/syscall.go](compiler/syscall.go)
- [lib/picolibc-stdio.c](lib/picolibc-stdio.c)
- [src/runtime/debug/debug.go](src/runtime/debug/debug.go)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) system used by the TinyGo project. It covers the various workflows, build configurations, and automation tools that ensure code quality and facilitate releases. For information about the build system itself, see [Build System](#5) and [Cross-Compilation](#5.2).

## Overview

TinyGo uses multiple CI/CD platforms to build and test the compiler across various operating systems and architectures. The system handles building TinyGo from source, running tests, creating release artifacts, and publishing Docker images.

```mermaid
flowchart TD
    subgraph "CI Platforms"
        GHA["GitHub Actions"]
        CircleCI["CircleCI"]
    end

    subgraph "Build Targets"
        Linux["Linux Builds"]
        macOS["macOS Builds"]
        Windows["Windows Builds"]
        Docker["Docker Images"]
    end

    subgraph "Test Suites"
        UnitTests["Go Unit Tests"]
        SmokeTest["Smoke Tests"]
        StdlibTests["Standard Library Tests"]
        WasmTests["WASM/WASI Tests"]
        CorpusTests["External Package Tests"]
    end

    subgraph "Release Artifacts"
        LinuxBin["Linux Binaries"]
        macOSBin["macOS Binaries"]
        WindowsBin["Windows Binaries"]
        DockerImg["Docker Images"]
    end

    GHA --> Linux
    GHA --> macOS
    GHA --> Windows
    GHA --> Docker
    CircleCI --> Linux

    Linux --> UnitTests
    Linux --> SmokeTest
    Linux --> StdlibTests
    Linux --> WasmTests
    Linux --> CorpusTests
    macOS --> UnitTests
    macOS --> SmokeTest
    macOS --> StdlibTests
    Windows --> UnitTests
    Windows --> SmokeTest
    Windows --> StdlibTests
    
    Linux --> LinuxBin
    macOS --> macOSBin
    Windows --> WindowsBin
    Docker --> DockerImg
```

Sources: [.github/workflows/linux.yml](), [.github/workflows/windows.yml](), [.github/workflows/build-macos.yml](), [.github/workflows/docker.yml](), [.circleci/config.yml]()

## CI Platforms

TinyGo uses two primary CI platforms to ensure reliability and cross-platform compatibility:

1. **GitHub Actions** - Primary CI platform that handles:
   - Linux builds (including ARM cross-compilation)
   - macOS builds (both amd64 and arm64)
   - Windows builds
   - Docker image builds
   - Release artifact creation

2. **CircleCI** - Secondary CI platform that provides additional test coverage:
   - Linux builds with different LLVM and Go versions
   - Format checking and linting

This dual-platform approach ensures redundancy and provides specialized environments for different types of testing.

Sources: [.github/workflows/](), [.circleci/config.yml]()

## GitHub Actions Workflows

### Build and Test Workflows

The main build and test workflows are organized by operating system:

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        Linux["linux.yml"]
        macOS["build-macos.yml"]
        Windows["windows.yml"]
        Docker["docker.yml"]
    end

    subgraph "Linux Jobs"
        LinuxBuild["build-linux\n(Alpine Linux container)"]
        LinuxTest["test-linux-build\n(Test Linux binary)"]
        LinuxAssert["assert-test-linux\n(Run with LLVM assertions)"]
        LinuxCross["build-linux-cross\n(ARM cross-compilation)"]
    end

    subgraph "macOS Jobs"
        macOSBuild["build-macos\n(amd64 and arm64)"]
        macOSHomebrew["test-macos-homebrew\n(Test LLVM versions)"]
    end

    subgraph "Windows Jobs"
        WindowsBuild["build-windows"]
        WindowsSmoke["smoke-test-windows"]
        WindowsStdlib["stdlib-test-windows"]
        WindowsWasi["stdlib-wasi-test-windows"]
    end

    Linux --> LinuxBuild
    LinuxBuild --> LinuxTest
    LinuxBuild --> LinuxCross
    Linux --> LinuxAssert

    macOS --> macOSBuild
    macOS --> macOSHomebrew

    Windows --> WindowsBuild
    WindowsBuild --> WindowsSmoke
    WindowsBuild --> WindowsStdlib
    WindowsBuild --> WindowsWasi

    subgraph "Artifacts"
        LinuxArtifacts["Linux Artifacts\n(.tar.gz and .deb)"]
        ARMArtifacts["ARM Artifacts\n(arm and arm64)"]
        macOSArtifacts["macOS Artifacts\n(amd64 and arm64)"]
        WindowsArtifacts["Windows Artifacts\n(.zip)"]
    end

    LinuxBuild --> LinuxArtifacts
    LinuxCross --> ARMArtifacts
    macOSBuild --> macOSArtifacts
    WindowsBuild --> WindowsArtifacts
```

Sources: [.github/workflows/linux.yml](), [.github/workflows/windows.yml](), [.github/workflows/build-macos.yml]()

### Docker Workflow

TinyGo maintains a development Docker image using the `docker.yml` workflow:

```mermaid
flowchart TD
    Trigger["Push to 'dev' branch"]-->DockerWorkflow["docker.yml workflow"]
    DockerWorkflow-->BuildPush["Build and push Docker image\ntinygo/tinygo-dev"]
    BuildPush-->DockerHub["Docker Hub"]
    BuildPush-->GHCR["GitHub Container Registry"]
    BuildPush-->Trigger1["Trigger drivers repo build"]
    BuildPush-->Trigger2["Trigger bluetooth repo build"]
    BuildPush-->Trigger3["Trigger tinyfs repo build"]
    BuildPush-->Trigger4["Trigger tinyfont repo build"]
    BuildPush-->Trigger5["Trigger tinydraw repo build"]
    BuildPush-->Trigger6["Trigger tinyterm repo build"]
```

Sources: [.github/workflows/docker.yml:14-111](), [Dockerfile]()

## CircleCI Configuration

CircleCI provides additional test coverage for different Go and LLVM versions:

```mermaid
flowchart TD
    subgraph "CircleCI Jobs"
        LLVM15["test-llvm15-go119\n(Oldest supported versions)"]
        LLVM19["test-llvm19-go124\n(Latest versions)"]
    end

    subgraph "Steps"
        InstallDeps["Install dependencies"]
        BuildLLVM["Build LLVM"]
        BuildBinaryen["Build Binaryen"]
        BuildWasiLibc["Build WASI libc"]
        GenDevice["Generate device code"]
        RunTests["Run tests"]
        RunSmokeTest["Run smoke tests"]
    end

    LLVM15 --> InstallDeps
    LLVM19 --> InstallDeps
    InstallDeps --> BuildLLVM
    BuildLLVM --> BuildBinaryen
    BuildBinaryen --> BuildWasiLibc
    BuildWasiLibc --> GenDevice
    GenDevice --> RunTests
    RunTests --> RunSmokeTest
```

Sources: [.circleci/config.yml:1-101]()

## Build Process

The CI/CD system follows a structured build process that handles dependencies, caching, and artifact generation:

```mermaid
flowchart TD
    Checkout["Checkout code\nand submodules"]-->LLVM["Build/Restore LLVM"]
    LLVM-->Binaryen["Build/Restore Binaryen"]
    Binaryen-->WasiLibc["Build/Restore WASI libc"]
    WasiLibc-->GenDevice["Generate device code"]
    GenDevice-->Tests["Run tests"]
    Tests-->Build["Build TinyGo"]
    Build-->Packaging["Create release package"]
    Packaging-->Artifacts["Upload artifacts"]
    
    subgraph "Caching Strategy"
        CacheLLVMSrc["Cache LLVM source"]
        CacheLLVMBuild["Cache LLVM build"]
        CacheBinaryen["Cache Binaryen"]
        CacheWasiLibc["Cache WASI libc"]
        CacheGo["Cache Go modules"]
    end
    
    LLVM-->CacheLLVMSrc
    LLVM-->CacheLLVMBuild
    Binaryen-->CacheBinaryen
    WasiLibc-->CacheWasiLibc
    Tests-->CacheGo
```

Sources: [.github/workflows/linux.yml:14-137](), [.github/workflows/windows.yml:14-135](), [.github/workflows/build-macos.yml:14-123]()

## Caching Strategy

To optimize build speed, the CI/CD system employs extensive caching:

| Cache Component | Purpose | Key Construction |
|-----------------|---------|------------------|
| LLVM Source | Reuse downloaded LLVM source | Based on LLVM version |
| LLVM Build | Reuse compiled LLVM | Based on LLVM version, OS, and architecture |
| Binaryen | Reuse WebAssembly optimization tool | Based on OS and architecture |
| WASI libc | Reuse WASI libc sysroot | Based on toolchain version |
| Go Cache | Reuse built Go packages | Based on go.mod hash |

Caching greatly reduces build times, especially for the time-consuming LLVM build process that can take hours when built from scratch.

Sources: [.github/workflows/linux.yml:41-113](), [.github/workflows/windows.yml:44-109](), [.github/workflows/build-macos.yml:42-100]()

## Testing Strategy

TinyGo's CI/CD system employs a comprehensive testing approach:

```mermaid
flowchart LR
    subgraph "Test Types"
        Unit["Unit Tests\nTinyGo compiler components"]
        Smoke["Smoke Tests\nBasic compiler functionality"]
        Stdlib["Standard Library Tests\nGo std lib packages"]
        WASM["WebAssembly Tests\nWASM/WASI targets"]
        Corpus["Test Corpus\nExternal packages"]
        Baremetal["Baremetal Tests\nMicrocontroller targets"]
    end

    subgraph "Test Platforms"
        Linux["Linux"]
        macOS["macOS"]
        Windows["Windows"]
    end
    
    Linux --> Unit
    Linux --> Smoke
    Linux --> Stdlib
    Linux --> WASM
    Linux --> Corpus
    Linux --> Baremetal
    
    macOS --> Unit
    macOS --> Smoke
    macOS --> Stdlib
    
    Windows --> Unit
    Windows --> Smoke
    Windows --> Stdlib
    Windows --> WASM
```

The `smoketest` target in the Makefile performs a variety of compilation tests to ensure the compiler functions properly across different targets.

Sources: [GNUmakefile:543-782](), [.github/workflows/linux.yml:166-282]()

## Cross-Platform Matrix

TinyGo tests across multiple combinations of operating systems, architectures, and toolchain versions:

| Operating System | Architectures | Go Versions | LLVM Versions |
|-----------------|---------------|-------------|--------------|
| Linux | amd64, arm, arm64 | 1.19 - 1.24 | 15 - 19 |
| macOS | amd64, arm64 | 1.24 | 16 - 19 |
| Windows | amd64 | 1.24 | 19 |

This matrix ensures TinyGo works across the supported platforms and identifies compatibility issues early.

Sources: [.github/workflows/linux.yml:291-413](), [.github/workflows/build-macos.yml:16-27](), [.circleci/config.yml:102-127](), [builder/config.go:25-41]()

## Release Artifacts

The CI/CD system produces these release artifacts:

| Platform | Artifact Types | Contents |
|----------|---------------|----------|
| Linux | .tar.gz, .deb | TinyGo binary, libraries, targets |
| macOS | .tar.gz | TinyGo binary, libraries, targets |
| Windows | .zip | TinyGo binary, libraries, targets |
| Docker | Docker image | Complete TinyGo environment |

Each artifact contains a statically linked TinyGo binary (where possible) with all necessary dependencies for the target platform.

Sources: [.github/workflows/linux.yml:125-136](), [.github/workflows/windows.yml:124-135](), [.github/workflows/build-macos.yml:106-121]()

## Docker Images

TinyGo maintains several Docker images:

1. **tinygo/tinygo-dev**: Development image built from the dev branch, containing the latest build of TinyGo
2. **ghcr.io/tinygo-org/tinygo-dev**: Mirror of the development image on GitHub Container Registry
3. **tinygo/llvm-XX**: Base image containing LLVM toolchain (where XX is the LLVM version)

The Docker build process uses a multi-stage build to optimize image size:

```mermaid
flowchart TD
    Base["golang:1.24\nBase image"]-->LLVM["tinygo-llvm\nDownload LLVM source"]
    LLVM-->LLVMBuild["tinygo-llvm-build\nBuild LLVM with Xtensa support"]
    LLVMBuild-->TinyGoBuild["tinygo-compiler-build\nBuild TinyGo"]
    TinyGoBuild-->Final["tinygo-compiler\nFinal slim image"]
```

Sources: [Dockerfile:1-44](), [.github/workflows/docker.yml:14-111](), [.github/workflows/llvm.yml:1-64]()

## Integration with Ecosystem

The CI/CD system triggers builds in related repositories after successful builds of the main TinyGo repository:

1. tinygo-org/drivers
2. tinygo-org/bluetooth
3. tinygo-org/tinyfs
4. tinygo-org/tinyfont
5. tinygo-org/tinydraw
6. tinygo-org/tinyterm

This ensures that changes in the TinyGo compiler are immediately tested against dependent libraries.

Sources: [.github/workflows/docker.yml:69-110]()

## Supported Go and LLVM Versions

TinyGo maintains compatibility with specific versions of Go and LLVM:

```mermaid
flowchart LR
    subgraph "Supported Go Versions"
        GO19["Go 1.19"]
        GO20["Go 1.20"]
        GO21["Go 1.21"]
        GO22["Go 1.22"]
        GO23["Go 1.23"]
        GO24["Go 1.24"]
    end
    
    subgraph "Supported LLVM Versions"
        LLVM15["LLVM 15"]
        LLVM16["LLVM 16"]
        LLVM17["LLVM 17"]
        LLVM18["LLVM 18"]
        LLVM19["LLVM 19"]
    end
    
    TinyGo["TinyGo"]
    
    GO19 --- TinyGo
    GO20 --- TinyGo
    GO21 --- TinyGo
    GO22 --- TinyGo
    GO23 --- TinyGo
    GO24 --- TinyGo
    
    TinyGo --- LLVM15
    TinyGo --- LLVM16
    TinyGo --- LLVM17
    TinyGo --- LLVM18
    TinyGo --- LLVM19
```

The CI/CD system tests TinyGo with both the oldest supported versions (Go 1.19, LLVM 15) and the newest versions (Go 1.24, LLVM 19) to ensure backward compatibility.

Sources: [GNUmakefile:13](), [builder/config.go:27-29](), [.circleci/config.yml:103-127]()

## CI/CD Configuration Files

Main configuration files for the TinyGo CI/CD system:

| File | Purpose |
|------|---------|
| `.github/workflows/linux.yml` | GitHub Actions workflow for Linux builds and tests |
| `.github/workflows/windows.yml` | GitHub Actions workflow for Windows builds and tests |
| `.github/workflows/build-macos.yml` | GitHub Actions workflow for macOS builds and tests |
| `.github/workflows/docker.yml` | GitHub Actions workflow for Docker image builds |
| `.github/workflows/llvm.yml` | GitHub Actions workflow for LLVM Docker image builds |
| `.circleci/config.yml` | CircleCI configuration for additional testing |
| `Dockerfile` | Definition for the TinyGo Docker image |
| `GNUmakefile` | Build rules used by CI/CD processes |

Sources: Repository root directory files

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/calls.go](compiler/calls.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/defer.go](compiler/defer.go)
- [compiler/func.go](compiler/func.go)
- [compiler/gc.go](compiler/gc.go)
- [compiler/interface.go](compiler/interface.go)
- [compiler/llvm.go](compiler/llvm.go)
- [interp/README.md](interp/README.md)
- [interp/compiler.go](interp/compiler.go)
- [interp/errors.go](interp/errors.go)
- [interp/interp.go](interp/interp.go)
- [interp/interpreter.go](interp/interpreter.go)
- [interp/memory.go](interp/memory.go)
- [interp/testdata/basic.ll](interp/testdata/basic.ll)
- [interp/testdata/basic.out.ll](interp/testdata/basic.out.ll)
- [testdata/calls.go](testdata/calls.go)
- [testdata/calls.txt](testdata/calls.txt)
- [testdata/interface.go](testdata/interface.go)
- [testdata/interface.txt](testdata/interface.txt)

</details>



This page provides an overview of the advanced features and optimization techniques in TinyGo that make it particularly well-suited for resource-constrained environments. TinyGo employs several sophisticated compiler technologies to minimize binary size, improve performance, and enable support for various platforms.

For specific implementation details about partial evaluation, refer to [Partial Evaluation](#6.1). For information about WebAssembly support, see [WebAssembly Support](#6.2). For details on size optimization techniques, refer to [Size Optimization Techniques](#6.3).

## Overview of Advanced Features

TinyGo implements several advanced compiler features that distinguish it from the standard Go compiler:

| Feature | Description | Primary Benefit |
|---------|-------------|-----------------|
| Partial Evaluation | Evaluates package initialization code at compile time | Reduces binary size and startup time |
| Interface Lowering | Transforms high-level interface operations to efficient low-level code | Improves performance and reduces code size |
| Defer Optimization | Implements an efficient defer mechanism | Reduces overhead of deferred calls |
| Precise Garbage Collection | Uses type information to accurately track pointers | Reduces memory usage and improves performance |
| WebAssembly Support | First-class support for WebAssembly target | Enables Go in browser and edge environments |
| Size Optimizations | Various techniques to minimize binary size | Creates smaller executables for constrained environments |

## Advanced Compilation Pipeline

The following diagram shows the advanced compilation features within TinyGo's pipeline:

```mermaid
flowchart TB
    Input["Go Source Code"] --> SSA["SSA Generation"]
    SSA --> InterpreterPass["Partial Evaluation\nInterpreter"]
    InterpreterPass --> InterfaceLower["Interface Lowering"]
    InterfaceLower --> DeferLower["Defer Implementation"]
    DeferLower --> GCPrep["GC Instrumentation"]
    GCPrep --> LLVMOpt["LLVM Optimization\nPasses"]
    LLVMOpt --> FinalOutput["Optimized Binary"]

    classDef phase fill:#eee,stroke:#333,stroke-width:1px;
    class Input,SSA,InterpreterPass,InterfaceLower,DeferLower,GCPrep,LLVMOpt,FinalOutput phase;
```

Sources: [compiler/compiler.go:297-314](compiler/compiler.go:297-314), [interp/interp.go:67-90](interp/interp.go:67-90)

## Partial Evaluation System

TinyGo's partial evaluation system is one of its most powerful advanced features. It evaluates package initialization code at compile time, significantly reducing binary size and startup time.

### Partial Evaluation Architecture

```mermaid
graph TB
    subgraph "Package Initialization"
        initAll["runtime.initAll()"]
        pkgInit1["package1.init()"]
        pkgInit2["package2.init()"]
        pkgInit3["package3.init()"]
        initAll --> pkgInit1
        initAll --> pkgInit2
        initAll --> pkgInit3
    end

    subgraph "Partial Evaluator"
        compiler["Instruction Compiler"]
        interpreter["Interpreter"]
        memory["Memory Manager"]
        compiler --> interpreter
        interpreter <--> memory
    end

    subgraph "Output"
        evaluated["Evaluated Constants"]
        runtime["Runtime Code"]
    end

    initAll --> compiler
    interpreter --> evaluated
    interpreter -- "Cannot evaluate" --> runtime

    classDef component fill:#eee,stroke:#333,stroke-width:1px;
    class initAll,pkgInit1,pkgInit2,pkgInit3,compiler,interpreter,memory,evaluated,runtime component;
```

Sources: [interp/interp.go:67-150](interp/interp.go:67-150), [interp/memory.go:34-48](interp/memory.go:34-48), [interp/compiler.go:64-76](interp/compiler.go:64-76)

The interpreter attempts to evaluate package initialization code at compile time. When it encounters operations that cannot be evaluated statically (like I/O operations), it emits runtime code instead. This approach allows for significant optimization of constants and initialization logic.

### Memory Management in Partial Evaluator

The memory management system in the partial evaluator is designed to be reversible, allowing the evaluator to roll back changes if it encounters code that cannot be evaluated at compile time:

```mermaid
graph TD
    subgraph "Memory Structure"
        memoryView["Memory View Layer"]
        parentView["Parent Memory View"]
        rootMemory["Runner Memory"]
        memoryView --> parentView
        parentView --> rootMemory
    end

    subgraph "Operations"
        load["Load Operation"]
        store["Store Operation"]
        extend["Extend Operation"]
        revert["Revert Operation"]
    end

    load --> memoryView
    store --> memoryView
    memoryView --> extend
    memoryView --> revert
    extend --> parentView
    revert -- "Erase Instructions" --> rootMemory

    classDef component fill:#eee,stroke:#333,stroke-width:1px;
    class memoryView,parentView,rootMemory,load,store,extend,revert component;
```

Sources: [interp/memory.go:64-103](interp/memory.go:64-103), [interp/interp.go:121-148](interp/interp.go:121-148)

## Interface Lowering

TinyGo implements an efficient interface system with a specialized lowering pass that transforms high-level interface operations to low-level code.

### Interface Structure and Type System

```mermaid
graph TD
    subgraph "Interface Value"
        typecode["Type Code Pointer"]
        value["Value Data"]
    end

    subgraph "Type Code System"
        typeRegistry["Type Registry"]
        methodSets["Method Sets"]
        typeInfo["Type Information"]
        typeRegistry --> methodSets
        typeRegistry --> typeInfo
    end

    subgraph "Operations"
        makeInterface["MakeInterface"]
        typeAssert["TypeAssert"]
        methodCall["Interface Method Call"]
    end

    makeInterface --> typecode
    makeInterface --> value
    typeAssert --> typecode
    methodCall --> typecode
    methodCall --> value
    typecode --> typeRegistry

    classDef component fill:#eee,stroke:#333,stroke-width:1px;
    class typecode,value,typeRegistry,methodSets,typeInfo,makeInterface,typeAssert,methodCall component;
```

Sources: [compiler/interface.go:76-84](compiler/interface.go:76-84), [compiler/interface.go:120-205](compiler/interface.go:120-205)

TinyGo's interface implementation uses a typecode-based system. Each interface value consists of a typecode (pointer to type metadata) and a value. Type assertions and interface method calls are resolved through this typecode.

### Key Interface Operations

| Operation | Implementation | LLVM Translation |
|-----------|----------------|------------------|
| MakeInterface | Create typecode and pack value | Typecode pointer + value pointer |
| TypeAssert | Compare typecode or check implementation | Branch based on typecode comparison |
| Method Call | Lookup method in typecode's method table | Indirect function call with context |

Sources: [compiler/interface.go:72-85](compiler/interface.go:72-85), [compiler/interface.go:683-765](compiler/interface.go:683-765), [testdata/interface.go:124-156](testdata/interface.go:124-156)

## Defer Implementation

TinyGo implements the `defer` keyword through a sophisticated transformation of functions that use deferred calls.

### Defer Mechanism

```mermaid
flowchart TB
    subgraph "Function Entry"
        create["Create defer pointer (null)"]
        createFrame["Create defer frame (if recover)"]
    end

    subgraph "Each defer Statement"
        allocDeferStruct["Allocate defer struct"]
        storeNext["Store pointer to next defer"]
        storeCallback["Store callback function"]
        storeParams["Store parameters"]
        updateHead["Update head pointer"]
        
        allocDeferStruct --> storeNext
        storeNext --> storeCallback
        storeCallback --> storeParams
        storeParams --> updateHead
    end

    subgraph "Function Exit"
        runDefers["Run all deferred functions"]
    end

    create --> createFrame
    createFrame --> allocDeferStruct
    updateHead --> runDefers

    classDef phase fill:#eee,stroke:#333,stroke-width:1px;
    class create,createFrame,allocDeferStruct,storeNext,storeCallback,storeParams,updateHead,runDefers phase;
```

Sources: [compiler/defer.go:54-65](compiler/defer.go:54-65), [compiler/defer.go:266-420](compiler/defer.go:266-420), [compiler/defer.go:424-489](compiler/defer.go:424-489)

### Panic and Recovery Support

TinyGo supports the standard Go panic and recover mechanism on most architectures through a setjmp/longjmp-like construct:

```mermaid
flowchart LR
    subgraph "Normal Execution"
        tryBlock["Function Body"]
        deferBlock["Run Defers"]
        returnBlock["Return"]
        tryBlock --> deferBlock
        deferBlock --> returnBlock
    end

    subgraph "Panic Recovery"
        landingPad["Landing Pad"]
        recoverDeferBlock["Run Defers"]
        recoverBlock["Recover Block"]
        landingPad --> recoverDeferBlock
        recoverDeferBlock --> recoverBlock
    end

    panic["Panic Call"] -. "Jump to" .-> landingPad
    tryBlock -. "Setup checkpoint" .-> landingPad

    classDef block fill:#eee,stroke:#333,stroke-width:1px;
    class tryBlock,deferBlock,returnBlock,landingPad,recoverDeferBlock,recoverBlock,panic block;
```

Sources: [compiler/defer.go:89-104](compiler/defer.go:89-104), [compiler/defer.go:109-229](compiler/defer.go:109-229)

The panic and recover mechanism is implemented using architecture-specific inline assembly that saves the current execution state. When a panic occurs, control is transferred to a landing pad that runs deferred functions and either continues panicking or returns to the recover point.

## Garbage Collection and Memory Management

TinyGo implements a precise garbage collection system that can track pointers accurately.

### Pointer Tracking System

```mermaid
graph TB
    subgraph "Compiler Analysis"
        pointerTypes["Identify Pointer Types"]
        pointerValues["Track Pointer Values"]
        objectLayouts["Generate Object Layouts"]
    end

    subgraph "Runtime GC"
        markPhase["Mark Phase"]
        sweepPhase["Sweep Phase"]
    end

    pointerTypes --> pointerValues
    pointerValues --> objectLayouts
    objectLayouts --> markPhase
    markPhase --> sweepPhase

    classDef component fill:#eee,stroke:#333,stroke-width:1px;
    class pointerTypes,pointerValues,objectLayouts,markPhase,sweepPhase component;
```

Sources: [compiler/gc.go:15-33](compiler/gc.go:15-33), [compiler/gc.go:55-79](compiler/gc.go:55-79), [compiler/llvm.go:223-335](compiler/llvm.go:223-335)

TinyGo's garbage collector system relies on accurate type information to identify and track pointers. The compiler inserts tracking calls at appropriate locations to ensure the garbage collector can find all live pointers.

### Memory Optimization Techniques

| Technique | Description | Benefit |
|-----------|-------------|---------|
| Static Memory Allocation | Allocate objects at compile time when possible | Reduces heap usage |
| Escape Analysis | Detect when objects don't escape their function | Enables stack allocation |
| Object Layout Optimization | Compact object representations | Reduces memory usage |
| Pointer Packing | Pack small values directly into pointers | Avoids allocations |

Sources: [compiler/llvm.go:57-156](compiler/llvm.go:57-156), [compiler/calls.go:72-106](compiler/calls.go:72-106)

## Function Values and Closures

TinyGo implements an efficient representation of function values and closures that works well with its compilation model.

### Function Value Representation

```mermaid
graph TD
    subgraph "Function Value"
        context["Context Pointer"]
        funcPtr["Function Pointer"]
    end

    subgraph "Function Types"
        direction TB
        regularFunc["Regular Function"]
        closure["Closure"]
        method["Method Value"]
        interfaceMethod["Interface Method"]
    end

    regularFunc -- "null context" --> context
    closure -- "capture variables" --> context
    method -- "receiver object" --> context
    interfaceMethod -- "interface value" --> context
    
    regularFunc --> funcPtr
    closure --> funcPtr
    method --> funcPtr
    interfaceMethod --> funcPtr

    classDef component fill:#eee,stroke:#333,stroke-width:1px;
    class context,funcPtr,regularFunc,closure,method,interfaceMethod component;
```

Sources: [compiler/func.go:14-48](compiler/func.go:14-48), [compiler/func.go:98-119](compiler/func.go:98-119)

Function values in TinyGo consist of two parts: a context pointer and a function pointer. The context pointer holds captured variables for closures or the receiver for method values. For regular functions, the context pointer is null.

### Function Call Mechanism

```mermaid
flowchart TB
    funcValue["Function Value"]
    extractContext["Extract Context"]
    extractFuncPtr["Extract Function Pointer"]
    call["Call Function with Context"]

    funcValue --> extractContext
    funcValue --> extractFuncPtr
    extractContext --> call
    extractFuncPtr --> call

    classDef step fill:#eee,stroke:#333,stroke-width:1px;
    class funcValue,extractContext,extractFuncPtr,call step;
```

Sources: [compiler/func.go:26-41](compiler/func.go:26-41), [compiler/calls.go:72-89](compiler/calls.go:72-89)

When calling a function value, TinyGo extracts both the context pointer and the function pointer, then calls the function with the context pointer as an additional parameter.

## Parameter Passing Optimizations

TinyGo implements optimizations in how parameters are passed to functions, especially for small structs and aggregates.

### Parameter Expansion

```mermaid
flowchart TB
    subgraph "Parameter Types"
        direction LR
        smallStruct["Small Struct"]
        largeStruct["Large Struct"]
        scalar["Scalar Values"]
    end

    subgraph "Expansion"
        expandFields["Expand to Individual Fields"]
        passAsStruct["Pass as Complete Struct"]
        passAsScalar["Pass as Scalar"]
    end

    smallStruct --> expandFields
    largeStruct --> passAsStruct
    scalar --> passAsScalar

    classDef type fill:#eee,stroke:#333,stroke-width:1px;
    class smallStruct,largeStruct,scalar,expandFields,passAsStruct,passAsScalar type;
```

Sources: [compiler/calls.go:93-105](compiler/calls.go:93-105), [compiler/calls.go:130-149](compiler/calls.go:130-149)

TinyGo optimizes parameter passing by expanding small structs into individual fields when calling functions. This can reduce overhead, especially for small values that could otherwise require unnecessary memory allocations.

### Struct Field Handling

| Struct Type | Field Count | Handling |
|-------------|-------------|----------|
| Small structs (≤ 3 fields) | 1-3 | Expanded to individual fields |
| Interface values | 2 | Typecode and value pointers |
| Slices | 3 | Data, length, and capacity |
| String | 2 | Data pointer and length |
| Complex numbers | 2 | Real and imaginary parts |

Sources: [compiler/calls.go:153-187](compiler/calls.go:153-187), [compiler/calls.go:245-296](compiler/calls.go:245-296)

## Conclusion

TinyGo's advanced features enable it to generate efficient code for resource-constrained environments. Through partial evaluation, interface lowering, optimized defer implementation, precise garbage collection, and various other optimizations, TinyGo achieves smaller binary sizes and better performance than would otherwise be possible.

For more detailed information about specific advanced features, refer to the related pages:
- [Partial Evaluation](#6.1) for details on TinyGo's compile-time evaluation system
- [WebAssembly Support](#6.2) for information about TinyGo's WebAssembly capabilities
- [Size Optimization Techniques](#6.3) for specifics on binary size reduction approaches

---

# Page: Partial Evaluation

# Partial Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/llvm.go](compiler/llvm.go)
- [interp/README.md](interp/README.md)
- [interp/compiler.go](interp/compiler.go)
- [interp/errors.go](interp/errors.go)
- [interp/interp.go](interp/interp.go)
- [interp/interpreter.go](interp/interpreter.go)
- [interp/memory.go](interp/memory.go)
- [interp/testdata/basic.ll](interp/testdata/basic.ll)
- [interp/testdata/basic.out.ll](interp/testdata/basic.out.ll)

</details>



Partial evaluation in TinyGo is an advanced compilation optimization that executes as much initialization code as possible at compile time rather than at runtime. This technique significantly reduces binary size, improves memory efficiency, and allows constants to be stored in flash memory instead of RAM on microcontrollers. While [Size Optimization Techniques](#6.3) addresses general code size reduction, partial evaluation specifically focuses on optimizing the initialization code.

## Purpose and Benefits

Go programs typically initialize global variables through initialization functions rather than with constant initializers. For instance, a simple array declaration:

```go
var foo = []byte{1, 2, 3, 4}
```

Is transformed by the Go compiler into something resembling:

```go
var foo []byte

func init() {
    foo = make([]byte, 4)
    foo[0] = 1
    foo[1] = 2
    foo[2] = 3
    foo[3] = 4
}
```

This approach has several disadvantages for embedded systems and WebAssembly targets:

1. **Increased code size** - initialization code takes up space
2. **Runtime overhead** - initialization must execute at program start
3. **Memory inefficiency** - constants that could be in flash must be in RAM

The partial evaluator addresses these issues by evaluating package initialization functions during compilation, producing optimized global initializers instead of runtime code.

Sources: [interp/README.md:1-120]()

## System Architecture

The partial evaluation system consists of three main components that work together to interpret and evaluate initialization code at compile time.

```mermaid
flowchart TB
    subgraph "Partial Evaluation System"
        direction TB
        Compiler["Compiler"] --> Interpreter["Interpreter"]
        Interpreter --> MemoryManager["Memory Manager"]
        
        Compiler -->|"Compiled Functions"| FunctionCache["Function Cache"]
        FunctionCache -->|"Lookup"| Interpreter
        Interpreter -->|"Memory Operations"| MemoryManager
        MemoryManager -->|"State Changes"| Interpreter
    end
    
    LLVM["LLVM IR"] -->|"Input"| Compiler
    Interpreter -->|"Evaluated Globals"| OptimizedLLVM["Optimized LLVM IR"]
    
    subgraph "Key Operations"
        direction LR
        CompileFunction["compileFunction()"]
        RunEvaluation["Run/RunFunc()"]
        MemoryRollback["Memory Rollback"]
    end
    
    Compiler --- CompileFunction
    Interpreter --- RunEvaluation
    MemoryManager --- MemoryRollback
```

Sources: [interp/interp.go:1-320](), [interp/README.md:30-76]()

### Compiler Component

The compiler component transforms LLVM IR functions into an intermediate representation that's easier to interpret. Its primary job is extracting all necessary data from instructions to minimize CGo calls during interpretation.

The compiler:
1. Builds data structures representing the function's control flow
2. Pre-processes operands for each instruction
3. Creates a cached version of the function for efficient interpretation

The compilation occurs in the `compileFunction` method which converts LLVM functions into `function` structures containing `basicBlock` objects with pre-processed `instruction` elements.

```mermaid
flowchart LR
    llvmFn["LLVM Function"] --> Compiler["compileFunction()"]
    Compiler --> CompiledFn["Compiled Function"]
    
    subgraph "Function Structure"
        direction TB
        FnStruct["function {
            name: string
            params: []llvm.Value
            blocks: []*basicBlock
            locals: map[llvm.Value]int
        }"]
        
        BBStruct["basicBlock {
            phiNodes: []instruction
            instructions: []instruction
        }"]
        
        InstStruct["instruction {
            opcode: llvm.Opcode
            localIndex: int
            operands: []value
            llvmInst: llvm.Value
            name: string
        }"]
        
        FnStruct --> BBStruct
        BBStruct --> InstStruct
    end
    
    CompiledFn --- FnStruct
```

Sources: [interp/compiler.go:1-70](), [interp/compiler.go:65-370]()

### Interpreter Component

The interpreter executes the compiled function representation at compile time. It processes each instruction sequentially, maintaining a memory state that tracks all modifications to globals and local variables.

The interpreter can:
1. Execute most LLVM instructions directly
2. Handle function calls recursively
3. Detect operations that can't be evaluated at compile time
4. Fall back to runtime execution when necessary

The main execution happens in the `run` method of the `runner` struct, which evaluates functions instruction by instruction, maintaining state in a `memoryView`.

Key functions that interact with the interpreter include:
- `Run`: Evaluates the entire `runtime.initAll` function
- `RunFunc`: Evaluates a single package initializer
- `run`: Internal method that executes a single function

Sources: [interp/interpreter.go:15-904](), [interp/interp.go:65-150](), [interp/interp.go:205-287]()

### Memory Management

The memory manager maintains a representation of memory that can be modified during interpretation and rolled back if needed. This enables the "try and see" approach to partial evaluation.

Memory is organized as:
- **Objects**: Represent data that will be stored in globals
- **Values**: Working data used during interpretation
- **Memory Views**: Per-function activation record that tracks changes

```mermaid
flowchart TB
    subgraph "Memory Structure"
        direction TB
        
        MemoryView["memoryView {
            r: *runner
            parent: *memoryView
            objects: map[uint32]object
            instructions: []llvm.Value
        }"]
        
        Object["object {
            llvmGlobal: llvm.Value
            buffer: value
            size: uint32
            marked: uint8
            constant: bool
            ...
        }"]
        
        Value["value interface {
            len(): uint32
            clone(): value
            asPointer(): pointerValue
            asRawValue(): rawValue
            Uint(): uint64
            Int(): int64
            ...
        }"]
        
        PointerValue["pointerValue {
            pointer: uint64  // index << 32 | offset
        }"]
        
        LiteralValue["literalValue {
            value: interface{}
        }"]
        
        RawValue["rawValue {
            buf: []uint64
        }"]
        
        MemoryView --> Object
        Value --> PointerValue
        Value --> LiteralValue
        Value --> RawValue
    end
```

Key operations:
- **Clone**: Creates copies of objects for modification
- **Load/Store**: Manages memory access during interpretation
- **Extend**: Integrates changes from a child memory view into parent
- **Revert**: Rolls back changes when interpretation fails

Sources: [interp/memory.go:1-50](), [interp/memory.go:64-103](), [interp/memory.go:359-843]()

## Execution Flow

The partial evaluation process involves several steps and follows a specific workflow to evaluate initialization code.

```mermaid
sequenceDiagram
    participant Compiler as "TinyGo Compiler"
    participant InitAll as "runtime.initAll"
    participant Runner as "Runner"
    participant MemoryView as "Memory View"
    participant LLVM as "LLVM Module"
    
    Compiler->>Runner: Create runner (newRunner)
    Runner->>InitAll: Find initialization function
    Runner->>InitAll: Extract init calls
    
    loop For each init call
        Runner->>Runner: Set package name
        Runner->>Runner: Get function (getFunction)
        Runner->>Runner: run(fn, params, nil, indent)
        
        alt Successful interpretation
            Runner->>MemoryView: Extend parent memory
            Runner->>InitAll: Remove init call
        else Failed interpretation
            Runner->>MemoryView: revert()
            Runner->>InitAll: Keep init call for runtime
            Runner->>Runner: markExternalLoad(fn)
        end
    end
    
    Runner->>LLVM: Update global initializers
    Runner->>Compiler: Return optimized module
```

The execution begins with the `Run` function in `interp/interp.go`, which:

1. Creates a new runner for the LLVM module
2. Locates the `runtime.initAll` function
3. Extracts all initialization calls
4. Attempts to execute each initialization function
5. For successful executions, removes the initialization call and updates globals
6. For failed executions, keeps the call for runtime execution and marks affected globals

Sources: [interp/interp.go:65-150](), [interp/interpreter.go:15-203]()

## Error Handling and Recovery

A key feature of the partial evaluator is its ability to recover from operations that cannot be evaluated at compile time. The system includes several error types and recovery mechanisms.

### Recoverable Errors

The following errors are considered recoverable:
- `errIntegerAsPointer`: Attempting to use an integer as a pointer (memory-mapped I/O)
- `errUnsupportedInst`: Unsupported instructions
- `errUnsupportedRuntimeInst`: Instructions to be emitted at runtime
- `errMapAlreadyCreated`: Map already created
- `errLoopUnrolled`: Loop has been unrolled

When these errors occur during interpretation, the function's memory changes are reverted, and the function is left to execute at runtime.

### Error Tracking

Errors include:
- Source position information
- The instruction that caused the error
- A traceback for debugging

```
type Error struct {
    ImportPath string
    Inst       string
    Pos        token.Position
    Err        error
    Traceback  []ErrorLine
}
```

Sources: [interp/errors.go:1-96](), [interp/interpreter.go:135-139](), [interp/interpreter.go:561-582]()

## Implementation Details

### Memory Views and Rollback

Memory views are a key innovation that enable function interpretation to be rolled back when needed. Each function call creates a new memory view that tracks changes to objects.

The memory view contains:
- A reference to the parent memory view
- A map of modified objects
- A list of runtime instructions created during interpretation

When a function succeeds, its memory view is extended into the parent. When it fails, the memory view is discarded, effectively rolling back all changes.

```
func (mv *memoryView) extend(sub memoryView) {
    if mv.objects == nil && len(sub.objects) != 0 {
        mv.objects = make(map[uint32]object)
    }
    for key, value := range sub.objects {
        mv.objects[key] = value
    }
    mv.instructions = append(mv.instructions, sub.instructions...)
}
```

```
func (mv *memoryView) revert() {
    // Erase instructions in reverse order.
    for i := len(mv.instructions) - 1; i >= 0; i-- {
        llvmInst := mv.instructions[i]
        if llvmInst.IsAInstruction().IsNil() {
            continue
        }
        llvmInst.EraseFromParentAsInstruction()
    }
}
```

Sources: [interp/memory.go:64-103](), [interp/interpreter.go:561-582]()

### Special Case Handling

The interpreter includes special handling for various operations:

1. **Runtime Functions**: Functions like `runtime.printint64` and `runtime.hashmapGet` are executed at runtime.
2. **Memory Allocation**: `runtime.alloc` creates global variables instead of heap allocations.
3. **Loops**: Unrolling prevention to avoid excessive code generation.
4. **Switch Statements**: Full support for switch instructions.
5. **Interface Operations**: Support for interface method dispatch and type assertions.

Sources: [interp/interpreter.go:226-263](), [interp/interpreter.go:280-314](), [interp/interpreter.go:192-210]()

## Practical Impact

The partial evaluation system provides significant benefits for TinyGo applications:

### Size Reduction

Global variables with initializers are more efficiently stored and optimized by LLVM than runtime initialization code:

1. **Dead globals** can be eliminated completely
2. **Constant propagation** is improved
3. **Branch elimination** occurs when branching on constants

### Memory Optimization

On microcontrollers, constants can be stored in flash memory instead of RAM, which:
1. Reduces RAM usage
2. Preserves limited RAM for dynamic data
3. Takes advantage of typically larger flash memory

### Startup Performance

By eliminating runtime initialization code, application startup time is reduced, which is particularly important for embedded applications with strict timing requirements.

Sources: [interp/README.md:77-117]()

## Limitations

While the partial evaluator is powerful, it does have limitations:

1. **External Functions**: Cannot evaluate calls to external C functions
2. **Memory-Mapped I/O**: Operations on memory-mapped I/O must be done at runtime
3. **Reflection**: Some reflection operations cannot be evaluated at compile time
4. **Time-Dependent Code**: Code depending on runtime timestamps cannot be evaluated
5. **Scheduler Operations**: Task scheduling operations must run at runtime

Sources: [interp/interpreter.go:242-264](), [interp/errors.go:16-23]()

## Comparison with Go's Approach

TinyGo's partial evaluation is a direct response to Go's approach to variable initialization. While standard Go delegates most initialization to runtime, TinyGo attempts to move as much as possible to compile time.

This difference is most apparent with array and slice literals, where Go creates runtime initialization code, but TinyGo (after partial evaluation) generates direct global initializers.

Sources: [interp/README.md:94-117]()

---

# Page: WebAssembly Support

# WebAssembly Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/build.go](builder/build.go)
- [builder/jobs.go](builder/jobs.go)
- [builder/library.go](builder/library.go)
- [compileopts/config.go](compileopts/config.go)
- [compileopts/options.go](compileopts/options.go)
- [compileopts/options_test.go](compileopts/options_test.go)
- [compileopts/target.go](compileopts/target.go)
- [compiler/symbol.go](compiler/symbol.go)
- [compiler/testdata/errors.go](compiler/testdata/errors.go)
- [compiler/testdata/pragma.go](compiler/testdata/pragma.go)
- [compiler/testdata/pragma.ll](compiler/testdata/pragma.ll)
- [main.go](main.go)
- [main_test.go](main_test.go)
- [targets/wasi.json](targets/wasi.json)
- [targets/wasm.json](targets/wasm.json)
- [testdata/wasmexport-noscheduler.go](testdata/wasmexport-noscheduler.go)
- [testdata/wasmexport.go](testdata/wasmexport.go)
- [transform/testdata/allocs2.go](transform/testdata/allocs2.go)

</details>



This document covers TinyGo's WebAssembly (Wasm) support, explaining how Go programs are compiled to WebAssembly and how they can be used in browser and server environments. It details the compilation pipeline, build modes, special pragmas, and runtime considerations for WebAssembly targets.

## WebAssembly Targets Overview

TinyGo supports several WebAssembly target configurations:

```mermaid
flowchart TD
    subgraph "WebAssembly Targets"
        WASM["wasm\nBrowser-focused\nJavaScript interop"]
        WASIP1["wasip1\nWASI Preview 1\nStandalone environments"]
        WASIP2["wasip2\nWASI Preview 2\nModern component model"]
    end
    
    Target["tinygo -target=X"] --> WASM
    Target --> WASIP1
    Target --> WASIP2
    
    WASM --> |"Default Scheduler"| Asyncify["asyncify"]
    WASIP1 --> |"Default Scheduler"| Asyncify
    WASIP2 --> |"Default Scheduler"| Asyncify
    
    WASM --> |"GC Strategy"| PreciseGC["precise"]
    WASIP1 --> |"GC Strategy"| PreciseGC
    WASIP2 --> |"GC Strategy"| PreciseGC
```

Each WebAssembly target has specific configuration settings that define LLVM target parameters, enabled features, and runtime behavior:

| Target | Main Use Case | Default Scheduler | Build Tags | Stack Size |
|--------|--------------|-------------------|------------|------------|
| wasm   | Browser-based applications | asyncify | tinygo.wasm | 65536 bytes |
| wasip1 | WASI Preview 1 compatible environments | asyncify | tinygo.wasm | 65536 bytes |
| wasip2 | WASI Preview 2 component model | asyncify | tinygo.wasm | 65536 bytes |

Sources: [targets/wasm.json:1-30](), [targets/wasi.json:1-4](), [compileopts/target.go:187-204]()

## WebAssembly Compilation Pipeline

The process of compiling Go code to WebAssembly in TinyGo follows this pipeline:

```mermaid
flowchart TB
    GoSrc["Go Source Code"] --> Loader["Package Loader"]
    Loader --> SSA["SSA Generation"]
    SSA --> |"Lower to LLVM IR"| Compiler["TinyGo Compiler"]
    Compiler --> LLVMIR["LLVM IR"]
    LLVMIR --> WasmOpt["WebAssembly Optimizations"]
    WasmOpt --> WasmBin["WebAssembly Binary (.wasm)"]
    
    subgraph "WebAssembly-Specific Processing"
        WasmPragmas["Process WebAssembly Pragmas\n//go:wasmimport\n//go:wasmexport"]
        WasmFeatures["Apply WebAssembly Features\n+bulk-memory\n+mutable-globals"]
        LLVMPasses["LLVM Optimization Passes"]
    end
    
    WasmPragmas -.-> Compiler
    WasmFeatures -.-> WasmOpt
    LLVMPasses -.-> WasmOpt
```

The key steps in this process include:

1. Go source code is parsed and loaded by the package loader
2. The code is converted to SSA (Static Single Assignment) form
3. The TinyGo compiler lowers the SSA to LLVM IR with special processing for WebAssembly
4. WebAssembly-specific optimizations are applied
5. The LLVM backend generates a WebAssembly binary file (.wasm)

Sources: [builder/build.go:100-215](), [main.go:755-779]()

## WebAssembly Special Pragmas

TinyGo provides special pragmas that enable interoperability with the host environment (browser or WASI runtime).

### Importing External Functions

To import functions from JavaScript or another WebAssembly module:

```go
//go:wasmimport modulename functionname
func ImportedFunction(param1 int32, param2 float64) int32
```

This pragma generates appropriate entries in the WebAssembly import section. The imported function must have compatible parameter and return types for WebAssembly.

### Exporting Go Functions

To export Go functions so they can be called from JavaScript or other modules:

```go
//go:wasmexport functionname
func ExportedFunction(param1 int32, param2 float64) int32 {
    // Implementation
}
```

This pragma adds the function to the WebAssembly export section, making it callable from the host environment.

Sources: [compiler/symbol.go:266-297](), [compiler/testdata/pragma.go:77-92](), [testdata/wasmexport-noscheduler.go:21-41]()

## WebAssembly Build Modes

TinyGo supports three build modes for WebAssembly targets:

```mermaid
flowchart TD
    subgraph "WebAssembly Build Modes"
        Default["default\nCommand mode\nEntry: _start"]
        CShared["c-shared\nReactor mode\nEntry: _initialize"]
        WASILegacy["wasi-legacy\nCompatibility mode\nEntry: _start"]
    end
    
    BuildMode["tinygo -buildmode=X"] --> Default
    BuildMode --> CShared
    BuildMode --> WASILegacy
    
    Default --> WasmEntryCommand["runtime.wasmEntryCommand"]
    CShared --> WasmEntryReactor["runtime.wasmEntryReactor"]
    WASILegacy --> WasmEntryLegacy["runtime.wasmEntryLegacy"]
    
    WasmEntryCommand --> |"Export as"| StartFunc["_start()"]
    WasmEntryReactor --> |"Export as"| InitFunc["_initialize()"]
    WasmEntryLegacy --> |"Export as"| LegacyStartFunc["_start()"]
    
    StartFunc --> |"Called on"| ModuleLoad["Module load (command)"]
    InitFunc --> |"Called explicitly by"| HostEnv["Host environment (reactor)"]
    LegacyStartFunc --> |"Called on"| LegacyLoad["Module load (WASI legacy)"]
```

The build modes affect how the WebAssembly module interacts with its host environment:

| Build Mode | Main Entry Point | Use Case | Behavior |
|------------|-----------------|----------|----------|
| default | _start | Standalone WebAssembly module | Automatically runs main() when loaded |
| c-shared | _initialize | Library WebAssembly module | Host must explicitly call _initialize() |
| wasi-legacy | _start | Legacy WASI compatibility | Compatible with older WASI runtimes |

Sources: [compileopts/options.go:11-17](), [compiler/symbol.go:276-291](), [main_test.go:558-606]()

## Runtime Considerations for WebAssembly

### Goroutine Scheduling

TinyGo offers different scheduler options for WebAssembly targets:

1. **asyncify**: Default scheduler for WebAssembly targets. It enables goroutine support using LLVM's Asyncify pass, allowing for concurrency in browsers or WASI environments.

2. **none**: Disables goroutine scheduling. This is useful for simpler applications or when performance is critical.

You can specify a scheduler with the `-scheduler` flag:
```
tinygo build -target=wasm -scheduler=none main.go
```

### Panic Handling Strategies

TinyGo provides two panic strategies for WebAssembly:

1. **print**: The default strategy. Panics print an error message before terminating. This provides more debugging information but increases binary size.

2. **trap**: Panics cause a WebAssembly trap instruction. This is more efficient but provides less debugging information.

You can specify a panic strategy with the `-panic` flag:
```
tinygo build -target=wasm -panic=trap main.go
```

This is particularly useful for WebAssembly targets where minimizing binary size is important.

Sources: [compileopts/options.go:11-17](), [compileopts/config.go:108-149](), [compileopts/config.go:186-189](), [main_test.go:481-529]()

## JavaScript Interoperability

WebAssembly modules compiled with TinyGo can interoperate with JavaScript in browser environments:

```mermaid
flowchart LR
    subgraph "TinyGo WebAssembly Module"
        GoFunc["Go Function"]
        JSImport["//go:wasmimport js func"]
    end
    
    subgraph "JavaScript Host Environment"
        JSFunc["JavaScript Function"]
        GoExport["Exported Go Function"]
    end
    
    GoFunc -->|"//go:wasmexport"| GoExport
    JSFunc -->|"wasm-import-name"| JSImport
    
    JSImport -->|"call"| JSFunc
    GoExport -->|"call"| GoFunc
```

### Example: Exporting Functions to JavaScript

```go
//go:wasmexport hello
func hello() {
    println("hello!")
}

//go:wasmexport add
func add(a, b int32) int32 {
    println("called add:", a, b)
    return a + b
}
```

### Example: Importing Functions from JavaScript

```go
//go:wasmimport tester callOutside
func callOutside(a, b int32) int32

//go:wasmexport reentrantCall
func reentrantCall(a, b int32) int32 {
    println("reentrantCall:", a, b)
    result := callOutside(a, b)
    println("reentrantCall result:", result)
    return result
}
```

Sources: [testdata/wasmexport-noscheduler.go:21-41](), [main_test.go:544-597](), [compiler/testdata/errors.go:8-107]()

## Size Optimization for WebAssembly

TinyGo applies several optimizations to reduce WebAssembly binary size:

1. **Dead code elimination**: Unused functions are removed
2. **Function inlining**: Small functions are inlined when beneficial
3. **LLVM optimization passes**: Multiple passes for size reduction
4. **Panic strategy selection**: Using `-panic=trap` reduces binary size
5. **Scheduler selection**: Using `-scheduler=none` can reduce binary size for applications that don't need goroutines

WebAssembly binary size impacts download times and startup performance, especially in browser environments.

Allocations in WebAssembly are also optimized to reduce memory usage:

```go
// This allocation can't be stack-allocated because it's too large
s := make([]byte, 300) // Allocated on the heap

// This allocation can be stack-allocated
s := make([]byte, 100) // May be allocated on the stack if possible
```

Sources: [transform/testdata/allocs2.go:18-76](), [compileopts/config.go:210-217]()

## Testing WebAssembly Support

TinyGo includes comprehensive tests for WebAssembly support:

1. **WebAssembly export tests**: Verify that functions can be properly exported and called from JavaScript
2. **WebAssembly import tests**: Verify that imported functions can be called from Go code
3. **Build mode tests**: Verify that different build modes work correctly
4. **Scheduler tests**: Verify that different scheduler options work correctly

These tests ensure that WebAssembly support in TinyGo works correctly across different environments and configurations.

Sources: [main_test.go:473-843](), [testdata/wasmexport.go:1-53](), [testdata/wasmexport-noscheduler.go:1-41]()

## Limitations and Considerations

When working with WebAssembly in TinyGo, consider these limitations:

1. **Browser API access**: Browser APIs must be accessed through imported JavaScript functions
2. **Memory model**: WebAssembly has a linear memory model which affects how memory is managed
3. **Binary size**: WebAssembly binary size affects download and startup time in browsers
4. **Function signatures**: WebAssembly has limited parameter and return value types (numbers, pointers)
5. **Compatibility**: Different WebAssembly runtimes may have varying levels of support for WASI features

Sources: [compileopts/options_test.go:10-136](), [compiler/testdata/errors.go:8-107]()

---

# Page: Size Optimization Techniques

# Size Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/sizes_test.go](builder/sizes_test.go)
- [compiler/calls.go](compiler/calls.go)
- [compiler/compiler.go](compiler/compiler.go)
- [compiler/defer.go](compiler/defer.go)
- [compiler/func.go](compiler/func.go)
- [compiler/gc.go](compiler/gc.go)
- [compiler/interface.go](compiler/interface.go)
- [compiler/llvm.go](compiler/llvm.go)
- [interp/README.md](interp/README.md)
- [interp/compiler.go](interp/compiler.go)
- [interp/errors.go](interp/errors.go)
- [interp/interp.go](interp/interp.go)
- [interp/interpreter.go](interp/interpreter.go)
- [interp/memory.go](interp/memory.go)
- [interp/testdata/basic.ll](interp/testdata/basic.ll)
- [interp/testdata/basic.out.ll](interp/testdata/basic.out.ll)
- [src/examples/memstats/memstats.go](src/examples/memstats/memstats.go)
- [src/runtime/gc_blocks.go](src/runtime/gc_blocks.go)
- [src/runtime/gc_conservative.go](src/runtime/gc_conservative.go)
- [src/runtime/gc_custom.go](src/runtime/gc_custom.go)
- [src/runtime/gc_globals.go](src/runtime/gc_globals.go)
- [src/runtime/gc_leaking.go](src/runtime/gc_leaking.go)
- [src/runtime/gc_none.go](src/runtime/gc_none.go)
- [src/runtime/mstats.go](src/runtime/mstats.go)
- [src/runtime/os_windows.go](src/runtime/os_windows.go)
- [testdata/calls.go](testdata/calls.go)
- [testdata/calls.txt](testdata/calls.txt)
- [testdata/interface.go](testdata/interface.go)
- [testdata/interface.txt](testdata/interface.txt)

</details>



This page documents the key techniques TinyGo uses to minimize binary size, which is a critical concern for embedded systems and WebAssembly targets. These techniques work together to produce extremely compact binaries without sacrificing necessary functionality.

For information on performance optimization techniques, see [Advanced Features](#6). For WebAssembly-specific optimizations, see [WebAssembly Support](#6.2).

## Overview of Size Optimization Approaches

TinyGo uses a multi-faceted approach to minimize binary size:

```mermaid
flowchart TD
    A["Compiler Configuration"] --> B["SizeLevel Parameter"]
    A --> C["LLVM Optimization Levels"]
    
    D["Code Generation Strategies"] --> E["Interface Lowering"]
    D --> F["Function Value Optimization"]
    D --> G["Defer Mechanism"]
    
    H["Memory Optimizations"] --> I["Pluggable GC Strategies"]
    H --> J["Compact Type Representations"]
    
    K["Partial Evaluation"] --> L["Compile-time initialization"]
    K --> M["Dead Code Elimination"]
    
    N["Linking Optimizations"] --> O["Unused Symbol Removal"]
    N --> P["Library Size Reduction"]
```

Sources: [compiler/compiler.go:41-62](), [interp/interpreter.go:1-40](), [compiler/interface.go:1-42]()

## Compiler Size Settings

TinyGo provides explicit compiler settings to control binary size optimization:

### Size Optimization Level

The `SizeLevel` parameter in the compiler configuration controls how aggressively to optimize for size:

```mermaid
graph LR
    subgraph "Size Optimization Levels"
        L0["0: Default Balance"]
        L1["1: More Aggressive"]
        L2["2: Maximum Size Reduction"]
    end
    
    subgraph "Optimization Effects"
        E1["Binary Size"]
        E2["Performance"]
        E3["Compile Time"]
    end
    
    L0 --> E1
    L1 --> E1
    L2 --> E1
    
    L0 -.- E2
    L1 -.-> E2
    L2 ---> E2
```

The size level directly impacts how LLVM optimization passes are configured. Higher size levels may sacrifice some runtime performance for smaller binary size.

The level is specified via the `-opt=` flag, with `z` being the most aggressive size optimization.

Sources: [compiler/compiler.go:51](), [builder/sizes_test.go:121-122]()

## Interface Representation Optimization

TinyGo's interface implementation differs significantly from standard Go to optimize size.

### Interface Lowering

Interfaces are implemented using a compact runtime representation optimized for size:

```mermaid
graph TD
    subgraph "TinyGo Interface Representation"
        A["Interface Value"]
        B["Type Code"]
        C["Value Pointer"]
    end
    
    A --> B
    A --> C
    
    subgraph "Optimizations"
        D["Type Code Sharing"]
        E["Method Set Compaction"]
        F["Pointer Packing"]
    end
    
    B --> D
    C --> F
    B --> E
```

Instead of using the standard Go interface tables, TinyGo generates specialized type assertions and interface calls, significantly reducing binary size by:

1. Sharing type codes across identical types
2. Only including methods needed for interfaces
3. Using a compact two-field representation (typecode, value)
4. Packing small values directly inside pointers when possible

Sources: [compiler/interface.go:77-84](), [compiler/interface.go:120-154]()

## Memory Management Size Optimizations

Memory management is a significant component of binary size. TinyGo provides multiple garbage collection strategies with different size trade-offs.

### Pluggable Garbage Collection

TinyGo offers different memory management strategies to optimize binary size for different targets:

| GC Strategy | Description | Binary Size Impact | Use Case |
|-------------|-------------|-------------------|----------|
| `gc.none` | No allocation, compile-time only | Minimal | Size detection, tiny systems |
| `gc.leaking` | Allocates but never frees | Very small | Constrained systems with predictable memory use |
| `gc.conservative` | Traditional conservative GC | Moderate | General purpose embedded systems |
| `gc.precise` | Precise pointer tracking | Larger | Memory-constrained systems with long uptime |

Sources: [src/runtime/gc_none.go:3-42](), [src/runtime/gc_leaking.go:3-119](), [src/runtime/gc_conservative.go:1-30](), [src/runtime/gc_blocks.go:1-45]()

### Compact Type Layouts

TinyGo generates compact object layouts to minimize wasted space:

```mermaid
flowchart LR
    A["Object Layout"]
    B["Size Bitmap"]
    C["Pointer Bitmap"]
    
    A --> B
    A --> C
    
    subgraph "Layout Optimizations"
        D["Field Packing"]
        E["Pointer Collapsing"]
        F["Direct Value Embedding"]
    end
    
    B --> D
    C --> E
    C --> F
```

The runtime type system uses a compact representation of type information that is significantly smaller than the standard Go reflection system.

Sources: [compiler/llvm.go:223-314]()

## Partial Evaluation Engine

TinyGo implements a partial evaluation engine that executes initialization code at compile time, significantly reducing binary size.

### Package Initialization Optimization

```mermaid
graph TD
    A["runtime.initAll()"] --> B["Package Initializers"]
    B --> C["Constant Initialization"]
    B --> D["Global Variables"]
    B --> E["Type Descriptors"]
    
    subgraph "Interpreter"
        F["Compile-time Execution"]
        G["Memory Simulation"]
        H["LLVM IR Transformation"]
    end
    
    C --> F
    D --> G
    E --> H
    
    F --> I["Reduced Runtime Code"]
    G --> J["Pre-initialized Data"]
    H --> K["Eliminated Function Calls"]
```

The interpreter executes as much initialization code as possible at compile time, including:

1. Constant computations and global initialization
2. Type reflection information construction
3. Initialization of complex data structures

This significantly reduces the amount of initialization code in the final binary and improves startup time.

Sources: [interp/interpreter.go:67-138](), [interp/memory.go:34-58]()

## Function and Closure Optimizations

Function values, closures, and defers are heavily optimized for size in TinyGo.

### Function Value Representation

TinyGo uses a compact representation for function values:

```mermaid
graph TD
    A["Function Value"] --> B["Context Pointer"]
    A --> C["Function Pointer"]
    
    D["Closure Value"] --> B
    D --> C
    
    subgraph "Optimizations"
        E["Context Packing"]
        F["Function Value Reuse"]
        G["Pointer Interning"]
    end
    
    B --> E
    C --> F
    E --> G
```

Function values are minimally represented as a pair of pointers: one for the context (if needed) and one for the function code itself. Small context values can be packed directly in the pointer.

Sources: [compiler/func.go:15-47]()

### Defer Implementation

TinyGo optimizes defer statements to minimize their size impact:

1. Defers in non-loop contexts can use stack allocations
2. Loop defers use heap allocations only when needed
3. Multiple defers are linked in a simple chain structure
4. Common defer patterns are specially optimized

Sources: [compiler/defer.go:29-50](), [compiler/defer.go:264-421]()

## LLVM Optimization Pipeline

TinyGo configures LLVM optimization passes specifically for size reduction when indicated.

### Size-Specific Optimizations

When the size optimization level is high, TinyGo applies specific LLVM passes focused on code size reduction:

1. Function inlining with size constraints
2. Global dead code elimination
3. Constant merging and propagation
4. Jump threading and block placement
5. Instruction combining focused on size

TinyGo's optimization pipeline is adjusted based on the SizeLevel parameter to prioritize size over performance when requested.

Sources: [compiler/compiler.go:208-244]()

## Binary Size Analysis Tools

TinyGo provides mechanisms to analyze and optimize binary size.

### Size Reporting

The `-size=full` flag provides detailed information about which parts of the program contribute most to the final binary size:

```
$ tinygo build -size=full -o=program.elf program.go
Code size:
    53% (4560 bytes): runtime
    31% (2012 bytes): main
    12% (980 bytes): internal/task
     3% (328 bytes): machine
...
```

This helps identify which packages are contributing most to binary size.

Sources: [builder/sizes_test.go:78-116]()

## Practical Size Optimization Techniques

When optimizing for binary size with TinyGo, consider these approaches:

1. Use the `-opt=z` flag for maximum size optimization
2. Choose an appropriate GC strategy for your memory constraints
3. Minimize reflection and interface use when possible
4. Evaluate the necessity of each imported package
5. Consider using conditional compilation for optional features
6. Review the size report to identify size hotspots
7. Implement initialization code that can be evaluated at compile time
8. Use stack allocation for temporary objects where possible

Sources: [builder/sizes_test.go:34-74]()