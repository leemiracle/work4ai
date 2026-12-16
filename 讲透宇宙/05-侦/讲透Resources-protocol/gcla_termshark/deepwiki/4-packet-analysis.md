<!-- source: DeepWiki mcp.deepwiki.com · repo gcla/termshark · page 4 Packet Analysis · fetched 2026-11-16 -->

# Packet Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cmd/termshark/termshark.go](cmd/termshark/termshark.go)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/Packages.md](docs/Packages.md)
- [docs/UserGuide.md](docs/UserGuide.md)
- [ui/ui.go](ui/ui.go)

</details>



Termshark's packet analysis system is the core functionality that enables capturing, loading, processing, and displaying network packets in the terminal interface. This page explains how termshark handles packet data from source to display, including the loading pipeline, caching mechanisms, and advanced analysis features.

For information about the user interface components that display packets, see [User Interface](#3). For configuration options related to packet analysis, see [Configuration](#5).

## Data Flow Architecture

Termshark employs a tiered loading approach to efficiently process packet captures while maintaining UI responsiveness. The system uses different data formats for different views:

- **PSML** (Packet Summary Markup Language): For the packet list view
- **PDML** (Packet Details Markup Language): For the packet structure view
- **Raw bytes**: For the packet hex view

### Packet Loading Pipeline

```mermaid
flowchart TD
    subgraph "Input Sources"
        PcapFile["Pcap File"]
        Interface["Network Interface"]
        Fifo["FIFO/Stdin"]
    end

    subgraph "tshark Processes"
        PSMLProcess["PSML Process"]
        PDMLProcess["PDML Process"]
        BytesProcess["Raw Bytes Process"]
    end

    subgraph "Data Loaders"
        PacketLoader["PacketLoader"]
        PsmlLoader["PsmlLoader"]
        PdmlLoader["PdmlLoader"]
        PcapLoader["PcapLoader"]
    end

    subgraph "UI Views"
        ListView["Packet List View"]
        StructView["Packet Structure View"]
        HexView["Packet Hex View"]
    end

    PcapFile --> PacketLoader
    Interface --> PacketLoader
    Fifo --> PacketLoader

    PacketLoader --> PsmlLoader
    PacketLoader --> PdmlLoader
    PacketLoader --> PcapLoader

    PsmlLoader --> PSMLProcess
    PdmlLoader --> PDMLProcess
    PcapLoader --> BytesProcess

    PSMLProcess --> ListView
    PDMLProcess --> StructView
    BytesProcess --> HexView
```

Sources: [cmd/termshark/termshark.go:880-888](), [ui/ui.go:888-890]()

### Loading Sequence

```mermaid
sequenceDiagram
    participant UI as UI System
    participant Loader as PacketLoader
    participant tshark as tshark Processes
    participant Cache as Cache System

    UI->>Loader: RequestLoadPcap(file, filter)
    Loader->>tshark: Execute tshark -T psml
    tshark->>Loader: PSML data
    Loader->>Cache: Store PSML data
    Loader->>UI: Update packet list

    UI->>Loader: Select packet
    alt PDML data in cache
        Loader->>Cache: Retrieve cached PDML
    else PDML not in cache
        Loader->>tshark: Execute tshark -T pdml (with frame.number filter)
        tshark->>Loader: PDML data
        Loader->>Cache: Store PDML data
    end
    Loader->>UI: Update packet structure view

    UI->>Loader: Request packet bytes
    alt Bytes data in cache
        Loader->>Cache: Retrieve cached bytes
    else Bytes not in cache
        Loader->>tshark: Execute tshark with pcap output
        tshark->>Loader: Raw packet bytes
        Loader->>Cache: Store bytes data
    end
    Loader->>UI: Update packet hex view
```

Sources: [cmd/termshark/termshark.go:932-947](), [ui/ui.go:486-639]()

## Packet Sources

Termshark can analyze packets from multiple sources:

1. **Pcap Files**: Load packets from a previously captured file
2. **Network Interfaces**: Capture packets live from network interfaces
3. **FIFOs or Stdin**: Read packets from a pipe or standard input

### Live Capture Process

When capturing from interfaces, termshark uses the following process:

```mermaid
flowchart TD
    User["User"]
    Termshark["Termshark"]
    Dumpcap["dumpcap"]
    TempFile["Temporary File"]
    
    User -->|"Select interface"| Termshark
    Termshark -->|"Start capture"| Dumpcap
    Dumpcap -->|"Write packets"| TempFile
    TempFile -->|"Read packets"| Termshark
    Termshark -->|"Display packets"| User
    User -->|"Apply filters"| Termshark
```

Sources: [cmd/termshark/termshark.go:791-806](), [cmd/termshark/termshark.go:961-973]()

## Core Components

### PacketLoader

The `PacketLoader` is the central component coordinating all packet loading operations. It manages three sub-loaders:

```mermaid
classDiagram
    class PacketLoader {
        +PsmlLoader
        +PdmlLoader
        +ParentLoader
        +RequestLoadPcap()
        +RequestLoadInterfaces()
        +CloseMain()
        +PsmlData() [][]string
        +LoadingAnything() bool
    }
    
    class PsmlLoader {
        +IsLoading() bool
        +Lock()
        +Unlock()
    }
    
    class PdmlLoader {
        +IsLoading() bool
        +LoadIsVisible() bool
        +Lock()
        +Unlock()
    }
    
    class PcapLoader {
        +KillAfterReadingThisMany int
        +CacheSize int
    }
    
    PacketLoader --> PsmlLoader
    PacketLoader --> PdmlLoader
    PacketLoader --> PcapLoader
```

Sources: [ui/ui.go:888-890](), [cmd/termshark/termshark.go:880-884]()

### Caching Mechanism

Termshark uses a multi-level caching system to optimize performance:

1. **PSML Cache**: Stores packet summary information for all packets
2. **PDML Cache**: Stores detailed packet structure in chunks (default: 1000 packets)
3. **Pcap Cache**: Stores raw packet bytes data in chunks

These caches are managed using memory and disk to balance performance and resource usage.

Sources: [cmd/termshark/termshark.go:779-785](), [ui/ui.go:632-639]()

## Packet Views

Termshark provides three interconnected views of packet data:

### Packet List View

Displays a summary of all packets with columns like number, time, source, destination, protocol, and information. This view uses PSML data from tshark.

### Packet Structure View

Shows the detailed protocol structure of the selected packet in an expandable tree format. This view uses PDML data from tshark.

```mermaid
flowchart TD
    subgraph "Packet Structure Components"
        structNode["PDML Tree Node"]
        expander["Expander Widget"]
        menuButton["Context Menu Button"]
        filterMenu["Filter Menu"]
    end
    
    structNode -->|"Expand/Collapse"| expander
    structNode -->|"Right-click"| menuButton
    menuButton -->|"Open"| filterMenu
    
    subgraph "Filter Actions"
        applyColumn["Apply as Column"]
        applyFilter["Apply as Filter"]
        prepFilter["Prepare Filter"]
    end
    
    filterMenu --- applyColumn
    filterMenu --- applyFilter
    filterMenu --- prepFilter
```

Sources: [ui/ui.go:702-890]()

### Packet Hex View

Displays the raw bytes of the selected packet in hexadecimal and ASCII formats. This view uses raw packet data from tshark.

## Filtering System

Termshark supports two types of packet filters:

1. **Capture Filters**: Applied during packet capture (BPF syntax)
2. **Display Filters**: Applied to already captured packets (Wireshark syntax)

```mermaid
flowchart LR
    User["User"]
    FilterWidget["FilterWidget"]
    Validator["DisplayFilterValidator"]
    Tshark["tshark"]
    
    User -->|"Enter filter"| FilterWidget
    FilterWidget -->|"Validate"| Validator
    Validator -->|"Check syntax"| Tshark
    Tshark -->|"Result"| Validator
    Validator -->|"Update UI"| FilterWidget
    FilterWidget -->|"Apply valid filter"| Loader["PacketLoader"]
    Loader -->|"Reload with filter"| Tshark
```

Sources: [cmd/termshark/termshark.go:895-909](), [ui/ui.go:362-377]()

## Advanced Analysis Features

### Stream Reassembly

Termshark can reassemble TCP and UDP streams to show the complete conversation between two endpoints:

```mermaid
flowchart TD
    PacketView["Packet List View"]
    Menu["Analysis Menu"]
    StreamUI["Stream Reassembly UI"]
    StreamLoader["Stream Loader"]
    Tshark["tshark"]
    
    PacketView -->|"Select packet"| Menu
    Menu -->|"Reassemble stream"| StreamUI
    StreamUI -->|"Request stream"| StreamLoader
    StreamLoader -->|"tshark -z follow,tcp,raw"| Tshark
    Tshark -->|"Stream data"| StreamLoader
    StreamLoader -->|"Format data"| StreamUI
    
    subgraph "View Options"
        ASCII["ASCII Format"]
        Hex["Hex Format"]
        Raw["Raw Format"]
    end
    
    StreamUI --- ASCII
    StreamUI --- Hex
    StreamUI --- Raw
```

Sources: [ui/ui.go:275-285](), [cmd/termshark/termshark.go:252-269]()

### Conversation Analysis

Termshark provides conversation analysis functionality to summarize traffic between endpoints by protocol type:

```mermaid
flowchart TD
    Menu["Analysis Menu"]
    ConvsUI["Conversations UI"]
    ConvsLoader["Conversations Loader"]
    Tshark["tshark"]
    
    Menu -->|"Conversations"| ConvsUI
    ConvsUI -->|"Request data"| ConvsLoader
    ConvsLoader -->|"tshark -z conv,eth/ip/tcp/udp"| Tshark
    Tshark -->|"Conversation data"| ConvsLoader
    ConvsLoader -->|"Format data"| ConvsUI
    
    subgraph "Protocol Types"
        Ethernet["Ethernet"]
        IPv4["IPv4"]
        IPv6["IPv6"]
        TCP["TCP"]
        UDP["UDP"]
    end
    
    ConvsUI --- Ethernet
    ConvsUI --- IPv4
    ConvsUI --- IPv6
    ConvsUI --- TCP
    ConvsUI --- UDP
```

Sources: [ui/ui.go:27](), [cmd/termshark/termshark.go:27]()

### Packet Search

Termshark provides powerful search capabilities to find information within packets:

```mermaid
flowchart TD
    SearchWidget["SearchWidget"]
    SearchEngine["Search Engine"]
    UI["UI System"]
    Tshark["tshark"]
    
    SearchWidget -->|"Search request"| SearchEngine
    
    subgraph "Search Types"
        ListSearch["Packet List Search"]
        StructSearch["Packet Structure Search"]
        BytesSearch["Packet Bytes Search"]
        FilterSearch["Display Filter Search"]
    end
    
    SearchEngine --- ListSearch
    SearchEngine --- StructSearch
    SearchEngine --- BytesSearch
    SearchEngine --- FilterSearch
    
    FilterSearch -->|"tshark -Y filter"| Tshark
    Tshark -->|"Matching packets"| FilterSearch
    
    SearchEngine -->|"Navigate to match"| UI
```

Sources: [ui/ui.go:209-211](), [cmd/termshark/termshark.go:67]()

### Packet Marking

Termshark provides a vim-style marking system to bookmark packets for quick navigation:

- Local marks (a-z): For navigating within the current capture
- Global marks (A-Z): For navigating across different capture files

Sources: [ui/ui.go:237-241](), [ui/ui.go:267-269]()

## Integration with tshark

Termshark generates all packet data by spawning tshark processes with specific arguments:

```mermaid
flowchart LR
    Termshark["Termshark"]
    
    subgraph "tshark Commands"
        PsmlCmd["tshark -T psml"]
        PdmlCmd["tshark -T pdml"]
        BytesCmd["tshark -w -"]
        ValidateCmd["tshark -Y filter"]
        StreamCmd["tshark -z follow"]
        ConvsCmd["tshark -z conv"]
    end
    
    Termshark --- PsmlCmd
    Termshark --- PdmlCmd
    Termshark --- BytesCmd
    Termshark --- ValidateCmd
    Termshark --- StreamCmd
    Termshark --- ConvsCmd
```

Termshark constructs the appropriate tshark commands based on the current user request and display filters, handling all the complexity of interfacing with tshark.

Sources: [cmd/termshark/termshark.go:582-595](), [cmd/termshark/termshark.go:880-884]()

## Performance Considerations

Termshark employs several strategies to maintain performance with large captures:

1. **Chunked Loading**: PDML data is loaded in chunks (default: 1000 packets) to avoid loading the entire file at once
2. **Memory Management**: Cached data is compressed in memory to reduce footprint
3. **Prioritized Loading**: Data for packets in or near the current view is loaded first
4. **Disk Caching**: Temporary packet data is stored on disk and loaded on demand

For large captures, termshark will display a progress bar showing the loading status of different components.

Sources: [ui/ui.go:486-639](), [cmd/termshark/termshark.go:779-785]()

## Troubleshooting

Common issues with packet analysis in termshark:

1. **Slow loading**: Consider increasing the pcap cache size or bundle size in the configuration
2. **Memory usage**: For very large captures, consider using memory-limiting options
3. **Interface access errors**: May require proper permissions or running as root

For more information about troubleshooting, see the FAQ documentation.

Sources: [cmd/termshark/termshark.go:726-760]()

---

