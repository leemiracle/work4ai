# Page: FakeNet-NG Overview

# FakeNet-NG Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.txt](CHANGELOG.txt)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level overview of FakeNet-NG, explaining its purpose as a dynamic network analysis tool, core architecture, and main components. For detailed information about specific system components, see [System Architecture](#2), [Traffic Diverters](#4), and [Listeners System](#5). For configuration details, see [Configuration System](#6).

## What is FakeNet-NG

FakeNet-NG is a dynamic network analysis tool designed for malware analysts and penetration testers. It intercepts and redirects network traffic while simulating legitimate network services, allowing analysts to quickly identify malware functionality and capture network signatures.

The tool operates by forcing applications to interact with local service emulators instead of real servers, enabling controlled analysis of network behavior without requiring actual network connectivity.

**Sources:** [README.md:10-21]()

## Core Architecture

The FakeNet-NG system consists of four main architectural layers working together to provide comprehensive network traffic analysis:

### System Component Overview

```mermaid
graph TB
    subgraph "FakeNet-NG Core"
        MainApp["fakenet.py<br/>Main Application<br/>Orchestration & Lifecycle"]
        ConfigSys["Configuration System<br/>INI Files<br/>Listener/Diverter Settings"]
    end

    subgraph "Traffic Interception"
        DiverterBase["DiverterBase<br/>Abstract Packet Handler"]
        WinDiverter["Windows Diverter<br/>WinDivert/PyDivert<br/>Registry Management"]
        LinuxDiverter["Linux Diverter<br/>NetfilterQueue/iptables<br/>Process Monitoring"]
    end

    subgraph "Service Emulation"
        ListenerBase["ListenerBase<br/>Abstract Service Handler"]
        ProxyListener["ProxyListener<br/>Protocol Detection<br/>Traffic Routing"]
        HTTPListener["HTTPListener<br/>Web Service Emulation"]
        DNSListener["DNSListener<br/>Domain Resolution"]
        OtherListeners["SMTPListener<br/>FTPListener<br/>RawListener<br/>Other Protocol Handlers"]
    end

    subgraph "Output Systems"
        PCAPOutput["PCAP Files<br/>Packet Capture"]
        HTMLReports["HTML Reports<br/>NBI Analysis"]
        LogOutput["Console Logs<br/>Real-time Monitoring"]
    end

    MainApp --> ConfigSys
    MainApp --> DiverterBase
    MainApp --> ListenerBase
    
    DiverterBase --> WinDiverter
    DiverterBase --> LinuxDiverter
    
    ListenerBase --> ProxyListener
    ListenerBase --> HTTPListener
    ListenerBase --> DNSListener
    ListenerBase --> OtherListeners
    
    WinDiverter --> ProxyListener
    LinuxDiverter --> ProxyListener
    
    DiverterBase --> PCAPOutput
    ListenerBase --> HTMLReports
    MainApp --> LogOutput
```

**Traffic Processing Pipeline**

```mermaid
flowchart TD
    Network["External Network Traffic"] --> Platform{Platform Detection}
    
    Platform -->|Windows| WinDivert["WinDivert Driver<br/>pydivert.Packet"]
    Platform -->|Linux| NetFilter["Netfilter/iptables<br/>NFQUEUE Processing"]
    
    WinDivert --> DiverterLogic["Diverter Logic<br/>Packet Analysis<br/>Process Identification"]
    NetFilter --> DiverterLogic
    
    DiverterLogic --> FilterCheck{Traffic Filtering}
    FilterCheck -->|Blacklisted| PassThrough["Forward Unchanged"]
    FilterCheck -->|Allowed| Redirect["Traffic Redirection"]
    
    Redirect --> PortCheck{Port Binding}
    PortCheck -->|Direct Binding| DirectListener["Protocol-Specific<br/>Listeners"]
    PortCheck -->|Proxy Routing| ProxyLogic["ProxyListener<br/>taste() Method<br/>Protocol Detection"]
    
    ProxyLogic --> BestMatch["Best Listener Selection<br/>Highest Score Wins"]
    BestMatch --> DirectListener
    
    DirectListener --> Response["Service Response<br/>Generation"]
    Response --> ModifyPacket["Packet Modification<br/>NAT Translation"]
    ModifyPacket --> SendClient["Send to Client"]
    
    DiverterLogic --> PCAPRecord["PCAP Recording"]
    DirectListener --> NBICollection["NBI Collection"]
    NBICollection --> HTMLReport["HTML Report Generation"]
```

**Sources:** [README.md:192-197](), [setup.py:34-41]()

## Key Components

### Main Application (`fakenet.py`)

The central orchestrator that manages the entire FakeNet-NG lifecycle, including:

- Configuration parsing and validation
- Component initialization and startup sequencing  
- Signal handling and graceful shutdown
- Logging and output coordination

**Entry Point:** The application starts through `fakenet.fakenet:main` as defined in the console script entry point.

**Sources:** [setup.py:42-46](), [README.md:163]()

### Traffic Diverters

Platform-specific components that intercept network packets at the operating system level:

| Platform | Implementation | Key Dependencies |  
|----------|----------------|------------------|
| Windows | `pydivert` wrapper around WinDivert | WinDivert driver, Registry manipulation |
| Linux | `netfilterqueue` with iptables | Netfilter kernel hooks, iptables rules |

Both diverters inherit from `DiverterBase` and provide:
- Packet interception and modification
- Process identification and filtering
- NAT translation for response packets
- PCAP file generation

**Sources:** [setup.py:21-24](), [README.md:407-410]()

### Service Listeners

Modular service emulators that handle redirected traffic:

```mermaid
graph TB
    subgraph "Listener Hierarchy"
        ListenerBase["ListenerBase<br/>Abstract Base Class"]
        ProxyListener["ProxyListener<br/>Protocol Auto-Detection"]
        ProtocolListeners["Protocol-Specific Listeners"]
    end
    
    subgraph "Network Protocol Handlers"
        HTTPListener["HTTPListener<br/>Ports 80,443<br/>SSL Support"]
        DNSListener["DNSListener<br/>Port 53<br/>A/MX/TXT Records"]
        SMTPListener["SMTPListener<br/>Port 25<br/>Email Sending"]
        FTPListener["FTPListener<br/>Port 21<br/>Active/Passive Modes"]
    end
    
    subgraph "Generic Handlers"
        RawListener["RawListener<br/>Port 1337<br/>Echo Service"]
        TFTPListener["TFTPListener<br/>Port 69<br/>File Transfer"]
        IRCListener["IRCListener<br/>Port 6667<br/>Chat Protocol"]
    end
    
    ListenerBase --> ProxyListener
    ListenerBase --> ProtocolListeners
    ProtocolListeners --> HTTPListener
    ProtocolListeners --> DNSListener
    ProtocolListeners --> SMTPListener
    ProtocolListeners --> FTPListener
    ProtocolListeners --> RawListener
    ProtocolListeners --> TFTPListener
    ProtocolListeners --> IRCListener
    
    ProxyListener --> HTTPListener
    ProxyListener --> DNSListener
    ProxyListener --> SMTPListener
    ProxyListener --> FTPListener
```

The `ProxyListener` implements intelligent protocol detection using a `taste()` method system, where each listener returns a confidence score for incoming packets.

**Sources:** [README.md:572-593](), [README.md:723-761]()

### Configuration System

INI-based configuration system with three main sections:

- **`[FakeNet]`**: Application-level settings including `DivertTraffic` control
- **`[Diverter]`**: Traffic interception settings like `NetworkMode`, `RedirectAllTraffic`, packet filtering rules
- **`[Listener Name]`**: Individual listener configurations with protocol-specific settings

**Default Configuration:** `configs/default.ini` with fallback to `configs` directory search.

**Sources:** [README.md:172-177](), [README.md:339-401]()

## Supported Platforms and Network Modes

| Platform | Network Mode | Capabilities | Limitations |
|----------|--------------|--------------|-------------|
| Windows | `SingleHost` | Local process traffic interception | Only Vista+ supported |
| Linux | `MultiHost` | Gateway mode for other systems | Limited process identification |
| Linux | `SingleHost` | Local process traffic (experimental) | No blacklisting support |

The `Auto` mode automatically selects the most appropriate mode for each platform.

**Sources:** [README.md:430-443](), [README.md:889-892]()

## Primary Use Cases

### Malware Analysis
- Intercept malware network communications without Internet access
- Capture C2 communication patterns and protocols
- Identify network-based indicators of compromise (NBIs)
- Analyze encrypted traffic through SSL/TLS termination

### Penetration Testing  
- Prototype proof-of-concepts with configurable service responses
- Test application behavior against specific network conditions
- Extend functionality through custom listeners and response handlers

### Network Behavior Research
- Study application network requirements in controlled environments
- Analyze protocol implementations and edge cases
- Generate comprehensive traffic logs and packet captures

**Sources:** [README.md:16-21](), [README.md:300-331]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributors.md](docs/contributors.md)
- [fakenet/defaultFiles/FakeNet.html](fakenet/defaultFiles/FakeNet.html)
- [fakenet/defaultFiles/FakeNet.txt](fakenet/defaultFiles/FakeNet.txt)
- [fakenet/fakenet.py](fakenet/fakenet.py)

</details>



This document describes the overall system architecture of FakeNet-NG, including the relationships between core components, traffic processing pipeline, and platform-specific implementations. It covers the high-level design patterns and component interactions that enable FakeNet-NG to intercept and simulate network services.

