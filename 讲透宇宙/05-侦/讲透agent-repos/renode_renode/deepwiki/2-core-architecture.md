<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitmodules](.gitmodules)
- [ACKNOWLEDGEMENTS.rst](ACKNOWLEDGEMENTS.rst)
- [CHANGELOG.rst](CHANGELOG.rst)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [Renode.sln](Renode.sln)
- [Renode_NET.sln](Renode_NET.sln)
- [images/renode-screencast.svg](images/renode-screencast.svg)
- [src/Plugins/CoSimulationPlugin/CoSimulationPlugin.csproj](src/Plugins/CoSimulationPlugin/CoSimulationPlugin.csproj)
- [src/Plugins/CoSimulationPlugin/CoSimulationPlugin_NET.csproj](src/Plugins/CoSimulationPlugin/CoSimulationPlugin_NET.csproj)
- [src/Plugins/SystemCPlugin/SystemCPlugin_NET.csproj](src/Plugins/SystemCPlugin/SystemCPlugin_NET.csproj)
- [src/Renode/Properties/AssemblyInfo.template](src/Renode/Properties/AssemblyInfo.template)
- [src/Renode/Renode.csproj](src/Renode/Renode.csproj)
- [src/Renode/Renode_NET.csproj](src/Renode/Renode_NET.csproj)
- [tools/building/createAssemblyInfo.sh](tools/building/createAssemblyInfo.sh)
- [tools/version](tools/version)

</details>



This page provides a technical overview of Renode's core architecture, describing the foundational components that enable hardware emulation. This document covers the main architectural layers, key subsystems, and interaction patterns that form the backbone of the Renode framework.

