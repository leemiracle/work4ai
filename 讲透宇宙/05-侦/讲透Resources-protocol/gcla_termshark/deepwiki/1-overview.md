<!-- source: DeepWiki mcp.deepwiki.com · repo gcla/termshark · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/Packages.md](docs/Packages.md)
- [docs/UserGuide.md](docs/UserGuide.md)

</details>



Termshark is a terminal-based user interface for tshark (the command-line version of Wireshark), enabling network packet analysis in text-based environments. This document provides a high-level overview of Termshark's architecture, functionality, and key components. For installation instructions, see [Installation](#1.1).

## Purpose and Scope

Termshark bridges the gap between command-line packet analysis with tshark and graphical analysis with Wireshark. It provides an interactive terminal UI for examining network traffic when working on remote systems or in environments where a GUI is unavailable or impractical.

Key capabilities include:
- Reading pcap files or capturing from live interfaces
- Filtering packets using Wireshark's display filters
- Analyzing packet contents with a three-pane view similar to Wireshark
- Reassembling and inspecting TCP and UDP streams
- Viewing network conversations by protocol
- Searching through packet content
- Copying packet data to the clipboard

Sources: [README.md:13-21]()

## System Architecture

Termshark follows a modular architecture with clear separation between the UI layer, core functionality, and network analysis components. All packet analysis relies on tshark, the command-line network protocol analyzer from the Wireshark project.

### High-Level Architecture

```mermaid
flowchart TD
    User[User] -->|"interacts with"| TermsharkUI[Termshark TUI]
    
    subgraph "Core Components"
        Main["Main Application"]
        Utils["Utility Functions"]
        Config["Configuration System"]
    end
    
    subgraph "User Interface"
        PacketListView["Packet List View"]
        PacketDetailsView["Packet Details View"]
        PacketBytesView["Packet Bytes View"]
        FilterWidget["Filter Widget"]
        StreamView["Stream View"]
        ConversationsView["Conversations View"]
    end
    
    subgraph "Network Analysis"
        PacketLoader["Packet Loader"]
        StreamLoader["Stream Loader"]
        ConvsLoader["Conversations Loader"]
        PsmlParser["PSML Parser"]
        PdmlParser["PDML Parser"]
    end
    
    subgraph "External Tools"
        Tshark["tshark"]
        Dumpcap["dumpcap"]
        Capinfos["capinfos"]
    end
    
    TermsharkUI --> Main
    
    Main --> PacketLoader
    Main --> Config
    Main --> Utils
    
    PacketListView --> PsmlParser
    PacketDetailsView --> PdmlParser
    
    PacketLoader --> Tshark
    PacketLoader --> Dumpcap
    StreamLoader --> Tshark
    ConvsLoader --> Tshark
    
    PsmlParser --> PacketListView
    PdmlParser --> PacketDetailsView
    
    StreamLoader --> StreamView
    ConvsLoader --> ConversationsView
```

Sources: [README.md:4-21](), [docs/UserGuide.md:12-26](), [docs/FAQ.md:382-404]()

## Data Flow

Termshark processes network packet data through a well-defined pipeline from input sources to UI display.

```mermaid
flowchart LR
    subgraph "Input Sources"
        PCAPFile["PCAP File"]
        LiveInterface["Network Interface"]
        FIFO["FIFO/Stdin"]
    end

    subgraph "Processing"
        Dumpcap["dumpcap"]
        Tshark["tshark"]
        
        subgraph "Data Formats"
            PSML["PSML (Packet Summary)"]
            PDML["PDML (Packet Details)"]
            RawBytes["Raw Bytes"]
            Streams["Stream Data"]
            Conversations["Conversations Data"]
        end
    end

    subgraph "User Interface"
        PacketList["Packet List View"]
        PacketDetails["Packet Details View"]
        PacketBytes["Packet Hex View"]
        StreamView["Stream View"]
        ConversationsView["Conversations View"]
        FilterBar["Filter Bar"]
    end

    PCAPFile --> Tshark
    LiveInterface --> Dumpcap
    FIFO --> Tshark
    Dumpcap --> Tshark
    
    Tshark --> PSML
    Tshark --> PDML
    Tshark --> RawBytes
    Tshark --> Streams
    Tshark --> Conversations
    
    PSML --> PacketList
    PDML --> PacketDetails
    RawBytes --> PacketBytes
    Streams --> StreamView
    Conversations --> ConversationsView
    
    FilterBar -.->|"Display Filter"| Tshark
```

Sources: [docs/UserGuide.md:80-110](), [docs/FAQ.md:206-242]()

## User Interface Components

Termshark's terminal interface is organized into several key views, similar to Wireshark's layout but adapted for a text-based environment.

### Main Interface Layout

