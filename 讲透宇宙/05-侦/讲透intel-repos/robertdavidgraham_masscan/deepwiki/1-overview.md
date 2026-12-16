<!-- source: DeepWiki mcp.deepwiki.com · repo robertdavidgraham/masscan · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [doc/masscan.8](doc/masscan.8)
- [doc/masscan.8.markdown](doc/masscan.8.markdown)
- [src/masscan.h](src/masscan.h)

</details>



This document provides a high-level overview of Masscan, an Internet-scale port scanner capable of scanning the entire Internet in minutes. It covers the purpose, key features, and fundamental architecture of the system. For detailed information about specific components, please refer to their respective wiki pages.

## Purpose of Masscan

Masscan is an Internet-scale port scanner designed for high-speed network scanning. It can scan millions of hosts simultaneously at rates exceeding 10 million packets per second from a single machine. While similar in usage to Nmap, Masscan is built specifically for wide-range scanning of large networks, such as the entire Internet, using an asynchronous, stateless design.

Sources: [README.md:3-17](), [doc/masscan.8.markdown:10-14]()

## Key Features

Masscan offers several distinctive capabilities that set it apart from other port scanners:

| Feature | Description |
|---------|-------------|
| Speed | Can scan the entire Internet in under 5 minutes, transmitting up to 25 million packets per second |
| Asynchronous Design | Uses separate transmit and receive threads for maximum performance |
| Custom TCP/IP Stack | Implements its own network stack to bypass kernel limitations |
| Target Randomization | Uses the BlackRock algorithm to efficiently randomize scan targets |
| Banner Grabbing | Can complete TCP connections to grab application banners for various protocols |
| Multiple Output Formats | Supports XML, JSON, binary, grepable, and list output formats |
| IPv4 and IPv6 Support | Handles both IPv4 and IPv6 addresses simultaneously |
| Sharding | Supports distributing scans across multiple machines |

Sources: [README.md:3-17](), [README.md:82-103](), [README.md:176-207](), [README.md:392-412]()

## High-Level Architecture

Masscan employs an asynchronous architecture with a custom TCP/IP stack to achieve its high performance. The following diagram illustrates the major components and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        Main["Main Program & Configuration"] --> IPRanges["IP Range Management"]
        Main --> BlackRock["BlackRock Randomizer"]
        Main --> TemplateSet["Packet Template System"]
        Main --> Adapter["Network Adapter Management"]
    end
    
    subgraph "Network Components"
        Adapter --> RawSockets["Raw Socket Interface"]
        TemplateSet --> PktGen["Packet Generation"]
        PktGen --> TxThread["Transmit Thread"]
        RawSockets --> TxThread
        RawSockets --> RxThread["Receive Thread"]
    end
    
    subgraph "Protocol & Output"
        RxThread --> Banner["Banner System"]
        Banner --> Parsers["Protocol Parsers"]
        Banner --> Output["Output Formatting"]
        Output --> OutputFormats["Multiple Output Formats"]
    end
    
    style Main fill:#f9f9f9,stroke:#333
    style TxThread fill:#f9f9f9,stroke:#333
    style RxThread fill:#f9f9f9,stroke:#333
    style Banner fill:#f9f9f9,stroke:#333
```

Sources: [src/masscan.h:20-496](), [README.md:336-344]()

## Scanning Process

The following diagram illustrates the core scanning process and data flow within Masscan:

```mermaid
flowchart TD
    Start([Start]) --> Config["Parse Configuration"]
    Config --> InitAdapter["Initialize Network Adapter"]
    InitAdapter --> CreateTemplates["Create Packet Templates"]
    CreateTemplates --> InitThreads["Initialize TX/RX Threads"]
    
    InitThreads --> |"BlackRock Shuffle"| ScanLoop["Scanning Loop"]
    ScanLoop --> |"Pick Target"| GeneratePacket["Generate Probe Packet"]
    GeneratePacket --> SendPacket["Send Packet"]
    SendPacket --> |"Rate Limited"| ScanLoop
    
    subgraph "Receive Processing"
        RxPacket["Receive Packet"] --> ProcessPacket["Process Frame"]
        ProcessPacket --> ProtocolDetect["Determine Protocol"]
        ProtocolDetect --> |"SYN-ACK"| ReportOpen["Report Open Port"]
        ProtocolDetect --> |"Banner Mode"| ParseBanner["Parse Banner"]
        ParseBanner --> ReportBanner["Report Banner"]
    end
    
    ScanLoop --> |"All Targets Scanned"| EndScan([End Scan])
    
    style Start stroke:#333,stroke-width:1px
    style EndScan stroke:#333,stroke-width:1px
    style ScanLoop stroke:#333,stroke-width:1px
    style RxPacket stroke:#333,stroke-width:1px
