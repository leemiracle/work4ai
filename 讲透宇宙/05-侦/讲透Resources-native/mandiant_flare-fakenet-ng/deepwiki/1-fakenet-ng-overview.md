<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-fakenet-ng · page 1 FakeNet-NG Overview · fetched 2026-11-16 -->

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

