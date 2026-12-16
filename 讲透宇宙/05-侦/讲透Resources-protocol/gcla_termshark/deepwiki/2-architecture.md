<!-- source: DeepWiki mcp.deepwiki.com · repo gcla/termshark · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/termshark/termshark.go](cmd/termshark/termshark.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [ui/dialog.go](ui/dialog.go)
- [ui/messages.go](ui/messages.go)
- [ui/ui.go](ui/ui.go)
- [utils.go](utils.go)
- [utils_test.go](utils_test.go)

</details>



This document provides an overview of Termshark's architecture, explaining the key components and how they interact to create a terminal-based packet analyzer. For a user-focused introduction, see the [Overview](#1) page.

## High-Level Architecture Overview

Termshark is a terminal user interface (TUI) for tshark, the command-line version of Wireshark. It uses external packet capture and analysis tools while providing a user-friendly interface similar to Wireshark but in a terminal environment.

```mermaid
graph TD
    User["User"] -->|"interacts with"| TUI["Terminal UI"]
    TUI -->|"sends commands to"| Core["Core Components"]
    Core -->|"interacts with"| External["External Tools"]
    External -->|"processes"| Data["Packet Data"]
    Data -->|"displayed in"| TUI
```

Sources: [cmd/termshark/termshark.go:55-109](), [ui/ui.go:95-156]()

## Core Components

The core components manage application initialization, packet sources, and coordinate between the UI and external tools.

```mermaid
graph TD
    Main["main()"] -->|"initializes"| Config["Configuration System"]
    Main -->|"processes"| CLI["Command Line Args"]
    Main -->|"manages"| PacketSources["Packet Sources"]
    Main -->|"sets up"| UISystem["UI System"]
    
    PacketSources -->|"can be"| FileSource["FileSource"]
    PacketSources -->|"can be"| InterfaceSource["InterfaceSource"]
    PacketSources -->|"can be"| PipeSource["PipeSource"]
    PacketSources -->|"can be"| FifoSource["FifoSource"]
    
    Config -->|"loads"| Profiles["profiles.Config"]
    Config -->|"manages"| Settings["Application Settings"]
    
    UISystem -->|"creates"| UIApp["gowid.App"]
    UISystem -->|"initializes"| WidgetHierarchy["Widget Hierarchy"]
```

Sources: [cmd/termshark/termshark.go:111-206](), [utils.go:253-295]()

### Application Entry Point

The entry point is in `cmd/termshark/termshark.go`, which contains:

- `main()`: Sets up goroutine tracking and manages application lifecycle
- `cmain()`: Core initialization function that processes arguments and starts packet analysis

The application uses multiple goroutines for concurrency:

1. Main goroutine for UI and event handling
2. Packet loading goroutines for processing packet data
3. Configuration watching goroutines for detecting config changes

Sources: [cmd/termshark/termshark.go:55-109](), [cmd/termshark/termshark.go:111-206]()

### Command Line Processing

Termshark processes command-line arguments in two modes:

1. **Pass-through Mode**: When output is not a terminal, or `--pass-thru` is specified, Termshark executes tshark directly with the provided arguments.
2. **Interactive Mode**: The default mode with the terminal UI.

Sources: [cmd/termshark/termshark.go:218-266](), [cmd/termshark/termshark.go:267-320]()

### Packet Sources

Termshark abstracts different packet sources through interfaces in the `pcap` package:

- **FileSource**: Reads packets from pcap/pcapng files
- **InterfaceSource**: Captures live packets from network interfaces
- **PipeSource**: Reads packets from standard input or pipes
- **FifoSource**: Reads packets from named pipes (FIFOs)

These are processed differently depending on the source type, with interfaces requiring special handling for live capture.

Sources: [cmd/termshark/termshark.go:395-458](), [cmd/termshark/termshark.go:791-802]()

### Configuration System

Termshark uses a hierarchical configuration system:

- Global configuration stored in standard locations using `configdir`
- Profile-based configuration for different settings contexts
- Command-line overrides for temporary settings changes

Config files manage settings like TUI appearance, tshark binary paths, column formats, and key mappings.

Sources: [utils.go:253-295](), [cmd/termshark/termshark.go:141-158]()

## External Tool Integration

Termshark integrates with several external tools for packet capture and analysis.

```mermaid
graph TD
    Termshark["Termshark"] -->|"locates"| TsharkBin["TSharkBin()"]
    Termshark -->|"uses"| DumpcapBin["DumpcapBin()"]
    Termshark -->|"uses"| CapinfoBin["CapinfosBin()"]
    
    TsharkBin -->|"executes for PSML"| TsharkPsml["tshark -T psml"]
    TsharkBin -->|"executes for PDML"| TsharkPdml["tshark -T pdml"]
    TsharkBin -->|"executes for bytes"| TsharkHex["tshark -x"]
    TsharkBin -->|"validates filters"| TsharkFilter["tshark -Y filter"]
    
    DumpcapBin -->|"captures from"| NetworkInterface["Network Interface"]
    CapinfoBin -->|"gets info about"| PcapFile["PCAP File"]
```

Sources: [utils.go:143-224](), [utils.go:297-328]()

### tshark Integration

Termshark uses tshark for its core packet analysis functionality:

1. **PSML Generation**: Creates packet summary data using `-T psml`
2. **PDML Generation**: Creates detailed packet data using `-T pdml`
3. **Raw Bytes Extraction**: Extracts hexadecimal packet data
4. **Filter Validation**: Validates Wireshark display filter syntax
5. **Stream Reassembly**: Reconstructs TCP/UDP sessions

Termshark validates the tshark version to ensure compatibility, requiring at least version 1.10.2.

Sources: [utils.go:143-168](), [cmd/termshark/termshark.go:582-620]()

### dumpcap Integration

For live packet capture, Termshark uses dumpcap:

1. Captures packets from network interfaces
2. Writes captured packets to temporary files
3. Provides efficient packet capture capabilities

Sources: [utils.go:297-321](), [cmd/termshark/termshark.go:951-968]()

### capinfos Integration

Termshark uses capinfos to retrieve metadata about pcap files:

1. Gets information like packet count, capture duration, and file size
2. Provides this data for the capture information views

Sources: [utils.go:325-328]()

## Packet Analysis System

The packet analysis system processes packet data through a structured pipeline.

```mermaid
graph TD
    PacketLoader["PacketLoader"] -->|"manages"| PsmlLoader["PsmlLoader"]
    PacketLoader -->|"manages"| PdmlLoader["PdmlLoader"]
    
    PsmlLoader -->|"executes"| TsharkPsml["tshark -T psml"]
    PdmlLoader -->|"executes"| TsharkPdml["tshark -T pdml"]
    
    TsharkPsml -->|"produces"| PsmlData["PSML XML"]
    TsharkPdml -->|"produces"| PdmlData["PDML XML"]
    
    PsmlData -->|"parsed by"| PsmlModel["psmlmodel.Model"]
    PdmlData -->|"parsed by"| PdmlTree["pdmltree.Model"]
    
    PsmlModel -->|"displays in"| PacketListView["packetListView"]
    PdmlTree -->|"displays in"| PacketDetailsView["packetStructureViewHolder"]
```

Sources: [ui/ui.go:888-891](), [ui/ui.go:492-601]()

### Packet Loader

The `PacketLoader` is the central component that manages packet loading and processing:

1. Coordinates the execution of tshark for different data formats
2. Handles caching of packet data for performance
3. Applies display filters to packet data
4. Updates the UI as packets are loaded

Configured with parameters for cache size and packets per load, it optimizes loading performance.

Sources: [ui/ui.go:888-891](), [cmd/termshark/termshark.go:880-884]()

### PSML Processing

The Packet Summary Markup Language (PSML) processing pipeline:

1. Tshark generates PSML XML from the packet source
2. The XML is parsed and converted to a table model
3. The model is displayed in the packet list view

This provides the summary view of packets in the main packet list.

Sources: [ui/ui.go:492-601]()

### PDML Processing

The Packet Details Markup Language (PDML) processing pipeline:

1. Tshark generates PDML XML for selected packets
2. The XML is parsed into a hierarchical tree model
3. The model is displayed in the packet details view

This provides the expandable, detailed view of packet structure.

Sources: [ui/ui.go:701-862]()

## Terminal UI System

Termshark's UI is built with the gowid library, organizing widgets in a component hierarchy.

```mermaid
graph TD
    AppView["appView"] -->|"contains"| MainView["mainView"]
    AppView -->|"contains"| MinibufferView["mbView"]
    
    MainView -->|"contains"| MainViewRows["mainviewRows"]
    MainViewRows -->|"contains"| FilterRow["filterCols"]
    MainViewRows -->|"contains"| PacketViews["packet views"]
    
    PacketViews -->|"includes"| PacketListView["packetListViewHolder"]
    PacketViews -->|"includes"| PacketDetailsView["packetStructureViewHolder"]
    PacketViews -->|"includes"| PacketHexView["packetHexViewHolder"]
    
    FilterRow -->|"contains"| FilterWidget["FilterWidget"]
    FilterRow -->|"may contain"| SearchWidget["SearchWidget"]
```

Sources: [ui/ui.go:95-156]()

### UI Component Hierarchy

The UI is organized as a hierarchy of widgets:

1. **App View**: The root widget containing the main view and minibuffer
2. **Main View**: Contains the filter bar and packet views 
3. **Packet Views**: Three main views - packet list, packet details, and packet hex
4. **Alternative Views**: Stream reassembly and conversations views

This structure allows for flexible layouts and focus management between different UI components.

Sources: [ui/ui.go:95-136]()

### UI Event Loop

The UI uses an event-driven architecture for handling user interaction:

1. User input (keyboard/mouse) generates events
2. Events are dispatched to appropriate handlers
3. Handlers update application state
4. UI is refreshed to reflect state changes

This main event loop is responsible for coordinating all UI updates and responding to user actions.

Sources: [cmd/termshark/termshark.go:1020-1290]()

### Key UI Components

Important UI components include:

- **FilterWidget**: Provides display filter input with auto-completion
- **packetListView**: Displays the packet summary table
- **packetStructureViewHolder**: Shows detailed packet structure as an expandable tree
- **packetHexViewHolder**: Displays raw packet bytes in hexadecimal and ASCII
- **MinibufferWidget**: Provides a command-line interface within the TUI

Sources: [ui/ui.go:139-153]()

## Data Flow

Packet data flows through Termshark in a structured pipeline from capture to display.

```mermaid
flowchart LR
    subgraph "Input Sources"
        PCAP["PCAP File"]
        Interface["Network Interface"]
        Pipe["Pipe/FIFO"]
    end
    
    subgraph "Data Processing"
        Tshark["tshark"]
        PsmlParser["PSML Parser"]
        PdmlParser["PDML Parser"]
        BytesExtractor["Bytes Extractor"]
    end
    
    subgraph "UI Display"
        PacketList["Packet List View"]
        PacketDetails["Packet Details View"]
        PacketHex["Packet Hex View"]
    end
    
    PCAP -->|"read by"| Tshark
    Interface -->|"captured by"| Dumpcap["dumpcap"]
    Pipe -->|"read by"| Tshark
    Dumpcap -->|"writes to"| TempPcap["Temporary PCAP"]
    TempPcap -->|"read by"| Tshark
    
    Tshark -->|"generates"| PsmlXML["PSML XML"]
    Tshark -->|"generates"| PdmlXML["PDML XML"]
    Tshark -->|"extracts"| RawBytes["Raw Bytes"]
    
    PsmlXML -->|"parsed by"| PsmlParser
    PdmlXML -->|"parsed by"| PdmlParser
    RawBytes -->|"processed by"| BytesExtractor
    
    PsmlParser -->|"updates"| PacketList
    PdmlParser -->|"updates"| PacketDetails
    BytesExtractor -->|"updates"| PacketHex
```

Sources: [cmd/termshark/termshark.go:395-458](), [ui/ui.go:888-891]()

### Input Processing

Data enters Termshark through several paths:

1. **PCAP Files**: Read directly by tshark
2. **Network Interfaces**: Captured by dumpcap to a temporary file
3. **Pipes/FIFOs**: Read directly from standard input or named pipes

The system handles each source type differently, with special logic for interfaces and pipes.

Sources: [cmd/termshark/termshark.go:395-458](), [cmd/termshark/termshark.go:791-802]()

### Data Processing Pipeline

The data processing pipeline consists of several stages:

1. **PSML Generation**: tshark converts packets to PSML XML
2. **PSML Parsing**: XML is parsed into a model for the packet list
3. **PDML Generation**: For selected packets, tshark generates PDML XML
4. **PDML Parsing**: XML is parsed into a tree model for packet details
5. **Bytes Extraction**: Raw packet bytes are extracted for the hex view

These processes run asynchronously to keep the UI responsive during analysis.

Sources: [ui/ui.go:888-891](), [ui/ui.go:492-601]()

### Display Filtering

Termshark supports Wireshark-compatible display filters:

1. Filters are entered in the filter bar
2. They're validated through tshark
3. Valid filters are applied to the packet data
4. The UI updates to show filtered results

The filtering system includes auto-completion based on field names and recent filters.

Sources: [ui/ui.go:893-907](), [widgets/filter/filter.go]()

## Concurrency Model

Termshark uses Go's concurrency features extensively for responsive performance.

```mermaid
graph TD
    MainGoroutine["Main Goroutine"] -->|"handles"| UIEventLoop["UI Event Loop"]
    MainGoroutine -->|"coordinates"| OtherGoroutines["Worker Goroutines"]
    
    OtherGoroutines -->|"includes"| PsmlLoaderGoroutine["PSML Loader"]
    OtherGoroutines -->|"includes"| PdmlLoaderGoroutine["PDML Loader"]
    OtherGoroutines -->|"includes"| ConfigWatcherGoroutine["Config Watcher"]
    OtherGoroutines -->|"includes"| FilterCompleterGoroutine["Filter Completer"]
    
    UIEventLoop -->|"processes"| UserInput["User Input"]
    UIEventLoop -->|"updates"| UIComponents["UI Components"]
    
    PsmlLoaderGoroutine -->|"signals completion via"| ChanPsml["Channels"]
    PdmlLoaderGoroutine -->|"signals completion via"| ChanPdml["Channels"] 
    
    ChanPsml -->|"triggers"| UIUpdate["UI Updates"]
    ChanPdml -->|"triggers"| UIUpdate
```

Sources: [cmd/termshark/termshark.go:59-68](), [cmd/termshark/termshark.go:1020-1290]()

### Goroutine Management

Termshark uses several goroutines:

1. **Main Goroutine**: Handles the UI event loop
2. **Packet Loading Goroutines**: Process packet data asynchronously
3. **Filter Completion Goroutine**: Updates filter auto-completions
4. **Configuration Watching Goroutine**: Monitors config file changes

Goroutines are tracked with WaitGroups to ensure clean shutdown.

Sources: [cmd/termshark/termshark.go:59-73]()

### Channel-Based Communication

Communication between goroutines is primarily through channels:

- `CacheRequestsChan`: Coordinates packet data loading
- `QuitRequestedChan`: Signals application shutdown
- `StartUIChan`: Coordinates UI startup

This channel-based approach provides thread-safe communication between components.

Sources: [ui/ui.go:230-234](), [cmd/termshark/termshark.go:1020-1290]()

## Summary

Termshark's architecture provides a powerful terminal-based packet analysis environment by combining:

1. **Wireshark Integration**: Leveraging tshark, dumpcap, and capinfos for robust packet analysis
2. **Responsive TUI**: Using gowid to create a user-friendly terminal interface
3. **Efficient Data Processing**: Processing packet data asynchronously for performance
4. **Flexible Input Options**: Supporting various packet sources (files, interfaces, pipes)

This architecture allows users to perform sophisticated packet analysis tasks in terminal environments where a GUI is unavailable or undesirable.

Sources: [cmd/termshark/termshark.go](), [ui/ui.go](), [utils.go]()

---

