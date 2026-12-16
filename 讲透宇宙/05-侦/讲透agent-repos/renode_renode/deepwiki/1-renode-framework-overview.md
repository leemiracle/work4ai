<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · page 1 Renode Framework Overview · fetched 2026-11-19 -->

# Renode Framework Overview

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



This page introduces the Renode framework: its purpose, core architecture, supported platforms, and extensibility mechanisms. It provides a high-level technical overview of the system for developers and users who want to understand how Renode works and what it can do.

For detailed installation instructions, see [Installation Guide](#1.1). For information about the repository organization, see [Project Structure](#1.2). For deep dives into specific subsystems, refer to [Core Architecture](#2), [Testing Framework](#3), and other specialized sections.

---

## What is Renode?

Renode is an open-source framework for developing, debugging, and testing embedded systems and IoT applications. It provides full-system emulation capabilities that allow you to run unmodified binaries for embedded devices on your development machine. The framework is implemented in C# and targets both .NET Framework 4.6.2 (via Mono) and modern .NET 6.0+.

**Primary Use Cases:**
- Developing embedded software without physical hardware
- Automated testing of firmware and embedded applications
- Multi-node network simulation for distributed IoT systems
- Integration with CI/CD pipelines for continuous testing
- Hardware co-simulation with HDL tools (SystemC, Verilator)

**Sources:** [CHANGELOG.rst:1-14](), [ACKNOWLEDGEMENTS.rst:1-14](), [src/Renode/Properties/AssemblyInfo.template:10-20]()

---

## Supported Architectures

Renode supports multiple CPU architectures with varying levels of completeness. The emulation is implemented through a translation library (`tlib`) for most architectures, with MSP430 being the first interpreted ISA.

| Architecture | Variants | Notes |
|-------------|----------|-------|
| **ARM** | Cortex-M (M0, M3, M4, M7, M23, M33, M55), Cortex-R (R5, R8, R52), Cortex-A (A5, A53, A55, A72, A78) | Full ARMv6-M through ARMv8-A support, including TrustZone, NEON, VFP |
| **RISC-V** | RV32/RV64, multiple extensions (I, M, A, F, D, C, V, Zb*, Zacas, Zve*, etc.) | Privileged Architecture up to v1.12, CLIC interrupts, custom extensions |
| **x86/x86-64** | i386, x86-64 | Basic SMP support, KVM integration, ACPI table generation |
| **SPARC** | LEON, GR712RC | Single vector trapping in selected cores |
| **MSP430** | MSP430/MSP430X | First interpreted ISA in Renode |

**Sources:** [CHANGELOG.rst:9-66](), [CHANGELOG.rst:471-486](), [CHANGELOG.rst:564-573]()

---

## Core System Architecture

The following diagram shows the main components of Renode and their relationships, using actual code entities from the codebase:

```mermaid
graph TB
    subgraph "Main Application Layer"
        Program["Antmicro.Renode.Program<br/>(src/Renode/Program.cs)<br/>Main Entry Point"]
        Monitor["Monitor System<br/>(Infrastructure)<br/>Command Interpreter"]
    end
    
    subgraph "Platform Definition System"
        CreationDriver["CreationDriver<br/>(PlatformDescription/CreationDriver.cs)<br/>Object Instantiation"]
        Grammar["Grammar Parser<br/>(PlatformDescription/Syntax/Grammar.cs)<br/>Sprache-based Parser"]
        PreLexer["PreLexer<br/>(PlatformDescription/PreLexer.cs)<br/>Tokenization"]
        UsingsGraph["UsingsGraph<br/>(PlatformDescription/UsingsGraph.cs)<br/>Dependency Resolution"]
        VariableStore["VariableStore<br/>(PlatformDescription/VariableStore.cs)<br/>Variable Management"]
    end
    
    subgraph "Core Emulation Infrastructure"
        Machine["Machine<br/>(Infrastructure)<br/>Component Container"]
        SystemBus["System Bus<br/>(Infrastructure)<br/>Memory-Mapped I/O Router"]
        EmulationManager["Emulation Manager<br/>(Infrastructure)<br/>Time & Lifecycle Management"]
        CPUs["CPU Cores<br/>(tlib + Infrastructure)<br/>Instruction Emulation"]
        Peripherals["Peripheral Models<br/>(Infrastructure/Peripherals)<br/>200+ Device Models"]
    end
    
    subgraph "Testing & Automation"
        RobotEngine["RobotFrameworkEngine<br/>(RobotFrameworkEngine/RobotFrameworkEngine.cs)<br/>Test Execution"]
        RenodeKeywords["RenodeKeywords<br/>(RobotFrameworkEngine/RenodeKeywords.cs)<br/>Robot Commands"]
        XmlRpcServer["XmlRpcServer<br/>(RobotFrameworkEngine/XmlRpcServer.cs)<br/>Remote Control"]
        LogTester["LogTester<br/>(RobotFrameworkEngine/LogTester.cs)<br/>Log Verification"]
    end
    
    subgraph "Plugin System"
        WiresharkPlugin["WiresharkPlugin<br/>(src/Plugins/WiresharkPlugin)<br/>Network Capture"]
        CoSimulationPlugin["CoSimulationPlugin<br/>(src/Plugins/CoSimulationPlugin)<br/>Verilator/HDL Integration"]
        SystemCPlugin["SystemCPlugin<br/>(src/Plugins/SystemCPlugin)<br/>SystemC Integration"]
    end
    
    Program --> Monitor
    Monitor --> EmulationManager
    Monitor --> CreationDriver
    
    CreationDriver --> Grammar
    Grammar --> PreLexer
    CreationDriver --> UsingsGraph
    CreationDriver --> VariableStore
    CreationDriver --> Machine
    
    Machine --> SystemBus
    Machine --> EmulationManager
    SystemBus --> CPUs
    SystemBus --> Peripherals
    
    RobotEngine --> XmlRpcServer
    XmlRpcServer --> RenodeKeywords
    RenodeKeywords --> EmulationManager
    RenodeKeywords --> LogTester
    
    EmulationManager --> WiresharkPlugin
    EmulationManager --> CoSimulationPlugin
    EmulationManager --> SystemCPlugin
```

**Sources:** [src/Renode/Renode.csproj:1-270](), [src/Renode/Renode_NET.csproj:1-90]()

---

## Major Subsystems

### Platform Description System

Renode uses a custom domain-specific language called REPL (REnode Platform Language) to define hardware platforms declaratively. The parsing pipeline transforms `.repl` files into live C# objects.

```mermaid
flowchart LR
    REPL[".repl Files<br/>Platform Definitions"]
    PreLexer["PreLexer<br/>Tokenization"]
    Grammar["Grammar<br/>(Sprache Combinators)"]
    UsingsGraph["UsingsGraph<br/>Include Resolution"]
    CreationDriver["CreationDriver<br/>Object Creation"]
    
    REPL --> PreLexer
    PreLexer --> Grammar
    Grammar --> UsingsGraph
    UsingsGraph --> CreationDriver
    
    CreationDriver --> |".NET Reflection"| Machine["Machine Instance"]
    CreationDriver --> VariableStore["VariableStore"]
```

**Key Classes:**
- `PreLexer` - [src/Renode/PlatformDescription/PreLexer.cs:1-100]() - Handles tokenization and comment processing
- `Grammar` - [src/Renode/PlatformDescription/Syntax/Grammar.cs:1-200]() - Defines REPL syntax using Sprache parser combinators
- `CreationDriver` - [src/Renode/PlatformDescription/CreationDriver.cs:1-500]() - Instantiates C# objects from parsed syntax tree
- `UsingsGraph` - [src/Renode/PlatformDescription/UsingsGraph.cs:1-200]() - Resolves multi-file dependencies and `using` statements
- `VariableStore` - [src/Renode/PlatformDescription/VariableStore.cs:1-100]() - Manages variable substitution and scoping

For detailed information about the REPL language and platform creation, see [Platform Description System](#2.2).

**Sources:** [src/Renode/Renode.csproj:62-103]()

---

### Robot Framework Integration

Renode provides extensive integration with Robot Framework for automated testing. The integration exposes Renode's functionality through XML-RPC and HTTP servers.

```mermaid
graph TB
    RobotFile[".robot Test Files"]
    
    subgraph "Renode Process"
        XmlRpcServer["XmlRpcServer<br/>(XML-RPC Protocol)"]
        HttpServer["HttpServer<br/>(HTTP Protocol)"]
        RenodeKeywords["RenodeKeywords<br/>Command Execution"]
        UartKeywords["UartKeywords<br/>UART Testing"]
        CpuKeywords["CpuKeywords<br/>CPU Control"]
        LedKeywords["LedKeywords<br/>LED Testing"]
        NetworkKeywords["NetworkInterfaceKeywords<br/>Network Testing"]
        LogTester["LogTester<br/>Log Verification"]
    end
    
    RobotFile --> |"Robot Library"| XmlRpcServer
    RobotFile --> |"Robot Library"| HttpServer
    
    XmlRpcServer --> RenodeKeywords
    HttpServer --> RenodeKeywords
    
    RenodeKeywords --> UartKeywords
    RenodeKeywords --> CpuKeywords
    RenodeKeywords --> LedKeywords
    RenodeKeywords --> NetworkKeywords
    RenodeKeywords --> LogTester
    
    RenodeKeywords --> |"Execute Commands"| Monitor["Monitor"]
```

**Key Classes:**
- `RobotFrameworkEngine` - [src/Renode/RobotFrameworkEngine/RobotFrameworkEngine.cs:1-300]() - Main test orchestration engine
- `XmlRpcServer` - [src/Renode/RobotFrameworkEngine/XmlRpcServer.cs:1-200]() - XML-RPC server for Robot communication
- `RenodeKeywords` - [src/Renode/RobotFrameworkEngine/RenodeKeywords.cs:1-500]() - Core Robot Framework keywords
- `LogTester` - [src/Renode/RobotFrameworkEngine/LogTester.cs:1-300]() - Log output verification
- `UartKeywords` - [src/Renode/RobotFrameworkEngine/UartKeywords.cs:1-200]() - UART-specific test keywords

For detailed information about testing, see [Robot Framework Integration](#3.1) and [RenodeKeywords Reference](#3.1.1).

**Sources:** [src/Renode/Renode.csproj:104-121]()

---

### Plugin Architecture

Renode's plugin system allows extending functionality without modifying core code. Plugins are compiled as separate assemblies and loaded dynamically.

**Built-in Plugins:**

| Plugin | Purpose | Key Classes |
|--------|---------|-------------|
| **WiresharkPlugin** | Network packet capture in Wireshark/tcpdump format | `WiresharkSender`, `BLESniffer` |
| **CoSimulationPlugin** | Integration with Verilator and other HDL simulators | `CoSimulatedPeripheral`, `CoSimulatedUART` |
| **SystemCPlugin** | SystemC model integration for hardware co-simulation | `SystemCPeripheral`, `SystemCCPU` |
| **TracePlugin** | Execution tracing and coverage analysis | `ExecutionTracer` |
| **SampleCommandPlugin** | Example plugin demonstrating command extension | - |

**Sources:** [src/Plugins/WiresharkPlugin/WiresharkPlugin.csproj:1-72](), [src/Plugins/CoSimulationPlugin/CoSimulationPlugin.csproj:1-95](), [src/Plugins/SystemCPlugin/SystemCPlugin_NET.csproj:1-23]()

---

## Platform & Peripheral Support

### Example Platform Descriptions

Renode includes platform descriptions (`.repl` files) for numerous real-world devices:

**ARM Platforms:**
- STM32 family (F0, F1, F4, F7, F746, G0, H743, L071, L151, L552, WBA52)
- Nordic nRF52 series (nRF52840, nRF52833, nRF54H20, nRF54L)
- Renesas RA/DA series (RA6M5, RA8M1, DA14592)
- NXP i.MX RT series (IMXRT500, IMXRT1064)
- Atmel SAM series (SAM4S, SAMD21)
- Microchip PolarFire SoC

**RISC-V Platforms:**
- SiFive U54/U74 (HiFive Unleashed, Unmatched)
- OpenTitan EarlGrey
- VexRiscv variants
- LiteX-based platforms
- Microchip Mi-V cores

**x86 Platforms:**
- Virtual x86 KVM platforms
- UP Squared
- ACRN hypervisor configurations

**Sources:** [CHANGELOG.rst:68-83](), [CHANGELOG.rst:734-749]()

---

### Peripheral Model Coverage

Renode includes over 200 peripheral models covering common embedded interfaces:

| Category | Examples |
|----------|----------|
| **Communication** | UART, SPI, I2C, CAN, LIN, USB, Ethernet (Cadence GEM, Synopsys DWCQOS) |
| **Timers** | Generic timers, RTC, Watchdogs, System timers |
| **GPIO** | Digital I/O, external interrupts, alternate functions |
| **Storage** | SD/MMC, SPI Flash, CFI Flash, QSPI |
| **Sensors** | Accelerometers, gyroscopes, magnetometers, environmental sensors |
| **Wireless** | Bluetooth LE (nRF52 radio), 802.15.4 (CC2520), WiFi models |
| **Security** | Crypto accelerators, AES, SHA, TRNG |
| **Display** | Framebuffers, LCD controllers (STM32 LTDC) |
| **Analog** | ADC, DAC, Comparators |

Recent additions in version 1.16.0 include MSP430 peripherals, Renesas RZ/G2L peripherals, Silicon Labs Series-2 peripherals, and ZynqMP GQSPI.

**Sources:** [CHANGELOG.rst:324-413](), [CHANGELOG.rst:414-466]()

---

## Build Configuration

Renode can be built using two different .NET runtimes:

```mermaid
graph LR
    BuildScript["build.sh<br/>Main Build Script"]
    
    BuildScript --> NetCheck{"--net flag?"}
    
    NetCheck -->|"No"| MonoBuild["Mono Build<br/>.NET Framework 4.6.2<br/>xbuild/MSBuild"]
    NetCheck -->|"Yes"| DotnetBuild[".NET Build<br/>.NET 6.0+<br/>dotnet build"]
    
    MonoBuild --> Output["output/bin/Debug or Release/"]
    DotnetBuild --> Output
    
    MonoBuild -.-> REPLProj["Renode.csproj"]
    DotnetBuild -.-> REPLProjNet["Renode_NET.csproj"]
```

**Project Files:**
- Mono build: [src/Renode/Renode.csproj:1-270]() - Targets .NET Framework 4.6.2
- .NET build: [src/Renode/Renode_NET.csproj:1-90]() - Targets .NET 6.0/8.0
- Solution file: [Renode.sln:1-400]() - MSBuild solution for Mono builds
- Solution file (.NET): [Renode_NET.sln:1-400]() - SDK-style solution for modern .NET

The build system also compiles native CPU emulation libraries (`tlib`) using CMake for multiple architectures.

**Sources:** [src/Renode/Renode.csproj:1-20](), [src/Renode/Renode_NET.csproj:1-16](), [CHANGELOG.rst:213-215]()

---

## Dependencies

Renode relies on several external libraries, referenced as submodules or included dependencies:

| Library | Purpose |
|---------|---------|
| **Migrant** | Serialization framework for saving/loading emulation state |
| **ELFSharp** | Parsing ELF binaries for loading firmware |
| **PacketDotNet** | Network packet parsing and manipulation |
| **Sprache** | Parser combinator library for REPL syntax |
| **TermSharp** | Terminal emulation for UART output |
| **Xwt** | Cross-platform GUI toolkit (GTK on Linux, WPF on Windows) |
| **AntShell** | Command shell and scripting infrastructure |
| **NetMQ** | ZeroMQ messaging for external control API |
| **CookComputing.XmlRpcV2** | XML-RPC server for Robot Framework |

**Sources:** [src/Renode/Renode.csproj:43-57](), [src/Renode/Renode_NET.csproj:29-42]()

---

## Key Features

### Multi-Machine Simulation

Renode supports simulating multiple interconnected devices simultaneously, enabling testing of distributed systems, wireless networks, and multi-processor configurations.

### Time Determinism

The emulation engine provides deterministic virtual time management, ensuring reproducible test results regardless of host machine performance. This is crucial for CI/CD integration.

### Execution Tracing

The framework can trace instruction execution with DWARF debug information to generate code coverage reports in LCOV format. The `ExecutionTracer` system supports both synchronous and asynchronous tracing modes.

### GDB Support

Full GDB remote protocol support allows debugging emulated firmware using standard GDB tools, with support for breakpoints, watchpoints, and single-stepping across all supported architectures.

### External Control API

The External Control API (NetMQ-based) allows programmatic control of emulation from external processes, enabling integration with custom test frameworks and automation systems.

**Sources:** [CHANGELOG.rst:138-195](), [src/Renode/Network/ExternalControl/ExternalControlServer.cs:1-50]()

---

## Current Version

Renode is currently at **version 1.16.1** (released 2026-02-16). This release includes ARM Helium M-Profile Vector Extension (MVE) support, Cortex-M55 support, x86-64 KVM-based CPU support with GDB debugging, initial Cortex-R52 system register support, RISC-V improvements including increased physical address space (56 bits), and numerous peripheral model additions.

**Sources:** [tools/version:1-2](), [CHANGELOG.rst:6-8]()

---

## Next Steps

- To install Renode, see [Installation Guide](#1.1)
- To understand the repository layout, see [Project Structure](#1.2)
- To learn about the emulation engine internals, see [Core Architecture](#2)
- To learn about testing, see [Testing Framework](#3)
- To explore specific platforms, see [Platform Descriptions](#4)

---

