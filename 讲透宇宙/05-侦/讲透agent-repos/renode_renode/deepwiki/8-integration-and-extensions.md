<!-- source: DeepWiki mcp.deepwiki.com · repo renode/renode · page 8 Integration and Extensions · fetched 2026-11-19 -->

# Integration and Extensions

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



This page provides an overview of Renode's extensibility mechanisms, which allow users to integrate external tools, add custom functionality, and connect with hardware simulators. Renode's architecture is designed to be open and extensible, supporting multiple approaches for integration and customization.

For detailed information on specific extension mechanisms:
- Plugin system and creating custom plugins: see [Plugin Architecture](#8.1)
- Hardware co-simulation with Verilator and SystemC: see [Co-Simulation with Verilator and SystemC](#8.2)
- Network protocols, TAP interfaces, and wireless simulation: see [Network Integration](#8.3)

## Overview

Renode supports four primary extension mechanisms:

| Extension Type | Use Case | Implementation Approach |
|---------------|----------|------------------------|
| **Plugins** | Add custom Monitor commands, new peripheral types, analysis tools | C# projects referenced in main solution |
| **Co-Simulation** | Integrate HDL models (Verilog/VHDL/SystemC) with Renode's emulation | Socket or library-based communication with external simulators |
| **External Control API** | Programmatic control of Renode from external applications | XML-RPC or WebSocket protocols |
| **Robot Framework Integration** | Automated testing and CI/CD integration | Python-based keyword system |

## Extension Architecture Overview

```mermaid
graph TB
    subgraph "Renode Core"
        Infrastructure["Infrastructure Layer<br/>IPeripheral, Machine, SystemBus"]
        EmulationEngine["Emulation Engine<br/>CPU Execution, Time Management"]
        Monitor["Monitor/CLI<br/>Command System"]
    end
    
    subgraph "Plugin System"
        PluginLoader["Plugin Loading<br/>Assembly References"]
        SamplePlugin["SampleCommandPlugin<br/>Example Extensions"]
        TracePlugin["TracePlugin<br/>Execution Tracing"]
        WiresharkPlugin["WiresharkPlugin<br/>Network Capture"]
    end
    
    subgraph "Co-Simulation Layer"
        CoSimPlugin["CoSimulationPlugin<br/>src/Plugins/CoSimulationPlugin"]
        SystemCPlugin["SystemCPlugin<br/>src/Plugins/SystemCPlugin"]
        
        CoSimPeripheral["CoSimulatedPeripheral<br/>Base Class"]
        CoSimCPU["CoSimulatedCPU<br/>Processor Integration"]
        CoSimUART["CoSimulatedUART<br/>Serial Integration"]
        
        SocketConn["SocketConnection<br/>TCP/IP Communication"]
        LibraryConn["LibraryConnection<br/>Shared Library FFI"]
    end
    
    subgraph "External Communication"
        ExternalControl["ExternalControlServer<br/>src/Renode/Network/ExternalControl"]
        RobotEngine["RobotFrameworkEngine<br/>src/Renode/RobotFrameworkEngine"]
        NetworkServer["NetworkServer<br/>TFTP and Other Protocols"]
    end
    
    subgraph "External Systems"
        ExternalHDL["HDL Simulators<br/>Verilator, GHDL, etc."]
        ExternalApp["External Applications<br/>CI Systems, Test Harnesses"]
        RobotTests["Robot Framework<br/>Test Suites"]
    end
    
    Infrastructure --> PluginLoader
    PluginLoader --> SamplePlugin
    PluginLoader --> TracePlugin
    PluginLoader --> WiresharkPlugin
    
    Infrastructure --> CoSimPlugin
    Infrastructure --> SystemCPlugin
    
    CoSimPlugin --> CoSimPeripheral
    CoSimPlugin --> CoSimCPU
    CoSimPlugin --> CoSimUART
    
    CoSimPeripheral --> SocketConn
    CoSimPeripheral --> LibraryConn
    
    SocketConn -.->|TCP/IP| ExternalHDL
    LibraryConn -.->|FFI| ExternalHDL
    
    Monitor --> ExternalControl
    EmulationEngine --> RobotEngine
    
    ExternalControl -.->|XML-RPC/WebSocket| ExternalApp
    RobotEngine -.->|Keywords| RobotTests
```

**Sources:** [src/Renode/Renode.csproj:203-222](), [src/Plugins/CoSimulationPlugin/CoSimulationPlugin.csproj:1-95](), [src/Plugins/SystemCPlugin/SystemCPlugin_NET.csproj:1-23]()

## Plugin System

Renode's plugin system allows extending core functionality through C# assemblies that are referenced directly in the main solution. Plugins have full access to Renode's internal APIs and can:

- Add new Monitor commands
- Implement custom peripheral models
- Provide analysis and debugging capabilities
- Extend testing infrastructure

Built-in plugins included with Renode:

| Plugin | Project Location | Purpose |
|--------|-----------------|---------|
| `SampleCommandPlugin` | [src/Infrastructure/src/Plugins/SampleCommandPlugin/]() | Example plugin showing how to add Monitor commands |
| `TracePlugin` | [src/Infrastructure/src/Plugins/TracePlugin/]() | Execution tracing and coverage analysis |
| `CoSimulationPlugin` | [src/Plugins/CoSimulationPlugin/]() | HDL co-simulation infrastructure |
| `SystemCPlugin` | [src/Plugins/SystemCPlugin/]() | SystemC integration layer |
| `WiresharkPlugin` | [src/Plugins/WiresharkPlugin/]() | Network packet capture for Wireshark |

Plugins are referenced in both the .NET Framework and .NET 6+ project files:
- [src/Renode/Renode.csproj:203-222]() for .NET Framework builds
- [src/Renode/Renode_NET.csproj:52-57]() for .NET 6+ builds

**Sources:** [src/Renode/Renode.csproj:203-222](), [Renode.sln:34-43](), [Renode_NET.sln:42-51]()

## Co-Simulation Architecture

```mermaid
graph TB
    subgraph "Renode Emulation"
        Machine["Machine Instance"]
        SystemBus["System Bus"]
        CPU["Emulated CPU"]
    end
    
    subgraph "CoSimulationPlugin"
        CoSimPeripheral["CoSimulatedPeripheral<br/>Connection/Protocols/ProtocolMessage.cs"]
        Connection["ICoSimulationConnection<br/>Connection/ICoSimulationConnection.cs"]
        
        Socket["SocketConnection<br/>Connection/SocketConnection.cs"]
        Library["LibraryConnection<br/>Connection/LibraryConnection.cs"]
    end
    
    subgraph "Communication Protocol"
        ProtocolMsg["ProtocolMessage<br/>ActionType enum"]
        Actions["READ, WRITE, TICK_CLOCK<br/>INTERRUPT_REQUEST, etc."]
    end
    
    subgraph "External Simulator"
        VerilatorModel["Verilated C++ Model<br/>DPI Interface"]
        SystemCModel["SystemC Module<br/>TLM Sockets"]
        GHDLModel["GHDL VHDL Model"]
    end
    
    Machine --> SystemBus
    SystemBus --> CoSimPeripheral
    CPU --> CoSimPeripheral
    
    CoSimPeripheral --> Connection
    Connection --> Socket
    Connection --> Library
    
    CoSimPeripheral --> ProtocolMsg
    ProtocolMsg --> Actions
    
    Socket -.->|TCP Port| VerilatorModel
    Socket -.->|TCP Port| GHDLModel
    Library -.->|FFI/P-Invoke| VerilatorModel
    Library -.->|FFI/P-Invoke| SystemCModel
```

**Sources:** [src/Plugins/CoSimulationPlugin/CoSimulationPlugin.csproj:43-55](), [CHANGELOG.rst:534-547]()

The co-simulation infrastructure provides a framework for connecting Renode's software emulation with HDL hardware models. Key components:

- **CoSimulatedPeripheral**: Base class for peripherals that delegate functionality to external simulators ([src/Plugins/CoSimulationPlugin/]())
- **Connection mechanisms**: Support both socket-based (TCP/IP) and library-based (FFI) communication
- **Protocol layer**: Defines message types for bus transactions, clock synchronization, and interrupt handling
- **Bus protocol support**: Includes implementations for APB3, AXI, and Wishbone bus protocols

**Sources:** [src/Plugins/CoSimulationPlugin/CoSimulationPlugin.csproj:43-80](), [CHANGELOG.rst:534-547]()

## External Control and Automation

Renode provides multiple interfaces for external control and automation:

### External Control Server

The `ExternalControlServer` enables programmatic control of Renode through network protocols:

```mermaid
graph LR
    ExternalApp["External Application<br/>Python, CI System"]
    
    subgraph "Renode"
        ExternalControl["ExternalControlServer<br/>Network/ExternalControl/ExternalControlServer.cs"]
        Commands["Command Handlers<br/>RunFor, GetTime, GetMachine, ADC, GPIO"]
        Machine["Machine Instances"]
        SystemBus["System Bus Access"]
    end
    
    ExternalApp -->|"XML-RPC/<br/>WebSocket"| ExternalControl
    ExternalControl --> Commands
    Commands --> Machine
    Commands --> SystemBus
```

**Sources:** [src/Renode/Renode.csproj:143-157](), [CHANGELOG.rst:130-161]()

Key capabilities:
- Execute Monitor commands remotely
- Control emulation time (`RunFor` command)
- Access machine state (`GetMachine`, `GetTime`)
- Manipulate peripherals (ADC values, GPIO states)
- Direct system bus access (added in version 1.16.1)

Implementation files:
- [src/Renode/Network/ExternalControl/ExternalControlServer.cs]()
- [src/Renode/Network/ExternalControl/ICommand.cs]()
- [src/Renode/Network/ExternalControl/Response.cs]()
- [src/Renode/Network/ExternalControl/RunFor.cs]()
- [src/Renode/Network/ExternalControl/GetTime.cs]()
- [src/Renode/Network/ExternalControl/GetMachine.cs]()
- [src/Renode/Network/ExternalControl/ADC.cs]()
- [src/Renode/Network/ExternalControl/GPIOPort.cs]()
- [src/Renode/Network/ExternalControl/SystemBus.cs]()

**Sources:** [src/Renode/Renode.csproj:143-157]()

### Robot Framework Integration

The `RobotFrameworkEngine` provides test automation capabilities through a Python-based keyword system:

```mermaid
graph TB
    subgraph "Robot Framework Tests"
        RobotSuite["Test Suites<br/>*.robot files"]
        Keywords["Renode Keywords<br/>renode-keywords.robot"]
    end
    
    subgraph "Renode"
        RFEngine["RobotFrameworkEngine<br/>RobotFrameworkEngine/RobotFrameworkEngine.cs"]
        XmlRpc["XmlRpcServer<br/>RobotFrameworkEngine/XmlRpcServer.cs"]
        
        KeywordMgr["KeywordManager<br/>RobotFrameworkEngine/KeywordManager.cs"]
        RenodeKW["RenodeKeywords<br/>RobotFrameworkEngine/RenodeKeywords.cs"]
        UartKW["UartKeywords<br/>RobotFrameworkEngine/UartKeywords.cs"]
        CpuKW["CpuKeywords<br/>RobotFrameworkEngine/CpuKeywords.cs"]
        LedKW["LedKeywords<br/>RobotFrameworkEngine/LedKeywords.cs"]
        
        Testers["TestersProvider<br/>TerminalTester, LogTester"]
    end
    
    RobotSuite --> Keywords
    Keywords -->|XML-RPC| XmlRpc
    XmlRpc --> RFEngine
    RFEngine --> KeywordMgr
    
    KeywordMgr --> RenodeKW
    KeywordMgr --> UartKW
    KeywordMgr --> CpuKW
    KeywordMgr --> LedKW
    
    RenodeKW --> Testers
    UartKW --> Testers
```

**Sources:** [src/Renode/Renode.csproj:105-122]()

Key keyword providers:
- `RenodeKeywords`: Core emulation control (machine creation, execution)
- `UartKeywords`: UART/terminal interaction and validation
- `CpuKeywords`: CPU state inspection
- `LedKeywords`: LED and GPIO testing
- `NetworkInterfaceKeywords`: Network interface testing

For detailed information about the Robot Framework integration and testing capabilities, see [Test Execution System](#4.1).

**Sources:** [src/Renode/Renode.csproj:105-122]()

## Integration Utilities

Renode includes several utility modules for specific integration scenarios:

| Component | Location | Purpose |
|-----------|----------|---------|
| `ArduinoLoader` | [src/Renode/Integrations/ArduinoLoader.cs]() | Load Arduino-compiled binaries |
| `AsciinemaRecorder` | [src/Renode/Integrations/AsciinemaRecorder.cs]() | Record terminal sessions in Asciinema format |
| `GPIOConnector` | [src/Renode/Connectors/GPIOConnector.cs]() | Connect GPIO pins between machines |
| `NetworkServer` | [src/Renode/Network/NetworkServer/]() | TFTP and other network services |

**Sources:** [src/Renode/Renode.csproj:147-157]()

## Version Information

The current Renode version is tracked in [tools/version]() and embedded into assemblies during build via [src/Renode/Properties/AssemblyInfo.template]() and the `createAssemblyInfo.sh` script.

Recent changes to integration and extension capabilities (from [CHANGELOG.rst]()):
- Version 1.16.1: Added system bus access via External Control API, WebSocket server mode with TypeScript API
- Version 1.16.0: Added SystemC CPU model, U-Boot mode support, dynamic TCP port allocation for co-simulation
- Version 1.15.3: Added GPIO events support for External Control API, Zephyr Mode for multiple architectures

**Sources:** [tools/version:1](), [src/Renode/Properties/AssemblyInfo.template:1-39](), [tools/building/createAssemblyInfo.sh:1-17](), [CHANGELOG.rst:129-161](), [CHANGELOG.rst:476-547](), [CHANGELOG.rst:846-850]()

---

