<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-fakenet-ng · page 2 System Architecture · fetched 2026-11-16 -->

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