For specific implementation details of individual listeners, see [Listeners System](#5). For configuration options and settings, see [Configuration System](#6).

## Architecture Overview

FakeNet-NG implements a layered architecture with clear separation of concerns between traffic interception, protocol detection, and service emulation. The system consists of three primary layers working together to provide comprehensive network simulation capabilities.

### High-Level System Components

```mermaid
graph TB
    subgraph "Core Application Layer"
        Fakenet["Fakenet Class<br/>fakenet.py:39<br/>Main Orchestrator"]
        ConfigParser["ConfigParser<br/>Configuration Management"]
    end

    subgraph "Traffic Interception Layer"
        DiverterBase["DiverterBase<br/>diverterbase.py<br/>Abstract Packet Handler"]
        WindowsDiverter["Windows Diverter<br/>windows.py<br/>WinDivert Integration"]
        LinuxDiverter["Linux Diverter<br/>linux.py<br/>NetfilterQueue Integration"]
    end

    subgraph "Service Emulation Layer"
        ProxyListener["ProxyListener<br/>Protocol Detection<br/>SSL/TLS Handling"]
        HTTPListener["HTTPListener<br/>Web Service Emulation"]
        DNSListener["DNSListener<br/>Domain Resolution"]
        FTPListener["FTPListener<br/>File Transfer Protocol"]
        SMTPListener["SMTPListener<br/>Email Service"]
        RawListener["RawListener<br/>Generic TCP/UDP Handler"]
    end

    subgraph "Output Systems"
        PCAPRecording["PCAP Recording<br/>Packet Capture"]
        HTMLReports["HTML Reports<br/>NBI Analysis"]
        ConsoleLogging["Console Logging<br/>Real-time Output"]
    end

    Fakenet --> ConfigParser
    Fakenet --> DiverterBase
    Fakenet --> ProxyListener
    
    DiverterBase --> WindowsDiverter
    DiverterBase --> LinuxDiverter
    
    ProxyListener --> HTTPListener
    ProxyListener --> DNSListener
    ProxyListener --> FTPListener
    ProxyListener --> SMTPListener
    ProxyListener --> RawListener
    
    DiverterBase --> PCAPRecording
    ProxyListener --> HTMLReports
    Fakenet --> ConsoleLogging
```

Sources: [fakenet/fakenet.py:39-288](), [docs/architecture.md:1-106]()

## Core Application Orchestration

The `Fakenet` class serves as the central orchestrator, managing the lifecycle of all system components and coordinating their interactions.

### Main Application Flow

```mermaid
flowchart TD
    Start["Application Start<br/>fakenet.py:342"] --> ParseConfig["parse_config()<br/>fakenet.py:64"]
    ParseConfig --> ExpandListeners["expand_listeners()<br/>fakenet.py:117"]
    ExpandListeners --> SelectDiverter["Platform Detection<br/>fakenet.py:151"]
    
    SelectDiverter --> WindowsPath["Windows Platform<br/>fakenet.py:160"]
    SelectDiverter --> LinuxPath["Linux Platform<br/>fakenet.py:177"]
    
    WindowsPath --> CreateWinDiverter["Create Windows Diverter<br/>fakenet.py:175"]
    LinuxPath --> CreateLinuxDiverter["Create Linux Diverter<br/>fakenet.py:201"]
    
    CreateWinDiverter --> StartListeners["Start Listeners<br/>fakenet.py:214"]
    CreateLinuxDiverter --> StartListeners
    
    StartListeners --> StartDiverter["Start Diverter<br/>fakenet.py:254"]
    StartDiverter --> AcceptCallbacks["Accept Callbacks<br/>fakenet.py:256"]
    AcceptCallbacks --> RunLoop["Main Run Loop<br/>fakenet.py:434"]
    
    RunLoop --> StopCondition{"Stop Condition<br/>KeyboardInterrupt"}
    StopCondition --> StopComponents["Stop Components<br/>fakenet.py:279"]
    StopComponents --> Exit["System Exit<br/>fakenet.py:453"]
```

Sources: [fakenet/fakenet.py:138-288](), [fakenet/fakenet.py:342-456]()

## Traffic Interception Architecture

The traffic interception system uses platform-specific implementations that inherit from a common base class to provide consistent packet processing capabilities across Windows and Linux.

### Platform Abstraction Layer

| Component | Windows Implementation | Linux Implementation |
|-----------|----------------------|-------------------|
| **Base Class** | `DiverterBase` | `DiverterBase` |
| **Platform Class** | `windows.Diverter` | `linux.Diverter` |
| **Utility Mixin** | `WinUtilMixin` | `LinUtilMixin` |
| **Packet Library** | PyDivert/WinDivert | python-netfilterqueue |
| **Network Mode** | SingleHost only | MultiHost + SingleHost |

Sources: [docs/architecture.md:23-90]()

### Packet Processing Pipeline

```mermaid
flowchart TD
    NetworkTraffic["Network Traffic<br/>External Applications"] --> PlatformCapture{"Platform Detection"}
    
    PlatformCapture --> WinDivert["WinDivert Driver<br/>Windows Packet Capture"]
    PlatformCapture --> NetFilter["NetFilter Framework<br/>Linux Packet Capture"]
    
    WinDivert --> PyDivert["PyDivert Library<br/>Python Binding"]
    NetFilter --> NetFilterQueue["python-netfilterqueue<br/>Python Binding"]
    
    PyDivert --> PacketCtx["PacketCtx Object<br/>fnpacket.py<br/>Packet Context"]
    NetFilterQueue --> PacketCtx
    
    PacketCtx --> HandlePkt["handle_pkt()<br/>DiverterBase Method"]
    HandlePkt --> PCAPRecord["PCAP Recording<br/>Packet Capture"]
    HandlePkt --> NATDecision["NAT Decision<br/>Port Forwarding"]
    HandlePkt --> PacketRewrite["Packet Rewrite<br/>Checksum Calculation"]
    
    PacketRewrite --> MangledCheck{"packet.mangled?"}
    MangledCheck --> ModifyPacket["Modify Packet<br/>Update octets"]
    MangledCheck --> ForwardPacket["Forward Unchanged"]
    
    ModifyPacket --> TransmitPacket["Transmit to Target"]
    ForwardPacket --> TransmitPacket
```

Sources: [docs/architecture.md:33-40](), [fakenet/diverters/diverterbase.py]()

## Service Emulation Layer

The service emulation layer implements a sophisticated protocol detection and routing system through the `ProxyListener` component, which intelligently routes traffic to appropriate protocol-specific listeners.

### ProxyListener Protocol Detection

```mermaid
graph LR
    IncomingConnection["Incoming Connection<br/>Unknown Protocol"] --> ProxyListener["ProxyListener<br/>Protocol Router"]
    
    ProxyListener --> SSLDetection["SSL/TLS Detection<br/>Content Analysis"]
    SSLDetection --> TasteMethod["taste() Method<br/>Protocol Sampling"]
    
    TasteMethod --> HTTPTaste["HTTPListener.taste()<br/>HTTP Protocol Check"]
    TasteMethod --> DNSTaste["DNSListener.taste()<br/>DNS Protocol Check"]
    TasteMethod --> FTPTaste["FTPListener.taste()<br/>FTP Protocol Check"]
    TasteMethod --> SMTPTaste["SMTPListener.taste()<br/>SMTP Protocol Check"]
    TasteMethod --> RawTaste["RawListener.taste()<br/>Default Handler"]
    
    HTTPTaste --> ScoreEvaluation["Score Evaluation<br/>Best Match Selection"]
    DNSTaste --> ScoreEvaluation
    FTPTaste --> ScoreEvaluation
    SMTPTaste --> ScoreEvaluation
    RawTaste --> ScoreEvaluation
    
    ScoreEvaluation --> RouteTraffic["Route to Best Listener<br/>Traffic Forwarding"]
```

Sources: [docs/architecture.md:92-101](), [README.md:755-760]()

### Listener Configuration and Binding

The system supports both direct port binding and proxy-based routing through the `Hidden` configuration parameter:

```mermaid
graph TB
    TrafficSource["Application Traffic<br/>Network Connections"] --> PortBinding{"Port Binding Type"}
    
    PortBinding --> DirectBinding["Direct Port Binding<br/>Hidden: False"]
    PortBinding --> ProxyRouting["Proxy Routing<br/>Hidden: True"]
    
    DirectBinding --> SpecificListener["Specific Listener<br/>Known Protocol"]
    ProxyRouting --> ProxyTCP["ProxyTCPListener<br/>Port 38926"]
    ProxyRouting --> ProxyUDP["ProxyUDPListener<br/>Port 38926"]
    
    ProxyTCP --> ProtocolDetection["Protocol Detection<br/>taste() Methods"]
    ProxyUDP --> ProtocolDetection
    
    ProtocolDetection --> BestMatch["Best Match Listener<br/>Highest Score"]
    
    SpecificListener --> ServiceResponse["Service Response<br/>Protocol Emulation"]
    BestMatch --> ServiceResponse
    
    ServiceResponse --> NBICollection["NBI Collection<br/>Network Indicators"]
    NBICollection --> HTMLReport["HTML Report Generation<br/>Interactive Analysis"]
```

Sources: [README.md:762-765](), [fakenet/listeners/]()

## Data Flow and Output Systems

FakeNet-NG generates multiple output formats to support different analysis workflows, from real-time monitoring to post-analysis reporting.

### Output Generation Pipeline

```mermaid
flowchart LR
    subgraph "Data Collection"
        PacketCapture["Packet Capture<br/>Diverter Layer"]
        ListenerInteractions["Listener Interactions<br/>Protocol Emulation"]
        ProcessInfo["Process Information<br/>PID/Process Name"]
    end
    
    subgraph "Processing"
        PCAPWriter["PCAP Writer<br/>Raw Packet Data"]
        NBICollector["NBI Collector<br/>Network Indicators"]
        LogFormatter["Log Formatter<br/>Console Output"]
    end
    
    subgraph "Output Files"
        PCAPFile["PCAP File<br/>packets_timestamp.pcap"]
        HTMLReport["HTML Report<br/>report_timestamp.html"]
        ConsoleLog["Console Output<br/>Real-time Logging"]
    end
    
    PacketCapture --> PCAPWriter
    ListenerInteractions --> NBICollector
    ProcessInfo --> NBICollector
    
    PCAPWriter --> PCAPFile
    NBICollector --> HTMLReport
    PacketCapture --> LogFormatter
    ListenerInteractions --> LogFormatter
    LogFormatter --> ConsoleLog
```

Sources: [fakenet/fakenet.py:279-288](), [README.md:300-331]()

## Configuration and Extensibility

The system uses INI-based configuration files parsed by the `ConfigParser` class, with support for dynamic listener expansion and flexible filtering rules.

### Configuration Processing Flow

The configuration system processes multiple types of settings:

- **FakeNet Section**: Global application settings
- **Diverter Section**: Traffic interception configuration  
- **Listener Sections**: Individual service configurations

Each listener configuration can specify port ranges that are automatically expanded into individual listener instances through the `expand_listeners()` method.

Sources: [fakenet/fakenet.py:64-136](), [README.md:332-766]()

## Platform-Specific Implementation Details

### Windows Implementation
- Uses `WinDivert` driver for packet interception
- Supports `SingleHost` network mode only
- Integrates with Windows services and registry
- Implements `WinUtilMixin` for Windows-specific utilities

### Linux Implementation  
- Uses `NetfilterQueue` for packet interception
- Supports both `MultiHost` and `SingleHost` modes
- Integrates with `iptables` for traffic routing
- Implements `LinUtilMixin` for Linux-specific utilities

The `DiverterPerOsDelegate` abstract base class formalizes the interface that platform-specific implementations must provide.

Sources: [docs/architecture.md:67-90](), [fakenet/fakenet.py:160-207]()

---

# Page: Core Application

# Core Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/fakenet.py](fakenet/fakenet.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Core Application encompasses the main orchestration logic, startup/shutdown lifecycle, and configuration management for FakeNet-NG. This document covers the `Fakenet` class, command-line interface, configuration parsing, and the overall application lifecycle. For details about traffic interception, see [Traffic Diverters](#4). For information about service emulation, see [Listeners System](#5).

## Application Architecture

The core application is built around the `Fakenet` class which serves as the central orchestrator. It manages configuration parsing, coordinates the startup of diverters and listeners, and handles the application lifecycle.

### Core Application Components

```mermaid
graph TB
    main["main()"]
    CLI["Command Line Parser<br/>OptionParser"]
    Logging["Logging System<br/>StreamHandler/SysLogHandler"]
    FakenetClass["Fakenet Class<br/>Core Orchestrator"]
    ConfigParser["Configuration Parser<br/>INI File Processing"]
    IfaceInfo["IfaceIpInfo<br/>Network Interface Detection"]
    
    main --> CLI
    main --> Logging
    main --> FakenetClass
    FakenetClass --> ConfigParser
    FakenetClass --> IfaceInfo
    
    subgraph "External Dependencies"
        DiverterModule["Diverter Module<br/>Platform-specific"]
        ListenerModules["Listener Modules<br/>Protocol-specific"]
    end
    
    FakenetClass --> DiverterModule
    FakenetClass --> ListenerModules
```

Sources: [fakenet/fakenet.py:39-288](), [fakenet/fakenet.py:290-340](), [fakenet/fakenet.py:342-456]()

### Application State Management

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> ConfigParsing: parse_config()
    ConfigParsing --> ComponentSetup: start()
    ComponentSetup --> Running
    Running --> Shutdown: stop() or KeyboardInterrupt
    Shutdown --> [*]
    
    state ComponentSetup {
        [*] --> DiverterSetup
        DiverterSetup --> ListenerSetup
        ListenerSetup --> ComponentLinking
        ComponentLinking --> [*]
    }
    
    state Running {
        [*] --> MainLoop
        MainLoop --> StopFlagCheck
        StopFlagCheck --> MainLoop: continue
        StopFlagCheck --> [*]: stop flag found
    }
```

Sources: [fakenet/fakenet.py:138-287](), [fakenet/fakenet.py:279-287](), [fakenet/fakenet.py:433-452]()

## Main Entry Point

The application starts through the `main()` function which handles command-line argument parsing, logging configuration, and application lifecycle management.

### Command Line Interface

| Option | Description | Default |
|--------|-------------|---------|
| `-c, --config-file` | Configuration filename | `configs/default.ini` |
| `-v, --verbose` | Enable verbose logging | `False` |
| `-l, --log-file` | Log to file | None |
| `-s, --log-syslog` | Log to syslog | `False` |
| `-f, --stop-flag` | Stop flag file path | None |
| `-n, --no-console-output` | Suppress console output | `False` |

### Logging Configuration

The application supports multiple logging destinations:
- Console output (default)
- File logging via `StreamHandler`
- Syslog via `SysLogHandler` (Linux) or `NTEventLogHandler` (Windows)

The logging format includes timestamp, logger name, and message: `%(asctime)s [%(name)18s] %(message)s`

Sources: [fakenet/fakenet.py:342-456](), [fakenet/fakenet.py:359-422]()

## Fakenet Class

The `Fakenet` class is the core orchestrator that manages all FakeNet-NG components. It maintains references to the diverter, listeners, and configuration data.

### Class Structure

```python
class Fakenet(object):
    def __init__(self, logging_level = logging.INFO)
    def parse_config(self, config_filename)
    def expand_ports(self, ports_list)
    def expand_listeners(self, listeners_config)
    def start(self)
    def stop(self)
```

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `diverter` | Platform-specific Diverter | Traffic interception component |
| `fakenet_config` | `dict` | FakeNet section configuration |
| `diverter_config` | `dict` | Diverter section configuration |
| `listeners_config` | `OrderedDict` | Listener configurations |
| `running_listener_providers` | `list` | Active listener instances |
| `fakenet_config_dir` | `str` | Configuration directory path |

Sources: [fakenet/fakenet.py:39-63]()

## Configuration System

The configuration system parses INI files and organizes settings into three main categories: FakeNet settings, Diverter settings, and Listener settings.

### Configuration File Processing

```mermaid
flowchart TD
    ConfigFile["Configuration File<br/>INI Format"]
    ConfigParser["ConfigParser<br/>Python Standard Library"]
    
    ConfigFile --> ConfigParser
    ConfigParser --> SectionParsing["Section Processing"]
    
    SectionParsing --> FakeNetSection["FakeNet Section<br/>fakenet_config"]
    SectionParsing --> DiverterSection["Diverter Section<br/>diverter_config"]
    SectionParsing --> ListenerSections["Listener Sections<br/>listeners_config"]
    
    ListenerSections --> EnabledCheck["Enabled Check<br/>config.getboolean(section, 'enabled')"]
    EnabledCheck --> PortExpansion["Port Expansion<br/>expand_ports()"]
    PortExpansion --> ListenerExpansion["Listener Expansion<br/>expand_listeners()"]
    
    ListenerExpansion --> FinalConfig["Final Configuration<br/>OrderedDict"]
```

### Port Range Expansion

The `expand_ports()` method converts port specifications like `"80,443,8080-8090"` into individual port numbers. The `expand_listeners()` method creates separate listener configurations for each port when multiple ports are specified.

```python
# Example: Port range "80-82" becomes [80, 81, 82]
# Listener "HTTPListener_80", "HTTPListener_81", "HTTPListener_82"
```

Sources: [fakenet/fakenet.py:64-136](), [fakenet/fakenet.py:107-116](), [fakenet/fakenet.py:117-136]()

## Startup Lifecycle

The startup process follows a specific sequence to ensure proper component initialization and dependency resolution.

### Startup Sequence

```mermaid
sequenceDiagram
    participant Main as main()
    participant FN as Fakenet
    participant Config as ConfigParser
    participant Diverter as Platform Diverter
    participant Listeners as Listener Providers
    participant Callbacks as DiverterListenerCallbacks
    
    Main->>FN: Fakenet(logging_level)
    Main->>FN: parse_config(config_file)
    FN->>Config: ConfigParser.read()
    Config-->>FN: Configuration sections
    
    Main->>FN: start()
    
    alt Traffic Diversion Enabled
        FN->>Diverter: Create platform-specific diverter
        Note over FN,Diverter: Windows: WinDivert<br/>Linux: NetfilterQueue
    end
    
    FN->>Callbacks: DiverterListenerCallbacks(diverter)
    
    loop For each enabled listener
        FN->>Listeners: Create listener instance
        FN->>Listeners: listener.start()
    end
    
    FN->>Diverter: diverter.start()
    
    loop For each running listener
        FN->>Listeners: acceptListeners(running_listeners)
        FN->>Listeners: acceptDiverter(diverter)
        FN->>Listeners: acceptDiverterListenerCallbacks(callbacks)
    end
```

### Platform-Specific Diverter Selection

The application automatically selects the appropriate diverter based on the platform:

- **Windows**: Uses `fakenet.diverters.windows.Diverter` with WinDivert
- **Linux**: Uses `fakenet.diverters.linux.Diverter` with NetfilterQueue

Network mode configuration is also platform-specific:
- Windows: Defaults to `singlehost` mode
- Linux: Defaults to `multihost` mode

### Listener Instantiation

Listeners are instantiated dynamically using reflection:

```python
listener_module = getattr(listeners, listener_config['listener'])
listener_provider = getattr(listener_module, listener_config['listener'])
listener_provider_instance = listener_provider(config, name, logging_level)
```

Sources: [fakenet/fakenet.py:138-277](), [fakenet/fakenet.py:150-207](), [fakenet/fakenet.py:214-250]()

## Shutdown Process

The shutdown process ensures clean termination of all components in the correct order.

### Shutdown Sequence

```mermaid
flowchart TD
    ShutdownTrigger["Shutdown Trigger<br/>KeyboardInterrupt or Stop Flag"]
    StopMethod["Fakenet.stop()"]
    
    ShutdownTrigger --> StopMethod
    StopMethod --> StopListeners["Stop All Listeners<br/>running_listener_providers"]
    StopListeners --> StopDiverter["Stop Diverter<br/>diverter.stop()"]
    StopDiverter --> CleanupFlag["Remove Stop Flag<br/>if exists"]
    CleanupFlag --> Exit["sys.exit(0)"]
```

### Stop Flag Mechanism

The application supports a stop flag file mechanism for automated shutdown:

```python
# Main loop checks for stop flag existence
if options.stop_flag and os.path.exists(options.stop_flag):
    fakenet.logger.info('Stop flag found at %s' % (options.stop_flag))
    break
```

Sources: [fakenet/fakenet.py:279-287](), [fakenet/fakenet.py:433-452]()

## Network Interface Management

The `IfaceIpInfo` class provides network interface enumeration and IP address resolution using the `netifaces` library.

### Interface Detection Architecture

```mermaid
classDiagram
    class IfaceIpInfo {
        +List~str~ ifaces
        +List~IfaceIp~ ips
        +Dict _ver_to_spec
        +List _valid_ipvers
        +__init__()
        +get_ips(ipvers, iface=None)
        -_tabulate_iface(iface, addrs, ipver)
        -_tabulate_link(iface, link, ipver)
    }
    
    class IfaceIp {
        +str iface
        +str ip
        +int ver
    }
    
    IfaceIpInfo --> IfaceIp : contains
    IfaceIpInfo --> netifaces : uses
```

### IP Address Resolution

The `get_ips()` method filters IP addresses based on version (IPv4/IPv6) and optional interface restrictions:

```python
# Get all IPv4 addresses
ipv4_addrs = iface_info.get_ips([4])

# Get IPv4 addresses for specific interface
eth0_addrs = iface_info.get_ips([4], 'eth0')
```

This functionality is crucial for:
- Determining the FakeNet bind address (`fn_addr`)
- Interface restriction in Linux multihost mode
- IP address validation for diverter configuration

Sources: [fakenet/fakenet.py:290-340]()

---

# Page: Traffic Diverters

# Traffic Diverters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributors.md](docs/contributors.md)
- [fakenet/defaultFiles/FakeNet.html](fakenet/defaultFiles/FakeNet.html)
- [fakenet/defaultFiles/FakeNet.txt](fakenet/defaultFiles/FakeNet.txt)
- [fakenet/diverters/diverterbase.py](fakenet/diverters/diverterbase.py)

</details>



Traffic Diverters form the core packet interception system in FakeNet-NG, responsible for capturing network traffic at the operating system level and redirecting it to local listeners for service emulation. This system provides the fundamental network manipulation capabilities that enable FakeNet-NG to simulate Internet connectivity for malware analysis.

For platform-specific implementation details, see [Linux Diverter](#4.1) and [Windows Diverter](#4.2). For information about how diverted traffic is processed by service emulators, see [Listeners System](#5).

## System Overview

The Traffic Diverter system operates as a packet-level interceptor that sits between network applications and the actual network stack. It captures packets before they leave the system, analyzes them to determine appropriate handling, and can modify or redirect them to local services.

## Traffic Diverter Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["Malware/Client Applications"]
    end
    
    subgraph "Traffic Diverter System"
        DiverterBase["DiverterBase<br/>fakenet/diverters/diverterbase.py"]
        WinDiverter["Windows Diverter<br/>fakenet/diverters/windows.py"]
        LinuxDiverter["Linux Diverter<br/>fakenet/diverters/linux.py"]
        WinUtilMixin["WinUtilMixin<br/>fakenet/diverters/winutil.py"]
        LinUtilMixin["LinUtilMixin<br/>fakenet/diverters/linutil.py"]
    end
    
    subgraph "OS-Specific Libraries"
        WinDivert["WinDivert/PyDivert<br/>Windows Packet Capture"]
        NetfilterQueue["NetfilterQueue<br/>Linux Packet Capture"]
    end
    
    subgraph "Listener System"
        ProxyListener["ProxyListener<br/>Protocol Detection"]
        DirectListeners["Direct Port Listeners<br/>HTTP, DNS, FTP, etc."]
    end
    
    App --> DiverterBase
    DiverterBase --> WinDiverter
    DiverterBase --> LinuxDiverter
    WinDiverter --> WinUtilMixin
    LinuxDiverter --> LinUtilMixin
    WinDiverter --> WinDivert
    LinuxDiverter --> NetfilterQueue
    DiverterBase --> ProxyListener
    DiverterBase --> DirectListeners
```

Sources: [fakenet/diverters/diverterbase.py:494-735](), [docs/architecture.md:21-91]()

## DiverterBase Class Architecture

The `DiverterBase` class serves as the foundation for all platform-specific diverter implementations, providing common packet processing logic and configuration management.

### Core Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DiverterBase` | Abstract base class providing packet processing logic | `handle_pkt()`, `start()`, `stop()` |
| `DiverterPerOSDelegate` | Abstract interface for OS-specific operations | `get_pid_comm()`, `getNewDestinationIp()` |
| `ListenerPorts` | Manages listener port bindings and metadata | `isListener()`, `isHidden()` |
| `DivertParms` | Encapsulates packet analysis criteria | `dport_bound`, `sport_bound`, `is_loopback` |

Sources: [fakenet/diverters/diverterbase.py:104-219](), [fakenet/diverters/diverterbase.py:494-523]()

## Packet Processing Pipeline

```mermaid
flowchart TD
    PacketCapture["Packet Captured<br/>OS-Specific Library"]
    PacketCtx["PacketCtx Created<br/>fnpacket.PacketCtx"]
    HandlePkt["handle_pkt()<br/>DiverterBase"]
    
    subgraph "Packet Analysis"
        ParseHeaders["Parse IP/TCP/UDP Headers"]
        GetPidComm["get_pid_comm()<br/>Process Identification"]
        CreateDivertParms["DivertParms Analysis<br/>Port binding checks"]
    end
    
    subgraph "Filtering Decisions"
        CheckBlacklist["Check Port/Process/Host<br/>Blacklists"]
        CheckWhitelist["Check Port/Process/Host<br/>Whitelists"]
        FilterDecision{"Pass Through?"}
    end
    
    subgraph "Traffic Routing"
        CheckHidden["dport_hidden_listener<br/>Hidden listener check"]
        CheckBound["dport_bound<br/>Direct listener check"]
        RouteDecision{"Routing Decision"}
        RedirectProxy["Redirect to ProxyListener<br/>Port 38926"]
        RedirectDirect["Redirect to Direct Listener"]
        PassThrough["Pass Through Unchanged"]
    end
    
    subgraph "Packet Modification"
        ModifyPacket["Modify Packet Headers<br/>NAT/Port Forwarding"]
        UpdateChecksum["Update Checksums"]
        SetMangled["Set pkt.mangled = True"]
    end
    
    SendPacket["Send Modified/Original Packet"]
    
    PacketCapture --> PacketCtx
    PacketCtx --> HandlePkt
    HandlePkt --> ParseHeaders
    ParseHeaders --> GetPidComm
    GetPidComm --> CreateDivertParms
    CreateDivertParms --> CheckBlacklist
    CheckBlacklist --> CheckWhitelist
    CheckWhitelist --> FilterDecision
    FilterDecision -->|Drop| PassThrough
    FilterDecision -->|Process| CheckHidden
    CheckHidden --> CheckBound
    CheckBound --> RouteDecision
    RouteDecision -->|Hidden Listener| RedirectProxy
    RouteDecision -->|Bound Listener| RedirectDirect
    RouteDecision -->|No Listener| PassThrough
    RedirectProxy --> ModifyPacket
    RedirectDirect --> ModifyPacket
    ModifyPacket --> UpdateChecksum
    UpdateChecksum --> SetMangled
    SetMangled --> SendPacket
    PassThrough --> SendPacket
```

Sources: [fakenet/diverters/diverterbase.py:1094-1320](), [fakenet/diverters/diverterbase.py:35-103]()

## Listener Port Management

The Traffic Diverter maintains detailed metadata about listener configurations through the `ListenerPorts` and `ListenerMeta` classes.

### ListenerMeta Configuration

```mermaid
classDiagram
    class ListenerMeta {
        +proto: str
        +port: int
        +hidden: bool
        +proc_bl: list
        +proc_wl: list
        +host_bl: list
        +host_wl: list
        +cmd_template: str
        +setProcessWhitelist()
        +setProcessBlacklist()
        +setHostWhitelist()
        +setHostBlacklist()
        +setExecuteCmd()
    }
    
    class ListenerPorts {
        +protos: dict
        +addListener(ListenerMeta)
        +isListener(proto, port)
        +isHidden(proto, port)
        +getExecuteCmd(proto, port)
        +isProcessWhiteListMiss()
        +isProcessBlackListHit()
        +isHostWhiteListMiss()
        +isHostBlackListHit()
    }
    
    class DiverterBase {
        +listener_ports: ListenerPorts
        +parse_listeners_config()
        +build_cmd()
    }
    
    ListenerPorts --> ListenerMeta
    DiverterBase --> ListenerPorts
```

Sources: [fakenet/diverters/diverterbase.py:229-289](), [fakenet/diverters/diverterbase.py:291-466]()

## Process and Host Filtering

The diverter system implements comprehensive filtering capabilities based on process names, process IDs, and host addresses.

### Filtering Logic Flow

| Filter Type | Whitelist Behavior | Blacklist Behavior |
|-------------|-------------------|-------------------|
| Process | Only listed processes are diverted | Listed processes are ignored |
| Host | Only listed hosts are diverted | Listed hosts are ignored |
| Port | N/A (managed by listeners) | Listed ports are ignored |

The filtering is implemented through methods like `isProcessWhiteListMiss()` and `isHostBlackListHit()` which return boolean values indicating whether traffic should be filtered.

Sources: [fakenet/diverters/diverterbase.py:399-465](), [fakenet/diverters/diverterbase.py:785-909]()

## Session Management and NAT

The Traffic Diverter maintains session state to enable proper Network Address Translation (NAT) and port forwarding for bidirectional communication.

### Key Data Structures

| Structure | Purpose | Key Operations |
|-----------|---------|----------------|
| `sessions` | Maps source ports to destination info | Session lookup and creation |
| `port_fwd_table` | Port forwarding mappings | Response packet source port fixup |
| `ip_fwd_table` | IP address mappings | Response packet destination IP fixup |
| `ignore_table` | Conversations to ignore | Prevent spurious port forwarding |

Sources: [fakenet/diverters/diverterbase.py:570-598](), [fakenet/diverters/diverterbase.py:1321-1500]()

## Integration with OS-Specific Implementations

The `DiverterBase` class defines abstract methods that must be implemented by platform-specific subclasses:

### Required Abstract Methods

```mermaid
classDiagram
    class DiverterBase {
        <<abstract>>
        +startCallback()
        +stopCallback()
    }
    
    class DiverterPerOSDelegate {
        <<abstract>>
        +check_active_ethernet_adapters()
        +check_ipaddresses()
        +check_gateways()
        +fix_gateway()
        +check_dns_servers()
        +fix_dns()
        +get_pid_comm(pkt)
        +getNewDestinationIp(src_ip)
    }
    
    class WindowsDiverter {
        +startCallback()
        +stopCallback()
    }
    
    class LinuxDiverter {
        +startCallback()  
        +stopCallback()
    }
    
    class WinUtilMixin {
        +check_active_ethernet_adapters()
        +get_pid_comm(pkt)
        +getNewDestinationIp(src_ip)
    }
    
    class LinUtilMixin {
        +check_active_ethernet_adapters()
        +get_pid_comm(pkt)
        +getNewDestinationIp(src_ip)
    }
    
    DiverterBase <|-- WindowsDiverter
    DiverterBase <|-- LinuxDiverter
    DiverterPerOSDelegate <|-- WinUtilMixin
    DiverterPerOSDelegate <|-- LinUtilMixin
    WindowsDiverter --|> WinUtilMixin
    LinuxDiverter --|> LinUtilMixin
```

Sources: [fakenet/diverters/diverterbase.py:713-735](), [fakenet/diverters/diverterbase.py:104-219]()

## Configuration and Initialization

The Traffic Diverter system is configured through INI-style configuration files and performs extensive network environment validation during initialization.

### Initialization Sequence

1. **Configuration Parsing** - Parse diverter and listener configuration sections
2. **Network Validation** - Check ethernet adapters, IP addresses, gateways, DNS
3. **Listener Registration** - Build `ListenerPorts` database from listener configs
4. **OS-Specific Setup** - Initialize platform-specific packet capture mechanisms
5. **Filtering Setup** - Configure process, host, and port blacklists/whitelists

The initialization process includes automatic network configuration fixes (gateway and DNS setup) if enabled via the `fixgateway` and `fixdns` configuration options.

Sources: [fakenet/diverters/diverterbase.py:502-693](), [fakenet/diverters/diverterbase.py:1012-1089]()

---

# Page: Linux Diverter

# Linux Diverter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/fakenet_architecture.png](docs/fakenet_architecture.png)
- [docs/internals.md](docs/internals.md)
- [fakenet/diverters/linutil.py](fakenet/diverters/linutil.py)
- [fakenet/diverters/linux.py](fakenet/diverters/linux.py)

</details>



## Purpose and Scope

The Linux Diverter is FakeNet-NG's platform-specific traffic interception implementation for Linux systems. It uses Linux's Netfilter framework through `python-netfilterqueue` and `iptables` to intercept, analyze, and redirect network traffic to local service listeners. This document covers the Linux Diverter's architecture, packet processing mechanisms, and integration with the broader FakeNet-NG system.

For information about Windows traffic interception, see [Windows Diverter](#4.2). For details on how intercepted traffic is routed to service emulators, see [Listeners System](#5).

## Architecture Overview

The Linux Diverter operates in two distinct modes: **SingleHost** mode simulates the Internet for the local machine, while **MultiHost** mode acts as a gateway to simulate the Internet for remote machines. The system uses a layered architecture with clear separation between platform-specific Linux utilities and common diverter functionality.

### Core Component Architecture

```mermaid
graph TB
    subgraph "Linux Diverter Core"
        Diverter["Diverter<br/>(linux.py)"]
        LinuxPacketCtx["LinuxPacketCtx<br/>Packet Wrapper"]
    end
    
    subgraph "Base Classes"
        DiverterBase["DiverterBase<br/>Common Interface"]
        LinUtilMixin["LinUtilMixin<br/>Linux Utilities"]
    end
    
    subgraph "Netfilter Integration"
        LinuxDiverterNfqueue["LinuxDiverterNfqueue<br/>Queue Management"]
        NetfilterQueue["NetfilterQueue<br/>python-netfilterqueue"]
    end
    
    subgraph "Iptables Management"
        IptCmdTemplateBase["IptCmdTemplateBase<br/>Rule Management"]
        IptCmdTemplateNfq["IptCmdTemplateNfq<br/>NFQUEUE Rules"]
        IptCmdTemplateRedir["IptCmdTemplateRedir<br/>REDIRECT Rules"]
        IptCmdTemplateIcmpRedir["IptCmdTemplateIcmpRedir<br/>ICMP Rules"]
    end
    
    subgraph "System Integration"
        Iptables["iptables<br/>Kernel Rules"]
        Netfilter["Linux Netfilter<br/>Kernel Framework"]
    end
    
    Diverter --> DiverterBase
    Diverter --> LinUtilMixin
    Diverter --> LinuxPacketCtx
    Diverter --> LinuxDiverterNfqueue
    
    LinuxDiverterNfqueue --> NetfilterQueue
    LinuxDiverterNfqueue --> IptCmdTemplateNfq
    
    LinUtilMixin --> IptCmdTemplateBase
    IptCmdTemplateBase --> IptCmdTemplateNfq
    IptCmdTemplateBase --> IptCmdTemplateRedir
    IptCmdTemplateBase --> IptCmdTemplateIcmpRedir
    
    IptCmdTemplateNfq --> Iptables
    IptCmdTemplateRedir --> Iptables
    IptCmdTemplateIcmpRedir --> Iptables
    
    NetfilterQueue --> Netfilter
    Iptables --> Netfilter
```

Sources: [fakenet/diverters/linux.py:28-36](), [fakenet/diverters/linutil.py:261-264](), [fakenet/diverters/linutil.py:92-124]()

## Core Components

### Diverter Class

The main `Diverter` class inherits from both `DiverterBase` and `LinUtilMixin`, combining common diverter functionality with Linux-specific implementations. It manages the complete packet interception lifecycle from initialization to cleanup.

**Key responsibilities:**
- Initialize netfilter queues and iptables rules
- Process packets through configurable callback chains
- Manage network mode-specific behavior (SingleHost vs MultiHost)
- Handle process blacklisting and endpoint filtering

### LinuxDiverterNfqueue

The `LinuxDiverterNfqueue` class encapsulates netfilter queue management, providing a high-level interface for packet processing with built-in threading and timeout handling.

**Key features:**
- Automatic iptables rule addition and removal
- Threaded packet processing with timeout monitoring
- Asynchronous stop capability
- Netlink socket management

### Packet Processing Architecture

```mermaid
graph TD
    NetworkTraffic["Network Traffic"] --> NetfilterHooks["Linux Netfilter Hooks"]
    
    subgraph "Hook Locations"
        PreRouting["PREROUTING/raw<br/>handle_nonlocal"]
        Input["INPUT/mangle<br/>handle_incoming"] 
        Output["OUTPUT/raw<br/>handle_outgoing"]
    end
    
    subgraph "Packet Processing"
        LinuxPacketCtx_Creation["LinuxPacketCtx<br/>Creation"]
        HandlePkt["handle_pkt<br/>Callback Execution"]
        PacketModification["Packet Modification<br/>NAT & Port Forwarding"]
    end
    
    subgraph "Callback Chains"
        NetworkCbs["Network Layer<br/>Callbacks"]
        TransportCbs["Transport Layer<br/>Callbacks"]
    end
    
    NetfilterHooks --> PreRouting
    NetfilterHooks --> Input
    NetfilterHooks --> Output
    
    PreRouting --> LinuxPacketCtx_Creation
    Input --> LinuxPacketCtx_Creation
    Output --> LinuxPacketCtx_Creation
    
    LinuxPacketCtx_Creation --> HandlePkt
    HandlePkt --> NetworkCbs
    HandlePkt --> TransportCbs
    
    NetworkCbs --> PacketModification
    TransportCbs --> PacketModification
    
    PacketModification --> Accept["nfqpkt.accept()"]
```

Sources: [fakenet/diverters/linux.py:254-303](), [fakenet/diverters/linux.py:231-252](), [docs/internals.md:32-94]()

## Operating Modes

### SingleHost Mode

In SingleHost mode, the Linux Diverter simulates the Internet for the local machine by implementing custom NAT and port forwarding logic. This mode supports advanced features like process blacklisting.

**Hook Configuration:**
- `INPUT/mangle`: Handles incoming packets with port forwarding and source IP fixup
- `OUTPUT/raw`: Handles outgoing packets with IP redirection and source port fixup

**Packet Processing Flow:**
1. **Outgoing packets**: Check for foreign destinations → redirect to localhost
2. **Incoming packets**: Check for unbound ports → forward to default listeners
3. **Reply packets**: Fix up source ports and IPs to maintain connection state

### MultiHost Mode

MultiHost mode relies on the Linux kernel's built-in NAT capabilities via iptables `REDIRECT` rules, with FakeNet-NG handling only dynamic port forwarding.

**Hook Configuration:**
- `PREROUTING/raw`: Logs foreign-destined packets before NAT
- `INPUT/mangle`: Handles port forwarding for unbound ports
- `OUTPUT/raw`: Handles source port fixup for replies

### Mode Comparison Table

| Feature | SingleHost Mode | MultiHost Mode |
|---------|-----------------|----------------|
| NAT Implementation | Custom FakeNet-NG | Linux kernel (`conntrack`) |
| Process Blacklisting | Supported | Limited |
| IP Redirection | Custom logic | iptables `REDIRECT` |
| Hook Complexity | Higher | Lower |
| Target Use Case | Local analysis | Gateway analysis |

Sources: [docs/internals.md:18-46](), [fakenet/diverters/linux.py:119-124](), [fakenet/diverters/linux.py:165-201]()

## Packet Processing Pipeline

### Callback Chain Architecture

The Linux Diverter uses a flexible callback system that allows different processing logic for different packet directions and network modes.

```mermaid
graph LR
    subgraph "Callback Configuration"
        NonlocalCbs["nonlocal_net_cbs<br/>check_log_nonlocal<br/>check_log_icmp"]
        IncomingNetCbs["incoming_net_cbs<br/>(mode-dependent)"]
        IncomingTransCbs["incoming_trans_cbs<br/>maybe_redir_port<br/>maybe_fixup_srcip"]
        OutgoingNetCbs["outgoing_net_cbs<br/>check_log_nonlocal<br/>check_log_icmp"]
        OutgoingTransCbs["outgoing_trans_cbs<br/>maybe_fixup_sport<br/>maybe_redir_ip"]
    end
    
    subgraph "Packet Handlers"
        HandleNonlocal["handle_nonlocal<br/>MultiHost only"]
        HandleIncoming["handle_incoming<br/>All modes"]
        HandleOutgoing["handle_outgoing<br/>All modes"]
    end
    
    NonlocalCbs --> HandleNonlocal
    IncomingNetCbs --> HandleIncoming
    IncomingTransCbs --> HandleIncoming
    OutgoingNetCbs --> HandleOutgoing
    OutgoingTransCbs --> HandleOutgoing
```

### Port Forwarding Decision Logic

The Linux Diverter implements a sophisticated port forwarding decision system based on boolean logic synthesis. The decision function determines when to redirect packets to default listeners:

**Logic Function:** `R(A, B, C, D) = A'D' + C'D'`

Where:
- A = source IP is local
- B = destination IP is local  
- C = source port is bound
- D = destination port is bound

**Translation:** Redirect if `(source not local AND destination port not bound) OR (source port not bound AND destination port not bound)`

Sources: [fakenet/diverters/linux.py:57-93](), [docs/internals.md:221-301]()

## Iptables Integration

### Rule Management System

The Linux Diverter uses a template-based system for managing iptables rules, ensuring consistent rule creation and cleanup.

```mermaid
graph TB
    subgraph "Rule Templates"
        IptCmdTemplateBase_Class["IptCmdTemplateBase<br/>Base Rule Logic"]
        IptCmdTemplateNfq_Class["IptCmdTemplateNfq<br/>NFQUEUE Rules"]
        IptCmdTemplateRedir_Class["IptCmdTemplateRedir<br/>REDIRECT Rules"] 
        IptCmdTemplateIcmpRedir_Class["IptCmdTemplateIcmpRedir<br/>ICMP REDIRECT"]
    end
    
    subgraph "Rule Operations"
        AddRule["add()<br/>iptables -I"]
        RemoveRule["remove()<br/>iptables -D"]
        FormatRule["_iptables_format()<br/>Command Construction"]
    end
    
    subgraph "Integration Points"
        LinuxDiverterNfqueue_Integration["LinuxDiverterNfqueue<br/>Queue Rules"]
        LinUtilMixin_Integration["LinUtilMixin<br/>Redirect Rules"]
        Cleanup["Cleanup Process<br/>linux_remove_iptables_rules"]
    end
    
    IptCmdTemplateBase_Class --> IptCmdTemplateNfq_Class
    IptCmdTemplateBase_Class --> IptCmdTemplateRedir_Class
    IptCmdTemplateBase_Class --> IptCmdTemplateIcmpRedir_Class
    
    IptCmdTemplateBase_Class --> FormatRule
    FormatRule --> AddRule
    FormatRule --> RemoveRule
    
    IptCmdTemplateNfq_Class --> LinuxDiverterNfqueue_Integration
    IptCmdTemplateRedir_Class --> LinUtilMixin_Integration
    IptCmdTemplateIcmpRedir_Class --> LinUtilMixin_Integration
    
    LinuxDiverterNfqueue_Integration --> Cleanup
    LinUtilMixin_Integration --> Cleanup
```

### Rule Types and Purposes

| Rule Type | Purpose | Example |
|-----------|---------|---------|
| NFQUEUE | Route packets to netfilter queues | `iptables -I INPUT -t mangle -j NFQUEUE --queue-num 0` |
| REDIRECT | NAT redirection (MultiHost) | `iptables -I PREROUTING -t nat -j REDIRECT` |
| ICMP REDIRECT | ICMP packet redirection | `iptables -I OUTPUT -t nat -p icmp -j REDIRECT` |

Sources: [fakenet/diverters/linutil.py:18-90](), [fakenet/diverters/linutil.py:410-431](), [fakenet/diverters/linutil.py:642-645]()

## Process and Socket Monitoring

### Endpoint Resolution System

The Linux Diverter provides sophisticated process identification capabilities by correlating network endpoints with process information through the `/proc` filesystem.

**Key functions:**
- `linux_find_sock_by_endpoint()`: Maps IP:port to socket inode
- `linux_find_processes()`: Finds PIDs by process name
- `linux_get_pid_comm_by_endpoint()`: Gets PID and command for endpoint
- `linux_endpoint_owned_by_processes()`: Checks if endpoint belongs to specific processes

### Process Monitoring Flow

```mermaid
sequenceDiagram
    participant Packet as "Incoming Packet"
    participant Diverter as "Linux Diverter"
    participant ProcFS as "/proc Filesystem"
    participant Decision as "Processing Decision"
    
    Packet->>Diverter: "Packet with src IP:port"
    Diverter->>ProcFS: "Search /proc/net/tcp for endpoint"
    ProcFS-->>Diverter: "Socket inode number"
    Diverter->>ProcFS: "Search /proc/*/fd/* for inode"
    ProcFS-->>Diverter: "Process PID"
    Diverter->>ProcFS: "Read /proc/PID/comm"
    ProcFS-->>Diverter: "Process name"
    Diverter->>Decision: "Check against blacklist"
    Decision-->>Diverter: "Allow/Block decision"
```

Sources: [fakenet/diverters/linutil.py:537-765](), [fakenet/diverters/linutil.py:707-741]()

## Configuration Integration

### Network Mode Detection

The Linux Diverter automatically configures its behavior based on the configured network mode:

```python
# Mode-specific callback configuration
if self.single_host_mode:
    self.incoming_trans_cbs.append(self.maybe_fixup_srcip)
    self.outgoing_net_cbs.append(self.check_log_nonlocal)
    self.outgoing_trans_cbs.append(self.maybe_redir_ip)
```

### DNS and Gateway Management

In SingleHost mode, the Linux Diverter can optionally manage system DNS and gateway settings:

- **DNS modification**: Updates `/etc/resolv.conf` to point to FakeNet-NG
- **Gateway setup**: Configures default route if missing
- **DNS cache flushing**: Executes configurable DNS flush commands

### Configuration Options

| Option | Purpose | Default |
|--------|---------|---------|
| `LinuxFlushIptables` | Clear existing iptables rules | Enabled |
| `LinuxRestrictInterface` | Limit to specific network interface | None |
| `ModifyLocalDNS` | Update system DNS settings | Disabled |
| `FixGateway` | Set default gateway if missing | Disabled |
| `LinuxFlushDNSCommand` | Command to flush DNS cache | None |

Sources: [fakenet/diverters/linux.py:104-180](), [fakenet/diverters/linutil.py:465-500](), [fakenet/diverters/linutil.py:653-660]()

## Integration with FakeNet-NG Core

The Linux Diverter integrates with the broader FakeNet-NG system through well-defined interfaces:

### Startup/Shutdown Lifecycle

1. **Initialization**: `init_diverter_linux()` configures callbacks and mode-specific settings
2. **Startup**: `startCallback()` establishes iptables rules and netfilter queues  
3. **Operation**: Packet processing through registered callbacks
4. **Shutdown**: `stopCallback()` cleanly removes rules and stops queues

### Listener Integration

The Linux Diverter works with the [Listeners System](#5) by:
- Redirecting unbound ports to default listeners
- Preserving connection state through NAT fixups
- Providing process information for listener decision-making
- Supporting SSL/TLS interception through the [Proxy Listener](#5.1)

Sources: [fakenet/diverters/linux.py:94-229](), [fakenet/diverters/diverterbase.py]()

---

# Page: Windows Diverter

# Windows Diverter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/diverters/diverterbase.py](fakenet/diverters/diverterbase.py)
- [fakenet/diverters/windows.py](fakenet/diverters/windows.py)
- [fakenet/diverters/winutil.py](fakenet/diverters/winutil.py)

</details>



The Windows Diverter provides network traffic interception and redirection capabilities on Windows systems using the WinDivert library. It captures outbound IP packets, applies FakeNet-NG's decision logic, and redirects traffic to appropriate listeners for malware analysis.

For information about the Linux implementation, see [Linux Diverter](#4.1). For details about the listener system that processes redirected traffic, see [Listeners System](#5).

## Architecture Overview

The Windows Diverter implements platform-specific traffic interception through a layered architecture combining the WinDivert driver, Windows system APIs, and FakeNet-NG's core packet processing logic.

**Windows Diverter Architecture**

```mermaid
graph TB
    subgraph "Windows System Layer"
        WinDivert["WinDivert Driver<br/>Kernel-level packet capture"]
        WinAPIs["Windows APIs<br/>Services, Registry, Network"]
        PyDivert["pydivert Library<br/>Python WinDivert wrapper"]
    end
    
    subgraph "FakeNet-NG Windows Diverter"
        Diverter["Diverter Class<br/>fakenet/diverters/windows.py"]
        WinUtilMixin["WinUtilMixin<br/>fakenet/diverters/winutil.py"]
        WindowsPacketCtx["WindowsPacketCtx<br/>Windows packet wrapper"]
    end
    
    subgraph "Core Framework"
        DiverterBase["DiverterBase<br/>fakenet/diverters/diverterbase.py"]
        PacketProcessing["handle_pkt()<br/>Core packet processing"]
    end
    
    subgraph "Network Configuration"
        DNSService["DNS Service Control<br/>stop_service_helper()"]
        RegConfig["Registry Configuration<br/>set_dns_server()"]
        AdapterConfig["Network Adapter Setup<br/>fix_gateway(), fix_dns()"]
    end
    
    WinDivert --> PyDivert
    PyDivert --> Diverter
    WinAPIs --> WinUtilMixin
    
    Diverter --> DiverterBase
    Diverter --> WinUtilMixin
    Diverter --> WindowsPacketCtx
    
    DiverterBase --> PacketProcessing
    WinUtilMixin --> DNSService
    WinUtilMixin --> RegConfig
    WinUtilMixin --> AdapterConfig
    
    Diverter --> ProcessThread["divert_thread()<br/>Main packet loop"]
    ProcessThread --> PacketProcessing
```

Sources: [fakenet/diverters/windows.py:1-339](), [fakenet/diverters/diverterbase.py:494-735](), [fakenet/diverters/winutil.py:337-1484]()

## Core Components

### Diverter Class

The main `Diverter` class orchestrates Windows-specific traffic interception and inherits from both `DiverterBase` and `WinUtilMixin` to combine core functionality with Windows-specific utilities.

| Component | File Location | Primary Responsibilities |
|-----------|---------------|-------------------------|
| `Diverter` | [fakenet/diverters/windows.py:88-339]() | Main diverter implementation, WinDivert integration |
| `WindowsPacketCtx` | [fakenet/diverters/windows.py:25-86]() | Windows packet context with pydivert integration |
| `WinUtilMixin` | [fakenet/diverters/winutil.py:337-1484]() | Windows system APIs and utilities |
| `DiverterBase` | [fakenet/diverters/diverterbase.py:494-735]() | Cross-platform diverter base class |

The class initialization configures WinDivert with the filter `outbound and ip` and sets up Windows-specific IP address detection:

```python
self.filter = 'outbound and ip'
self.handle = WinDivert(filter=self.filter)
```

Sources: [fakenet/diverters/windows.py:88-149](), [fakenet/diverters/winutil.py:337-348]()

### Packet Processing Pipeline

The Windows Diverter processes packets through a dedicated thread that receives packets from WinDivert, applies FakeNet-NG logic, and reinjects modified packets.

**Packet Processing Flow**

```mermaid
flowchart TD
    WinDivertRecv["handle.recv()<br/>Receive from WinDivert"]
    CreateCtx["WindowsPacketCtx<br/>Wrap pydivert.Packet"]
    
    subgraph "Callback Processing"
        CB3["Layer 3 Callbacks<br/>check_log_icmp<br/>redirIcmpIpUnconditionally"]
        CB4["Layer 4 Callbacks<br/>maybe_redir_port<br/>maybe_fixup_sport<br/>maybe_redir_ip<br/>maybe_fixup_srcip"]
    end
    
    HandlePkt["handle_pkt()<br/>DiverterBase packet processing"]
    SetError["setLastErrorNull()<br/>WinDivert workaround"]
    SendPkt["handle.send()<br/>Reinject packet"]
    
    WinDivertRecv --> CreateCtx
    CreateCtx --> HandlePkt
    HandlePkt --> CB3
    CB3 --> CB4
    CB4 --> SetError
    SetError --> SendPkt
    
    subgraph "Packet Context Properties"
        SrcIP["src_ip setter<br/>Updates wdpkt.src_addr"]
        DstIP["dst_ip setter<br/>Updates wdpkt.dst_addr"]
        SrcPort["sport setter<br/>Updates wdpkt.src_port"]
        DstPort["dport setter<br/>Updates wdpkt.dst_port"]
    end
    
    CreateCtx --> SrcIP
    CreateCtx --> DstIP
    CreateCtx --> SrcPort
    CreateCtx --> DstPort
```

Sources: [fakenet/diverters/windows.py:173-221](), [fakenet/diverters/windows.py:25-86](), [fakenet/diverters/diverterbase.py:1161-1275]()

## Windows-Specific Features

### System Service Management

The Windows Diverter includes comprehensive Windows service management capabilities, particularly for DNS service control during operation.

```python
# DNS Service Control Methods
stop_service_helper('Dnscache')    # Disable DNS caching
start_service_helper('Dnscache')   # Re-enable on shutdown
```

Key service management functions in `WinUtilMixin`:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `stop_service_helper()` | Stops and disables Windows services | [fakenet/diverters/winutil.py:717-803]() |
| `start_service_helper()` | Starts and enables Windows services | [fakenet/diverters/winutil.py:630-715]() |
| `open_sc_manager()` | Opens service control manager | [fakenet/diverters/winutil.py:494-501]() |
| `control_service()` | Sends control codes to services | [fakenet/diverters/winutil.py:574-582]() |

Sources: [fakenet/diverters/windows.py:158-160](), [fakenet/diverters/windows.py:274-275](), [fakenet/diverters/winutil.py:630-803]()

### Network Configuration Management

The diverter automatically configures network settings to ensure proper traffic interception, including DNS server modification and gateway configuration for VMware environments.

**Network Configuration Components**

```mermaid
graph LR
    subgraph "DNS Configuration"
        SetDNS["set_dns_server()<br/>Modify registry NameServer"]
        RestoreDNS["restore_dns_server()<br/>Restore original settings"]
        FlushDNS["flush_dns()<br/>ipconfig /flushdns"]
    end
    
    subgraph "Gateway Configuration"
        FixGW["fix_gateway()<br/>Auto-configure VMware Host-Only"]
        DHCPRestore["adapters_dhcp_restore<br/>Track DHCP interfaces"]
    end
    
    subgraph "Registry Operations"
        GetReg["get_reg_value()<br/>Read registry values"]
        SetReg["set_reg_value()<br/>Write registry values"]
        NotifyIP["notify_ip_change()<br/>DhcpNotifyConfigChange"]
    end
    
    SetDNS --> SetReg
    RestoreDNS --> SetReg
    FixGW --> SetReg
    SetReg --> NotifyIP
    NotifyIP --> FlushDNS
```

Sources: [fakenet/diverters/winutil.py:1245-1293](), [fakenet/diverters/winutil.py:350-393](), [fakenet/diverters/winutil.py:1214-1241]()

### Process Identification

Windows-specific process identification uses Windows APIs to map network connections to processes, enabling process-based filtering and logging.

| API Function | Wrapper Method | Purpose |
|--------------|----------------|---------|
| `GetExtendedTcpTable` | `get_extended_tcp_table()` | Retrieve TCP connection table with PIDs |
| `GetExtendedUdpTable` | `get_extended_udp_table()` | Retrieve UDP connection table with PIDs |
| `GetProcessImageFileNameA` | `get_process_image_filename()` | Get executable name from PID |

The process identification flow:
1. `get_pid_comm()` determines if packet is TCP or UDP
2. Calls `_get_pid_port_tcp()` or `_get_pid_port_udp()` to find PID by port
3. Uses `get_process_image_filename()` to resolve PID to process name

Sources: [fakenet/diverters/winutil.py:437-447](), [fakenet/diverters/winutil.py:821-883](), [fakenet/diverters/winutil.py:894-917]()

## Lifecycle Management

### Initialization and Startup

The diverter initialization process configures Windows-specific settings and establishes WinDivert packet capture:

1. **Configuration Phase**: Parse diverter and listener configurations
2. **Network Validation**: Check interfaces, IP addresses, gateways, and DNS
3. **WinDivert Setup**: Initialize packet capture with `outbound and ip` filter
4. **System Configuration**: Modify DNS settings, stop DNS service if configured

### Runtime Operation

The `divert_thread()` method runs continuously, processing packets through the following sequence:

1. `handle.recv()` - Receive packet from WinDivert
2. `WindowsPacketCtx()` - Create packet context wrapper
3. `handle_pkt()` - Apply FakeNet-NG processing logic
4. `setLastErrorNull()` - Clear Windows LastError (WinDivert workaround)
5. `handle.send()` - Reinject processed packet

### Cleanup and Shutdown

The `stopCallback()` method restores system state:

```python
# Network restoration sequence
for interface_name in self.adapters_dhcp_restore:
    # Restore DHCP settings with netsh
for interface_name in self.adapters_dns_restore:  
    # Restore DNS settings with netsh
if self.is_set('modifylocaldns'):
    self.restore_dns_server()  # Restore registry DNS settings
if self.is_set('stopdnsservice'):
    self.start_service_helper('Dnscache')  # Re-enable DNS service
```

Sources: [fakenet/diverters/windows.py:153-171](), [fakenet/diverters/windows.py:173-221](), [fakenet/diverters/windows.py:222-279]()

## ICMP Handling

Windows requires special handling for ICMP packets since iptables-style REDIRECT rules are not available. The `redirIcmpIpUnconditionally()` callback redirects ICMP packets to local addresses when they target foreign destinations.

```python
if (pkt.is_icmp and 
    pkt.icmp_id not in self.blacklist_ids["ICMP"] and
    pkt.dst_ip not in [self.loopback_ip, self.external_ip]):
    pkt.dst_ip = self.getNewDestinationIp(pkt.src_ip)
```

The `getNewDestinationIp()` method returns `loopback_ip` for loopback traffic and `external_ip` for external traffic to ensure proper routing on Windows.

Sources: [fakenet/diverters/windows.py:295-310](), [fakenet/diverters/winutil.py:338-348]()

---

# Page: Listeners System

# Listeners System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/configs/debug.ini](fakenet/configs/debug.ini)
- [fakenet/listeners/ProxyListener.py](fakenet/listeners/ProxyListener.py)
- [fakenet/listeners/__init__.py](fakenet/listeners/__init__.py)

</details>



This document covers the FakeNet-NG listener architecture, which provides service emulation for intercepted network traffic. The listeners system implements protocol-specific service handlers that respond to client requests, creating realistic network service environments for malware analysis. For details about specific protocol implementations, see [Proxy Listener](#5.1), [HTTP Listener](#5.2), [Network Protocol Listeners](#5.3), and [Communication Protocol Listeners](#5.4).

## Architecture Overview

The listeners system operates as a modular service emulation layer that receives traffic from the diverters and provides appropriate protocol responses. The system is built around a plugin-based architecture where each listener implements a specific network protocol or service.

### Core Components

The listener architecture consists of several key components working together:

```mermaid
graph TB
    subgraph "Traffic Flow"
        Diverter["Diverter<br/>(Traffic Interception)"]
        ProxyTCP["ProxyTCPListener<br/>Port 38926"]
        ProxyUDP["ProxyUDPListener<br/>Port 38926"]
    end
    
    subgraph "Protocol Detection"
        GetTopListener["get_top_listener()<br/>Function"]
        TasteMethod["listener.taste()<br/>Method"]
        SSLDetector["ssl_detector.looks_like_ssl()"]
    end
    
    subgraph "Service Handlers"
        HTTPListener["HTTPListener<br/>Port 80, 443"]
        DNSListener["DNSListener<br/>Port 53"]
        SMTPListener["SMTPListener<br/>Port 25"]
        FTPListener["FTPListener<br/>Port 21"]
        RawListener["RawListener<br/>Port 1337"]
        Others["IRCListener, TFTPListener<br/>POPListener"]
    end
    
    subgraph "Server Infrastructure"
        ThreadedTCPServer["ThreadedTCPServer<br/>socketserver.ThreadingMixIn"]
        ThreadedUDPServer["ThreadedUDPServer<br/>socketserver.ThreadingMixIn"]
        TCPHandler["ThreadedTCPRequestHandler"]
        UDPHandler["ThreadedUDPRequestHandler"]
    end
    
    Diverter --> ProxyTCP
    Diverter --> ProxyUDP
    
    ProxyTCP --> GetTopListener
    ProxyUDP --> GetTopListener
    GetTopListener --> TasteMethod
    GetTopListener --> SSLDetector
    
    TasteMethod --> HTTPListener
    TasteMethod --> DNSListener
    TasteMethod --> SMTPListener
    TasteMethod --> FTPListener
    TasteMethod --> RawListener
    TasteMethod --> Others
    
    ProxyTCP --> ThreadedTCPServer
    ProxyUDP --> ThreadedUDPServer
    ThreadedTCPServer --> TCPHandler
    ThreadedUDPServer --> UDPHandler
```

Sources: [fakenet/listeners/ProxyListener.py:1-362](), [fakenet/listeners/__init__.py:1-17]()

### Listener Discovery and Loading

The listener system uses a module-based discovery mechanism where all available listeners are imported through the `__init__.py` file:

| Listener Module | Protocol | Default Port | Purpose |
|-----------------|----------|--------------|---------|
| `HTTPListener` | TCP | 80, 443 | Web server emulation |
| `DNSListener` | UDP | 53 | DNS resolution service |
| `SMTPListener` | TCP | 25 | Email sending service |
| `FTPListener` | TCP | 21 | File transfer service |
| `IRCListener` | TCP | 6667 | Chat protocol service |
| `TFTPListener` | UDP | 69 | Trivial file transfer |
| `POPListener` | TCP | 110 | Email retrieval service |
| `RawListener` | TCP/UDP | 1337 | Generic echo service |
| `ProxyListener` | TCP/UDP | 38926 | Protocol detection router |

Sources: [fakenet/listeners/__init__.py:3-12](), [fakenet/configs/debug.ini:31-70]()

## Protocol Detection and Routing System

The `ProxyListener` class serves as the central traffic routing system, implementing intelligent protocol detection through the `get_top_listener()` function and individual listener `taste()` methods.

### Traffic Processing Pipeline

```mermaid
flowchart TD
    IncomingPacket["Incoming Network Packet"]
    
    subgraph "ProxyListener Processing"
        RecvData["remote_sock.recv(BUF_SZ, MSG_PEEK)"]
        SSLCheck["ssl_detector.looks_like_ssl(data)"]
        SSLWrap["sslwrapper.wrap_socket()"]
        GetListener["get_top_listener(config, data, listeners, diverter)"]
    end
    
    subgraph "Protocol Detection Loop"
        TasteLoop["for listener in listeners:"]
        CallTaste["confidence = listener.taste(data, dport)"]
        CompareConfidence["if confidence > top_confidence"]
        UpdateTop["top_listener = listener"]
    end
    
    subgraph "Connection Establishment"
        CreateSocket["ThreadedTCPClientSocket()"]
        ConnectListener["listener_sock.connect()"]
        MapPorts["diverterListenerCallbacks.mapProxySportToOrigSport()"]
        ProxyData["Bidirectional data proxying"]
    end
    
    IncomingPacket --> RecvData
    RecvData --> SSLCheck
    SSLCheck -->|"SSL Detected"| SSLWrap
    SSLCheck -->|"Plain Text"| GetListener
    SSLWrap --> GetListener
    
    GetListener --> TasteLoop
    TasteLoop --> CallTaste
    CallTaste --> CompareConfidence
    CompareConfidence -->|"Higher Confidence"| UpdateTop
    UpdateTop --> TasteLoop
    CompareConfidence -->|"Lower Confidence"| TasteLoop
    TasteLoop -->|"All Listeners Tested"| CreateSocket
    
    CreateSocket --> ConnectListener
    ConnectListener --> MapPorts
    MapPorts --> ProxyData
```

Sources: [fakenet/listeners/ProxyListener.py:164-183](), [fakenet/listeners/ProxyListener.py:185-277]()

### SSL/TLS Handling

The proxy listener implements comprehensive SSL/TLS support through the `SSLWrapper` class and `ssl_detector` utilities:

```mermaid
graph LR
    subgraph "SSL Detection"
        IncomingData["Incoming Data"]
        SSLDetector["ssl_detector.looks_like_ssl()"]
        PlainText["Plain Text Path"]
        SSLPath["SSL/TLS Path"]
    end
    
    subgraph "SSL Processing"
        SSLWrapper["SSLWrapper<br/>config: cert_dir, static_ca"]
        WrapSocket["wrap_socket(remote_sock)"]
        DecryptedData["Decrypted Data"]
    end
    
    subgraph "Certificate Management"
        CertDir["cert_dir: configs/temp_certs"]
        StaticCA["static_ca configuration"]
        CACert["ca_cert, ca_key files"]
    end
    
    IncomingData --> SSLDetector
    SSLDetector -->|"No SSL Headers"| PlainText
    SSLDetector -->|"SSL Headers Detected"| SSLPath
    
    SSLPath --> SSLWrapper
    SSLWrapper --> WrapSocket
    WrapSocket --> DecryptedData
    
    SSLWrapper --> CertDir
    SSLWrapper --> StaticCA
    SSLWrapper --> CACert
```

Sources: [fakenet/listeners/ProxyListener.py:56-63](), [fakenet/listeners/ProxyListener.py:213-222]()

## Request Handler Architecture

The listener system implements separate request handlers for TCP and UDP protocols, each designed to handle the specific requirements of their respective transport protocols.

### TCP Request Processing

The `ThreadedTCPRequestHandler` manages persistent connections with bidirectional data flow:

```mermaid
sequenceDiagram
    participant Client
    participant TCPHandler as "ThreadedTCPRequestHandler"
    participant SSLWrapper as "SSLWrapper"
    participant GetTopListener as "get_top_listener()"
    participant TargetListener as "Selected Listener"
    participant ClientSocket as "ThreadedTCPClientSocket"
    
    Client->>TCPHandler: "TCP Connection + Data"
    TCPHandler->>TCPHandler: "recv(BUF_SZ, MSG_PEEK)"
    TCPHandler->>SSLWrapper: "looks_like_ssl(data)"
    
    alt SSL Detected
        SSLWrapper->>TCPHandler: "wrap_socket(remote_sock)"
        TCPHandler->>TCPHandler: "ssl_remote_sock.recv(BUF_SZ)"
    end
    
    TCPHandler->>GetTopListener: "get_top_listener(config, data, listeners)"
    GetTopListener->>TargetListener: "listener.taste(data, dport)"
    TargetListener->>GetTopListener: "confidence score"
    GetTopListener->>TCPHandler: "top_listener"
    
    TCPHandler->>ClientSocket: "ThreadedTCPClientSocket(local_ip, listener.port)"
    ClientSocket->>TargetListener: "connect()"
    TCPHandler->>TCPHandler: "mapProxySportToOrigSport()"
    
    loop Bidirectional Proxy
        TCPHandler->>ClientSocket: "remote_q.put(client_data)"
        ClientSocket->>TargetListener: "sock.send(data)"
        TargetListener->>ClientSocket: "response_data"
        ClientSocket->>TCPHandler: "listener_q.put(response_data)"
        TCPHandler->>Client: "send(response_data)"
    end
```

Sources: [fakenet/listeners/ProxyListener.py:185-277](), [fakenet/listeners/ProxyListener.py:114-157]()

### UDP Request Processing

The `ThreadedUDPRequestHandler` handles stateless UDP communications with a simpler request-response pattern:

```mermaid
flowchart TD
    UDPPacket["UDP Packet from Client"]
    ExtractData["data = request[0]<br/>remote_sock = request[1]"]
    LogPacket["logger.debug('Received UDP packet')"]
    GetTopListener["get_top_listener(config, data, listeners)"]
    
    subgraph "UDP Socket Handling"
        CreateSocket["socket.socket(AF_INET, SOCK_DGRAM)"]
        BindSocket["sock.bind((local_ip, 0))"]
        GetNewPort["new_sport = sock.getsockname()[1]"]
        MapPort["mapProxySportToOrigSport('UDP', orig_src_port, new_sport)"]
    end
    
    SendToListener["sock.sendto(data, (local_ip, listener.port))"]
    ReceiveReply["reply = sock.recv(BUF_SZ)"]
    CloseSocket["sock.close()"]
    SendReply["remote_sock.sendto(reply, (orig_src_ip, orig_src_port))"]
    
    UDPPacket --> ExtractData
    ExtractData --> LogPacket
    LogPacket --> GetTopListener
    GetTopListener --> CreateSocket
    CreateSocket --> BindSocket
    BindSocket --> GetNewPort
    GetNewPort --> MapPort
    MapPort --> SendToListener
    SendToListener --> ReceiveReply
    ReceiveReply --> CloseSocket
    CloseSocket --> SendReply
```

Sources: [fakenet/listeners/ProxyListener.py:278-321]()

## Configuration Integration

The listener system integrates with FakeNet-NG's INI-based configuration system, allowing fine-grained control over listener behavior and deployment.

### Configuration Structure

Each listener can be configured with specific parameters through dedicated configuration sections:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        ConfigFile["debug.ini"]
        FakeNetSection["[FakeNet]<br/>DivertTraffic: Yes"]
        DiverterSection["[Diverter]<br/>DefaultTCPListener, DefaultUDPListener"]
    end
    
    subgraph "Listener Sections"
        DNSConfig["[DNS Server]<br/>Port: 53, Protocol: UDP<br/>ResponseA, ResponseMX"]
        RawTCPConfig["[RawTCPListener]<br/>Port: 1337, Protocol: TCP<br/>UseSSL: No"]
        SMTPConfig["[SMTPListener]<br/>Port: 25, Protocol: TCP<br/>UseSSL: No"]
        POPConfig["[POPServer]<br/>Port: 110, Protocol: TCP<br/>Timeout: 30"]
    end
    
    subgraph "ProxyListener Config"
        ProxyConfig["ProxyListener Configuration<br/>cert_dir, networkmode<br/>static_ca, ca_cert, ca_key"]
    end
    
    ConfigFile --> FakeNetSection
    ConfigFile --> DiverterSection
    ConfigFile --> DNSConfig
    ConfigFile --> RawTCPConfig
    ConfigFile --> SMTPConfig
    ConfigFile --> POPConfig
    
    DiverterSection --> ProxyConfig
```

### Listener Initialization Process

The `ProxyListener.__init__()` method demonstrates the configuration-driven initialization pattern used across the listener system:

| Configuration Key | Purpose | Default Value |
|-------------------|---------|---------------|
| `protocol` | Transport protocol (TCP/UDP) | Required |
| `port` | Listen port number | Required |
| `ipaddr` | Bind IP address | Required |
| `cert_dir` | SSL certificate directory | `configs/temp_certs` |
| `networkmode` | Network operation mode | None |
| `static_ca` | Use static CA certificate | `No` |
| `ca_cert` | CA certificate file path | None |
| `ca_key` | CA private key file path | None |

Sources: [fakenet/listeners/ProxyListener.py:25-46](), [fakenet/configs/debug.ini:31-70]()

The listeners system provides the core service emulation capabilities that make FakeNet-NG effective for dynamic malware analysis, with the `ProxyListener` serving as the intelligent traffic router that ensures each network protocol receives appropriate handling through specialized listener implementations.

---

# Page: Proxy Listener

# Proxy Listener

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributors.md](docs/contributors.md)
- [fakenet/defaultFiles/FakeNet.html](fakenet/defaultFiles/FakeNet.html)
- [fakenet/defaultFiles/FakeNet.txt](fakenet/defaultFiles/FakeNet.txt)
- [fakenet/listeners/ProxyListener.py](fakenet/listeners/ProxyListener.py)

</details>



The ProxyListener is the intelligent traffic routing component that serves as the primary intermediary between the traffic diverters and protocol-specific listeners in FakeNet-NG. It implements content-based protocol detection, SSL/TLS handling, and dynamic routing to appropriate service handlers.

This document covers the ProxyListener's architecture, traffic processing flow, and protocol detection mechanisms. For information about specific protocol listeners that the ProxyListener routes to, see [Network Protocol Listeners](#5.3) and [Communication Protocol Listeners](#5.4). For details about the traffic diverters that feed traffic to the ProxyListener, see [Traffic Diverters](#4).

## System Overview

The ProxyListener operates as a full-duplex proxy that can handle both TCP and UDP traffic. Unlike direct port binding approaches, it uses intelligent protocol detection to determine the most appropriate listener for incoming connections. The system samples application-layer data, handles SSL/TLS encryption transparently, and routes traffic based on protocol signatures.

```mermaid
graph TB
    subgraph "Traffic Sources"
        WinDiverter["Windows Diverter"]
        LinuxDiverter["Linux Diverter"]
    end
    
    subgraph "ProxyListener Core"
        ProxyListener["ProxyListener"]
        ThreadedTCPServer["ThreadedTCPServer"]
        ThreadedUDPServer["ThreadedUDPServer"]
    end
    
    subgraph "Request Processing"
        TCPHandler["ThreadedTCPRequestHandler"]
        UDPHandler["ThreadedUDPRequestHandler"]
        ClientSocket["ThreadedTCPClientSocket"]
    end
    
    subgraph "Protocol Detection"
        ssl_detector["ssl_detector"]
        SSLWrapper["SSLWrapper"]
        get_top_listener["get_top_listener()"]
    end
    
    subgraph "Target Listeners"
        HTTPListener["HTTPListener"]
        DNSListener["DNSListener"]
        FTPListener["FTPListener"]
        SMTPListener["SMTPListener"]
        OtherListeners["Other Protocol Listeners"]
    end
    
    WinDiverter --> ProxyListener
    LinuxDiverter --> ProxyListener
    ProxyListener --> ThreadedTCPServer
    ProxyListener --> ThreadedUDPServer
    ThreadedTCPServer --> TCPHandler
    ThreadedUDPServer --> UDPHandler
    TCPHandler --> ssl_detector
    TCPHandler --> SSLWrapper
    TCPHandler --> get_top_listener
    TCPHandler --> ClientSocket
    get_top_listener --> HTTPListener
    get_top_listener --> DNSListener
    get_top_listener --> FTPListener
    get_top_listener --> SMTPListener
    get_top_listener --> OtherListeners
    ClientSocket --> HTTPListener
    ClientSocket --> FTPListener
    ClientSocket --> SMTPListener
```

Sources: [fakenet/listeners/ProxyListener.py:1-362](), [docs/architecture.md:92-101]()

## Core Architecture Components

The ProxyListener system consists of several key classes that work together to provide intelligent traffic routing:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `ProxyListener` | Main orchestrator class | Manages server lifecycle and configuration |
| `ThreadedTCPServer` | TCP server implementation | Extends `socketserver.ThreadingMixIn` and `socketserver.TCPServer` |
| `ThreadedUDPServer` | UDP server implementation | Extends `socketserver.ThreadingMixIn` and `socketserver.UDPServer` |
| `ThreadedTCPRequestHandler` | TCP request processor | Handles SSL detection and listener routing |
| `ThreadedUDPRequestHandler` | UDP request processor | Handles UDP packet forwarding |
| `ThreadedTCPClientSocket` | Client connection manager | Manages proxy connections to target listeners |

```mermaid
classDiagram
    class ProxyListener {
        +config dict
        +name string
        +local_ip string  
        +server ThreadedServer
        +sslwrapper SSLWrapper
        +start()
        +stop()
        +acceptListeners()
        +acceptDiverter()
    }
    
    class ThreadedTCPServer {
        +config dict
        +logger Logger
        +listeners list
        +diverter Diverter
        +sslwrapper SSLWrapper
    }
    
    class ThreadedUDPServer {
        +config dict
        +logger Logger
        +listeners list
        +diverter Diverter
        +fwd_table dict
    }
    
    class ThreadedTCPRequestHandler {
        +handle()
    }
    
    class ThreadedUDPRequestHandler {
        +handle()
    }
    
    class ThreadedTCPClientSocket {
        +ip string
        +port int
        +listener_q Queue
        +remote_q Queue
        +connect()
        +run()
    }
    
    ProxyListener --> ThreadedTCPServer
    ProxyListener --> ThreadedUDPServer
    ThreadedTCPServer --> ThreadedTCPRequestHandler
    ThreadedUDPServer --> ThreadedUDPRequestHandler
    ThreadedTCPRequestHandler --> ThreadedTCPClientSocket
```

Sources: [fakenet/listeners/ProxyListener.py:23-113](), [fakenet/listeners/ProxyListener.py:158-162](), [fakenet/listeners/ProxyListener.py:185-277](), [fakenet/listeners/ProxyListener.py:278-321]()

## Traffic Processing Flow

The ProxyListener implements a sophisticated traffic processing pipeline that handles both encrypted and unencrypted traffic:

### TCP Traffic Flow

```mermaid
flowchart TD
    A["Incoming TCP Connection"] --> B["ThreadedTCPRequestHandler.handle()"]
    B --> C["recv(BUF_SZ, MSG_PEEK)"]
    C --> D["ssl_detector.looks_like_ssl()"]
    D --> E{SSL Detected?}
    E -->|Yes| F["SSLWrapper.wrap_socket()"]
    E -->|No| G["Use Raw Data"]
    F --> H["ssl_remote_sock.recv()"]
    G --> I["get_top_listener()"]
    H --> I
    I --> J["Call listener.taste() for each listener"]
    J --> K["Select highest confidence listener"]
    K --> L["ThreadedTCPClientSocket.connect()"]
    L --> M["mapProxySportToOrigSport()"]
    M --> N["Start bidirectional proxy loop"]
    N --> O["Forward data between client and listener"]
```

Sources: [fakenet/listeners/ProxyListener.py:185-277](), [fakenet/listeners/ProxyListener.py:164-183]()

### UDP Traffic Flow

```mermaid
flowchart TD
    A["Incoming UDP Packet"] --> B["ThreadedUDPRequestHandler.handle()"]
    B --> C["Extract packet data"]
    C --> D["get_top_listener()"]
    D --> E["Call listener.taste() for each listener"]
    E --> F["Select highest confidence listener"]
    F --> G["Create new UDP socket"]
    G --> H["mapProxySportToOrigSport()"]
    H --> I["Forward packet to target listener"]
    I --> J["Receive response"]
    J --> K["Forward response to original client"]
```

Sources: [fakenet/listeners/ProxyListener.py:278-321]()

## Protocol Detection Mechanism

The core of the ProxyListener's intelligence lies in the `get_top_listener` function, which implements a confidence-based protocol detection system:

### Listener Selection Algorithm

```python
# Simplified algorithm from get_top_listener function
top_listener = None
top_confidence = 0
dport = diverter.getOriginalDestPort(orig_src_ip, orig_src_port, proto)

for listener in listeners:
    try:
        confidence = listener.taste(data, dport)
        if confidence > top_confidence:
            top_confidence = confidence
            top_listener = listener
    except:
        # Exception occurs if taste() is not implemented for this listener
        pass

return top_listener
```

### Confidence Scoring System

Each listener implements a `taste()` method that returns a confidence score based on:
- Protocol-specific signatures in the traffic data
- Original destination port numbers
- Protocol-specific headers and patterns

| Confidence Range | Meaning |
|------------------|---------|
| 0 | No match - listener cannot handle this traffic |
| 1-50 | Low confidence - some indicators present |
| 51-90 | Medium confidence - multiple indicators match |
| 91-100 | High confidence - strong protocol match |

Sources: [fakenet/listeners/ProxyListener.py:164-183]()

## SSL/TLS Handling

The ProxyListener provides transparent SSL/TLS support through integrated detection and wrapping capabilities:

### SSL Detection Process

```mermaid
graph TB
    A["Raw Packet Data"] --> B["ssl_detector.looks_like_ssl()"]
    B --> C{SSL Detected?}
    C -->|Yes| D["SSLWrapper.wrap_socket()"]
    C -->|No| E["Process as plaintext"]
    D --> F["ssl_remote_sock.recv()"]
    F --> G["Decrypted data for protocol detection"]
    E --> G
    G --> H["Continue with listener selection"]
```

### SSL Configuration Options

The SSL handling system supports several configuration parameters:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `cert_dir` | Directory for SSL certificates | `configs/temp_certs` |
| `static_ca` | Use static CA certificate | `No` |
| `ca_cert` | Custom CA certificate path | None |
| `ca_key` | Custom CA private key path | None |

Sources: [fakenet/listeners/ProxyListener.py:56-63](), [fakenet/listeners/ProxyListener.py:208-222]()

## Configuration and Initialization

The ProxyListener accepts configuration through a dictionary-based system that supports both TCP and UDP protocols:

### Initialization Parameters

```python
config = {
    'protocol': 'TCP',           # or 'UDP'
    'ipaddr': '127.0.0.1',      # Binding IP address
    'port': '38926',            # Listening port
    'cert_dir': 'configs/temp_certs',
    'networkmode': None,
    'static_ca': 'No',
    'ca_cert': None,
    'ca_key': None
}
```

### Server Lifecycle Management

The ProxyListener implements standard start/stop lifecycle methods:

```mermaid
stateDiagram-v2
    [*] --> Initialized: ProxyListener.__init__()
    Initialized --> TCP_Started: start() with protocol='TCP'
    Initialized --> UDP_Started: start() with protocol='UDP'
    TCP_Started --> Running: ThreadedTCPServer.serve_forever()
    UDP_Started --> Running: ThreadedUDPServer.serve_forever()
    Running --> Stopped: stop()
    Stopped --> [*]: server.shutdown() and server.server_close()
```

Sources: [fakenet/listeners/ProxyListener.py:25-46](), [fakenet/listeners/ProxyListener.py:48-98](), [fakenet/listeners/ProxyListener.py:99-104]()

## Integration with FakeNet-NG Components

The ProxyListener serves as a critical integration point that connects multiple FakeNet-NG subsystems:

### Dependency Injection

The ProxyListener receives references to other system components through dedicated methods:

| Method | Purpose | Component Type |
|--------|---------|----------------|
| `acceptListeners()` | Receives list of available listeners | List of protocol listeners |
| `acceptDiverter()` | Receives diverter reference | Platform-specific diverter |
| `acceptDiverterListenerCallbacks()` | Receives callback interface | Communication bridge |

Sources: [fakenet/listeners/ProxyListener.py:105-112]()

---

# Page: HTTP Listener

# HTTP Listener

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/configs/debug.ini](fakenet/configs/debug.ini)
- [fakenet/listeners/HTTPListener.py](fakenet/listeners/HTTPListener.py)
- [fakenet/listeners/__init__.py](fakenet/listeners/__init__.py)

</details>



## Purpose and Scope

The HTTP Listener provides web server emulation capabilities for FakeNet-NG, enabling the interception and analysis of HTTP and HTTPS traffic. It serves as a fake web server that can respond to various HTTP requests, log network behavior information (NBI), and provide customizable responses based on configuration. For information about general listener architecture and the proxy routing system, see [Listeners System](#5) and [Proxy Listener](#5.1).

## Architecture Overview

The HTTP Listener is built on Python's `http.server` module with threading support and SSL/TLS capabilities. It consists of several key components that work together to emulate a web server and capture network behavior.

### HTTP Listener Component Architecture
```mermaid
graph TB
    HTTPListener["HTTPListener"]
    ThreadedHTTPServer["ThreadedHTTPServer"]
    ThreadedHTTPRequestHandler["ThreadedHTTPRequestHandler"]
    CustomResponse["CustomResponse"]
    SSLWrapper["SSLWrapper"]
    
    HTTPListener --> ThreadedHTTPServer
    HTTPListener --> CustomResponse
    HTTPListener --> SSLWrapper
    ThreadedHTTPServer --> ThreadedHTTPRequestHandler
    ThreadedHTTPRequestHandler --> CustomResponse
    
    subgraph "Request Processing"
        do_GET["do_GET"]
        do_POST["do_POST"]
        do_HEAD["do_HEAD"]
        doCustomResponse["doCustomResponse"]
        get_response["get_response"]
        collect_nbi["collect_nbi"]
    end
    
    ThreadedHTTPRequestHandler --> do_GET
    ThreadedHTTPRequestHandler --> do_POST
    ThreadedHTTPRequestHandler --> do_HEAD
    do_GET --> doCustomResponse
    do_POST --> doCustomResponse
    do_HEAD --> doCustomResponse
    doCustomResponse --> get_response
    do_GET --> collect_nbi
    do_POST --> collect_nbi
    do_HEAD --> collect_nbi
```

Sources: [fakenet/listeners/HTTPListener.py:152-267]()

## Core Components

### HTTPListener Class

The `HTTPListener` class serves as the main controller for HTTP service emulation. It implements the standard listener interface including `taste()` method for protocol detection and lifecycle management methods.

| Method | Purpose |
|--------|---------|
| `taste(data, dport)` | Protocol detection based on HTTP methods and port |
| `start()` | Initialize and start the HTTP server |
| `stop()` | Shutdown the HTTP server |
| `acceptDiverterListenerCallbacks()` | Register callbacks for NBI reporting |

The class initializes with configuration parameters including port, SSL settings, webroot directory, and custom response configurations.

Sources: [fakenet/listeners/HTTPListener.py:152-266]()

### ThreadedHTTPServer Class

`ThreadedHTTPServer` extends Python's `http.server.HTTPServer` to provide multi-threaded request handling and custom error handling. It maintains references to the logger, configuration, webroot path, and custom responses.

Sources: [fakenet/listeners/HTTPListener.py:268-272]()

### ThreadedHTTPRequestHandler Class

`ThreadedHTTPRequestHandler` handles individual HTTP requests and implements the core request processing logic:

#### Request Processing Flow
```mermaid
flowchart TD
    Request["HTTP Request"]
    LogRequest["Log Request Headers"]
    CollectNBI["collect_nbi()"]
    CheckCustom["doCustomResponse()"]
    CustomMatch{"Custom Response Match?"}
    ExecuteCustom["Execute Custom Response"]
    GetResponse["get_response()"]
    SendResponse["Send Standard Response"]
    
    Request --> LogRequest
    LogRequest --> CollectNBI
    CollectNBI --> CheckCustom
    CheckCustom --> CustomMatch
    CustomMatch -->|Yes| ExecuteCustom
    CustomMatch -->|No| GetResponse
    GetResponse --> SendResponse
```

Sources: [fakenet/listeners/HTTPListener.py:274-443]()

## Protocol Detection

The `taste()` method implements protocol detection by examining incoming data for HTTP request methods and considering the destination port:

```python
def taste(self, data, dport):
    request_methods = [b'GET', b'HEAD', b'POST', b'PUT', b'DELETE', b'TRACE',
        b'OPTIONS', b'CONNECT', b'PATCH']
    
    confidence = 1 if dport in [80, 443] else 0
    
    for method in request_methods:
        if data.lstrip().startswith(method):
            confidence += 2
            continue
    
    return confidence
```

The detection algorithm assigns confidence scores based on:
- Port matching (80, 443): +1 confidence
- HTTP method detection: +2 confidence per method

Sources: [fakenet/listeners/HTTPListener.py:154-166]()

## Request Handling

### Supported HTTP Methods

The HTTP Listener supports three primary HTTP methods:

| Method | Handler | Description |
|--------|---------|-------------|
| GET | `do_GET()` | Retrieve resources, serves files or custom responses |
| POST | `do_POST()` | Handle form submissions, logs POST data |
| HEAD | `do_HEAD()` | Return headers only, no response body |

### Request Processing Pipeline

Each request follows a standardized processing pipeline:

1. **Logging**: Request line and headers are logged with indentation
2. **NBI Collection**: Network behavior information is extracted and reported
3. **Custom Response Check**: Configuration-based custom responses are evaluated
4. **Standard Response**: Default file serving or HTML response generation

Sources: [fakenet/listeners/HTTPListener.py:299-379]()

### POST Data Handling

POST requests receive special handling including:
- Content-length based body reading
- Optional POST data dumping to files (configurable via `dumphttpposts`)
- Body data inclusion in NBI collection

Sources: [fakenet/listeners/HTTPListener.py:336-379]()

## SSL/TLS Support

The HTTP Listener supports HTTPS through the `SSLWrapper` class integration:

```python
if self.config.get('usessl') == 'Yes':
    config = {
        'cert_dir': self.config.get('cert_dir', 'configs/temp_certs'),
        'networkmode': self.config.get('networkmode', None),
        'static_ca': self.config.get('static_ca', 'No'),
        'ca_cert': self.config.get('ca_cert'),
        'ca_key': self.config.get('ca_key')
    }
    self.sslwrapper = SSLWrapper(config)
    self.server.socket = self.server.sslwrapper.wrap_socket(self.server.socket)
```

SSL configuration parameters:
- `cert_dir`: Directory for SSL certificates
- `static_ca`: Use static CA certificates
- `ca_cert`/`ca_key`: Custom CA certificate and key paths

Sources: [fakenet/listeners/HTTPListener.py:213-225]()

## Custom Response System

### CustomResponse Class

The `CustomResponse` class enables configuration-driven response customization based on request patterns:

#### Custom Response Matching Logic
```mermaid
flowchart TD
    Request["HTTP Request"]
    ExtractHostURI["Extract Host & URI"]
    CheckCR["Check Custom Responses"]
    
    subgraph "CustomResponse.checkMatch()"
        HostMatch["Host Match Check"]
        URIMatch["URI Match Check"]
        CombineLogic["Combine with AND/OR Logic"]
    end
    
    ExecuteResponse["Execute Custom Response"]
    StandardResponse["Standard Response"]
    
    Request --> ExtractHostURI
    ExtractHostURI --> CheckCR
    CheckCR --> HostMatch
    CheckCR --> URIMatch
    HostMatch --> CombineLogic
    URIMatch --> CombineLogic
    CombineLogic -->|Match| ExecuteResponse
    CombineLogic -->|No Match| StandardResponse
```

### Response Types

Custom responses support three response types:

| Type | Configuration Key | Description |
|------|-------------------|-------------|
| Raw File | `httprawfile` | Serve raw file content with `<RAW-DATE>` substitution |
| Static String | `httpstaticstring` | Return configured string with proper headers |
| Dynamic Handler | `httpdynamic` | Execute Python module with `HandleHttp` function |

### Matching Criteria

Custom responses can match requests based on:
- **HTTP Hosts** (`httphosts`): Comma-separated list of host headers
- **HTTP URIs** (`httpuris`): Comma-separated list of URI patterns

The matching logic supports:
- Conjunctive evaluation (AND) when both hosts and URIs are specified
- Disjunctive evaluation (OR) when only one criterion is specified
- Case-insensitive host matching
- URI suffix matching

Sources: [fakenet/listeners/HTTPListener.py:63-150]()

## File Serving

### MIME Type Handling

The HTTP Listener includes comprehensive MIME type support through Python's `mimetypes` module with custom extensions:

```python
extensions_map = mimetypes.types_map.copy()
extensions_map.update({
    '': 'text/html', # Default
})
```

### Default File Mapping

When requested files don't exist, the system falls back to predefined default files based on MIME type:

| MIME Type | Default File |
|-----------|--------------|
| `text/html` | `FakeNet.html` |
| `image/png` | `FakeNet.png` |
| `image/ico` | `FakeNet.ico` |
| `image/jpeg` | `FakeNet.jpg` |
| `application/octet-stream` | `FakeNetMini.exe` |
| `application/pdf` | `FakeNet.pdf` |

### File Resolution Process

1. **Path Normalization**: Requested path is normalized and joined with webroot
2. **Security Check**: `ListenerBase.safe_join()` prevents directory traversal
3. **Existence Check**: Verify requested file exists
4. **Fallback**: Use MIME-type specific default file if original doesn't exist
5. **Error Handling**: Return default HTML response if all else fails

Sources: [fakenet/listeners/HTTPListener.py:26-36](), [fakenet/listeners/HTTPListener.py:399-439]()

## Network Behavior Information (NBI) Collection

### NBI Data Structure

The `collect_nbi()` method extracts structured information from HTTP requests:

```python
def collect_nbi(self, requestline, headers, post_data=None):
    nbi = {}
    method, uri, version = requestline.split(" ")
    nbi["Method"] = method
    nbi["URI"] = uri
    nbi["Version"] = version
    
    for line in str(headers).rstrip().split("\n"):
        key, _, value = line.partition(":")
        nbi[key] = value.lstrip()
    
    if post_data:
        nbi["Request Body"] = post_data
```

### NBI Reporting

Collected NBI data is reported to the diverter through callback mechanisms:

```python
self.server.diverterListenerCallbacks.logNbi(self.client_address[1],
        nbi, 'TCP', 'HTTP', self.server.config.get('usessl'))
```

The report includes:
- Client port information
- NBI dictionary with request details
- Protocol information (TCP/HTTP)
- SSL/TLS indication

Sources: [fakenet/listeners/HTTPListener.py:381-397]()

## Configuration

### Core Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `port` | 80 | TCP port for HTTP service |
| `usessl` | No | Enable HTTPS support |
| `webroot` | defaultFiles | Directory containing web files |
| `timeout` | 10 | Socket timeout in seconds |
| `version` | FakeNet/1.3 | Server version string |
| `dumphttpposts` | No | Enable POST data dumping |
| `custom` | None | Path to custom response configuration |

### Custom Response Configuration

Custom responses are defined in separate INI files with sections containing:
- `ListenerType` or `InstanceName`: Target listener specification
- `HttpHosts`/`HttpURIs`: Request matching criteria  
- Response type: `HttpRawFile`, `HttpStaticString`, or `HttpDynamic`
- Optional `ContentType` for static strings

Sources: [fakenet/listeners/HTTPListener.py:175-252]()

---

# Page: Network Protocol Listeners

# Network Protocol Listeners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/listeners/DNSListener.py](fakenet/listeners/DNSListener.py)
- [fakenet/listeners/FTPListener.py](fakenet/listeners/FTPListener.py)
- [fakenet/listeners/SMTPListener.py](fakenet/listeners/SMTPListener.py)

</details>



This document covers the core network protocol service emulators in FakeNet-NG, specifically the DNS, FTP, and SMTP listeners. These listeners provide realistic protocol implementations that capture and respond to network requests from analyzed applications.

For HTTP/HTTPS service emulation, see [HTTP Listener](#5.2). For communication protocols like IRC and TFTP, see [Communication Protocol Listeners](#5.4). For the intelligent traffic routing system, see [Proxy Listener](#5.1).

## Overview

Network protocol listeners are specialized service emulators that implement common network protocols to provide realistic responses to applications under analysis. Each listener implements protocol-specific logic while sharing common architectural patterns for integration with the FakeNet-NG system.

### Listener Architecture

```mermaid
graph TB
    subgraph "Network Protocol Listeners"
        DNS["DNSListener<br/>Port 53<br/>UDP/TCP"]
        FTP["FTPListener<br/>Port 21<br/>TCP"]
        SMTP["SMTPListener<br/>Port 25<br/>TCP"]
    end
    
    subgraph "Common Components"
        TasteMethod["taste() Method<br/>Protocol Detection"]
        NBICollection["NBI Collection<br/>Network Behavior Indicators"]
        SSLSupport["SSL/TLS Support<br/>Encrypted Connections"]
        Threading["Threading Support<br/>Concurrent Connections"]
    end
    
    subgraph "Protocol Libraries"
        DNSLib["dnslib<br/>DNS Protocol Parsing"]
        PyFTPDLib["pyftpdlib<br/>FTP Server Framework"]
        SocketServer["socketserver<br/>Basic TCP/UDP Servers"]
    end
    
    DNS --> TasteMethod
    FTP --> TasteMethod
    SMTP --> TasteMethod
    
    DNS --> NBICollection
    FTP --> NBICollection
    SMTP --> NBICollection
    
    DNS --> SSLSupport
    FTP --> SSLSupport
    SMTP --> SSLSupport
    
    DNS --> Threading
    FTP --> Threading
    SMTP --> Threading
    
    DNS --> DNSLib
    FTP --> PyFTPDLib
    SMTP --> SocketServer
```

**Sources:** [fakenet/listeners/DNSListener.py:18-83](), [fakenet/listeners/FTPListener.py:245-362](), [fakenet/listeners/SMTPListener.py:16-96]()

## DNS Listener

The `DNSListener` class provides DNS service emulation supporting both UDP and TCP protocols with configurable responses for A, MX, and TXT record types.

### DNS Implementation Details

```mermaid
graph TB
    subgraph "DNS Listener Components"
        DNSListener["DNSListener<br/>Main Controller"]
        UDPServer["ThreadedUDPServer<br/>UDP DNS Queries"]
        TCPServer["ThreadedTCPServer<br/>TCP DNS Queries"]
        DNSHandler["DNSHandler<br/>Common Logic"]
        UDPHandler["UDPHandler<br/>UDP-specific Handling"]
        TCPHandler["TCPHandler<br/>TCP-specific Handling"]
    end
    
    subgraph "DNS Processing"
        ParseData["DNSRecord.parse()<br/>Query Parsing"]
        QueryTypes["A/MX/TXT Records<br/>Response Generation"]
        ResponseConfig["Configuration<br/>responsea, responsemx, responsetxt"]
        NXDomains["NXDOMAIN Support<br/>Configurable Failures"]
    end
    
    DNSListener -->|UDP| UDPServer
    DNSListener -->|TCP| TCPServer
    UDPServer --> UDPHandler
    TCPServer --> TCPHandler
    UDPHandler --> DNSHandler
    TCPHandler --> DNSHandler
    
    DNSHandler --> ParseData
    DNSHandler --> QueryTypes
    DNSHandler --> ResponseConfig
    DNSHandler --> NXDomains
```

**Sources:** [fakenet/listeners/DNSListener.py:18-83](), [fakenet/listeners/DNSListener.py:85-227](), [fakenet/listeners/DNSListener.py:229-292]()

### DNS Protocol Detection

The DNS listener implements protocol detection in the `taste()` method by attempting to parse incoming data as DNS queries:

| Feature | Implementation |
|---------|---------------|
| Port Detection | Returns confidence 1 for port 53 |
| Protocol Parsing | Uses `DNSRecord.parse()` to validate DNS structure |
| Confidence Scoring | Returns confidence + 2 for valid DNS queries |

**Sources:** [fakenet/listeners/DNSListener.py:20-29]()

### DNS Response Generation

The DNS listener supports multiple response modes for A records:

| Response Mode | Description |
|---------------|-------------|
| Static IP | Returns configured IP address |
| `GetHostByName` | Returns `socket.gethostbyname(socket.gethostname())` |
| `GetFirstNonLoopback` | Returns first non-127.x.x.x interface IP |

**Sources:** [fakenet/listeners/DNSListener.py:147-204]()

## FTP Listener

The `FTPListener` class provides comprehensive FTP service emulation using the `pyftpdlib` framework with custom handlers for authentication and file operations.

### FTP Architecture

```mermaid
graph TB
    subgraph "FTP Listener Components"
        FTPListener["FTPListener<br/>Main Controller"]
        ThreadedFTPServer["ThreadedFTPServer<br/>pyftpdlib Server"]
        FakeFTPHandler["FakeFTPHandler<br/>Standard FTP"]
        TLS_FakeFTPHandler["TLS_FakeFTPHandler<br/>FTPS Support"]
        FakeFS["FakeFS<br/>Custom Filesystem"]
        DummyAuthorizer["DummyAuthorizer<br/>Dynamic Authentication"]
    end
    
    subgraph "FTP Features"
        BannerEmulation["Banner Emulation<br/>Multiple Server Types"]
        FileMapping["File Extension Mapping<br/>EXT_FILE_RESPONSE"]
        PassivePorts["Passive Port Range<br/>pasvports Configuration"]
        SSLSupport["SSL/TLS Support<br/>Certificate Management"]
    end
    
    FTPListener --> ThreadedFTPServer
    ThreadedFTPServer -->|Standard| FakeFTPHandler
    ThreadedFTPServer -->|SSL| TLS_FakeFTPHandler
    FakeFTPHandler --> FakeFS
    TLS_FakeFTPHandler --> FakeFS
    ThreadedFTPServer --> DummyAuthorizer
    
    FTPListener --> BannerEmulation
    FTPListener --> FileMapping
    FTPListener --> PassivePorts
    FTPListener --> SSLSupport
```

**Sources:** [fakenet/listeners/FTPListener.py:245-362](), [fakenet/listeners/FTPListener.py:153-181](), [fakenet/listeners/FTPListener.py:183-243]()

### FTP Protocol Detection

The FTP listener detects FTP commands by matching against RFC 5797 command sets:

```mermaid
graph LR
    IncomingData["Incoming Data"] --> CommandCheck["Command Matching"]
    CommandCheck --> BaseFTP["Base FTP Commands<br/>USER, PASS, LIST, etc."]
    CommandCheck --> OptFTP["Optional FTP Commands<br/>CWD, MKD, PWD, etc."]
    BaseFTP --> Confidence["Confidence Scoring"]
    OptFTP --> Confidence
    PortCheck["Port 21 Check"] --> Confidence
```

**Sources:** [fakenet/listeners/FTPListener.py:247-267]()

### FTP File System Emulation

The `FakeFS` class extends `AbstractedFS` to provide virtual file operations:

| Operation | Method | NBI Collection |
|-----------|--------|----------------|
| File Retrieval | `open()` | RETR command with filename |
| Directory Change | `chdir()` | CWD command with path |
| File Deletion | `remove()` | DELETE command with filename |
| Directory Removal | `rmdir()` | RMD command with directory |

**Sources:** [fakenet/listeners/FTPListener.py:183-243]()

### FTP Banner Emulation

The FTP listener includes extensive banner emulation for various FTP server implementations including Microsoft IIS, vsftpd, wu-ftpd, and WS_FTP variants.

**Sources:** [fakenet/listeners/FTPListener.py:38-151]()

## SMTP Listener

The `SMTPListener` class provides basic SMTP service emulation using Python's `socketserver` framework with custom command handling.

### SMTP Implementation

```mermaid
graph TB
    subgraph "SMTP Listener Components"
        SMTPListener["SMTPListener<br/>Main Controller"]
        ThreadedTCPServer["ThreadedTCPServer<br/>socketserver.ThreadingMixIn"]
        ThreadedTCPRequestHandler["ThreadedTCPRequestHandler<br/>Command Processing"]
    end
    
    subgraph "SMTP Protocol Handling"
        CommandParsing["Command Parsing<br/>4-byte Command + Args"]
        ResponseGeneration["Response Generation<br/>Standard SMTP Codes"]
        DataCollection["Mail Data Collection<br/>Multi-line Data Handling"]
        NBIExtraction["NBI Extraction<br/>Commands and Mail Data"]
    end
    
    SMTPListener --> ThreadedTCPServer
    ThreadedTCPServer --> ThreadedTCPRequestHandler
    ThreadedTCPRequestHandler --> CommandParsing
    ThreadedTCPRequestHandler --> ResponseGeneration
    ThreadedTCPRequestHandler --> DataCollection
    ThreadedTCPRequestHandler --> NBIExtraction
```

**Sources:** [fakenet/listeners/SMTPListener.py:16-96](), [fakenet/listeners/SMTPListener.py:98-184]()

### SMTP Command Handling

The SMTP listener handles standard SMTP commands with appropriate responses:

| Command | Response | Action |
|---------|----------|--------|
| HELO/EHLO | `250 evil.com` | Greeting acknowledgment |
| MAIL/RCPT/NOOP/RSET | `250 OK` | Standard acceptance |
| QUIT | `221 evil.com bye` | Connection termination |
| DATA | `354 start mail input...` | Mail data collection |

**Sources:** [fakenet/listeners/SMTPListener.py:119-168]()

## Protocol Detection System

All network protocol listeners implement the `taste()` method for protocol detection used by the Proxy Listener routing system.

### Protocol Detection Flow

```mermaid
flowchart TD
    IncomingData["Incoming Network Data"] --> ProxyListener["ProxyListener<br/>Protocol Detection"]
    ProxyListener --> TasteMethod["listener.taste(data, dport)"]
    
    TasteMethod --> DNSTaste["DNSListener.taste()<br/>Parse DNS Query"]
    TasteMethod --> FTPTaste["FTPListener.taste()<br/>Match FTP Commands"]
    TasteMethod --> SMTPTaste["SMTPListener.taste()<br/>Match SMTP Commands"]
    
    DNSTaste --> ConfidenceScore["Confidence Scoring"]
    FTPTaste --> ConfidenceScore
    SMTPTaste --> ConfidenceScore
    
    ConfidenceScore --> BestMatch["Select Best Match"]
    BestMatch --> RouteToListener["Route to Selected Listener"]
```

**Sources:** [fakenet/listeners/DNSListener.py:20-29](), [fakenet/listeners/FTPListener.py:247-267](), [fakenet/listeners/SMTPListener.py:18-36]()

## Configuration Options

Each network protocol listener supports specific configuration parameters:

### DNS Listener Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `protocol` | UDP | Transport protocol (UDP/TCP) |
| `port` | 53 | Listening port |
| `responsea` | dynamic | A record response IP |
| `responsemx` | mail.evil.com | MX record response |
| `responsetxt` | FAKENET | TXT record response |
| `nxdomains` | 0 | Number of NXDOMAIN responses |

### FTP Listener Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `port` | 21 | Listening port |
| `ftproot` | defaultFiles | Root directory path |
| `usessl` | No | Enable FTPS support |
| `pasvports` | 60000-60010 | Passive mode port range |

### SMTP Listener Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `port` | 25 | Listening port |
| `usessl` | No | Enable SMTPS support |
| `banner` | 220 FakeNet SMTP Service Ready | Welcome banner |
| `timeout` | 5 | Connection timeout seconds |

**Sources:** [fakenet/listeners/DNSListener.py:31-83](), [fakenet/listeners/FTPListener.py:269-362](), [fakenet/listeners/SMTPListener.py:38-96]()

## Network Behavior Indicator Collection

All network protocol listeners collect NBIs (Network Behavior Indicators) for analysis and reporting.

### NBI Collection Pattern

```mermaid
sequenceDiagram
    participant Client
    participant Listener
    participant DiverterCallbacks
    participant NBISystem
    
    Client->>Listener: Protocol Request
    Listener->>Listener: Process Request
    Listener->>DiverterCallbacks: logNbi(sport, nbi, proto, service, ssl)
    DiverterCallbacks->>NBISystem: Store NBI Data
    Listener->>Client: Protocol Response
```

**Sources:** [fakenet/listeners/DNSListener.py:322-324](), [fakenet/listeners/FTPListener.py:364-367](), [fakenet/listeners/SMTPListener.py:179-183]()

---

# Page: Communication Protocol Listeners

# Communication Protocol Listeners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/listeners/IRCListener.py](fakenet/listeners/IRCListener.py)
- [fakenet/listeners/RawListener.py](fakenet/listeners/RawListener.py)
- [fakenet/listeners/TFTPListener.py](fakenet/listeners/TFTPListener.py)

</details>



## Purpose and Scope

This document covers the communication and file transfer protocol listeners in FakeNet-NG, specifically the IRC (Internet Relay Chat), TFTP (Trivial File Transfer Protocol), and Raw protocol listeners. These listeners emulate various communication services to capture and analyze network traffic from malware and applications attempting to use these protocols.

For information about web protocols (HTTP/HTTPS), see [HTTP Listener](#5.2). For network infrastructure protocols like DNS, FTP, and SMTP, see [Network Protocol Listeners](#5.3). For the intelligent traffic routing system, see [Proxy Listener](#5.1).

## Architecture Overview

Communication protocol listeners operate within FakeNet-NG's service emulation layer, working alongside the proxy routing system to provide realistic protocol responses.

### Listener Integration Architecture

```mermaid
graph TB
    subgraph "Traffic Interception"
        Diverter["Diverter Layer<br/>Traffic Capture & Redirection"]
    end
    
    subgraph "Protocol Routing"
        ProxyTCP["ProxyTCPListener<br/>taste() Protocol Detection"]
        ProxyUDP["ProxyUDPListener<br/>taste() Protocol Detection"]
    end
    
    subgraph "Communication Listeners"
        IRC["IRCListener<br/>Port 6667<br/>TCP"]
        TFTP["TFTPListener<br/>Port 69<br/>UDP"]
        Raw["RawListener<br/>Configurable Ports<br/>TCP/UDP"]
    end
    
    subgraph "Protocol Handlers"
        IRCHandler["ThreadedTCPRequestHandler<br/>IRC Commands & Channels"]
        TFTPHandler["ThreadedUDPRequestHandler<br/>File Transfer Operations"]
        RawHandler["ThreadedTCP/UDPRequestHandler<br/>Custom Response System"]
    end
    
    subgraph "Response Generation"
        IRCResponses["IRC Server Simulation<br/>NICK, JOIN, PRIVMSG"]
        TFTPResponses["TFTP File Operations<br/>RRQ, WRQ, DATA, ACK"]
        CustomResponses["Custom Response Engine<br/>Static/Dynamic/File-based"]
    end
    
    Diverter --> ProxyTCP
    Diverter --> ProxyUDP
    
    ProxyTCP --> IRC
    ProxyUDP --> TFTP
    ProxyTCP --> Raw
    ProxyUDP --> Raw
    
    IRC --> IRCHandler
    TFTP --> TFTPHandler
    Raw --> RawHandler
    
    IRCHandler --> IRCResponses
    TFTPHandler --> TFTPResponses
    RawHandler --> CustomResponses
```

Sources: [fakenet/listeners/IRCListener.py:1-350](), [fakenet/listeners/TFTPListener.py:1-340](), [fakenet/listeners/RawListener.py:1-389]()

### Protocol Detection Flow

```mermaid
flowchart TD
    IncomingTraffic["Incoming Network Traffic"]
    
    IncomingTraffic --> PortCheck{"Direct Port Binding?"}
    PortCheck -->|"Port 6667"| IRC["IRCListener"]
    PortCheck -->|"Port 69"| TFTP["TFTPListener"]
    PortCheck -->|"Custom Port"| Raw["RawListener"]
    PortCheck -->|"Unbound Port"| ProxyDetection["ProxyListener taste() Methods"]
    
    ProxyDetection --> IRCTaste["IRCListener.taste()<br/>IRC Command Detection"]
    ProxyDetection --> TFTPTaste["TFTPListener.taste()<br/>TFTP Opcode Detection"]  
    ProxyDetection --> RawTaste["RawListener.taste()<br/>Generic Match"]
    
    IRCTaste --> IRCConfidence{"Confidence Score"}
    TFTPTaste --> TFTPConfidence{"Confidence Score"}
    RawTaste --> RawConfidence{"Confidence Score"}
    
    IRCConfidence -->|"Highest Score"| IRC
    TFTPConfidence -->|"Highest Score"| TFTP
    RawConfidence -->|"Fallback"| Raw
```

Sources: [fakenet/listeners/IRCListener.py:36-68](), [fakenet/listeners/TFTPListener.py:39-69](), [fakenet/listeners/RawListener.py:102-103]()

## IRC Listener

The `IRCListener` class emulates an IRC server to capture IRC-based malware communications, commonly used for botnet command and control.

### IRC Protocol Implementation

The IRC listener supports a comprehensive set of IRC commands and provides realistic server responses:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Server Class** | `IRCListener` | Main listener orchestration |
| **Request Handler** | `ThreadedTCPRequestHandler` | Per-connection IRC command processing |
| **Protocol Support** | TCP Port 6667 | Standard IRC communication |
| **Command Parser** | Dynamic method dispatch | `irc_COMMAND` method routing |

### IRC Command Support

The listener implements handlers for standard IRC commands:

```mermaid
graph LR
    subgraph "Connection Establishment"
        NICK["irc_NICK()<br/>Set Nickname"]
        USER["irc_USER()<br/>Set User Info"]
    end
    
    subgraph "Channel Operations"
        JOIN["irc_JOIN()<br/>Join Channels"]
        PART["irc_PART()<br/>Leave Channels"]
        PRIVMSG["irc_PRIVMSG()<br/>Send Messages"]
    end
    
    subgraph "Server Operations"
        PING["irc_PING()<br/>Keep-Alive"]
        NOTICE["irc_NOTICE()<br/>Server Notices"]
        DEFAULT["irc_DEFAULT()<br/>Unknown Commands"]
    end
    
    subgraph "Server Responses"
        Welcome["001 Welcome Message"]
        ChannelList["353 Channel User List"]
        MOTD["376 End of MOTD"]
        PONG["PONG Response"]
    end
    
    NICK --> Welcome
    JOIN --> ChannelList
    JOIN --> MOTD
    PING --> PONG
    PRIVMSG --> Welcome
```

Sources: [fakenet/listeners/IRCListener.py:173-306]()

### IRC Server Simulation

The IRC listener creates a realistic IRC environment with fake users and channels:

- **Fake Users**: `['botmaster', 'bot', 'admin', 'root', 'master']` [fakenet/listeners/IRCListener.py:240]()
- **Channel Simulation**: Automatic topic setting and user list generation [fakenet/listeners/IRCListener.py:237-242]()
- **Message Echoing**: Channels and private messages are echoed back to simulate activity [fakenet/listeners/IRCListener.py:264-269]()

## TFTP Listener

The `TFTPListener` class implements the Trivial File Transfer Protocol for capturing file transfer attempts, commonly used by malware for downloading payloads or exfiltrating data.

### TFTP Protocol Operations

The TFTP listener supports all standard TFTP operations:

| Opcode | Value | Operation | Handler Method |
|--------|-------|-----------|----------------|
| RRQ | `\x00\x01` | Read Request | `handle_rrq()` |
| WRQ | `\x00\x02` | Write Request | `handle_wrq()` |
| DATA | `\x00\x03` | Data Transfer | `handle_data()` |
| ACK | `\x00\x04` | Acknowledgment | Automatic response |
| ERROR | `\x00\x05` | Error Message | Logging only |

### TFTP File Serving Strategy

```mermaid
flowchart TD
    TFTPRequest["TFTP Read Request<br/>Filename Requested"]
    
    TFTPRequest --> FileCheck{"File Exists in<br/>tftproot Directory?"}
    
    FileCheck -->|"Yes"| ServeReal["Serve Actual File<br/>handle_rrq()"]
    FileCheck -->|"No"| ExtensionCheck["Extract File Extension"]
    
    ExtensionCheck --> DefaultMapping["Map to Default File<br/>EXT_FILE_RESPONSE"]
    DefaultMapping --> DefaultFiles["Serve Default File<br/>.exe → FakeNetMini.exe<br/>.html → FakeNet.html<br/>.pdf → FakeNet.pdf"]
    
    ServeReal --> DataTransfer["Send DATA Packets<br/>512-byte blocks"]
    DefaultFiles --> DataTransfer
    
    DataTransfer --> Complete["Transfer Complete"]
```

Sources: [fakenet/listeners/TFTPListener.py:245-279](), [fakenet/listeners/TFTPListener.py:17-26]()

### TFTP Protocol Detection

The TFTP listener uses sophisticated protocol detection in its `taste()` method:

- **Port-based Detection**: Primary confidence for port 69 [fakenet/listeners/TFTPListener.py:52]()
- **Opcode Recognition**: Validates TFTP opcodes in packet headers [fakenet/listeners/TFTPListener.py:55-67]()
- **Packet Size Validation**: Ensures packets match expected TFTP packet sizes [fakenet/listeners/TFTPListener.py:41-50]()

## Raw Listener

The `RawListener` class provides a flexible, configurable listener that can handle arbitrary TCP or UDP protocols with customizable response behaviors.

### Raw Listener Capabilities

The Raw Listener supports multiple response modes:

```mermaid
graph TB
    subgraph "Configuration Options"
        StaticString["tcpstaticstring<br/>udpstaticstring<br/>Direct Text Response"]
        StaticBase64["tcpstaticbase64<br/>udpstaticbase64<br/>Base64 Encoded Response"]
        StaticFile["tcprawfile<br/>udprawfile<br/>File-based Response"]
        Dynamic["tcpdynamic<br/>udpdynamic<br/>Python Module Response"]
    end
    
    subgraph "Response Processing"
        RawCustomResponse["RawCustomResponse Class<br/>Response Handler Selection"]
    end
    
    subgraph "Protocol Support"
        TCP["TCP Mode<br/>ThreadedTCPServer<br/>Echo or Custom Response"]
        UDP["UDP Mode<br/>ThreadedUDPServer<br/>Echo or Custom Response"]
    end
    
    StaticString --> RawCustomResponse
    StaticBase64 --> RawCustomResponse
    StaticFile --> RawCustomResponse
    Dynamic --> RawCustomResponse
    
    RawCustomResponse --> TCP
    RawCustomResponse --> UDP
```

Sources: [fakenet/listeners/RawListener.py:44-198]()

### Custom Response System

The Raw Listener's custom response system supports advanced scripting:

- **Static Responses**: Direct string or file content [fakenet/listeners/RawListener.py:68-82]()
- **Dynamic Handlers**: Python modules with `HandleTcp()` or `HandleUdp()` functions [fakenet/listeners/RawListener.py:84-91]()
- **SSL/TLS Support**: Optional SSL wrapping for encrypted connections [fakenet/listeners/RawListener.py:149-164]()
- **Hexdump Logging**: Automatic packet content logging with hex dump format [fakenet/listeners/RawListener.py:223-236]()

### Raw Listener Integration

The Raw Listener integrates with FakeNet-NG's configuration system through custom INI files:

```mermaid
flowchart LR
    MainConfig["Main FakeNet Config<br/>Raw Listener Section"]
    MainConfig --> CustomFile["custom = path/to/custom.conf"]
    
    CustomFile --> CustomConfig["Custom Configuration File<br/>Multiple Response Sections"]
    
    CustomConfig --> InstanceMatch["InstanceName Matching<br/>OR ListenerType Matching"]
    InstanceMatch --> ResponseSelection["RawCustomResponse<br/>Object Creation"]
    
    ResponseSelection --> ServerAttachment["Attach to ThreadedServer<br/>server.custom_response"]
```

Sources: [fakenet/listeners/RawListener.py:166-198]()

## Network Behavior Indicators (NBI) Collection

All communication protocol listeners collect Network Behavior Indicators for analysis:

| Listener | NBI Data Collected | Collection Method |
|----------|-------------------|-------------------|
| **IRC** | Commands, parameters, nicknames, channels, messages | `collect_nbi()` method |
| **TFTP** | Filenames, transfer direction, block numbers, error codes | `collect_nbi()` method |
| **Raw** | Hexdump data, protocol type, SSL status | `collect_nbi()` function |

Each listener reports NBIs to the diverter through the `diverterListenerCallbacks.logNbi()` interface, enabling comprehensive traffic analysis and reporting.

Sources: [fakenet/listeners/IRCListener.py:307-312](), [fakenet/listeners/TFTPListener.py:295-298](), [fakenet/listeners/RawListener.py:333-343]()

---

# Page: Listener Utilities

# Listener Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/diverters/debuglevels.py](fakenet/diverters/debuglevels.py)
- [fakenet/listeners/BannerFactory.py](fakenet/listeners/BannerFactory.py)
- [fakenet/listeners/RawListener.py](fakenet/listeners/RawListener.py)

</details>



This document covers the helper components and utility systems that support FakeNet-NG's listener infrastructure. These utilities provide common functionality for custom response handling, banner generation, network data analysis, and debug output control. For information about the core listener architecture and specific protocol implementations, see [Listeners System](#5).

## Overview

The listener utilities provide shared functionality that enables listeners to handle complex scenarios such as custom responses, dynamic banner generation, and detailed network analysis. These utilities are designed to be reusable across different listener implementations while maintaining consistent behavior and configuration patterns.

The utilities fall into several categories:
- **Custom Response System**: Dynamic response generation from files, strings, or Python modules
- **Banner Generation**: Dynamic banner creation with time-based and hostname substitutions  
- **Network Data Analysis**: Hex dump generation and Network Behavior Indicator (NBI) collection
- **Socket Enhancement**: Enhanced socket wrappers with automatic logging
- **File and Module Loading**: Dynamic Python module loading with path resolution
- **Debug Control**: Fine-grained debug output control system

Sources: [fakenet/listeners/RawListener.py:1-389](), [fakenet/listeners/BannerFactory.py:1-161](), [fakenet/diverters/debuglevels.py:1-45]()

## Custom Response System

The custom response system allows listeners to provide tailored responses based on configuration files, static content, or dynamically executed Python code. This system is primarily implemented through the `RawCustomResponse` class.

### Response Types

The system supports four types of custom responses:

| Response Type | Configuration Key | Description |
|---------------|-------------------|-------------|
| Static File | `tcprawfile`/`udprawfile` | Response content loaded from a file |
| Static String | `tcpstaticstring`/`udpstaticstring` | Response content as UTF-8 encoded string |
| Base64 Content | `tcpstaticbase64`/`udpstaticbase64` | Response content as base64-decoded binary |
| Dynamic Handler | `tcpdynamic`/`udpdynamic` | Response generated by Python module function |

### Custom Response Architecture

```mermaid
flowchart TD
    Config["Custom Response Config"] --> Parse["RawCustomResponse.__init__()"]
    Parse --> Validate["Response Type Validation"]
    
    Validate --> StaticFile["tcprawfile/udprawfile"]
    Validate --> StaticString["tcpstaticstring/udpstaticstring"] 
    Validate --> StaticBase64["tcpstaticbase64/udpstaticbase64"]
    Validate --> DynamicModule["tcpdynamic/udpdynamic"]
    
    StaticFile --> LoadFile["qualify_file_path() + file read"]
    StaticString --> EncodeUTF8["UTF-8 encoding"]
    StaticBase64 --> DecodeB64["base64.b64decode()"]
    DynamicModule --> LoadModule["load_source() + getattr()"]
    
    LoadFile --> StaticResponse["self.static"]
    EncodeUTF8 --> StaticResponse
    DecodeB64 --> StaticResponse
    LoadModule --> HandlerFunc["self.handler"]
    
    StaticResponse --> UDPResponse["respondUdp()"]
    HandlerFunc --> UDPResponse
    
    UDPResponse --> SendResponse["sock.sendto() or handler(sock, data, addr)"]
```

### Dynamic Handler Interface

Dynamic response handlers must implement protocol-specific functions:

```python
# For TCP responses
def HandleTcp(socket_object):
    # Custom TCP handling logic
    pass

# For UDP responses  
def HandleUdp(socket, data, client_address):
    # Custom UDP handling logic
    pass
```

Sources: [fakenet/listeners/RawListener.py:44-98](), [fakenet/listeners/RawListener.py:174-198]()

## Banner Generation System

The banner generation system provides dynamic banner creation with support for time-based substitutions, hostname randomization, and template processing. This system is implemented through the `Banner` and `BannerFactory` classes.

### Banner Class Architecture

```mermaid
classDiagram
    class BannerFactory {
        +genBanner(config, bannerdict, defaultbannerkey)
        +randomizeHostname()
    }
    
    class Banner {
        -banner: str
        -insertions: dict
        +__init__(banner, insertions)
        +__len__()
        +__repr__()
        +fmt()
        +failEarly()
    }
    
    BannerFactory --> Banner : creates
    Banner --> "datetime.datetime" : uses for strftime
    Banner --> "socket.gethostname" : uses for hostname
```

### Banner Configuration Options

The banner system supports several configuration escapes:

| Configuration | Description | Example |
|---------------|-------------|---------|
| `!generic` | Use default banner for the listener | `banner=!generic` |
| `!random` | Select random banner from available options | `banner=!random` |
| `!<key>` | Use specific banner by key | `banner=!iis-6` |
| Custom string | Use literal banner text | `banner=Welcome to server` |

### Servername Configuration

The servername field supports dynamic generation:

| Servername Value | Description | Example Result |
|------------------|-------------|----------------|
| `!random` | Generate random hostname (1-15 chars) | `abc123x` |
| `!gethostname` | Use actual system hostname | `workstation-01` |
| Literal string | Use provided hostname | `myserver` |

### Banner Template Processing

Banners support template substitutions and formatting:

```mermaid
flowchart LR
    Template["Banner Template"] --> FormatSub["String .format() substitution"]
    FormatSub --> StrfTime["datetime.strftime() processing"]
    StrfTime --> EscapeProc["Escape sequence processing"]
    EscapeProc --> FinalBanner["Final Banner String"]
    
    Insertions["Insertions Dict<br/>{servername, tz}"] --> FormatSub
    CurrentTime["datetime.now()"] --> StrfTime
    EscapeChars["\\n → newline<br/>\\t → tab"] --> EscapeProc
```

Sources: [fakenet/listeners/BannerFactory.py:8-99](), [fakenet/listeners/BannerFactory.py:101-160]()

## Network Data Analysis Utilities

The network data analysis utilities provide hex dump generation and Network Behavior Indicator (NBI) collection for traffic analysis and reporting.

### Hex Dump Generation

The `hexdump_table()` function generates formatted hex dump output:

```mermaid
flowchart TD
    InputData["Raw Binary Data"] --> ChunkData["Split into 16-byte chunks"]
    ChunkData --> HexFormat["Format bytes as hex pairs"]
    ChunkData --> ASCIIFormat["Convert to printable ASCII"]
    
    HexFormat --> HexLine["XX XX XX XX ... format"]
    ASCIIFormat --> ASCIILine["printable chars or dots"]
    
    HexLine --> CombineLine["Combine with offset and ASCII"]
    ASCIILine --> CombineLine
    Offset["4-digit hex offset"] --> CombineLine
    
    CombineLine --> OutputLine["XXXX: HH HH HH HH ... ASCII"]
    OutputLine --> FinalOutput["List of formatted lines"]
```

Example hex dump output format:
```
0000: 48 45 4C 4F 0A                   HELLO.
```

### Network Behavior Indicator Collection

The `collect_nbi()` function aggregates network traffic data for analysis:

| NBI Field | Description | Source |
|-----------|-------------|--------|
| Data Hexdump | First 16 lines of hex dump | `hexdump_table()` output |
| Source Port | Client source port | Function parameter |
| Protocol | Transport protocol (TCP/UDP) | Configuration |
| SSL Status | Whether connection is encrypted | Configuration |
| Application Protocol | Detected application protocol | Listener detection |

Sources: [fakenet/listeners/RawListener.py:323-343]()

## Socket Enhancement Utilities

The `SocketWithHexdumpRecv` class provides enhanced socket functionality with automatic hex dump logging for received data.

### Socket Wrapper Architecture

```mermaid
flowchart TD
    OriginalSocket["Original Socket Object"] --> Wrapper["SocketWithHexdumpRecv"]
    Logger["Logger Instance"] --> Wrapper
    
    Wrapper --> GetAttr["__getattr__() delegation"]
    Wrapper --> RecvHook["recv() method hook"]
    
    GetAttr --> OriginalMethod["Delegate to original socket"]
    RecvHook --> OriginalRecv["s.recv(n, flags)"]
    
    OriginalRecv --> CheckData["if data exists"]
    CheckData --> HexDump["do_hexdump()"]
    HexDump --> LogOutput["logger.info() with hex lines"]
    CheckData --> ReturnData["return received data"]
```

### Usage Pattern

The socket wrapper is used in TCP request handlers to automatically log all received data:

```python
# Original socket is wrapped for automatic logging
self.request = SocketWithHexdumpRecv(self.request, self.server.logger)

# All subsequent recv() calls automatically generate hex dumps
data = self.request.recv(1024)  # Automatically logged as hex dump
```

Sources: [fakenet/listeners/RawListener.py:212-236]()

## File and Module Loading Utilities

The file and module loading utilities provide dynamic Python module loading and path resolution for custom response handlers.

### Path Resolution System

```mermaid
flowchart TD
    InputPath["Input File Path"] --> CheckExists["os.path.exists(path)"]
    FallbackDir["Fallback Directory"] --> CheckExists
    
    CheckExists --> PathExists{Path Exists?}
    PathExists -->|Yes| ReturnPath["Return original path"]
    PathExists -->|No| JoinPath["os.path.join(fallbackdir, filename)"]
    
    JoinPath --> CheckJoined["os.path.exists(joined_path)"]
    CheckJoined --> JoinedExists{Joined Path Exists?}
    
    JoinedExists -->|Yes| ReturnJoined["Return joined path"]
    JoinedExists -->|No| RaiseError["raise RuntimeError"]
```

### Dynamic Module Loading

The `load_source()` function enables runtime loading of Python modules:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `SourceFileLoader` | Load Python source from file | `importlib.machinery.SourceFileLoader` |
| `spec_from_file_location` | Create module spec | `importlib.util.spec_from_file_location` |
| `module_from_spec` | Create module object | `importlib.util.module_from_spec` |
| `exec_module` | Execute module code | `loader.exec_module` |

Sources: [fakenet/listeners/RawListener.py:23-41]()

## Debug Level Control System

The debug level system provides fine-grained control over debug output across FakeNet-NG components.

### Debug Level Constants

```mermaid
flowchart TD
    DebugLevels["Debug Level Constants"] --> NetworkLevels["Network Processing"]
    DebugLevels --> PacketLevels["Packet Handling"]
    DebugLevels --> SystemLevels["System Operations"]
    
    NetworkLevels --> DNFQUEUE["DNFQUEUE (1<<0)<br/>netfilterqueue"]
    NetworkLevels --> DNONLOC["DNONLOC (1<<6)<br/>nonlocal datagrams"]
    NetworkLevels --> DIPNAT["DIPNAT (1<<9)<br/>IP redirection"]
    
    PacketLevels --> DGENPKT["DGENPKT (1<<1)<br/>generic packet handling"]
    PacketLevels --> DGENPKTV["DGENPKTV (1<<2)<br/>verbose packet analysis"]
    PacketLevels --> DMANGLE["DMANGLE (1<<10)<br/>packet mangling"]
    
    SystemLevels --> DPROCFS["DPROCFS (1<<4)<br/>procfs operations"]
    SystemLevels --> DIPTBLS["DIPTBLS (1<<5)<br/>iptables operations"]
    SystemLevels --> DPCAP["DPCAP (1<<11)<br/>pcap write logic"]
```

### Debug Level Categories

| Category | Constants | Purpose |
|----------|-----------|---------|
| Network Processing | `DNFQUEUE`, `DNONLOC`, `DIPNAT` | Network queue and routing operations |
| Packet Analysis | `DGENPKT`, `DGENPKTV`, `DMANGLE` | Packet processing and modification |
| System Operations | `DPROCFS`, `DIPTBLS`, `DPCAP` | System-level operations and file I/O |
| Protocol Specific | `DFTP`, `DDPF`, `DDPFV` | Protocol-specific debug output |
| Component Control | `DCOMP`, `DFLAG`, `DEVERY` | Debug level masking and control |

### Debug Label Mapping

The system provides bidirectional mapping between debug constants and human-readable labels:

- `DLABELS`: Maps constants to string labels
- `DLABELS_INV`: Maps string labels back to constants

Sources: [fakenet/diverters/debuglevels.py:1-45]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fakenet/configs/debug.ini](fakenet/configs/debug.ini)
- [fakenet/configs/default.ini](fakenet/configs/default.ini)
- [fakenet/listeners/__init__.py](fakenet/listeners/__init__.py)

</details>



## Purpose and Scope

The Configuration System provides INI-based configuration management for FakeNet-NG, controlling all aspects of traffic diversion and service emulation. This system defines how the application intercepts network traffic, which listeners are enabled, and how each service responds to connections.

For information about how configuration is parsed and applied during startup, see [Core Application](#3). For details on how diverter-specific settings control traffic interception, see [Traffic Diverters](#4). For listener-specific configuration details, see [Listeners System](#5).

## Configuration File Structure

FakeNet-NG uses INI format configuration files with three main categories of sections:

```mermaid
graph TB
    ConfigFile["Configuration File<br/>(.ini format)"]
    
    subgraph "Application Settings"
        FakeNetSection["[FakeNet]<br/>DivertTraffic"]
    end
    
    subgraph "Traffic Control"
        DiverterSection["[Diverter]<br/>NetworkMode<br/>DebugLevel<br/>Traffic Redirection<br/>Filtering Rules"]
    end
    
    subgraph "Service Emulation"
        ProxyTCP["[ProxyTCPListener]"]
        ProxyUDP["[ProxyUDPListener]"]
        HTTP80["[HTTPListener80]"]
        HTTP443["[HTTPListener443]"]
        DNS["[DNS Server]"]
        FTP["[FTPListener21]"]
        SMTP["[SMTPListener]"]
        IRC["[IRCServer]"]
        TFTP["[TFTPListener]"]
        POP["[POPServer]"]
        Raw["[RawTCPListener]<br/>[RawUDPListener]"]
    end
    
    ConfigFile --> FakeNetSection
    ConfigFile --> DiverterSection
    ConfigFile --> ProxyTCP
    ConfigFile --> ProxyUDP
    ConfigFile --> HTTP80
    ConfigFile --> HTTP443
    ConfigFile --> DNS
    ConfigFile --> FTP
    ConfigFile --> SMTP
    ConfigFile --> IRC
    ConfigFile --> TFTP
    ConfigFile --> POP
    ConfigFile --> Raw
```

**Sources:** [fakenet/configs/default.ini:1-362](), [fakenet/configs/debug.ini:1-70]()

## Core Application Settings

The `[FakeNet]` section controls fundamental application behavior:

| Setting | Values | Purpose |
|---------|--------|---------|
| `DivertTraffic` | Yes/No | Master switch for traffic interception |

**Sources:** [fakenet/configs/default.ini:4-8]()

## Diverter Configuration

The `[Diverter]` section controls traffic interception behavior and is the most complex configuration section:

### Network Operation Modes

```mermaid
flowchart LR
    NetworkMode["NetworkMode Setting"]
    
    NetworkMode --> SingleHost["SingleHost<br/>Local traffic manipulation"]
    NetworkMode --> MultiHost["MultiHost<br/>Foreign host traffic"]
    NetworkMode --> Auto["Auto<br/>Platform-specific default"]
    
    SingleHost --> WinFunc["Windows: Functional"]
    SingleHost --> LinuxExp["Linux: Experimental"]
    
    MultiHost --> WinNA["Windows: Not Available"]
    MultiHost --> LinuxFunc["Linux: Functional"]
    
    Auto --> WinSingle["Windows → SingleHost"]
    Auto --> LinuxMulti["Linux → MultiHost"]
```

**Sources:** [fakenet/configs/default.ini:15-27]()

### Debug and Logging Control

The `DebugLevel` setting provides granular control over debug output:

| Debug Flag | Purpose |
|------------|---------|
| `GENPKT` | Generic packet information |
| `GENPKTV` | Verbose packet analysis with IP/TCP/UDP fields |
| `CB` | Diverter callback start/finish logging |
| `NONLOC` | Non-local packet verbose logging |
| `DPF` | Dynamic port forwarding decisions |
| `DPFV` | Dynamic port forwarding table activity |
| `IPNAT` | NAT decisions |
| `MANGLE` | Packet modification activity |
| `PCAP` | PCAP write operations |
| `IGN` | Packet forwarding cases |
| `FTP` | FTP-specific logic |
| `MISC` | Miscellaneous debugging |
| `NFQUEUE` | NetfilterQueue activity (Linux only) |
| `PROCFS` | Procfs operations (Linux only) |
| `IPTABLES` | iptables rule activity (Linux only) |

**Sources:** [fakenet/configs/default.ini:29-49]()

### Traffic Filtering and Redirection

```mermaid
graph TB
    RedirectAll["RedirectAllTraffic: Yes"]
    
    RedirectAll --> DefaultTCP["DefaultTCPListener:<br/>ProxyTCPListener"]
    RedirectAll --> DefaultUDP["DefaultUDPListener:<br/>ProxyUDPListener"]
    
    subgraph "Traffic Filtering"
        BlacklistTCP["BlackListPortsTCP:<br/>139"]
        BlacklistUDP["BlackListPortsUDP:<br/>67,68,137,138,443,1900,5355"]
        ProcessBlacklist["ProcessBlackList:<br/>Process exclusions"]
        ProcessWhitelist["ProcessWhiteList:<br/>Process inclusions"]
        HostBlacklist["HostBlackList:<br/>Host exclusions"]
    end
    
    DefaultTCP --> BlacklistTCP
    DefaultUDP --> BlacklistUDP
```

**Sources:** [fakenet/configs/default.ini:97-132]()

## Listener Configuration Framework

All listeners follow a common configuration pattern with both generic and listener-specific settings:

### Generic Listener Settings

| Setting | Purpose | Example Values |
|---------|---------|----------------|
| `Enabled` | Enable/disable listener | True/False |
| `Port` | Port or port range | 80, 21, 60000-60010 |
| `Protocol` | Network protocol | TCP/UDP |
| `Listener` | Listener class name | HTTPListener, DNSListener |
| `ProcessWhiteList` | Process filtering | chrome.exe, wget |
| `ProcessBlackList` | Process exclusion | java.exe |
| `HostWhiteList` | Host filtering | specific IP addresses |
| `HostBlackList` | Host exclusion | specific IP addresses |
| `ExecuteCmd` | Command execution on connection | Format string with {pid}, {procname}, etc. |
| `Hidden` | Hide from certain displays | True/False |

**Sources:** [fakenet/configs/default.ini:143-173]()

### Listener-Specific Settings

Different listeners support additional specialized settings:

| Listener Type | Specific Settings | Purpose |
|---------------|-------------------|---------|
| HTTP/Raw | `UseSSL`, `Timeout`, `Webroot` | SSL support, connection timeout, document root |
| HTTP | `DumpHTTPPosts`, `DumpHTTPPostsFilePrefix` | POST request capture |
| DNS | `ResponseA`, `ResponseMX`, `ResponseTXT`, `NXDomains` | DNS response control |
| FTP | `FTProot`, `PasvPorts`, `Banner`, `ServerName` | FTP server configuration |
| TFTP | `TFTPRoot`, `TFTPFilePrefix` | TFTP file handling |
| IRC | `Banner`, `ServerName`, `Timeout` | IRC server emulation |

**Sources:** [fakenet/configs/default.ini:175-209]()

## Proxy Listener Configuration

The Proxy Listeners serve as intelligent traffic routers and have special configuration requirements:

```mermaid
graph LR
    subgraph "ProxyTCPListener Configuration"
        ProxyTCPPort["Port: 38926"]
        ProxyTCPListeners["Listeners:<br/>HTTPListener,RawListener,<br/>FTPListener,DNSListener,<br/>POPListener,SMTPListener,<br/>TFTPListener,IRCListener"]
        ProxyTCPSSL["Static_CA: No<br/>CA_Cert: configs/fakenet_ca.crt<br/>CA_Key: configs/fakenet_ca.key"]
    end
    
    subgraph "ProxyUDPListener Configuration"
        ProxyUDPPort["Port: 38926"]
        ProxyUDPListeners["Listeners:<br/>RawListener,DNSListener,<br/>TFTPListener,FTPListener"]
    end
```

The `Listeners` setting defines which listeners the proxy can route traffic to based on protocol detection.

**Sources:** [fakenet/configs/default.ini:211-228]()

## Service Listener Examples

### HTTP Listener Configuration

```mermaid
graph TB
    subgraph "HTTP Port 80"
        HTTP80["[HTTPListener80]"]
        HTTP80Enabled["Enabled: True"]
        HTTP80Port["Port: 80"]
        HTTP80SSL["UseSSL: No"]
        HTTP80Root["Webroot: defaultFiles/"]
        HTTP80Posts["DumpHTTPPosts: Yes<br/>DumpHTTPPostsFilePrefix: http"]
    end
    
    subgraph "HTTP Port 443"
        HTTP443["[HTTPListener443]"]
        HTTP443Enabled["Enabled: True"]
        HTTP443Port["Port: 443"]
        HTTP443SSL["UseSSL: Yes"]
        HTTP443Root["Webroot: defaultFiles/"]
        HTTP443Posts["DumpHTTPPosts: Yes<br/>DumpHTTPPostsFilePrefix: http"]
    end
```

**Sources:** [fakenet/configs/default.ini:281-307]()

### DNS Listener Configuration

The DNS listener provides configurable responses for different record types:

| Setting | Purpose | Default Value |
|---------|---------|---------------|
| `ResponseA` | A record response IP | 192.0.2.123 |
| `ResponseMX` | MX record response | mail.evil2.com |
| `ResponseTXT` | TXT record response | FAKENET |
| `NXDomains` | Requests to ignore before responding | 0 |

**Sources:** [fakenet/configs/default.ini:270-279]()

### FTP Listener Configuration

FTP configuration includes passive mode port ranges and banner customization:

```ini
[FTPListener21]
Enabled:     True
Port:        21
Protocol:    TCP
Listener:    FTPListener
FTProot:     defaultFiles/
PasvPorts:   60000-60010
Banner:      !generic
ServerName:  !gethostname
```

The `PasvPorts` setting requires a corresponding listener section for the passive port range:

```ini
[FTPListenerPASV]
Enabled:     True
Port:        60000-60010
Protocol:    TCP
```

**Sources:** [fakenet/configs/default.ini:316-333]()

## Configuration File Variants

FakeNet-NG includes multiple configuration templates:

| File | Purpose |
|------|---------|
| `default.ini` | Full-featured production configuration |
| `debug.ini` | Minimal configuration for debugging |

The debug configuration disables many features and focuses on essential listeners for troubleshooting scenarios.

**Sources:** [fakenet/configs/debug.ini:1-70]()

## Configuration Processing Flow

```mermaid
flowchart TD
    ConfigFile["Configuration File<br/>(default.ini)"]
    
    ConfigFile --> Parser["Configuration Parser<br/>(Core Application)"]
    
    Parser --> FakeNetConfig["FakeNet Settings<br/>DivertTraffic"]
    Parser --> DiverterConfig["Diverter Settings<br/>NetworkMode, Filtering"]
    Parser --> ListenerConfigs["Listener Configurations<br/>Individual Section Settings"]
    
    FakeNetConfig --> CoreApp["Core Application<br/>Startup Control"]
    DiverterConfig --> Diverters["Traffic Diverters<br/>Windows/Linux Implementation"]
    ListenerConfigs --> ListenerFactory["Listener Instantiation<br/>Per Configuration Section"]
    
    ListenerFactory --> HTTPListener["HTTPListener instances"]
    ListenerFactory --> DNSListener["DNSListener instances"]
    ListenerFactory --> ProxyListener["ProxyListener instances"]
    ListenerFactory --> OtherListeners["Other Listener types"]
```

**Sources:** [fakenet/configs/default.ini:1-362](), [fakenet/listeners/__init__.py:1-17]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing.md](docs/developing.md)
- [docs/fakenet_architecture.png](docs/fakenet_architecture.png)
- [docs/internals.md](docs/internals.md)
- [docs/srs.md](docs/srs.md)
- [docs/testing.md](docs/testing.md)
- [test/test.py](test/test.py)

</details>



This document provides a comprehensive guide for developers who want to extend FakeNet-NG's functionality or contribute to its testing framework. It covers creating new listeners and diverters, understanding the testing architecture, and following development best practices.

For information about the overall system architecture, see [System Architecture](#2). For details about the core application orchestration, see [Core Application](#3).

## Development Overview

FakeNet-NG follows a modular architecture that allows developers to extend functionality through custom listeners and diverters. The development process involves understanding the base classes, implementing required interfaces, and integrating with the testing framework.

### Core Development Components

```mermaid
graph TB
    subgraph "Development Framework"
        DevGuide["docs/developing.md<br/>Development Guidelines"]
        Template["Listener Template<br/>Basic Implementation Pattern"]
    end
    
    subgraph "Base Classes"
        ListenerBase["ListenerBase<br/>fakenet/listeners/listenerbase.py"]
        DiverterBase["DiverterBase<br/>fakenet/diverters/diverterbase.py"]
    end
    
    subgraph "Implementation Requirements"
        StartStop["start() / stop()<br/>Required Methods"]
        Taste["taste(data, dport)<br/>Protocol Detection"]
        Config["Configuration Parsing<br/>INI Settings"]
    end
    
    subgraph "Testing Integration"
        TestFramework["test/test.py<br/>FakeNetTester"]
        TestConfig["Test Configuration<br/>template.ini"]
    end
    
    DevGuide --> ListenerBase
    DevGuide --> DiverterBase
    ListenerBase --> StartStop
    ListenerBase --> Taste
    DiverterBase --> Config
    Template --> StartStop
    TestFramework --> TestConfig
    
    style ListenerBase fill:#e3f2fd
    style DiverterBase fill:#fff3e0
    style TestFramework fill:#e8f5e8
```

**Sources:** [docs/developing.md:1-289](), [test/test.py:1-1000]()

## Creating New Listeners

Listeners are service emulators that handle specific network protocols. All listeners must inherit from the base listener architecture and implement core methods.

### Listener Implementation Requirements

```mermaid
graph LR
    subgraph "Required Methods"
        Init["__init__(config, name, logging_level)"]
        Start["start()<br/>Non-blocking startup"]
        Stop["stop()<br/>Graceful shutdown"]
    end
    
    subgraph "Optional Methods"
        Taste["taste(data, dport)<br/>Protocol detection<br/>Returns confidence score"]
    end
    
    subgraph "Configuration"
        ConfigDict["config dictionary<br/>Port, Protocol, SSL settings"]
        Logger["self.logger<br/>Uniform logging"]
    end
    
    subgraph "Integration"
        ListenersInit["listeners/__init__.py<br/>Add to __all__ list"]
        ConfigFile["Configuration section<br/>[ListenerName]"]
    end
    
    Init --> ConfigDict
    Init --> Logger
    Start --> Taste
    Stop --> ConfigDict
    Taste --> ListenersInit
    ConfigFile --> ConfigDict
    
    style Start fill:#e8f5e8
    style Stop fill:#ffebee
    style Taste fill:#fff3e0
```

**Sources:** [docs/developing.md:15-92]()

### Listener Template Implementation

The basic listener template demonstrates the required structure:

```python
class MyListener():
    def __init__(self, config, name='MyListener', logging_level=logging.INFO):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging_level)
        self.config = config
        self.name = name

    def start(self):
        # Non-blocking listener startup
        # Must use threading to avoid blocking main thread
        pass

    def stop(self):
        # Graceful shutdown with timeouts
        # Ensure reliable cleanup
        pass

    def taste(self, data, dport):
        # Return confidence score (0-100) for protocol detection
        # Used by ProxyListener for intelligent routing
        return score
```

Key implementation requirements:
- **Threading**: The `start()` method must be non-blocking and spawn threads for handling connections
- **Timeouts**: Use connection timeouts to prevent blocking on long-running connections  
- **Logging**: Use `self.logger` for consistent output formatting
- **Configuration**: Parse settings from the provided `config` dictionary

**Sources:** [docs/developing.md:22-66]()

### Listener Configuration Integration

New listeners require configuration file integration and module registration:

| Integration Step | File Location | Required Changes |
|------------------|---------------|------------------|
| Module Registration | `listeners/__init__.py` | Add class name to `__all__` list |
| Configuration Section | Config file (e.g., `default.ini`) | Add `[ListenerName]` section |
| Required Settings | Configuration | `Enabled`, `Port`, `Protocol`, `Listener` |
| Optional Settings | Configuration | `UseSSL`, `Timeout`, custom settings |

Example configuration section:
```ini
[MyAwesomeListener]
Enabled:     True
Port:        1337
Protocol:    TCP
Listener:    MyListener
```

**Sources:** [docs/developing.md:79-92]()

## Creating New Diverters

Diverters handle platform-specific traffic interception and redirection. Development involves understanding the platform abstraction layers and implementing packet manipulation logic.

### Diverter Architecture

```mermaid
graph TB
    subgraph "Platform Implementations"
        WinDiverter["windows.py<br/>Windows Diverter<br/>WinDivert + PyDivert"]
        LinuxDiverter["linux.py<br/>Linux Diverter<br/>NetfilterQueue + iptables"]
    end
    
    subgraph "Base Classes"
        DiverterBase["diverterbase.py<br/>DiverterBase<br/>Common Interface"]
        WinUtilMixin["winutil.py<br/>WinUtilMixin<br/>Windows-specific utilities"]
        LinUtilMixin["linutil.py<br/>LinUtilMixin<br/>Linux-specific utilities"]
    end
    
    subgraph "Helper Classes"
        IptCmdTemplate["IptCmdTemplate<br/>iptables command builder"]
        LinuxDiverterNfqueue["LinuxDiverterNfqueue<br/>NFQUEUE management"]
        PacketHandler["PacketHandler<br/>Packet processing"]
    end
    
    DiverterBase --> WinDiverter
    DiverterBase --> LinuxDiverter
    WinUtilMixin --> WinDiverter
    LinUtilMixin --> LinuxDiverter
    
    LinuxDiverter --> IptCmdTemplate
    LinuxDiverter --> LinuxDiverterNfqueue
    LinuxDiverterNfqueue --> PacketHandler
    
    style DiverterBase fill:#ffebee
    style WinDiverter fill:#f3e5f5
    style LinuxDiverter fill:#e8f5e8
```

**Sources:** [docs/developing.md:94-113](), [docs/internals.md:188-220]()

### Diverter Implementation Components

Platform-specific diverter development requires understanding:

- **Windows**: WinDivert library integration via PyDivert for packet capture and modification
- **Linux**: NetfilterQueue integration with iptables for traffic redirection
- **Common Interface**: Inherit from `DiverterBase` and implement platform abstraction
- **Utility Mixins**: Use platform-specific helper functions from mixin classes

**Sources:** [docs/developing.md:96-112](), [docs/internals.md:203-220]()

## Testing Framework

The testing framework provides comprehensive automated and manual testing capabilities for validating FakeNet-NG functionality across different platforms and configurations.

### Test Framework Architecture

```mermaid
graph TB
    subgraph "Test Controller"
        FakeNetTester["FakeNetTester<br/>Main test orchestrator<br/>Process management"]
        TestSettings["FakeNetTestSettings<br/>Platform-specific constants<br/>IP addresses, ports"]
    end
    
    subgraph "Configuration Management"
        FakeNetConfig["FakeNetConfig<br/>INI file manipulation<br/>Test-specific settings"]
        TemplateConfig["template.ini<br/>Base configuration<br/>Test scenarios"]
    end
    
    subgraph "Test Execution"
        TestGeneric["_testGeneric()<br/>Test suite runner<br/>Result aggregation"]
        TestMethods["Test Methods<br/>_test_sk(), _test_http()<br/>_test_ftp(), _test_dns()"]
    end
    
    subgraph "Test Categories"
        TestGeneral["testGeneral()<br/>Protocol listeners<br/>Traffic redirection"]
        TestNoRedirect["testNoRedirect()<br/>RedirectAllTraffic=No<br/>Bound vs unbound ports"]
        TestBlacklist["testBlacklistProcess()<br/>Process filtering<br/>Whitelist validation"]
    end
    
    FakeNetTester --> TestSettings
    FakeNetTester --> FakeNetConfig
    FakeNetConfig --> TemplateConfig
    FakeNetTester --> TestGeneric
    TestGeneric --> TestMethods
    TestGeneric --> TestGeneral
    TestGeneric --> TestNoRedirect
    TestGeneric --> TestBlacklist
    
    style FakeNetTester fill:#e3f2fd
    style TestMethods fill:#e8f5e8
    style TestGeneral fill:#fff3e0
```

**Sources:** [test/test.py:201-886](), [docs/testing.md:77-124]()

### Test Framework Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `FakeNetTester` | Main controller class | `executeFakenet()`, `stopFakenetAndWait()`, `doTests()` |
| `FakeNetTestSettings` | Platform-specific configuration | `genFakenetCmd()`, IP address management |
| `FakeNetConfig` | Configuration manipulation | `singleHostMode()`, `blacklistProcess()`, `setRedirectAll()` |
| Test Methods | Protocol-specific testing | `_test_sk()`, `_test_http()`, `_test_ftp()`, `_test_dns()` |

**Sources:** [test/test.py:201-886]()

## Automated Testing

The automated test suite validates core FakeNet-NG functionality through programmatic test execution across multiple platforms and network modes.

### Test Suite Categories

```mermaid
graph LR
    subgraph "Test Dimensions"
        Platforms["Platforms<br/>Windows, Linux"]
        NetworkModes["Network Modes<br/>SingleHost, MultiHost"]
        Clients["Client Types<br/>Local, Remote"]
    end
    
    subgraph "Test Suites"
        General["General Suite<br/>Protocol listeners<br/>Traffic routing<br/>Custom responses"]
        NoRedirect["No Redirect Suite<br/>RedirectAllTraffic=No<br/>Port binding behavior"]
        ProcessFilter["Process Filter Suites<br/>Blacklist/Whitelist<br/>Process-based routing"]
    end
    
    subgraph "Test Coverage"
        Protocols["Protocol Coverage<br/>TCP, UDP, HTTP, DNS<br/>FTP, SMTP, IRC, ICMP"]
        Features["Feature Coverage<br/>SSL/TLS, Custom responses<br/>Proxy routing, Blacklists"]
    end
    
    Platforms --> General
    NetworkModes --> NoRedirect
    Clients --> ProcessFilter
    General --> Protocols
    NoRedirect --> Features
    ProcessFilter --> Features
    
    style General fill:#e8f5e8
    style NoRedirect fill:#fff3e0
    style ProcessFilter fill:#ffebee
```

**Sources:** [docs/testing.md:219-263](), [test/test.py:676-835]()

### Running Automated Tests

Test execution supports both local and remote testing scenarios:

```bash
# Local testing (SingleHost mode)
python test.py here

# Remote testing (MultiHost mode)  
python test.py 192.168.1.100

# Selective test execution with regex matching
python test.py here "HTTP.*test"
python test.py here -"IRC.*test"  # Exclude IRC tests
```

The test script provides the following key test suites:

| Test Suite | Method | Purpose |
|------------|--------|---------|
| General | `testGeneral()` | Comprehensive protocol and feature testing |
| No Redirect | `testNoRedirect()` | Traffic handling without redirection |
| Process Blacklist | `testBlacklistProcess()` | Process-based traffic filtering |
| Process Whitelist | `testWhitelistProcess()` | Process-based traffic allowlisting |

**Sources:** [docs/testing.md:90-124](), [test/test.py:319-324]()

### Test Platform Requirements

Different platform combinations require specific testing approaches:

| FakeNet Platform | NetworkMode | Test Client | Client Platform | Notes |
|------------------|-------------|-------------|-----------------|-------|
| Windows | SingleHost | Local | Windows | Standard configuration |
| Linux | SingleHost | Local | Linux | Standard configuration |  
| Linux | MultiHost | Remote | Windows | Primary multi-host scenario |
| Linux | MultiHost | Remote | Linux | Optional extended testing |

**Sources:** [docs/testing.md:201-209]()

## Manual Testing

Some FakeNet-NG features require manual testing due to their complexity or dependency on external factors that cannot be easily automated.

### Manual Test Categories

```mermaid
graph TB
    subgraph "Manual Forever"
        InterfaceRestriction["LinuxRestrictInterface<br/>Interface-specific testing<br/>Multi-interface validation"]
    end
    
    subgraph "Manual But Should Be Automated"
        ExecuteCmd["ExecuteCmd<br/>Command execution testing<br/>Parameter validation"]
        NCSI["Microsoft NCSI<br/>Network connectivity detection<br/>Windows integration"]
    end
    
    subgraph "Manual Low Priority"
        Standalone["Standalone Listeners<br/>Individual listener testing<br/>Python script execution"]
        GracefulTermination["Control-C Handling<br/>Graceful shutdown testing<br/>Resource cleanup"]
        IPCHalt["IPC Halt Control<br/>File-based termination<br/>Automation integration"]
    end
    
    style InterfaceRestriction fill:#ffebee
    style ExecuteCmd fill:#fff3e0
    style Standalone fill:#f0f4c3
```

**Sources:** [docs/testing.md:264-298]()

### Manual Testing Procedures

Key manual tests that require human verification:

1. **LinuxRestrictInterface**: Test FakeNet-NG operation restricted to specific network interfaces in MultiHost mode
2. **ExecuteCmd**: Verify command execution functionality triggered by first packet reception
3. **Microsoft NCSI**: Validate Windows Network Connectivity Status Indicator integration
4. **Control-C Termination**: Ensure graceful shutdown and resource cleanup
5. **Standalone Listeners**: Test individual listeners as standalone Python scripts

**Sources:** [docs/testing.md:269-297]()

## Development Best Practices

### Code Quality and Integration

Follow these practices when developing FakeNet-NG extensions:

1. **Configuration Validation**: Implement proper error handling for invalid configuration settings
2. **Logging Standards**: Use the provided logging framework for consistent output
3. **Threading Safety**: Ensure thread-safe operations in listener implementations
4. **Resource Management**: Implement proper cleanup in `stop()` methods
5. **Test Coverage**: Add automated tests for new features when possible

### Version Management

FakeNet-NG follows specific versioning practices:

| File | Update Requirement |
|------|-------------------|
| `CHANGELOG.txt` | Increment version, add pull request comments |
| `fakenet/fakenet.py` | Update version in banner string |
| `setup.py` | Update `version` parameter in `setup()` call |

Version increments are required for any code or data file changes, excluding documentation, whitespace, and comment modifications.

**Sources:** [docs/developing.md:148-172]()

### Pull Request Requirements

All contributions must include:
- Bulleted list of changes for changelog inclusion
- Updated configuration files under `test/` directory
- Test cases in `test/test.py` for new features (when tractable)
- Version number updates before merging

**Sources:** [docs/developing.md:139-146]()