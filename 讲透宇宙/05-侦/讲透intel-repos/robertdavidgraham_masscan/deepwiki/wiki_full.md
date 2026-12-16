# Page: Overview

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

# Page: Command Line Usage

# Command Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [doc/masscan.8](doc/masscan.8)
- [doc/masscan.8.markdown](doc/masscan.8.markdown)

</details>



This page documents the command line interface for masscan, detailing all available options, parameters, and usage patterns. For information about specific features and how they work internally, see [Key Features](#1.2).

## Introduction

Masscan is an Internet-scale port scanner with a command line interface similar to nmap. It offers numerous options to control scanning behavior, output formats, and performance parameters. This page covers how to use these options effectively.

Sources: [README.md:8-12](), [doc/masscan.8.markdown:8-16]()

## Basic Syntax

The basic syntax for masscan follows this pattern:

```
masscan [options] <IP/ranges> -p <ports>
```

Where:
- `[options]` are optional parameters that control scan behavior
- `<IP/ranges>` are target IP addresses or ranges to scan
- `-p <ports>` specifies which ports to scan

Both IPv4 and IPv6 addresses are supported simultaneously without any special mode activation.

Sources: [README.md:66-69](), [doc/masscan.8.markdown:6-6](), [README.md:519-527]()

## Command Structure

### Command Structure Diagram

```mermaid
flowchart TD
    subgraph "Command Structure"
        Start["masscan"] --> Targets["Target Specification"]
        Start --> PortSpec["Port Specification"]
        Start --> ScanOpts["Scan Options"]
        Start --> OutOpts["Output Options"]
        Start --> NetOpts["Network Options"]
        Start --> BannerOpts["Banner Options"]
        
        Targets --> TargetIP["IP/Range(s)"]
        Targets --> TargetFile["--includefile"]
        Targets --> Exclusions["--exclude/--excludefile"]
        
        PortSpec --> PortDirect["-p PORT"]
        PortSpec --> PortRange["-p START-END"]
        PortSpec --> PortMixed["-p PORT1,PORT2,RANGE"]
        PortSpec --> PortUDP["-p U:PORT"]
        
        ScanOpts --> Rate["--rate RATE"]
        ScanOpts --> Seed["--seed VALUE"]
        ScanOpts --> Wait["--wait SECONDS"]
        ScanOpts --> Retries["--retries NUM"]
        
        OutOpts --> OutFormat["--output-format FORMAT"]
        OutOpts --> OutFile["--output-filename FILE"]
        OutOpts --> ShortOpts["-oX/-oJ/-oG/-oB/-oL"]
        
        NetOpts --> Adapter["-e/--adapter IFNAME"]
        NetOpts --> AdapterIP["--adapter-ip IP"]
        NetOpts --> AdapterPort["--adapter-port PORT"]
        NetOpts --> AdapterMAC["--adapter-mac MAC"]
        
        BannerOpts --> BannerFlag["--banners"]
        BannerOpts --> ProtocolOpts["Protocol-specific options"]
        BannerOpts --> ConnTimeout["--connection-timeout SECS"]
    end
```

Sources: [doc/masscan.8.markdown:15-295](), [README.md:65-72]()

## Target Specification

Targets can be specified directly on the command line in three formats:

1. Single IP address: `192.168.0.1` or `2001:db8::1`
2. Range notation: `10.0.0.1-10.0.0.100`
3. CIDR notation: `0.0.0.0/0` or `2001:db8::/90`

Multiple targets can be combined in the same scan:

```
masscan 10.0.0.0/8 192.168.0.1 2001:db8::1 -p80
```

You can also use the named parameter format:

```
masscan --range 10.0.0.0/8,192.168.0.1 -p80
```

### Target Selection Files

For scanning large lists of addresses:

- `--includefile FILE`: Read target addresses/ranges from a file
- `--exclude <IP|RANGE>`: Blacklist specific addresses/ranges
- `--excludefile FILE`: Read exclusion lists from a file

Sources: [doc/masscan.8.markdown:17-30](), [doc/masscan.8.markdown:92-99](), [README.md:176-188]()

## Port Specification

Ports are specified with the `-p` or `--ports` option and can be defined as:

1. Single port: `-p80`
2. Port range: `-p20-25`
3. Multiple ports/ranges: `-p80,443,8000-8100`
4. UDP ports (prefixed with U:): `-p U:53,U:161`

Masscan does not have default ports - you must explicitly specify ports to scan.

Sources: [doc/masscan.8.markdown:30-34](), [README.md:281-281]()

## Scan Rate Control

Masscan's distinctive feature is its ability to scan at high rates:

- `--rate RATE`: Set packet transmission rate (packets per second)
  - Example: `--rate 10000` for 10,000 packets/second
  - Example: `--rate 0.1` for one packet every 10 seconds
  - Default: 100 packets/second

```
# Scan at 1 million packets per second
masscan 0.0.0.0/0 -p80 --rate 1000000
```

**Warning**: High scan rates can overwhelm networks. Start with lower rates and increase gradually.

Sources: [doc/masscan.8.markdown:40-46](), [README.md:299-313]()

## Output Options

### Output Format and Destination

Masscan supports multiple output formats:

- `--output-format FORMAT`: Specify format (xml, json, binary, grepable, list)
- `--output-filename FILE`: Specify output file
- Shorthand options:
  - `-oX FILE`: XML output
  - `-oJ FILE`: JSON output
  - `-oG FILE`: Grepable output
  - `-oB FILE`: Binary output (smallest files)
  - `-oL FILE`: Simple list output

```
# Output scan results in XML format
masscan 10.0.0.0/8 -p80 -oX results.xml
```

The binary format creates smaller files that can be read with:

```
masscan --readscan binary-results.scan -oX xml-results.xml
```

### Real-time Output

- `--interactive`: Show results in real-time on the console

### Output File Management

- `--append-output`: Append to existing output file instead of overwriting
- `--rotate TIME`: Rotate output files at specified intervals
- `--rotate-dir DIR`: Directory for rotated files
- `--rotate-size SIZE`: Rotate files when they exceed specified size
- `--rotate-offset TIME`: Adjust rotation timing for timezones

```mermaid
flowchart LR
    subgraph "Output System"
        ScanResults["Scan Results"]
        
        ScanResults --> FormatSelection{"Format Selection"}
        
        FormatSelection -->|"--output-format xml or -oX"| XMLOutput["XML Output"]
        FormatSelection -->|"--output-format json or -oJ"| JSONOutput["JSON Output"]
        FormatSelection -->|"--output-format grepable or -oG"| GrepOutput["Grepable Output"]
        FormatSelection -->|"--output-format binary or -oB"| BinaryOutput["Binary Output"]
        FormatSelection -->|"--output-format list or -oL"| ListOutput["List Output"]
        
        XMLOutput --> OutputDest["Output Destination"]
        JSONOutput --> OutputDest
        GrepOutput --> OutputDest
        BinaryOutput --> OutputDest
        ListOutput --> OutputDest
        
        OutputDest -->|"--output-filename FILE"| File["File"]
        OutputDest -->|"--interactive"| Console["Console"]
        
        File --> FileManagement{"File Management"}
        
        FileManagement -->|"--append-output"| Append["Append Mode"]
        FileManagement -->|"--rotate TIME"| Rotate["File Rotation"]
        FileManagement -->|"--rotate-size SIZE"| SizeRotate["Size-based Rotation"]
        
        Rotate --> RotateOpts["Rotation Options"]
        SizeRotate --> RotateOpts
        
        RotateOpts -->|"--rotate-dir DIR"| RotateDir["Rotation Directory"]
        RotateOpts -->|"--rotate-offset TIME"| TimeOffset["Time Offset"]
    end
```

Sources: [doc/masscan.8.markdown:233-268](), [README.md:239-269](), [doc/masscan.8.markdown:106-115](), [doc/masscan.8.markdown:185-201]()

## Network Interface Configuration

### Interface Selection and Configuration

- `-e IFNAME` or `--adapter IFNAME`: Specify network interface
- `--iflist`: List available network interfaces
- `--adapter-ip IP`: Send packets using specific source IP address
- `--adapter-port PORT`: Use specific source port
- `--adapter-mac MAC`: Use specific source MAC address
- `--adapter-vlan VLANID`: Send packets with specified VLAN ID
- `--router-mac MAC`: Send packets to specific destination MAC address

```mermaid
flowchart TD
    subgraph "Network Interface Configuration"
        Config["masscan"] --> IntSel{"Interface Selection"}
        
        IntSel -->|"-e/--adapter IFNAME"| Interface["Selected Interface"]
        IntSel -->|"--iflist"| ListInterfaces["List Available Interfaces"]
        
        Interface --> AddrConfig{"Address Configuration"}
        
        AddrConfig -->|"--adapter-ip IP"| SourceIP["Source IP Address"]
        AddrConfig -->|"--adapter-port PORT"| SourcePort["Source Port"]
        AddrConfig -->|"--adapter-mac MAC"| SourceMAC["Source MAC Address"]
        AddrConfig -->|"--adapter-vlan VLANID"| VLAN["VLAN ID"]
        AddrConfig -->|"--router-mac MAC"| RouterMAC["Router MAC Address"]
        
        SourceIP --> IPOptions["IP Options"]
        SourcePort --> PortOptions["Port Options"]
        
        IPOptions -->|"Range Support"| IPRange["IP Range (must be power of 2)"]
        PortOptions -->|"Range Support"| PortRange["Port Range (must be power of 2)"]
        
        Interface --> UserMode["User-Mode Stack"]
        
        UserMode --> FirewallNote["Note: May require firewall configuration to prevent\nRST packets from local stack"]
    end
```

### Custom TCP/IP Stack Considerations

Masscan uses its own TCP/IP stack, which requires special consideration:

1. Source IP configuration:
   - Using your system's IP can cause conflicts with your OS stack
   - Recommended: Use `--adapter-ip` with an unused IP on your subnet

2. Port filtering:
   - When using your system's IP, configure your firewall to filter the ports used by masscan
   - Example for Linux: `iptables -A INPUT -p tcp --dport 61000 -j DROP`
   - Then use: `--adapter-port 61000`

These configurations are particularly important for banner grabbing to prevent your OS from sending RST packets.

Sources: [doc/masscan.8.markdown:61-86](), [README.md:105-170](), [doc/masscan.8.markdown:338-336]()

## Banner Grabbing

Banner grabbing allows masscan to collect application-layer information like HTTP headers, SSL certificates, and other protocol-specific details.

### Basic Banner Configuration

- `--banners`: Enable banner grabbing
- `--connection-timeout SECS`: Maximum time to hold connections open (default: 30 seconds)

### Protocol-specific Options

- `--hello-file[PORT] FILE`: Send contents of file after TCP connection
- `--hello-string[PORT] BASE64`: Send decoded BASE64 content as greeting
- `--capture TYPE`/`--nocapture TYPE`: Control what to capture from banners
- `--http-*`: HTTP-specific header modifications:
  - `--http-method`: Change HTTP method
  - `--http-url`: Set request URL
  - `--http-version`: Set HTTP version
  - `--http-host`: Set Host header
  - `--http-user-agent`: Set User-Agent header
  - `--http-field NAME:VALUE`: Add/replace arbitrary HTTP header
  - `--http-field-remove NAME`: Remove specific HTTP header
  - `--http-cookie VALUE`: Add Cookie header
  - `--http-payload STR`: Add post body content

Supported protocols include:
- HTTP
- SSL/TLS
- SSH
- FTP
- IMAP4
- POP3
- SMTP
- SMB
- Telnet
- memcached
- RDP
- VNC
- DNS (UDP)

Sources: [doc/masscan.8.markdown:36-38](), [README.md:84-104](), [doc/masscan.8.markdown:270-294](), [doc/masscan.8.markdown:129-152]()

## Configuration Files

### Using Configuration Files

- `-c FILE` or `--conf FILE`: Read configuration from file
- `--resume FILE`: Resume scan from saved state
- `--echo`: Print current configuration in configuration file format

By default, masscan reads `/etc/masscan/masscan.conf` if it exists.

### Configuration File Format

Configuration files use the same parameter names as command-line options but without the `--` prefix and with `=` between name and value:

```
# targets
range = 10.0.0.0/8,192.168.0.0/16
range = 172.16.0.0/12
ports = 20-25,80,U:53
ping = true

# adapter
adapter = eth0
adapter-ip = 192.168.0.1
router-mac = 66-55-44-33-22-11

# other
exclude-file = /etc/masscan/excludes.txt
```

### Managing Paused Scans

When you press Ctrl+C during a scan, masscan saves the current state to `paused.conf`. You can resume this scan with:

```
masscan --resume paused.conf
```

Sources: [doc/masscan.8.markdown:46-59](), [README.md:179-236](), [doc/masscan.8.markdown:297-325](), [doc/masscan.8.markdown:326-336]()

## Advanced Scanning Options

### Scan Control

- `--seed INT`: Set randomization seed for consistent/reproducible scans
  - Use `--seed time` for time-based randomization (default)
- `--wait SECONDS`: Time to wait after transmission for responses (default: 10 seconds)
  - Can set to `forever` to never terminate
- `--ttl NUM`: Set TTL for outgoing packets (default: 255)
- `--retries NUM`: Number of retransmissions for each probe
- `--ping`: Include ICMP echo requests in scan
- `--packet-trace`: Show detailed packet information (useful for debugging)
- `--offline`: Don't transmit packets (useful for testing)
- `-sL`: Create list of random addresses instead of scanning
- `--pcap FILE`: Save received packets to libpcap file

### Distributed Scanning

- `--shards X/Y`: Split scan across multiple instances
  - X is the shard ID, Y is total number of shards
  - Example: `--shards 1/3` and `--shards 2/3` and `--shards 3/3` to split across 3 machines
- `--resume-index INDEX`: Start scan at specific position
- `--resume-count NUM`: Maximum number of probes to send before exiting

```mermaid
flowchart TD
    subgraph "Advanced Scanning Options"
        Start["masscan"] --> ScanControl["Scan Control Options"]
        Start --> DistScanning["Distributed Scanning"]
        Start --> DevOptions["Developer Options"]
        
        ScanControl --> Seed["--seed INT/time"]
        ScanControl --> Wait["--wait SECONDS/forever"]
        ScanControl --> Retries["--retries NUM"]
        ScanControl --> TTL["--ttl NUM"]
        ScanControl --> Ping["--ping"]
        
        DistScanning --> Shards["--shards X/Y"]
        DistScanning --> ResumeIndex["--resume-index INDEX"]
        DistScanning --> ResumeCount["--resume-count NUM"]
        
        Shards --> ShardExamples["Example Distributions"]
        ShardExamples --> Shard1["Shard 1/3: Machine 1"]
        ShardExamples --> Shard2["Shard 2/3: Machine 2"] 
        ShardExamples --> Shard3["Shard 3/3: Machine 3"]
        
        DevOptions --> PacketTrace["--packet-trace"]
        DevOptions --> Offline["--offline"]
        DevOptions --> Pcap["--pcap FILE"]
        DevOptions --> SL["-sL (list only)"]
        
        ResumeIndex --> IndexDistribution["Chunked Distribution"]
        ResumeCount --> IndexDistribution
        
        IndexDistribution --> Chunk1["Chunk 1: 0-999"]
        IndexDistribution --> Chunk2["Chunk 2: 1000-1999"]
        IndexDistribution --> Chunk3["Chunk 3: 2000-2999"]
    end
```

Sources: [doc/masscan.8.markdown:111-132](), [doc/masscan.8.markdown:179-184](), [doc/masscan.8.markdown:202-230](), [README.md:342-456]()

## Performance Considerations

### Transmission Rate

Masscan is capable of extremely high scanning rates, but this requires careful consideration:

- Linux systems can achieve ~2.5 million packets/second
- Windows systems typically manage ~250,000 packets/second
- For higher rates (up to 25 million packets/second), PF_RING is required

### PF_RING Integration

- `--pfring`: Force use of PF_RING driver
- When an adapter name starts with `zc:`, PF_RING ZC mode is automatically used

```
# High-speed scan with PF_RING
masscan 0.0.0.0/0 -p80 --rate 10000000 --adapter zc:eth0
```

### Benchmark Testing

- `--offline` with high rate can benchmark maximum scanning speed:

```
# Benchmark masscan's performance without network overhead
masscan 0.0.0.0/4 -p80 --rate 100000000 --offline
```

Sources: [doc/masscan.8.markdown:170-170](), [README.md:545-590](), [README.md:460-489]()

## Common Usage Examples

### Basic Port Scanning

```
# Scan a network for web servers
masscan 10.0.0.0/8 -p80,443 --rate 1000
```

### Internet-Scale Scanning

```
# Scan a portion of the Internet with exclusions
masscan 0.0.0.0/0 --excludefile no-dod.txt -p80 --max-rate 100000 -oX results.xml
```

### Banner Grabbing

```
# Grab HTTP banners, using a dedicated source IP
masscan 10.0.0.0/8 -p80 --banners --source-ip 192.168.1.200
```

### Distributed Scanning

```
# Split scan across three machines
masscan 0.0.0.0/0 -p0-65535 --shard 1/3
masscan 0.0.0.0/0 -p0-65535 --shard 2/3
masscan 0.0.0.0/0 -p0-65535 --shard 3/3
```

### Reading Binary Scan Results

```
# Convert binary scan results to XML
masscan --readscan scan.bin -oX scan.xml
```

Sources: [doc/masscan.8.markdown:366-389](), [README.md:65-72](), [README.md:176-188](), [doc/masscan.8.markdown:262-268](), [README.md:105-115]()

## Notes and Warnings

### Compatibility with nmap

While masscan's usage is similar to nmap, there are key differences:

- No default ports to scan
- Target specification limited to IP addresses and simple ranges
- Always randomizes hosts
- Uses raw Ethernet frames
- Always performs SYN scanning by default

To see nmap-compatible options:

```
masscan --nmap
```

### Ethical and Legal Considerations

- Scanning can trigger security alerts and may violate terms of service
- Always obtain permission before scanning networks you don't own
- Consider using `--excludefile` to avoid scanning sensitive targets
- Internet scans may result in abuse complaints

Sources: [README.md:272-296](), [doc/masscan.8.markdown:440-468]()

## Related Components

This page focused on command-line usage of masscan. For information on other aspects:

- For information about the scanner's internal architecture, see [Core Architecture](#2)
- For details on how masscan performs scanning, see [Scanning Process](#3)
- For network interface management details, see [Network Interface Management](#4)
- For banner grabbing functionality, see [Banner Grabbing and Protocol Parsing](#5)

Sources: [README.md:321-488]()

---

# Page: Key Features

# Key Features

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



This page documents the key features that make masscan a powerful network scanning tool. Masscan is designed to perform high-speed scanning of large networks, with capabilities far beyond conventional port scanners. For information about how to use these features from the command line, see [Command Line Usage](#1.1).

## 1. Ultra-Fast Scanning Engine

Masscan is designed from the ground up for speed. It can scan the entire Internet (all 4 billion IPv4 addresses) for a single port in under 5 minutes, transmitting at a rate of 10 million packets per second from a single machine.

```mermaid
flowchart LR
    subgraph "Speed Components"
        Async["Asynchronous Design"]
        Rate["Configurable Rate Control"]
        Randomization["IP/Port Randomization"]
        PF_RING["PF_RING Support"]
    end
    
    Async --> |"Powers"| Speed["Ultra-Fast Scanning"]
    Rate --> |"Controls"| Speed
    Randomization --> |"Enables"| Speed
    PF_RING --> |"Accelerates"| Speed
    
    subgraph "Code Elements"
        Main["main.c: transmit_thread()"]
        RateCtrl["main.c: throttler()"] 
        BlackRock["crypto-blackrock.c"]
    end
    
    Async -.-> Main
    Rate -.-> RateCtrl
    Randomization -.-> BlackRock
```

Key speed-related features:

- **Configurable Packet Rate**: Control scan speed from as slow as 0.1 packets/second to 25+ million packets/second
- **Asynchronous Architecture**: Separate transmission and reception threads for maximum throughput
- **PF_RING Support**: Utilize specialized network drivers for reaching maximum theoretical speed
- **Custom Network Stack**: Bypass operating system TCP/IP stack for higher performance
- **Optimized Algorithms**: Efficient memory usage and packet generation

Speed can be configured with the `--rate` parameter:

```
# masscan 10.0.0.0/8 -p80 --rate 1000000
```

Sources: [README.md:5-7](), [README.md:301-311](), [README.md:462-489]()

## 2. Randomized Scanning

Masscan uses a sophisticated randomization system called BlackRock to generate non-sequential scanning patterns. This has several benefits including avoiding network congestion on target subnets and reducing the likelihood of triggering intrusion detection systems.

```mermaid
flowchart TB
    Index["Index i"] --> Encrypt["encrypt(i)"]
    Encrypt --> RandomIndex["Randomized Index x"]
    RandomIndex --> PickIP["pick(addresses, x / port_count)"]
    RandomIndex --> PickPort["pick(ports, x % port_count)"]
    PickIP --> Target["Target IP:Port"]
    PickPort --> Target
    
    subgraph "BlackRock System"
        Encrypt
        direction LR
        Seed["Scan Seed"] -.-> Encrypt
    end
    
    Target --> Probe["Generate & Send Probe"]
```

Randomization features:

- **BlackRock Algorithm**: Cryptographic-like randomization to distribute scan traffic evenly
- **Reproducible Scans**: Same seed produces identical scan order, allowing resumption
- **Sequential Indexing**: Internally uses a sequential index that is transformed into a random target

The randomization is controlled by the `--seed` parameter, which can be a specific number for reproducible scans or "time" (the default) for a different pattern each run.

Sources: [README.md:347-456](), [doc/masscan.8.markdown:112-118]()

## 3. Comprehensive Protocol Support

Masscan supports a wide range of network protocols for both port scanning and banner grabbing:

```mermaid
graph TD
    subgraph "Protocol Support"
        TCP["TCP SYN Scanning"]
        UDP["UDP Scanning"]
        SCTP["SCTP Scanning"]
        ICMP["ICMP Echo/Ping"]
        ARP["ARP Scanning"]
        IPProto["IP Protocol Scanning"]
    end
    
    subgraph "Banner Grabbing"
        HTTP["HTTP"]
        HTTPS["HTTPS/SSL"]
        SSH["SSH"]
        FTP["FTP"]
        SMTP["SMTP"]
        POP3["POP3"]
        IMAP4["IMAP4"]
        SMB["SMB v1/v2"]
        Telnet["Telnet"]
        RDP["RDP"]
        VNC["VNC"]
        Memcached["Memcached"]
    end
    
    TCP --> |"Enables"| HTTP
    TCP --> |"Enables"| HTTPS
    TCP --> |"Enables"| SSH
    TCP --> |"Enables"| FTP
    TCP --> |"Enables"| SMTP
    TCP --> |"Enables"| POP3
    TCP --> |"Enables"| IMAP4
    TCP --> |"Enables"| SMB
    TCP --> |"Enables"| Telnet
    TCP --> |"Enables"| RDP
    TCP --> |"Enables"| VNC
    TCP --> |"Enables"| Memcached
```

Protocol-related features:

- **TCP SYN Scanning**: Fast, stealth scanning of TCP ports
- **Multiple Scan Types**: Support for UDP, SCTP, ICMP, and ARP scanning
- **Banner Grabbing**: With the `--banners` option, masscan can complete connections and extract application banners
- **Protocol Detection**: Automated protocol detection for common services
- **Vulnerability Detection**: Built-in checks for vulnerabilities like Heartbleed, Ticketbleed, and POODLE

Banner grabbing example:

```
# masscan 10.0.0.0/8 -p80,443 --banners
```

Sources: [README.md:84-104](), [doc/masscan.8.markdown:36-38](), [src/masscan.h:105-114]()

## 4. Custom TCP/IP Stack

Masscan implements its own TCP/IP stack that operates independently of the operating system's network stack. This is crucial for both performance and functionality.

```mermaid
flowchart TB
    subgraph "Application Layer"
        Masscan["Masscan Application"]
        TCPStack["Custom TCP Stack"]
    end
    
    subgraph "Network Interface Layer"
        RawSock["Raw Socket Interface"]
        PcapAdapt["PCAP Adapter"]
        PFRingAdapt["PF_RING Adapter"]
    end
    
    subgraph "Hardware Layer"
        NIC["Network Interface Card"]
    end
    
    Masscan --> TCPStack
    TCPStack --> RawSock
    RawSock --> PcapAdapt
    RawSock --> PFRingAdapt
    PcapAdapt --> NIC
    PFRingAdapt --> NIC
```

Key TCP/IP stack features:

- **Independent Network Stack**: Bypasses the operating system's TCP/IP stack
- **Raw Socket Interface**: Direct control over packet formatting and transmission
- **Connection Tracking**: Maintains state for active connections during banner grabbing
- **High Connection Volume**: Capable of handling millions of concurrent TCP connections
- **RST Filtering**: Prevents OS interference with scanning connections
- **Configurable Parameters**: Control TTL, source port, and other packet fields

When using banner grabbing, special configuration is needed to prevent the local OS from interfering:

```
# iptables -A INPUT -p tcp --dport 61234 -j DROP
# masscan 10.0.0.0/8 -p80 --banners --adapter-port 61234
```

Sources: [README.md:105-172](), [README.md:417-437](), [doc/masscan.8.markdown:338-355]()

## 5. Flexible Output Formats

Masscan supports multiple output formats to facilitate integration with other tools and systems:

| Format | Description | Option |
|--------|-------------|--------|
| XML | Similar to Nmap XML format | `-oX <filename>` |
| JSON | JSON format for easy parsing | `-oJ <filename>` |
| Binary | Compact binary format for large scans | `-oB <filename>` |
| Grepable | Simple format for grep/awk/sed processing | `-oG <filename>` |
| List | Basic list with one host/port per line | `-oL <filename>` |
| Redis | Direct output to Redis database | `--redis-*` options |

Additional output features:

- **File Rotation**: Automatically rotate output files based on time or size
- **Append Mode**: Append to existing output files for resumed scans
- **Interactive Output**: Real-time display of results on the console
- **Configurable Fields**: Control what information is included in the output
- **Binary Format**: Space-efficient binary format that can be converted later

Example of using the binary format and later converting to XML:

```
# masscan 0.0.0.0/0 -p80 -oB scan.bin
# masscan --readscan scan.bin -oX scan.xml
```

Sources: [README.md:239-270](), [doc/masscan.8.markdown:232-257](), [src/masscan.h:49-66]()

## 6. Advanced Targeting and Control

Masscan provides sophisticated controls for targeting and scan management:

```mermaid
graph TD
    subgraph "Target Selection"
        IP["IP Ranges"]
        Ports["Port Ranges"]
        Exclude["Exclude Lists"]
    end
    
    subgraph "Scan Control"
        Shards["Sharding"]
        Resume["Resume Capability"]
        Rate["Rate Control"]
        Rotate["Output Rotation"]
    end
    
    IP --> Targets["Target Generation"]
    Ports --> Targets
    Exclude --> |"Filter"| Targets
    
    Targets --> Execution["Scan Execution"]
    Shards --> Execution
    Resume --> Execution
    Rate --> Execution
    
    Execution --> Output["Results"]
    Rotate --> Output
```

Key targeting and control features:

- **Target Specification**: Scan single IPs, ranges, or CIDR notation (IPv4 and IPv6)
- **Port Ranges**: Specify individual ports, ranges, or lists of both
- **Exclusion Lists**: Filter out specific addresses or ranges from the scan
- **Distributed Scanning**: Split scans across multiple instances using shards
- **Pause and Resume**: Interrupt scans and resume from the same point later
- **Banner Grabbing Timeouts**: Control connection timeouts for banner collection
- **Wait Times**: Specify how long to wait for responses after transmission completes

Examples of advanced targeting:

```
# Distributed scan (3 machines)
# Machine 1: masscan 0.0.0.0/0 -p80 --shard 1/3
# Machine 2: masscan 0.0.0.0/0 -p80 --shard 2/3
# Machine 3: masscan 0.0.0.0/0 -p80 --shard 3/3

# Resume scan after interruption 
# masscan --resume paused.conf
```

Sources: [README.md:175-236](), [doc/masscan.8.markdown:263-294](), [src/masscan.h:222-236]()

## 7. Cross-Platform Compatibility

Masscan is designed to work on multiple operating systems with minimal dependencies:

- **Linux**: Primary development platform, supports maximum performance
- **Windows**: Native support (Visual Studio project included)
- **macOS**: Supported through standard build process
- **FreeBSD**: Supported with minor adaptations
- **Embedded Systems**: Low resource requirements enable use on limited hardware

The core is written in standard C, ensuring broad compatibility and minimal dependencies. Performance varies by platform, with Linux generally providing the best scanning rates.

Sources: [README.md:492-501](), [README.md:29-61]()

## 8. Security Features

Masscan includes several security-focused features:

- **Vulnerability Checking**: Built-in checks for common vulnerabilities like Heartbleed, Ticketbleed and POODLE
- **Safe Code Practices**: Uses secure coding practices to prevent buffer overflows and other vulnerabilities
- **Regression Testing**: Automated testing to catch security issues before release
- **SSL Certificate Capture**: Can extract and analyze SSL certificates from HTTPS servers
- **Scriptable Security Checks**: Extensible framework for implementing custom security checks

Configuration options for security scanning:

```
# Check for Heartbleed vulnerability
# masscan 10.0.0.0/8 -p443 --heartbleed

# Check for POODLE vulnerability
# masscan 10.0.0.0/8 -p443 --vuln poodle
```

Sources: [README.md:502-512](), [src/masscan.h:195-208](), [VULNINFO.md:1-70]()

## 9. Integration and Configuration

Masscan provides multiple ways to configure and integrate with other systems:

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        CMD["Command Line Arguments"]
        ConfigFile["Configuration Files"]
        DefaultCfg["Default Configuration"]
    end
    
    subgraph "Integration Methods"
        OutputFmt["Multiple Output Formats"]
        Redis["Redis Integration"]
        BinaryRead["Binary Format Parsing"]
    end
    
    CMD --> Config["Configuration"]
    ConfigFile --> Config
    DefaultCfg --> Config
    
    Config --> Scan["Masscan Execution"]
    
    Scan --> Results["Scan Results"]
    Results --> OutputFmt
    OutputFmt --> Integration["System Integration"]
    Results --> Redis
    Redis --> Integration
    Results --> BinaryRead
    BinaryRead --> Integration
```

Key integration features:

- **Configuration Files**: Load settings from configuration files
- **Default Configuration**: System-wide defaults in `/etc/masscan/masscan.conf`
- **Echo Mode**: Generate a configuration file from command-line options
- **Redis Integration**: Direct output to Redis databases
- **PCAP Integration**: Read and write PCAP files
- **Nmap Compatibility**: Similar syntax to Nmap for easier adoption
- **Multiple Output Formats**: Various formats for integration with other tools

Configuration examples:

```
# Generate a configuration file
# masscan 10.0.0.0/8 -p80-443 --rate 1000 --echo > scan.conf

# Run from the configuration file
# masscan -c scan.conf
```

Sources: [README.md:76-82](), [README.md:297-320](), [doc/masscan.8.markdown:297-325]()

## Summary of Key Features

| Feature Category | Key Capabilities |
|------------------|-----------------|
| Performance | Up to 25 million packets/second, async design, PF_RING support |
| Scanning | TCP SYN, UDP, SCTP, ICMP, ARP, IPv4/IPv6 support |
| Randomization | BlackRock algorithm, reproducible scanning patterns |
| Custom Stack | User-mode TCP/IP, connection tracking, banner grabbing |
| Output | XML, JSON, Binary, Grepable, List formats, file rotation |
| Control | Sharding, pause/resume, exclusion lists, rate limiting |
| Security | Vulnerability checks, certificate analysis, safe code |
| Integration | Config files, Redis, multiple output formats, Nmap compatibility |

Masscan combines these features to provide a uniquely powerful network scanning tool that excels at Internet-scale scanning tasks while remaining flexible enough for targeted network assessments.

Sources: [README.md:3-24](), [src/masscan.h:20-496]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main-conf.c](src/main-conf.c)
- [src/main.c](src/main.c)
- [src/masscan.h](src/masscan.h)

</details>



This page describes the core architecture of Masscan, including its main components, thread model, and overall program flow. For information about specific scanning processes and algorithms, see [Scanning Process](#3).

Masscan is a high-speed port scanner designed to scan the entire Internet quickly. Its architecture is built around asynchronous scanning with separate transmit and receive threads, allowing it to achieve scan rates of millions of packets per second.

## Main Components Overview

The core architecture of Masscan consists of several key components that work together to perform scanning operations:

```mermaid
graph TD
    subgraph "Core Components"
        Config["Configuration System\n(struct Masscan)"]
        Main["Main Program Flow\n(main() → main_scan())"]
        ThreadModel["Thread Architecture\n(transmit/receive pairs)"]
        PktGen["Packet Generation\n(TemplateSet)"]
        BlackRock["Target Randomization\n(BlackRock algorithm)"]
    end
    
    subgraph "Network Components"
        NetIf["Network Interface Management"]
        RawSock["Raw Socket Interface"]
    end
    
    subgraph "Processing Components"
        Resp["Response Processing"]
        Banner["Banner System"]
        Output["Output System"]
    end
    
    Main --> Config
    Config --> ThreadModel
    ThreadModel --> PktGen
    ThreadModel --> BlackRock
    ThreadModel --> NetIf
    NetIf --> RawSock
    RawSock --> Resp
    Resp --> Banner
    Resp --> Output
```

Sources: [src/main.c:1-17](src/main.c:1-17), [src/masscan.h:98-495](src/masscan.h:98-495)

## Configuration System

At the heart of Masscan is its central configuration structure, `struct Masscan`, which holds all scan parameters and is initialized at startup. This structure is created by parsing command-line arguments and configuration files.

The configuration is initialized with defaults, then updated with values from:
1. System-wide configuration file (e.g., `/etc/masscan/masscan.conf` on Unix systems)
2. Command-line parameters
3. User-specified configuration files

```mermaid
classDiagram
    class Masscan {
        +enum Operation op
        +struct MassIP targets
        +struct MassIP exclude
        +double max_rate
        +unsigned retries
        +unsigned nic_count
        +uint64_t seed
        +struct OutputStuff output
        +boolean is_banners
        +boolean is_infinite
        +boolean is_offline
        +struct TemplateSet* pkt_template
    }
    
    class MassIP {
        +RangeList ipv4
        +Range6List ipv6
        +RangeList ports
    }
    
    class OutputStuff {
        +enum OutputFormat format
        +char filename[256]
        +boolean is_append
        +boolean is_show_open
        +boolean is_show_closed
    }
    
    Masscan --> MassIP : contains
    Masscan --> OutputStuff : contains
```

The `struct Masscan` contains all scan parameters including:
- Target specification (IP ranges and ports to scan)
- Exclude ranges (IP ranges to avoid scanning)
- Scan rate (packets per second)
- Output configuration
- Banner grabbing options
- Network adapter configuration

Once initialized, this structure is passed to various components as a read-only reference, ensuring thread safety.

Sources: [src/masscan.h:98-495](src/masscan.h:98-495), [src/main-conf.c:586-610](src/main-conf.c:586-610)

## Main Program Flow

The main program flow starts with the `main()` function and proceeds through initialization, scanning, and cleanup phases:

```mermaid
sequenceDiagram
    participant main as main()
    participant Config as masscan_command_line()
    participant DbFiles as masscan_load_database_files()
    participant Scan as main_scan()
    participant Thread as thread_pairs
    
    main->>main: Initialize environment
    main->>Config: Parse command-line args
    main->>DbFiles: Load payload/probe files
    main->>Scan: Start scanning operation
    
    Scan->>Scan: Initialize adapters
    Scan->>Scan: Create packet templates
    Scan->>Thread: Create transmit threads
    Scan->>Thread: Create receive threads
    
    Thread->>Thread: Execute scan operation
    Scan->>Scan: Monitor and report progress
    
    Thread-->>Scan: Signal completion
    Scan-->>main: Return scan results
    main->>main: Cleanup and exit
```

The main program flow consists of these key steps:

1. **Initialization**:
   - Parse command-line arguments
   - Load configuration files
   - Initialize network adapters
   - Set up packet templates
   
2. **Scanning**:
   - Create thread pairs (transmit/receive) for each adapter
   - Launch threads to perform the scan
   - Monitor progress and show status updates
   
3. **Completion**:
   - Wait for all threads to finish
   - Save state for resumable scans if interrupted
   - Clean up resources

Sources: [src/main.c:1564-1744](src/main.c:1564-1744), [src/main.c:1164-1557](src/main.c:1164-1557)

## Thread Architecture

Masscan uses a multi-threaded architecture with pairs of threads assigned to each network adapter:

```mermaid
graph TD
    subgraph "Thread Pair 1"
        TX1["Transmit Thread #1"]
        RX1["Receive Thread #1"]
    end
    
    subgraph "Thread Pair 2"
        TX2["Transmit Thread #2"]
        RX2["Receive Thread #2"]
    end
    
    Main["main_scan()"]
    NIC1["Network Adapter #1"]
    NIC2["Network Adapter #2"]
    
    Main --> TX1
    Main --> RX1
    Main --> TX2
    Main --> RX2
    
    TX1 --> NIC1
    NIC1 --> RX1
    TX2 --> NIC2
    NIC2 --> RX2
    
    Throttler1["Rate Limiter #1"]
    Throttler2["Rate Limiter #2"]
    
    TX1 --> Throttler1
    TX2 --> Throttler2
```

The thread architecture consists of these key components:

1. **ThreadPair Structure**:
   - Holds parameters for a transmit/receive thread pair
   - Contains adapter information, packet templates, and statistics
   - Provides synchronization between transmit and receive threads

2. **Transmit Thread**:
   - Sends probe packets at high speed (up to millions per second)
   - Uses BlackRock algorithm to randomize target selection
   - Rate-limited by the throttler component
   
3. **Receive Thread**:
   - Captures response packets asynchronously
   - Matches responses to original probes using SYN cookies
   - Processes banners and updates results

This asynchronous design allows Masscan to achieve very high scanning rates while efficiently processing responses.

Sources: [src/main.c:103-159](src/main.c:103-159), [src/main.c:204-499](src/main.c:204-499), [src/main.c:532-1123](src/main.c:532-1123)

## Packet Generation System

Masscan uses a template-based packet generation system to efficiently create probe packets:

```mermaid
graph TD
    TmplSet["TemplateSet"]
    TCP["TCP Template"]
    UDP["UDP Template"]
    ICMP["ICMP Template"]
    SCTP["SCTP Template"]
    ARP["ARP Template"]
    
    Generator["Packet Generator"]
    Target["Target Selection\n(IP/port)"]
    Cookie["SYN-Cookie Generation"]
    Packet["Final Probe Packet"]
    
    TmplSet --> TCP
    TmplSet --> UDP
    TmplSet --> ICMP
    TmplSet --> SCTP
    TmplSet --> ARP
    
    TCP --> Generator
    Target --> Generator
    Cookie --> Generator
    Generator --> Packet
```

The packet generation system works as follows:

1. **Template Initialization**:
   - Templates are created for each protocol (TCP, UDP, ICMP, etc.)
   - Templates contain the basic packet structure with placeholders
   
2. **Packet Customization**:
   - For each probe, the template is customized with:
     - Source/destination IP addresses and ports
     - SYN cookie value (for matching responses)
     - Protocol-specific options
   
3. **SYN Cookie Generation**:
   - A 32-bit cookie is generated for each packet
   - Used to match responses with original probes
   - Allows stateless operation (no need to store sent packet info)

This system allows Masscan to generate millions of packets per second with minimal overhead.

Sources: [src/main.c:1300-1310](src/main.c:1300-1310), [src/main.c:398-405](src/main.c:398-405)

## Target Randomization

Masscan uses the BlackRock algorithm for randomizing the scan order of targets:

```mermaid
graph TD
    Targets["Target Space\n(IPs × Ports)"]
    BlackRock["BlackRock Algorithm"]
    Index["Sequential Index"]
    RandomIndex["Randomized Index"]
    SelectedTarget["Selected Target\n(IP/Port)"]
    
    Targets --> BlackRock
    Index --> BlackRock
    BlackRock --> RandomIndex
    RandomIndex --> SelectedTarget
```

The target randomization works as follows:

1. **Target Space Creation**:
   - The total target space is calculated (# of IPs × # of ports)
   - This creates a range of indices from 0 to (range - 1)
   
2. **BlackRock Initialization**:
   - The BlackRock algorithm is initialized with the range and a seed
   - This creates a deterministic random permutation
   
3. **Target Selection**:
   - A sequential index is shuffled using BlackRock
   - The shuffled index is used to select the target IP and port
   - This ensures each target is scanned exactly once in a randomized order

The BlackRock algorithm allows for efficient sharding (distributing scans across multiple machines) while maintaining randomization.

Sources: [src/main.c:261-335](src/main.c:261-335)

## Response Processing

Masscan's response processing system matches incoming packets to original probes and extracts information:

```mermaid
graph TD
    Packet["Incoming Packet"]
    Preprocess["Preprocess Packet"]
    MatchProbe["Match to Original Probe\n(SYN Cookie)"]
    Protocol["Determine Protocol"]
    
    subgraph "Protocol Handlers"
        TCP["TCP Handler"]
        UDP["UDP Handler"]
        ICMP["ICMP Handler"]
        ARP["ARP Handler"]
        Banner["Banner Extraction"]
    end
    
    Result["Result Processing"]
    Output["Output System"]
    
    Packet --> Preprocess
    Preprocess --> MatchProbe
    MatchProbe --> Protocol
    
    Protocol --> TCP
    Protocol --> UDP
    Protocol --> ICMP
    Protocol --> ARP
    
    TCP --> Banner
    UDP --> Banner
    
    TCP --> Result
    UDP --> Result
    ICMP --> Result
    ARP --> Result
    Banner --> Result
    
    Result --> Output
```

The response processing system works as follows:

1. **Packet Reception**:
   - Raw packets are captured from the network adapter
   - Packets are preprocessed to extract header information
   
2. **Probe Matching**:
   - SYN cookies are extracted from responses
   - Cookies are used to match responses to original probes
   - This allows stateless operation without maintaining connection state
   
3. **Protocol Processing**:
   - Protocol-specific handlers process the packet
   - For banner grabbing, additional TCP handshaking may occur
   
4. **Result Processing**:
   - Open/closed port status is determined
   - Banners are extracted if enabled
   - Results are sent to the output system

This stateless design allows Masscan to process millions of responses efficiently.

Sources: [src/main.c:753-1102](src/main.c:753-1102)

## Banner System

When banner grabbing is enabled, Masscan maintains a lightweight TCP connection state to capture service banners:

```mermaid
graph TD
    SynAck["SYN-ACK Response"]
    TCB["TCP Control Block Creation"]
    Handshake["Complete TCP Handshake"]
    
    subgraph "Banner Processing"
        ReceiveData["Receive Application Data"]
        Parse["Protocol-Specific Parsing"]
        Extract["Extract Banner Information"]
    end
    
    Output["Output Results"]
    
    SynAck --> TCB
    TCB --> Handshake
    Handshake --> ReceiveData
    ReceiveData --> Parse
    Parse --> Extract
    Extract --> Output
```

The banner system works as follows:

1. **Connection Establishment**:
   - When a SYN-ACK is received, a TCP Control Block (TCB) is created
   - A full TCP handshake is completed to establish the connection
   
2. **Data Reception**:
   - Application data is received from the target service
   - Protocol-specific parsers process the data
   
3. **Banner Extraction**:
   - Service banners are extracted based on protocol rules
   - SSL certificates, HTTP headers, or other protocol-specific information is captured
   
4. **Result Output**:
   - Banner information is formatted and sent to the output system

The banner system maintains a minimal state for active connections and automatically times out inactive connections.

Sources: [src/main.c:598-735](src/main.c:598-735), [src/main.c:967-1019](src/main.c:967-1019)

## Summary

Masscan's core architecture is designed for high-speed, asynchronous network scanning with these key features:

1. **Centralized Configuration**: A unified configuration structure holds all scan parameters
2. **Thread Pairs**: Separate transmit and receive threads for each network adapter
3. **Template-Based Packet Generation**: Efficient generation of probe packets
4. **BlackRock Randomization**: Deterministic random permutation of targets
5. **Stateless Matching**: SYN cookies for matching responses without connection state
6. **Banner System**: Lightweight TCP state tracking for banner grabbing

This architecture allows Masscan to scan the entire Internet in under an hour on a fast network connection, making it one of the fastest port scanners available.

Sources: [src/main.c:1-17](src/main.c:1-17), [src/masscan.h:98-495](src/masscan.h:98-495)

---

# Page: Main Program Flow

# Main Program Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main-conf.c](src/main-conf.c)
- [src/main.c](src/main.c)
- [src/masscan.h](src/masscan.h)

</details>



This page documents the core execution flow of Masscan, from startup through configuration, scanning, and termination. It covers how the main components of the system initialize and interact during a typical scan operation. For information about specific configuration options, refer to [Configuration System](#2.2), and for more details on the packet transmission and reception architecture, see [Transmit and Receive Threads](#2.3).

## Program Initialization and Main Execution Flow

Masscan follows a logical progression from startup to scan completion:

```mermaid
flowchart TD
    Start["main()"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> LoadDB["Load Database Files"]
    LoadDB --> RawSockInit["Initialize Raw Sockets"]
    RawSockInit --> OptimizeTargets["Optimize Target Selection"]
    OptimizeTargets --> PerformOp["Perform Operation"]
    
    PerformOp --> |"Operation_Scan"| MainScan["main_scan()"]
    PerformOp --> |"Other Operations"| OtherOps["Other Operations"]
    
    MainScan --> InitAdapters["Initialize Network Adapters"]
    InitAdapters --> CreateTemplates["Create Packet Templates"]
    CreateTemplates --> LaunchThreads["Launch Tx/Rx Threads"]
    LaunchThreads --> MonitorProgress["Monitor Scan Progress"]
    MonitorProgress --> Cleanup["Cleanup and Exit"]
    
    OtherOps --> Cleanup
```

Sources: [src/main.c:1564-1704](), [src/main.c:1164-1557]()

### 1. Program Entry Point

The program begins execution in the `main()` function, where it initializes the `Masscan` structure that holds all configuration data, and prepares the system for scanning:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Config as "Configuration Functions"
    participant Init as "Initialization Functions"
    participant Scan as "main_scan()"
    
    Main->>Main: Initialize masscan structure
    Main->>Config: masscan_command_line(masscan, argc, argv)
    Main->>Config: masscan_load_database_files(masscan)
    Main->>Init: rawsock_init()
    Main->>Config: massip_apply_excludes()
    Main->>Config: massip_optimize()
    
    alt Scan Operation
        Main->>Scan: main_scan(masscan)
    else Other Operations
        Main->>Main: Handle other operations
    end
```

The `main()` function has several responsibilities:

1. Initialize the default configuration in the `Masscan` structure
2. Parse command-line arguments using `masscan_command_line()`
3. Load database files (nmap payloads, service probes, etc.)
4. Initialize raw socket capabilities
5. Apply exclude ranges to the targets
6. Optimize target selection for efficient scanning
7. Execute the appropriate operation based on user input

Sources: [src/main.c:1564-1704]()

### 2. Scan Initialization

When performing a scan (the default operation), the `main_scan()` function handles initializing the scan process:

```mermaid
flowchart TD
    MainScan["main_scan()"] --> CountTargets["Calculate Target Count"]
    CountTargets --> ValidateRange["Validate Range Size"]
    ValidateRange --> TrimPayloads["Trim Payloads to Target Ports"]
    TrimPayloads --> SetupThreads["Setup Thread Parameters"]
    
    SetupThreads --> ForEachAdapter["For Each Network Adapter"]
    ForEachAdapter --> InitAdapter["Initialize Adapter"]
    InitAdapter --> CreateTemplate["Create Packet Templates"]
    CreateTemplate --> SetupSignals["Setup Signal Handler"]
    
    SetupSignals --> LaunchThreads["Launch Transmit and Receive Threads"]
    LaunchThreads --> MonitorProgress["Monitor Scan Progress"]
    MonitorProgress --> |"Scan Complete"| CleanupResources["Cleanup Resources"]
    MonitorProgress --> |"Interrupted"| SaveState["Save Resume State"]
    SaveState --> CleanupResources
```

The `main_scan()` function performs several important initialization steps:

1. Calculate the number of IP addresses and ports to scan
2. Validate that the range size is within the 63-bit limit
3. Trim UDP payloads to only include those needed for target ports
4. Initialize adapter settings for each network interface
5. Create packet templates for each protocol
6. Set up signal handlers for graceful interruption

Sources: [src/main.c:1164-1242](), [src/main.c:1257-1341]()

### 3. Thread Launch and Monitoring

After initialization, the program launches transmit and receive threads for each network adapter:

```mermaid
sequenceDiagram
    participant MainScan as "main_scan()"
    participant TxThread as "transmit_thread()"
    participant RxThread as "receive_thread()"
    participant Status as "Status Updates"
    
    MainScan->>TxThread: Launch thread (pixie_begin_thread)
    MainScan->>RxThread: Launch thread (pixie_begin_thread)
    
    loop Monitor Progress
        MainScan->>Status: status_print()
        MainScan->>MainScan: Check for completion
        alt Scan Complete
            MainScan->>MainScan: Set is_tx_done flag
        else Interrupted
            MainScan->>MainScan: masscan_save_state()
        end
    end
    
    MainScan->>TxThread: Wait for completion
    MainScan->>RxThread: Wait for completion
    MainScan->>MainScan: status_finish()
```

The main scan process:

1. Launches one transmit thread and one receive thread per network adapter
2. Monitors scan progress and displays periodic status updates
3. Waits for threads to complete or for user interruption
4. Handles clean termination of all threads

Sources: [src/main.c:1375-1390](), [src/main.c:1396-1441](), [src/main.c:1459-1540]()

## Transmit Thread Operation

The transmit thread is responsible for sending probe packets at the configured rate:

```mermaid
flowchart TD
    TxStart["transmit_thread()"] --> InitRand["Initialize Randomizer"]
    InitRand --> CalcRange["Calculate Scan Range"]
    CalcRange --> MainLoop["Enter Main Loop"]
    
    MainLoop --> GetBatch["Get Batch Size from Throttler"]
    GetBatch --> FlushPending["Flush Pending Packets"]
    FlushPending --> PacketLoop["For Each Packet in Batch"]
    
    PacketLoop --> RandomizeTarget["Randomize Target Selection"]
    RandomizeTarget --> CreateProbe["Create Probe Packet"]
    CreateProbe --> SendProbe["Send Probe Packet"]
    SendProbe --> IncrementIndex["Increment Target Index"]
    IncrementIndex --> PacketLoop
    
    PacketLoop --> |"Batch Complete"| UpdateProgress["Update Progress Index"]
    UpdateProgress --> |"Continue"| MainLoop
    UpdateProgress --> |"Scan Complete"| FlushFinal["Flush Final Packets"]
    UpdateProgress --> |"Interrupted"| FlushFinal
    
    FlushFinal --> WaitReceive["Wait for Receive Thread"]
    WaitReceive --> Exit["Exit Thread"]
```

The transmit thread (`transmit_thread()`) performs these key operations:

1. Initialize the throttler to control packet transmission rate
2. Set up the BlackRock randomizer for shuffling target order
3. Calculate start and end indexes for this thread's portion of the scan
4. Enter main loop where it:
   - Gets batch size from throttler based on configured rate
   - Flushes any pending packets from other threads
   - For each packet in the batch:
     - Randomizes target selection using BlackRock
     - Creates appropriate probe packet (IPv4/IPv6)
     - Sends the packet
     - Updates progress counters
   - Updates progress index for status reporting
5. Once complete, flushes any remaining packets and waits for receive thread

Sources: [src/main.c:203-499]()

## Receive Thread Operation

The receive thread processes incoming responses to the probes:

```mermaid
flowchart TD
    RxStart["receive_thread()"] --> InitOutput["Initialize Output"]
    InitOutput --> InitDedup["Initialize Deduplication"]
    InitDedup --> InitTCP["Initialize TCP Connection Table"]
    InitTCP --> MainLoop["Enter Main Loop"]
    
    MainLoop --> ReceivePacket["Receive Packet"]
    ReceivePacket --> ProcessTimeouts["Process TCP Timeouts"]
    ProcessTimeouts --> PreProcess["Preprocess Frame"]
    
    PreProcess --> |"Protocol Handler"| HandleProtocol{"Protocol Type"}
    HandleProtocol --> |"ARP"| HandleARP["Process ARP"]
    HandleProtocol --> |"ICMP"| HandleICMP["Process ICMP"]
    HandleProtocol --> |"UDP"| HandleUDP["Process UDP"]
    HandleProtocol --> |"TCP"| HandleTCP["Process TCP"]
    HandleProtocol --> |"Other"| HandleOther["Process Other"]
    
    HandleTCP --> CheckSYNACK{"Is SYN-ACK?"}
    CheckSYNACK --> |"Yes"| VerifyCookie["Verify SYN Cookie"]
    VerifyCookie --> CheckDuplicate["Check for Duplicate"]
    CheckDuplicate --> ReportOpen["Report Open Port"]
    ReportOpen --> SendRST["Send RST Packet"]
    
    HandleTCP --> ProcessTCB["Process TCP Control Block"]
    
    HandleARP --> MainLoop
    HandleICMP --> MainLoop
    HandleUDP --> MainLoop
    HandleOther --> MainLoop
    SendRST --> MainLoop
    ProcessTCB --> MainLoop
    
    MainLoop --> |"Scan Complete"| CleanupResources["Cleanup Resources"]
    CleanupResources --> Exit["Exit Thread"]
```

The receive thread (`receive_thread()`) performs these key operations:

1. Initialize output module for reporting results
2. Set up deduplication table to avoid duplicate results
3. Initialize TCP connection table for banner grabbing (if enabled)
4. Enter main loop where it:
   - Receives packets from the network
   - Processes any TCP connection timeouts
   - Preprocesses the packet to identify protocol and fields
   - Handles the packet based on protocol type:
     - ARP responses (for ARP scans)
     - ICMP messages
     - UDP responses
     - TCP responses (most common for port scanning)
     - Other protocol responses
   - For TCP SYN-ACK packets:
     - Verifies the SYN cookie
     - Checks for duplicates
     - Reports open ports
     - Sends RST to close connection (unless banner grabbing)
   - For banner grabbing:
     - Manages TCP connections
     - Processes protocol data
     - Extracts and reports banners
5. Once complete, cleans up resources and exits

Sources: [src/main.c:532-1123]()

## Signal Handling and Graceful Termination

Masscan handles interruption signals (Ctrl+C) to provide graceful termination:

```mermaid
flowchart TD
    Signal["SIGINT (Ctrl+C)"] --> Handler["control_c_handler()"]
    
    Handler --> FirstPress{"First Press?"}
    FirstPress --> |"Yes"| SetTxDone["Set is_tx_done flag"]
    FirstPress --> |"No"| SetRxDone["Set is_rx_done flag"]
    
    SetTxDone --> WaitThreads["Wait for thread completion"]
    SetRxDone --> ForcedExit["Force immediate exit"]
    
    WaitThreads --> CheckCompletion{"RX Thread Done?"}
    CheckCompletion --> |"Yes"| CleanExit["Clean Exit"]
    CheckCompletion --> |"No"| WaitThreads
```

The signal handling mechanism:

1. On first Ctrl+C, sets `is_tx_done` flag to stop transmitting new packets
2. Waits for existing responses to arrive (configurable timeout)
3. On second Ctrl+C, sets `is_rx_done` flag to exit immediately
4. `main_scan()` detects these flags and performs cleanup accordingly

Sources: [src/main.c:1131-1153]()

## Key Data Structures

The program flow revolves around several key data structures:

### Main Masscan Structure

The `Masscan` structure (defined in `masscan.h`) holds all configuration data and is the central repository of information for all threads:

```mermaid
classDiagram
    class Masscan {
        +enum Operation op
        +struct MassIP targets
        +struct MassIP exclude
        +double max_rate
        +unsigned retries
        +nic[8] network_adapters
        +uint64_t seed
        +struct OutputStuff output
        +unsigned wait
        +struct resume
        +struct shard
    }
    
    class ThreadPair {
        +const Masscan* masscan
        +Adapter* adapter
        +stack_t* stack
        +unsigned nic_index
        +TemplateSet tmplset[1]
        +volatile uint64_t my_index
    }
    
    Masscan "1" --> "*" ThreadPair : used by
```

The ThreadPair structure connects the main configuration to individual transmit/receive thread pairs:

1. It contains a pointer to the global Masscan structure
2. Each pair is associated with one network adapter
3. Contains the packet templates for the specific adapter
4. Tracks scanning progress via the `my_index` counter

Sources: [src/masscan.h:98-495](), [src/main.c:103-159]()

## Complete Program Flow Overview

Putting everything together, this diagram shows the complete program flow from start to finish:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant MainScan as "main_scan()"
    participant TxThread as "transmit_thread()"
    participant RxThread as "receive_thread()"
    participant Signal as "Signal Handler"
    
    Main->>Main: Initialize masscan structure
    Main->>Main: Parse command line
    Main->>Main: Load databases
    Main->>Main: Initialize raw sockets
    Main->>Main: Apply excludes
    Main->>Main: Optimize targets
    
    Main->>MainScan: main_scan(masscan)
    
    MainScan->>MainScan: Calculate target count
    MainScan->>MainScan: Validate range size
    MainScan->>MainScan: Trim payloads
    
    loop For each adapter
        MainScan->>MainScan: Initialize adapter
        MainScan->>MainScan: Create packet templates
        MainScan->>TxThread: Launch transmit thread
        MainScan->>RxThread: Launch receive thread
    end
    
    MainScan->>MainScan: Register signal handler
    
    par Transmit Thread
        TxThread->>TxThread: Initialize randomizer
        TxThread->>TxThread: Calculate scan range
        loop Until complete or interrupted
            TxThread->>TxThread: Get batch from throttler
            TxThread->>TxThread: Send probe packets
            TxThread->>TxThread: Update progress
        end
        TxThread->>TxThread: Flush remaining packets
        TxThread->>TxThread: Set done_transmitting flag
    and Receive Thread
        RxThread->>RxThread: Initialize output
        RxThread->>RxThread: Initialize deduplication
        RxThread->>RxThread: Initialize TCP connections
        loop Until complete or interrupted
            RxThread->>RxThread: Receive packet
            RxThread->>RxThread: Process timeouts
            RxThread->>RxThread: Preprocess frame
            RxThread->>RxThread: Handle by protocol
            RxThread->>RxThread: Report results
        end
        RxThread->>RxThread: Cleanup resources
        RxThread->>RxThread: Set done_receiving flag
    and Main Thread
        loop Until scan complete
            MainScan->>MainScan: Monitor progress
            MainScan->>MainScan: Print status updates
        end
    and Signal Handler
        Signal->>Signal: On SIGINT
        Signal->>Signal: Set is_tx_done flag
        Signal->>Signal: On second SIGINT
        Signal->>Signal: Set is_rx_done flag
    end
    
    MainScan->>MainScan: Wait for threads to exit
    MainScan->>MainScan: Save state if interrupted
    MainScan->>MainScan: Cleanup resources
    MainScan->>Main: Return status
    
    Main->>Main: Exit
```

This diagram illustrates:

1. The initialization sequence in `main()` 
2. The scan setup in `main_scan()`
3. The parallel execution of transmit and receive threads
4. The monitoring done by the main thread
5. Signal handling for interruption
6. Final cleanup and exit

Sources: [src/main.c:1564-1704](), [src/main.c:1164-1557](), [src/main.c:203-499](), [src/main.c:532-1123](), [src/main.c:1131-1153]()

## Summary

The main program flow in Masscan follows a logical progression from configuration loading to multi-threaded scanning:

1. **Initialization**: Parse configuration, load databases, and set up the scanning environment
2. **Adaptation**: Configure each network adapter for scanning
3. **Execution**: Launch transmit and receive threads for each adapter
4. **Monitoring**: Track scan progress and display status updates
5. **Completion**: Wait for threads to finish or handle interruption
6. **Cleanup**: Save state if needed and free resources

This architecture allows Masscan to efficiently scan large IP ranges by using asynchronous transmit and receive threads with minimal coordination, allowing for extremely high scanning rates while maintaining accuracy through techniques like SYN cookies.

Sources: [src/main.c](), [src/masscan.h]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/masscan.8](doc/masscan.8)
- [doc/masscan.8.markdown](doc/masscan.8.markdown)
- [src/main-conf.c](src/main-conf.c)
- [src/main.c](src/main.c)
- [src/masscan.h](src/masscan.h)

</details>



The Configuration System in masscan manages how scan parameters are specified, loaded, and utilized throughout the scanning process. It provides multiple ways for users to configure scan behavior, including command-line arguments, configuration files, and default settings. This page explains how configuration works in masscan, how to set parameters via different methods, and the underlying mechanisms that process these configurations.

For information about the main program flow, see [Main Program Flow](#2.1). For details about how scan targets are managed, see [IP and Port Range Management](#3.1).

## Configuration Overview

The masscan Configuration System has several key components:

1. **Parameter Specification** - Ways to provide configuration (command-line, config files)
2. **Parameter Parsing** - Conversion of text parameters into program settings
3. **Configuration Structure** - The `struct Masscan` that holds all settings
4. **Configuration Persistence** - Saving/loading configuration state (for resume capability)

The configuration system follows a hierarchical precedence where command-line parameters override configuration file settings, which override built-in defaults.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        cmdline["Command-line Arguments"]
        configfile["Configuration Files"]
        defaults["Built-in Defaults"]
        resume["Resume State File"]
    end

    subgraph "Processing Layer"
        cmdparse["Command-line Parser"]
        fileparse["Config File Parser"]
        params["Parameter Processing"]
    end

    subgraph "Storage"
        masscan["struct Masscan\nConfiguration"]
    end

    cmdline --> cmdparse
    configfile --> fileparse
    resume --> fileparse
    fileparse --> params
    cmdparse --> params
    defaults --> params
    params --> masscan
```

Sources: [src/main-conf.c:1-13](), [src/masscan.h:98-495]()

## Configuration Methods

Masscan provides three primary methods to specify configuration parameters:

### Command-line Arguments

Command-line arguments offer the most direct way to configure masscan. These arguments override any settings in configuration files.

Example:
```
masscan 10.0.0.0/8 -p80,443 --rate=1000 --banners
```

### Configuration Files

Configuration files allow storing settings in a text file for reuse and better organization. These files can be specified with the `-c` or `--conf` parameter.

Example configuration file content:
```
# targets
range = 10.0.0.0/8
ports = 80,443
rate = 1000
banners = true
```

The configuration file uses the same parameter names as the command-line but without the `--` prefix and with an `=` sign between name and value.

### Built-in Defaults

When no explicit configuration is provided, masscan uses sensible defaults. By default, masscan reads system-wide settings from `/etc/masscan/masscan.conf` if it exists.

### Resume Files

When a scan is interrupted (e.g., with Ctrl+C), masscan saves the current state to `paused.conf`. This file can be used to resume the scan:

```
masscan --resume paused.conf
```

Sources: [src/main-conf.c:67-85](), [doc/masscan.8.markdown:297-325]()

## Configuration Structure

All configuration parameters are stored in the `struct Masscan` defined in `masscan.h`. This comprehensive structure holds every aspect of the scan configuration.

```mermaid
classDiagram
    class Masscan {
        +enum Operation op
        +scan_type
        +unsigned top_ports
        +struct MassIP targets
        +struct MassIP exclude
        +struct RangeList banner_types
        +double max_rate
        +unsigned retries
        +struct nic[8]
        +struct OutputStuff output
        +struct TemplateSet* pkt_template
        +uint64_t seed
        +bool is_banners
        +bool is_offline
        +bool is_infinite
        +bool is_heartbleed
        +bool wait
        +unsigned tcp_connection_timeout
    }
    
    class MassIP {
        +RangeList ipv4
        +Range6List ipv6
    }
    
    class OutputStuff {
        +enum OutputFormat format
        +char filename[256]
        +unsigned is_append
        +struct rotate
        +bool is_status_ndjson
        +bool is_show_open
        +bool is_show_closed
        +bool is_interactive
    }
    
    class nic {
        +char ifname[256]
        +struct stack_src_t src
        +macaddress_t source_mac
        +macaddress_t router_mac_ipv4
        +macaddress_t router_mac_ipv6
        +unsigned vlan_id
    }
    
    Masscan --> MassIP : "targets"
    Masscan --> MassIP : "exclude"
    Masscan --> OutputStuff : "output"
```

Sources: [src/masscan.h:98-495]()

## Configuration Processing

When masscan starts, it processes configuration in the following order:

1. Initialize default values
2. Read system-wide configuration file (`/etc/masscan/masscan.conf`)
3. Process command-line arguments
4. Validate and normalize configuration values

This process is primarily handled by functions in `main-conf.c`.

```mermaid
sequenceDiagram
    participant main as "main()"
    participant confread as "masscan_read_config_file()"
    participant cmdline as "masscan_command_line()"
    participant setparam as "masscan_set_parameter()"
    participant parsers as "Parameter Parsers"
    
    main->>main: Initialize defaults
    main->>confread: Read system config (/etc/masscan/masscan.conf)
    confread->>setparam: Set each parameter from file
    main->>cmdline: Process command-line args
    cmdline->>setparam: Set parameters from command-line
    setparam->>parsers: Parse parameter values
    note over parsers: parseInt()<br>parseBoolean()<br>parseTime()<br>parseSize()
    main->>main: Validate configuration
```

Sources: [src/main-conf.c:67-85](), [src/main-conf.c:522-524](), [src/main-conf.c:574-810]()

## Key Configuration Parameters

Masscan's configuration parameters can be grouped into several categories:

| Category | Example Parameters | Description |
|----------|-------------------|-------------|
| Targets | `range`, `ports`, `exclude` | Define what to scan |
| Scan Behavior | `rate`, `retries`, `banners` | Define how to scan |
| Network | `adapter`, `adapter-ip`, `router-mac` | Define network settings |
| Output | `output-format`, `output-filename`, `open-only` | Define how to present results |
| Performance | `max-rate`, `wait`, `connection-timeout` | Control scan performance |
| Advanced | `seed`, `blackrock-rounds`, `shard` | Fine-tune scan behavior |

Each parameter in the configuration file corresponds to a field in the `struct Masscan`.

Sources: [src/masscan.h:98-495](), [doc/masscan.8.markdown:16-240]()

## Parameter Types and Parsing

Masscan supports various parameter types with specialized parsing:

1. **Integer Values** - Parsed using `parseInt()` 
2. **Boolean Values** - Parsed using `parseBoolean()` which supports multiple formats:
   - "0"/"1"
   - "enable"/"disable", "enabled"/"disabled"
   - "true"/"false"
   - "yes"/"no", "on"/"off"
3. **Time Values** - Parsed using `parseTime()` which understands:
   - Integer seconds
   - Units like "hourly", "daily", "5days", "10-months" 
4. **Size Values** - Parsed using `parseSize()` which understands:
   - Raw bytes
   - Units like "kilo", "mega", "giga", "tera"
5. **IP Ranges** - Parsed as individual IPs, CIDR notation, or ranges
6. **Port Ranges** - Parsed as individual ports or ranges with protocol specifiers

```mermaid
flowchart TD
    subgraph "Parameter Types"
        int["Integer Values"]
        bool["Boolean Values"]
        time["Time Values"]
        size["Size Values"]
        iprange["IP Ranges"]
        portrange["Port Ranges"]
    end
    
    subgraph "Parser Functions"
        parseint["parseInt()"]
        parsebool["parseBoolean()"]
        parsetime["parseTime()"]
        parsesize["parseSize()"]
        parseip["range_parse_ipv4()"]
        parseport["rangelist_parse_ports()"]
    end
    
    int --> parseint
    bool --> parsebool
    time --> parsetime
    size --> parsesize
    iprange --> parseip
    portrange --> parseport
    
    subgraph "Configuration Storage"
        masscanstruct["struct Masscan"]
    end
    
    parseint --> masscanstruct
    parsebool --> masscanstruct
    parsetime --> masscanstruct
    parsesize --> masscanstruct
    parseip --> masscanstruct
    parseport --> masscanstruct
```

Sources: [src/main-conf.c:574-584](), [src/main-conf.c:655-697](), [src/main-conf.c:710-762](), [src/main-conf.c:768-810]()

## Configuration File Format

The configuration file uses a simple format with parameters and values separated by an equals sign (`=`). Comments begin with a hash (`#`).

Example:
```
# Target specification
range = 10.0.0.0/8,192.168.0.0/16
ports = 80,443,8080-8090

# Scan behavior
rate = 1000
banners = true

# Adapter configuration
adapter = eth0
adapter-ip = 192.168.1.100
```

Parameter names in configuration files are the same as command-line options without the leading dashes.

Sources: [doc/masscan.8.markdown:297-325]()

## Resume Capability

Masscan can save its state when interrupted and resume scanning later. This is implemented through:

1. Signal handling to catch interrupts
2. `masscan_save_state()` function that saves configuration to `paused.conf`
3. `--resume` option to continue from saved state

When using `--resume`, masscan automatically enables certain options like `--append-output` to ensure proper continuation.

```mermaid
flowchart TD
    scan["Scanning Process"] --> interrupt["User Interrupt (Ctrl+C)"]
    interrupt --> savstate["masscan_save_state()"]
    savstate --> conffile["paused.conf"]
    conffile --> resume["masscan --resume paused.conf"]
    resume --> scan
```

Sources: [src/main-conf.c:392-415](), [doc/masscan.8.markdown:326-337]()

## Configuration Echo

Masscan can output its current configuration using the `--echo` option. This is useful for:

1. Generating a template configuration file
2. Verifying effective configuration settings
3. Creating a snapshot of settings for documentation

The `masscan_echo()` function handles this by writing all configuration parameters to a file or standard output.

Sources: [src/main-conf.c:292-388](), [src/main-conf.c:544-547]()

## Special Configuration Cases

### Sharding

Masscan supports distributing scans across multiple instances using `--shard` options. This is implemented by modifying the scan pattern based on shard parameters.

Example:
```
masscan 0.0.0.0/0 -p80 --shard 1/3  # First machine scans 1/3 of addresses
masscan 0.0.0.0/0 -p80 --shard 2/3  # Second machine scans 1/3 of addresses
masscan 0.0.0.0/0 -p80 --shard 3/3  # Third machine scans 1/3 of addresses
```

### Multiple Network Adapters

Masscan can use multiple network adapters through array-indexed configuration:

```
adapter[0] = eth0
adapter-ip[0] = 192.168.1.100
adapter[1] = eth1
adapter-ip[1] = 10.0.0.1
```

Sources: [src/main-conf.c:292-303](), [doc/masscan.8.markdown:179-184]()

## Integration with Other Systems

The Configuration System interfaces with several other components in masscan:

1. **Main Program Flow** - Receives configuration to guide scanning
2. **IP/Port Range Management** - Gets target information from configuration
3. **Packet Template System** - Uses configuration for packet creation
4. **BlackRock Randomizer** - Takes seed value from configuration
5. **Output System** - Uses output configuration settings

```mermaid
flowchart TD
    subgraph "Configuration System"
        config["struct Masscan Configuration"]
    end
    
    subgraph "Core Components"
        main["Main Program Flow"]
        ipranges["IP Range Management"]
        templsys["Packet Template System"]
        blackrock["BlackRock Randomizer"]
        output["Output System"]
    end
    
    config --> main
    config --> ipranges
    config --> templsys
    config --> blackrock
    config --> output
```

Sources: [src/main.c:107-107](), [src/main.c:210-210]()

## Common Use Cases

### Basic Configuration File

```
# Basic scan configuration
range = 10.0.0.0/8
ports = 80,443
rate = 1000
output-format = json
output-filename = scan-results.json
```

### Resumable Configuration

```
# Resumable scan
range = 0.0.0.0/0
ports = 0-65535
rate = 10000000
output-filename = internet-scan.xml
resume-index = 0
resume-count = 100000000
```

### Distributed Scanning Configuration

```
# For machine 1
range = 0.0.0.0/0
ports = 80,443
shard = 1/5

# For machine 2
range = 0.0.0.0/0
ports = 80,443
shard = 2/5
```

Sources: [doc/masscan.8.markdown:367-408]()

---

# Page: Transmit and Receive Threads

# Transmit and Receive Threads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main-conf.c](src/main-conf.c)
- [src/main.c](src/main.c)
- [src/masscan-version.h](src/masscan-version.h)
- [src/stack-tcp-api.h](src/stack-tcp-api.h)
- [src/stack-tcp-app.c](src/stack-tcp-app.c)
- [src/stack-tcp-core.c](src/stack-tcp-core.c)
- [src/unusedparm.h](src/unusedparm.h)
- [src/util-errormsg.c](src/util-errormsg.c)

</details>



## Purpose and Scope

This document details the design and implementation of masscan's asynchronous transmit and receive threads, which are fundamental to the scanner's high-speed performance. These threads operate independently to achieve the scanner's primary function: sending out probe packets and processing responses at rates of millions of packets per second.

For information about packet templates used by these threads, see [Packet Templates](#3.3). For details on the network interface implementation, see [Network Interface Management](#4).

## Overview

Masscan achieves its high-speed scanning through a distinctive architecture that separates packet transmission from reception, allowing both operations to proceed independently and asynchronously. Each network adapter configured for use by masscan has a dedicated pair of threads:

1. **Transmit Thread** - Generates and sends TCP SYN packets (or other probe types) to target IP/port combinations
2. **Receive Thread** - Captures and processes responses without requiring correlation with the transmit thread

```mermaid
graph TD
    subgraph "Thread Pair"
        TxT["Transmit Thread"]
        RxT["Receive Thread"]
    end

    subgraph "Shared Resources"
        Config["Scan Configuration"]
        Adapter["Network Adapter"]
        tmplset["Packet Templates"]
        throttle["Rate Limiter"]
    end

    TxT -->|"Sends Probes"| Network((Network))
    Network -->|"Returns Responses"| RxT
    
    Config --> TxT
    Config --> RxT
    Adapter --> TxT
    Adapter --> RxT
    tmplset --> TxT
    tmplset --> RxT
    throttle --> TxT
    
    RxT -->|"Processes Banners\nReports Results"| Output[("Output System")]

    class TxT,RxT emphasis;
```

Sources: [src/main.c:100-159]()(Thread pair structure), [src/main.c:204-499]()(Transmit thread), [src/main.c:532-1400]()(Receive thread)

## Thread Pair Architecture

Each network adapter used by masscan has an associated thread pair. These pairs operate independently of each other, allowing the scanner to utilize multiple network interfaces simultaneously for increased performance.

### ThreadPair Structure

The thread pairs share data through the `ThreadPair` structure:

```mermaid
classDiagram
    class ThreadPair {
        +const struct Masscan* masscan
        +struct Adapter* adapter
        +struct stack_t* stack
        +unsigned nic_index
        +volatile uint64_t my_index
        +struct TemplateSet tmplset[1]
        +struct stack_src_t _src_
        +macaddress_t source_mac
        +macaddress_t router_mac_ipv4
        +macaddress_t router_mac_ipv6
        +unsigned done_transmitting
        +unsigned done_receiving
        +struct Throttler throttler[1]
        +uint64_t* total_synacks
        +uint64_t* total_tcbs 
        +uint64_t* total_syns
        +size_t thread_handle_xmit
        +size_t thread_handle_recv
    }
```

This structure contains shared resources like:

1. Scan configuration (`masscan`)
2. Network adapter information (`adapter`)
3. Packet templates (`tmplset`)
4. IP/MAC source information (`_src_`, `source_mac`, etc.)
5. Rate limiter (`throttler`)
6. Statistics counters (`total_syns`, `total_synacks`, etc.)

Sources: [src/main.c:100-159]()

## Transmit Thread Implementation

The transmit thread is implemented in the `transmit_thread()` function and is responsible for sending probe packets at high rates.

### Main Transmit Loop Logic

```mermaid
flowchart TD
    start["Start Transmit Thread"] --> init["Initialize Variables\nPrepare Rate Limiter"]
    init --> main_loop["Main Scanning Loop"]
    
    main_loop --> batch["Calculate Batch Size\nBased on Rate Limit"]
    batch --> flush["Flush Queued Banner Packets"]
    
    flush --> pick["Pick Next Target\n(Using BlackRock)"]
    pick --> packet["Generate Probe Packet\n(SYN with Cookie)"]
    packet --> send["Send Packet"]
    
    send --> check_end{"All Targets\nScanned?"}
    check_end -->|"No"| batch
    check_end -->|"Yes"| finish["Flush Remaining Packets\nWait for Receive Thread"]
    
    finish --> end["End Thread"]

    class main_loop,pick,packet,send emphasis;
```

Sources: [src/main.c:204-499]()

### Key Aspects of the Transmit Thread

1. **Target Randomization**: Uses the BlackRock algorithm to shuffle targets, ensuring scans appear random to network defenses while maintaining deterministic order ([src/main.c:334-335]()).

2. **Rate Limiting**: Controls transmission speed through the throttler subsystem, supporting rates from a few packets per second to millions per second ([src/main.c:289-290]()).

3. **SYN Cookie**: Embeds a unique cookie in each SYN packet that allows the receive thread to match responses without maintaining state information ([src/main.c:348-349](), [src/main.c:389-390]()).

4. **Batch Processing**: Transmits packets in batches for improved efficiency at high rates ([src/main.c:312-426]()).

5. **Resume Support**: Tracks current scan progress to support pausing and resuming scans ([src/main.c:431-432]()).

6. **IPv4/IPv6 Support**: Handles both IPv4 and IPv6 target generation ([src/main.c:336-406]()).

Sources: [src/main.c:204-499]()

## Receive Thread Implementation

The receive thread, implemented in the `receive_thread()` function, processes incoming packets without direct coordination with the transmit thread.

### Receive Thread Flow

```mermaid
flowchart TD
    start["Start Receive Thread"] --> init["Initialize:\n- Output System\n- Dedup Table\n- TCP Connection Table"]
    
    init --> main_loop["Main Loop"]
    
    main_loop --> recv["Receive Raw Packet"]
    recv --> preprocess["Preprocess Packet\n(Extract Headers)"]
    
    preprocess --> verify{"Verify Packet\n(SYN Cookie)"}
    verify -->|"Invalid"| main_loop
    
    verify -->|"Valid"| check_type{"Packet Type?"}
    
    check_type -->|"TCP SYN-ACK"| report_port["Report Open Port"]
    check_type -->|"Banner Data"| process_banner["Process Banner Data"]
    
    report_port --> main_loop
    process_banner --> main_loop
    
    main_loop --> check_done{"Is Scan Done?"}
    check_done -->|"No"| main_loop
    check_done -->|"Yes"| end["End Thread"]

    class recv,preprocess,verify emphasis;
```

Sources: [src/main.c:532-1400]()

### Key Aspects of the Receive Thread

1. **Stateless Correlation**: Uses SYN cookies to match responses with transmitted probes without maintaining connection state ([src/main.c:916-936]()).

2. **Deduplication**: Filters duplicate responses to avoid reporting the same result multiple times ([src/main.c:599]()).

3. **Protocol Processing**: When banner grabbing is enabled, processes application protocols through the Banner1 subsystem ([src/main.c:126-130]() in stack-tcp-app.c).

4. **TCP State Management**: For banner grabbing, maintains a TCP connection table that tracks established connections ([src/main.c:611-620](), [src/stack-tcp-core.c:651-700]()).

5. **Output Formatting**: Sends results to the configured output format (XML, JSON, etc.) ([src/main.c:593]()).

Sources: [src/main.c:532-1400](), [src/stack-tcp-app.c:42-218]()

## Thread Synchronization and Communication

Although the transmit and receive threads operate largely independently, they do share some state and coordinate in limited ways:

1. **Thread Completion**: The transmit thread waits for the receive thread to complete before exiting, ensuring all responses are processed ([src/main.c:470-494]()).

2. **Banner Packet Handling**: The transmit thread may send packets generated by the receive thread's banner grabbing process ([src/main.c:298-299]()).

3. **Shared Counters**: Both threads update shared statistics counters for monitoring scan progress ([src/main.c:237-239](), [src/main.c:556-562]()).

4. **Global Exit Flags**: Global flags (`is_tx_done` and `is_rx_done`) coordinate shutdown between threads ([src/main.c:92-93]()).

Sources: [src/main.c:92-93](), [src/main.c:470-494]()

## TCP Connection Management for Banner Grabbing

When banner grabbing is enabled, the receive thread maintains TCP connections to perform application protocol analysis:

```mermaid
stateDiagram-v2
    [*] --> SYN_SENT: Send SYN
    SYN_SENT --> ESTABLISHED_RECV: Receive SYN-ACK
    SYN_SENT --> ESTABLISHED_SEND: Timeout/No Response
    
    ESTABLISHED_RECV --> CLOSE_WAIT: Receive FIN
    ESTABLISHED_RECV --> [*]: Timeout
    
    ESTABLISHED_SEND --> ESTABLISHED_RECV: Payload Received
    ESTABLISHED_SEND --> FIN_WAIT1_SEND: Close Connection
    ESTABLISHED_SEND --> [*]: Timeout
    
    FIN_WAIT1_SEND --> FIN_WAIT2: ACK Received
    FIN_WAIT1_SEND --> CLOSING: FIN Received
    
    CLOSE_WAIT --> LAST_ACK: Send FIN
    LAST_ACK --> [*]: ACK Received
    
    FIN_WAIT2 --> TIME_WAIT: FIN Received
    CLOSING --> TIME_WAIT: ACK Received
    
    TIME_WAIT --> [*]: Timeout
```

Sources: [src/stack-tcp-core.c:1-183](), [src/stack-tcp-core.c:199-238]()

### TCP Control Block Structure

For each TCP connection, a TCB (TCP Control Block) maintains state:

```mermaid
classDiagram
    class TCP_Control_Block {
        +ipaddress ip_me
        +ipaddress ip_them
        +unsigned short port_me
        +unsigned short port_them
        +uint32_t seqno_me
        +uint32_t seqno_them
        +uint32_t ackno_me
        +uint32_t ackno_them
        +unsigned tcpstate
        +struct BannerOutput banout
        +struct StreamState banner1_state
    }
```

Sources: [src/stack-tcp-core.c:109-166]()

### Application Protocol State Machine

The TCP stack integrates with an application-layer state machine for banner grabbing:

```mermaid
stateDiagram-v2
    [*] --> App_Connect: Start Connection
    App_Connect --> App_ReceiveHello: Connected (Wait for server hello)
    App_Connect --> App_SendFirst: Connected (Skip wait, send first)
    
    App_ReceiveHello --> App_ReceiveNext: Received Data
    App_ReceiveHello --> App_SendFirst: Timeout (No server hello)
    
    App_SendFirst --> App_SendNext: Send Data
    App_SendNext --> App_ReceiveNext: Data Sent
    
    App_ReceiveNext --> App_ReceiveNext: Receive More Data
    App_ReceiveNext --> App_SendNext: Protocol Requires Response
    App_ReceiveNext --> [*]: Connection Closed
```

Sources: [src/stack-tcp-app.c:11-18](), [src/stack-tcp-app.c:42-218]()

## Performance Considerations

Several design aspects enable masscan's high-speed performance:

1. **Asynchronous Operation**: By separating packet transmission from reception, the scanner can achieve maximum throughput without waiting for responses.

2. **SYN Cookie Technique**: Eliminates the need to store state for each probe sent, significantly reducing memory usage even at high rates.

3. **Batch Processing**: Packets are processed in batches at high rates to reduce per-packet overhead.

4. **Rate Control**: The throttler subsystem precisely controls packet transmission rates, from a few packets per second to millions.

5. **CPU Affinity**: Receive threads are assigned to odd-numbered CPU cores, while transmit threads use even-numbered cores, to balance the load ([src/main.c:568-577]()).

Sources: [src/main.c:289-299](), [src/main.c:568-577]()

## Thread Creation and Initialization

Threads are created during the scanner initialization process. Each network adapter gets a dedicated thread pair:

```mermaid
graph TD
    subgraph "Main Process"
        main["main()"]
        transmit_init["Initialize Thread Pairs"]
        create_threads["Create Transmit and Receive Threads"]
    end
    
    main --> transmit_init
    transmit_init --> create_threads
    
    create_threads --> tx1["Transmit Thread 1"]
    create_threads --> rx1["Receive Thread 1"]
    create_threads --> tx2["Transmit Thread 2"]
    create_threads --> rx2["Receive Thread 2"]
    
    subgraph "Thread Pairs"
        tx1 --- rx1
        tx2 --- rx2
    end
    
    tx1 & tx2 -->|"Send Packets"| net[("Network")]
    net -->|"Receive Packets"| rx1 & rx2
```

Each thread is provided with a ThreadPair structure containing shared configuration and state.

Sources: [src/main.c:100-159]()

---

# Page: Scanning Process

# Scanning Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crypto-blackrock2.c](src/crypto-blackrock2.c)
- [src/crypto-lcg.c](src/crypto-lcg.c)
- [src/main-conf.c](src/main-conf.c)
- [src/main-listscan.c](src/main-listscan.c)
- [src/main.c](src/main.c)
- [src/misc-rstfilter.c](src/misc-rstfilter.c)
- [src/syn-cookie.c](src/syn-cookie.c)
- [src/syn-cookie.h](src/syn-cookie.h)
- [src/templ-pkt.c](src/templ-pkt.c)
- [src/templ-pkt.h](src/templ-pkt.h)
- [xcode4/masscan.xcodeproj/project.pbxproj](xcode4/masscan.xcodeproj/project.pbxproj)

</details>



This page explains how masscan selects targets and transmits probe packets during a scan. The scanning process is one of the core mechanisms that allows masscan to achieve its high-speed scanning capabilities through careful target selection, efficient packet generation, and asynchronous transmission.

For details about the network interface management, see [Network Interface Management](#4), and for banner grabbing once responses are received, see [Banner Grabbing and Protocol Parsing](#5).

## Overview of the Scanning Process

Masscan's scanning process follows a simple but effective workflow:

```mermaid
flowchart TD
    A["Calculate Scan Range"]
    B["Initialize BlackRock Shuffler"]
    C["Enter Scanning Loop"]
    D["Shuffle Index to Random Target"]
    E["Pick IP and Port from Target"]
    F["Generate Probe Packet"]
    G["Send Packet"]
    H["Increment to Next Target"]
    I["All Targets Scanned?"]
    
    A --> B --> C --> D --> E --> F --> G --> H --> I
    I -- "No" --> D
    I -- "Yes" --> J["End Scan"]

    style C fill:#f9f,stroke:#333,stroke-width:1px
    style D fill:#f9f,stroke:#333,stroke-width:1px
    style I fill:#f9f,stroke:#333,stroke-width:1px
```

The scanning process begins by calculating the total space of IP address and port combinations to be scanned. It then uses a deterministic pseudo-random algorithm called BlackRock to shuffle through this space, ensuring that targets are probed in a random-looking but repeatable order. For each target, masscan generates an appropriate probe packet and transmits it at a controlled rate.

Sources: [src/main.c:204-499](), [src/main-listscan.c:7-72]()

## Target Selection and Randomization

### Range Calculation

The first step in the scanning process is calculating the total range of targets to scan. This is determined by:

```
Range = (Number of IP addresses) × (Number of ports)
```

For example, if scanning 10.0.0.0/24 (256 IP addresses) on ports 80 and 443 (2 ports), the total range is 512 targets.

```mermaid
graph TD
    subgraph "Range Calculation"
        A["IP Ranges"] --> C["Count IPs"]
        B["Port Ranges"] --> D["Count Ports"]
        C --> E["Calculate Total Range"]
        D --> E
        E --> F["range = count_ipv4 * count_ports + count_ipv6 * count_ports"]
    end
```

For IPv6 scanning, the range also includes IPv6 addresses × ports, keeping them in the same range space.

Sources: [src/main.c:258-261]()

### BlackRock Shuffling Algorithm

After determining the range, masscan initializes a BlackRock shuffler, which provides a way to deterministically randomize the targets. This ensures:

1. All targets are scanned exactly once
2. Targets appear to be selected randomly
3. The scan pattern is deterministic based on a seed

The BlackRock algorithm creates a bijection (one-to-one mapping) between sequential indices and pseudo-random targets:

```mermaid
flowchart LR
    subgraph "Sequential Indices"
        I1["0"]
        I2["1"]
        I3["2"]
        I4["..."]
        I5["range-1"]
    end
    
    subgraph "BlackRock Shuffler"
        BR["blackrock_shuffle()"]
    end
    
    subgraph "Randomized Targets"
        T1["Target A"]
        T2["Target B"]
        T3["Target C"]
        T4["..."]
        T5["Target Z"]
    end
    
    I1 --> BR --> T3
    I2 --> BR --> T1
    I3 --> BR --> T5
    I4 --> BR --> T4
    I5 --> BR --> T2
```

The key benefit of this approach is that targets are scanned in a random-looking order, which helps distribute load across networks and avoid triggering rate limiting or intrusion detection systems.

Sources: [src/main.c:334](), [src/crypto-blackrock.c:254-283]()

## Packet Creation Process

### Packet Templates

Rather than building packets from scratch for each target, masscan uses a template system. Default templates are defined for different protocols (TCP, UDP, SCTP, ICMP, ARP) with placeholders for fields that change per target.

When scanning a specific target, masscan only needs to modify a few fields in the template:
- Source IP address and port
- Destination IP address and port
- Sequence numbers
- Checksums

```mermaid
graph TD
    subgraph "Packet Template System"
        T["TemplateSet with Protocol Templates"] --> P["Copy Template for Target"]
        P --> M["Modify Target-Specific Fields"]
        M --> C["Calculate Checksums"]
        C --> F["Final Probe Packet"]
    end
```

This approach significantly reduces the overhead of packet creation, allowing for much higher transmission rates.

Sources: [src/templ-pkt.c:30-176](), [src/templ-pkt.c:352-369]()

### SYN Cookies

A key challenge in high-speed asynchronous scanning is matching responses with the original probes. Masscan addresses this with SYN cookies:

```mermaid
flowchart TD
    subgraph "SYN Cookie Generation"
        IP1["Source IP/Port"]
        IP2["Destination IP/Port"]
        E["Entropy Seed"]
        IP1 --> H["SipHash-2-4 Algorithm"]
        IP2 --> H
        E --> H
        H --> C["Cookie Value"]
        C --> S["Store in Sequence Number Field"]
    end
```

The SYN cookie is a cryptographic hash of the connection tuple (source IP, source port, destination IP, destination port) combined with a secret key. This cookie is embedded in the TCP sequence number, allowing the receive thread to match responses to the original probe without maintaining connection state.

Sources: [src/syn-cookie.c:116-130](), [src/main.c:389-390]()

## Transmission Process

### Rate Limiting

To control bandwidth usage and avoid overwhelming target networks, masscan implements rate limiting through a throttler system:

```mermaid
flowchart TD
    subgraph "Rate Limiting"
        R["Desired Rate (max_rate)"] --> T["Throttler"]
        T --> B["Calculate Batch Size"]
        B --> S["Sleep if Ahead of Schedule"]
        S --> P["Transmit Packets"]
    end
```

For high rates, masscan processes packets in batches rather than throttling each individual packet, which would introduce too much overhead.

Sources: [src/main.c:249](), [src/main.c:289]()

### Packet Transmission

The actual transmission process integrates all the components discussed above:

```mermaid
flowchart TD
    subgraph "Transmission Loop"
        A["Get Next Target Index"] --> B["Shuffle Index with BlackRock"]
        B --> C["Select IP and Port from Target Space"]
        C --> D["Generate SYN Cookie"]
        D --> E["Fill Packet Template"]
        E --> F["Send Packet"]
        F --> G["Rate Limit if Needed"]
        G --> H["Increment to Next Target"]
    end
```

For each target in the scanning space:
1. The index is transformed using BlackRock to get a pseudo-random target
2. The IP address and port are determined from the target ranges
3. A SYN cookie is generated to track the connection
4. The packet template is populated with target-specific information
5. The packet is transmitted

Sources: [src/main.c:312-411]()

## Parallel Scanning Architecture

Masscan achieves high performance through parallel scanning with separate transmit and receive threads:

```mermaid
graph TB
    subgraph "Parallel Scanning Architecture"
        direction TB
        subgraph "Scan Configuration"
            C["Parse Configuration"]
            I["Initialize Adapters"]
            T["Create Templates"]
        end
        
        subgraph "Thread Pairs per NIC"
            subgraph "Transmit Thread"
                B["BlackRock Shuffler"]
                P["Packet Generation"]
                S["Send Probes"]
            end
            
            subgraph "Receive Thread"
                R["Receive Responses"]
                M["Match via SYN Cookies"]
                O["Output Results"]
            end
        end
        
        C --> I --> T
        T --> B
        B --> P --> S
        R --> M --> O
    end
```

This architecture allows masscan to:
1. Utilize multiple network interfaces simultaneously
2. Process incoming responses independently of outgoing probes
3. Scale linearly with additional cores/NICs
4. Maintain high performance even at millions of packets per second

Each network interface has a dedicated pair of transmit and receive threads. The transmit thread sends probe packets while the receive thread captures and processes responses.

Sources: [src/main.c:100-159](), [src/main.c:204-205](), [src/main.c:532-533]()

## Resumable Scanning

One of masscan's key features is the ability to pause and resume scans. This is possible because:

1. The scanning order is deterministic based on the seed
2. The current progress is tracked by a monotonically increasing index

If a scan is interrupted, masscan can save its state (the current index) and resume from that point later:

```mermaid
flowchart LR
    subgraph "Resumable Scanning"
        S["Scan Start: start = resume.index"] --> P["Progress: current index"]
        P --> I["Interruption: save current index"]
        I --> R["Resume: start = saved index"]
        R --> C["Continue Scanning"]
    end
```

This feature is particularly valuable for large-scale scans that may take hours or days to complete.

Sources: [src/main.c:269-273](), [src/main-conf.c:392-415]()

## IPv4 vs IPv6 Scanning

Masscan handles both IPv4 and IPv6 targets within the same scanning engine:

```mermaid
flowchart TD
    subgraph "Target Selection"
        I["Shuffled Index"] --> R{"Index < range_ipv6?"}
        R -- "Yes" --> IPv6["Select IPv6 Target"]
        R -- "No" --> IPv4["Select IPv4 Target"]
        IPv6 --> S["Send IPv6 Probe"]
        IPv4 --> T["Send IPv4 Probe"]
    end
```

Lower indices in the range select targets from IPv6 ranges, while higher indices select from IPv4 ranges. This allows seamless scanning of mixed IPv4 and IPv6 networks.

Sources: [src/main.c:336-370]()

## Summary

Masscan's scanning process achieves high performance and scalability through:

1. Efficient target randomization with BlackRock algorithm
2. Template-based packet generation
3. SYN cookies for stateless tracking
4. Parallel transmission and reception
5. Effective rate control

These techniques combine to create a scanner capable of covering the entire Internet in minutes while maintaining accuracy and control.

Sources: [src/main.c:204-499](), [src/crypto-blackrock.c:254-283](), [src/syn-cookie.c:116-130](), [src/templ-pkt.c:30-176]()

---

# Page: IP and Port Range Management

# IP and Port Range Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/masscan.h](src/masscan.h)
- [src/massip-addr.c](src/massip-addr.c)
- [src/massip-addr.h](src/massip-addr.h)
- [src/massip-rangesv4.c](src/massip-rangesv4.c)
- [src/massip-rangesv4.h](src/massip-rangesv4.h)
- [src/proto-ftp.c](src/proto-ftp.c)
- [src/proto-mc.c](src/proto-mc.c)
- [src/stack-tcp-app.h](src/stack-tcp-app.h)
- [src/util-errormsg.h](src/util-errormsg.h)

</details>



This document describes how Masscan manages IP addresses and port ranges for scanning. The Range Management system is a core component of Masscan that handles parsing, storing, manipulating, and selecting from ranges of IP addresses and ports. This system is fundamental to Masscan's efficiency when handling large-scale scans across millions of addresses and ports.

For information about the randomization algorithm that determines the scanning order of these addresses, see [Target Randomization (BlackRock)](#3.2).

## Overview

The IP and Port Range Management system provides the infrastructure to:

1. Parse IP and port ranges from user input in various formats (CIDR, ranges, individual addresses)
2. Store these ranges efficiently in memory
3. Handle exclusions by removing specified ranges from the target list
4. Optimize range representation for fast random access during scanning
5. Select targets efficiently during the scanning process

```mermaid
flowchart TD
    subgraph "Range Management System"
        direction TB
        A["User Input"] --> B["Range Parsing"]
        B --> C["Range Storage"]
        D["Exclusions"] --> E["Range Exclusion"]
        C --> E
        E --> F["Range Optimization"]
        F --> G["Target Selection"]
    end

    subgraph "Scanning Process"
        H["BlackRock Randomizer"] --> I["Packet Generation"]
        G --> H
    end

    style A stroke-width:1px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
    style H stroke-width:1px
    style I stroke-width:1px
```

Sources: [src/massip-rangesv4.c:2-27](), [src/massip-rangesv4.h:7-15]()

## Core Data Structures

### Range Structure

The fundamental building block is the `Range` structure, which represents a continuous range of values (either IP addresses or ports):

```mermaid
classDiagram
    class Range {
        +unsigned begin
        +unsigned end
    }
    note for Range "end is inclusive"
```

Ranges are inclusive, meaning both the beginning and ending values are part of the range. For example, a range with `begin=10` and `end=20` includes all integers from 10 to 20 inclusive.

Sources: [src/massip-rangesv4.h:10-14]()

### RangeList Structure

Multiple ranges are managed through the `RangeList` structure:

```mermaid
classDiagram
    class RangeList {
        +Range* list
        +unsigned count
        +unsigned max
        +unsigned* picker
        +unsigned is_sorted
    }
    
    RangeList "1" *-- "*" Range : contains
```

The `RangeList` structure contains:
- A dynamically allocated array of `Range` structures
- A count of how many ranges are currently in the list
- The maximum capacity of the list
- A "picker" array for optimized target selection (used for binary search)
- A flag indicating if the list is sorted

Sources: [src/massip-rangesv4.h:61-68]()

### Integration in Masscan Structure

The IP and port ranges are integrated into the main `Masscan` structure:

```mermaid
classDiagram
    class Masscan {
        +MassIP targets
        +MassIP exclude
        +RangeList banner_types
        ...
    }
    
    class MassIP {
        +RangeList ipv4
        +Range6List ipv6
    }
    
    Masscan "1" *-- "1" MassIP : targets
    Masscan "1" *-- "1" MassIP : exclude
    Masscan "1" *-- "1" RangeList : banner_types
    MassIP "1" *-- "1" RangeList : ipv4
```

The `Masscan` structure contains separate fields for target IP ranges and IP ranges to exclude from scanning.

Sources: [src/masscan.h:155-165]()

## Range Parsing

Masscan accepts IP addresses and ports in various formats:

### IP Address Format Parsing

The system can parse IP addresses in several formats:
- Individual addresses: `192.168.1.1`
- CIDR notation: `192.168.1.0/24`
- Range notation: `192.168.1.0-192.168.1.255`

This parsing is handled by the `range_parse_ipv4()` function:

```mermaid
flowchart TD
    A["Input String"] --> B{"Format?"}
    B -->|"Individual IP"| C["Single Address Range"]
    B -->|"CIDR notation"| D["Calculate Range from Prefix"]
    B -->|"Range notation"| E["Parse Begin-End Range"]
    C --> F["Return Range"]
    D --> F
    E --> F
```

Sources: [src/massip-rangesv4.c:532-636]()

### Port Range Parsing

Port ranges are stored in the same `RangeList` structure but are differentiated by adding an offset to the port number:

```c
void rangelist_add_range_tcp(struct RangeList *targets, unsigned begin, unsigned end) {
    rangelist_add_range(targets, Templ_TCP + begin, Templ_TCP + end);
}

void rangelist_add_range_udp(struct RangeList *targets, unsigned begin, unsigned end) {
    rangelist_add_range(targets, Templ_UDP + begin, Templ_UDP + end);
}
```

This allows the system to use the same range management code for both IP addresses and ports.

Sources: [src/massip-rangesv4.c:346-362]()

## Range Management Operations

### Adding Ranges

Ranges are added to a `RangeList` using the `rangelist_add_range()` function:

```mermaid
flowchart TD
    A["rangelist_add_range(list, begin, end)"] --> B{"Empty list?"}
    B -->|"Yes"| C["Add range directly"]
    B -->|"No"| D{"Overlaps with last range?"}
    D -->|"Yes"| E["Combine with last range"]
    D -->|"No"| F["Append new range"]
    E --> G["Mark as unsorted"]
    F --> G
```

When adding a range that overlaps with the last range in the list, the function optimizes by combining them rather than adding a new range. This is an important optimization for sequential parsing of addresses.

Sources: [src/massip-rangesv4.c:309-344]()

### Sorting and Combining Ranges

The `rangelist_sort()` function sorts the ranges and combines overlapping ones:

```mermaid
flowchart TD
    A["rangelist_sort(list)"] --> B{"Already sorted?"}
    B -->|"Yes"| Z["Return"]
    B -->|"No"| C["Sort using qsort()"]
    C --> D["Create new empty list"]
    D --> E["Add each range to new list"]
    E --> F["Replace original list with new list"]
    F --> G["Mark as sorted"]
```

This operation is crucial for efficient storage and lookup. When multiple overlapping ranges are added separately, sorting combines them into a minimal set of non-overlapping ranges.

Sources: [src/massip-rangesv4.c:257-304]()

### Applying Exclusions

The `rangelist_exclude()` function removes ranges from the target list based on an exclusion list:

```mermaid
flowchart TD
    A["rangelist_exclude(targets, excludes)"] --> B["Sort both lists"]
    B --> C["Create new empty list"]
    C --> D["For each target range"]
    D --> E["For each exclude range that could overlap"]
    E --> F{"Does exclude overlap?"}
    F -->|"No"| G["Move to next exclude"]
    F -->|"Yes"| H["Apply exclude to target range"]
    H --> I{"Target range still valid?"}
    I -->|"Yes"| J["Add to new list"]
    I -->|"No"| K["Skip range"]
    G --> L{"More excludes?"}
    J --> L
    K --> L
    L -->|"Yes"| E
    L -->|"No"| M{"More targets?"}
    M -->|"Yes"| D
    M -->|"No"| N["Replace original list with new list"]
    N --> O["Sort result"]
```

This uses an optimized algorithm with O(n + m) complexity, where n is the number of target ranges and m is the number of exclusion ranges. The algorithm carefully handles cases where an exclusion range:
- Completely overlaps a target range (remove the target)
- Overlaps the beginning of a target range (adjust the beginning)
- Overlaps the end of a target range (adjust the end)
- Is in the middle of a target range (split into two ranges)

Sources: [src/massip-rangesv4.c:729-788]()

## Target Selection

The system provides efficient ways to select targets from the range list:

### Range Counting

The `rangelist_count()` function calculates the total number of addresses/ports in the range list:

```c
uint64_t
rangelist_count(const struct RangeList *targets)
{
    unsigned i;
    uint64_t result = 0;

    for (i=0; i<targets->count; i++) {
        result += (uint64_t)targets->list[i].end - (uint64_t)targets->list[i].begin + 1UL;
    }

    return result;
}
```

This is used to determine the total number of targets to be scanned.

Sources: [src/massip-rangesv4.c:797-808]()

### Optimized Selection

The `rangelist_optimize()` function prepares the range list for efficient target selection:

```mermaid
flowchart TD
    A["rangelist_optimize(list)"] --> B["Sort if not sorted"]
    B --> C["Create picker array"]
    C --> D["Pre-calculate cumulative counts"]
    D --> E["Store in picker array"]
```

This optimization creates a "picker" array that allows `rangelist_pick()` to use binary search for efficient target selection, which is crucial for scanning large ranges.

Sources: [src/massip-rangesv4.c:883-908]()

### Target Picking

The `rangelist_pick()` function selects a specific address/port from the range list given an index:

```mermaid
flowchart TD
    A["rangelist_pick(list, index)"] --> B{"Is picker array available?"}
    B -->|"No"| C["Use linear search"]
    B -->|"Yes"| D["Use binary search"]
    D --> E["Find range containing index"]
    E --> F["Calculate specific address within range"]
    C --> F
```

This function is a fundamental part of Masscan's design, as it allows the program to enumerate all targets using a monotonically increasing index while the targets themselves can be in non-contiguous ranges.

Sources: [src/massip-rangesv4.h:181-182](), [src/massip-rangesv4.c:838-873]()

## CIDR Range Handling

The system includes specialized functions for working with CIDR notation:

### Finding CIDR Ranges

The `range_first_cidr()` function finds the first CIDR range (which can be expressed with a prefix) within a given range:

```mermaid
flowchart TD
    A["range_first_cidr(range, prefix_bits)"] --> B["Count trailing zeros"]
    B --> C["Find largest CIDR that fits"]
    C --> D["Calculate prefix bits"]
    D --> E["Return CIDR range"]
```

This function is useful for decomposing larger ranges into CIDR blocks, which can be more efficiently processed or displayed.

Sources: [src/massip-rangesv4.c:81-121]()

### Testing for CIDR Compatibility

The `range_is_cidr()` function checks if a range can be expressed in CIDR notation:

```c
bool
range_is_cidr(const struct Range range, unsigned *prefix_bits) {
    struct Range out = range_first_cidr(range, prefix_bits);
    if (out.begin == range.begin && out.end == range.end)
        return true;
    else {
        if (prefix_bits != NULL)
            *prefix_bits = 0xFFFFFFFF;
        return false;
    }
}
```

This is used to determine if a range can be more concisely represented using CIDR notation.

Sources: [src/massip-rangesv4.c:123-133]()

## Performance Considerations

The Range Management system is designed with performance in mind:

1. **Efficient Storage**: Overlapping ranges are combined to minimize memory usage.
2. **Fast Lookup**: Binary search is used for target selection when the list is optimized.
3. **Optimized Exclusion**: The exclusion algorithm has O(n + m) complexity, making it efficient even with large numbers of exclusions.
4. **Pre-processing**: Exclusions are applied during initialization rather than checking each target during scanning.

These optimizations allow Masscan to handle massive scans efficiently. For example, on a fast server with 7 million input ranges/addresses and 5000 exclude ranges/addresses, it takes less than 3 seconds to process everything before starting the scan.

Sources: [src/massip-rangesv4.c:2-27]()

## Integration with the Scanning Process

The Range Management system is tightly integrated with the scanning process:

```mermaid
flowchart TD
    A["User Configuration"] --> B["Parse Ranges"]
    B --> C["Apply Exclusions"]
    C --> D["Optimize Range Lists"]
    D --> E["Calculate Total Target Count"]
    E --> F["Initialize Transmit Thread"]
    F --> G["BlackRock Randomization"]
    G --> H["rangelist_pick() for each target"]
    H --> I["Generate and Send Packets"]
```

During scanning, the BlackRock algorithm (see [Target Randomization](#3.2)) generates a pseudo-random index, which is passed to `rangelist_pick()` to select the actual target. This enables Masscan to scan targets in a random order while still efficiently managing the target address space.

Sources: [src/massip-rangesv4.h:180-182]()

## Conclusion

Masscan's IP and Port Range Management system provides an efficient foundation for large-scale scanning. By representing targets as ranges rather than individual addresses, applying exclusions during preprocessing, and optimizing for fast target selection, the system enables Masscan to scan massive address spaces with minimal overhead.

---

# Page: Target Randomization (BlackRock)

# Target Randomization (BlackRock)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [src/crypto-blackrock2.c](src/crypto-blackrock2.c)
- [src/crypto-lcg.c](src/crypto-lcg.c)
- [src/main-listscan.c](src/main-listscan.c)
- [src/misc-rstfilter.c](src/misc-rstfilter.c)
- [src/syn-cookie.c](src/syn-cookie.c)
- [src/syn-cookie.h](src/syn-cookie.h)

</details>



## Purpose and Overview

The BlackRock algorithm is a cryptographic shuffling mechanism that enables Masscan to randomize the order in which it scans targets. This randomization is crucial because it prevents overwhelming target networks while still maintaining high-speed scanning capabilities. BlackRock provides a deterministic, one-to-one mapping that efficiently converts sequential scan indices into pseudo-random targets without requiring storage of the entire randomized sequence.

For information about how IP ranges themselves are managed, see [IP and Port Range Management](#3.1).

## Key Concepts and Importance

BlackRock solves a fundamental challenge in high-speed Internet scanning: how to scan targets in a random order while maintaining deterministic behavior and minimal memory usage. This is critical for several reasons:

1. **Network safety**: Randomizing targets prevents flooding specific network segments, which could trigger defensive responses or cause network degradation.

2. **Resumable scans**: The deterministic nature of BlackRock allows scans to be paused and resumed from any point.

3. **Scan sharding**: Multiple machines can divide the scan workload without overlap or requiring central coordination.

4. **Memory efficiency**: The algorithm works without storing the entire randomized sequence, making it suitable for scanning billions of addresses.

```mermaid
flowchart LR
    subgraph "BlackRock Benefits"
        direction TB
        B1["Network Safety"]
        B2["Resumable Scans"]
        B3["Scan Sharding"]
        B4["Memory Efficiency"]
    end
    
    subgraph "Without Randomization"
        direction TB
        P1["Sequential Scanning"]
        P2["Target Network Overwhelmed"]
        P3["Defensive Measures Triggered"]
        P1 --> P2 --> P3
    end
    
    subgraph "With BlackRock"
        direction TB
        S1["Randomized Scanning"]
        S2["Distributed Load"]
        S3["Smooth Scanning"]
        S1 --> S2 --> S3
    end
```

Sources: [README.md:300-310](), [README.md:345-445]()

## Algorithm Design

BlackRock uses a block cipher-like structure to transform sequential indices into randomly distributed values within a given range. It operates similar to a Feistel network with a structure inspired by DES (Data Encryption Standard).

### Core Mechanism

The algorithm works by:

1. Breaking the range into approximately square root-sized dimensions (a × b)
2. Using a round function (similar to DES) to mix the bits
3. Converting sequential indices into pseudo-random values within the same range
4. Ensuring every index maps uniquely to exactly one output (perfect shuffle)

```mermaid
flowchart TB
    Start["Sequential Index i"] --> Split["Split into L and R parts"]
    Split --> Loop["For each round"]
    Loop --> Mix["Mix R using round function"]
    Mix --> Add["L = L + f(R)"]
    Add --> Swap["Swap L and R"]
    Swap --> CheckRound{"Last Round?"}
    CheckRound -- "No" --> Loop
    CheckRound -- "Yes" --> Join["Join parts into result"]
    Join --> Check{"Result < range?"}
    Check -- "Yes" --> Output["Output randomized value"]
    Check -- "No" --> Loop
```

Sources: [src/crypto-blackrock2.c:412-425](), [README.md:347-395]()

### Implementation Structure

BlackRock is initialized with parameters that define the range and randomization properties:

```mermaid
classDiagram
    class BlackRock {
        +uint64_t range
        +uint64_t a
        +uint64_t a_bits
        +uint64_t a_mask
        +uint64_t b
        +uint64_t b_bits
        +uint64_t b_mask
        +unsigned rounds
        +uint64_t seed
    }
    
    class BlackRockOperations {
        +blackrock2_init()
        +blackrock2_shuffle()
        +blackrock2_unshuffle()
    }
    
    BlackRockOperations -- BlackRock : operates on
```

Sources: [src/crypto-blackrock2.c:254-283]()

## Integration with Masscan

BlackRock is tightly integrated into Masscan's scanning process. It acts as the bridge between sequential operation and randomized probing of targets.

### Initialization and Usage Flow

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant BR as "BlackRock"
    participant IPRange as "IP Range Management"
    participant TX as "Transmit Thread"
    
    Main->>IPRange: Calculate total range of targets
    Main->>BR: Initialize with range and seed
    
    loop For each index in range
        Main->>BR: blackrock2_shuffle(index)
        BR-->>Main: randomized index
        Main->>IPRange: Pick target from randomized index
        IPRange-->>Main: IP address and port
        Main->>TX: Send probe to target
    end
```

Sources: [src/main-listscan.c:7-67]()

### Integration Example

In the main scanning loop, BlackRock is used to convert sequential indices into randomized targets:

```mermaid
flowchart LR
    subgraph "Scan Process"
        direction TB
        Init["Initialize BlackRock"]
        Range["Calculate Target Range"]
        Loop["For each index i"]
        Shuffle["blackrock_shuffle(i)"]
        Pick["massip_pick(targets, shuffled_index)"]
        Probe["Send probe packet"]
        
        Init --> Range --> Loop --> Shuffle --> Pick --> Probe
        Probe --> |"Next i"| Loop
    end
```

Sources: [src/main-listscan.c:27-65]()

## Implementation Details

### BlackRock Initialization

The initialization process involves calculating optimal parameters for the range to be randomized:

```
void blackrock2_init(struct BlackRock *br, uint64_t range, uint64_t seed, unsigned rounds)
```

1. Calculate dimensions `a` and `b` close to the square root of the range
2. Set up bit masks and bit counts for efficient operations
3. Store the seed and number of rounds for the randomization

Sources: [src/crypto-blackrock2.c:254-283]()

### Shuffle and Unshuffle Functions

The core functions that perform the randomization:

```
uint64_t blackrock2_shuffle(const struct BlackRock *br, uint64_t m)
uint64_t blackrock2_unshuffle(const struct BlackRock *br, uint64_t m)
```

These functions map an index to a randomized value and back. The shuffle function uses a Feistel network with multiple rounds of mixing.

Sources: [src/crypto-blackrock2.c:415-439]()

### Round Function

The encryption relies on a mixing function that uses S-boxes (substitution boxes) similar to DES:

```
static inline uint64_t ROUND(uint64_t r, uint64_t R, uint64_t seed)
```

This function creates cryptographic diffusion by applying non-linear transformations to the input.

Sources: [src/crypto-blackrock2.c:290-334]()

## Usage Examples

### In List Scan Mode

In the `main_listscan` function, BlackRock is used to generate a random ordering of targets:

```c
blackrock_init(&blackrock, range, seed, masscan->blackrock_rounds);

for (i=start; i<end; ) {
    uint64_t xXx;
    xXx = blackrock_shuffle(&blackrock, i);
    massip_pick(&masscan->targets, xXx, &addr, &port);
    // Output the target
    i += increment;
}
```

This generates a list of targets in random order for scanning.

Sources: [src/main-listscan.c:29-66]()

### Self-Test and Verification

BlackRock includes self-test routines to verify the one-to-one mapping property:

```c
static unsigned verify(struct BlackRock *br, uint64_t max)
```

This function confirms that each input index maps to exactly one unique output value, ensuring the shuffle is perfect.

Sources: [src/crypto-blackrock2.c:445-474]()

## Performance Characteristics

### Memory Efficiency

BlackRock requires only a small constant amount of memory regardless of the range size. The structure itself is less than 100 bytes, making it suitable for scanning extremely large ranges (billions of addresses).

### Computational Efficiency

The algorithm uses simple integer operations suitable for fast execution:

| Operation | Approximate CPU Cycles |
|-----------|------------------------|
| Shuffle   | ~40 nanoseconds        |
| Unshuffle | ~60 nanoseconds        |

This allows Masscan to maintain high throughput while randomizing targets.

Sources: [src/crypto-blackrock2.c:478-521](), [README.md:390-405]()

## Advanced Features

### Sharding Support

BlackRock facilitates distributed scanning by supporting shards. Multiple machines can scan different portions of the same space without overlap:

```
i += increment; // increment can be > 1 for sharding
```

When using multiple machines or network interfaces, each shard increments by the total number of shards.

Sources: [src/main-listscan.c:65-66](), [README.md:434-438]()

### Scan Resumption

Because BlackRock is deterministic, scans can be paused and resumed by storing the current index:

```c
// To resume from a specific point
start = masscan->resume.index + (masscan->shard.one-1);
```

This allows long-running scans to be interrupted and continued later without duplicating work.

Sources: [src/main-listscan.c:31-34](), [README.md:443-446]()

## Summary

BlackRock is a core component of Masscan that enables efficient, network-friendly scanning by randomizing target selection. Its cryptographic approach ensures deterministic behavior while providing the benefits of randomization. This allows Masscan to scan vast address spaces quickly without overwhelming target networks, supports distributed scanning, and enables resumable scans.

---

# Page: Packet Templates

# Packet Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/massip-parse.c](src/massip-parse.c)
- [src/massip-rangesv6.c](src/massip-rangesv6.c)
- [src/out-tcp-services.c](src/out-tcp-services.c)
- [src/proto-dns.c](src/proto-dns.c)
- [src/proto-netbios.c](src/proto-netbios.c)
- [src/proto-udp.c](src/proto-udp.c)
- [src/templ-opts.h](src/templ-opts.h)
- [src/templ-payloads.c](src/templ-payloads.c)
- [src/templ-pkt.c](src/templ-pkt.c)
- [src/templ-pkt.h](src/templ-pkt.h)
- [src/templ-tcp-hdr.c](src/templ-tcp-hdr.c)
- [xcode4/masscan.xcodeproj/project.pbxproj](xcode4/masscan.xcodeproj/project.pbxproj)

</details>



This page documents the packet template system in Masscan, which is responsible for constructing and managing network packet templates. These templates serve as the foundation for all probe packets sent during scanning operations, allowing efficient packet generation without rebuilding packets from scratch for each target IP address and port.

For information on how packet templates are used in the scanning process, see [Scanning Process](#3). For details on template customization options, see [Configuration System](#2.2).

## Overview

The packet template system is a core component of Masscan that enables its high-performance scanning capabilities. Instead of dynamically constructing each packet from scratch during a scan, Masscan pre-builds template packets for each supported protocol. When scanning, the system takes these templates and makes minimal modifications (like changing target IP and port) before transmission.

```mermaid
flowchart LR
    subgraph "Template Creation Phase"
        Init["Initialize Template Set"] --> Default["Load Default Templates"]
        Default --> CustomOpt["Apply Custom Options"]
        CustomOpt --> PreCalc["Precalculate Checksums"]
    end

    subgraph "Scanning Phase"
        SelectTarget["Select Target IP/Port"] --> SelectTemplate["Select Template by Protocol"]
        SelectTemplate --> FillTarget["Fill Target Information"]
        FillTarget --> UpdateChecksum["Update Checksums"]
        UpdateChecksum --> Transmit["Transmit Packet"]
    end

    PreCalc --> SelectTemplate
```

Sources: [src/templ-pkt.c:352-371](), [src/templ-pkt.c:112-124]()

## Template Architecture

The template system is organized around two main structures: `TemplatePacket` and `TemplateSet`.

```mermaid
classDiagram
    class TemplateSet {
        +unsigned count
        +struct MassVulnCheck* vulncheck
        +uint64_t entropy
        +TemplatePacket pkts[Proto_Count]
    }
    
    class TemplatePacket {
        +IPv4 ipv4
        +IPv6 ipv6
        +enum TemplateProtocol proto
        +struct PayloadsUDP* payloads
    }
    
    class "IPv4/IPv6" {
        +unsigned length
        +unsigned offset_ip
        +unsigned offset_tcp
        +unsigned offset_app
        +unsigned char* packet
        +unsigned checksum_ip
        +unsigned checksum_tcp
        +unsigned ip_id
    }
    
    class TemplateProtocol {
        <<enumeration>>
        +Proto_TCP
        +Proto_UDP
        +Proto_SCTP
        +Proto_ICMP_ping
        +Proto_ICMP_timestamp
        +Proto_ARP
        +Proto_Oproto
        +Proto_VulnCheck
    }
    
    TemplateSet "1" *-- "7" TemplatePacket : Contains
    TemplatePacket "1" *-- "1" "IPv4/IPv6" : Has
    TemplatePacket -- TemplateProtocol : Uses
```

Sources: [src/templ-pkt.h:47-70](), [src/templ-pkt.h:76-84]()

### Key Components

1. **TemplateSet**: A collection of packet templates for all supported protocols. Contains one template for each protocol type.

2. **TemplatePacket**: Contains template data for a specific protocol, with separate structures for IPv4 and IPv6.

3. **Protocol-specific Templates**: The system maintains separate templates for:
   - TCP (SYN packets)
   - UDP (with various payloads)
   - SCTP
   - ICMP (ping and timestamp)
   - ARP
   - Other IP protocols

Each template packet stores:
- Raw packet data
- Offsets to important packet sections (IP header, transport header, application data)
- Precalculated checksums
- Protocol-specific information

Sources: [src/templ-pkt.h:18-30](), [src/templ-pkt.c:30-176]()

## Default Templates

The system includes built-in default templates for each supported protocol. These templates provide the base structure that gets customized during initialization and scanning.

| Protocol | Template Size | Description |
|----------|---------------|-------------|
| TCP | 54 bytes | Default SYN packet with MSS option |
| UDP | 42 bytes | Basic UDP packet |
| SCTP | 52 bytes | SCTP packet with INIT chunk |
| ICMP ping | 76 bytes | ICMP echo request |
| ICMP timestamp | 40 bytes | ICMP timestamp request |
| ARP | 42 bytes | ARP request |

These default templates include placeholder values for:
- MAC addresses (source and destination)
- IP addresses (source and destination)
- Port numbers
- Sequence numbers
- Checksums

Sources: [src/templ-pkt.c:30-176]()

## Template Initialization

The template set is initialized through the `template_packet_init()` function, which:

1. Creates a set of templates for all supported protocols
2. Associates MAC addresses (source and router)
3. Associates UDP payloads with corresponding templates
4. Applies custom template options
5. Precalculates checksums where possible

```mermaid
flowchart TD
    Init["template_packet_init()"] --> CreateDefaultTemplates["Create Default Templates"]
    CreateDefaultTemplates --> SetSourceMAC["Set Source MAC Address"]
    SetSourceMAC --> SetRouterMAC["Set Router MAC Address"]
    SetRouterMAC --> AttachPayloads["Attach UDP/Protocol Payloads"]
    AttachPayloads --> ApplyOptions["Apply Template Options"]
    ApplyOptions --> PrecalcChecksums["Precalculate Checksums"]
```

Sources: [src/templ-pkt.c:112-124]()

## Target-Specific Packet Creation

When scanning, Masscan selects the appropriate template based on the protocol and then customizes it for each target using `template_set_target_ipv4()` or `template_set_target_ipv6()`:

```mermaid
flowchart LR
    SelectTarget["Select Target IP/Port"] --> DetermineProto["Determine Protocol<br/>(based on port range)"]

    subgraph "template_set_target_ipv4/ipv6()"
        DetermineProto --> SelectTemplate["Select Template<br/>from TemplateSet"]
        SelectTemplate --> CopyTemplate["Copy Template<br/>to Output Buffer"]
        CopyTemplate --> UpdateIP["Update IP Addresses"]
        UpdateIP --> UpdatePort["Update Ports"]
        UpdatePort --> UpdateSeqno["Update Sequence Number"]
        UpdateSeqno --> RecalcChecksum["Recalculate Checksums"]
    end

    RecalcChecksum --> ReadyPacket["Ready Packet<br/>for Transmission"]
```

The target setting process:
1. Selects the appropriate protocol template based on port number range:
   - 0-65535: TCP
   - 65536-131071: UDP
   - 131072-196607: SCTP
   - 196608: ICMP ping
   - 196609: ICMP timestamp
   - 196610: ARP

2. Copies the template to the output buffer
3. Updates IP addresses (source and destination)
4. Updates port numbers
5. Updates sequence number (derived from SYN cookie)
6. Recalculates checksums if needed
7. Optionally modifies application payload (especially for UDP)

Sources: [src/templ-pkt.c:153-166](), [src/templ-pkt.c:418-613]()

## Protocol-Specific Features

### TCP Templates

TCP templates are customized through the `template_set_target_ipv4()` function, which:

1. Sets the source and destination IP addresses and ports
2. Sets the sequence number based on the SYN cookie
3. Sets TCP flags (SYN by default)
4. Adds TCP options based on template configuration
5. Updates checksums

When needed, the system can create more complex TCP packets (with payloads) using the `tcp_create_packet()` function, which builds on the basic template.

Sources: [src/templ-pkt.c:418-515](), [src/templ-tcp-hdr.c]()

### UDP Templates and Payloads

UDP templates are enhanced with protocol-specific payloads from the `PayloadsUDP` system:

```mermaid
classDiagram
    class PayloadsUDP {
        +unsigned count
        +size_t max
        +PayloadUDP_Item** list
    }
    
    class PayloadUDP_Item {
        +unsigned port
        +unsigned source_port
        +unsigned length
        +unsigned xsum
        +unsigned rarity
        +SET_COOKIE set_cookie
        +unsigned char buf[1]
    }
    
    PayloadsUDP "1" *-- "many" PayloadUDP_Item : Contains
```

The system includes built-in payloads for many common UDP protocols:
- DNS (port 53) for version queries
- NTP (port 123) 
- SNMP (port 161)
- NetBIOS (port 137)
- mDNS (port 5353)
- And many others

When a UDP template is selected, its payload is automatically updated based on the target port.

Sources: [src/templ-payloads.c:32-472](), [src/templ-pkt.c:617-656]()

### Other Protocol Templates

For other protocols like ICMP, SCTP, and ARP, the system uses similar template-based approaches but with protocol-specific customizations:

- **ICMP**: Customizes ICMP ID and sequence numbers
- **SCTP**: Sets SCTP ports and verification tags
- **ARP**: Updates sender and target MAC/IP addresses

Sources: [src/templ-pkt.c:30-176]()

## Template Customization Options

Templates can be customized through the `TemplateOptions` structure, which provides protocol-specific options:

| Protocol | Customizable Options |
|----------|----------------------|
| TCP | Flags, window size, MSS, SACK options, window scale, bad checksum |
| UDP | Bad checksum |
| IPv4 | ToS, IP ID, TTL, DF/MF flags, bad checksum |
| ARP | Sender/target MAC and IP addresses |

These options allow for more sophisticated scanning techniques, such as:
- Firewall evasion (by manipulating TCP flags or IP options)
- OS fingerprinting (by observing responses to unusual options)
- Advanced protocol testing

Sources: [src/templ-opts.h:16-67]()

## Integration with Scanning Process

The packet template system is a critical component in Masscan's scanning workflow:

```mermaid
flowchart TD
    subgraph "Scan Preparation"
        Config["Parse Configuration"] --> InitAdapter["Initialize Network Adapter"]
        InitAdapter --> CreateTmpl["Create Packet Templates"]
    end
    
    subgraph "Scanning Loop"
        CreateTmpl --> ScanLoop["Scanning Loop"]
        ScanLoop --> NextTarget["Select Next Target<br/>(via BlackRock)"]
        NextTarget --> UseTemplate["Use Template<br/>to Create Packet"]
        UseTemplate --> SendPacket["Send Packet"]
        SendPacket --> ScanLoop
    end
```

1. During scan preparation:
   - Templates are initialized based on scan configuration
   - Protocol-specific payloads are attached to templates
   - Custom options are applied

2. During the scanning loop:
   - For each target IP and port:
     a. Select the appropriate template
     b. Fill in target-specific details
     c. Send the packet

The system is designed for maximum efficiency, minimizing memory allocations and packet construction time to enable Masscan's high-speed scanning capabilities.

Sources: [src/templ-pkt.c:352-371]()

## Template Manipulation Functions

The packet template system provides several key functions for working with templates:

| Function | Purpose |
|----------|---------|
| `template_packet_init()` | Initialize the template set |
| `template_set_target_ipv4()` | Prepare a packet for an IPv4 target |
| `template_set_target_ipv6()` | Prepare a packet for an IPv6 target |
| `tcp_create_packet()` | Create a TCP packet with custom payload |
| `tcp_set_window()` | Modify the TCP window size |
| `template_set_ttl()` | Set the IP TTL value |
| `template_set_vlan()` | Add VLAN tags to packets |

These functions form the core API for interacting with the packet template system.

Sources: [src/templ-pkt.h:112-194]()

## Summary

The packet template system is a fundamental component of Masscan that enables its high-performance scanning by:

1. Pre-building packet templates for all supported protocols
2. Efficiently customizing templates for each target
3. Minimizing per-packet construction costs
4. Supporting advanced protocol features through payloads and options

This approach allows Masscan to achieve significantly higher packet rates than would be possible with traditional packet construction methods.

Sources: [src/templ-pkt.c](), [src/templ-pkt.h]()

---

# Page: Network Interface Management

# Network Interface Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/main-initadapter.c](src/main-initadapter.c)
- [src/out-grepable.c](src/out-grepable.c)
- [src/proto-preprocess.c](src/proto-preprocess.c)
- [src/proto-preprocess.h](src/proto-preprocess.h)
- [src/rawsock-getif.c](src/rawsock-getif.c)
- [src/rawsock-getip.c](src/rawsock-getip.c)
- [src/rawsock-getmac.c](src/rawsock-getmac.c)
- [src/rawsock-getroute.c](src/rawsock-getroute.c)
- [src/rawsock.c](src/rawsock.c)
- [src/rawsock.h](src/rawsock.h)

</details>



This page documents how masscan discovers, initializes, and interacts with network interfaces to achieve high-speed scanning capabilities. The network interface management system provides the foundation for masscan's raw packet transmission and reception, allowing it to bypass the operating system's networking stack when possible for maximum performance. For information about the actual packet templates and transmission process, see [Packet Templates](#3.3).

## System Overview

The network interface management system in masscan is designed to be cross-platform while enabling high-performance scanning. It provides adapter discovery, initialization, and the retrieval of critical network information like MAC addresses, IP addresses, and gateway information.

```mermaid
graph TB
    subgraph "Network Interface Management"
        discovery["Interface Discovery"]
        init["Adapter Initialization"]
        properties["Adapter Properties"]
        
        discovery --> init
        init --> properties
        
        subgraph "Properties"
            ip["IP Address"]
            mac["MAC Address"]
            gateway["Gateway/Router"]
            ip --> properties
            mac --> properties
            gateway --> properties
        end
    end
    
    subgraph "Platform-Specific Implementations"
        windows["Windows Implementation"]
        linux["Linux Implementation"]
        bsd["MacOS/BSD Implementation"]
        
        windows --> discovery
        linux --> discovery
        bsd --> discovery
    end
    
    subgraph "Network Technologies"
        pcap["libpcap"]
        pfring["PF_RING"]
        raw["Native Raw Sockets"]
        
        pcap --> init
        pfring --> init
        raw --> init
    end
    
    init --> transmit["Packet Transmission"]
    init --> receive["Packet Reception"]
```

Sources: [src/rawsock.c](), [src/rawsock.h](), [src/main-initadapter.c]()

## Adapter Structure and Initialization

The adapter initialization process is handled by `rawsock_init_adapter()` which creates and configures a platform-specific network interface. This function wraps around various implementations (pcap, PF_RING, raw sockets) and provides a unified interface for masscan.

```mermaid
flowchart TD
    start["Start Initialization"] --> check_adapter["Check if Adapter Name Specified"]
    check_adapter -->|"Yes"| use_specified["Use Specified Adapter"]
    check_adapter -->|"No"| auto_discover["Auto-discover Default Interface"]
    
    auto_discover --> rawsock_get_default_interface["rawsock_get_default_interface()"]
    use_specified --> rawsock_init_adapter["rawsock_init_adapter()"]
    rawsock_get_default_interface --> rawsock_init_adapter
    
    rawsock_init_adapter --> check_pfring["Check if PF_RING Requested"]
    check_pfring -->|"Yes"| setup_pfring["Setup PF_RING Adapter"]
    check_pfring -->|"No"| setup_pcap["Setup PCAP Adapter"]
    
    setup_pfring --> get_properties["Get Adapter Properties"]
    setup_pcap --> get_properties
    
    get_properties --> get_mac["Get MAC Address"]
    get_properties --> get_ip["Get IP Address"]
    get_properties --> get_gateway["Get Gateway MAC"]
    
    get_mac --> rawsock_get_adapter_mac["rawsock_get_adapter_mac()"]
    get_ip --> rawsock_get_adapter_ip["rawsock_get_adapter_ip()"]
    get_gateway --> rawsock_get_default_gateway["rawsock_get_default_gateway()"]
    
    rawsock_get_adapter_mac --> init_done["Adapter Initialization Complete"]
    rawsock_get_adapter_ip --> init_done
    rawsock_get_default_gateway --> init_done
```

Sources: [src/main-initadapter.c](), [src/rawsock.c:592-844]()

The `masscan_initialize_adapter()` function in [src/main-initadapter.c]() handles the top-level adapter initialization. It calls various helper functions to:

1. Determine the adapter name (auto-discover if needed)
2. Initialize the adapter using `rawsock_init_adapter()`
3. Retrieve adapter properties (MAC address, IP address, gateway)
4. Configure adapter for optimized packet transmission/reception

## Interface Discovery

masscan provides several methods to identify network interfaces:

1. User-specified interface name via command line (`--interface eth0`)
2. Automatic discovery of the default interface
3. Listing available interfaces (`--iflist`)

The default interface discovery is platform-specific:

| Platform | Implementation | Function |
|----------|----------------|----------|
| Windows | WinPcap/Npcap API + GetAdaptersInfo | rawsock_get_default_interface() |
| Linux | Netlink sockets | rawsock_get_default_interface() |
| macOS/BSD | getifaddrs() | rawsock_get_default_interface() |

Sources: [src/rawsock-getif.c](), [src/rawsock.c:198-225]()

## Adapter Properties

### IP Address Discovery

The system retrieves the IP address of a network interface using platform-specific methods:

```mermaid
flowchart TD
    start["rawsock_get_adapter_ip()"] --> check_platform["Check Platform"]
    
    check_platform -->|"Linux"| linux["ioctl(SIOCGIFADDR)"]
    check_platform -->|"Windows"| windows["GetAdaptersInfo()"]
    check_platform -->|"macOS/BSD"| bsd["getifaddrs()"]
    
    linux --> return["Return IP Address"]
    windows --> return
    bsd --> return
```

Both IPv4 and IPv6 addresses are supported, with separate functions for each:
- `rawsock_get_adapter_ip()` - Retrieves IPv4 address
- `rawsock_get_adapter_ipv6()` - Retrieves IPv6 address

Sources: [src/rawsock-getip.c](), [src/main-initadapter.c:123-145](), [src/main-initadapter.c:212-230]()

### MAC Address Discovery

MAC address retrieval is also platform-specific:

- **Linux**: Uses `ioctl(SIOCGIFHWADDR)`
- **Windows**: Uses `GetAdaptersInfo()`
- **macOS/BSD**: Uses `getifaddrs()` with `AF_LINK` family

The MAC address is crucial for constructing Ethernet frames.

Sources: [src/rawsock-getmac.c](), [src/main-initadapter.c:95-112]()

### Gateway/Router Discovery

To forward packets beyond the local network, masscan needs the MAC address of the gateway router. This is discovered in two steps:

1. Find the IP address of the default gateway
2. Resolve this IP to a MAC address using ARP (IPv4) or NDP (IPv6)

```mermaid
flowchart TD
    start["Get Router MAC"] --> get_gateway_ip["rawsock_get_default_gateway()"]
    get_gateway_ip --> check_ip_version["Check IP Version"]
    
    check_ip_version -->|"IPv4"| arp_resolve["stack_arp_resolve()"]
    check_ip_version -->|"IPv6"| ndp_resolve["stack_ndpv6_resolve()"]
    
    arp_resolve --> router_mac["Router MAC Address"]
    ndp_resolve --> router_mac
```

The gateway discovery uses different methods per platform:
- **Linux**: Netlink sockets querying the routing table
- **Windows**: `GetAdaptersInfo()` parsing the gateway list
- **macOS/BSD**: Routing socket (`AF_ROUTE`)

Sources: [src/rawsock-getroute.c](), [src/main-initadapter.c:159-201](), [src/main-initadapter.c:232-262]()

## Network Technologies Integration

masscan supports multiple packet capture and transmission technologies:

### libpcap

The standard cross-platform packet capture library supported on all platforms. Used when other high-performance options aren't available.

```
rawsock_init_adapter()
  └── PCAP.create()
      └── PCAP.activate()
```

Sources: [src/rawsock.c:724-788]()

### PF_RING (Linux)

A high-performance packet capture framework for Linux that bypasses much of the kernel networking stack.

```
rawsock_init_adapter()
  └── PFRING.open()
      └── PFRING.enable_ring()
```

Sources: [src/rawsock.c:647-706]()

### Windows Packet Queue

A Windows optimization using `PCAP.sendqueue_alloc()` to queue multiple packets for transmission at once.

```
rawsock_init_adapter()
  └── PCAP.sendqueue_alloc()
```

Sources: [src/rawsock.c:823-827]()

## Sending and Receiving Packets

After initialization, masscan uses the adapter for packet transmission and reception:

```mermaid
flowchart TD
    subgraph "Sending"
        send_packet["rawsock_send_packet()"] --> check_send_method["Check Send Method"]
        check_send_method -->|"PF_RING"| pfring_send["PFRING.send()"]
        check_send_method -->|"Windows Queue"| queue_packet["PCAP.sendqueue_queue()"]
        check_send_method -->|"PCAP"| pcap_send["PCAP.sendpacket()"]
    end
    
    subgraph "Receiving"
        recv_packet["rawsock_recv_packet()"] --> check_recv_method["Check Receive Method"]
        check_recv_method -->|"PF_RING"| pfring_recv["PFRING.recv()"]
        check_recv_method -->|"PCAP"| pcap_recv["PCAP.next()"]
        
        pcap_recv --> preprocess["preprocess_frame()"]
        pfring_recv --> preprocess
    end
```

Sources: [src/rawsock.c:282-337](), [src/rawsock.c:342-396](), [src/proto-preprocess.c]()

### Packet Preprocessing

When receiving packets, masscan uses `preprocess_frame()` to analyze and extract key information:

1. Parses the Ethernet frame
2. Extracts IP header information (source/destination IP, protocol)
3. Extracts transport layer information (ports, flags)
4. Prepares the packet for further protocol-specific processing

The `preprocess_frame()` function handles many link types and protocol combinations, supporting:
- Ethernet frames
- 802.1Q VLAN tags
- IPv4/IPv6
- TCP/UDP/SCTP/ICMP
- Various other protocols and encapsulations

Sources: [src/proto-preprocess.c](), [src/proto-preprocess.h]()

## Integration with the Rest of masscan

The adapter initialization is called during masscan startup:

```
main()
  └── masscan_initialize_adapter()
      └── rawsock_init_adapter()
          └── platform-specific initialization
```

The adapter is then used by transmit and receive threads for scanning:

```
transmit_thread()
  └── rawsock_send_probe_ipv4() / rawsock_send_probe_ipv6()
      └── rawsock_send_packet()

receive_thread()
  └── rawsock_recv_packet()
      └── process received packet
```

Sources: [src/main-initadapter.c](), [src/rawsock.c:404-449]()

## Platform Support and Compatibility

masscan's network interface management is designed to work across multiple platforms:

| Feature | Windows | Linux | macOS | FreeBSD |
|---------|---------|-------|-------|---------|
| Interface discovery | ✓ | ✓ | ✓ | ✓ |
| IP address retrieval | ✓ | ✓ | ✓ | ✓ |
| MAC address retrieval | ✓ | ✓ | ✓ | ✓ |
| Gateway discovery | ✓ | ✓ | ✓ | ✓ |
| libpcap support | ✓ | ✓ | ✓ | ✓ |
| PF_RING support | ✗ | ✓ | ✗ | ✗ |
| Send queue optimization | ✓ | ✗ | ✗ | ✗ |

Sources: [Makefile:31-97](), [src/rawsock.c]()

## Troubleshooting and Debugging

masscan includes tools to help users diagnose network interface issues:

1. `--iflist` option lists all available interfaces
2. `--debug if` runs detailed tests on a specific interface
3. Verbose logging (`-v`) shows more information during interface initialization

The `rawsock_selftest_if()` function tests an interface by:
1. Opening the adapter
2. Retrieving the IP and MAC addresses
3. Finding the gateway
4. Testing ARP/NDP resolution

Sources: [src/rawsock.c:868-991]()

---

# Page: Raw Socket Interface

# Raw Socket Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/main-initadapter.c](src/main-initadapter.c)
- [src/proto-preprocess.c](src/proto-preprocess.c)
- [src/proto-preprocess.h](src/proto-preprocess.h)
- [src/rawsock.c](src/rawsock.c)
- [src/rawsock.h](src/rawsock.h)

</details>



The Raw Socket Interface is a core component of masscan that enables direct, high-speed packet transmission and reception at the network layer. This subsystem provides a platform-independent abstraction for interacting with network adapters while bypassing much of the operating system's network stack for improved performance. 

For information about the custom TCP/IP implementation that uses this interface, see [Custom TCP/IP Stack](#4.2).

## Overview and Purpose

The Raw Socket Interface serves as the foundation for masscan's network operations, allowing the scanner to:

1. Directly access network adapters across different operating systems
2. Send packets at high rates (millions per second)
3. Efficiently capture responses without burdening the system
4. Support various specialized network drivers like PF_RING for enhanced performance

```mermaid
flowchart TD
    subgraph "Raw Socket Interface"
        direction TB
        RawInit["rawsock_init()"]
        InitAdapter["rawsock_init_adapter()"]
        SendPacket["rawsock_send_packet()"]
        RecvPacket["rawsock_recv_packet()"]
        FlushPacket["rawsock_flush()"]
    end

    subgraph "Higher Layers"
        direction TB
        MainProgram["Main Program"]
        PacketTemplates["Packet Templates"]
        ScanThread["Transmit Thread"]
        CaptureThread["Receive Thread"]
    end

    subgraph "Lower Layers"
        direction TB
        PCAPLib["libpcap"]
        PFRing["PF_RING"]
        WinPcap["WinPcap"]
        RawSockets["OS Raw Sockets"]
    end

    MainProgram --> RawInit
    MainProgram --> InitAdapter
    ScanThread --> SendPacket
    CaptureThread --> RecvPacket
    ScanThread --> FlushPacket
    
    SendPacket --> PCAPLib
    SendPacket --> PFRing
    SendPacket --> WinPcap
    SendPacket --> RawSockets
    
    RecvPacket --> PCAPLib
    RecvPacket --> PFRing
    RecvPacket --> WinPcap
    RecvPacket --> RawSockets
```

Sources: [src/rawsock.c:1-12](), [src/rawsock.h:1-10]()

## Adapter Abstraction

The Raw Socket Interface uses an `Adapter` structure to abstract network interface details across platforms. This structure encapsulates all the necessary information for sending and receiving packets.

```mermaid
classDiagram
    class Adapter {
        pcap_t* pcap
        void* ring
        void* sendq
        unsigned link_type
        unsigned is_packet_trace
        double pt_start
        unsigned is_vlan
        unsigned vlan_id
    }

    Adapter --> "libpcap" : pcap
    Adapter --> "PF_RING" : ring
    Adapter --> "Windows SendQueue" : sendq
```

The `Adapter` structure is configured differently depending on the platform and available drivers:

- **Windows**: Uses WinPcap/Npcap with optional send queues for performance
- **Linux**: Primarily uses raw sockets or PF_RING (when available) for maximum performance
- **macOS**: Uses libpcap for compatibility

Sources: [src/rawsock.c:52-59](), [src/rawsock.h:8-9]()

## Initialization Process

The initialization of network adapters is a multi-step process:

1. System initialization via `rawsock_init()`
2. Network adapter enumeration if needed
3. Opening and configuring the adapter with `rawsock_init_adapter()`
4. Setting up adapter-specific options and filters

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant RawSock as "Raw Socket Interface"
    participant OS as "Operating System"
    participant PCap as "libpcap/PF_RING"

    Main->>RawSock: rawsock_init()
    RawSock->>OS: Enumerate network adapters
    Note over RawSock: Platform-specific enumeration
    
    Main->>RawSock: rawsock_init_adapter(ifname, options)
    
    alt PF_RING mode
        RawSock->>PCap: PFRING.open()
        RawSock->>PCap: PFRING.set_application_name()
        RawSock->>PCap: PFRING.set_direction()
        RawSock->>PCap: PFRING.enable_ring()
    else libpcap mode
        RawSock->>PCap: PCAP.create()
        RawSock->>PCap: PCAP.set_snaplen()
        RawSock->>PCap: PCAP.set_promisc()
        RawSock->>PCap: PCAP.set_timeout()
        RawSock->>PCap: PCAP.set_immediate_mode()
        RawSock->>PCap: PCAP.activate()
    end
    
    RawSock->>PCap: Configure filters
    RawSock->>Main: Return adapter handle
```

Key initialization parameters include:

- `adapter_name`: Network interface name (e.g., "eth0" or "dna1")
- `is_pfring`: Whether to use PF_RING for improved performance (Linux)
- `is_sendq`: Whether to use send queues (primarily for Windows)
- `is_packet_trace`: Enable packet tracing for debugging
- `bpf_filter`: Optional BPF filter for packet filtering

Sources: [src/rawsock.c:90-192](), [src/rawsock.c:590-844](), [src/main-initadapter.c:10-69]()

## Adapter Selection and Configuration

The system supports various methods to select and configure network adapters:

1. **Automatic selection** - Finds a default interface with a gateway
2. **Explicit selection** - User specifies the interface name
3. **Numeric index** - On Windows, interfaces can be selected by index

The interface also discovers and configures essential network parameters:

- IP addresses (IPv4 and IPv6)
- MAC addresses (source and gateway)
- Default gateway information

```
Table: Key Adapter Configuration Functions

| Function                         | Purpose                                   |
|----------------------------------|-------------------------------------------|
| rawsock_get_adapter_ip()         | Get IPv4 address of interface             |
| rawsock_get_adapter_ipv6()       | Get IPv6 address of interface             |
| rawsock_get_adapter_mac()        | Get MAC address of interface              |
| rawsock_get_default_gateway()    | Get default gateway for interface         |
| rawsock_get_default_interface()  | Find default interface on system          |
| rawsock_list_adapters()          | List all available network interfaces     |
```

Sources: [src/rawsock.c:193-225](), [src/rawsock.c:455-494](), [src/main-initadapter.c:37-203]()

## Packet Transmission

Packet transmission is handled by the `rawsock_send_packet()` function, which supports multiple transmission methods depending on the platform and adapter configuration.

```mermaid
flowchart TD
    Send["rawsock_send_packet()"]
    
    Send --> PacketTrace{"is_packet_trace?"}
    PacketTrace -->|"Yes"| PrintTrace["Print packet details"]
    PacketTrace -->|"No"| DriverCheck
    
    PrintTrace --> DriverCheck
    
    DriverCheck{"Which driver?"}
    DriverCheck -->|"PF_RING"| PFRingSend["PFRING.send()"]
    DriverCheck -->|"Windows SendQ"| SendQCheck{"Queue full?"}
    DriverCheck -->|"libpcap"| PCAPSend["PCAP.sendpacket()"]
    
    SendQCheck -->|"Yes"| FlushQueue["rawsock_flush()"]
    SendQCheck -->|"No"| QueuePacket["PCAP.sendqueue_queue()"]
    
    FlushQueue --> QueuePacket
    
    QueuePacket --> FlushCheck{"flush requested?"}
    FlushCheck -->|"Yes"| FlushQueue2["rawsock_flush()"]
    FlushCheck -->|"No"| Done
    
    FlushQueue2 --> Done
    PFRingSend --> Done
    PCAPSend --> Done
    
    Done["Return status"]
```

The interface provides specialized functions for sending IPv4 and IPv6 probe packets:

- `rawsock_send_probe_ipv4()` - Creates and sends IPv4 probe packets
- `rawsock_send_probe_ipv6()` - Creates and sends IPv6 probe packets

Performance optimizations include:

- Packet queuing on Windows via sendqueues
- Retry logic for PF_RING when transmission slots are unavailable
- Batch transmission of packets

Sources: [src/rawsock.c:274-337](), [src/rawsock.c:399-449](), [src/rawsock.h:111-118]()

## Packet Reception

The `rawsock_recv_packet()` function handles packet reception, abstracting away platform differences:

```mermaid
flowchart TD
    Receive["rawsock_recv_packet()"]
    
    Receive --> DriverCheck{"Which driver?"}
    
    DriverCheck -->|"PF_RING"| PFRingRecv["PFRING.recv()"]
    DriverCheck -->|"libpcap"| PCAPRecv["PCAP.next()"]
    
    PFRingRecv --> PacketCheck{"Packet available?"}
    PacketCheck -->|"No"| PFRingPoll["PFRING.poll()"]
    PacketCheck -->|"Yes"| ExtractInfo1["Extract packet info"]
    
    PFRingPoll --> DoneCheck{"is_tx_done?"}
    DoneCheck -->|"Yes"| ReturnDone["Return 1 (done)"]
    DoneCheck -->|"No"| PFRingRecv
    
    PCAPRecv --> PCAPCheck{"Packet received?"}
    PCAPCheck -->|"No"| CheckFile{"is_pcap_file?"}
    PCAPCheck -->|"Yes"| ExtractInfo2["Extract packet info"]
    
    CheckFile -->|"Yes"| SetDone["Mark tx/rx as done"]
    CheckFile -->|"No"| ReturnDone
    SetDone --> ReturnDone
    
    ExtractInfo1 --> ReturnContinue["Return 0 (continue)"]
    ExtractInfo2 --> ReturnContinue
```

When a packet is received, it extracts key information:
- Packet length
- Timestamp (seconds and microseconds)
- Pointer to the packet data

Sources: [src/rawsock.c:341-396](), [src/rawsock.h:138-145]()

## Packet Preprocessing

While not directly part of the Raw Socket Interface, the preprocessing subsystem works closely with it to parse received packets. The `preprocess_frame()` function:

1. Parses link-layer headers (Ethernet, WiFi, etc.)
2. Extracts IP headers (v4 and v6)
3. Identifies transport protocols (TCP, UDP, ICMP, etc.)
4. Provides a structured representation of packet information

```
Table: Preprocessor Extraction Information

| Information Type | Description                              |
|------------------|------------------------------------------|
| Link Layer       | MAC addresses, link type, VLAN tags      |
| Network Layer    | IP addresses, protocol, TTL, length      |
| Transport Layer  | Port numbers, flags, options             |
| Application Data | Offset and length of application payload |
```

Sources: [src/proto-preprocess.c:1-15](), [src/proto-preprocess.c:50-66](), [src/proto-preprocess.h:1-65]()

## Platform-Specific Optimizations

The Raw Socket Interface includes several platform-specific optimizations:

### Windows Optimizations
- Uses sendqueues to batch packets for transmission
- Supports adapter selection by name or numeric index
- Special handling for WinPcap/Npcap drivers

### Linux Optimizations
- PF_RING support for high-performance packet I/O
- Direction filtering to ignore transmitted packets
- Raw socket implementation for maximum performance

### Performance Features
- `rawsock_ignore_transmits()` - Configures the adapter to not capture outgoing packets
- `rawsock_flush()` - Ensures all queued packets are transmitted

Sources: [src/rawsock.c:495-525](), [src/rawsock.c:817-823](), [src/rawsock.c:254-272]()

## Integration with masscan Architecture

The Raw Socket Interface integrates with several other components of masscan:

```mermaid
graph TD
    subgraph "Core Components"
        Main["Main Program"]
        Config["Configuration"]
    end
    
    subgraph "Network Stack"
        RSI["Raw Socket Interface"]
        Adapter["Adapter Management"]
        TCP["Custom TCP Stack"]
        Templates["Packet Templates"]
    end
    
    subgraph "Scan Engine"
        TxThread["Transmit Thread"]
        RxThread["Receive Thread"]
        IPRanges["IP Range Management"]
        BlackRock["BlackRock Randomizer"]
    end
    
    Main --> Config
    Config --> RSI
    Config --> Adapter
    
    RSI --> Adapter
    RSI --> TCP
    
    Templates --> TxThread
    TxThread --> RSI
    RxThread --> RSI
    
    IPRanges --> TxThread
    BlackRock --> TxThread
```

Key integration points:
1. **Initialization**: Called during startup from the main program
2. **Transmission**: Used by the transmit thread to send probe packets
3. **Reception**: Used by the receive thread to capture responses
4. **Cleanup**: Handles resource release during shutdown

Sources: [src/main-initadapter.c:21-69](), [src/rawsock.c:528-543]()

## Conclusion

The Raw Socket Interface provides a critical abstraction layer that enables masscan to achieve its high-performance scanning capabilities across different platforms. By providing direct access to network adapters through a consistent API, it allows the scanner to:

1. Send millions of packets per second
2. Efficiently process incoming responses
3. Work across Windows, Linux, and macOS with platform-specific optimizations
4. Support specialized hardware acceleration through drivers like PF_RING

Understanding this component is essential for extending or optimizing masscan's network operations on different platforms.

---

# Page: Custom TCP/IP Stack

# Custom TCP/IP Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [src/masscan-version.h](src/masscan-version.h)
- [src/stack-tcp-api.h](src/stack-tcp-api.h)
- [src/stack-tcp-app.c](src/stack-tcp-app.c)
- [src/stack-tcp-core.c](src/stack-tcp-core.c)
- [src/unusedparm.h](src/unusedparm.h)
- [src/util-errormsg.c](src/util-errormsg.c)

</details>



This page documents masscan's custom TCP/IP stack implementation. The stack operates independently from the host operating system's network stack, enabling masscan to achieve extremely high packet transmission rates and handle millions of concurrent connections.

For information about the raw socket interface that the TCP/IP stack interacts with, see [Raw Socket Interface](#4.1). For details on how packets are processed, see [Packet Processing](#4.3).

## 1. Purpose and Fundamentals

Masscan implements its own custom TCP/IP stack for several critical reasons:

1. **Performance**: To achieve scanning rates of millions of packets per second
2. **Connection Management**: To handle millions of concurrent TCP connections 
3. **Independence**: To bypass OS-level limitations and rate controls
4. **Banner Grabbing**: To enable application-layer protocol analysis without interference

The TCP/IP stack operates in user space, bypassing kernel network functions. This is a key component of masscan's "C10M solution" - the ability to handle 10 million concurrent connections.

Sources: [README.md:460-489]()

```mermaid
flowchart TB
    subgraph "TCP Stack Components"
        TCB["TCP Control Block (TCB)"]
        ConnectionTable["TCP Connection Table"]
        TCPCore["TCP Core State Machine"]
        TCPApp["Application Protocol Handlers"]
    end
    
    subgraph "Integration Points"
        RawSocket["Raw Socket Interface"]
        BannerSystem["Banner Grabbing System"]
        PacketTemplate["Packet Template System"]
    end
    
    TCB --> ConnectionTable
    ConnectionTable --> TCPCore
    TCPCore --> TCPApp
    TCPApp --> BannerSystem
    TCPCore --> RawSocket
    PacketTemplate --> TCPCore
    
    classDef component stroke-width:2px;
    class TCB,ConnectionTable,TCPCore,TCPApp component;
```

Sources: [README.md:17-23](), [src/stack-tcp-core.c:1-52]()

## 2. System Architecture

Masscan's custom TCP/IP stack operates at the application level but interfaces directly with network hardware, bypassing the operating system's network stack.

### 2.1 Stack Positioning

```mermaid
flowchart TB
    subgraph "Host OS Network Stack"
        OS_App["Regular Applications"]
        OS_Socket["Socket API"]
        OS_TCP["OS TCP/IP Stack"]
        OS_Driver["OS Network Drivers"]
    end
    
    subgraph "Masscan System"
        Masscan_App["Masscan Scanner"]
        Custom_TCP["Custom TCP/IP Stack"]
        Raw_Interface["Raw Socket Interface"]
        PF_RING["Optional PF_RING"]
    end
    
    NIC["Network Interface Card"]
    
    OS_App --> OS_Socket
    OS_Socket --> OS_TCP
    OS_TCP --> OS_Driver
    OS_Driver --> NIC
    
    Masscan_App --> Custom_TCP
    Custom_TCP --> Raw_Interface
    Raw_Interface --> NIC
    Custom_TCP --> PF_RING
    PF_RING -.-> NIC
    
    classDef highlighted stroke-width:2px;
    class Custom_TCP,Raw_Interface,PF_RING highlighted;
```

Sources: [README.md:466-478]()

### 2.2 Key Subsystems

The custom TCP/IP stack consists of these major components:

1. **TCP Connection Table**: Manages active connections and their states
2. **TCP Control Block (TCB)**: Stores connection data (IPs, ports, sequence numbers, etc.)
3. **TCP Core**: Implements the TCP state machine and packet handling
4. **Application Layer**: Handles protocol-specific communication (HTTP, SSL, etc.)

The stack doesn't implement the full TCP/IP specification - it includes only what's necessary for port scanning and banner grabbing operations.

Sources: [src/stack-tcp-core.c:102-166](), [src/stack-tcp-core.c:168-197]()

## 3. TCP Connection Management

### 3.1 TCP Control Block (TCB)

The TCP Control Block is the fundamental data structure representing a TCP connection. Each TCB contains:

- Source/destination IP addresses and ports
- Sequence and acknowledgment numbers
- Connection state and flags
- Timers and timeout information
- Application protocol state
- Banner information

```mermaid
classDiagram
    class TCP_Control_Block {
        +ipaddress ip_me
        +ipaddress ip_them
        +unsigned short port_me
        +unsigned short port_them
        +uint32_t seqno_me
        +uint32_t seqno_them
        +uint32_t ackno_me
        +uint32_t ackno_them
        +unsigned tcpstate
        +TimeoutEntry timeout
        +BannerOutput banout
        +StreamState banner1_state
    }
    
    class TCP_ConnectionTable {
        +TCP_Control_Block** entries
        +unsigned count
        +unsigned mask
        +Timeouts* timeouts
        +Banner1* banner1
    }
    
    TCP_ConnectionTable "1" *-- "*" TCP_Control_Block: contains
```

Sources: [src/stack-tcp-core.c:109-166](), [src/stack-tcp-core.c:168-197]()

### 3.2 TCP State Machine

Masscan implements a simplified version of the TCP state machine, focused on the states necessary for port scanning and banner grabbing:

```mermaid
stateDiagram-v2
    [*] --> STATE_SYN_SENT: Initial State
    STATE_SYN_SENT --> STATE_ESTABLISHED_SEND: SYN-ACK Received
    STATE_SYN_SENT --> [*]: Timeout/RST
    
    STATE_ESTABLISHED_SEND --> STATE_ESTABLISHED_RECV: Data Sent
    STATE_ESTABLISHED_RECV --> STATE_ESTABLISHED_RECV: Data Received
    STATE_ESTABLISHED_RECV --> STATE_FIN_WAIT1_SEND: Close Connection
    
    STATE_FIN_WAIT1_SEND --> STATE_FIN_WAIT1_RECV: FIN Sent
    STATE_FIN_WAIT1_RECV --> STATE_FIN_WAIT2: ACK Received
    STATE_FIN_WAIT2 --> STATE_TIME_WAIT: FIN Received
    
    STATE_ESTABLISHED_RECV --> STATE_CLOSE_WAIT: FIN Received
    STATE_CLOSE_WAIT --> STATE_LAST_ACK: FIN Sent
    STATE_LAST_ACK --> [*]: ACK Received
    
    STATE_TIME_WAIT --> [*]: Timeout (2MSL)
```

The state names in the implementation are:
- `STATE_SYN_SENT`
- `STATE_ESTABLISHED_SEND`
- `STATE_ESTABLISHED_RECV` 
- `STATE_CLOSE_WAIT`
- `STATE_LAST_ACK`
- `STATE_FIN_WAIT1_SEND`
- `STATE_FIN_WAIT1_RECV`
- `STATE_FIN_WAIT2`
- `STATE_CLOSING`
- `STATE_TIME_WAIT`

Sources: [src/stack-tcp-core.c:1-52](), [src/stack-tcp-core.c:199-211]()

## 4. Packet Handling and Processing

### 4.1 Connection Establishment

The TCP stack creates connections for port scanning as follows:

1. A TCP Control Block (TCB) is created with initial values
2. A SYN packet is sent to the target port
3. The stack waits for a SYN-ACK response 
4. If a SYN-ACK is received, the port is marked as open
5. For banner grabbing, the connection continues to the established state

During banner grabbing, the stack sends application data and processes responses according to the protocol parser configuration.

Sources: [src/stack-tcp-core.c:651-719]()

### 4.2 Timeouts and Connection Management

The TCP stack implements a sophisticated timeout system to manage connections efficiently:

1. Each TCB has an associated timeout entry
2. A centralized timeout system tracks all pending timeouts
3. Connections are automatically cleaned up after timeout expiration
4. Different timeout values are used for different connection phases:
   - Connection establishment timeout (typically 30 seconds)
   - Hello response timeout (typically 2 seconds)

This ensures that resources aren't consumed by stale connections.

```mermaid
flowchart LR
    subgraph "Timeout System"
        Timeouts["Timeouts Manager"]
    end
    
    subgraph "TCP Connection Table"
        TCB1["TCB #1"]
        TCB2["TCB #2"]
        TCBn["TCB #n"]
    end
    
    Timeouts --> TCB1
    Timeouts --> TCB2
    Timeouts --> TCBn
    
    TCB1 --> |"expire"| Process["stack_incoming_tcp()"]
    TCB2 --> |"expire"| Process
    TCBn --> |"expire"| Process
```

Sources: [src/stack-tcp-core.c:283-329]()

## 5. Application Layer Integration

### 5.1 Banner Grabbing

The custom TCP/IP stack integrates closely with masscan's banner grabbing system. Once a TCP connection is established, the stack hands off data to protocol-specific parsers:

```mermaid
sequenceDiagram
    participant TCPCore as "TCP Core"
    participant TCPApp as "TCP Application Layer"
    participant BannerParsers as "Protocol Parsers"
    participant Output as "Output System"
    
    TCPCore->>TCPApp: APP_CONNECTED (SYN-ACK received)
    TCPApp->>TCPApp: Transition to App_ReceiveHello or App_SendFirst
    
    alt Server sends data first
        TCPCore->>TCPApp: APP_RECV_PAYLOAD
        TCPApp->>BannerParsers: banner_parse()
        BannerParsers->>BannerParsers: Process protocol data 
    else Client sends data first
        TCPApp->>TCPCore: Send protocol hello
        TCPCore->>TCPApp: APP_SEND_SENT
        TCPApp->>TCPApp: Transition to App_ReceiveNext
        TCPCore->>TCPApp: APP_RECV_PAYLOAD (response data)
        TCPApp->>BannerParsers: banner_parse()
    end
    
    BannerParsers->>Output: Store banner data
    
    TCPCore->>TCPApp: APP_CLOSE (FIN received)
    TCPApp->>Output: banner_flush()
```

The application layer handles various states including:
- `App_Connect`: Initial connection state
- `App_ReceiveHello`: Waiting for target's initial response
- `App_ReceiveNext`: Processing additional data from target
- `App_SendFirst`: Sending initial protocol probe
- `App_SendNext`: Sending additional data
- `App_Close`: Closing the connection

Sources: [src/stack-tcp-app.c:11-40](), [src/stack-tcp-app.c:42-218]()

### 5.2 Protocol Handlers

The TCP stack supports various application protocols through a pluggable system:

- HTTP
- SSL/TLS (including heartbleed detection)
- SSH
- SMB
- FTP
- IMAP4
- POP3
- SMTP
- Telnet
- RDP
- VNC

Each protocol has a specific handler that defines:
- Initial probe/hello message
- Response parsing logic
- Protocol-specific state tracking

Protocol handlers can be configured at runtime by setting parameters such as custom HTTP headers or SSL hello messages.

Sources: [src/stack-tcp-core.c:397-567]()

## 6. Performance Optimization

### 6.1 Kernel Bypass

The custom TCP/IP stack achieves high performance by bypassing the operating system kernel in three key areas:

1. **Network Driver Bypass**: Can use PF_RING DNA driver for direct memory access to network hardware
2. **TCP Stack Bypass**: Uses its own TCP implementation instead of the OS stack 
3. **Synchronization Bypass**: Uses lockless "rings" instead of mutexes to avoid system calls

This allows masscan to achieve packet rates of up to 10 million packets per second on suitable hardware.

Sources: [README.md:466-489]()

### 6.2 Memory Efficiency

The TCP stack uses memory efficiently:

1. **Pooled TCB Allocation**: TCP Control Blocks are pre-allocated and reused
2. **Hash-based Lookup**: Fast TCB lookup using a hash of connection parameters
3. **Timeouts-based Cleanup**: Automatic resource reclamation via timeout system

This enables masscan to handle millions of concurrent TCP connections with minimal memory overhead.

```mermaid
flowchart LR
    subgraph "TCB Allocation"
        NewTCB["New Connection"] --> |"Allocate TCB"| ActivePool["Active TCBs"]
        ActivePool --> |"Destroy TCB"| FreedList["Freed TCB List"]
        FreedList --> |"Reuse TCB"| ActivePool
    end
    
    subgraph "TCB Lookup"
        Packet["Incoming Packet"] --> |"Hash(src,dst,ports)"| HashTable["Hash Table"]
        HashTable --> |"Lookup"| TCB["Found TCB"]
    end
```

Sources: [src/stack-tcp-core.c:651-719](), [src/stack-tcp-core.c:753-782](), [src/stack-tcp-core.c:836-925]()

## 7. Usage and Operational Considerations

### 7.1 Potential Conflicts with OS TCP/IP Stack

Since masscan uses its own TCP/IP stack, conflicts can occur with the operating system's stack:

1. When a target sends a SYN-ACK, the OS may respond with RST, terminating the connection
2. Local firewalls may block or interfere with masscan's packets
3. NAT or stateful firewalls may track connections incorrectly

To avoid these issues, use one of these approaches:

| Approach | Implementation | Pros | Cons |
|----------|----------------|------|------|
| Separate IP address | `--source-ip <ip>` | Most reliable solution | Requires additional IP configuration |
| Firewall source port | Configure OS firewall for masscan's source port | Works on most systems | Requires firewall configuration |
| PF_RING mode | Use PF_RING ZC adapters | Highest performance | Requires special hardware/drivers |

Sources: [README.md:105-169]()

### 7.2 Configuration Options

Masscan provides several configuration options related to the TCP/IP stack:

1. **Connection Timeout**: Sets how long to wait for responses (`--connection-timeout`)
2. **Hello Timeout**: Sets how long to wait for initial banner data (`--hello-timeout`)
3. **Protocol Selection**: Sets which protocol parsers to use (`--hello http/ssl/etc`)
4. **Custom Protocol Parameters**: Sets protocol-specific options like HTTP headers

These settings can be adjusted based on scanning requirements and network conditions.

Sources: [src/stack-tcp-core.c:475-497]()

## 8. Limitations and Design Tradeoffs

The custom TCP/IP stack has some inherent limitations:

1. **Simplified Implementation**: Only implements TCP features needed for scanning
2. **Limited Error Handling**: Less robust than full OS TCP/IP stacks for edge cases
3. **No Congestion Control**: Uses fixed rate limiting rather than dynamic congestion windows
4. **Focused on Scanning**: Optimized for port scanning rather than general TCP communication

These tradeoffs are intentional design decisions that prioritize scanning performance over general-purpose networking functionality.

Sources: [README.md:17-23]()

---

# Page: Packet Processing

# Packet Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/crypto-blackrock2.c](src/crypto-blackrock2.c)
- [src/crypto-lcg.c](src/crypto-lcg.c)
- [src/main-initadapter.c](src/main-initadapter.c)
- [src/main-listscan.c](src/main-listscan.c)
- [src/misc-rstfilter.c](src/misc-rstfilter.c)
- [src/proto-preprocess.c](src/proto-preprocess.c)
- [src/proto-preprocess.h](src/proto-preprocess.h)
- [src/rawsock.h](src/rawsock.h)
- [src/syn-cookie.c](src/syn-cookie.c)
- [src/syn-cookie.h](src/syn-cookie.h)

</details>



This document describes how masscan processes incoming network packets. It explains the process of receiving raw packets from network interfaces, parsing their protocol layers, extracting relevant information, and matching responses with the original probe packets. This is a critical part of masscan's operation as it allows the scanner to efficiently process responses at high speeds while maintaining a stateless design.

For information about generating and sending packets, see [Packet Templates](#3.3). For details on how masscan uses its custom TCP/IP stack, see [Custom TCP/IP Stack](#4.2).

## Overview of Packet Processing

Packet processing in masscan involves several key steps:

1. Receiving raw frames from network interfaces
2. Preprocessing and parsing protocol layers
3. Extracting IP addresses, ports and other protocol information
4. Matching responses with original probes using SYN cookies
5. Filtering unnecessary packets (like duplicate RSTs)
6. Passing recognized packets to banner grabbing systems

The packet processing system is designed to be lightweight and efficient, focusing only on extracting the minimum information necessary for scanning purposes. Unlike full-featured packet analyzers, it doesn't verify checksums or perform deep packet inspection unless absolutely necessary.

```mermaid
flowchart TD
    RawPacket["Raw Packet Data"] --> Preprocess["preprocess_frame()"]
    Preprocess --> |"Parse Ethernet"| EthernetHeader["Ethernet Header Processing"]
    EthernetHeader --> |"Parse IP"| IPHeader["IP Header Processing"]
    IPHeader --> |"Parse TCP/UDP/ICMP"| TransportHeader["Transport Layer Processing"]
    TransportHeader --> |"Fill PreprocessedInfo"| ParsedInfo["Protocol Information"]
    ParsedInfo --> |"Match with request"| SynCookie["SYN Cookie Verification"]
    SynCookie --> |"Accept/Filter"| RSTFilter["RST Filtering"]
    RSTFilter --> |"Application Data"| Banner["Banner System"]
```

Sources: [src/proto-preprocess.c](), [src/syn-cookie.c](), [src/misc-rstfilter.c]()

## Packet Reception

Masscan uses raw sockets to receive packets directly from network interfaces. This approach bypasses the operating system's TCP/IP stack, allowing for more efficient packet processing at high scan rates.

The packet reception process begins in the receive thread, which continually polls for incoming packets using the `rawsock_recv_packet()` function. This function provides raw packet data along with timestamps, which are then passed to the preprocessing system.

```mermaid
classDiagram
    class Adapter {
        adapter_type
        link_type
        pcap/PF_RING handle
        transmit_queue
        receive_function
    }
    
    class ReceiveThread {
        thread_handle
        Adapter* adapter
        process_packet()
    }
    
    class rawsock_recv_packet {
        receive packets from interface
    }
    
    ReceiveThread --> Adapter: uses
    ReceiveThread --> rawsock_recv_packet: calls
    rawsock_recv_packet --> "preprocess_frame()": passes data to
```

Sources: [src/rawsock.h:139-144]()

Key features of the packet reception system:

- Support for multiple adapter types (pcap, PF_RING, raw sockets)
- Timestamps for accurate response time measurements
- Ability to ignore packets sent by masscan itself to avoid self-scanning
- Configurable filtering using BPF filters

The packet reception system is initialized during adapter setup as shown in [src/main-initadapter.c](), which configures the appropriate adapter type based on command-line options.

## Packet Preprocessing

The core of masscan's packet processing is the preprocessing system implemented in [src/proto-preprocess.c](). This component is responsible for parsing received frames and extracting protocol information.

### Preprocessor Data Structure

The main data structure used throughout packet processing is `PreprocessedInfo`, which stores all extracted information:

```c
struct PreprocessedInfo {
    const unsigned char *mac_src;
    const unsigned char *mac_dst;
    const unsigned char *mac_bss;
    unsigned ip_offset;     /* 14 for normal Ethernet */
    unsigned ip_version;    /* 4 or 6 */
    unsigned ip_protocol;   /* 6 for TCP, 11 for UDP */
    unsigned ip_length;     /* length of total packet */
    unsigned ip_ttl;
    const unsigned char *_ip_src;
    const unsigned char *_ip_dst;
    ipaddress src_ip;
    ipaddress dst_ip;
    unsigned transport_offset;  /* 34 for normal Ethernet */
    unsigned transport_length;
    union {
        unsigned port_src;
        unsigned opcode;
    };
    unsigned port_dst;
    unsigned app_offset; /* start of TCP payload */
    unsigned app_length; /* length of TCP payload */
    int found;
    int found_offset;
};
```

Sources: [src/proto-preprocess.h:31-57]()

### Protocol Parsing Process

The preprocessing function `preprocess_frame()` is the central function that implements protocol parsing. It walks through the packet from the link layer up to the application layer, identifying each protocol and extracting relevant information.

```mermaid
flowchart TD
    subgraph "preprocess_frame Function"
        Start["Start"] --> LinkType["Determine Link Type"]
        LinkType --> |"PCAP_DLT_EN10MB"| ParseEthernet["Parse Ethernet"]
        LinkType --> |"PCAP_DLT_NULL"| ParseNull["Parse Null/Loopback"]
        LinkType --> |"PCAP_DLT_LINUX_SLL"| ParseSLL["Parse Linux Cooked"]
        LinkType --> |"PCAP_DLT_RAW"| ParseRaw["Parse Raw IP"]
        LinkType --> |"Other"| ParseOther["Parse Other Link Types"]
        
        ParseEthernet --> Ethertype["Check Ethertype"]
        Ethertype --> |"0x0800"| ParseIPv4["Parse IPv4"]
        Ethertype --> |"0x86DD"| ParseIPv6["Parse IPv6"]
        Ethertype --> |"0x0806"| ParseARP["Parse ARP"]
        Ethertype --> |"0x8100"| ParseVLAN["Parse VLAN"]
        
        ParseIPv4 --> IPProtocol["Check IP Protocol"]
        ParseIPv6 --> IPProtocol
        
        IPProtocol --> |"TCP (6)"| ParseTCP["Parse TCP"]
        IPProtocol --> |"UDP (17)"| ParseUDP["Parse UDP"]
        IPProtocol --> |"ICMP (1)"| ParseICMP["Parse ICMP"]
        
        ParseTCP --> ExtractPorts["Extract Ports"]
        ParseUDP --> ExtractPorts
        
        ExtractPorts --> AppOffset["Calculate App Offset/Length"]
        
        AppOffset --> Return["Return PreprocessedInfo"]
    end
```

Sources: [src/proto-preprocess.c:51-629]()

The parsing process begins by identifying the link layer type (Ethernet, Linux SLL, etc.) and then proceeds to parse higher-layer protocols. At each step, the function populates the `PreprocessedInfo` structure with the discovered information.

Key parsing steps include:

1. **Link Layer Parsing**: Identifies the frame type and extracts MAC addresses
2. **Network Layer Parsing**: Parses IPv4/IPv6 headers and extracts IP addresses
3. **Transport Layer Parsing**: Identifies TCP/UDP/ICMP and extracts ports
4. **Application Layer Offset**: Calculates the offset to application data for banner grabbing

A notable aspect of the preprocessor is its use of the `VERIFY_REMAINING` macro, which ensures that the parser doesn't attempt to read beyond the end of the packet, preventing buffer overflows:

```c
#define VERIFY_REMAINING(n,f) if (offset+(n) > length) return 0; else {info->found_offset=offset; info->found=f;}
```

Sources: [src/proto-preprocess.c:46]()

## Response Matching with SYN Cookies

Masscan uses a stateless design, which means it doesn't maintain connection state information. Instead, it uses SYN cookies to match incoming responses with the original probes.

### SYN Cookie Generation

When masscan sends a probe packet, it encodes identifying information into the TCP sequence number. When a response comes back, it can extract this information from the acknowledgment number to determine which probe triggered the response.

```mermaid
sequenceDiagram
    participant Scanner as "Masscan Scanner"
    participant Target as "Target System"
    
    Note over Scanner: Generate SYN cookie from<br/>source/destination IPs and ports
    Scanner->>Target: SYN packet with sequence number = cookie
    Target->>Scanner: SYN-ACK with acknowledgment number = cookie + 1
    Note over Scanner: Extract cookie from ACK number<br/>Match with original probe
```

Sources: [src/syn-cookie.c:116-171]()

The SYN cookie is calculated using the `syn_cookie()` function, which creates a hash of the source and destination IP addresses and ports:

```c
uint64_t
syn_cookie(ipaddress ip_them, unsigned port_them,
           ipaddress ip_me, unsigned port_me,
           uint64_t entropy)
{
    // Calls appropriate version-specific function (IPv4 or IPv6)
    // Returns a hash that uniquely identifies this connection
}
```

The actual hash calculation uses the SipHash-2-4 algorithm, which provides a secure and efficient way to generate these cookies.

## RST Packet Filtering

When scanning large networks, masscan may receive numerous RST (reset) packets. To prevent these packets from overwhelming the processing system, masscan implements an RST filter.

```mermaid
flowchart TD
    RSTPacket["Incoming RST Packet"] --> RSTFilter["RST Filter"]
    RSTFilter --> |"First few RSTs"| Process["Process Normally"]
    RSTFilter --> |"Subsequent RSTs from same src/dst"| Discard["Discard Packet"]
    
    subgraph "RST Filter Implementation"
        Hash["Hash src/dst IP:port"] --> Bucket["Lookup in Bucket"]
        Bucket --> |"Increment Counter"| Check["Check Counter Value"]
        Check --> |"< 15"| AllowRST["Allow RST"]
        Check --> |">= 15"| DropRST["Drop RST"]
        EmptyRandom["Periodically Empty Random Bucket"]
    end
```

Sources: [src/misc-rstfilter.c:61-133]()

The RST filter works by:

1. Hashing the source/destination IP:port combination
2. Using this hash to lookup a counter in a bucket array
3. Incrementing the counter each time an RST is seen from the same connection
4. Filtering out RSTs once the counter reaches a threshold
5. Periodically emptying random buckets to prevent the filter from becoming too restrictive

This approach allows masscan to acknowledge the first few RST packets from a connection but ignore subsequent ones, significantly reducing processing overhead during large scans.

## Integration with Banner System

After a packet has been processed and matched with its corresponding probe, it may be passed to the banner grabbing system for further analysis. This happens when masscan is configured to grab banners from open ports.

The processed packet information, particularly the application data offset and length, is used by the banner system to extract protocol-specific information like HTTP headers, SSL certificates, or SSH banners.

```mermaid
flowchart LR
    subgraph "Packet Processing"
        Preprocess["preprocess_frame()"] --> Match["Match with probe"]
        Match --> |"Open port detected"| Banner["Banner System"]
    end
    
    subgraph "Banner System"
        Banner --> ProtocolDetect["Protocol Detection"]
        ProtocolDetect --> |"HTTP"| HTTPParser["HTTP Parser"]
        ProtocolDetect --> |"SSL"| SSLParser["SSL Parser"]
        ProtocolDetect --> |"SSH"| SSHParser["SSH Parser"]
        ProtocolDetect --> |"Other"| OtherParsers["Other Parsers"]
    end
```

Sources: [src/proto-preprocess.c:143-147](), [src/proto-preprocess.c:159-163](), [src/proto-preprocess.c:172-175]()

## Performance Considerations

The packet processing system in masscan is designed for maximum performance, with several optimizations:

1. **Minimal Parsing**: Only the necessary protocol fields are parsed
2. **No Checksum Verification**: To save processing time
3. **Efficient Memory Usage**: Direct access to packet data rather than copying
4. **Stateless Design**: Using SYN cookies instead of maintaining connection state
5. **RST Filtering**: To handle high volumes of reset packets

These optimizations allow masscan to process incoming packets at high rates, which is essential for its ability to scan the entire Internet in under 5 minutes at full speed.

## Conclusion

The packet processing system is a critical component of masscan that enables its high-performance scanning capabilities. By efficiently receiving, parsing, and matching network packets, it allows the scanner to operate at unprecedented speeds while maintaining accuracy.

The system's stateless design, optimization for minimal processing, and integration with other masscan components like the banner system make it a highly effective solution for large-scale network scanning.

---

# Page: Banner Grabbing and Protocol Parsing

# Banner Grabbing and Protocol Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/masscan-app.c](src/masscan-app.c)
- [src/masscan-app.h](src/masscan-app.h)
- [src/proto-banner1.c](src/proto-banner1.c)
- [src/proto-banner1.h](src/proto-banner1.h)

</details>



## Purpose and Scope

This document describes Masscan's banner grabbing and protocol parsing subsystem, which identifies and extracts information from application layer protocols during scanning operations. Banner grabbing occurs after port discovery, where Masscan attempts to identify the service running on an open port and collect identifying information about it.

The system described here is responsible for:
- Identifying application protocols based on initial response patterns
- Parsing protocol-specific data to extract meaningful information
- Managing the state of banner grabbing connections
- Integrating with Masscan's asynchronous scanning architecture

For details on how banner data is reported in output files, see [Output and Reporting](#6). For information about how network connections are established, see [Network Interface Management](#4).

## Architecture Overview

The banner grabbing subsystem consists of three main components: the protocol identification system, protocol-specific parsers, and the connection state management system. These components work together to identify and extract meaningful information from network services.

```mermaid
flowchart TD
    subgraph "Banner Grabbing System"
        Banner1["Banner1 Structure"] --> SMACK["SMACK Pattern Matcher"]
        Banner1 --> ProtocolParsers["Protocol Parsers"]
        Banner1 --> PayloadTable["Protocol Payloads Table"]
        
        SMACK --> |"Identifies Protocol"| PatternList["Pattern List (patterns[])"]
        ProtocolParsers --> |"Contains"| HTTP["HTTP Parser"]
        ProtocolParsers --> |"Contains"| SSL["SSL Parser"]
        ProtocolParsers --> |"Contains"| SSH["SSH Parser"]
        ProtocolParsers --> |"Contains"| SMB["SMB Parser"]
        ProtocolParsers --> |"Contains"| OtherParsers["Other Parsers..."]
    end
    
    RawData["Raw Network Data"] --> |"banner1_parse()"| SMACK
    SMACK --> |"Protocol identified"| ProtocolParsers
    ProtocolParsers --> BannerOutput["Banner Output"]
```

The core structure `Banner1` manages all aspects of banner grabbing and contains references to protocol patterns and parsers. During scanning, when a response is received from a target, the `banner1_parse()` function is called to process the data, first identifying the protocol and then extracting relevant information.

Sources: [src/proto-banner1.h:22-45](), [src/proto-banner1.c:495-636](), [src/proto-banner1.c:113-325]()

## System Initialization

The banner grabbing system is initialized by the `banner1_create()` function, which sets up the pattern matcher and registers parsers for various protocols.

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant Banner1 as "banner1_create()"
    participant SMACK as "SMACK Pattern Matcher"
    participant Parsers as "Protocol Parsers"
    
    Main->>Banner1: Call to initialize
    Banner1->>SMACK: smack_create("banner1", SMACK_CASE_INSENSITIVE)
    loop For each protocol pattern
        Banner1->>SMACK: smack_add_pattern(pattern, length, id, is_anchored)
    end
    Banner1->>SMACK: smack_compile()
    
    loop For each protocol port
        Banner1->>Parsers: Register parser for port (e.g., HTTP on 80, SSL on 443)
    end
    
    loop For each protocol parser
        Banner1->>Parsers: Call init function (e.g., banner_http.init())
    end
    
    Banner1-->>Main: Return initialized Banner1 structure
```

The initialization process:
1. Creates a `Banner1` structure
2. Initializes the SMACK pattern matcher with protocol identification patterns
3. Associates protocol parsers with their standard ports (e.g., HTTP on port 80)
4. Initializes each protocol parser

Sources: [src/proto-banner1.c:495-636]()

## Protocol Identification

Masscan uses pattern matching to identify protocols from the first few bytes of a connection response. This is handled by the SMACK pattern matcher, which is configured with patterns for various protocols.

### Pattern Matching System

The protocol identification system uses a table of patterns defined in `patterns[]` array:

```
struct Patterns {
    const char *pattern;        // String pattern to match
    unsigned pattern_length;    // Length of the pattern
    unsigned id;                // Protocol ID when matched
    unsigned is_anchored;       // Whether pattern must match at beginning
    unsigned extra;             // Additional protocol-specific flags
};
```

For example, HTTP is identified by the pattern "HTTP/1.", SSH by "SSH-1." or "SSH-2.", and SSL by various binary patterns that match SSL handshake messages.

Sources: [src/proto-banner1.c:34-106](), [src/proto-banner1.h:310-333]()

### Protocol Identification Process

```mermaid
flowchart TD
    Start["Receive Data"] --> FirstPass["First Pass Processing"]
    FirstPass --> ProtoCheck{"Protocol Already\nIdentified?"}
    
    ProtoCheck -->|"No (PROTO_NONE or PROTO_HEUR)"| SmackSearch["SMACK Search for Pattern"]
    ProtoCheck -->|"Yes"| SpecificParser["Call Protocol-Specific Parser"]
    
    SmackSearch --> MatchFound{"Pattern Match\nFound?"}
    MatchFound -->|"No"| StoreHeur["Store as Heuristic Data"]
    MatchFound -->|"Yes"| SetProto["Set app_proto to Matched Protocol"]
    
    SetProto --> ReProcess["Reprocess Data with Protocol Parser"]
    ReProcess --> SpecificParser
    
    SpecificParser --> Done["Processing Complete"]
```

When data is received:
1. If the protocol is not yet identified (state is `PROTO_NONE` or `PROTO_HEUR`), the SMACK matcher searches for protocol patterns
2. If a pattern is matched, the protocol is identified and the state is updated
3. The data is then passed to the appropriate protocol-specific parser
4. If no pattern matches, the data is stored for later identification when more data arrives

Sources: [src/proto-banner1.c:113-186]()

## Banner Parsing Flow

Once a protocol is identified, banner parsing follows this general flow:

```mermaid
flowchart TD
    Start["Banner1_parse() Called"] --> ProtocolCheck{"Check Protocol\nState"}
    
    ProtocolCheck -->|"PROTO_NONE/PROTO_HEUR"| IdentifyProtocol["Identify Protocol\nvia Pattern Matching"]
    ProtocolCheck -->|"Known Protocol"| SpecificParser["Call Protocol-Specific Parser"]
    
    IdentifyProtocol --> ProtocolMatch{"Pattern\nMatched?"}
    ProtocolMatch -->|"No"| StoreBuffer["Store in Buffer\nfor Later Matching"]
    ProtocolMatch -->|"Yes"| UpdateState["Update Protocol State"]
    
    UpdateState --> ReprocessBuffer["Reprocess Any\nBuffered Data"]
    ReprocessBuffer --> SpecificParser
    
    SpecificParser --> HTTP["HTTP Parser"]
    SpecificParser --> SSL["SSL Parser"]
    SpecificParser --> SSH["SSH Parser"]
    SpecificParser --> SMB["SMB Parser"]
    SpecificParser --> Other["Other Parsers..."]
    
    HTTP --> Extract["Extract Protocol-Specific\nInformation"]
    SSL --> Extract
    SSH --> Extract
    SMB --> Extract
    Other --> Extract
    
    Extract --> AddOutput["Add to Banner Output"]
    
    AddOutput --> Done["Return"]
```

The `banner1_parse()` function handles this flow, delegating to protocol-specific parsers once a protocol is identified.

Sources: [src/proto-banner1.c:113-325]()

## Protocol-Specific Parsers

Each supported protocol has a dedicated parser that extracts relevant information. These parsers are implemented as `ProtocolParserStream` structures:

```c
struct ProtocolParserStream {
    const char *name;           // Name of the parser
    unsigned port;              // Default port
    const void *hello;          // Initial probe message
    size_t hello_length;        // Length of hello message
    enum StreamFlags flags;     // Parser flags
    int (*selftest)(void);      // Self-test function
    void *(*init)(struct Banner1 *); // Initialization function
    void (*parse)(...);         // Main parsing function
    void (*cleanup)(...);       // Cleanup function
    void (*transmit_hello)(...); // Function to send hello message
    struct ProtocolParserStream *next; // For linked list of parsers
};
```

The protocol parsers are registered in the `Banner1` structure and are called when their specific protocol is identified.

### Main Protocol Parsers

Masscan includes parsers for many common protocols, including:

| Protocol | Description | Key Information Extracted |
|----------|-------------|---------------------------|
| HTTP     | Web server protocol | Server header, title, HTML content |
| SSL/TLS  | Secure communications | Certificate details, SSL version |
| SSH      | Secure Shell | SSH version, server software |
| SMB      | Windows file sharing | Server information, domain |
| FTP      | File Transfer Protocol | Server banner, version |
| SMTP     | Simple Mail Transfer | Server version, greeting |
| Telnet   | Remote terminal | Login banner |
| RDP      | Remote Desktop | Server details |
| VNC      | Virtual Network Computing | Version information |
| Memcached | Memory caching system | Server statistics |

Sources: [src/proto-banner1.c:187-316](), [src/proto-banner1.h:277-303]()

## Connection State Management

Banner grabbing connections maintain state through the `StreamState` structure:

```c
struct StreamState {
    unsigned state;             // Current parse state
    unsigned remaining;         // Remaining bytes to process
    unsigned short port;        // Port number
    unsigned short app_proto;   // Identified protocol
    unsigned is_sent_sslhello:1; // Flag for SSL hello status
    struct BannerBase64 base64; // For base64 decoding
    
    union {
        struct SSLRECORD ssl;   // SSL-specific state
        struct VNCSTUFF vnc;    // VNC-specific state
        struct FTPSTUFF ftp;    // FTP-specific state
        // Other protocol-specific states...
    } sub;
};
```

This structure maintains both general connection state and protocol-specific state (in the `sub` union), allowing parsers to resume where they left off when more data arrives.

Sources: [src/proto-banner1.h:244-264]()

## Protocol Payloads and Probes

For active banner grabbing, Masscan sends protocol-specific probe messages to elicit responses from services. These probes are defined in the `ProtocolParserStream` structures:

```mermaid
flowchart TD
    subgraph "Banner1 Structure"
        PayloadTable["payloads.tcp[port]"]
    end
    
    subgraph "Protocol Probes"
        HTTP_Probe["HTTP: GET / HTTP/1.1\r\n\r\n"]
        SSL_Probe["SSL: Client Hello"]
        SSH_Probe["SSH: No initial probe"]
        Other_Probes["Other Protocol Probes"]
    end
    
    PayloadTable -->|"Port 80"| HTTP_Parser["HTTP Parser"]
    PayloadTable -->|"Port 443"| SSL_Parser["SSL Parser"]
    PayloadTable -->|"Port 22"| SSH_Parser["SSH Parser"]
    PayloadTable -->|"Other Ports"| Other_Parsers["Other Parsers"]
    
    HTTP_Parser -->|"hello field"| HTTP_Probe
    SSL_Parser -->|"hello field"| SSL_Probe
    SSH_Parser -->|"hello field"| SSH_Probe
    Other_Parsers -->|"hello field"| Other_Probes
```

The probe messages are registered during initialization in the `banner1_create()` function, which associates parsers with specific ports.

Sources: [src/proto-banner1.c:330-469](), [src/proto-banner1.c:522-608]()

## Protocol Enumeration and Naming

Protocols are identified by enum values defined in `ApplicationProtocol`:

```c
enum ApplicationProtocol {
    PROTO_NONE,        // No protocol identified
    PROTO_HEUR,        // In heuristic identification mode
    PROTO_SSH1,        // SSH version 1
    PROTO_SSH2,        // SSH version 2
    PROTO_HTTP,        // HTTP protocol
    PROTO_FTP,         // File Transfer Protocol
    // ... many more protocols
};
```

These enum values are used throughout the banner grabbing system to identify which protocol a connection is using, and to tag the banner data appropriately in the output.

Sources: [src/masscan-app.h:8-49](), [src/masscan-app.c:8-57]()

## Integration with Main Scanning Process

The banner grabbing system integrates with Masscan's main scanning process as follows:

```mermaid
sequenceDiagram
    participant Scanner as "Main Scanner"
    participant Adapter as "Network Adapter"
    participant RxThread as "Receive Thread"
    participant BannerSys as "Banner System"
    participant Output as "Output System"
    
    Scanner->>Adapter: Send SYN Packet
    Adapter-->>RxThread: Receive SYN-ACK
    RxThread->>Scanner: Report Open Port
    
    alt Banner Grabbing Enabled
        Scanner->>Adapter: Complete TCP Handshake
        Scanner->>Adapter: Send Protocol Probe
        Adapter-->>RxThread: Receive Banner Response
        RxThread->>BannerSys: banner1_parse(data)
        BannerSys->>BannerSys: Identify Protocol
        BannerSys->>BannerSys: Parse Protocol Data
        BannerSys->>Output: Report Banner Results
    end
```

When a port is found open and banner grabbing is enabled:
1. Masscan completes the TCP connection
2. It sends an appropriate protocol probe for the port
3. When a response is received, it's passed to `banner1_parse()`
4. The identified protocol and extracted information are reported in the output

Sources: [src/proto-banner1.c:113-325]()

## Adding New Protocol Support

To add support for a new protocol, you need to:

1. Add a new protocol enum value in `ApplicationProtocol`
2. Create a protocol parser structure (`ProtocolParserStream`)
3. Implement the parser's initialization and parsing functions
4. Add protocol identification patterns to the `patterns[]` array
5. Register the parser in `banner1_create()`

This extensible architecture allows Masscan to be easily extended with support for additional protocols.

Sources: [src/proto-banner1.c:495-636](), [src/proto-banner1.c:34-106]()

## Self-Testing Mechanism

The banner grabbing system includes a self-testing mechanism that verifies the correct functionality of the system. The `banner1_selftest()` function tests the core functionality, and each protocol parser typically includes its own self-test function.

These tests ensure that protocol identification and parsing work correctly, particularly after code changes.

Sources: [src/proto-banner1.c:705-842]()

## Conclusion

The banner grabbing and protocol parsing subsystem is a core component of Masscan that provides rich information about services running on open ports. Its modular architecture supports many common protocols and can be extended to support additional ones.

The system's integration with Masscan's asynchronous scanning architecture allows for efficient banner grabbing without sacrificing scanning speed, making it a powerful tool for network reconnaissance and service identification.

---

# Page: Protocol Identification System

# Protocol Identification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/masscan-app.c](src/masscan-app.c)
- [src/masscan-app.h](src/masscan-app.h)
- [src/proto-banner1.c](src/proto-banner1.c)
- [src/proto-banner1.h](src/proto-banner1.h)
- [src/smack.h](src/smack.h)
- [src/smack1.c](src/smack1.c)
- [src/smackqueue.c](src/smackqueue.c)
- [src/smackqueue.h](src/smackqueue.h)

</details>



The Protocol Identification System is a core component of masscan responsible for determining which application-layer protocol is being used in scanned network traffic. It uses pattern matching to identify protocols based on their characteristic signatures, then delegates to protocol-specific parsers for detailed banner extraction and analysis.

For information about specific protocol parsers, see [HTTP and SSH Parsing](#5.2) and [SSL Protocol Parsing](#5.3).

## System Overview

The Protocol Identification System integrates pattern matching technology with protocol-specific parsing to accurately identify and extract information from various network protocols.

```mermaid
flowchart TD
    RawData["Raw Network Data"] --> Preprocess["Preprocess Frame"]
    Preprocess --> PatternMatch["Pattern Matching (SMACK)"]
    PatternMatch --> |"Protocol Identified"| SpecificParser{"Protocol-Specific Parser"}
    
    SpecificParser --> |"HTTP"| HTTP["HTTP Parser"]
    SpecificParser --> |"SSL/TLS"| SSL["SSL Parser"]
    SpecificParser --> |"SSH"| SSH["SSH Parser"]
    SpecificParser --> |"SMB"| SMB["SMB Parser"]
    SpecificParser --> |"Others"| OtherP["Other Parsers"]
    
    HTTP --> BannerOutput["Banner Output"]
    SSL --> BannerOutput
    SSH --> BannerOutput
    SMB --> BannerOutput
    OtherP --> BannerOutput
```

Sources: [src/proto-banner1.c:108-325](), [src/proto-banner1.h:109-168]()

## Protocol Identification Flow

When masscan receives network data, it follows a systematic process to identify protocols:

```mermaid
flowchart TD
    Start["Start"] --> Unknown{"Protocol Known?"}
    
    Unknown -->|"No (PROTO_NONE or PROTO_HEUR)"| PatternMatch["Use SMACK Pattern Matching"]
    PatternMatch -->|"Match Found"| SetProtocol["Set app_proto in StreamState"]
    PatternMatch -->|"No Match"| AppendHeur["Store in HEUR buffer"]
    
    Unknown -->|"Yes"| SpecificParser["Call Protocol-Specific Parser"]
    SetProtocol --> Reparse["Reparse Stored Data"]
    Reparse --> SpecificParser
    
    SpecificParser --> ParseData["Parse Protocol Data"]
    ParseData --> ExtractBanner["Extract Banner Information"]
    ExtractBanner --> Output["Return Protocol ID"]
```

Sources: [src/proto-banner1.c:113-325]()

## Pattern Matching System

The pattern matching system uses an Aho-Corasick implementation called SMACK (Simple Multipattern Acker). This algorithm enables efficient matching of multiple patterns simultaneously.

### Protocol Patterns

Protocols are identified by matching characteristic byte patterns defined in the `patterns[]` array:

| Pattern | Length | Protocol ID | Flags | Extra |
|---------|--------|-------------|-------|-------|
| "SSH-1." | 6 | PROTO_SSH1 | SMACK_ANCHOR_BEGIN | 0 |
| "SSH-2." | 6 | PROTO_SSH2 | SMACK_ANCHOR_BEGIN | 0 |
| "HTTP/1." | 7 | PROTO_HTTP | SMACK_ANCHOR_BEGIN | 0 |
| "220-" | 4 | PROTO_FTP | SMACK_ANCHOR_BEGIN | 0 |
| "220 " | 4 | PROTO_FTP | SMACK_ANCHOR_BEGIN | 1 |
| "\x16\x03\x01" | 3 | PROTO_SSL3 | SMACK_ANCHOR_BEGIN | 0 |
| *and many others...* | | | | |

Sources: [src/proto-banner1.c:34-105]()

### Pattern Structure

Each pattern is defined using the `Patterns` structure:

```mermaid
classDiagram
    class Patterns {
        +const char* pattern
        +unsigned pattern_length
        +unsigned id
        +unsigned is_anchored
        +unsigned extra
    }
```

- **pattern**: Byte sequence characteristic of the protocol
- **pattern_length**: Length of the pattern in bytes
- **id**: Protocol ID from the ApplicationProtocol enum
- **is_anchored**: Flags for pattern matching behavior
- **extra**: Additional information for disambiguation

Sources: [src/proto-banner1.h:310-333](), [src/proto-banner1.c:34-105]()

## SMACK Pattern Matching Engine

The SMACK (Simple Multipattern Acker) engine is an implementation of the Aho-Corasick algorithm used for efficient pattern matching.

```mermaid
classDiagram
    class SMACK {
        +char* name
        +unsigned is_nocase
        +unsigned is_anchor_begin
        +unsigned is_anchor_end
        +transition_t* table
    }
    
    class Banner1 {
        +SMACK* smack
        +ProtocolParserStream* payloads[65536]
        +BannerParser parser[PROTO_end_of_list]
    }
    
    Banner1 "1" *-- "1" SMACK : contains
```

The engine is initialized in `banner1_create()` where patterns are registered:

```mermaid
sequenceDiagram
    participant Create as banner1_create()
    participant SMACK as smack_create()
    participant Add as smack_add_pattern()
    participant Compile as smack_compile()
    
    Create->>SMACK: Create SMACK engine (case-insensitive)
    loop For each pattern
        Create->>Add: Add pattern to SMACK
    end
    Create->>Compile: Compile pattern state machine
```

Sources: [src/smack1.c:399-420](), [src/proto-banner1.c:495-518](), [src/smack.h:38-62]()

## Protocol State Management

The system tracks the protocol state through the `StreamState` structure:

```mermaid
classDiagram
    class StreamState {
        +unsigned state
        +unsigned remaining
        +unsigned short port
        +unsigned short app_proto
        +unsigned is_sent_sslhello
        +union sub
    }
```

- **state**: Current state in the protocol state machine
- **app_proto**: Identified protocol (from ApplicationProtocol enum)
- **port**: Port number for context
- **sub**: Protocol-specific state information

Sources: [src/proto-banner1.h:244-264]()

## Protocol-Specific Parsers

After protocol identification, the system delegates to protocol-specific parsers defined in the `ProtocolParserStream` structure:

```mermaid
classDiagram
    class ProtocolParserStream {
        +const char* name
        +unsigned port
        +const void* hello
        +size_t hello_length
        +enum StreamFlags flags
        +parse()
        +init()
        +cleanup()
    }
    
    class Banner1 {
        +struct {
            ProtocolParserStream* tcp[65536]
        } payloads
    }
    
    Banner1 "1" *-- "*" ProtocolParserStream : contains
```

Sources: [src/proto-banner1.h:277-303](), [src/proto-banner1.c:188-316]()

## Default Protocol-Port Mappings

The system includes default mappings between port numbers and protocols:

```mermaid
flowchart LR
    subgraph "Port to Protocol Mapping"
        Port80["Port 80"] --> HTTP["HTTP"]
        Port443["Port 443"] --> SSL["SSL/TLS"]
        Port22["Port 22"] --> SSH["SSH"]
        Port25["Port 25"] --> SMTP["SMTP"]
        Port21["Port 21"] --> FTP["FTP"]
        Port23["Port 23"] --> Telnet["Telnet"]
        Port445["Port 445"] --> SMB["SMB"]
    end
```

These mappings are established in `banner1_create()`:

Sources: [src/proto-banner1.c:522-542](), [src/proto-banner1.c:547-608]()

## Handling Ambiguous Protocols

Some protocols have similar signatures that require additional context for disambiguation:

```mermaid
flowchart TD
    Signature["220 " Signature] --> Check{"Check Port Number"}
    Check -->|"Port 25 or 587"| SMTP["Identify as SMTP"]
    Check -->|"Other Ports"| FTP["Identify as FTP"]
```

This is handled in the pattern matching process:

```c
if (patterns[x].extra == 1) {
    if (tcb_state->port == 25 || tcb_state->port == 587)
        proto = PROTO_SMTP;
}
```

Sources: [src/proto-banner1.c:148-152]()

## Protocol Enumeration

All supported protocols are defined in the `ApplicationProtocol` enum:

| Protocol ID | Name | Description |
|-------------|------|-------------|
| PROTO_NONE | None | Unknown protocol |
| PROTO_HEUR | Heuristic | Temporary state during identification |
| PROTO_SSH1 | SSH v1 | Secure Shell version 1 |
| PROTO_SSH2 | SSH v2 | Secure Shell version 2 |
| PROTO_HTTP | HTTP | Hypertext Transfer Protocol |
| PROTO_FTP | FTP | File Transfer Protocol |
| PROTO_SSL3 | SSL/TLS | Secure Sockets Layer |
| PROTO_SMB | SMB | Server Message Block |
| *and many others...* | | |

Sources: [src/masscan-app.h:8-49](), [src/masscan-app.c:9-57]()

## Integration with Banner System

The Protocol Identification System is a key component of the larger Banner System:

```mermaid
flowchart TD
    subgraph "Packet Processing"
        RawData["Raw Network Data"] --> Preprocess["Preprocess Frame"]
    end
    
    subgraph "Protocol Identification"
        Preprocess --> PatternMatch["SMACK Pattern Matching"]
        PatternMatch --> |"Protocol ID"| StreamState["Update StreamState.app_proto"]
    end
    
    subgraph "Banner Processing"
        StreamState --> ProtocolParser["Protocol-Specific Parser"]
        ProtocolParser --> BannerOutput["Banner Output"]
    end
    
    subgraph "Result Reporting"
        BannerOutput --> OutputFormat["Format Results"]
        OutputFormat --> FinalOutput["Output Results"]
    end
```

Sources: [src/proto-banner1.c:113-325](), [src/proto-banner1.h:342-348]()

## Initialization Process

The Protocol Identification System is initialized during Banner System creation:

```mermaid
sequenceDiagram
    participant Main as main()
    participant Banner as banner1_create()
    participant SMACK as smack_create()
    participant Parsers as "Protocol Parsers"
    
    Main->>Banner: Create Banner system
    Banner->>SMACK: Create pattern matching engine
    loop For each pattern
        Banner->>SMACK: Add protocol pattern
    end
    Banner->>SMACK: Compile pattern machine
    loop For common ports
        Banner->>Banner: Map port to default protocol
    end
    loop For each protocol
        Banner->>Parsers: Initialize protocol parser
    end
```

Sources: [src/proto-banner1.c:495-636]()

This system enables masscan to efficiently identify protocols from raw network traffic, handling a wide range of application-layer protocols with minimal overhead and maximum accuracy.

---

# Page: HTTP and SSH Parsing

# HTTP and SSH Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [src/proto-http.c](src/proto-http.c)
- [src/proto-http.h](src/proto-http.h)
- [src/proto-ssh.c](src/proto-ssh.c)
- [src/proto-ssh.h](src/proto-ssh.h)

</details>



This document explains how masscan parses HTTP and SSH protocols during banner grabbing operations. These protocol parsers are key components of the banner grabbing system (see [Protocol Identification System](#5.1) for how protocols are initially detected). The parsers use byte-by-byte state machines to efficiently extract information from server responses without needing to buffer entire messages.

## Overview and Architecture

The HTTP and SSH parsers in masscan are designed to extract meaningful information from server responses while using minimal memory. Both parsers follow a similar pattern:

1. Initialize protocol-specific data structures
2. Send an initial protocol-specific probe
3. Process incoming responses byte-by-byte using state machines
4. Extract and report relevant information

### Protocol Parsing Architecture

```mermaid
flowchart TD
    subgraph "Banner System" 
        Banner["Banner1 System"]
        ProtoParsers["Protocol Parser Registry"]
        Banner -->|registers| ProtoParsers
        
        subgraph "Protocol Parsers"
            HTTP["HTTP Parser"]
            SSH["SSH Parser"]
            SSL["SSL Parser"]
            Others["Other Parsers..."]
        end

        ProtoParsers --> HTTP
        ProtoParsers --> SSH
        ProtoParsers --> SSL
        ProtoParsers --> Others
    end
    
    Banner -->|feed packets| HTTP
    Banner -->|feed packets| SSH
    
    HTTP -->|extracts| HTTPOutput["HTTP Information<br>(Server, Title, etc)"]
    SSH -->|extracts| SSHOutput["SSH Information<br>(Banner, Version, etc)"]
    
    TcpStack["Custom TCP Stack"] -->|received data| Banner
    Banner -->|send responses| TcpStack
    
    subgraph "Inputs/Outputs"
        ReceiveData["RX Thread"] -->|packets| TcpStack
        TcpStack -->|responses| TransmitData["TX Thread"]
        HTTPOutput --> OutputFormat["Output Formatting"]
        SSHOutput --> OutputFormat
    end
```

Sources: [src/proto-http.c:466-467](), [src/proto-ssh.c:200-204](), [README.md:85-103]()

## HTTP Parsing System

The HTTP parser is designed to extract information like server headers, HTML titles, and other metadata from HTTP responses. It uses a byte-by-byte state machine that allows it to process incomplete responses efficiently.

### HTTP Parser Initialization

When masscan initializes the HTTP protocol parser, it:

1. Creates a SMACK pattern matcher for HTTP header fields (Server, Content-Length, etc.)
2. Creates a SMACK pattern matcher for HTML tags (Title, etc.)
3. Sets up the HTTP hello message used to probe targets

Sources: [src/proto-http.c:432-466]()

### HTTP State Machine

The HTTP parser implements a state machine that processes each byte independently:

```mermaid
stateDiagram-v2
    [*] --> State0: Start
    State0 --> State1: "H"
    State1 --> State2: "T"
    State2 --> State3: "T"
    State3 --> State4: "P"
    State4 --> State5: "/"
    State5 --> State6: digit or "."
    State6 --> State7: digit or space
    State7 --> FIELD_START: newline
    
    FIELD_START --> FIELD_NAME: any char except newline
    FIELD_START --> CONTENT: double newline
    
    FIELD_NAME --> FIELD_COLON: ":"
    FIELD_COLON --> FIELD_VALUE: any non-space
    FIELD_VALUE --> FIELD_START: newline
    
    CONTENT --> CONTENT_TAG: "<" tag detected
    CONTENT_TAG --> CONTENT_FIELD: ">"
    CONTENT_FIELD --> CONTENT: "<"
    
    note right of State0: HTTP protocol signature validation
    note right of FIELD_START: Process header fields
    note right of CONTENT: Process HTML content
```

Sources: [src/proto-http.c:487-690]()

### HTTP Field Extraction

The HTTP parser extracts various fields from responses:

| Field Type | Description | Storage |
|------------|-------------|---------|
| Server     | Web server software | PROTO_HTTP_SERVER |
| HTML Title | Page title | PROTO_HTML_TITLE |
| Full HTML  | Complete HTML content (when enabled) | PROTO_HTML_FULL |
| Raw HTTP   | Raw HTTP response | PROTO_HTTP |

Sources: [src/proto-http.c:26-34](), [src/proto-http.c:612-628]()

### HTTP Request Customization

Masscan allows customizing the HTTP probe request:

```mermaid
classDiagram
    class HttpCustomization {
        http_change_requestline() Modify method/URL/version
        http_change_field() Add/remove/modify headers
    }
    
    class RequestLine {
        Method GET/POST/etc
        URL Path to request
        Version HTTP protocol version
    }
    
    class HeaderFields {
        User-Agent
        Host
        Connection
        Custom Fields...
    }

    HttpCustomization --> RequestLine: Modifies
    HttpCustomization --> HeaderFields: Modifies
```

Sources: [src/proto-http.h:9-32](), [src/proto-http.c:124-382]()

## SSH Parsing System

The SSH parser handles SSH protocol banner exchange and protocol negotiation to extract version and configuration information from SSH servers.

### SSH Parser Components

The SSH parser includes:

1. A predefined SSH banner: `SSH-2.0-OPENSSH_7.9`
2. Predefined key exchange initialization and new keys messages
3. A state machine to handle the SSH protocol flow

Sources: [src/proto-ssh.c:8-46]()

### SSH State Machine

The SSH parser implements a state machine that follows the SSH protocol:

```mermaid
stateDiagram-v2
    [*] --> BANNER: Start
    BANNER --> LENGTH_1: Banner received
    
    state "Packet Length Processing" as PacketLength {
        LENGTH_1 --> LENGTH_2: First byte
        LENGTH_2 --> LENGTH_3: Second byte
        LENGTH_3 --> LENGTH_4: Third byte 
        LENGTH_4 --> PADDING_LENGTH: Fourth byte
    }
    
    PADDING_LENGTH --> MESSAGE_CODE: Process padding length
    
    MESSAGE_CODE --> MSG_KEY_EXCHANGE_INIT: Code 0x14
    MESSAGE_CODE --> MSG_NEW_KEYS: Code 0x15
    MESSAGE_CODE --> CHECK_LENGTH: Other codes
    
    MSG_KEY_EXCHANGE_INIT --> CHECK_LENGTH: Send key exchange
    MSG_NEW_KEYS --> BEFORE_END: Send new keys
    
    CHECK_LENGTH --> LENGTH_1: Packet complete
    BEFORE_END --> END: Packet complete
    
    END --> [*]: Close connection
    
    note right of BANNER: Exchange SSH banner
    note right of PacketLength: Parse 4-byte packet length
    note right of MESSAGE_CODE: Determine message type
```

Sources: [src/proto-ssh.c:52-178]()

## Integration with Banner System

Both HTTP and SSH parsers are registered with the Banner system during initialization:

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant Banner as "Banner1 System"
    participant HTTP as "HTTP Parser"
    participant SSH as "SSH Parser"
    participant TCP as "TCP Stack"
    
    Main->>Banner: banner1_create()
    Banner->>HTTP: http_init()
    Note over HTTP: Initialize HTTP parser
    HTTP-->>Banner: Register parser
    
    Banner->>SSH: ssh_init()
    Note over SSH: Initialize SSH parser
    SSH-->>Banner: Register parser
    
    Main->>Banner: Start scanning
    
    loop For each open port
        TCP->>Banner: Packet received
        Banner->>Banner: Determine protocol
        
        alt HTTP Protocol
            Banner->>HTTP: http_parse()
            HTTP->>TCP: Send HTTP request
            TCP-->>HTTP: Receive HTTP response
            HTTP->>Banner: Extract HTTP fields
        else SSH Protocol
            Banner->>SSH: ssh_parse()
            SSH->>TCP: Send SSH banner
            TCP-->>SSH: Receive SSH response
            SSH->>Banner: Extract SSH banner
        end
        
        Banner->>Main: Report banner results
    end
```

Sources: [src/proto-http.c:946-951](), [src/proto-ssh.c:200-204]()

## Implementation Details

### HTTP Parser Implementation

The HTTP parser uses a function called `http_parse()` that processes each byte of the HTTP response. Key features include:

- Tracks parser state across multiple packets
- Uses the SMACK pattern matching engine to identify header fields
- Extracts server information and HTML titles
- Handles incomplete responses gracefully
- Captures full HTML content when requested

Sources: [src/proto-http.c:487-690]()

### SSH Parser Implementation

The SSH parser uses a function called `ssh_parse()` to process SSH protocol messages:

- Processes the initial SSH banner exchange
- Handles SSH key exchange messages
- Responds with appropriate SSH protocol messages
- Captures the full SSH banner information

A unique aspect of the SSH parser is how it simulates SSH protocol negotiation to extract more information from the server.

Sources: [src/proto-ssh.c:52-178]()

## Key Data Structures

### HTTP Parser Structures

| Structure/Variable | Purpose |
|-------------------|---------|
| `banner_http` | Protocol parser registration structure |
| `http_fields[]` | Patterns for HTTP header fields |
| `html_fields[]` | Patterns for HTML tags |
| `http_hello[]` | Default HTTP request template |

Sources: [src/proto-http.c:26-44](), [src/proto-http.c:386-396](), [src/proto-http.c:946-951]()

### SSH Parser Structures

| Structure/Variable | Purpose |
|-------------------|---------|
| `banner_ssh` | Protocol parser registration structure |
| `PAYLOAD_BANNER` | SSH banner string |
| `PAYLOAD_KEY_EXHANGE_INIT` | SSH key exchange payload |
| `PAYLOAD_NEWKEYS` | SSH new keys payload |

Sources: [src/proto-ssh.c:8-46](), [src/proto-ssh.c:200-204]()

## Conclusion

The HTTP and SSH parsers in masscan exemplify the program's efficient approach to protocol analysis. By using byte-by-byte state machines rather than buffering entire responses, these parsers can extract meaningful information while maintaining masscan's high-performance scanning capabilities.

For information about other protocol parsers, see [SSL Protocol Parsing](#5.3) and [SMB and Other Protocol Parsing](#5.4).

---

# Page: SSL Protocol Parsing

# SSL Protocol Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/proto-banner1.c](src/proto-banner1.c)
- [src/proto-banner1.h](src/proto-banner1.h)
- [src/proto-ssl.c](src/proto-ssl.c)
- [src/proto-ssl.h](src/proto-ssl.h)

</details>



This document provides a technical overview of how masscan parses and processes SSL/TLS protocol data. The SSL parser is designed for high-performance analysis of SSL/TLS handshakes, certificates, and detection of SSL/TLS-related vulnerabilities such as Heartbleed and POODLE. For information about general protocol identification, see [Protocol Identification System](#5.1).

## Overview

The SSL Protocol Parser in masscan is designed to extract valuable information from SSL/TLS connections, including:

- SSL/TLS version information
- Supported cipher suites
- X.509 certificates
- Server names (from certificates)
- Vulnerability indicators (Heartbleed, POODLE, Ticketbleed)

The parser is implemented using a "streaming state-machine" approach that allows it to process data without having to reassemble TCP segments, making it extremely memory-efficient and capable of handling millions of concurrent connections.

Sources: [src/proto-ssl.c:1-47](), [src/proto-ssl.h:1-33]()

## Architecture and Components

The SSL parser operates within the larger banner grabbing framework of masscan. It is registered as a protocol handler for ports typically associated with SSL/TLS services.

```mermaid
flowchart TD
    subgraph "Banner System"
        BannerMain["banner1_parse()"]
        BannerCreate["banner1_create()"]
    end
    
    subgraph "SSL Parser Components"
        SSLRecord["ssl_parse_record()"]
        Handshake["parse_handshake()"]
        ServerHello["parse_server_hello()"]
        ServerCert["parse_server_cert()"]
        Heartbeat["parse_heartbeat()"]
        Alert["parse_alert()"]
    end
    
    subgraph "X.509 Processing"
        X509["x509_decode()"]
        Base64["banout_append_base64()"]
    end
    
    BannerMain --> SSLRecord
    SSLRecord --> Handshake
    SSLRecord --> Heartbeat
    SSLRecord --> Alert
    Handshake --> ServerHello
    Handshake --> ServerCert
    ServerCert --> X509
    ServerCert --> Base64
```

Sources: [src/proto-banner1.c:113-325](), [src/proto-ssl.c:891-1053]()

### Protocol Identification

SSL/TLS connections are identified in several ways:

1. By port number - common SSL ports like 443 are registered in the banner system
2. By pattern matching - SSL record headers like `\x16\x03\x01` are detected by the pattern matcher

When SSL is detected, the `ssl_parse_record()` function takes over the parsing.

Sources: [src/proto-banner1.c:34-64](), [src/proto-banner1.c:525-546]()

## SSL Record Parsing

SSL/TLS uses a record-based protocol structure. Each record begins with a 5-byte header:

```
+--------+
|  type  |
+--------+--------+
|ver-mjr |ver-mnr |
+--------+--------+
|      length     |
+--------+--------+
```

The SSL parser processes these records using state machines that can span across packet boundaries.

```mermaid
stateDiagram-v2
    [*] --> START
    START --> VERSION_MAJOR: Type (20-24)
    VERSION_MAJOR --> VERSION_MINOR: Major=3
    VERSION_MINOR --> LENGTH0: Minor (0-3)
    LENGTH0 --> LENGTH1: First length byte
    LENGTH1 --> CONTENTS: Second length byte
    CONTENTS --> START: Content processed
    CONTENTS --> CONTENTS: More content
    
    START --> UNKNOWN: Invalid data
    VERSION_MAJOR --> UNKNOWN: Invalid version
    
    UNKNOWN --> [*]
```

Sources: [src/proto-ssl.c:891-1053]()

### Record Types

The SSL parser handles several types of records:

| Record Type | Value | Purpose |
|-------------|-------|---------|
| Change Cipher Spec | 20 | Signal encryption parameter changes |
| Alert | 21 | Error notifications |
| Handshake | 22 | Connection establishment |
| Application Data | 23 | Encrypted application data |
| Heartbeat | 24 | Connection keep-alive and Heartbleed testing |

Sources: [src/proto-ssl.c:995-1027]()

## Handshake Processing

The handshake protocol is the most complex part of SSL/TLS. It contains multiple message types, each with its own format:

```mermaid
flowchart TD
    subgraph "Handshake Parser"
        HS["parse_handshake()"]
        TypeCheck["Check handshake type"]
    end
    
    subgraph "Handshake Types"
        ServerHello["Server Hello (2)"]
        Certificate["Certificate (11)"]
        ServerDone["Server Done (14)"]
        OtherTypes["Other Types"]
    end
    
    subgraph "Specialized Parsers"
        ParseHello["parse_server_hello()"]
        ParseCert["parse_server_cert()"]
    end
    
    HS --> TypeCheck
    TypeCheck --> ServerHello
    TypeCheck --> Certificate
    TypeCheck --> ServerDone
    TypeCheck --> OtherTypes
    
    ServerHello --> ParseHello
    Certificate --> ParseCert
    ServerDone --> HeartbleedTest["Send Heartbleed test"]
```

Sources: [src/proto-ssl.c:522-652]()

### Server Hello Parsing

The Server Hello message contains critical information such as:

- SSL/TLS version
- Selected cipher suite
- Compression method
- Extensions (including heartbeat)

The parser extracts this information and adds it to the banner output.

```mermaid
stateDiagram-v2
    [*] --> VERSION_MAJOR
    VERSION_MAJOR --> VERSION_MINOR
    VERSION_MINOR --> TIME0: Record version
    TIME0 --> TIME1
    TIME1 --> TIME2
    TIME2 --> TIME3
    TIME3 --> RANDOM: Server random
    RANDOM --> SESSION_LENGTH
    SESSION_LENGTH --> SESSION_ID
    SESSION_ID --> CIPHER0
    CIPHER0 --> CIPHER1: Cipher suite
    CIPHER1 --> COMPRESSION
    COMPRESSION --> LENGTH0: Extensions length
    LENGTH0 --> LENGTH1
    LENGTH1 --> EXT_TAG0
    EXT_TAG0 --> EXT_TAG1: Extension type
    EXT_TAG1 --> EXT_LEN0
    EXT_LEN0 --> EXT_LEN1
    EXT_LEN1 --> EXT_DATA: Normal extension
    EXT_LEN1 --> EXT_DATA_HEARTBEAT: Heartbeat extension
    
    EXT_DATA --> EXT_TAG0: Next extension
    EXT_DATA_HEARTBEAT --> EXT_DATA
```

Sources: [src/proto-ssl.c:127-339]()

### Certificate Parsing

The certificate parsing extracts X.509 certificates sent by the server. The data is:

1. Parsed to extract information like subject name, issuer, validity dates
2. Optionally BASE64 encoded and included in the output

```mermaid
stateDiagram-v2
    [*] --> LEN0
    LEN0 --> LEN1
    LEN1 --> LEN2: Total length
    LEN2 --> CLEN0
    CLEN0 --> CLEN1
    CLEN1 --> CLEN2: Certificate length
    CLEN2 --> CERT: Initialize x509 parser
    CERT --> CLEN0: Next certificate
    CERT --> [*]: End of certificates
```

Sources: [src/proto-ssl.c:370-495]()

## Vulnerability Detection

The SSL parser is designed to detect several SSL/TLS vulnerabilities:

### Heartbleed Detection

The parser can detect and exploit the Heartbleed vulnerability by:

1. Checking if the server supports the heartbeat extension
2. Sending a malformed heartbeat request after the handshake
3. Analyzing the response to check if sensitive memory is leaked

Sources: [src/proto-ssl.c:668-775](), [src/proto-ssl.c:583-588]()

### POODLE Detection

POODLE (Padding Oracle On Downgraded Legacy Encryption) is detected by:

1. Checking for SSLv3 support
2. Analyzing alert messages when attempting TLS_FALLBACK_SCSV

Sources: [src/proto-ssl.c:788-867](), [src/proto-ssl.c:179-182]()

### Ticketbleed Detection

Ticketbleed is detected by examining the session ID length in the Server Hello message:

```c
if (banner1->is_ticketbleed && remaining > 16) {
    banout_append(banout, PROTO_VULN, "SSL[ticketbleed] ", 17);
}
```

Sources: [src/proto-ssl.c:226-228]()

## Data Structures

The SSL parser uses several key data structures to maintain state:

### SSLRECORD Structure

The main structure for tracking the SSL parsing state:

```c
struct SSLRECORD {
    unsigned char type;
    unsigned char version_major;
    unsigned char version_minor;

    struct {
        unsigned state;
        unsigned char type;
        unsigned remaining;
    } handshake;

    union {
        struct {
            unsigned state;
        } all;
        struct SSL_SERVER_HELLO server_hello;
        struct SSL_SERVER_CERT server_cert;
        struct SSL_SERVER_ALERT server_alert;
    } x;
};
```

Sources: [src/proto-banner1.h:77-98]()

### SSL_SERVER_HELLO Structure

Tracks parsing state for the Server Hello message:

```c
struct SSL_SERVER_HELLO {
    unsigned state;
    unsigned remaining;
    unsigned timestamp;
    unsigned short cipher_suite;
    unsigned short ext_tag;
    unsigned short ext_remaining;
    unsigned char compression_method;
    unsigned char version_major;
    unsigned char version_minor;
};
```

Sources: [src/proto-banner1.h:53-63]()

### SSL_SERVER_CERT Structure

Tracks certificate parsing state:

```c
struct SSL_SERVER_CERT {
    unsigned state;
    unsigned remaining;
    struct {
        unsigned remaining;
    } sub;
    struct CertDecode x509;
};
```

Sources: [src/proto-banner1.h:64-71]()

## SSL Client Hello Generation

The parser initially sends an SSL Client Hello message to initiate the handshake. This is generated by the `ssl_hello()` function, which creates a message with:

- A specific SSL/TLS version
- A set of supported cipher suites
- Various extensions including heartbeat (for Heartbleed testing)

Two templates are available:
- Standard template (`ssl_hello_template`) for general SSL scanning
- TLS 1.2 template (`ssl_12_hello_template`) with more modern options

Sources: [src/proto-ssl.c:1076-1105](), [src/proto-ssl.c:1114-1119](), [src/proto-ssl.c:1224-1254]()

## Integration with Banner System

The SSL parser is registered with the banner system during initialization:

```c
b->payloads.tcp[443] = (void*)&banner_ssl;   /* HTTP/s */
b->payloads.tcp[465] = (void*)&banner_ssl;   /* SMTP/s */
b->payloads.tcp[990] = (void*)&banner_ssl;   /* FTP/s */
// ... many other SSL ports
```

The `banner_ssl` structure defines the parser's interface:

```c
struct ProtocolParserStream banner_ssl = {
    "ssl", 443, ssl_hello_template, sizeof(ssl_hello_template)-1,
    SF__close, /* send FIN after the hello */
    ssl_selftest,
    ssl_init,
    ssl_parse_record,
    0,
    0,
    &banner_ssl_12,
};
```

Sources: [src/proto-banner1.c:530-608](), [src/proto-ssl.c:1442-1451]()

## Summary

The SSL Protocol Parser in masscan provides comprehensive SSL/TLS connection analysis capabilities with minimal memory usage. Its streaming state-machine approach allows for efficient processing of protocol data without the need for reassembly, making it ideal for large-scale scanning. The parser can extract valuable information about SSL/TLS connections and detect common vulnerabilities, making it a powerful tool for security scanning.

---

# Page: SMB and Other Protocol Parsing

# SMB and Other Protocol Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pixie-backtrace.c](src/pixie-backtrace.c)
- [src/proto-banner1.c](src/proto-banner1.c)
- [src/proto-banner1.h](src/proto-banner1.h)
- [src/proto-ntlmssp.c](src/proto-ntlmssp.c)
- [src/proto-smb.c](src/proto-smb.c)
- [src/proto-tcp-telnet.c](src/proto-tcp-telnet.c)
- [src/proto-x509.c](src/proto-x509.c)
- [src/proto-x509.h](src/proto-x509.h)

</details>



This document describes how masscan identifies and parses SMB (Server Message Block) protocol packets and other similar application-layer protocols. It covers the pattern matching system used for initial protocol detection, specific SMB parsing mechanisms, NTLMSSP authentication extraction, and briefly covers other protocol parsers in the codebase. For information about HTTP, SSH, and SSL parsing, see [HTTP and SSH Parsing](#5.2) and [SSL Protocol Parsing](#5.3).

## Protocol Detection Architecture

Masscan identifies protocols through a two-stage approach: first by port numbers, and then by examining the actual protocol data with pattern matching. This allows it to correctly identify protocols even when running on non-standard ports.

```mermaid
flowchart TD
    subgraph "Initial Protocol Detection"
        RawData["Raw Network Data"] --> PatternMatch["Smack Pattern Matching"]
        PatternMatch --> |"Protocol Identified"| SpecificParser{"Protocol-Specific Parser"}
    end
    
    subgraph "Protocol-Specific Parsers"
        SpecificParser --> |"0x00 0x00 ** 0xFF SMB"| SMB["SMB Parser"]
        SpecificParser --> |"0xFF 0xFB 0x01..."| Telnet["Telnet Parser"]
        SpecificParser --> |"0x03 0x00..."| RDP["RDP Parser"]
        SpecificParser --> |"Other Signatures"| OtherParsers["Other Parsers"]
    end

    subgraph "SMB Processing"
        SMB --> SMB1["SMB1 Parser"]
        SMB --> SMB2["SMB2 Parser"]
        SMB1 --> NTLMSSP["NTLMSSP Authentication"]
        SMB1 --> |"Extract Fields"| SMBFields["Domain, Computer Name, OS, Version"]
    end
```

Sources: [src/proto-banner1.c:34-106](), [src/proto-banner1.c:113-325]()

## Protocol Identification System

The protocol identification system uses the "Smack" pattern matcher, an implementation of the Aho-Corasick algorithm, to efficiently identify protocols based on their unique byte patterns.

### Pattern Matching for Protocol Identification

Each protocol has one or more signature patterns that are compared against incoming data. For SMB specifically, masscan looks for these patterns:

```mermaid
flowchart LR
    subgraph "SMB Protocol Signatures"
        direction TB
        SMBHeader1["0x00 0x00 ** 0xFF SMB"] --> SMB["SMB Protocol"]
        SMBHeader2["0x00 0x00 ** 0xFE SMB"] --> SMB
        PosSessionResp["0x82 0x00 0x00 0x00"] --> SMB
        ErrorCodes["Error Responses\n0x83 0x00 0x00 0x01..."] --> SMB
    end
```

Sources: [src/proto-banner1.c:34-44]()

These patterns are stored in a global `patterns` array that is initialized when masscan starts. The pattern matching system uses flags like `SMACK_ANCHOR_BEGIN` to indicate patterns that must appear at the beginning of the data.

### Protocol Parser Selection

Once a protocol is identified, masscan selects the appropriate protocol-specific parser:

```mermaid
classDiagram
    class Banner1 {
        +SMACK* smack
        +ProtocolParserStream* payloads[65536]
        +parse() 
    }
    
    class ProtocolParserStream {
        +char* name
        +unsigned port
        +void* hello
        +size_t hello_length
        +init()
        +parse()
    }
    
    Banner1 "1" *-- "*" ProtocolParserStream : contains
    
    class banner_smb0 {
        +init()
        +parse()
    }
    
    class banner_smb1 {
        +init()
        +parse()
    }
    
    ProtocolParserStream <|-- banner_smb0
    ProtocolParserStream <|-- banner_smb1
```

Sources: [src/proto-banner1.h:303-303](), [src/proto-banner1.c:524-525]()

## SMB Protocol Parsing

Server Message Block (SMB) is a protocol used for file sharing, printer sharing, and general network communication between computers. Masscan supports parsing both SMB1 and SMB2 protocols.

### SMB Protocol Versions

Masscan recognizes several SMB dialect strings to identify the versions:

- "NT LM 0.12" - Windows 2000
- "SMB 2.002" (0x0202) - Vista
- "SMB 2.???" (0x02FF) - Windows 7, Windows 2008
- "PC NETWORK PROGRAM 1.0" - MS-DOS
- "MICROSOFT NETWORKS 1.03" - MS-DOS
- "MICROSOFT NETWORKS 3.0" - MS-DOS
- "LANMAN 1.0" - OS/2
- "LM1.2X002" - OS/2

Sources: [src/proto-smb.c:18-39]()

### SMB Data Structure

The SMB parser extracts information from the protocol headers and maintains this information in a structured format:

```mermaid
classDiagram
    class SMBSTUFF {
        +unsigned nbt_state
        +unsigned char nbt_type
        +unsigned char nbt_flags
        +unsigned is_printed_ver
        +unsigned is_printed_guid
        +unsigned is_printed_time
        +unsigned is_printed_boottime
        +unsigned nbt_length
        +unsigned nbt_err
        +smb1 header
        +smb2 header
        +parms parameters
        +SpnegoDecode spnego
    }
    
    class Smb72_Negotiate {
        +uint16_t DialectIndex
        +uint16_t SecurityMode
        +uint64_t SystemTime
        +uint32_t SessionKey
        +uint32_t Capabilities
        +uint16_t ServerTimeZone
        +uint8_t ChallengeLength
    }
    
    class Smb73_Setup {
        +uint16_t BlobLength
        +uint16_t BlobOffset
    }
    
    SMBSTUFF "1" *-- "1" Smb72_Negotiate : contains
    SMBSTUFF "1" *-- "1" Smb73_Setup : contains
    SMBSTUFF "1" *-- "1" SpnegoDecode : contains
```

Sources: [src/proto-banner1.h:150-219]()

### SMB Parsing Process

The SMB parser works by processing the incoming data byte-by-byte in a state machine. This approach allows the parser to handle data that arrives in fragments across multiple packets.

```mermaid
sequenceDiagram
    participant Network as "Network Stream"
    participant Banner as "Banner1 Parser"
    participant SMB as "SMB Parser"
    participant NTLMSSP as "NTLMSSP Parser"
    participant Output as "Banner Output"
    
    Network->>Banner: Send Network Data
    Banner->>Banner: Identify Protocol (SMB)
    Banner->>SMB: Dispatch to SMB Parser
    SMB->>SMB: Parse SMB Header
    SMB->>SMB: Extract Dialect, Version, etc.
    
    alt Contains NTLMSSP Data
        SMB->>NTLMSSP: Parse Authentication Data
        NTLMSSP->>NTLMSSP: Extract Domain, Hostname
        NTLMSSP->>Output: Add Domain, Hostname to Output
    end
    
    SMB->>Output: Add OS Version, Server Name to Output
```

Sources: [src/proto-smb.c:230-818](), [src/proto-banner1.c:268-275]()

## NTLMSSP Authentication Parsing

NT LAN Manager Security Support Provider (NTLMSSP) is an authentication protocol often used in SMB sessions. Masscan can extract valuable information from NTLMSSP messages.

### NTLMSSP Message Structure

The NTLMSSP parser extracts information from challenge messages (message type 2), which contain details about the server.

```mermaid
classDiagram
    class NtlmsspDecode {
        +unsigned length
        +unsigned offset
        +unsigned char* buf
    }
    
    class NTLMSSPChallenge {
        +Signature "NTLMSSP\0"
        +MessageType 0x00000002
        +TargetName Fields
        +NegotiateFlags
        +ServerChallenge
        +TargetInfo Fields
        +Version Fields
    }
    
    NtlmsspDecode -- NTLMSSPChallenge : decodes
```

Sources: [src/proto-ntlmssp.c:9-89]()

### NTLMSSP Information Extraction

From NTLMSSP challenge messages, masscan extracts the following information:

- Domain name (both NetBIOS and DNS)
- Computer name (both NetBIOS and DNS)
- Operating system version 
- NTLM protocol version
- Forest/tree name (if available)
- Target name (if available)

Sources: [src/proto-ntlmssp.c:192-226](), [src/proto-ntlmssp.c:170-179]()

## Other Protocol Parsers

In addition to SMB, masscan includes parsers for numerous other protocols that follow a similar pattern-matching approach.

### Other Supported Protocols

The following protocols are supported through similar parsing mechanisms:

| Protocol | Detection Pattern | Information Extracted |
|----------|-------------------|----------------------|
| Telnet   | `\xff\xfb\x01...` | Terminal type, negotiated options |
| RDP      | `\x03\x00\x00\x13...` | Server details |
| VNC RFB  | `RFB 003.xxx\n` | RFB version |
| Memcached | `STAT pid ` | Server information |
| MongoDB  | `{\x22` | Server information |
| HTTP     | `HTTP/1.` | Headers, titles |
| SSH      | `SSH-1.`/`SSH-2.` | Server version |
| FTP      | `220-`/`220 ` | Welcome banner |
| SMTP     | `521 ` | Server information |
| POP3     | `+OK ` | Server banner |
| IMAP4    | `* OK ` | Server banner |

Sources: [src/proto-banner1.c:46-94](), [src/proto-tcp-telnet.c:1-356]()

### Hello Probe Messages

For many protocols, masscan sends "hello" probe messages to elicit a response from the server. These probes are defined in the protocol parser structures:

```mermaid
flowchart TD
    ProbeMsg["Hello Probe Message"] --> |"Send to Target"| Server["Target Server"]
    Server --> |"Response"| Parser["Protocol Parser"]
    Parser --> |"Extract Information"| Output["Banner Output"]
    
    subgraph "Example Hello Probes"
        GenericLines["Generic Lines: \r\n\r\n"]
        DNSVersion["DNS Version: \0\x1E\0\x06..."]
        RedisInfo["Redis: *1\r\n$4\r\ninfo\r\n"]
        DockerVersion["Docker: GET /version HTTP/1.1\r\n\r\n"]
    end
```

Sources: [src/proto-banner1.c:331-489]()

## Integration with Banner System

The protocol parsers integrate with masscan's banner output system to report the extracted information in a structured way.

```mermaid
flowchart LR
    subgraph "Protocol Parsing"
        ProtocolID["Protocol Identification"] --> ProtocolParse["Protocol-Specific Parsing"]
        ProtocolParse --> DataExtract["Data Extraction"]
    end
    
    subgraph "Banner Output"
        DataExtract --> BannerOutput["Banner Output Formatting"]
        BannerOutput --> XMLOutput["XML Output"]
        BannerOutput --> JSONOutput["JSON Output"]
        BannerOutput --> GrepOutput["Grepable Output"]
    end
```

Sources: [src/proto-banner1.c:109-325]()

Each protocol parser adds information to the `BannerOutput` structure, which is then formatted according to the user's selected output format. This creates a consistent reporting mechanism across all supported protocols.

## Conclusion

The SMB and other protocol parsing systems in masscan use a state-machine approach to efficiently parse protocols without requiring complete reassembly of packets. This design allows masscan to handle millions of connections while still extracting valuable information from each protocol. The pattern-matching system for initial protocol identification, combined with protocol-specific parsers, provides a flexible and extensible framework for adding support for additional protocols.

---

# Page: Pattern Matching (Smack)

# Pattern Matching (Smack)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/proto-banner1.c](src/proto-banner1.c)
- [src/proto-banner1.h](src/proto-banner1.h)
- [src/smack.h](src/smack.h)
- [src/smack1.c](src/smack1.c)
- [src/smackqueue.c](src/smackqueue.c)
- [src/smackqueue.h](src/smackqueue.h)

</details>



## 1. Purpose and Overview

The Smack pattern matching system is a highly optimized implementation of the Aho-Corasick algorithm used for efficient multi-pattern string matching in masscan. It serves as the foundation for protocol identification by recognizing characteristic patterns in network traffic. 

The Smack engine is primarily used to identify application protocols from initial network responses, allowing masscan to accurately categorize services even when they're running on non-standard ports.

This document covers the implementation and use of the Smack pattern matching engine. For information about higher-level protocol parsing, see [Banner Grabbing and Protocol Parsing](#5).

Sources: [src/smack.h:1-155](), [src/smack1.c:1-103]()

## 2. Aho-Corasick Algorithm Overview

The Smack engine implements the Aho-Corasick string matching algorithm, which allows for simultaneous matching of multiple patterns by constructing a finite state machine from the input patterns.

### Algorithm Characteristics

- **Deterministic**: Each character in the input is processed exactly once
- **Linear time complexity**: O(n + m + z) where n is the length of the text, m is the total length of patterns, and z is the number of matches
- **Pre-processing**: Patterns are compiled into a state machine before searching begins

```mermaid
flowchart TD
    subgraph "Pattern Compilation"
        A["Add Patterns"] --> B["Generate Prefix State Machine"]
        B --> C["Generate Fail Transitions"]
        C --> D["Link Fail States"]
        D --> E["Optimize State Table"]
    end
    
    subgraph "Pattern Matching"
        S["Start State"] --> P["Process Input Character"]
        P --> M{"Match Found?"}
        M -->|"Yes"| R["Report Match"]
        M -->|"No"| N["Next Character"]
        N --> P
        R --> N
    end
```

Sources: [src/smack1.c:15-62](), [src/smack.h:88-118]()

## 3. Key Concepts and Features

### 3.1 Anchored Patterns

Smack supports pattern anchoring similar to regular expressions:

- **Begin Anchoring (^)**: Patterns that only match at the beginning of input
- **End Anchoring ($)**: Patterns that only match at the end of input

These are implemented as special symbols (CHAR_ANCHOR_START and CHAR_ANCHOR_END) in the alphabet.

### 3.2 Symbol Compression

To reduce memory usage, Smack compresses the input alphabet:

- Maps the full 256-character alphabet to a smaller set of symbols actually used in patterns
- Row widths are resized to the nearest power of two for efficient access
- For case-insensitive matching, upper and lower case characters map to the same symbol

### 3.3 State Machine Storage

The final state machine is stored in a compressed format:

- Uses 16-bit integers (`transition_t`) for state transitions by default
- States are organized to optimize memory access patterns
- Final state machine discards original pattern data after compilation

Sources: [src/smack1.c:185-190](), [src/smack1.c:340-369](), [src/smack.h:13-23]()

## 4. Core Data Structures

The Smack engine is built around several key data structures:

```mermaid
classDiagram
    class SMACK {
        +char* name
        +unsigned is_nocase
        +unsigned is_anchor_begin
        +unsigned is_anchor_end
        +SmackPattern** m_pattern_list
        +unsigned m_pattern_count
        +SmackRow* m_state_table
        +unsigned m_state_count
        +SmackMatches* m_match
        +unsigned char char_to_symbol[ALPHABET_SIZE]
        +unsigned symbol_count
        +unsigned row_shift
        +transition_t* table
    }
    
    class SmackPattern {
        +size_t id
        +unsigned char* pattern
        +unsigned pattern_length
        +unsigned is_anchor_begin
        +unsigned is_anchor_end
        +unsigned is_wildcards
    }
    
    class SmackRow {
        +unsigned m_next_state[ALPHABET_SIZE]
        +unsigned m_fail_state
    }
    
    class SmackMatches {
        +size_t* m_ids
        +unsigned m_count
    }
    
    SMACK "1" *-- "many" SmackPattern : contains
    SMACK "1" *-- "many" SmackRow : temp_during_compilation
    SMACK "1" *-- "many" SmackMatches : match_information
```

### 4.1 SMACK Structure

The main structure representing the pattern matcher:

- Stores patterns during compilation phase
- Contains the compiled state machine for searching
- Manages symbol compression tables
- Tracks matching states and associated pattern IDs

### 4.2 Pattern and Match Tracking

- `SmackPattern`: Stores individual patterns with their identifiers and attributes
- `SmackMatches`: Records which pattern IDs match at a particular state

Sources: [src/smack1.c:227-282](), [src/smack1.c:287-374]()

## 5. API and Usage

### 5.1 Core Functions

The Smack API provides the following key functions:

| Function | Purpose |
|----------|---------|
| `smack_create()` | Creates a new Smack engine instance |
| `smack_add_pattern()` | Registers a pattern with the engine |
| `smack_compile()` | Builds the state machine from registered patterns |
| `smack_search()` | Searches a buffer using callback for matches |
| `smack_search_next()` | Searches a buffer returning match ID |
| `smack_destroy()` | Frees all resources used by the engine |

### 5.2 Typical Usage Pattern

```mermaid
sequenceDiagram
    participant Client
    participant Smack
    
    Client->>Smack: smack_create("name", case_sensitivity)
    loop Add Patterns
        Client->>Smack: smack_add_pattern(smack, pattern, length, id, flags)
    end
    Client->>Smack: smack_compile(smack)
    loop Search Content
        Client->>Smack: smack_search_next(smack, &state, buffer, &offset, length)
        Smack-->>Client: pattern_id or SMACK_NOT_FOUND
    end
    Client->>Smack: smack_destroy(smack)
```

### 5.3 State Management

When searching fragmented content, the state variable must be preserved between calls:

- Initialize to 0 before the first search
- Pass the same state variable to subsequent calls
- This allows matching patterns that cross fragment boundaries

Sources: [src/smack.h:38-118](), [src/smack1.c:399-419](), [src/smack1.c:96-102]()

## 6. Compilation Process

The compilation process creates an efficient state machine from a set of patterns in four main stages:

### 6.1 Prefix Generation

First, the engine builds a trie (prefix tree) from all patterns:

```mermaid
flowchart LR
    subgraph "Prefix Tree Example"
        R["Root"] --> F["F"]
        F --> O["O"]
        O --> O1["O"]
        O --> X["X"]
        O1 --> T["T"]
        X --> Y["Y"]
    end
```

Each node in the trie represents a state that recognizes a specific prefix.

### 6.2 Failure Transitions

Next, "failure transitions" are added to handle partial matches efficiently:

1. For each state that fails to match the next character
2. Find another state that matches the longest possible suffix of the current path
3. Add a transition to that state

### 6.3 State Optimization

The engine performs optimizations:

1. Sorting states to group matches together
2. Compressing the alphabet to reduce table size
3. Creating the final compact transition table

### 6.4 Compilation Stages in Code

1. `smack_stage0_compile_prefixes()`: Creates the initial trie
2. `smack_stage1_generate_fails()`: Generates failure transitions
3. `smack_stage2_link_fails()`: Links failure states for efficient transitions
4. `smack_stage3_sort()`: Optimizes state ordering
5. `smack_stage4_make_final_table()`: Creates the compressed final table

Sources: [src/smack1.c:856-1036](), [src/smack1.c:494-530]()

## 7. Search Algorithm

The search process uses the compiled state machine to efficiently find matches:

```mermaid
flowchart TD
    Start["Start (state=0)"] --> Input["Get Next Input Character"]
    Input --> Transition["Lookup Transition(state, char)"]
    Transition --> NewState["Move to New State"]
    NewState --> IsMatch{"Is Match State?"}
    IsMatch -->|"Yes"| Record["Record Match(es)"]
    IsMatch -->|"No"| NextChar{"More Characters?"}
    Record --> NextChar
    NextChar -->|"Yes"| Input
    NextChar -->|"No"| End["End Search"]
```

### 7.1 Key Search Properties

- Table lookups are optimized using power-of-2 row sizes and shifts
- The search algorithm processes each character exactly once
- Multiple matches can be found at a single state
- State is preserved between fragmented inputs

### 7.2 Handling End-Anchored Patterns

For patterns anchored at the end ($):

1. Normal search processes characters as usual
2. When input is exhausted, `smack_search_end()` is called
3. This checks for any end-anchored patterns that match

Sources: [src/smack.h:88-139](), [src/smack1.c:996-1009]()

## 8. Integration with Protocol Identification

The primary use of Smack in masscan is for protocol identification in the banner system.

### 8.1 Pattern Registration

Protocol patterns are defined in `proto-banner1.c`:

```mermaid
flowchart TD
    subgraph "Protocol Pattern Registration"
        Init["banner1_create()"] --> CreateSmack["Create Smack Engine"]
        CreateSmack --> RegisterPatterns["Register Protocol Patterns"]
        RegisterPatterns --> CompilePatterns["Compile Pattern Matcher"]
    end
    
    subgraph "Protocol Patterns Examples"
        HTTP["HTTP/1."]
        SSH["SSH-2."]
        SSL["SSL Handshake Bytes"]
        SMB["SMB Bytes"]
        FTP["220 "]
    end
    
    RegisterPatterns --> HTTP
    RegisterPatterns --> SSH
    RegisterPatterns --> SSL
    RegisterPatterns --> SMB
    RegisterPatterns --> FTP
```

The `patterns` array defines signature patterns for various protocols with their properties:

- Pattern string (may include binary data)
- Pattern length
- Protocol ID
- Anchor flags
- Extra metadata

### 8.2 Pattern Matching in Protocol Identification

When data is received from a connection:

1. If protocol is unknown, use Smack to identify by pattern
2. Once identified, hand off to protocol-specific parser
3. Extract further information (banners, certificates, etc.)

### 8.3 Protocol Recognition Flow

```mermaid
sequenceDiagram
    participant Connection
    participant Smack
    participant ProtocolParser
    
    Connection->>Smack: Receive Initial Data
    Smack->>Smack: smack_search_next()
    Smack-->>Connection: Protocol ID
    Connection->>ProtocolParser: Hand off to specific parser
    ProtocolParser->>Connection: Extract detailed information
```

Sources: [src/proto-banner1.c:33-105](), [src/proto-banner1.c:114-135](), [src/proto-banner1.c:495-518]()

## 9. Performance Considerations

### 9.1 Memory Optimization

The Smack engine employs several techniques to minimize memory usage:

- Symbol compression reduces row width
- Power-of-2 row sizes enable shift operations instead of multiplications
- 16-bit state identifiers limit state count but reduce memory footprint

### 9.2 Processing Efficiency

- Linear time complexity in the size of the input
- Each character is processed exactly once
- No backtracking required

### 9.3 Limitations

- Limited to 65,535 states with default 16-bit transition type
- Pattern count and complexity directly impact memory usage

Sources: [src/smack1.c:174-179](), [src/smack1.c:383-393](), [src/smack1.c:996-1036]()

## 10. Conclusion

The Smack pattern matching engine is a core component of masscan's protocol identification system. Its efficient implementation of the Aho-Corasick algorithm allows for fast, simultaneous matching of multiple protocol signatures, enabling accurate service identification even on non-standard ports.

By combining this pattern matching capability with protocol-specific parsers, masscan is able to provide detailed information about the services it discovers during scanning operations.

Sources: [src/proto-banner1.c:114-186](), [src/smack.h:38-62]()

---

# Page: Output and Reporting

# Output and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/in-binary.c](src/in-binary.c)
- [src/masscan.h](src/masscan.h)
- [src/out-binary.c](src/out-binary.c)
- [src/out-redis.c](src/out-redis.c)
- [src/output.c](src/output.c)
- [src/output.h](src/output.h)

</details>



The Output and Reporting system in masscan handles how scan results are processed, formatted, and written to various destinations. This system is responsible for saving results in multiple formats (XML, JSON, binary, etc.), transmitting results to external systems like Redis, and providing real-time output to the console.

## Architecture Overview

Masscan's output system uses a plugin-based architecture that allows different output formats to operate through a common interface. Each output format implements a set of functions for initialization, record writing, and cleanup.

### Output System Flow

```mermaid
graph TD
    Results["Scan Results"] --> OutputReportFn["output_report_status()/output_report_banner()"]
    OutputReportFn --> FormatHandler["Format-Specific Functions"]
    FormatHandler --> FileOut["File Output"]
    FormatHandler --> RedisOut["Redis Output"]
    FileOut --> RotationCheck["File Rotation"]
    
    subgraph "Main Output Flow"
        OutputReportFn
        FormatHandler
        FileOut
        RedisOut
        RotationCheck
    end
    
    class Results,OutputReportFn,FormatHandler,FileOut,RedisOut,RotationCheck note
```

Sources: [src/output.c:732-769](), [src/output.c:868-937]()

### Core Data Structures

The output system is built around two main structures:

```mermaid
classDiagram
    class Output {
        FILE* fp
        const OutputType* funcs
        unsigned format
        time_t when_scan_started
        unsigned is_virgin_file: 1
        struct rotate {...}
        unsigned is_banner: 1
        unsigned is_interactive: 1
        unsigned is_show_open: 1
        unsigned is_show_closed: 1
        struct counts {...}
        struct redis {...}
    }
    
    class OutputType {
        const char* file_extension
        void* (*create)(struct Output*)
        void (*open)(struct Output*, FILE*)
        void (*close)(struct Output*, FILE*)
        void (*status)(struct Output*, FILE*, time_t, int, ipaddress, unsigned, unsigned, unsigned, unsigned)
        void (*banner)(struct Output*, FILE*, time_t, ipaddress, unsigned, unsigned, enum ApplicationProtocol, unsigned, const unsigned char*, unsigned)
    }
    
    Output "1" *-- "1" OutputType : uses
```

Sources: [src/output.h:46-130](), [src/output.h:27-41]()

## Supported Output Formats

Masscan offers a variety of output formats to suit different use cases:

| Format | Enum Value | Command Option | Description |
|--------|------------|----------------|-------------|
| Interactive | `Output_Interactive` | `--interactive` | Live output to console (default) |
| Binary | `Output_Binary` | `-oB` | Efficient binary format (native) |
| XML | `Output_XML` | `-oX` | Standard XML format |
| JSON | `Output_JSON` | `-oJ` | JSON format |
| NDJSON | `Output_NDJSON` | `-oD` | Newline-delimited JSON |
| Grepable | `Output_Grepable` | `-oG` | Grep-friendly text format |
| Redis | `Output_Redis` | `--redis` | Output to Redis server |
| Unicornscan | `Output_Unicornscan` | `-oU` | Unicornscan-compatible format |
| Certs | `Output_Certs` | N/A | Certificate output format |
| Hostonly | `Output_Hostonly` | `-oH` | Only outputs host information |
| None | `Output_None` | `--output-format none` | Discards all output |

Sources: [src/masscan.h:49-66](), [src/output.c:420-458]()

### Format Selection and Registration

When an output structure is created, the appropriate output format handler is selected based on the format specified in the configuration:

```
switch (out->format) {
case Output_List:
    out->funcs = &text_output;
    break;
case Output_XML:
    out->funcs = &xml_output;
    break;
case Output_JSON:
    out->funcs = &json_output;
    break;
...
```

Sources: [src/output.c:420-458]()

## Binary Format (Native)

The binary format is masscan's native output format, optimized for efficiency and completeness. It uses a type-length-value (TLV) structure:

1. **Type field** (1+ bytes): Indicates record type (open port, closed port, banner)
2. **Length field** (1+ bytes): Size of the data portion
3. **Data**: Record contents including timestamp, IP, port, etc.

Binary records can be read back with `--readscan` to convert to other formats or filter results after scanning.

**Record Types:**
- `Out_Open2` (6): Open port (IPv4)
- `Out_Closed2` (7): Closed port (IPv4)
- `Out_Banner9` (9): Banner information (IPv4)
- `Out_Open6` (10): Open port (IPv6)
- `Out_Closed6` (11): Closed port (IPv6)
- `Out_Banner6` (13): Banner information (IPv6)

Sources: [src/out-binary.c:102-211](), [src/out-binary.c:293-355](), [src/in-binary.c:583-627]()

## File Management

### File Rotation

Masscan can automatically rotate output files based on time intervals or size limits:

```mermaid
flowchart TD
    Write["Writing Output"] --> Check["Check Rotation Needed?"]
    Check -->|Yes| Do["output_do_rotate()"]
    Check -->|No| Continue["Continue Writing"]
    
    Do --> Flush["Flush Current File"]
    Flush --> Rename["Rename with Timestamp"]
    Rename --> New["Create New File"]
    New --> Headers["Write Format Headers"]
    Headers --> Continue
```

Sources: [src/output.c:509-650](), [src/output.c:654-665]()

File rotation works in these steps:
1. Check if rotation is needed (time elapsed or file size exceeded)
2. Flush any pending output to the current file
3. Rename the current file with a timestamp or sequential index
4. Create a new file with the original name
5. Write format-specific headers to the new file

The rotation system is designed to be robust—if the rotation directory doesn't exist, the program continues writing to the current file and logs errors rather than failing.

### File Naming

When rotation occurs, files are renamed using this pattern:
- For time-based rotation: `YYMMDD-HHMMSS-filename`
- For size-based rotation: `filename-XXXXX.ext`

Sources: [src/output.c:571-603]()

## Redis Integration

Masscan can output results directly to a Redis server for real-time processing or integration with other systems:

```mermaid
graph TD
    Connect["Connect to Redis"] --> Auth["Authenticate (if password set)"]
    Auth --> Ping["Send PING"]
    Ping --> Send["Send Scan Results"]
    Send --> Queue["Queue Management"]
    
    subgraph "Redis Operations"
        Send -->|"SADD host ip"| AddHost["Add IP to hosts"]
        Send -->|"SADD ip port/proto"| AddPort["Add port to IP"]
        Send -->|"SADD ip:port details"| AddDetails["Add scan details"]
    end
```

Sources: [src/out-redis.c:149-192](), [src/out-redis.c:220-316]()

The Redis output mode:
1. Opens a TCP connection to the specified Redis server
2. Authenticates if a password is provided
3. Verifies connection with PING/PONG
4. For each result, sends multiple SADD commands to organize data
5. Manages response queue to ensure reliable delivery

## Output Creation and Processing Flow

### Initialization

When a scan starts, one `Output` structure is created per receive thread:

1. Allocate and initialize the output structure
2. Copy configuration options from the main masscan configuration
3. Link the appropriate output format handler
4. Open the output file (if applicable)
5. Set up rotation schedule (if enabled)

Sources: [src/output.c:376-501]()

### Result Reporting

Two primary functions handle reporting of scan results:

1. `output_report_status`: Reports port status (open/closed)
   - Filters based on configured options (show open/closed)
   - Updates statistics
   - Writes format-specific status record

2. `output_report_banner`: Reports service banner information
   - Normalizes banner data to escape problematic characters
   - Updates statistics
   - Writes format-specific banner record

Both functions check if file rotation is needed before writing output.

Sources: [src/output.c:732-848](), [src/output.c:868-937]()

### Banner Normalization

Service banners may contain control characters, HTML tags, or other problematic content. The `normalize_string` function ensures banner data is suitable for output by escaping non-printable characters:

```
const char *normalize_string(const unsigned char *px, size_t length,
                             char *buf, size_t buf_len)
```

Sources: [src/output.c:130-157]()

## Configuration Options

The output system is configured through several options in the masscan configuration structure:

```c
struct OutputStuff {
    enum OutputFormat format;
    char filename[256];
    char stylesheet[256];
    unsigned is_append: 1;
    bool is_status_ndjson;
    unsigned is_show_open: 1;
    unsigned is_show_closed: 1;
    unsigned is_show_host: 1;
    unsigned is_reason: 1;
    unsigned is_interactive: 1;
    unsigned is_status_updates: 1;
    struct {
        unsigned timeout;
        unsigned offset;
        uint64_t filesize;
        char directory[256];
    } rotate;
}
```

Sources: [src/masscan.h:269-369]()

## Usage Examples

Examples of common output configurations:

```
# Output to XML file
masscan -p 80,443 10.0.0.0/8 -oX scan-results.xml

# Output to binary file with hourly rotation
masscan -p 1-65535 192.168.0.0/16 -oB scan-results.scan --rotate-time 3600 --rotate-dir ./archives

# Output to Redis server
masscan -p 22,80,443 10.0.0.0/8 --redis 192.168.1.100:6379 --redis-password mysecret

# Output both to console and JSON file
masscan -p 80 192.168.0.0/24 -oJ scan-results.json --interactive

# Output only open ports in grepable format
masscan -p 1-1024 10.0.0.0/24 -oG results.grep --open
```

## Implementation of Output Formats

Each output format implements the `OutputType` interface with these functions:

- `open`: Writes format-specific headers
- `close`: Writes format-specific footers
- `status`: Reports port status in the specific format
- `banner`: Reports banner information in the specific format

The format implementations are registered in the output system:

```c
const struct OutputType binary_output = {
    "scan",
    0,
    binary_out_open,
    binary_out_close,
    binary_out_status,
    binary_out_banner,
};
```

Sources: [src/out-binary.c:360-367](), [src/out-redis.c:342-349]()

## Conclusion

The Output and Reporting system in masscan provides flexible options for recording scan results in various formats. Its plugin architecture allows for easy extension with new output formats, while features like file rotation and Redis integration support both long-running scans and integration with other systems.

To read scan results stored in binary format, use the `--readscan` option, which can convert binary output to any other supported format:

```
masscan --readscan previous-scan.scan -oX converted-results.xml
```

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/masscan.8](doc/masscan.8)
- [doc/masscan.8.markdown](doc/masscan.8.markdown)
- [src/in-binary.c](src/in-binary.c)
- [src/out-binary.c](src/out-binary.c)
- [src/out-redis.c](src/out-redis.c)
- [src/output.c](src/output.c)
- [src/output.h](src/output.h)

</details>



This page documents the various output formats supported by masscan and how they work. The output system in masscan is designed as a plugin architecture, allowing for different output formats with a consistent interface. For information about file rotation and management, see [Output File Management](#6.2).

## Output System Overview

Masscan supports multiple output formats for scan results, each implemented as a plugin using a common interface. The output system handles formatting and writing scan results to files or external systems.

```mermaid
graph TD
    subgraph "Scan System"
        ScanEngine["Scan Engine"]
    end
    
    subgraph "Output System"
        OutputManager["Output Manager<br>(output.c)"]
        OutputPlugins["Output Type Plugins"]
        OutputManager --> OutputPlugins
    end
    
    subgraph "Output Formats"
        XMLFormat["XML Format<br>(xml_output)"]
        JSONFormat["JSON Format<br>(json_output)"]
        BinaryFormat["Binary Format<br>(binary_output)"]
        GrepableFormat["Grepable Format<br>(grepable_output)"]
        RedisFormat["Redis Format<br>(redis_output)"]
        OtherFormats["Other Formats..."]
    end
    
    ScanEngine --> |"Port Status/Banner"| OutputManager
    OutputPlugins --> XMLFormat
    OutputPlugins --> JSONFormat
    OutputPlugins --> BinaryFormat
    OutputPlugins --> GrepableFormat
    OutputPlugins --> RedisFormat
    OutputPlugins --> OtherFormats
```

Sources: [src/output.c:1-29](), [src/output.h:19-41]()

## Output Format Selection

Output formats are specified using command-line options when running masscan. Each format has a dedicated set of options.

| Format | Command Options | Description |
|--------|----------------|-------------|
| XML | `--output-format xml` or `-oX <file>` | XML format with detailed scan results |
| JSON | `--output-format json` or `-oJ <file>` | JSON format for structured data |
| NDJSON | `--output-format ndjson` | Newline-delimited JSON format |
| Binary | `--output-format binary` or `-oB <file>` | Compact binary format (most efficient) |
| Grepable | `--output-format grepable` or `-oG <file>` | Nmap-compatible grepable format |
| List | `--output-format list` or `-oL <file>` | Simple list format |
| Redis | `--output-format redis` | Sends results to Redis database |
| Unicornscan | `--output-format unicornscan` | Unicornscan-compatible format |
| Certs | `--output-format certs` | Certificate data format |
| Hostonly | `--output-format hostonly` | Host information only |
| None | `--output-format none` | Suppresses all output |

The format selection is processed in the `output_create()` function, which initializes the appropriate output plugin.

Sources: [src/output.c:419-457](). [doc/masscan.8.markdown:233-262]()

## Output Data Flow

The diagram below illustrates how scan results flow through the output system:

```mermaid
sequenceDiagram
    participant ScanEngine as "Scan Engine"
    participant OutputFuncs as "Output Functions"
    participant FormatPlugin as "Format Plugin"
    participant OutputFile as "Output File/DB"
    
    Note over ScanEngine,OutputFile: Port Status Reporting
    ScanEngine->>OutputFuncs: output_report_status()
    OutputFuncs->>FormatPlugin: plugin->status()
    FormatPlugin->>OutputFile: Write formatted data
    
    Note over ScanEngine,OutputFile: Banner Reporting
    ScanEngine->>OutputFuncs: output_report_banner()
    OutputFuncs->>FormatPlugin: plugin->banner()
    FormatPlugin->>OutputFile: Write formatted data
    
    Note over OutputFuncs,OutputFile: File Rotation (if enabled)
    OutputFuncs->>OutputFuncs: Check rotation time/size
    OutputFuncs->>OutputFile: Close and rename file
    OutputFuncs->>OutputFile: Open new file
```

Sources: [src/output.c:732-936]()

## Output Format Implementations

### XML Format

XML output provides detailed, structured information about scan results in XML format. This format is verbose but easily parseable by XML tools.

Example XML output:
```xml
<?xml version="1.0" encoding="utf-8"?>
<nmaprun scanner="masscan">
  <host>
    <address addr="192.168.1.1" addrtype="ipv4"/>
    <ports>
      <port protocol="tcp" portid="80">
        <state state="open" reason="syn-ack" reason_ttl="64"/>
      </port>
    </ports>
  </host>
</nmaprun>
```

The XML format includes:
- Root `<nmaprun>` element (for compatibility)
- `<host>` elements for each IP address
- `<ports>` elements containing individual `<port>` entries
- Banner information when `--banners` is specified

### JSON Format

JSON output provides scan results in JSON format, suitable for consumption by JavaScript applications and modern APIs.

Example JSON output:
```json
{
  "ip": "192.168.1.1",
  "timestamp": "1612345678",
  "ports": [
    {
      "port": 80,
      "proto": "tcp", 
      "status": "open",
      "reason": "syn-ack",
      "ttl": 64
    }
  ]
}
```

### NDJSON Format

Newline-delimited JSON format provides one JSON object per line, making it easier to process large result sets incrementally.

### Binary Format

The binary format is the most compact and efficient format. It's useful for saving disk space when scanning large networks and can be converted to other formats later using the `--readscan` option.

```mermaid
graph TD
    subgraph "Binary File Structure"
        Header["Header: masscan/1.1 + timestamp"]
        Records["Records"]
        Header --> Records
        Records --> TypeField["Type Field:<br>Record type indicator"]
        TypeField --> LengthField["Length Field:<br>Length of data"]
        LengthField --> Data["Data Field:<br>Record data"]
    end
    
    subgraph "Record Types"
        OpenPort["Open Port (1, 6, 10)"]
        ClosedPort["Closed Port (2, 7, 11)"]
        Banner["Banner (3, 4, 5, 9, 13)"]
    end
```

Binary files can be read and converted to other formats using the `--readscan` option:
```
masscan --readscan binary-results.scan -oX results.xml
```

Sources: [src/out-binary.c:9-367](), [src/in-binary.c:1-689]()

### Grepable Format

Grepable output produces results in a format similar to Nmap's grepable output, with each host on a single line, making it easy to process with text tools like grep.

Example grepable output:
```
Host: 192.168.1.1 ()	Ports: 80/open/tcp//http/
Host: 192.168.1.2 ()	Ports: 22/open/tcp//ssh/
```

### Redis Format

Redis output sends scan results directly to a Redis database, using specific key patterns to store the data. This allows for integration with systems that can consume data from Redis.

Key patterns used:
- `host`: Set of all host IPs found
- `<ip>`: Set of all ports found for the IP
- `<ip>:<port>`: Set of details about the port (timestamp, status, reason, ttl)

Redis authentication is supported via the `--redis-password` option.

Sources: [src/out-redis.c:1-353]()

## Output Structure

All output formats implement the `OutputType` interface defined in `output.h`:

```mermaid
classDiagram
    class OutputType {
        +const char* file_extension
        +open(Output*, FILE*)
        +close(Output*, FILE*)
        +status(Output*, FILE*, time_t, int, ipaddress, unsigned, unsigned, unsigned, unsigned)
        +banner(Output*, FILE*, time_t, ipaddress, unsigned, unsigned, ApplicationProtocol, unsigned, const unsigned char*, unsigned)
    }
    
    class Output {
        +FILE* fp
        +OutputType* funcs
        +unsigned format
        +rotate configuration
        +redis configuration
        +xml configuration
        +is_banner
        +is_append
        +counts statistics
    }
    
    Output --> OutputType : uses
    
    OutputType <|-- xml_output : implements
    OutputType <|-- json_output : implements 
    OutputType <|-- binary_output : implements
    OutputType <|-- grepable_output : implements
    OutputType <|-- redis_output : implements
    OutputType <|-- ndjson_output : implements
    OutputType <|-- text_output : implements
    OutputType <|-- unicornscan_output : implements
    OutputType <|-- certs_output : implements
    OutputType <|-- hostonly_output : implements
    OutputType <|-- null_output : implements
```

Sources: [src/output.h:19-41](), [src/output.h:46-130]()

## Reading Binary Scan Results

One of the key advantages of the binary format is the ability to convert it to other formats after scanning. This is done using the `--readscan` option.

```mermaid
graph TD
    BinaryScan["Binary Scan File (.scan)"]
    Readscan["--readscan option"]
    OutputFormats["Output Format Options<br>(-oX, -oJ, etc.)"]
    
    BinaryScan --> Readscan
    Readscan --> OutputFormats
    OutputFormats --> XMLOutput["XML Output"]
    OutputFormats --> JSONOutput["JSON Output"]
    OutputFormats --> GrepableOutput["Grepable Output"]
    OutputFormats --> ListOutput["List Output"]
```

The binary format parser supports filtering results by IP and port when converting:

```
masscan --readscan results.scan --range 10.0.0.0/8 -p 80,443 -oX filtered-results.xml
```

Sources: [src/in-binary.c:654-689]()

## Output Flags and Options

Additional output behavior can be controlled with these options:

| Option | Description |
|--------|-------------|
| `--open-only` | Show only open ports (default) |
| `--show closed` | Show closed ports as well |
| `--append-output` | Append to output file instead of overwriting |
| `--interactive` | Show results on console in real-time |
| `--banners` | Include banner information in output |
| `--noshow open/closed` | Disable showing open or closed ports |

Sources: [doc/masscan.8.markdown:154-162]()

---

# Page: Output File Management

# Output File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/in-binary.c](src/in-binary.c)
- [src/masscan.h](src/masscan.h)
- [src/out-binary.c](src/out-binary.c)
- [src/out-redis.c](src/out-redis.c)
- [src/output.c](src/output.c)
- [src/output.h](src/output.h)

</details>



This document explains how masscan manages output files, including file rotation, appending, and other file handling features. This system ensures reliable output of scan results, even when scanning large networks for extended periods. For information about available output formats and their specifications, see [Output Formats](#6.1).

## Overview

Masscan's output file management system provides several key capabilities:

- Writing scan results to files in various formats
- Appending to existing files or creating new ones
- Rotating output files based on time intervals or file size
- Handling platform-specific file access patterns
- Ensuring data integrity during file operations

## Configuration Options

The output file behavior is controlled through several command-line options:

| Option | Description |
|--------|-------------|
| `--output-filename <file>` | Specifies the output file (use `-` for stdout) |
| `--append` | Append to the output file rather than overwriting |
| `--rotate <time>` | Rotates output files at specified time intervals |
| `--rotate-dir <directory>` | Directory where rotated files are stored |
| `--rotate-offset <offset>` | Adjusts the time of rotation |
| `--rotate-filesize <size>` | Rotates output files after reaching specified size |

These options are stored in the `OutputStuff` structure within the main `Masscan` configuration:

Sources: [src/masscan.h:269-369]()

## Architecture

The output file management system is centered around the `Output` structure which maintains the state of the output file, including rotation parameters and the current file pointer.

### Output File Management Architecture

```mermaid
graph TD
    subgraph "Configuration"
        MasscanConfig["Masscan Configuration"]
        OutputStuff["OutputStuff Structure"]
    end
    
    subgraph "Output System Components"
        OutputObj["Output Object"]
        FilePointer["File Pointer (fp)"]
        OutputFuncs["Output Format Functions"]
        RotateParams["Rotation Parameters"]
    end
    
    subgraph "File Operations"
        OpenRotate["open_rotate()"]
        CloseRotate["close_rotate()"]
        RotateCheck["is_rotate_time()"]
        DoRotate["output_do_rotate()"]
    end
    
    MasscanConfig -->|Contains| OutputStuff
    OutputStuff -->|Configures| OutputObj
    OutputObj -->|Contains| FilePointer
    OutputObj -->|Contains| OutputFuncs
    OutputObj -->|Contains| RotateParams
    
    FilePointer -->|Managed by| OpenRotate
    FilePointer -->|Managed by| CloseRotate
    RotateParams -->|Checked by| RotateCheck
    RotateCheck -->|Triggers| DoRotate
    DoRotate -->|Calls| CloseRotate
    DoRotate -->|Calls| OpenRotate
```

Sources: [src/output.h:46-130](), [src/output.c:376-501]()

### Output Initialization Process

The output system is initialized in `output_create()`, which:

1. Allocates and initializes an `Output` structure
2. Copies configuration from the `Masscan` structure
3. Sets up the appropriate output format plugin
4. Opens the initial output file
5. Calculates the next rotation time if rotation is enabled

Sources: [src/output.c:376-501]()

## File Rotation

File rotation allows masscan to create new output files at specific intervals or sizes, which is helpful for:

- Managing large scans that would create unwieldy output files
- Organizing results by time periods
- Implementing backup strategies
- Processing results incrementally while a scan is still running

### Rotation Types

Masscan supports two types of file rotation:

1. **Time-based rotation**: Files are rotated at regular intervals (e.g., hourly, daily)
2. **Size-based rotation**: Files are rotated after reaching a specified size

### Rotation Process

```mermaid
flowchart TD
    Start["Scan Result Ready"] --> CheckRotation["Check if Rotation Needed\nis_rotate_time()"]
    
    CheckRotation -->|Yes| PerformRotation["Perform Rotation\noutput_do_rotate()"]
    CheckRotation -->|No| WriteOutput["Write Output to Current File"]
    
    PerformRotation --> Rename["Rename Current File with\nTimestamp or Counter"]
    Rename --> CreateNew["Create New File with Original Name"]
    CreateNew --> WriteHeaders["Write Format Headers to New File"]
    WriteHeaders --> UpdateNext["Update Next Rotation Time"]
    UpdateNext --> WriteOutputNew["Write Output to New File"]
    
    WriteOutput --> Continue["Continue Scanning"]
    WriteOutputNew --> Continue
```

Sources: [src/output.c:509-650](), [src/output.c:654-665]()

### Time-based Rotation

When time-based rotation is enabled, files are rotated at specified intervals (set by `--rotate`). 

Key characteristics:
- Rotation times are aligned to natural boundaries (e.g., on the hour for hourly rotation)
- The renamed files include a timestamp in the format `YYMMDD-HHMMSS-filename` 
- An offset can be applied for timezone adjustments

```
# Example of time-based rotation filenames:
original.xml          # Current file
220513-140000-original.xml  # Rotated at 2:00 PM on May 13, 2022
220513-150000-original.xml  # Rotated at 3:00 PM on May 13, 2022
```

Sources: [src/output.c:267-275](), [src/output.c:588-602]()

### Size-based Rotation

Size-based rotation occurs when the file exceeds the specified size limit (set by `--rotate-filesize`).

Key characteristics:
- Files are renamed with a sequential counter
- The counter is padded with zeros (e.g., .01, .02)
- The counter is inserted before the file extension to preserve the file type

```
# Example of size-based rotation filenames:
original.xml          # Current file
original.01.xml       # First rotation
original.02.xml       # Second rotation
```

Sources: [src/output.c:571-586]()

### Rotation Robustness

The rotation mechanism is designed to be robust:

1. Files are renamed while still open, maintaining the file handle
2. If renaming fails (e.g., directory doesn't exist), writing continues to the original file
3. The system will log errors but continue operation
4. When the scan ends, a final rotation is performed if needed

This approach ensures that scan data is never lost due to rotation failures.

Sources: [src/output.c:31-29](), [src/output.c:509-650]()

## Platform Considerations

File handling has platform-specific challenges that the system addresses:

### Windows Considerations

On Windows, files cannot be renamed while they are open due to the lack of a "share-delete" flag in standard POSIX functions. Masscan uses `pixie_fopen_shareable()` to handle this limitation, enabling successful file rotation on Windows platforms.

Sources: [src/output.c:167-226]()

## Implementation Details

### File Opening and Closing

The output system uses two key functions for file management:

- `open_rotate()`: Opens a file with the appropriate sharing flags, handles special cases (like stdout), and sets the "virgin file" flag
- `close_rotate()`: Writes format-specific trailers, flushes the buffer, and closes the file

Sources: [src/output.c:167-226](), [src/output.c:234-256]()

### Integration with Output Formats

Each output format (XML, JSON, Binary, etc.) provides a set of functions for file operations:

```mermaid
classDiagram
    class OutputType {
        +const char* file_extension
        +void* (*create)(struct Output*)
        +void (*open)(struct Output*, FILE*)
        +void (*close)(struct Output*, FILE*)
        +void (*status)(struct Output*, FILE*, time_t, int, ipaddress, unsigned, unsigned, unsigned, unsigned)
        +void (*banner)(struct Output*, FILE*, time_t, ipaddress, unsigned, unsigned, enum ApplicationProtocol, unsigned, const unsigned char*, unsigned)
    }
    
    class Output {
        +const struct Masscan* masscan
        +char* filename
        +FILE* fp
        +const struct OutputType* funcs
        +unsigned format
        +unsigned is_virgin_file
        +unsigned is_append
        +struct rotate
    }
    
    Output --> OutputType : funcs
```

When a file is first opened or after rotation, the format's `open()` function is called to write format-specific headers. Before closing a file, the `close()` function is called to write format-specific footers.

Sources: [src/output.h:27-41](), [src/output.c:419-458]()

### Output Reporting Flow

When scan results are ready to be reported, the following sequence occurs:

1. `output_report_status()` or `output_report_banner()` is called with the result
2. The function checks if rotation is needed via `is_rotate_time()`
3. If rotation is needed, `output_do_rotate()` is called
4. If the file is newly opened, format headers are written
5. The result is written to the file using the format-specific function

Sources: [src/output.c:732-869](), [src/output.c:868-937]()

## Redis Integration

When using Redis as an output destination (`--output-format redis`), the output system handles Redis connections differently from file-based outputs:

- Instead of a file, a TCP socket connected to the Redis server is maintained
- Special authentication and command handling is implemented
- Response queue management ensures proper synchronization

Sources: [src/output.c:177-199](), [src/out-redis.c:149-192]()

## File Cleanup

When the scan completes:

1. `output_destroy()` is called
2. A final rotation is performed if rotation is enabled
3. Otherwise, format-specific footers are written and the file is closed
4. All resources are freed

Sources: [src/output.c:943-969]()

## Example Usage

Here are some common usage examples for output file management:

```
# Basic output to a file
masscan 192.168.0.0/16 -p 80,443 --output-filename results.xml

# Append to an existing file
masscan 10.0.0.0/8 -p 22 --output-filename results.xml --append

# Rotate files hourly to a specific directory
masscan 0.0.0.0/0 -p 80 --output-filename scan.json --rotate 3600 --rotate-dir /var/log/scans

# Rotate files when they reach 100MB
masscan 172.16.0.0/12 -p 1-1024 --output-filename scan.xml --rotate-filesize 104857600
```

---

# Page: Redis Integration

# Redis Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [src/in-binary.c](src/in-binary.c)
- [src/out-binary.c](src/out-binary.c)
- [src/out-redis.c](src/out-redis.c)
- [src/output.c](src/output.c)
- [src/output.h](src/output.h)

</details>



This page documents Masscan's integration with Redis databases for storing scan results. Redis integration provides a way to directly store scan outcomes in a Redis server, making them accessible to other applications or for further processing. For information about other output formats, see [Output Formats](#6.1).

## Overview

Redis integration is implemented as one of Masscan's output plugins, allowing scan results to be sent to a Redis server in real-time during scanning. When enabled, Masscan establishes a TCP connection to the specified Redis server and stores scan results using Redis SET operations.

### Architectural Context

The following diagram shows where Redis integration fits within Masscan's overall architecture:

```mermaid
graph TD
    subgraph "Scan Process"
        Scanner["Scanner Engine"]
        Results["Scan Results"]
    end
    
    subgraph "Output System"
        OutputManager["Output Manager"]
        
        subgraph "Output Formats"
            XML["XML Output"]
            JSON["JSON Output"]
            Binary["Binary Output"]
            Redis["Redis Output"]
            Other["Other Formats..."]
        end
    end
    
    Scanner --> Results
    Results --> OutputManager
    OutputManager --> XML
    OutputManager --> JSON
    OutputManager --> Binary
    OutputManager --> Redis
    OutputManager --> Other
    
    Redis --> RedisServer["External Redis Server"]
```

Sources: [src/output.c:446-448](), [src/output.h:147]()

## Redis Configuration

Redis connection settings are stored in the `redis` field of the `Output` structure, which includes:

```mermaid
classDiagram
    class Output {
        +filename: char*
        +fp: FILE*
        +funcs: OutputType*
        +format: unsigned
        +redis: RedisConfig
    }
    
    class RedisConfig {
        +ip: ipaddress
        +port: unsigned
        +password: char*
        +fd: ptrdiff_t
        +outstanding: uint64_t
        +state: unsigned
    }
    
    Output *-- RedisConfig
```

Sources: [src/output.h:119-126]()

### Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--output-format redis` | Sets output format to Redis | - |
| Redis server IP | Target Redis server IP address | - |
| Redis server port | Port the Redis server listens on | 6379 |
| Redis password | Optional password for authentication | NULL |

These values are stored in the `redis` field of the `Output` structure and are initialized in `output_create()`.

Sources: [src/output.c:394-396](), [src/output.c:446-448]()

## Implementation Details

### Connection Handling

When Redis output is selected, Masscan creates a socket connection to the Redis server instead of opening a file:

```mermaid
sequenceDiagram
    participant Masscan
    participant Socket as Socket API
    participant Redis as Redis Server
    
    Masscan->>Socket: socket(AF_INET, SOCK_STREAM, 0)
    Socket-->>Masscan: fd (socket descriptor)
    Masscan->>Socket: connect(fd, redis_address, addr_len)
    Socket-->>Masscan: status
    
    alt Has Password
        Masscan->>Redis: "AUTH [password]"
        Redis-->>Masscan: "+OK"
    end
    
    Masscan->>Redis: "PING"
    Redis-->>Masscan: "+PONG"
    
    loop For each scan result
        Masscan->>Redis: SADD commands (3 per result)
        Redis-->>Masscan: status responses
    end
    
    Masscan->>Redis: "QUIT"
    Redis-->>Masscan: "+OK"
```

Sources: [src/output.c:177-199](), [src/out-redis.c:149-191](), [src/out-redis.c:196-216]()

### Socket Communication

The Redis integration uses raw socket operations rather than a Redis client library:

1. A socket is created using `socket(AF_INET, SOCK_STREAM, 0)`
2. Connection is established with `connect()`
3. Data is sent with `send()` and received with `recv()`
4. The socket descriptor is stored in `out->redis.fd`

Sources: [src/output.c:181-193](), [src/out-redis.c:11-29](), [src/out-redis.c:137-144]()

### Authentication

If a password is provided, Masscan authenticates with the Redis server before beginning operations:

```
*2\r\n$4\r\nAUTH\r\n$<len>\r\n<password>\r\n
```

The Redis server responds with `+OK\r\n` if authentication is successful.

Sources: [src/out-redis.c:158-179]()

### Redis Data Model

For each port scan result, Masscan creates three Redis SET entries:

```mermaid
graph TD
    subgraph "Redis Database"
        HostSet["SET: 'host' → {ip1, ip2, ...}"]
        IPSet["SET: ip → {port1/proto, port2/proto, ...}"]
        DetailSet["SET: ip:port/proto → {timestamp:status:reason:ttl, ...}"]
    end
    
    Scanner["Scan Result"] --> HostSet
    Scanner --> IPSet
    Scanner --> DetailSet
```

Sources: [src/out-redis.c:220-316]()

#### SET Operations

Each scan result triggers three Redis SADD commands:

1. Add the IP to the 'host' set: `SADD host <ip>`
2. Add the port/protocol to the IP's set: `SADD <ip> <port>/<protocol>`
3. Add the details to the IP:port/protocol set: `SADD <ip>:<port>/<protocol> <timestamp>:<status>:<reason>:<ttl>`

Sources: [src/out-redis.c:252-260](), [src/out-redis.c:273-281](), [src/out-redis.c:296-307]()

### Response Handling

Redis responses are processed by:

1. Checking if data is available using `select()`
2. Reading responses with `recv()`
3. Parsing responses with a state machine
4. Tracking outstanding commands with `out->redis.outstanding`

The `clean_response_queue()` function processes pending responses without blocking.

Sources: [src/out-redis.c:105-144](), [src/out-redis.c:33-101]()

### Banner Support

Redis integration currently does not implement banner handling. The `redis_out_banner()` function exists but doesn't perform any operations.

Sources: [src/out-redis.c:320-336]()

## Usage Examples

### Command Line Example

```
masscan 10.0.0.0/8 -p80,443 --output-format redis --redis-ip 192.168.1.100 --redis-port 6379 --redis-password mypassword
```

### Configuration File Example

```
# Redis output configuration
output-format = redis
redis-ip = 192.168.1.100
redis-port = 6379
redis-password = mypassword
```

## Redis Output Functions

The Redis output plugin is implemented through these functions:

| Function | Purpose |
|----------|---------|
| `redis_out_open` | Establishes connection to Redis server and authenticates |
| `redis_out_close` | Closes the Redis connection |
| `redis_out_status` | Sends port status information to Redis |
| `redis_out_banner` | (Stub) Would handle banner information, currently unimplemented |

These functions are registered in the `redis_output` structure, which is referenced in the output system's format selection.

Sources: [src/out-redis.c:342-349](), [src/output.c:446-448]()

## Limitations and Considerations

1. Banner information is not currently stored in Redis
2. The implementation uses a custom socket implementation rather than a Redis client library
3. Error handling is basic - most errors cause the program to exit
4. Redis communication is not secured with TLS/SSL
5. Large scans may generate significant Redis traffic

The Redis integration is primarily designed for real-time storage of scan results rather than for comprehensive data analysis workflows.

---

# Page: Building and Installing

# Building and Installing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [src/rawsock.c](src/rawsock.c)
- [vs10/masscan.vcxproj](vs10/masscan.vcxproj)
- [vs10/masscan.vcxproj.filters](vs10/masscan.vcxproj.filters)

</details>



This page provides detailed instructions for building and installing Masscan from source code across different operating systems and platforms. Masscan is designed to be portable across various systems with minimal dependencies, making it relatively straightforward to build in most environments.

## Overview

Masscan has minimal dependencies, primarily requiring only a C compiler. The build process varies slightly depending on your platform, but the core steps remain consistent. This document covers:

- Prerequisites and dependencies
- Building on Linux/Unix systems
- Building on Windows systems
- Building on macOS
- Building on FreeBSD and other platforms
- Building with PF_RING for enhanced performance
- Installation and verification

For information about using Masscan after installation, see [Command Line Usage](#1.1).

## Build Process Overview

The diagram below illustrates the general build process for Masscan across platforms:

```mermaid
flowchart TD
    Start["Start Build Process"] --> CheckPlatform["Determine Platform"]
    CheckPlatform --> Linux["Linux/Unix"]
    CheckPlatform --> Windows["Windows"]
    CheckPlatform --> MacOS["macOS"]
    CheckPlatform --> FreeBSD["FreeBSD/Other Unix"]
    
    Linux --> LinuxDeps["Install Dependencies:
    git, make, gcc"]
    LinuxDeps --> LinuxBuild["make
    (creates bin/masscan)"]
    LinuxBuild --> LinuxInstall["make install
    (optional)"]
    
    Windows --> WinChoice["Choose Build Method"]
    WinChoice --> VisualStudio["Visual Studio"]
    WinChoice --> MinGW["MinGW"]
    VisualStudio --> VSBuild["Use VS10 Project"]
    MinGW --> MinGWBuild["make"]
    
    MacOS --> MacChoice["Choose Build Method"]
    MacChoice --> XCode["XCode"]
    MacChoice --> MacCLI["Command Line"]
    XCode --> XCodeBuild["Use XCode4 Project"]
    MacCLI --> MacCLIBuild["make"]
    
    FreeBSD --> FreeBuild["gmake"]
    
    LinuxInstall --> VerifyBuild["Verify Build:
    bin/masscan --version"]
    VSBuild --> VerifyBuild
    MinGWBuild --> VerifyBuild
    XCodeBuild --> VerifyBuild
    MacCLIBuild --> VerifyBuild
    FreeBuild --> VerifyBuild
```

Sources: [README.md:29-61](), [Makefile:4-19]()

## Code Structure and Build System

Masscan's build system is designed to detect the platform automatically and apply appropriate compiler settings:

```mermaid
classDiagram
    class BuildSystem {
        +Makefile
        +VS10 Project
        +XCode Project
        +Detect compiler
        +Detect platform
        +Apply platform-specific settings
        +Compile source files
    }
    
    class PlatformSettings {
        +Linux configurations
        +Windows configurations
        +macOS configurations
        +FreeBSD configurations
    }
    
    class SourceFiles {
        +Core components
        +Protocol parsers
        +Output formatters
        +Network adapters
    }
    
    class BuildTargets {
        +bin/masscan (main binary)
        +selftest (regression tests)
    }
    
    BuildSystem --> PlatformSettings: uses
    BuildSystem --> SourceFiles: compiles
    BuildSystem --> BuildTargets: produces
```

Sources: [Makefile:1-97](), [vs10/masscan.vcxproj:1-20]()

## Prerequisites

### Linux/Unix Systems

Required packages:
- git (for downloading the source)
- make (for running the build system)
- gcc or clang (C compiler)

### Windows Systems

For Visual Studio:
- Visual Studio 2010 or newer
- Windows SDK

For MinGW:
- MinGW with GCC
- Make for Windows

### macOS

- Xcode Command Line Tools (at minimum)
- Full Xcode (if using the Xcode project)

### FreeBSD and Other Unix-like Systems

- GNU Make (gmake)
- GCC or compatible C compiler

## Building on Linux/Unix Systems

Linux is the primary development platform for Masscan and offers the most straightforward build process:

1. Install dependencies:
   ```
   sudo apt-get --assume-yes install git make gcc
   ```

2. Clone the repository:
   ```
   git clone https://github.com/robertdavidgraham/masscan
   ```

3. Change to the masscan directory:
   ```
   cd masscan
   ```

4. Build the program:
   ```
   make
   ```
   
   For faster builds on multi-core systems, use parallel make:
   ```
   make -j
   ```
   
   Note: On systems with limited memory (like Raspberry Pi), you may need to limit the parallel jobs:
   ```
   make -j4
   ```

5. Verify the build:
   ```
   bin/masscan --version
   ```

Sources: [README.md:29-50](), [Makefile:101-138]()

## Building on Windows Systems

Windows supports multiple build methods with varying levels of performance.

### Using Visual Studio

1. Open the provided Visual Studio project file in the vs10 directory
2. Select the desired configuration (Debug/Release) and platform (Win32/x64)
3. Build the solution
4. The binary will be created in the bin directory

The Visual Studio project is configured with the following settings:

| Configuration | Platform | Output Directory | Intermediate Directory |
|---------------|----------|------------------|------------------------|
| Debug         | Win32    | ..\bin\          | ..\tmp\$(Configuration)\ |
| Debug         | x64      | ..\bin\          | ..\tmp\                 |
| Release       | Win32    | ..\bin\          | ..\tmp\$(Configuration)\ |
| Release       | x64      | ..\bin\          | ..\tmp\$(Configuration)\ |

### Using MinGW

1. Install MinGW with GCC and Make
2. Open a MinGW shell or command prompt with MinGW in the PATH
3. Navigate to the masscan directory
4. Run:
   ```
   make
   ```

Note: Cygwin is not supported for building Masscan.

Sources: [README.md:55-57](), [vs10/masscan.vcxproj:244-307]()

## Building on macOS

Masscan can be built on macOS either using Xcode or the command line.

### Using Xcode

1. Open the Xcode project in the XCode4 directory
2. Select the desired configuration
3. Build the project

### Using Command Line

1. Install the Xcode Command Line Tools:
   ```
   xcode-select --install
   ```

2. Clone the repository:
   ```
   git clone https://github.com/robertdavidgraham/masscan
   ```

3. Change to the masscan directory:
   ```
   cd masscan
   ```

4. Build the program:
   ```
   make
   ```

Note: macOS binaries work on Apple Silicon systems under Rosetta 2 emulation with similar performance to native x86 binaries.

Sources: [README.md:58-59](), [README.md:63-64]()

## Building on FreeBSD and Other Unix-like Systems

FreeBSD requires GNU Make (gmake) rather than the standard BSD make:

1. Install gmake if not already present:
   ```
   pkg install gmake
   ```

2. Clone the repository:
   ```
   git clone https://github.com/robertdavidgraham/masscan
   ```

3. Change to the masscan directory:
   ```
   cd masscan
   ```

4. Build using gmake:
   ```
   gmake
   ```

For other Unix-like systems, try compiling all source files together:
```
cc src/*.c -o bin/masscan
```

Sources: [README.md:60-61](), [Makefile:85-97]()

## Installation

On Linux and Unix-like systems, you can install Masscan system-wide after building:

```
sudo make install
```

This will install the binary to `/usr/bin/masscan` by default. The installation path can be customized by setting the PREFIX variable:

```
sudo make PREFIX=/usr/local install
```

Sources: [README.md:41-43](), [Makefile:21-22](), [Makefile:135-136]()

## Building with PF_RING Support (Linux)

For high-performance scanning on Linux, Masscan supports PF_RING, which enables packet transmission rates up to 10 million packets per second.

### PF_RING Integration

```mermaid
flowchart TD
    subgraph "Standard Stack"
        MasscanStd["Masscan"] --> LibpcapStd["libpcap"] --> KernelStd["Kernel Network Stack"] --> NICStd["Network Interface Card"]
    end
    
    subgraph "PF_RING Stack"
        MasscanPF["Masscan (--pfring)"] --> PFRing["PF_RING ZC Library"] --> PFDriver["PF_RING Kernel Driver"] --> IxgbeDriver["Modified ixgbe Driver"] --> NIC["Intel 10Gbps NIC"]
    end
    
    style MasscanStd fill:#f9f9f9,stroke:#333,stroke-width:1px
    style MasscanPF fill:#f9f9f9,stroke:#333,stroke-width:1px
    style PFRing fill:#f9f9f9,stroke:#333,stroke-width:1px
    style NIC fill:#f9f9f9,stroke:#333,stroke-width:1px
```

To build with PF_RING support, you need to:

1. Install the PF_RING components:
   - libpfring.so (installed in /usr/lib/libpfring.so)
   - pf_ring.ko (kernel driver)
   - ixgbe.ko (modified Intel 10Gbps driver)

2. Build Masscan normally with make

3. When running Masscan, use adapters with "zc:" prefix:
   ```
   masscan --pfring --interface zc:eth0 [other options]
   ```

Masscan automatically detects PF_RING adapters by their "zc:" or "dna" prefix.

Sources: [README.md:545-560](), [src/rawsock.c:546-586]()

## Testing the Build

Masscan includes regression tests that can be run to verify the build:

```
make regress
```

or

```
bin/masscan --selftest
```

You can also run a simple performance test:

```
bin/masscan 0.0.0.0/4 -p80 --rate 100000000 --router-mac 66-55-44-33-22-11
```

The bogus router-mac keeps packets on the local network segment so they don't reach the Internet.

To test in "offline" mode, which benchmarks the core algorithms without sending packets:

```
bin/masscan 0.0.0.0/4 -p80 --rate 100000000 --offline
```

Sources: [README.md:563-570](), [README.md:576-590](), [Makefile:130-134]()

## Troubleshooting

### Common Build Issues

| Issue | Platform | Solution |
|-------|----------|----------|
| Permission denied for network adapters | Linux/Unix | Run with sudo or as root |
| Slow packet transmission | Windows | Use --sendq option to enable the send queue feature |
| "No PF_RING adapter available" | Linux | Install PF_RING or run without the --pfring option |
| Unresolved external symbols | Windows | Ensure all dependencies are installed |
| "gmake: Command not found" | FreeBSD | Install gmake: `pkg install gmake` |

### Platform-Specific Notes

#### Linux
- For maximum performance, consider using PF_RING with an Intel 10Gbps adapter
- Ubuntu/Debian packages should install dependencies with `apt-get install git make gcc`

#### Windows
- Windows packet transmission is limited to around 300k packets/second using the sendq feature
- Without sendq, Windows is limited to around 40k packets/second

#### macOS
- Apple Silicon Macs run the x86 binary under Rosetta 2 with good performance
- No special build flags are needed for Apple Silicon support

Sources: [README.md:297-304](), [src/rawsock.c:822-827](), [README.md:63-64]()

## Conclusion

Masscan is designed to be portable and easy to build on most platforms. This document has covered the main build and installation scenarios. After successful installation, you can verify that Masscan is working with:

```
masscan --version
```

For more information on usage, see [Command Line Usage](#1.1) and [Key Features](#1.2).

---

# Page: Linux/Unix Build

# Linux/Unix Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [src/rawsock.c](src/rawsock.c)

</details>



This document provides instructions for building and installing masscan on Linux and other Unix-like operating systems. For building on Windows or macOS, see [Windows Build](#7.2) or [MacOS Build](#7.3) respectively.

## Purpose and Scope

Masscan is an Internet-scale port scanner designed for high-speed scanning of large networks. This guide covers:
- Required dependencies for building masscan
- Basic build process on Linux/Unix systems
- Building on specific Unix variants (FreeBSD, OpenBSD, etc.)
- Installation options
- Testing the build

## Prerequisites

Masscan has minimal dependencies, primarily requiring:

- A C compiler (gcc or clang)
- Git (for obtaining the source code)
- Make

On Debian/Ubuntu systems, you can install these with:

```bash
sudo apt-get --assume-yes install git make gcc
```

For other Linux distributions, use the appropriate package manager.

Sources: [README.md:31-35]()

## Basic Build Process

### Obtaining the Source Code

Clone the repository using git:

```bash
git clone https://github.com/robertdavidgraham/masscan
cd masscan
```

### Building

The simplest build command is:

```bash
make
```

This will compile masscan and place the executable in the `bin` subdirectory.

Sources: [README.md:36-40](), [Makefile:104-125]()

## Build System Architecture

The build system is designed to work across multiple platforms with automatic detection of the environment.

```mermaid
flowchart TD
    subgraph "Build System Components"
        A["make"] --> B["Compiler Detection"]
        B --> C["Platform Detection"]
        C --> D["Platform-Specific Settings"]
        D --> E["Compilation"]
        E --> F["Output: bin/masscan"]
    end

    subgraph "Platform Detection"
        G["Linux"] --> D
        H["FreeBSD"] --> D
        I["OpenBSD"] --> D
        J["NetBSD"] --> D
        K["macOS"] --> D
        L["MinGW (Windows)"] --> D
    end

    subgraph "Source Files"
        M["src/*.c files"] --> E
        N["src/*.h headers"] --> E
    end
```

Sources: [Makefile:1-22](), [Makefile:31-97]()

## Platform-Specific Configurations

The Makefile automatically detects the operating system and applies the appropriate configuration. The table below shows the platform-specific libraries and settings:

| Platform | Libraries | Include Paths | Notes |
|----------|-----------|---------------|-------|
| Linux | `-lm -lrt -ldl -lpthread` | Default | Main development platform |
| Linux with musl | None | Default | Alpine Linux and similar |
| FreeBSD | `-lm -lpthread` | `-I.` | Use `gmake` instead of `make` |
| OpenBSD | `-lm -lpthread` | `-I.` | | 
| NetBSD | `-lm -lpthread` | `-I.` | |
| macOS | `-lm` | `-I.` | Different install command |

Sources: [Makefile:31-97](), [README.md:60-61]()

## Compiler Detection

The build system automatically selects an appropriate compiler based on availability:

```mermaid
flowchart LR
    subgraph "Compiler Selection Process"
        A["Start Compiler\nDetection"] --> B{"CC Already\nDefined?"}
        B -->|"Yes"| C["Use Existing CC"]
        B -->|"No"| D{"Is clang\navailable?"}
        D -->|"Yes"| E["Use clang"]
        D -->|"No"| F{"Is gcc\navailable?"}
        F -->|"Yes"| G["Use gcc"]
        F -->|"No"| H["Use generic cc"]
    end
```

Sources: [Makefile:8-19]()

## Build Process Internals

The build compiles all source files in the `src` directory and links them together:

```mermaid
flowchart TB
    A["Source Files (src/*.c)"] --> B["Compilation (*.c → *.o)"]
    C["Header Files (src/*.h)"] --> B
    B --> D["Object Files (tmp/*.o)"]
    D --> E["Linking"]
    E --> F["Final Executable\n(bin/masscan)"]
```

The Makefile uses pattern rules to compile all source files into object files and then links them together. The main rule is:

```makefile
tmp/%.o: src/%.c src/*.h
	$(CC) $(CFLAGS) -c $< -o $@
```

Sources: [Makefile:115-116](), [Makefile:119-124]()

## Multi-Threaded Build

For faster building on multicore systems, you can use parallel compilation with:

```bash
make -j
```

This will use all available CPU cores to compile files in parallel, significantly speeding up the build process on modern systems.

Note: On systems with limited memory (like Raspberry Pi), you might need to limit the number of threads:

```bash
make -j4
```

Sources: [README.md:45-50]()

## Installation

After building, you can install masscan system-wide with:

```bash
sudo make install
```

This installs the masscan executable to `/usr/bin/masscan` by default. The installation path is controlled by the `PREFIX` variable, which defaults to `/usr`.

To install to a different location, use:

```bash
sudo make install PREFIX=/usr/local
```

Sources: [README.md:42-44](), [Makefile:21-22](), [Makefile:135-137]()

## Testing the Build

After building, you should run the built-in tests to verify the program functions correctly:

```bash
make test
```

This will run the self-tests, including regression tests. You should see output similar to:

```
bin/masscan --selftest
selftest: success!
```

Sources: [README.md:562-571](), [Makefile:130-133]()

## Platform-Specific Notes

### FreeBSD

On FreeBSD, use `gmake` instead of `make`:

```bash
gmake
sudo gmake install
```

### Linux with MUSL libc (Alpine Linux)

On Alpine Linux or other distributions using MUSL libc, the build automatically detects MUSL and adjusts library dependencies accordingly.

### Other Unix Systems

For other Unix-like systems not explicitly handled in the Makefile, you can try a simple build command:

```bash
cc src/*.c -o bin/masscan
```

This might work for simple cases but is not recommended for production use.

Sources: [README.md:60-61](), [Makefile:36-40]()

## PF_RING Support

For very high-speed scanning (beyond 2 million packets/second), masscan supports the PF_RING network driver. To use PF_RING, you need to separately build and install:

- `libpfring.so` (installed in /usr/lib/libpfring.so)
- `pf_ring.ko` (kernel driver)
- `ixgbe.ko` (Intel 10-gbps Ethernet driver)

Masscan will automatically detect and use PF_RING when available, without requiring recompilation.

Sources: [README.md:547-560]()

## License

Masscan is licensed under the GNU Affero General Public License version 3. The full license text is available in the LICENSE file in the repository.

Sources: [LICENSE:1-662]()

---

# Page: Windows Build

# Windows Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [vs10/masscan.vcxproj](vs10/masscan.vcxproj)
- [vs10/masscan.vcxproj.filters](vs10/masscan.vcxproj.filters)

</details>



This page provides detailed instructions for building Masscan on Windows. Masscan supports two primary build methods on Windows: using Visual Studio or using MinGW. For building on Linux or Unix-like systems, see [Linux/Unix Build](#7.1). For MacOS build instructions, see [MacOS Build](#7.3).

## Overview

Masscan can be built on Windows using one of two methods:

1. **Visual Studio**: Using the provided VS10 project files
2. **MinGW**: Using the same Makefile used on Linux/Unix systems

Windows builds of Masscan operate similarly to their Linux counterparts but with some performance differences (around 300,000 packets per second on Windows versus 1.5 million packets per second on Linux).

## Windows Build Architecture

Below is a high-level view of the Masscan build process on Windows:

```mermaid
flowchart TD
    subgraph "Windows Build Options"
        VS["Visual Studio Build"]
        MinGW["MinGW Build"]
    end
    
    subgraph "Source Files"
        SRC[".c Source Files"]
        HDR[".h Header Files"]
    end
    
    subgraph "Build Artifacts"
        OBJ["Object Files (.obj)"]
        BIN["masscan.exe"]
    end

    SRC --> VS
    HDR --> VS
    VS --> OBJ
    OBJ --> BIN
    
    SRC --> MinGW
    HDR --> MinGW
    MinGW --> BIN
```

Sources: [README.md:53-61](), [vs10/masscan.vcxproj:1-136]()

## Building with Visual Studio

### Requirements
- Visual Studio 2010 or later
- Windows 7 or later operating system

### Project Structure

The Visual Studio project is organized as follows:

```mermaid
graph TD
    subgraph "VS10 Project Structure"
        VCPROJ["masscan.vcxproj"]
        FILTERS["masscan.vcxproj.filters"]
        
        subgraph "Source File Categories"
            MAIN["Main Components"]
            PROTO["Protocol Modules"]
            RAW["Raw Socket Interface"]
            CRYPTO["Crypto Components"]
            OUTPUT["Output Formatters"]
            UTIL["Utility Functions"]
        end
    end
    
    VCPROJ --> MAIN
    VCPROJ --> PROTO
    VCPROJ --> RAW
    VCPROJ --> CRYPTO
    VCPROJ --> OUTPUT
    VCPROJ --> UTIL
    
    FILTERS --> MAIN
    FILTERS --> PROTO
    FILTERS --> RAW
    FILTERS --> CRYPTO
    FILTERS --> OUTPUT
    FILTERS --> UTIL
```

Sources: [vs10/masscan.vcxproj:21-136](), [vs10/masscan.vcxproj.filters:3-55]()

### Build Steps

1. Open the Visual Studio solution file located in the `vs10` directory:
   - Navigate to the `vs10` folder in the masscan repository
   - Open `masscan.vcxproj` with Visual Studio

2. Select your desired build configuration:
   - **Platform**: Win32 or x64
   - **Configuration**: Debug or Release

3. Build the solution:
   - Press F7 or select Build > Build Solution from the menu

4. Locate the built executable:
   - The compiled executable will be placed in the `bin` directory at the root of the repository

### Configuration Options

The Visual Studio project includes these configurations:

| Configuration | Platform | Description |
|---------------|----------|-------------|
| Debug | Win32 | 32-bit debug build with debugging symbols |
| Release | Win32 | 32-bit optimized release build |
| Debug | x64 | 64-bit debug build with debugging symbols |
| Release | x64 | 64-bit optimized release build |

Sources: [vs10/masscan.vcxproj:4-19](), [vs10/masscan.vcxproj:248-270]()

## Building with MinGW

### Requirements
- MinGW (Minimalist GNU for Windows) with GCC
- GNU Make for Windows

### Build Steps

1. Install MinGW if you haven't already
2. Add MinGW's bin directory to your PATH environment variable
3. Open a command prompt in the masscan root directory
4. Run the following command:
   ```
   make
   ```
5. The compiled executable will be placed in the `bin` directory

Sources: [README.md:57]()

## Performance Considerations

When running Masscan on Windows, note the following performance characteristics:

- Windows builds typically achieve around 300,000 packets-per-second
- Linux builds can achieve up to 1.5 million packets-per-second
- This performance difference is due to how the Windows networking stack operates compared to Linux

Banner grabbing works differently on Windows than on Linux:

- Windows doesn't require special handling for banner grabbing as it doesn't respond with RST packets
- However, it's still recommended to use a separate source IP address when possible

Sources: [README.md:497-499](), [README.md:166-169]()

## Build Components Relationship

The following diagram shows the relationship between key components that are compiled during the Windows build process:

```mermaid
classDiagram
    class main{
        +main()
        +transmit_thread()
        +receive_thread()
    }
    
    class masscan{
        +MassIP targets
        +RangeList banner_types
        +TemplateSet* pkt_template
    }
    
    class rawsock{
        +rawsock_init_adapter()
        +rawsock_send_packet()
        +rawsock_recv_packet()
    }
    
    class crypto{
        +blackrock_init()
        +siphash24()
    }
    
    class output{
        +output_format_xml()
        +output_format_json()
        +output_format_binary()
    }
    
    main --> masscan: uses
    main --> rawsock: network I/O
    masscan --> crypto: randomization
    main --> output: results formatting
```

Sources: [vs10/masscan.vcxproj:21-136]()

## Additional Information

### Project Output Structure

The Visual Studio project is configured to place output files in the following locations:

- **Executable**: `bin/masscan.exe`
- **Intermediate files**: `tmp/$(Configuration)/`

Sources: [vs10/masscan.vcxproj:287-307]()

### Debugging

When building with Visual Studio in debug mode, debug symbols are generated to help with troubleshooting. You can use the Visual Studio debugger to:

1. Set breakpoints in the code
2. Step through execution
3. Inspect variables and memory
4. Monitor network traffic

Sources: [vs10/masscan.vcxproj:309-325]()

## Troubleshooting

### Common Build Issues

1. **Missing Windows SDK**:
   - Ensure you have the appropriate Windows SDK installed for your Visual Studio version

2. **Compilation Errors**:
   - Check that you have all the required header files and dependencies
   - Masscan uses standard C (C90) and should compile with minimal dependencies

3. **Linker Errors**:
   - Make sure the project is properly configured for your platform (Win32 or x64)

4. **MinGW Issues**:
   - Verify MinGW is correctly installed and in your PATH
   - Try running `gcc --version` to confirm GCC is available

Sources: [README.md:493-496]()

---

# Page: MacOS Build

# MacOS Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [src/rawsock.c](src/rawsock.c)
- [src/templ-pkt.c](src/templ-pkt.c)
- [src/templ-pkt.h](src/templ-pkt.h)
- [xcode4/masscan.xcodeproj/project.pbxproj](xcode4/masscan.xcodeproj/project.pbxproj)

</details>



This document provides instructions for building and running Masscan on macOS systems. While Masscan works well on macOS, there are some performance considerations and macOS-specific configurations that users should be aware of. For Linux build instructions, see [Linux/Unix Build](#7.1), and for Windows, see [Windows Build](#7.2).

## Build Prerequisites

Before building Masscan on macOS, you'll need:

- Xcode Command Line Tools or full Xcode installation
- Git (to clone the repository)
- GCC or Clang compiler (typically provided by Xcode tools)

To install the command line tools:

```bash
xcode-select --install
```

## Build Methods

Masscan provides two methods for building on macOS:

### Method 1: Using Make from the Command Line

```bash
git clone https://github.com/robertdavidgraham/masscan
cd masscan
make
```

The binary will be created at `bin/masscan`.

Optionally, install the binary to your system:

```bash
sudo make install
```

Sources: [Makefile:45-54](), [README.md:57-61]()

### Method 2: Using Xcode

```bash
git clone https://github.com/robertdavidgraham/masscan
open xcode4/masscan.xcodeproj
```

Then build the project in Xcode using ⌘+B or the Build menu option.

Sources: [README.md:58](), [xcode4/masscan.xcodeproj/project.pbxproj]()

## MacOS Build Process

The diagram below illustrates the build process on macOS:

```mermaid
flowchart TD
    A["Clone Repository"] --> B{"Build Method"}
    
    B -->|"Make"| C["Run make command"]
    C --> D["Makefile detects MacOS via darwin"]
    D --> E["Applies MacOS settings:<br>LIBS = -lm<br>INCLUDES = -I.<br>INSTALL_DATA = -pm755"]
    E --> F["Compiles source files"]
    F --> G["Creates bin/masscan executable"]
    
    B -->|"Xcode"| H["Open xcode4/masscan.xcodeproj"]
    H --> I["Build in Xcode"]
    I --> J["Creates binary in Xcode build location"]
    
    G --> K["Test: bin/masscan --selftest"]
    J --> K
```

Sources: [Makefile:45-54](), [README.md:60-61]()

## MacOS-Specific Considerations

### Performance

As noted in the README:

> Windows and Macs aren't tuned for packet transmit, and get only about 300,000 packets-per-second, whereas Linux can do 1,500,000 packets/second.

For high-volume scanning, Linux will provide better performance. However, for most use cases, macOS performance is sufficient.

On newer Macs with Apple Silicon (ARM), the x86 binaries work well under emulation.

Sources: [README.md:497-499](), [README.md:63]()

### Banner Grabbing Configuration

For banner grabbing functionality, you need to configure the macOS firewall to prevent conflicts between Masscan's custom TCP/IP stack and the operating system's network stack.

```mermaid
flowchart TD
    A["1. Edit /etc/pf.conf"] --> B["2. Add rule:<br>block in proto tcp from any to any port 40000:40015"]
    B --> C{"3. Firewall Status"}
    
    C -->|"Not Running"| D["Enable firewall:<br>sudo pfctl -E"]
    C -->|"Already Running"| E["Reload rules:<br>sudo pfctl -f /etc/pf.conf"]
    
    D --> F["4. Run masscan with source port specified:<br>--source-port 40000"]
    E --> F
```

1. Edit the PF firewall configuration:
   ```bash
   sudo nano /etc/pf.conf
   ```

2. Add the following line:
   ```
   block in proto tcp from any to any port 40000:40015
   ```

3. Enable or reload the firewall:
   ```bash
   # If firewall is not running:
   sudo pfctl -E
   
   # If firewall is already running:
   sudo pfctl -f /etc/pf.conf
   ```

4. When running Masscan with banner grabbing, specify the source port:
   ```bash
   bin/masscan 10.0.0.0/8 -p80 --banners --source-port 40000
   ```

Sources: [README.md:152-164](), [rawsock.c:147-164]()

## Testing Your Build

After building, validate your installation by running the built-in tests:

```bash
make test
```

or directly:

```bash
bin/masscan --selftest
```

For a quick performance test without sending packets to the Internet:

```bash
bin/masscan 0.0.0.0/4 -p80 --rate 100000000 --router-mac 66-55-44-33-22-11
```

The bogus `--router-mac` keeps packets on the local network segment.

Sources: [README.md:565-570](), [README.md:579-582]()

## MacOS Network Stack Integration

The following diagram shows how Masscan integrates with the macOS network stack:

```mermaid
graph TD
    subgraph "Application Layer"
        Masscan["Masscan Application"]
        CustomTCPStack["Custom TCP Stack"]
    end
    
    subgraph "Network Interface Layer"
        PCAPAdapter["PCAP Adapter"]
        PFFirewall["PF Firewall"]
    end
    
    subgraph "macOS System"
        NativeStack["macOS Native TCP/IP Stack"]
        NetworkInterfaces["Network Interfaces"]
    end
    
    Masscan --> CustomTCPStack
    CustomTCPStack --> PCAPAdapter
    PCAPAdapter --> NetworkInterfaces
    
    PFFirewall -.->|"Blocks OS responses<br>to ports 40000-40015"| NativeStack
    NativeStack -.->|"Without PF rules,<br>would send RST packets"| NetworkInterfaces
    
    NetworkInterfaces --> Internet["Internet"]
    Internet --> NetworkInterfaces
```

This diagram illustrates why PF firewall rules are necessary - without them, the macOS native TCP/IP stack would send RST packets when it sees incoming responses to Masscan's probes, disrupting Masscan's banner grabbing functionality.

Sources: [README.md:105-109](), [rawsock.c:147-156]()

## Troubleshooting

### Common Issues

1. **Permission Denied**: You may need to run masscan with `sudo` for access to raw sockets.

2. **Firewall Conflicts**: Ensure your macOS firewall configuration doesn't block masscan's packets.

3. **Compiler Errors**: Make sure you have the latest Xcode Command Line Tools installed.

4. **Library Not Found**: If you encounter library errors, check that you have the required dependencies.

### Reporting Bugs

If you encounter issues specific to macOS builds, report them to the project's GitHub repository with the following information:

- macOS version
- Xcode/compiler version
- Build method used (Make or Xcode)
- Exact error messages

Sources: [README.md:600-602]()

---

# Page: Advanced Usage

# Advanced Usage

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



This page documents advanced features and techniques for power users of masscan. It covers performance optimization, distributed scanning, vulnerability checking, and other sophisticated features that enable masscan's full potential. For basic usage and command-line options, see [Command Line Usage](#1.1). For information about the scanning process internals, see [Scanning Process](#3).

## Performance Optimization

Masscan is designed for high-speed scanning, capable of reaching millions of packets per second. This section covers techniques to maximize scanning performance.

### Rate Control and Benchmarking

The scanning rate can be controlled with the `--rate` parameter. While the default is only 100 packets/second, masscan can theoretically reach up to 25 million packets/second with appropriate hardware and drivers.

```
# Set transmission rate to 1 million packets per second
masscan 192.168.0.0/16 -p80,443 --rate 1000000

# Benchmark maximum theoretical rate without actually sending packets
masscan 0.0.0.0/8 -p0-65535 --rate 100000000 --offline
```

Benchmarking with `--offline` is useful to test how fast masscan would operate without network limitations. This tests the CPU performance only, bypassing actual packet transmission.

Sources: [README.md:297-307](), [doc/masscan.8.markdown:215-223]()

### PF_RING for Maximum Performance

For scanning rates beyond 2 million packets/second, masscan supports the PF_RING ZC driver from ntop:

```mermaid
flowchart LR
    subgraph "Standard Configuration"
        App["masscan"] --> KernelStack["Kernel TCP/IP Stack"] --> NIC["Network Interface Card"]
    end
    
    subgraph "PF_RING Configuration"
        PFApp["masscan"] -->|"Direct Memory Access"| PFNIC["NIC with PF_RING Driver"]
    end
    
    PFApp -->|"10Gbps Interface"| Rate["Up to 25M packets/sec"]
    App -->|"1Gbps Interface"| StdRate["1-2M packets/sec"]
```

To use PF_RING:
1. Install the required components: `libpfring.so`, `pf_ring.ko`, and the Intel 10-gbps driver `ixgbe.ko`
2. Prefix your interface name with "zc:" (e.g., `zc:eth0`) to activate PF_RING mode

```
# Example using PF_RING
masscan 10.0.0.0/8 -p80 --adapter zc:eth0 --rate 10000000
```

Sources: [README.md:545-560](), [doc/masscan.8.markdown:169-170]()

### Custom TCP/IP Stack Configuration

Masscan includes its own TCP/IP stack that bypasses the operating system's stack. This prevents RST packets from the local system when scanning and enables handling millions of concurrent connections.

To prevent conflicts between masscan's stack and the OS stack, use one of these approaches:

1. **Use a different source IP** (preferred method):
```
masscan 10.0.0.0/8 -p80 --banners --source-ip 192.168.1.200
```

2. **Configure firewall rules** to block the OS from processing packets on masscan's port:

```
# Linux
iptables -A INPUT -p tcp --dport 61000 -j DROP
masscan 10.0.0.0/8 -p80 --banners --source-port 61000

# FreeBSD/older MacOS
ipfw add 1 deny tcp from any to any 40000 in
masscan 10.0.0.0/8 -p80 --banners --source-port 40000

# Newer MacOS/OpenBSD (in /etc/pf.conf)
block in proto tcp from any to any port 40000:40015
```

Sources: [README.md:105-169](), [doc/masscan.8.markdown:338-362](), [doc/masscan.8.markdown:416-436]()

### Memory and Cache Efficiency

Masscan is designed for memory efficiency, using techniques like:

1. **Ring buffers** instead of mutexes to minimize cache line bouncing
2. **Binary search** for IP range management to minimize memory usage
3. **Custom randomization** for target selection

The key parameters affecting memory usage are:

| Parameter | Impact on Memory |
| --------- | --------------- |
| `--connection-timeout` | Increases memory usage with longer timeouts when using --banners |
| `--wait` | Longer wait times require more memory to store pending results |
| `--rate` | Higher rates require more memory for packet buffers |

For very large scans, monitor memory usage and adjust these parameters as needed.

Sources: [README.md:462-488](), [doc/masscan.8.markdown:270-278]()

## Distributed Scanning

Masscan provides powerful features for distributing scans across multiple machines, allowing you to divide the workload for massive scans.

### Sharding

The `--shard` option enables you to split a scan across multiple machines. Each machine handles a portion of the targets without overlap.

```mermaid
flowchart TD
    Start["Full Internet Scan"] --> Split["Split by Sharding"]
    Split --> M1["Machine 1 (Shard 1/3)"]
    Split --> M2["Machine 2 (Shard 2/3)"]
    Split --> M3["Machine 3 (Shard 3/3)"]
    M1 --> IP1["IPs: 0.0.0.0, 3.0.0.0, 6.0.0.0, ..."]
    M2 --> IP2["IPs: 1.0.0.0, 4.0.0.0, 7.0.0.0, ..."]
    M3 --> IP3["IPs: 2.0.0.0, 5.0.0.0, 8.0.0.0, ..."]
    IP1 --> Results["Combined Results"]
    IP2 --> Results
    IP3 --> Results
```

Example of a three-way sharded scan:

```
# On Machine 1
masscan 0.0.0.0/0 -p80,443 --shard 1/3 --rate 1000000

# On Machine 2
masscan 0.0.0.0/0 -p80,443 --shard 2/3 --rate 1000000

# On Machine 3
masscan 0.0.0.0/0 -p80,443 --shard 3/3 --rate 1000000
```

Sharding uses masscan's internal randomization algorithm to ensure each shard scans different targets. The sharding option must be identical across all instances to avoid duplicate scanning.

Sources: [doc/masscan.8.markdown:179-183](), [doc/masscan.8.markdown:263-272](), [README.md:433-439]()

### Resume Functionality

The resume functionality enables you to:
1. Stop and resume scans later
2. Split scans into smaller chunks for distributed processing

```mermaid
flowchart LR
    subgraph "Resume Index Distribution"
        Parent["Coordinator System"] -->|"Assign Chunk 1"| Worker1["Worker 1: --resume-index 0 --resume-count 1000"]
        Parent -->|"Assign Chunk 2"| Worker2["Worker 2: --resume-index 1000 --resume-count 1000"]
        Parent -->|"Assign Chunk 3"| Worker3["Worker 3: --resume-index 2000 --resume-count 1000"]
        
        Worker1 -->|"Results"| Collection["Result Collection"]
        Worker2 -->|"Results"| Collection
        Worker3 -->|"Results"| Collection
    end
```

Example of splitting a scan into chunks:

```
# First chunk
masscan 0.0.0.0/0 -p0-65535 --resume-index 0 --resume-count 1000

# Second chunk
masscan 0.0.0.0/0 -p0-65535 --resume-index 1000 --resume-count 1000

# Third chunk
masscan 0.0.0.0/0 -p0-65535 --resume-index 2000 --resume-count 1000
```

This approach is ideal for distributing work across cloud instances or a cluster.

When a scan is interrupted with `Ctrl+C`, a `paused.conf` file is created. Resume the scan with:

```
masscan --resume paused.conf
```

Sources: [doc/masscan.8.markdown:192-206](), [doc/masscan.8.markdown:275-294](), [README.md:444-457]()

## Vulnerability Checking

Masscan can perform basic vulnerability checks during scanning, particularly when combined with banner grabbing.

### Enabled Vulnerability Checks

Masscan has built-in support for detecting common vulnerabilities:

```mermaid
flowchart TD
    Scan["Initial Port Scan"] --> Response["Positive Response"]
    Response --> Banner["Banner Grabbing"]
    Banner --> VulnCheck["Vulnerability Checks"]
    
    VulnCheck --> Heartbleed["Heartbleed Detection (--heartbleed)"]
    VulnCheck --> Ticketbleed["Ticketbleed Detection (--ticketbleed)"]
    VulnCheck --> Poodle["POODLE SSLv3 (--vuln poodle)"]
    VulnCheck --> Custom["Custom Script Checks (--script)"]
    
    Heartbleed --> Report["Vulnerability Report"]
    Ticketbleed --> Report
    Poodle --> Report
    Custom --> Report
```

Available vulnerability checks:

| Vulnerability | Command-line Option | Description |
|---------------|---------------------|-------------|
| Heartbleed    | `--heartbleed`      | SSL/TLS vulnerability allowing memory access |
| Ticketbleed   | `--ticketbleed`     | Vulnerability in F5 BIG-IP TLS implementation |
| POODLE        | `--vuln poodle`     | SSL v3 protocol vulnerability |
| Custom        | `--script NAME`     | User-defined Lua-based vulnerability checks |

To enable these checks, you must use them in conjunction with `--banners`:

```
# Scan for Heartbleed vulnerability
masscan 10.0.0.0/8 -p443 --banners --heartbleed
```

Sources: [src/masscan.h:196-208](), [README.md:171-172]()

### Banner Collection Configuration

For vulnerability scanning, configuring banner collection properly is essential:

```
# Extended connection timeout for thorough SSL certificate scanning
masscan 10.0.0.0/8 -p443 --banners --connection-timeout 60

# Capture HTML content (default only captures title)
masscan 10.0.0.0/8 -p80 --banners --capture html

# Capture SSL certificates
masscan 10.0.0.0/8 -p443 --banners --capture cert
```

You can control what data to capture from banners using the `--capture` and `--nocapture` options:

| Content Type | Option | Description |
|--------------|--------|-------------|
| HTML         | `--capture html` | Full HTML documents (not just titles) |
| Certificates | `--capture cert` | Full SSL certificates |
| Server Names | `--capture servername` | SSL SNI server names |
| Heartbleed   | `--capture heartbleed` | Heartbleed vulnerability data |

The `--hello-file` option lets you customize what data masscan sends when establishing connections:

```
# Send custom SSL hello sequence on port 443
masscan 10.0.0.0/8 -p443 --banners --hello-file[443] custom-ssl-hello.bin
```

Sources: [doc/masscan.8.markdown:279-294](), [src/masscan.h:194-208]()

## Advanced Output and Reporting

Masscan offers sophisticated output options for managing scan results in large-scale operations.

### Output File Rotation

For long-running scans, masscan can automatically rotate output files based on time or size:

```
# Rotate output files every hour
masscan 0.0.0.0/0 -p80 --rotate hourly --rotate-dir /var/log/masscan

# Rotate output when file exceeds 1GB
masscan 0.0.0.0/0 -p80 --rotate-size 1G --rotate-dir /var/log/masscan

# Rotate daily at midnight with timezone adjustment (+5 hours)
masscan 0.0.0.0/0 -p80 --rotate daily --rotate-offset 5hours --rotate-dir /var/log/masscan
```

File rotation creates new files with timestamps, helping manage data from continuous scanning operations.

Sources: [doc/masscan.8.markdown:185-200](), [src/masscan.h:347-368]()

### Binary Output and Reprocessing

For very large scans, the binary output format (`-oB`) produces much smaller files:

```
# Save results in binary format
masscan 0.0.0.0/8 -p1-65535 -oB scan-results.bin

# Later, convert binary results to XML
masscan --readscan scan-results.bin -oX scan-results.xml

# Or convert to JSON
masscan --readscan scan-results.bin -oJ scan-results.json
```

The binary format is particularly useful for:
- Minimizing disk usage during large scans
- Post-processing results in different formats
- Merging results from distributed scans

Sources: [README.md:241-252](), [doc/masscan.8.markdown:144-159](), [doc/masscan.8.markdown:264-269]()

### Redis Integration

Masscan can send results directly to a Redis database server:

```
# Send results to Redis
masscan 10.0.0.0/8 -p1-1024 --redis 10.0.0.1:6379
```

To configure Redis with authentication:

```
# Redis with password
masscan 10.0.0.0/8 -p1-1024 --redis 10.0.0.1:6379 --redis-password mypassword
```

This feature is particularly useful for distributed scanning environments where multiple scanners need to aggregate results to a central location.

Sources: [src/masscan.h:458-462]()

## HTTP Customization

Masscan offers extensive customization options for HTTP banner grabbing.

### HTTP Header Manipulation

You can modify HTTP requests sent by masscan during banner grabbing:

```
# Change User-Agent
masscan 10.0.0.0/8 -p80 --banners --http-user-agent "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"

# Change request method
masscan 10.0.0.0/8 -p80 --banners --http-method "HEAD"

# Change requested URL
masscan 10.0.0.0/8 -p80 --banners --http-url "/api/status"

# Add custom header field
masscan 10.0.0.0/8 -p80 --banners --http-field "Accept: application/json"

# Add cookie
masscan 10.0.0.0/8 -p80 --banners --http-cookie "sessionid=1234567890"
```

These options are useful for:
- Evading detection as a scanner
- Testing specific web application endpoints
- Accessing restricted content
- Emulating specific clients or browsers

Sources: [doc/masscan.8.markdown:129-151](), [src/masscan.h:398-444]()

### HTTP POST Requests

You can configure masscan to send POST requests with a payload:

```
# Send POST request with form data
masscan 10.0.0.0/8 -p80 --banners \
    --http-method "POST" \
    --http-url "/login" \
    --http-field "Content-Type: application/x-www-form-urlencoded" \
    --http-payload "username=admin&password=test"
```

The `--http-payload` option automatically adds the correct Content-Length header based on the payload size.

Sources: [doc/masscan.8.markdown:146-151](), [src/masscan.h:420-422]()

## Advanced Script Integration

Masscan supports scripting for custom protocol parsing and vulnerability checking.

```mermaid
flowchart TD
    Scanner["masscan Core Scanner"] --> Banner["Banner Collection"]
    Banner --> ScriptEngine["Lua Script Engine (--script)"]
    ScriptEngine --> CustomProto["Custom Protocol Parsing"]
    ScriptEngine --> CustomVuln["Custom Vulnerability Detection"]
    ScriptEngine --> CustomOutput["Custom Result Processing"]
    
    CustomProto --> Results["Scan Results"]
    CustomVuln --> Results
    CustomOutput --> Results
```

To use a custom script:

```
# Run with a custom script
masscan 10.0.0.0/8 -p22,80,443 --banners --script custom-checks.lua
```

The scripting capability enables:
- Custom protocol parsing beyond masscan's built-in protocols
- Complex vulnerability analysis
- Custom output formatting and processing

Sources: [src/masscan.h:479-486]()

## Conclusion

Masscan's advanced features make it a powerful tool for large-scale network reconnaissance and vulnerability assessment. By leveraging features like distributed scanning, performance optimization, and custom protocol handling, you can perform comprehensive scans efficiently.

For specific guidance on performance optimization techniques, see [Performance Optimization](#8.1). For more details on distributed scanning approaches, see [Distributed Scanning](#8.2). For comprehensive information on vulnerability checking capabilities, see [Vulnerability Checking](#8.3).

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [doc/masscan.8](doc/masscan.8)
- [doc/masscan.8.markdown](doc/masscan.8.markdown)

</details>



This page documents strategies and techniques for optimizing the performance of masscan to achieve maximum scanning speed. Masscan is designed for high-performance scanning of large IP ranges, capable of scanning the entire Internet in minutes when properly configured. This document focuses on how to optimize your scanning configuration, hardware setup, and system settings to get the most out of masscan.

For information about distributed scanning across multiple machines, see [Distributed Scanning](#8.2).

## 1. Core Performance Principles

Masscan's performance is built on several key architectural principles that enable its exceptional speed:

1. **Asynchronous operation**: Separate transmit and receive threads operate independently
2. **Stateless scanning**: No connection tracking overhead
3. **Custom TCP/IP stack**: Bypasses the operating system's networking stack
4. **Packet randomization**: Uses efficient algorithms to randomize target addresses
5. **Zero-copy packet processing**: Minimizes memory operations during scanning

These principles allow masscan to achieve packet rates far exceeding what conventional scanners can accomplish.

Sources: [README.md:13-16](), [README.md:335-344]()

### Performance Architecture Diagram

```mermaid
flowchart TB
    subgraph "Performance Architecture"
        AsyncDesign["Asynchronous Design"] --> Tx["Transmit Thread"]
        AsyncDesign --> Rx["Receive Thread"]
        CustomStack["Custom TCP/IP Stack"] --> Tx
        CustomStack --> Rx
        BlackRock["BlackRock Randomizer"] --> Tx
        RawSockets["Raw Socket Interface"] --> Tx
        RawSockets --> Rx
        PfRing["PF_RING Support"] --> RawSockets
    end

    subgraph "Synchronization"
        Ring["Ring Buffers"]
        NoMutex["No Mutexes"]
    end

    Tx --> Ring
    Ring --> Rx
    NoMutex --> Ring
```

Sources: [README.md:335-344](), [README.md:461-488]()

## 2. Platform Performance Characteristics

Masscan's performance varies significantly between operating systems due to differences in network stack implementation and packet handling efficiency.

| Platform | Typical Maximum Rate | Notes |
|----------|----------------------|-------|
| Linux    | ~1.5M packets/second | Best performance on standard hardware |
| Windows  | ~300K packets/second | Limited by Windows network architecture |
| macOS    | ~300K packets/second | Limited by macOS network architecture |
| Linux with PF_RING | 10M+ packets/second | Requires specialized hardware/drivers |

Note that these rates are approximate and depend on hardware capabilities, network conditions, and system configuration.

Sources: [README.md:493-499](), [README.md:546-560]()

## 3. Hardware Considerations

### Network Interface Cards

For maximum performance, particularly when scanning at rates above 1M packets/second:

- Intel 10-Gbps network adapters are recommended
- Multiple network interfaces can be used simultaneously to increase throughput
- PCIe bus bandwidth becomes a limiting factor at very high rates

### CPU Efficiency

Masscan's architecture is designed to be CPU-efficient:

- Modern CPUs with faster integer arithmetic units will provide better performance
- Multiple CPU cores help when using multiple network interfaces
- CPU is rarely the bottleneck except when using PF_RING at maximum rates

Sources: [README.md:547-553](), [README.md:592-594]()

### Memory Pattern Diagram

```mermaid
flowchart LR
    subgraph "Memory Optimization"
        direction LR
        CPU["CPU"] -- "Zero-copy where possible" --> NIC["Network Interface"]
        subgraph "Rx Thread Memory"
            PacketBuffer1["Packet Buffer"]
            StateTracking["Minimal State Tracking"]
        end
        subgraph "Tx Thread Memory"
            PacketBuffer2["Packet Template Cache"]
            TargetSelection["Target Selection Logic"]
        end
        RingBuffer["Ring Buffer"] --> PacketBuffer1
        PacketBuffer2 --> RingBuffer
    end
```

Sources: [README.md:481-488]()

## 4. Using PF_RING for Maximum Performance

To achieve scan rates of 10 million packets per second or more, PF_RING Zero Copy (ZC) drivers are required. This specialized network driver framework bypasses the kernel's networking stack, allowing direct memory mapping between user space and the network card.

### PF_RING Setup

1. Build and install the following components:
   - `libpfring.so` (typically installed in /usr/lib/libpfring.so)
   - `pf_ring.ko` (kernel driver)
   - `ixgbe.ko` (Intel 10-Gbps driver with PF_RING support)

2. Masscan will automatically detect and use PF_RING when an adapter is specified with the `zc:` prefix:

```
# masscan 0.0.0.0/8 -p80 --adapter zc:eth0 --rate 10000000
```

### Performance Impact

PF_RING can provide up to 5-10x performance improvement over standard Linux drivers by eliminating kernel overhead in the packet processing path.

Sources: [README.md:545-560]()

## 5. Rate Control Optimization

Controlling the scan rate is crucial for both performance and network stability:

### Setting Appropriate Scan Rates

The `--rate` parameter controls packets per second. Set this based on:

1. Your hardware capabilities
2. Network bandwidth 
3. Target network resilience

Starting with a lower rate and gradually increasing is recommended:

```
# masscan 10.0.0.0/8 -p0-65535 --rate 100000
```

For benchmarking maximum throughput, use the `--offline` mode:

```
# masscan 0.0.0.0/4 -p80 --rate 100000000 --offline
```

This tests scanning speed without actually sending packets, showing the maximum theoretical throughput on your system.

Sources: [README.md:298-322](), [README.md:575-590]()

## 6. Custom TCP/IP Stack Optimization

Masscan's custom TCP/IP stack enables its high performance but requires proper configuration to avoid conflicts with the operating system.

### Preventing RST Packet Interference

When using banner grabbing (`--banners`), the operating system's TCP stack can interfere by sending RST packets. Two solutions are available:

1. **Use a dedicated source IP** (preferred method):
   ```
   # masscan 10.0.0.0/8 -p80 --banners --source-ip 192.168.1.200
   ```

2. **Block the source port in the firewall**:
   ```
   # iptables -A INPUT -p tcp --dport 61000 -j DROP
   # masscan 10.0.0.0/8 -p80 --banners --source-port 61000
   ```

These configurations prevent TCP stack conflicts and are essential for accurate banner grabbing.

Sources: [README.md:105-165]()

### TCP/IP Stack Diagram

```mermaid
flowchart TB
    subgraph "Operating System"
        OS_TCP["OS TCP/IP Stack"]
        Firewall["Firewall"]
    end
    
    subgraph "Masscan"
        direction TB
        Custom_TCP["Custom TCP/IP Stack"]
        Banner["Banner System"]
        RawSock["Raw Socket Interface"]
    end
    
    Internet["Internet Targets"]
    
    Custom_TCP --> RawSock
    RawSock --> |"Outgoing Packets"| Internet
    Internet --> |"Incoming Packets"| RawSock
    RawSock --> Custom_TCP
    Custom_TCP --> Banner
    
    Internet --> |"Could trigger RST"| OS_TCP
    Firewall --> |"Block port"| OS_TCP
    
    classDef default stroke-width:1px;
```

Sources: [README.md:105-135]()

## 7. Adapter Configuration Optimization

Properly configuring network adapters is essential for performance:

### Source IP and Port Configuration

- Use `--adapter-ip` (or `--source-ip`) to specify source IP address
- Use `--adapter-port` (or `--source-port`) to control source ports
- For maximum performance, define ranges of IPs/ports in powers of 2:

```
# masscan 10.0.0.0/8 -p80 --adapter-ip 192.168.1.100-192.168.1.103 --adapter-port 40000-40003
```

This allows masscan to efficiently allocate packets across the range.

### Multiple Adapter Usage

When using multiple network adapters:

1. Specify the adapter with `-e` or `--adapter`
2. Configure each adapter separately in config files
3. Consider using shards to split scanning across adapters

Sources: [doc/masscan.8.markdown:61-82]()

## 8. Memory Optimization

Masscan is designed to be memory-efficient, but scanning very large ranges or using banner grabbing can increase memory usage.

### Connection Timeout Control

When using banner grabbing (`--banners`), control the connection timeout to balance between complete data gathering and memory consumption:

```
# masscan 0.0.0.0/0 -p80 --banners --connection-timeout 10
```

Lower timeouts reduce memory consumption but may result in incomplete banners.

### Optimizing Range Management

Masscan uses binary search algorithms to efficiently manage IP ranges. For optimal performance:

- Prefer CIDR notation over explicit ranges when possible
- When excluding ranges, place exclude files in a standard location like `/etc/masscan/exclude.conf`

Sources: [README.md:377-380](), [doc/masscan.8.markdown:270-278]()

## 9. Performance Testing and Benchmarking

To evaluate and optimize masscan's performance on your system:

### Basic Performance Test

Test raw performance without sending packets to the network:

```
# masscan 0.0.0.0/4 -p80 --rate 100000000 --router-mac 66-55-44-33-22-11
```

The bogus router MAC keeps packets from actually leaving your system.

### Offline Mode Testing

Test raw packet generation performance:

```
# masscan 0.0.0.0/4 -p80 --rate 100000000 --offline
```

This shows the maximum theoretical throughput on your system.

Compare results between different configurations to identify bottlenecks.

Sources: [README.md:575-590]()

## 10. Advanced Configuration Tips

### Configuration File Optimization

For complex or frequently used scan configurations, create a configuration file:

```
# Performance-optimized configuration
rate = 1000000
adapter = eth0
adapter-ip = 192.168.1.100
output-format = binary
output-filename = scan.bin
```

This approach allows consistent performance settings across multiple scans.

### Rotational Output for Large Scans

For very large scans, use output rotation to manage file sizes and prevent memory issues:

```
# masscan 0.0.0.0/0 -p80 --rotate-size 100m --rotate-dir /data/scans
```

This creates manageable output files while maintaining scanning performance.

Sources: [doc/masscan.8.markdown:185-201](), [README.md:214-230]()

## 11. Performance Troubleshooting

### Common Performance Issues

1. **Low packet rate on Linux**: Check for `iptables` rules interfering with packet generation
2. **Network card throttling**: Some NICs implement rate limiting; check driver settings
3. **System resource limits**: Check system limits with `ulimit -a`
4. **PF_RING issues**: Verify driver installation and compatibility

### Packet Trace for Diagnostics

Use packet tracing to identify performance bottlenecks:

```
# masscan 10.0.0.0/24 -p80 --packet-trace --rate 1000
```

This shows packet generation and response patterns to help diagnose issues.

Sources: [README.md:165-173](), [doc/masscan.8.markdown:93-96]()

## Summary

Masscan's exceptional performance is achieved through its unique architecture and careful optimization of system resources. By properly configuring your hardware, network settings, and scan parameters, you can achieve scan rates of millions of packets per second. For the absolute highest performance, specialized hardware with PF_RING drivers enables scanning the entire Internet in minutes.

Always remember that high-rate scanning can impact target networks and generate complaints. Use these performance optimization techniques responsibly and consider the impact on the networks you're scanning.

Sources: [README.md:298-320](), [doc/masscan.8.markdown:440-468]()

---

# Page: Distributed Scanning

# Distributed Scanning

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



## Purpose and Scope

This document explains how to distribute masscan across multiple machines to accelerate large-scale network scans. Masscan's distributed scanning capabilities allow you to divide the scanning workload across multiple instances running on different machines, enabling faster completion of extensive scans like entire network ranges or the Internet. This page covers the two primary methods for distributing scans: shard-based distribution and resume-based distribution.

For information about performance optimization that doesn't involve multiple machines, see [Performance Optimization](#8.1).

## Overview of Distributed Scanning

Masscan can distribute scanning tasks across multiple instances, allowing you to leverage multiple machines to complete large scan jobs more quickly. This is particularly useful when scanning the entire Internet or very large networks, where a single machine might take too long to complete the task.

When using distributed scanning, each masscan instance works on a different subset of the overall target space, but the collective result covers the entire scope of the scan. The distribution is deterministic, ensuring no overlap between instances while maintaining the randomized probing pattern that masscan is known for.

```mermaid
flowchart TD
    subgraph "Scan Configuration"
        targets["Target IP Range"]
        ports["Port Range"]
        seed["Random Seed"]
    end

    subgraph "Distribution Methods"
        shard["Shard-based\nDistribution"]
        resume["Resume-based\nDistribution"]
    end

    subgraph "Multiple Instances"
        instance1["Instance 1"]
        instance2["Instance 2"]
        instance3["Instance 3"]
    end

    targets --> shard
    ports --> shard
    seed --> shard
    
    targets --> resume
    ports --> resume
    seed --> resume

    shard --> instance1
    shard --> instance2
    shard --> instance3
    
    resume --> instance1
    resume --> instance2
    resume --> instance3

    subgraph "Results"
        combined["Combined Scan Results"]
    end

    instance1 --> combined
    instance2 --> combined
    instance3 --> combined
```

Sources: [README.md:391-398](), [doc/masscan.8.markdown:178-184](), [doc/masscan.8.markdown:400-412]()

## Shard-based Distribution

Shard-based distribution is the simplest approach for distributing a scan. Using the `--shard` parameter, you specify which portion of the scan a particular instance should handle.

### How Sharding Works

The syntax for sharding is `--shard X/Y`, where:
- `X` is the shard number (starting from 1)
- `Y` is the total number of shards

Each shard handles a different subset of the targets, with masscan internally determining which targets belong to which shard through its indexing and randomization systems. When properly configured, the shards collectively scan the entire target space without overlap.

```mermaid
graph TD
    subgraph "Target Space"
        range["IP + Port Range"]
    end

    subgraph "Randomization"
        blackrock["BlackRock \nRandomizer"]
    end

    range --> blackrock

    subgraph "Sharding System"
        indexing["Internal Index"]
        shard1["Shard 1/3"]
        shard2["Shard 2/3"]
        shard3["Shard 3/3"]
    end

    blackrock --> indexing
    indexing --> shard1
    indexing --> shard2
    indexing --> shard3

    subgraph "Scan Distribution"
        machine1["Machine 1"]
        machine2["Machine 2"]
        machine3["Machine 3"]
    end

    shard1 --> machine1
    shard2 --> machine2
    shard3 --> machine3
```

Sources: [src/masscan.h:239-249](), [doc/masscan.8.markdown:179-184]()

### Example: Scanning the Internet Using Shards

To scan the entire Internet across three machines:

```
# On machine 1
masscan 0.0.0.0/0 -p0-65535 --shard 1/3

# On machine 2
masscan 0.0.0.0/0 -p0-65535 --shard 2/3

# On machine 3
masscan 0.0.0.0/0 -p0-65535 --shard 3/3
```

The most important aspect is that all machines must use the same configuration for:
- Target ranges
- Port ranges
- Random seed (if specified)

This ensures that the sharding correctly divides the work without missing targets or duplicating effort.

Sources: [README.md:391-398](), [doc/masscan.8.markdown:263-272]()

## Resume-based Distribution

The resume-based approach offers more flexibility for distributing scans. It uses the internal scan index to divide the work into chunks of a specific size.

### How Resume-based Distribution Works

Resume-based distribution uses two parameters:
- `--resume-index`: Specifies the starting point in the scan
- `--resume-count`: Specifies how many targets to scan from that point

Masscan internally maps each target (IP:port combination) to an index. When using resume-based distribution, you're explicitly telling each instance which range of indices to process.

```mermaid
graph TD
    subgraph "Target Space"
        total["Total IP:Port Combinations"]
    end

    subgraph "Internal Indexing"
        index0["Index 0"]
        index1000["Index 1000"]
        index2000["Index 2000"]
        index3000["Index 3000"]
        index4000["Index 4000"]
    end

    total --> index0
    total --> index1000
    total --> index2000
    total --> index3000
    total --> index4000

    subgraph "Resume-based Chunks"
        chunk1["Chunk 1\n0-999"]
        chunk2["Chunk 2\n1000-1999"]
        chunk3["Chunk 3\n2000-2999"]
        chunk4["Chunk 4\n3000-3999"]
    end

    index0 --> chunk1
    index1000 --> chunk2
    index2000 --> chunk3
    index3000 --> chunk4

    subgraph "Machine Assignment"
        machine1["Machine 1"]
        machine2["Machine 2"]
        machine3["Machine 3"]
        machine4["Machine 4"]
    end

    chunk1 --> machine1
    chunk2 --> machine2
    chunk3 --> machine3
    chunk4 --> machine4
```

Sources: [src/masscan.h:224-236](), [doc/masscan.8.markdown:278-287]()

### Example: Using Resume-based Distribution

To divide a scan of the Internet into chunks of 1000 targets:

```
# On machine 1
masscan 0.0.0.0/0 -p0-65535 --resume-index 0 --resume-count 1000

# On machine 2
masscan 0.0.0.0/0 -p0-65535 --resume-index 1000 --resume-count 1000

# On machine 3
masscan 0.0.0.0/0 -p0-65535 --resume-index 2000 --resume-count 1000

# On machine 4
masscan 0.0.0.0/0 -p0-65535 --resume-index 3000 --resume-count 1000
```

This approach is particularly useful for automated systems that dynamically assign work to available machines.

Sources: [README.md:400-412](), [doc/masscan.8.markdown:278-294]()

## Technical Implementation

Understanding the technical details of how masscan distributes work can help you configure distributed scanning effectively.

### Internal Indexing and Target Selection

Masscan uses an internal indexing system that assigns a unique index to each potential target (combination of IP address and port). The total number of indices is equal to the number of IP addresses multiplied by the number of ports in the scan.

```mermaid
graph TB
    subgraph "Scan Space Calculation"
        ips["IP Addresses in Range"]
        ports["Ports in Range"]
        multiply["×"]
        total["Total Scan Space Size"]
    end

    ips --> multiply
    ports --> multiply
    multiply --> total

    subgraph "Internal Index Mapping"
        index["Internal Index"]
        blackrock["BlackRock Randomizer"]
        target["Target Selection\n(IP:Port)"]
    end

    total --> index
    index --> blackrock
    blackrock --> target

    subgraph "Distribution Methods"
        shard["Shard Filter\ni % shard_count == shard_id - 1"]
        resume["Resume Filter\nresume_index ≤ i < resume_index + resume_count"]
    end

    target --> shard
    target --> resume
```

The distribution methods work by filtering which indices each instance processes:

- **Shard-based**: Instance handles indices where `index % shard_total == shard_id - 1`
- **Resume-based**: Instance handles indices where `resume_index ≤ index < resume_index + resume_count`

Sources: [README.md:347-375](), [README.md:391-412]()

### Randomization with Distributed Scanning

Masscan's BlackRock algorithm randomizes the order of targets while maintaining a deterministic pattern based on the seed. This ensures that:

1. Targets are probed in a random order to distribute load on target networks
2. The randomization is consistent across runs with the same seed
3. Different shards or resume chunks don't overlap

Each instance effectively probes a different subset of the targets, but the overall scan maintains the same randomized pattern as if it were run on a single machine.

Sources: [README.md:426-442]()

## Coordinating Multiple Instances

When distributing a scan across multiple machines, you need to consider how to coordinate and combine the results.

### Output Collection

There are several approaches to collecting and combining output from distributed scanning:

1. **Separate output files**: Each instance saves to its own output file, which you collect and combine later
2. **Network-based output**: Configure all instances to use `--output-format redis` to send results to a central Redis server
3. **Coordinated filenames**: Use the shard number in the output filename for easy identification

### Example: Redis Integration for Centralized Results

To configure all instances to report to a central Redis server:

```
# On all machines
masscan [targets] -p [ports] --shard X/Y --output-format redis --redis-host 192.168.1.100
```

This ensures all scan results are collected in one central location, regardless of which instance discovered them.

Sources: [src/masscan.h:458-462]()

## Best Practices for Distributed Scanning

For optimal results when using distributed scanning:

1. **Use consistent configuration**: Ensure all instances use identical target ranges, port lists, and scan parameters
2. **Set a fixed seed**: Use the same `--seed` value on all instances to ensure proper distribution
3. **Avoid overlapping resources**: Make sure each instance uses different:
   - Source IP addresses if on the same network
   - Output files if storing locally
4. **Monitor progress**: Track the progress of each instance to identify potential issues
5. **Consider network capacity**: Ensure each scanning machine has sufficient bandwidth for its portion of the scan

### When to Use Each Distribution Method

| Distribution Method | Best For | Advantages | Limitations |
|---------------------|----------|------------|-------------|
| Shard-based (`--shard X/Y`) | Fixed number of machines | Simple to configure | Less flexible for dynamic allocation |
| Resume-based (`--resume-index`/`--resume-count`) | Dynamic allocation, uneven distribution | More flexible for automation | Requires careful management of index ranges |

Sources: [README.md:391-412](), [doc/masscan.8.markdown:178-184](), [doc/masscan.8.markdown:263-294]()

## Conclusion

Masscan's distributed scanning capabilities allow you to leverage multiple machines to complete large-scale scans more quickly. Whether you choose shard-based or resume-based distribution depends on your specific requirements and environment. 

By understanding how masscan's internal indexing and randomization work, you can configure distributed scans that efficiently divide the workload while maintaining the tool's powerful scanning capabilities.

---

# Page: Vulnerability Checking

# Vulnerability Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [src/proto-ssl.c](src/proto-ssl.c)
- [src/proto-ssl.h](src/proto-ssl.h)

</details>



## Purpose and Scope

This document describes the vulnerability checking capabilities within masscan, focusing on how the tool detects common security vulnerabilities in target systems during scanning operations. Vulnerability checking in masscan is primarily focused on detection of SSL/TLS protocol vulnerabilities through its banner grabbing system. These checks allow for rapid, large-scale assessment of vulnerability presence across networks or the Internet.

For general banner grabbing information, see [Banner Grabbing and Protocol Parsing](#5).

Sources: [README.md:84-172](), [src/proto-ssl.c:1-47]()

## Supported Vulnerabilities

Masscan currently supports detection of several SSL/TLS vulnerabilities:

| Vulnerability | Description | Detection Method |
|---------------|-------------|-----------------|
| Heartbleed    | OpenSSL vulnerability (CVE-2014-0160) allowing memory contents leakage | Sends specially crafted heartbeat request and analyzes response |
| POODLE        | SSLv3 vulnerability (CVE-2014-3566) allowing decryption of secure communications | Tests SSLv3 support and protocol downgrades |
| Ticketbleed   | Vulnerability in F5 BIG-IP devices (CVE-2016-9244) leaking memory through session tickets | Examines session ticket response sizes |

Additional protocol-specific vulnerabilities may be added in future versions.

Sources: [src/proto-ssl.c:25-30](), [src/proto-ssl.c:97-99](), [src/proto-ssl.c:226-228](), [src/proto-ssl.c:324-327](), [src/proto-ssl.c:720-754]()

## Vulnerability Checking Architecture

### SSL/TLS Vulnerability Analysis System

```mermaid
flowchart TD
    subgraph "Vulnerability Check Flow"
        Start["Connection to Target"] --> ClientHello["Send ClientHello with Probe Capabilities"]
        ClientHello --> RecvHello["Receive ServerHello"]
        RecvHello --> Analysis["Protocol Analysis"]
        
        Analysis --> SSLVer["SSL/TLS Version Check"]
        Analysis --> CipherCheck["Cipher Suite Analysis"]
        Analysis --> Extensions["Extension Analysis"]
        
        SSLVer --> Poodle["POODLE Check"]
        Extensions --> HeartbeatExt["Heartbeat Extension Check"]
        
        HeartbeatExt --> SendHeartbleed["Send Heartbleed Probe"]
        SendHeartbleed --> RecvHeartbeat["Analyze Response Size"]
        RecvHeartbeat --> Decision["Vulnerability Detection"]
        
        Poodle --> Decision
        Decision --> Report["Generate Vulnerability Report"]
    end
```

Sources: [src/proto-ssl.c:95-118](), [src/proto-ssl.c:583-588](), [src/proto-ssl.c:720-726]()

### Code Structure for Vulnerability Detection

```mermaid
classDiagram
    class Banner1 {
        +is_heartbleed
        +is_poodle_sslv3
        +is_ticketbleed
        +is_capture_cert
        +is_capture_heartbleed
    }
    
    class SSL_Parser {
        +ssl_parse_record()
        +parse_handshake()
        +parse_server_hello()
        +parse_heartbeat()
        +parse_alert()
    }
    
    class BannerOutput {
        +append()
        +append_base64()
    }
    
    Banner1 --> SSL_Parser: configures checks
    SSL_Parser --> BannerOutput: reports findings
```

Sources: [src/proto-ssl.c:127-339](), [src/proto-ssl.c:668-775](), [src/proto-ssl.c:892-1054]()

## SSL/TLS Vulnerability Detection Mechanism

Masscan's vulnerability detection for SSL/TLS works by implementing a custom streaming state machine that parses SSL/TLS protocol responses. Unlike traditional protocol parsers that reassemble fragments, masscan's design allows it to maintain state across packet boundaries without reassembly, enabling support for millions of concurrent connections with minimal memory usage.

The vulnerability detection process follows these steps:

1. Establish a TCP connection to the target
2. Send a carefully crafted SSL/TLS ClientHello message 
3. Parse the ServerHello response to identify protocol version and extensions
4. For specific vulnerabilities:
   - **Heartbleed**: Send a heartbeat request and analyze response size
   - **POODLE**: Check for SSLv3 support and fallback behavior
   - **Ticketbleed**: Analyze session ticket length in ServerHello response

Detected vulnerabilities are reported in the scan output with the `PROTO_VULN` type tag.

Sources: [src/proto-ssl.c:31-47](), [src/proto-ssl.c:1076-1105](), [src/proto-ssl.c:668-775]()

## Using Vulnerability Checking

### Command-Line Usage

To perform vulnerability checking, you must enable banner grabbing with the `--banners` option. Specific vulnerability checks are enabled by additional flags:

```
# Check for Heartbleed vulnerability
masscan 192.168.0.0/16 -p443 --banners --heartbleed

# Check for POODLE vulnerability
masscan 192.168.0.0/16 -p443 --banners --poodle

# Check for both vulnerabilities
masscan 192.168.0.0/16 -p443 --banners --heartbleed --poodle
```

### Output Example

When vulnerabilities are detected, they appear in the scan output:

```
Discovered open port 443/tcp on 192.168.1.10
Banner on port 443/tcp on 192.168.1.10: [ssl] TLS/1.0 cipher:0x39
Banner on port 443/tcp on 192.168.1.10: [vuln] SSL[heartbeat] SSL[HEARTBLEED]
```

Sources: [README.md:171-172](), [src/proto-ssl.c:325-326](), [src/proto-ssl.c:723-725]()

## Implementation Details

### Heartbleed Detection

The Heartbleed vulnerability check works by:

1. Identifying if the target server supports the TLS heartbeat extension
2. Sending a specially crafted heartbeat request with a small payload size but claiming a larger size
3. Analyzing the response size - if the server returns more data than sent, it's vulnerable

The detection code leverages the record parsing architecture to send the heartbeat request at the appropriate time during the TLS handshake.

```mermaid
sequenceDiagram
    participant Client as "Masscan Scanner"
    participant Server as "Target Server"
    
    Client->>Server: TLS ClientHello (with heartbeat extension)
    Server->>Client: TLS ServerHello (with heartbeat extension)
    Server->>Client: Certificate
    Server->>Client: ServerHelloDone
    
    note over Client: Detects heartbeat extension enabled
    
    Client->>Server: Malformed Heartbeat (small payload, large length)
    
    alt Vulnerable Server
        Server->>Client: Heartbeat Response (with memory contents)
        note over Client: Detects large response = vulnerable
    else Patched Server
        Server->>Client: Proper Response or Error
        note over Client: Small/no response = not vulnerable
    end
```

Sources: [src/proto-ssl.c:583-588](), [src/proto-ssl.c:668-775](), [src/proto-ssl.c:1014-1027]()

### POODLE Detection

POODLE vulnerability detection involves:

1. Testing if the server supports SSLv3
2. Checking if the server supports TLS_FALLBACK_SCSV to prevent protocol downgrade attacks

The implementation examines the protocol version and alert messages from the server to determine vulnerability status.

Sources: [src/proto-ssl.c:97-102](), [src/proto-ssl.c:822-847]()

### Ticketbleed Detection

Ticketbleed detection works by:

1. Analyzing session ID length in the ServerHello message
2. Identifying oversized session ID responses which indicate memory leakage

Sources: [src/proto-ssl.c:226-228]()

## Extension Mechanism

Masscan's vulnerability checking system is designed for extensibility. The architecture separates protocol parsing from vulnerability identification, allowing new checks to be added with minimal changes to the core parsing logic.

To add new SSL/TLS vulnerability checks:

1. Update the SSL record parser to identify potential vulnerable conditions
2. Add appropriate flags to the Banner1 structure to enable/disable the check
3. Implement detection logic within the appropriate protocol parsing function
4. Update the banner output system to report findings

For non-SSL vulnerabilities, a similar pattern can be followed in the relevant protocol parser.

Sources: [src/proto-ssl.c:31-47](), [src/proto-ssl.c:126-139]()

## Security Considerations

When performing vulnerability scans, especially at high rates, consider the following:

1. Some vulnerability checks (particularly Heartbleed) may cause unstable services to crash
2. High-rate scanning can be disruptive to network operations
3. Always ensure you have proper authorization before performing vulnerability scans
4. Some jurisdictions may have legal restrictions on vulnerability scanning

The masscan tool itself has security measures to prevent exploitation from hostile targets, as described in the vulnerability information policy.

Sources: [VULNINFO.md:37-46]()