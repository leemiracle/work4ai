<!-- source: DeepWiki mcp.deepwiki.com · repo robertdavidgraham/masscan · page 3 Scanning Process · fetched 2026-11-19 -->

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

