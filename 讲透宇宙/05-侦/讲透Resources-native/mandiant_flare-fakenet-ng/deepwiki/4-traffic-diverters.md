<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-fakenet-ng · page 4 Traffic Diverters · fetched 2026-11-16 -->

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