```

Sources: [README.md:336-344](), [README.md:369-389]()

## Code Structure and Components

The Masscan system is composed of several core components that work together to provide high-speed scanning capabilities:

### Main Configuration Structure

The `struct Masscan` in [src/masscan.h:98-495]() is the central configuration structure that holds all scan parameters and settings. It contains:

- Target IP ranges and ports
- Excluded IP ranges
- Network adapter configuration
- Scanning rate and parameters
- Output format and options
- Banner grabbing settings

```mermaid
classDiagram
    class Masscan {
        +MassIP targets
        +MassIP exclude
        +struct nic[8]
        +OutputStuff output
        +TemplateSet* pkt_template
        +double max_rate
        +uint64_t seed
        +unsigned retries
        +unsigned is_banners:1
    }
    
    class MassIP {
        +RangeList ipv4
        +Range6List ipv6
    }
    
    class TemplateSet {
        +TemplatePacket pkts[]
        +uint64_t entropy
    }
    
    class OutputStuff {
        +OutputFormat format
        +char filename[256]
        +unsigned is_append:1
    }
    
    Masscan "1" *-- "1" MassIP : contains
    Masscan "1" *-- "1" OutputStuff : contains
    Masscan "1" *-- "1" TemplateSet : references
```

Sources: [src/masscan.h:98-495]()

### Network Communication Architecture

Masscan implements its own custom TCP/IP stack to bypass operating system limitations and achieve high scanning speeds.

```mermaid
graph TB
    subgraph "Application Layer"
        Application["Masscan Application"]
        TCPStack["Custom TCP Stack"]
    end
    
    subgraph "Network Interface Layer"
        RawSock["Raw Socket Interface"]
        PF_RING["PF_RING Driver Support"]
        AdapterInfo["Network Adapter Info"]
    end
    
    subgraph "Hardware Layer"
        NIC["Network Interface Card"]
    end
    
    Application --> TCPStack
    TCPStack --> RawSock
    RawSock --> PF_RING
    RawSock --> AdapterInfo
    PF_RING --> NIC
    AdapterInfo --> NIC
    
    style Application stroke:#333,stroke-width:1px
    style TCPStack stroke:#333,stroke-width:1px
    style RawSock stroke:#333,stroke-width:1px
```

Sources: [README.md:345-350](), [README.md:461-476](), [README.md:546-560]()

## Unique Technical Aspects

### C10M Scalability

Masscan is designed to scale to the "C10M problem" level (handling 10 million simultaneous connections). It achieves this through three primary kernel bypasses:

1. Custom network driver support (PF_RING DNA)
2. User-mode TCP stack
3. User-mode synchronization mechanisms

Instead of traditional mutexes, Masscan uses "rings" to synchronize between threads, avoiding cache-line bouncing and system calls that would limit performance.

Sources: [README.md:461-489]()

### Target Randomization with BlackRock

Masscan uses a unique approach to scan randomization. Rather than scanning targets in sequence, it encrypts an index variable to create a pseudo-random but deterministic order of targets. This prevents overwhelming any single target network while ensuring complete coverage.

The basic concept uses this approach:
```
range = ip_count * port_count
for (i = 0; i < range; i++) {
    x = encrypt(i)
    ip = pick(addresses, x / port_count)
    port = pick(ports, x % port_count)
    scan(ip, port)
}
```

This approach allows for features like pausing/resuming scans, sharding across multiple machines, and deterministic repeatable scans.

Sources: [README.md:347-458]()

## Getting Started

To use Masscan, you can run a basic scan as follows:

```
masscan 10.0.0.0/8 -p80,443,8000-8100
```

This scans the 10.x.x.x range for the specified ports. For more detailed usage information, see [Command Line Usage](#1.1).

Sources: [README.md:67-70](), [doc/masscan.8.markdown:6]()

## Conclusion

Masscan represents a specialized approach to network scanning, prioritizing speed and scale over depth. Its asynchronous design, custom TCP/IP stack, and target randomization make it uniquely suited for Internet-scale reconnaissance while being gentle on target networks through its rate-limiting and randomization capabilities.

Further details on specific components, usage patterns, and advanced features can be found in their respective wiki pages.

---

