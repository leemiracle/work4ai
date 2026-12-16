<!-- source: DeepWiki mcp.deepwiki.com · repo robertdavidgraham/masscan · page 2 Core Architecture · fetched 2026-11-19 -->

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