```mermaid
flowchart TD
    subgraph "Main UI"
        FilterBar["Filter Bar"]
        
        subgraph "Three-Pane View"
            PacketList["Packet List View"]
            PacketDetails["Packet Details View"]
            PacketBytes["Packet Hex View"]
        end
    end
    
    subgraph "Additional Views"
        StreamView["Stream Reassembly View"]
        ConversationsView["Conversations View"]
        CaptureInfo["Capture File Properties"]
        CommandLine["Command-Line Interface"]
    end
    
    FilterBar --> PacketList
    PacketList --> PacketDetails
    PacketDetails --> PacketBytes
    
    PacketList -.->|"select TCP/UDP packet"| StreamView
    PacketList -.->|"analyze conversations"| ConversationsView
    CommandLine -.->|"issue commands"| Main["Main Application"]
```

Sources: [docs/UserGuide.md:196-242](), [docs/UserGuide.md:307-312](), [docs/UserGuide.md:314-343]()

### Packet Views

The main UI consists of three stacked views that work together to provide comprehensive packet analysis:

1. **Packet List View** - Displays a table of packets with columns for number, timestamp, source, destination, protocol, and info
2. **Packet Details View** - Shows the hierarchical structure of the selected packet
3. **Packet Hex View** - Presents the raw bytes of the selected packet in hexadecimal format

Users can navigate between these views using Tab key or mouse clicks, and can customize their relative sizes or maximize a specific view. The packet structure view can be expanded and collapsed to explore protocol layers, with corresponding sections highlighted in the hex view.

Sources: [docs/UserGuide.md:209-247]()

## tshark Integration

Termshark relies entirely on tshark for packet analysis capabilities. It runs various tshark commands to:

1. Generate PSML (Packet Summary Markup Language) for the packet list view
2. Generate PDML (Packet Details Markup Language) for the packet details view
3. Extract raw packet bytes for the hex view
4. Validate display filter expressions
5. Reassemble TCP/UDP streams
6. Analyze network conversations
7. Load packet metadata via capinfos

For large pcap files, Termshark optimizes performance by loading PDML data in 1000-packet chunks as needed, rather than processing the entire file at once.

Sources: [docs/FAQ.md:207-242](), [docs/FAQ.md:82-92](), [README.md:77-78]()

### Command Examples

Termshark executes commands like these behind the scenes:

- For packet summary data:
  ```
  tshark -T psml -r file.pcap -Y '<display filter>' -o gui.column.format:"..."
  ```

- For packet details data:
  ```
  tshark -T pdml -r file.pcap -Y '<display filter> and frame.number >= 1000 and frame.number < 2000'
  ```

- For stream reassembly:
  ```
  tshark -r file.pcap -q -z follow,tcp,raw,<stream-id>
  ```

- For validating filters:
  ```
  tshark -Y '<expression>' -r empty.pcap
  ```

Sources: [docs/FAQ.md:209-230](), [docs/FAQ.md:251-277]()

## Configuration System

Termshark offers extensive configuration options, all stored in its configuration file:

- **Profiles**: Allows creating separate configuration profiles with different settings
- **Themes**: Supports customizing colors and appearance for different terminal capabilities
- **Key mappings**: Enables creating custom keyboard shortcuts
- **Column formats**: Lets users customize columns displayed in the packet list view

Configuration is stored in:
- Linux: `~/.config/termshark/termshark.toml`
- macOS: `~/Library/Application Support/termshark/termshark.toml`
- Windows: `%APPDATA%\termshark\termshark.toml`

Sources: [docs/UserGuide.md:497-505](), [docs/UserGuide.md:536-643](), [docs/FAQ.md:169-181]()

## Features and Capabilities

### Packet Capture and Analysis

- Read pcap files or capture from live interfaces using tshark/dumpcap
- Apply Wireshark-compatible display filters
- Sort packets by column values
- Search within packet content (list, structure, or bytes view)
- Mark packets for quick navigation

### Stream and Conversation Analysis

- Reassemble and inspect TCP and UDP streams
- View streams in ASCII, hex, or raw format
- Analyze conversations by Ethernet, IP, TCP, or UDP protocols
- Filter by client/server direction or specific endpoints

### User Interface Features

- Dark mode for reduced eye strain
- Customizable themes for different terminal capabilities
- Vim-style navigation (hjkl, gg, G, etc.)
- Command-line interface for quick actions
- Copy mode for transferring packet data to clipboard
- Support for mouse interaction

Sources: [docs/UserGuide.md:249-303](), [docs/UserGuide.md:314-345](), [docs/UserGuide.md:347-359](), [docs/UserGuide.md:419-437]()

## Technical Requirements

Termshark requires:
1. tshark v1.10.2 or higher (2013+)
2. Go 1.12+ for compilation (latest recommended)
3. Terminal with 256-color support for optimal experience

The application is available for Linux, macOS, BSD variants, Windows, and Android (via Termux).

Sources: [README.md:77-78](), [docs/FAQ.md:443-444](), [README.md:20]()

---