For more detailed information about specific subsystems, see [Emulation Engine](#2.1), [Platform Description System](#2.2), and [CPU Emulation](#2.3).

## Architectural Overview

Renode is built around a modular architecture that enables flexible emulation of various hardware platforms. The core architecture consists of several interconnected subsystems that work together to provide a complete emulation environment.

### Key Components Diagram

```mermaid
graph TD
    subgraph "Core Framework"
        Infrastructure["Infrastructure/Core Engine"]
        PlatDesc["Platform Description System"]
        CPUEmul["CPU Emulation"]
        PeriphMods["Peripheral Models"]
        SysBus["System Bus"]
    end
    
    Infrastructure --- PlatDesc
    Infrastructure --- CPUEmul
    Infrastructure --- PeriphMods
    Infrastructure --- SysBus
    
    CPUEmul --- SysBus
    PeriphMods --- SysBus
    
    subgraph "User Interface Layer"
        Monitor["Monitor CLI"]
        TermUI["Terminal UI"]
    end
    
    Monitor --- Infrastructure
    TermUI --- Monitor
    
    subgraph "Platform Definitions"
        REPLFiles["Platform Definition Files (.repl)"]
        DTS["Device Tree Sources (.dts)"]
    end
    
    REPLFiles --> PlatDesc
    DTS --> PlatDesc
    
    subgraph "Extensions"
        Plugins["Plugin System"]
        CoSim["Co-Simulation"]
    end
    
    Plugins --- Infrastructure
    CoSim --- Infrastructure
```

Sources: [src/Renode/Renode.csproj:62-101](), [src/Infrastructure/src/Infrastructure.csproj]()

## Core Subsystems

### Infrastructure Layer

The Infrastructure layer provides the foundation upon which the entire Renode framework is built. It includes:

- **Machine** - Represents a complete emulated system with CPU, peripherals, and buses
- **EmulationManager** - Coordinates execution of one or more machines
- **TimeManager** - Controls the virtual time system
- **SystemBus** - Routes memory accesses and interrupts between components

```mermaid
classDiagram
    class Machine {
        +SetCPU()
        +RegisterPeripheral()
        +LoadPlatformDescription()
        +Start()
        +Pause()
    }
    
    class EmulationManager {
        +Instance
        +CurrentEmulation
        +CreateMachine()
        +StartAll()
        +PauseAll()
    }
    
    class TimeManager {
        +Quantum
        +CurrentTime
        +RegisterTimeHook()
        +ExecuteHooks()
    }
    
    class SystemBus {
        +Register()
        +Unregister()
        +ReadByte()
        +WriteByte()
        +ReadDoubleWord()
        +WriteDoubleWord()
        +FindMemory()
    }
    
    Machine --> SystemBus
    Machine --> TimeManager
    EmulationManager --> Machine
```

Sources: [src/Infrastructure/src/Infrastructure.csproj]()

### Platform Description System

The Platform Description System enables defining hardware platforms using a domain-specific language. It processes `.repl` files (Renode Platform Description Language) and instantiates the corresponding emulated hardware.

```mermaid
flowchart TD
    subgraph "Platform Description Processing"
        Input["Platform Description Files (.repl)"] --> CreationDriver["CreationDriver"]
        CreationDriver --> UsingsGraph["UsingsGraph"]
        CreationDriver --> VariableStore["VariableStore"]
        CreationDriver --> Parser["Syntax Parser"]
        
        Parser --> SyntaxTree["Syntax Tree"]
        SyntaxTree --> ObjectFactory["Object Factory"]
        
        ObjectFactory --> |"1. Create Objects"|Objects["Created Objects"]
        Objects --> |"2. Connect"|Connected["Connected Objects"]
        Connected --> |"3. Register"|Registered["Registered Peripherals"]
    end
```

Sources: [src/Renode/PlatformDescription/CreationDriver.cs](), [src/Renode/PlatformDescription/UsingsGraph.cs](), [src/Renode/PlatformDescription/VariableStore.cs](), [src/Renode/Renode.csproj:62-75]()

The Platform Description System follows these key steps:

1. **Parsing** - Reading platform description files and converting them to a syntax tree
2. **Dependency Resolution** - Using `UsingsGraph` to resolve dependencies between description files
3. **Object Creation** - Creating objects based on the syntax tree
4. **Connection** - Connecting objects based on the relationships defined in the description
5. **Registration** - Registering peripherals with the system bus

### CPU Emulation

Renode supports multiple CPU architectures through a common abstraction layer. Each CPU implementation provides instruction execution, register management, memory access, and interrupt handling capabilities.

```mermaid
classDiagram
    class BaseCPU {
        +PC: ulong
        +Step()
        +ExecuteBlock()
        +Reset()
        +SetRegisterUnsafe()
        +GetRegisterUnsafe()
    }
    
    class ARMv7MCore {
        -registers: RegisterValue[]
        +Thumbee: bool
        +ExecuteInstruction()
    }
    
    class RiscV32 {
        -registers: RegisterValue[]
        +CsrRegisters: Dictionary
        +ExecuteInstruction()
    }
    
    class RiscV64 {
        -registers: RegisterValue[]
        +CsrRegisters: Dictionary
        +ExecuteInstruction()
    }
    
    class X86CPU {
        -registers: X86Register[]
        +ExecuteInstruction()
    }
    
    BaseCPU <|-- ARMv7MCore
    BaseCPU <|-- RiscV32
    BaseCPU <|-- RiscV64
    BaseCPU <|-- X86CPU
```

Sources: [platforms/cpus/opentitan-earlgrey.repl:5-9](), [tests/platforms/SiFive-FU540.robot]()

CPUs in Renode can operate in different execution modes:
- **Single-step** - Execute one instruction at a time
- **Block execution** - Execute blocks of instructions for better performance
- **Continuous execution** - Run until explicitly stopped

### Peripheral Models

Peripherals represent various hardware components such as UARTs, timers, GPIO controllers, etc. They implement common interfaces to interact with the system bus and CPU.

```mermaid
classDiagram
    class IPeripheral {
        +Reset()
    }
    
    class IEmulationElement {
        +OnAttach()
        +OnDetach()
    }
    
    class IMemoryMapped {
        +ReadByte()
        +WriteByte()
        +ReadDoubleWord()
        +WriteDoubleWord()
    }
    
    class IIRQSource {
        +RaiseIRQ()
        +LowerIRQ()
    }
    
    class ITimeSink {
        +OnTimePassed()
    }
    
    class IKnownSize {
        +Size: long
    }
    
    class UART {
        +Transmit()
        +Receive()
        +IRQ: GPIO
    }
    
    class Timer {
        +SetTimeout()
        +Start()
        +Stop()
        +IRQ: GPIO
    }
    
    IPeripheral <|-- UART
    IPeripheral <|-- Timer
    IMemoryMapped <|-- UART
    IMemoryMapped <|-- Timer
    IIRQSource <|-- UART
    IIRQSource <|-- Timer
    ITimeSink <|-- Timer
    IKnownSize <|-- UART
    IKnownSize <|-- Timer
```

Sources: [platforms/cpus/opentitan-earlgrey.repl:48-58](), [tests/platforms/OpenTitan-EarlGrey.robot:66-69]()

### System Bus

The System Bus is the central communication mechanism in Renode, responsible for routing memory accesses between CPUs and peripherals and propagating interrupts.

```mermaid
graph TD
    CPU["CPU"] -- "Read/Write" --> SystemBus["System Bus"]
    
    SystemBus -- "Register(address, peripheral)" --> PeriphRegistry["Peripheral Registry"]
    
    subgraph "Memory Access"
        SystemBus -- "ReadByte(address)" --> MemoryMap["Memory Map"]
        SystemBus -- "WriteWord(address, value)" --> MemoryMap
        MemoryMap -- "Find Peripheral" --> PeriphRegistry
        MemoryMap -- "Access" --> Peripheral["Peripheral"]
    end
    
    subgraph "Interrupt Routing"
        Peripheral -- "RaiseIRQ()" --> IRQController["IRQ Controller"]
        IRQController -- "Signal CPU" --> CPU
    end
```

Sources: [tests/unit-tests/external-mmu.robot:76-117](), [platforms/cpus/opentitan-earlgrey.repl:232-237]()

## Plugin Architecture

Renode's functionality can be extended through plugins that integrate with the core framework. Plugins can add new peripherals, commands, or integration capabilities.

```mermaid
graph TD
    subgraph "Plugin System"
        PluginManager["Plugin Manager"]
        ExtPoints["Extension Points"]
    end
    
    subgraph "Core Plugins"
        TracePlugin["Trace Plugin"]
        SamplePlugin["Sample Command Plugin"]
    end
    
    subgraph "Integration Plugins"
        WiresharkPlugin["Wireshark Plugin"]
        SystemCPlugin["SystemC Plugin"]
        CoSimPlugin["Co-Simulation Plugin"]
    end
    
    PluginManager --> ExtPoints
    ExtPoints --> TracePlugin
    ExtPoints --> SamplePlugin
    ExtPoints --> WiresharkPlugin
    ExtPoints --> SystemCPlugin
    ExtPoints --> CoSimPlugin
```

Sources: [src/Renode/Renode.csproj:200-219](), [src/Plugins/WiresharkPlugin/WiresharkPlugin.csproj](), [src/Plugins/CoSimulationPlugin/CoSimulationPlugin.csproj](), [src/Plugins/SystemCPlugin/SystemCPlugin_NET.csproj]()

## Communication and Integration

Components in Renode communicate through several mechanisms:

1. **Memory-mapped I/O** - CPUs access peripherals by reading/writing to memory addresses
2. **Interrupts** - Peripherals signal CPUs through interrupt controllers
3. **Events** - Components can publish and subscribe to events
4. **Direct method calls** - For synchronous interactions between components

```mermaid
graph TD
    subgraph "Communication Mechanisms"
        MMIO["Memory-Mapped I/O"]
        Interrupts["Interrupt System"]
        Events["Event System"]
        DirectCalls["Direct Method Calls"]
    end
    
    subgraph "Components"
        CPU["CPU"]
        Peripheral["Peripheral"]
        SysBus["System Bus"]
        IRQCtrl["IRQ Controller"]
    end
    
    CPU -- "Read/Write" --> MMIO
    MMIO -- "Route Access" --> SysBus
    SysBus -- "Forward Access" --> Peripheral
    
    Peripheral -- "Raise IRQ" --> Interrupts
    Interrupts -- "Forward" --> IRQCtrl
    IRQCtrl -- "Signal" --> CPU
    
    Events -- "Publish/Subscribe" --> CPU
    Events -- "Publish/Subscribe" --> Peripheral
    
    CPU -- "Call Method" --> DirectCalls
    DirectCalls -- "Execute" --> Peripheral
```

Sources: [platforms/cpus/opentitan-earlgrey.repl:232-237](), [tests/unit-tests/external-mmu.robot:43-62]()

## Platform Definition Example

To illustrate how these components work together, here's a simplified view of a platform definition and how it maps to the core architecture:

```mermaid
graph TB
    subgraph "Platform Definition (.repl file)"
        CPUDef["cpu: CPU.RiscV32 @ sysbus"]
        MemDef["memory: Memory.MappedMemory @ sysbus"]
        UARTDef["uart: UART.OpenTitan_UART @ sysbus"]
        TimerDef["timer: Timers.OpenTitan_Timer @ sysbus"]
    end
    
    subgraph "Instantiated Components"
        CPU["RiscV32 CPU Instance"]
        Memory["MappedMemory Instance"]
        UART["UART Peripheral Instance"]
        Timer["Timer Peripheral Instance"]
        SysBus["System Bus Instance"]
    end
    
    CPUDef --> |"Instantiate"|CPU
    MemDef --> |"Instantiate"|Memory
    UARTDef --> |"Instantiate"|UART
    TimerDef --> |"Instantiate"|Timer
    
    CPU --> |"Connect"|SysBus
    Memory --> |"Register at 0x10000000"|SysBus
    UART --> |"Register at 0x40000000"|SysBus
    Timer --> |"Register at 0x40100000"|SysBus
    
    UART --> |"IRQ"|CPU
    Timer --> |"IRQ"|CPU
```

Sources: [platforms/cpus/opentitan-earlgrey.repl](), [scripts/single-node/opentitan-earlgrey.resc]()

## Virtual Time System

Renode implements a virtual time system where time advances based on CPU execution and peripheral events, rather than wall clock time. This enables deterministic emulation and precise control of execution.

```mermaid
graph TD
    subgraph "Virtual Time System"
        TimeManager["Time Manager"]
        VirtualTimer["Virtual Timers"]
        CPUTimer["CPU Time Accounting"]
    end
    
    subgraph "Time Consumers"
        CPU["CPU"]
        Timer["Timer Peripheral"]
        UART["UART Peripheral"]
        EmulationEngine["Emulation Engine"]
    end
    
    TimeManager -- "Advance Time" --> VirtualTimer
    CPU -- "Report Time" --> CPUTimer
    CPUTimer -- "Update" --> TimeManager
    
    VirtualTimer -- "Time Events" --> Timer
    VirtualTimer -- "Time Events" --> UART
    TimeManager -- "Synchronize" --> EmulationEngine
```

Sources: [tests/unit-tests/virtual-time.robot](), [tests/unit-tests/profiler-trace.robot:59-72]()

## Cross-cutting Concerns

Several cross-cutting concerns span multiple components of the core architecture:

1. **Logging and Diagnostics** - Comprehensive logging system for debugging and analysis
2. **State Serialization** - Ability to save and restore emulation state
3. **Performance Monitoring** - Tracking and optimizing emulation performance
4. **Testing Infrastructure** - Automated testing of the emulation framework

These concerns are implemented as services that integrate with the various architectural components.

Sources: [tests/tests.yaml](), [tests/unit-tests/profiler-trace.robot]()

---

