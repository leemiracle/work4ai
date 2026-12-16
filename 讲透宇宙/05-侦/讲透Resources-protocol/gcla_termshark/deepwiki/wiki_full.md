# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [README.md](README.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/Packages.md](docs/Packages.md)
- [docs/UserGuide.md](docs/UserGuide.md)

</details>



This document outlines how to install Termshark on various platforms and environments. Termshark is a terminal user-interface for tshark (the command-line version of Wireshark), designed to help analyze network packet captures directly in your terminal. For information about configuring Termshark after installation, see [Configuration](#5).

## System Requirements

Before installing Termshark, ensure you have the following prerequisites:

- **tshark**: Version 1.10.2 or higher (from approximately 2013)
- **Go**: Version 1.14 or higher (only if building from source)

Termshark has tshark as a runtime dependency, which must be in your PATH for Termshark to function properly.

Sources: [README.md:71-78]()

## Installation Methods Overview

Termshark can be installed in several ways, depending on your operating system and preferences:

```mermaid
flowchart TD
    User["User"] --> Decision{"Installation Method"}
    
    Decision -->|"Package Managers"| PrePackaged["Pre-packaged Installation"]
    Decision -->|"Go Install"| SourceInstall["Build from Source"]
    
    PrePackaged --> LinuxPackages["Linux Packages"]
    PrePackaged --> BSDPackages["BSD Packages"]
    PrePackaged --> MacPackages["macOS Packages"]
    PrePackaged --> AndroidPackage["Android/Termux"]
    
    LinuxPackages --> ArchPkg["Arch Linux"]
    LinuxPackages --> DebianPkg["Debian/Ubuntu"]
    LinuxPackages --> KaliPkg["Kali Linux"]
    LinuxPackages --> NixOSPkg["NixOS"]
    LinuxPackages --> SnapPkg["Snapcraft"]
    
    BSDPackages --> FreeBSDPkg["FreeBSD"]
    
    MacPackages --> HomebrewPkg["Homebrew"]
    MacPackages --> MacPortsPkg["MacPorts"]
    
    SourceInstall --> GoModules["GO111MODULE=on"]
    SourceInstall --> GoInstall["go install github.com/gcla/termshark/v2/cmd/termshark@v2.4.0"]
    SourceInstall --> PathSetup["Add ~/go/bin to PATH"]
```

Sources: [README.md:24-63](), [docs/Packages.md:1-109]()

## Pre-packaged Installation

Termshark is available through various package managers and distributions. Here are the installation commands for different platforms:

### Linux Distributions

| Distribution | Installation Command |
|--------------|----------------------|
| Arch Linux   | `pacman -S termshark` (official package)<br>`yay -S termshark-git` (AUR, builds from source) |
| Debian (unstable) | `apt update && apt install termshark` |
| Kali Linux   | `apt update && apt install termshark` |
| Ubuntu (≥19.10) | `sudo apt install termshark` |
| Ubuntu (<19.10) | `sudo add-apt-repository --update ppa:nicolais/termshark`<br>`sudo apt install termshark` |
| NixOS        | `nix-channel --add https://nixos.org/channels/nixpkgs-unstable`<br>`nix-channel --update`<br>`nix-env -iA nixpkgs.termshark` |
| Snapcraft    | `snap install termshark` (Note: When installed via Snap, termshark can only work with pcap files, not network interfaces) |

Sources: [docs/Packages.md:5-106]()

### BSD

```
# FreeBSD (package)
pkg install termshark

# FreeBSD (port)
cd /usr/ports/net/termshark/ && make install clean
```

Sources: [docs/Packages.md:21-32]()

### macOS

```
# Using Homebrew
brew update
brew install termshark

# Using MacPorts
sudo port selfupdate
sudo port install termshark
```

Sources: [docs/Packages.md:33-45](), [docs/FAQ.md:48-56]()

### Android (Termux)

```
pkg install root-repo
pkg install termshark

# For clipboard support:
pkg install termux-api
```

Note that termshark does not require a rooted phone to inspect a pcap, but it does depend on tshark which is in Termux's root-repo.

Sources: [docs/Packages.md:76-91](), [docs/FAQ.md:58-81]()

## Building from Source

If a pre-packaged version is not available for your platform, or if you want the latest version, you can build from source:

```
# Clone the repository (optional)
git clone https://github.com/gcla/termshark

# Set Go modules environment variable
export GO111MODULE=on

# Install directly (for Go 1.18+)
go install github.com/gcla/termshark/v2/cmd/termshark@v2.4.0

# For Go versions between 1.14 and 1.17
go get github.com/gcla/termshark/v2/cmd/termshark

# Add to PATH if needed
export PATH=$PATH:~/go/bin/
```

Ensure tshark is installed and available in your PATH.

Sources: [README.md:28-44](), [docs/FAQ.md:139-167]()

## Termshark Dependency Structure

The following diagram illustrates how Termshark interacts with its dependencies:

```mermaid
flowchart TD
    subgraph "Termshark Runtime"
        TermsharkBinary["termshark binary"]
        TsharkCmd["tshark command runner"]
        DumpcapCmd["dumpcap command runner"]
        CapinfosCmd["capinfos command runner"]
    end
    
    subgraph "External Tools"
        Tshark["tshark binary"]
        Dumpcap["dumpcap binary"]
        Capinfos["capinfos binary"]
    end
    
    subgraph "Packet Processing"
        PSMLParser["PSML Parser"]
        PDMLParser["PDML Parser"]
        StreamReassembly["Stream Reassembly"]
        ConversationsAnalysis["Conversations Analysis"]
    end
    
    TermsharkBinary --> TsharkCmd
    TermsharkBinary --> DumpcapCmd
    TermsharkBinary --> CapinfosCmd
    
    TsharkCmd --> Tshark
    DumpcapCmd --> Dumpcap
    CapinfosCmd --> Capinfos
    
    Tshark --> PSMLOutput["PSML Output"]
    Tshark --> PDMLOutput["PDML Output"]
    Tshark --> StreamOutput["Stream Data"]
    Tshark --> ConversationsOutput["Conversations Data"]
    
    PSMLOutput --> PSMLParser
    PDMLOutput --> PDMLParser
    StreamOutput --> StreamReassembly
    ConversationsOutput --> ConversationsAnalysis
```

Sources: [docs/FAQ.md:207-329]()

## Non-Root Packet Capture Setup

On many Linux systems, you'll need to configure permissions to capture packets without root privileges:

### For Ubuntu/Debian-based systems:

```
sudo apt-get install wireshark
sudo dpkg-reconfigure wireshark-common
sudo usermod -a -G wireshark $USER
newgrp wireshark
```

### Alternative method for other Linux distributions:

```
sudo setcap cap_net_raw,cap_net_admin+eip /usr/sbin/dumpcap
```

Sources: [docs/FAQ.md:331-352]()

## Cache and Configuration Files

Termshark stores its configuration and cache files in the following locations:

| Platform | Config File Location | Cache Location |
|----------|----------------------|----------------|
| Linux | `${XDG_CONFIG_HOME}/termshark/` (`~/.config/termshark/`) | `${XDG_CACHE_HOME}/termshark/` (`~/.cache/termshark/`) |
| macOS | `${HOME}/Library/Application Support/termshark/` | `${HOME}/Library/Caches/termshark/` |
| Windows | `%APPDATA%\termshark\` | `%LOCALAPPDATA%\termshark\` |

Sources: [docs/FAQ.md:169-181]()

## Verification

After installation, verify that termshark works by running:

```
termshark -v
```

You should see version information. To test basic functionality, try:

```
# Display help
termshark -h

# Read a sample pcap file (if you have one)
termshark -r test.pcap

# Or capture on an interface (may require appropriate permissions)
termshark -i eth0
```

If termshark is correctly installed but tshark isn't found in your PATH, termshark will show an error message prompting you to install tshark.

Sources: [README.md:46-60](), [docs/UserGuide.md:38-77]()

## Known Installation Issues

### Android Termux

When using termshark with Termux on Android, you can add a termshark widget to your home screen using the `Termux:Widget` app:

```
mkdir ~/.shortcuts
cd ~/.shortcuts
ln -s $(which termshark)
```

### Snap Package Limitations

When installed via Snap, termshark can only work with pcap files and cannot capture from network interfaces due to Snap's confinement restrictions.

### Windows Console Size Issues

On Windows, if the console is too narrow, right-click on the window title after termshark starts, select "Properties", click "Layout", and adjust the "Window Size" settings.

Sources: [docs/FAQ.md:58-81](), [docs/Packages.md:74-75](), [docs/FAQ.md:192-196]()

---

# Page: Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/termshark/termshark.go](cmd/termshark/termshark.go)
- [ui/ui.go](ui/ui.go)
- [utils.go](utils.go)
- [utils_test.go](utils_test.go)

</details>



This page documents the core architectural components of Termshark, how they interact, and their roles in providing terminal-based packet analysis capabilities. These components form the foundation upon which Termshark's functionality is built.

For information about the external tools and libraries Termshark depends on, see [External Dependencies](#2.2). For details on how packet data flows through the system, see [Data Flow](#2.3).

## System Overview

Termshark consists of several core components that work together to create a terminal interface for analyzing network traffic.

```mermaid
graph TD
    subgraph "Core System Components"
        Main["Main Application Controller"]
        Packet["Packet Processing System"]
        UI["Terminal UI System"]
        Config["Configuration System"]
        Utils["Utility Functions"]
    end
    
    Main --> Packet
    Main --> UI
    Main --> Config
    
    Packet --> Utils
    UI --> Utils
    Config --> Utils
    
    subgraph "External Tools"
        TShark["tshark"]
        Dumpcap["dumpcap"]
        Capinfos["capinfos"]
    end
    
    Packet --> TShark
    Packet --> Dumpcap
    Packet --> Capinfos
```

The core components include:

1. **Main Application Controller**: Coordinates application startup, initialization, and the main event loop
2. **Packet Processing System**: Captures and analyzes network packets using external tools
3. **Terminal UI System**: Renders the user interface and handles user input
4. **Configuration System**: Manages user settings, profiles, and preferences
5. **Utility Functions**: Provides common functionality used throughout the application

## Main Application Controller

The main application controller initializes Termshark, processes command-line arguments, coordinates component initialization, and manages the main event loop.

```mermaid
flowchart TD
    subgraph "Main Application Flow"
        main["main()"] --> setupGoroutines["Setup Goroutine Tracking"]
        setupGoroutines --> cmain["cmain()"]
        cmain --> loadConfig["Load Configuration"]
        loadConfig --> parseCLI["Parse Command Line Args"]
        parseCLI --> setupSources["Setup Packet Sources"]
        setupSources --> validateTshark["Validate TShark"]
        validateTshark --> buildUI["Build UI"]
        buildUI --> mainLoop["Main Event Loop"]
    end
```

### Key Functions and Components

#### Main Function
The main entry point [cmd/termshark/termshark.go:55-109]() sets up goroutine wait groups to track all background tasks and ensure they finish before the program exits. It calls `cmain()` which contains the primary application logic.

#### Command Main Function
The `cmain()` function [cmd/termshark/termshark.go:111-1410]() handles:

1. Loading configuration files from the standard location
2. Parsing command-line arguments to determine whether to:
   - Display help or version information
   - Pass through to tshark (when stdout is not a tty)
   - Run in termshark's UI mode
3. Setting up packet sources (files, interfaces, or pipes)
4. Validating the tshark binary and checking version compatibility
5. Building the UI and entering the main event loop

#### Signal Handling
Termshark registers for system signals [cmd/termshark/termshark.go:118-139]() to handle:

- SIGTSTP (Ctrl+Z): Suspends termshark, preserving terminal state
- SIGCONT: Resumes termshark, restoring terminal state

#### Goroutine Management
Termshark carefully tracks all goroutines using wait groups [cmd/termshark/termshark.go:56-68]() to ensure clean shutdown. This prevents resource leaks and ensures all background tasks complete before the program exits.

#### Main Event Loop
The main event loop [cmd/termshark/termshark.go:1020-1264]() handles:

1. UI events (keyboard input)
2. Packet loading events
3. Progress updates
4. Signals (like Ctrl+Z)
5. Configuration changes

Sources: [cmd/termshark/termshark.go:55-109](), [cmd/termshark/termshark.go:111-1410](), [cmd/termshark/termshark.go:1020-1264]()

## Packet Processing System

The packet processing system is responsible for capturing packets from network interfaces or reading from pcap files, and processing them for display in the UI.

```mermaid
flowchart TD
    subgraph "Packet Processing Architecture"
        uiLoader["ui.Loader"] --> pcapLoader["pcap.PacketLoader"]
        pcapLoader --> psmlLoader["PSML Loader"]
        pcapLoader --> pdmlLoader["PDML Loader"]
        pcapLoader --> ifaceLoader["Interface Loader"]
        
        psmlLoader --> tsharkPSML["tshark (PSML format)"]
        pdmlLoader --> tsharkPDML["tshark (PDML format)"]
        ifaceLoader --> dumpcapCapture["dumpcap (capture)"]
        ifaceLoader --> tsharkCapture["tshark (extcap)"]
    end
```

### Key Components

#### Packet Loader
The main packet loader [cmd/termshark/termshark.go:880-888]() is a global variable `ui.Loader` which embeds:

- `pcap.PacketLoader`: Manages loading packets from different sources
- Specialized loaders for different packet formats and sources

#### Capture Sources
Termshark can load packets from multiple sources [cmd/termshark/termshark.go:334-471]():

- **File Sources**: Read from pcap/pcapng files
- **Interface Sources**: Capture from network interfaces
- **Pipe Sources**: Read from standard input or pipes
- **FIFO Sources**: Read from named pipes

#### PSML and PDML Processing
Termshark processes packets in two main formats:

1. **PSML** (Packet Summary Markup Language): Used for the packet list view, provides summary information
2. **PDML** (Packet Details Markup Language): Used for the packet details view, provides complete packet structure

#### Interface Capture
For live capture, Termshark uses [cmd/termshark/termshark.go:791-801]():

1. `dumpcap` (preferred) for standard interfaces or `tshark` for extcap interfaces
2. Writes captured packets to a temporary file
3. Processes the file with tshark for PSML/PDML conversion

#### Packet Caching
Termshark implements a caching system to efficiently handle large capture files:

- Loads packets in configurable bundles (default 1000 packets)
- Maintains a cache of recently accessed packets
- Uses separate processes for PSML and PDML conversion

Sources: [cmd/termshark/termshark.go:334-471](), [cmd/termshark/termshark.go:880-888](), [ui/ui.go:244]()

## Terminal UI System

The Terminal UI system provides the user interface for displaying packet information and handling user interactions.

```mermaid
flowchart TD
    subgraph "UI Component Hierarchy"
        appView["appView"] --> mainView["mainView"]
        appView --> mbView["Minibuffer View"]
        
        mainView --> packetListView["Packet List View"]
        mainView --> packetStructView["Packet Structure View"]
        mainView --> packetHexView["Packet Hex View"]
        mainView --> filterWidget["Filter Widget"]
        
        packetListView --> psmlTable["PSML Table"]
        packetStructView --> pdmlTree["PDML Tree"]
        packetHexView --> hexDumper["Hex Dumper"]
        filterWidget --> filterCompleter["Filter Completer"]
    end
```

### Key Components

#### UI Views
Termshark has several key view components [ui/ui.go:95-105]():

- **App View**: The top-level container for all UI elements
- **Main View**: Contains the packet analysis views
- **Packet List View**: Displays a table of packet summaries from PSML
- **Packet Structure View**: Displays the detailed packet structure from PDML
- **Packet Hex View**: Displays the raw packet bytes
- **Filter Bar**: For entering display filters
- **Minibuffer**: Command input interface (similar to Emacs)

#### UI Building
The `ui.Build()` function creates the UI hierarchy:

1. Creates a new gowid app
2. Initializes all UI widgets
3. Sets up event handlers and key bindings
4. Returns the app instance ready for running

#### Packet Views
The three main packet views work together:

1. **Packet List**: When a packet is selected, it triggers loading of:
2. **Packet Structure**: Shows the packet's protocol hierarchy and fields
3. **Packet Hex**: Shows the raw bytes corresponding to the selected field

#### User Interaction
The UI handles user interaction through:

1. Key bindings for navigation and actions
2. Filter widget for filtering packets
3. Minibuffer for command entry
4. Mouse support for selection

#### Progress Indication
Termshark provides progress feedback during packet loading:

- Progress bar for deterministic operations
- Spinner for indeterminate operations
- Status messages in the UI

Sources: [ui/ui.go:83-255](), [ui/ui.go:867-875](), [ui/ui.go:489-632]()

## Configuration System

The configuration system manages user settings, profiles, and preferences.

```mermaid
flowchart TD
    subgraph "Configuration System Architecture"
        configDirs["configdir.New()"] --> globalDir["Global Config Directory"]
        configDirs --> cacheDir["Cache Directory"]
        
        globalDir --> tomlFile["termshark.toml"]
        globalDir --> profilesDir["Profiles Directory"]
        
        profilesDir --> defaultProfile["Default Profile"]
        profilesDir --> userProfiles["User Profiles"]
        
        tomlFile --> readConfig["profiles.ReadDefaultConfig()"]
        readConfig --> confAccess["Configuration Access Functions"]
        
        confAccess --> confString["ConfString()"]
        confAccess --> confBool["ConfBool()"]
        confAccess --> confInt["ConfInt()"]
        confAccess --> setConf["SetConf()"]
    end
```

### Key Components

#### Configuration Directories
Termshark uses standard configuration directories [cmd/termshark/termshark.go:141-153]():

- Global configuration directory (`~/.config/termshark` on Linux)
- Cache directory (`~/.cache/termshark` on Linux)
- Profiles directory for user profiles

#### Configuration File
The main configuration file is `termshark.toml` which stores:

- UI preferences (dark mode, colors, etc.)
- External tool paths
- Recently used files and filters
- Column formats
- Key mappings

#### Profile System
Termshark supports profiles for different configurations [cmd/termshark/termshark.go:155-158]():

- Default profile
- User-created profiles
- Option to use Wireshark profiles

#### Configuration Access
The `profiles` package provides functions to access configuration:

- `ConfString`, `ConfBool`, `ConfInt`: Get configuration values
- `SetConf`: Set configuration values
- `DeleteConf`: Delete configuration values

#### Cache Management
Termshark manages a cache of:

- Temporary pcap files
- PSML/PDML results
- Field information
- Auto-complete data

Sources: [cmd/termshark/termshark.go:141-153](), [cmd/termshark/termshark.go:155-158](), [utils.go:253-295]()

## Utility Functions

Termshark includes various utility functions that provide common functionality used throughout the application.

```mermaid
flowchart TD
    subgraph "Utility Functions"
        errorHandling["Error Handling"] --> errorTypes["Custom Error Types"]
        errorHandling --> kvErrors["Key-Value Errors"]
        
        fileOps["File Operations"] --> cacheFile["CacheFile()"]
        fileOps --> pcapDir["PcapDir()"]
        fileOps --> confFile["ConfFile()"]
        
        commandExec["Command Execution"] --> runForExitCode["RunForExitCode()"]
        commandExec --> runForStderr["RunForStderr()"]
        
        tsharkTools["TShark Tools"] --> tsharkPath["TSharkPath()"]
        tsharkTools --> tsharkVersion["TSharkVersion()"]
        tsharkTools --> tsharkSupportsColor["TSharkSupportsColor()"]
    end
```

### Key Components

#### Error Handling
Termshark defines several error types for structured error handling [utils.go:55-101]():

- `BadStateError`: For internal state errors
- `BadCommandError`: For command execution errors
- `ConfigError`: For configuration errors
- `InternalError`: For internal logic errors

Key-value errors allow attaching additional context to errors.

#### File Operations
Helper functions for file operations [utils.go:253-295]():

- `CacheFile()`: Get the path to a cache file
- `PcapDir()`: Get the pcap cache directory
- `ConfFile()`: Get the path to a configuration file

#### Command Execution
Functions for executing external commands [utils.go:226-251]():

- `RunForExitCode()`: Run a command and get the exit code
- `RunForStderr()`: Run a command and capture stderr output

#### TShark Integration
Functions for working with TShark [utils.go:143-224]():

- `TSharkPath()`: Get the path to the tshark binary
- `TSharkVersion()`: Get the version of tshark
- `TSharkSupportsColor()`: Check if tshark supports color output

#### String Utilities
String manipulation functions [utils.go:134-139](), [utils.go:502-520]():

- `ReverseStringSlice()`: Reverse a string slice
- `StringInSlice()`: Check if a string is in a slice
- `StringIsArgPrefixOf()`: Check if a string is a prefix of any element in a slice

Sources: [utils.go:55-101](), [utils.go:143-224](), [utils.go:226-251](), [utils.go:253-295]()

## Component Interactions

The core components interact to provide Termshark's functionality. This diagram shows the main interactions during startup and operation:

```mermaid
sequenceDiagram
    participant Main as "Main Controller"
    participant Config as "Configuration System"
    participant Packet as "Packet Processing"
    participant UI as "Terminal UI"
    participant Tools as "External Tools"
    
    Main->>Config: Load configuration
    Main->>Tools: Validate tshark
    Main->>Packet: Initialize packet loaders
    Main->>UI: Build UI components
    
    Note over Main,UI: Main Event Loop
    
    loop Event Loop
        UI->>Main: User input (filter, selection)
        Main->>Packet: Request packets
        Packet->>Tools: Execute tshark/dumpcap
        Packet->>UI: Update with packet data
        UI->>UI: Render packet views
    end
```

### Startup Sequence

1. The main controller loads configuration from the standard location
2. It validates the tshark binary and version compatibility
3. Based on command-line arguments, it sets up packet sources
4. It initializes the packet processing system
5. It builds the UI components
6. It enters the main event loop

### Packet Loading Sequence

1. The user selects a packet source or applies a filter
2. The main controller requests packets from the packet processing system
3. The packet processing system uses external tools to load packets
4. The packet processing system returns packet data to the main controller
5. The main controller updates the UI with the packet data
6. The UI renders the packet views

### UI Interaction Sequence

1. The user interacts with the UI (selects a packet, applies a filter, etc.)
2. The UI signals the main controller
3. The main controller processes the interaction
4. If needed, the main controller requests new packet data
5. The main controller updates the UI with the results
6. The UI renders the updated views

Sources: [cmd/termshark/termshark.go:110-1410](), [cmd/termshark/termshark.go:1020-1264]()

## Summary

Termshark's core components work together to provide a terminal-based packet analysis interface:

| Component | Primary Responsibility | Key Elements |
|-----------|------------------------|--------------|
| Main Application Controller | Coordinate application flow | `main()`, `cmain()`, main event loop |
| Packet Processing System | Capture and analyze packets | `ui.Loader`, packet loaders, tshark integration |
| Terminal UI System | Display packet information | UI views, user interaction handling |
| Configuration System | Manage settings and profiles | Configuration files, profiles, preferences |
| Utility Functions | Provide common functionality | Error handling, file operations, command execution |

These core components form the foundation of Termshark, enabling it to provide a powerful terminal-based packet analysis experience that combines the capabilities of tshark with an intuitive user interface.

Sources: [cmd/termshark/termshark.go](), [ui/ui.go](), [utils.go]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [ui/dialog.go](ui/dialog.go)
- [ui/messages.go](ui/messages.go)
- [utils.go](utils.go)
- [utils_test.go](utils_test.go)

</details>



This page documents the external tools and libraries that termshark depends on to function. Understanding these dependencies is essential for successful installation, troubleshooting, and development of termshark. For information about the internal architecture of termshark, see [Core Components](#2.1).

## 1. Wireshark Tool Dependencies

Termshark relies heavily on command-line tools from the Wireshark project to perform its packet analysis functions. These tools must be installed separately and available in the system PATH.

### 1.1 tshark

tshark is the command-line version of Wireshark and serves as the primary analytical engine behind termshark.

| Function | Description |
|----------|-------------|
| Packet parsing | Reads and decodes packets from pcap files |
| Display filtering | Applies Wireshark display filters |
| Protocol dissection | Identifies and analyzes network protocols |
| PSML/PDML generation | Creates packet summary and detail markup |
| Stream reassembly | Reconstructs TCP/UDP conversations |

**Version requirements**: termshark requires tshark version 1.10.2 or higher (approximately 2013).

The code includes functions to check for tshark's presence and verify its version:

Sources: [utils.go:143-168](), [utils.go:181-224]()

### 1.2 dumpcap

dumpcap is the packet capture engine used by Wireshark and tshark.

| Function | Description |
|----------|-------------|
| Live packet capture | Captures packets from network interfaces |
| Interface listing | Enumerates available capture interfaces |
| Packet writing | Writes captured packets to files |

termshark uses dumpcap primarily when capturing packets from live interfaces, as dumpcap is more efficient and less likely to drop packets than tshark.

Sources: [utils.go:301-304](), [utils.go:309-345]()

### 1.3 capinfos

capinfos provides information about capture files.

| Function | Description |
|----------|-------------|
| File analysis | Extracts metadata from pcap files |
| Statistics | Reports capture duration, packet counts, etc. |

termshark uses capinfos to gather information about capture files for display in the UI.

Sources: [utils.go:305-308]()

## 2. Dependency Detection and Configuration

Termshark includes several functions for locating and validating its external dependencies.

```mermaid
flowchart TD
    Start["Application Start"] --> CheckTshark["Check for tshark"]
    CheckTshark -- "Not Found" --> ShowError["Display error with installation instructions"]
    CheckTshark -- "Found" --> GetVersion["Get tshark version"]
    GetVersion -- "Version < 1.10.2" --> VersionError["Display version error"]
    GetVersion -- "Version ≥ 1.10.2" --> CheckDumpcap["Check for dumpcap"]
    CheckDumpcap --> CheckCapinfos["Check for capinfos"]
    CheckCapinfos --> Ready["Ready to run"]
```

### 2.1 Dependency Location

Termshark uses the following approaches to locate dependencies:

1. Check for configuration in `main.tshark`, `main.dumpcap`, etc.
2. If configured, validate the path
3. If not configured, search PATH for the binaries
4. Provide helpful error messages if dependencies are missing

Source: [utils.go:116-132](), [utils.go:181-224]()

### 2.2 Configuration Files

Termshark stores configuration in standard directories using the shibukawa/configdir library:

```
~/.config/termshark/     # Linux/macOS config
%APPDATA%\termshark\     # Windows config
~/.cache/termshark/      # Cache directory
```

The configuration can specify custom paths to the required binaries.

Sources: [utils.go:253-257](), [utils.go:259-267]()

## 3. Go Library Dependencies

Termshark is written in Go and relies on numerous libraries for functionality. The primary dependencies are:

### 3.1 UI Libraries

```mermaid
graph TD
    subgraph "UI Components"
        Termshark["termshark"] --> Gowid["github.com/gcla/gowid"]
        Gowid --> Tcell["github.com/gdamore/tcell/v2"]
        Tcell --> TermInfo["terminfo"]
    end
    
    subgraph "Terminal Interaction"
        Termshark --> IsAtty["github.com/mattn/go-isatty"]
        Termshark --> Term["github.com/gcla/term"]
    end
```

- **gowid**: Terminal UI widget library created by the same author as termshark
- **tcell**: Low-level terminal handling library
- **go-isatty**: Detects if stdin/stdout are connected to a terminal

Sources: [go.mod:12-16](), [go.mod:21]()

### 3.2 Configuration and Command Line

```mermaid
graph TD
    subgraph "Configuration Management"
        Termshark["termshark"] --> Viper["github.com/spf13/viper"]
        Termshark --> ConfigDir["github.com/shibukawa/configdir"]
        Viper --> TOML["TOML parsing"]
    end
    
    subgraph "Command Line"
        Termshark --> GoFlags["github.com/jessevdk/go-flags"]
        Termshark --> ShellQuote["github.com/kballard/go-shellquote"]
    end
```

- **viper**: Configuration management
- **configdir**: Cross-platform configuration directory handling
- **go-flags**: Command-line argument parsing
- **go-shellquote**: Shell command parsing and escaping

Sources: [go.mod:19-20](), [go.mod:27-29]()

### 3.3 Data Processing

- **antchfx/xmlquery**: XML processing (for tshark PDML output)
- **blang/semver**: Semantic versioning (for tshark version checking)
- **hashicorp/golang-lru**: LRU cache implementation
- **mitchellh/go-homedir**: Cross-platform home directory detection

Sources: [go.mod:7-9](), [go.mod:18-22]()

### 3.4 File Transfer

- **psanford/wormhole-william**: Implementation of Magic Wormhole protocol for secure file transfer

Sources: [go.mod:25]()

## 4. Interaction with External Tools

Termshark communicates with external tools by spawning processes and parsing their output.

```mermaid
sequenceDiagram
    participant Termshark
    participant tshark
    participant dumpcap
    participant capinfos
    
    Note over Termshark: User loads pcap file
    Termshark->>tshark: -r file.pcap -T psml
    tshark-->>Termshark: PSML output (packet list)
    Termshark->>tshark: -r file.pcap -T pdml -Y "frame.number==X"
    tshark-->>Termshark: PDML output (packet details)
    
    Note over Termshark: User starts live capture
    Termshark->>dumpcap: -i eth0 -w temp.pcap
    dumpcap-->>Termshark: (writes to temp.pcap)
    Termshark->>tshark: -r temp.pcap -T psml
    tshark-->>Termshark: PSML output (packet list)
    
    Note over Termshark: User requests file info
    Termshark->>capinfos: file.pcap
    capinfos-->>Termshark: Capture file statistics
```

### 4.1 Process Execution

Termshark uses Go's `os/exec` package to run external commands. It includes utility functions for:

- Running commands and checking exit codes
- Capturing standard output and error
- Setting environment variables
- Checking if a command is available in PATH

Sources: [utils.go:226-251]()

### 4.2 Output Parsing

Termshark parses the output of external tools in several formats:

- PSML (Packet Summary Markup Language) for the packet list view
- PDML (Packet Details Markup Language) for the packet details view
- Plain text for various metadata and statistics

The parser handles XML entities, hex codes, and control characters in the output.

Sources: [utils.go:143-158]()

## 5. Version Compatibility

Termshark checks the version of tshark to ensure compatibility:

```go
func TSharkVersionFromOutput(output string) (semver.Version, error) {
    var ver = regexp.MustCompile(`^TShark .*?(\d+\.\d+\.\d+)`)
    res := ver.FindStringSubmatch(output)

    if len(res) > 0 {
        if v, err := semver.Make(res[1]); err == nil {
            return v, nil
        } else {
            return semver.Version{}, err
        }
    }

    return semver.Version{}, errors.WithStack(TSharkVersionUnknown)
}
```

This function extracts the semantic version from tshark's output using regular expressions and the blang/semver library.

Sources: [utils.go:143-158](), [utils.go:160-168]()

## 6. Summary

Termshark's dependencies can be summarized as:

| Type | Dependency | Required Version | Purpose |
|------|------------|------------------|---------|
| Runtime | tshark | ≥ 1.10.2 | Packet analysis |
| Runtime | dumpcap | (Same as tshark) | Packet capture |
| Runtime | capinfos | (Same as tshark) | Capture file info |
| Build | Go | ≥ 1.13 | Compilation |
| Library | gowid | 1.4.1+ | Terminal UI widgets |
| Library | tcell | 2.5.0+ | Terminal handling |
| Library | viper | 1.12.0+ | Configuration |
| Library | go-flags | 1.4.0+ | Command line parsing |

Understanding these dependencies is crucial for troubleshooting installation issues and developing termshark further.

Sources: [go.mod:3-36](), [README.md:73-78]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/termshark/termshark.go](cmd/termshark/termshark.go)
- [pkg/summary/summary.go](pkg/summary/summary.go)
- [ui/prochandlers.go](ui/prochandlers.go)
- [ui/streamui.go](ui/streamui.go)
- [ui/ui.go](ui/ui.go)

</details>



This document describes how packet data flows through the Termshark system, from capture sources through processing steps to final display in the terminal UI. It covers the data transformation pipeline, the role of external tools like tshark and dumpcap, and the relationships between different components in the system.

## High-Level Data Flow Overview

Termshark processes network packet data through a multi-stage pipeline. The system can ingest packets from various sources, process them through external tools, transform them into suitable formats, and finally display them in the terminal UI.

### Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Input Sources"
        PCAPFile["PCAP File"]
        Interface["Network Interface"]
        StdIn["Standard Input"]
        FIFO["Named Pipe (FIFO)"]
    end

    subgraph "External Tools"
        Dumpcap["dumpcap"]
        TShark["tshark"]
        Capinfos["capinfos"]
    end

    subgraph "Data Processing"
        PktLoader["pcap.PacketLoader"]
        PsmlLoader["pcap.PsmlLoader"]
        PdmlLoader["pcap.PdmlLoader"]
        StreamsLoader["streams.Loader"]
        ConvsLoader["convs.Loader"]
    end

    subgraph "Data Formats"
        PSML["PSML Data (Packet Summary)"]
        PDML["PDML Data (Packet Details)"]
        RawBytes["Raw Packet Bytes"]
        StreamData["Reassembled Stream Data"]
        ConvsData["Conversations Data"]
    end

    subgraph "UI Components"
        PacketList["Packet List View"]
        PacketDetails["Packet Details View"]
        PacketHex["Packet Hex View"]
        StreamView["Stream View"]
        ConvsView["Conversations View"]
    end

    %% Input flow
    PCAPFile --> PktLoader
    Interface --> Dumpcap
    Dumpcap --> TempFile["Temporary PCAP"]
    TempFile --> PktLoader
    StdIn --> PktLoader
    FIFO --> PktLoader

    %% Processing flow
    PktLoader --> PsmlLoader
    PktLoader --> PdmlLoader
    PktLoader --> StreamsLoader
    PktLoader --> ConvsLoader

    %% External tool usage
    PsmlLoader --> TShark
    PdmlLoader --> TShark
    StreamsLoader --> TShark
    ConvsLoader --> TShark
    PktLoader --> Capinfos

    %% Data transformation
    TShark --> PSML
    TShark --> PDML
    TShark --> RawBytes
    TShark --> StreamData
    TShark --> ConvsData

    %% UI display
    PSML --> PacketList
    PDML --> PacketDetails
    RawBytes --> PacketHex
    StreamData --> StreamView
    ConvsData --> ConvsView
```

Sources: [cmd/termshark/termshark.go:338-445](), [ui/ui.go:884-890]()

## Input Sources and Source Handling

Termshark can accept packets from multiple sources:

1. **PCAP Files**: Pre-captured packet files
2. **Live Network Interfaces**: Direct capture from network interfaces
3. **Standard Input**: Piped data from other commands
4. **Named Pipes (FIFOs)**: Specially formatted pipes

The source handling is implemented with a common interface (`pcap.IPacketSource`) with different implementations for each source type:

```mermaid
classDiagram
    class IPacketSource {
        <<interface>>
        +Name() string
        +IsFile() bool
        +IsFifo() bool
        +IsInterface() bool
    }
    
    class FileSource {
        +Filename string
    }
    
    class InterfaceSource {
        +Iface string
    }
    
    class PipeSource {
        +Descriptor string
        +Fd int
    }
    
    class FifoSource {
        +Filename string
    }
    
    IPacketSource <|.. FileSource
    IPacketSource <|.. InterfaceSource
    IPacketSource <|.. PipeSource
    IPacketSource <|.. FifoSource
```

Sources: [cmd/termshark/termshark.go:395-403]()

## Core Processing Pipeline

### Main Packet Loading Process

1. The user initiates packet loading through the command line or UI
2. Termshark creates appropriate `IPacketSource` objects
3. The `PacketLoader` orchestrates loading from the source
4. External tools process the packets into various formats
5. UI components are updated with the processed data

```mermaid
sequenceDiagram
    participant User
    participant Main as "Main Program"
    participant Loader as "pcap.PacketLoader"
    participant External as "tshark/dumpcap"
    participant UI as "UI Components"
    
    User->>Main: Load packets (CLI/UI)
    Main->>Loader: RequestLoadPcap/RequestLoadInterfaces
    
    alt PCAP File
        Loader->>External: Run tshark on file
    else Live Interface
        Loader->>External: Run dumpcap
        External->>External: Write to temp file
        External->>Loader: Temp file location
        Loader->>External: Run tshark on temp file
    end
    
    External-->>Loader: PSML data
    Loader->>UI: Update packet list
    
    User->>UI: Select packet
    UI->>Loader: Request PDML for packet
    Loader->>External: Run tshark for PDML
    External-->>Loader: PDML and raw bytes
    Loader->>UI: Update packet details/hex views
```

Sources: [cmd/termshark/termshark.go:880-890](), [ui/ui.go:884-890]()

### Data Format Transformation

Termshark uses external tools to transform packet data into different formats:

| Format | Purpose | Command | UI Component |
|--------|---------|---------|-------------|
| PSML | Packet summary list | `tshark -T psml` | Packet List View |
| PDML | Packet detailed structure | `tshark -T pdml` | Packet Details View |
| Raw Bytes | Hexadecimal display | Extracted from PDML | Packet Hex View |
| Stream Data | Reassembled TCP/UDP streams | `tshark -z follow` | Stream View |
| Conversation Data | Protocol conversations | `tshark -z conv` | Conversations View |

Sources: [ui/ui.go:884-890](), [ui/streamui.go:144-160]()

## Key Component Interactions

The core components responsible for data processing in Termshark include:

```mermaid
classDiagram
    class PacketLoader {
        +ParentLoader IParentLoader
        +PsmlLoader *PsmlLoader
        +PdmlLoader *PdmlLoader
        +LoadingAnything() bool
        +CloseMain()
    }
    
    class PsmlLoader {
        +IsLoading() bool
        +Lock()/Unlock()
        +PsmlData() [][]string
    }
    
    class PdmlLoader {
        +IsLoading() bool
        +Lock()/Unlock()
        +LoadIsVisible() bool
    }
    
    class StreamLoader {
        +StartLoad()
        +StopLoad()
        +SuppressErrors bool
    }
    
    class IOnStreamChunk {
        <<interface>>
        +OnStreamChunk(chunk IChunk)
    }
    
    class streamParseHandler {
        +BeforeBegin()
        +AfterEnd()
        +OnStreamChunk()
    }
    
    PacketLoader --> PsmlLoader: uses
    PacketLoader --> PdmlLoader: uses
    StreamLoader --> IOnStreamChunk: notifies
    IOnStreamChunk <|.. streamParseHandler: implements
```

Sources: [ui/ui.go:884-890](), [ui/streamui.go:166-333]()

## Data Flow for Different Views

### Packet List View Data Flow

1. `pcap.PacketLoader` initiates loading through `PsmlLoader`
2. `PsmlLoader` runs tshark to generate PSML data
3. PSML data is parsed and stored in memory
4. UI is updated with packet summary data
5. As more packets are processed, the list is dynamically updated

Sources: [ui/ui.go:884-890](), [ui/prochandlers.go:70-102]()

### Packet Details/Hex View Data Flow

1. User selects a packet in the list view
2. `PdmlLoader` is triggered to load PDML for the selected packet
3. A tshark process generates detailed XML representation of the packet
4. The PDML is parsed into a tree structure for the details view
5. Raw bytes are extracted for the hex view
6. Both views are updated simultaneously

Sources: [ui/ui.go:884-890](), [ui/prochandlers.go:321-376]()

### Stream Reassembly Data Flow

```mermaid
flowchart TD
    subgraph "Selection"
        UserSelect["User Selects Packet"]
        FindStream["Identify Stream Index"]
    end
    
    subgraph "Processing"
        StartLoad["StreamLoader.StartLoad()"]
        TsharkFollow["tshark with follow stream"]
        ParseChunks["Parse Stream Chunks"]
    end
    
    subgraph "Display"
        UpdateUI["Update Stream UI"]
        ShowReassembled["Display Reassembled Data"]
    end
    
    UserSelect --> FindStream
    FindStream --> StartLoad
    StartLoad --> TsharkFollow
    TsharkFollow --> ParseChunks
    ParseChunks --> UpdateUI
    UpdateUI --> ShowReassembled
    
    OnStreamChunk["OnStreamChunk() Callback"] -- "For each chunk" --> ParseChunks
```

Sources: [ui/streamui.go:80-162](), [ui/streamui.go:166-333]()

## Asynchronous Data Processing

Termshark processes data asynchronously to keep the UI responsive:

1. Loading operations run in separate goroutines
2. Progress updates are sent to the UI periodically
3. Callbacks notify UI components when data is available
4. Timer-based mechanisms update the UI at reasonable intervals

```mermaid
sequenceDiagram
    participant UI as "UI Thread"
    participant Loader as "Loader Goroutines"
    participant External as "External Processes"
    
    UI->>Loader: Start loading
    activate Loader
    Loader->>External: Run tshark/dumpcap
    activate External
    
    loop While loading
        External-->>Loader: Data chunks
        Loader-->>UI: Periodic updates
        UI->>UI: Redraw UI
    end
    
    External-->>Loader: Complete
    deactivate External
    Loader-->>UI: Final update
    deactivate Loader
    UI->>UI: Redraw UI
```

Sources: [cmd/termshark/termshark.go:995-1020](), [ui/prochandlers.go:90-101](), [ui/prochandlers.go:336-347]()

## Communication Between Components

Communication between Termshark components uses various mechanisms:

1. **Goroutines**: For parallel processing
2. **Channels**: For synchronization and data passing
3. **Callback Interfaces**: For event notification
4. **Mutex Locks**: For thread-safe access to shared data

Important channels include:
- `StartUIChan`: Signals when the UI should start
- `QuitRequestedChan`: Signals when the application should quit
- `CacheRequestsChan`: Manages packet cache requests

Sources: [ui/ui.go:258-269](), [cmd/termshark/termshark.go:118-139](), [pkg/summary/summary.go:30-41]()

## Error Handling in Data Flow

Termshark implements robust error handling throughout the data flow:

1. Errors from external tools are captured and logged
2. UI components display appropriate error messages
3. Loading operations can be cancelled gracefully
4. Resources are properly cleaned up on error

Error handlers are implemented through interfaces like `pcap.IOnError` and are attached to the loading processes.

Sources: [ui/prochandlers.go:134-156](), [ui/streamui.go:334-354]()

## Data Flow Control and Termination

When a user quits Termshark or loads a new packet source:

1. `stopLoaders()` is called to stop all loading processes
2. Signal handlers ensure clean termination
3. Temporary resources are cleaned up
4. Captured packets are saved if needed

Sources: [cmd/termshark/termshark.go:1003-1008](), [cmd/termshark/termshark.go:714-760]()

## Summary

The data flow in Termshark follows these key principles:

1. **External Tool Integration**: Leverages tshark and dumpcap for packet processing
2. **Asynchronous Processing**: Keeps UI responsive during loading
3. **Multi-format Transformation**: Converts packets to different formats for display
4. **Component Separation**: Cleanly separates capture, processing, and display
5. **Graceful Error Handling**: Manages failures at all stages of processing

This architecture enables Termshark to provide a responsive and feature-rich terminal interface for packet analysis comparable to the graphical Wireshark application.

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/termshark/termshark.go](cmd/termshark/termshark.go)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/Packages.md](docs/Packages.md)
- [docs/UserGuide.md](docs/UserGuide.md)
- [ui/palette.go](ui/palette.go)
- [ui/ui.go](ui/ui.go)
- [widgets/minibuffer/minibuffer.go](widgets/minibuffer/minibuffer.go)

</details>



This document describes the terminal user interface (TUI) of Termshark, including its layout, components, interaction patterns, and theming capabilities. The UI is designed to provide a Wireshark-like experience in a terminal environment. For information on specific packet analysis capabilities, see [Packet Analysis](#4).

## Overview of the UI Architecture

Termshark's user interface is built using the [gowid](https://github.com/gcla/gowid) library, a terminal UI toolkit for Go. The UI is organized into several main components that work together to provide a comprehensive packet analysis experience.

**UI Layout Diagram**

```mermaid
flowchart TD
    subgraph "Main Application View"
        FilterBar["Filter Bar"]
        MainViews["Main Views"]
        Minibuffer["Minibuffer/Command Line"]
        
        subgraph "MainViews"
            PacketList["Packet List View"]
            PacketStructure["Packet Structure View"]
            PacketHex["Packet Hex View"]
        end
    end
    
    FilterBar --> MainViews
    MainViews --> Minibuffer
    
    User["User"] -- "Input Events" --> MainApplication
    MainApplication -- "Renders" --> "Main Application View"
    
    subgraph "Alternative Views"
        StreamView["Stream Reassembly View"]
        ConversationsView["Conversations View"]
    end
    
    MainApplication -- "Switches to" --> "Alternative Views"
    
    subgraph "Dialog System"
        Menus["Menus"]
        Dialogs["Dialogs"]
        Progress["Progress Indicators"]
    end
    
    MainApplication -- "Opens" --> "Dialog System"
```

Sources: [ui/ui.go:93-113](ui/ui.go:93-113), [cmd/termshark/termshark.go:111-117](cmd/termshark/termshark.go:111-117)

## UI Component Hierarchy

The UI consists of a hierarchical structure of widgets that are composed together to create the complete interface.

**Component Hierarchy Diagram**

```mermaid
graph TD
    appView["appView"] --> mainview["mainview"]
    appView --> mbView["mbView (Minibuffer)"]
    
    mainview --> mainviewRows["mainviewRows (Resizable Pile)"]
    mainviewRows --> filterWithHolder["filterHolder"]
    mainviewRows --> packetListViewHolder["packetListViewHolder"]
    mainviewRows --> packetStructureViewHolder["packetStructureViewHolder"]
    mainviewRows --> packetHexViewHolder["packetHexViewHolder"]
    
    filterWithHolder --> FilterWidget["FilterWidget"]
    filterWithHolder --> SearchWidget["SearchWidget"]
    
    packetListViewHolder --> packetListTable["packetListTable"]
    packetStructureViewHolder --> curPacketStructWidget["curPacketStructWidget"]
    packetHexViewHolder --> hexdumper["hexdumper (from cache)"]
    
    mbView --> MinibufferWidget["MinibufferWidget"]
    
    mainview -- "can switch to" --> altview1["altview1 (Alternative Layout 1)"]
    mainview -- "can switch to" --> altview2["altview2 (Alternative Layout 2)"]
    
    altview1 --> altview1OuterRows["altview1OuterRows"]
    altview2 --> altview2OuterRows["altview2OuterRows"]
```

Sources: [ui/ui.go:93-113](ui/ui.go:93-113), [ui/ui.go:150-156](ui/ui.go:150-156)

## Main UI Components

### 1. Filter Bar

The filter bar allows users to enter and apply Wireshark-compatible display filters. It provides real-time validation of filter expressions and autocompletion suggestions as you type.

Key features:
- Real-time syntax validation (colors change to indicate validity)
- Dropdown completions for filter expressions
- Apply/clear buttons

Sources: [ui/ui.go:197-213](ui/ui.go:197-213), [widgets/filter/filter.go](widgets/filter/filter.go)

### 2. Packet List View

The top-most view in the default layout, showing a list of packets with columns similar to Wireshark's default columns. The data is generated by running `tshark` with the `-T psml` option.

Key features:
- Sortable columns (when viewing files)
- Vim-style navigation
- Packet selection
- Packet marking

Sources: [ui/ui.go:191-196](ui/ui.go:191-196), [docs/UserGuide.md:222-232](docs/UserGuide.md:222-232)

### 3. Packet Structure View

The middle view in the default layout, showing the detailed structure of the selected packet. It allows for expanding and collapsing different layers of the packet structure.

Key features:
- Expandable/collapsible structure nodes
- Contextual menu for filtering and column creation
- Synchronized with hex view (selection in one highlights in the other)

Sources: [ui/ui.go:702-890](ui/ui.go:702-890), [docs/UserGuide.md:236-242](docs/UserGuide.md:236-242)

### 4. Packet Hex View

The bottom view in the default layout, showing a hexdump-like representation of the packet bytes. 

Key features:
- Linked with structure view (navigating hex updates structure view)
- Copy mode for extracting packet data
- Highlighting based on structure selection

Sources: [ui/ui.go:244-247](ui/ui.go:244-247), [widgets/hexdumper2/hexdumper2.go](widgets/hexdumper2/hexdumper2.go)

### 5. Minibuffer/Command Line

A vim-like command-line interface at the bottom of the screen, activated with the `:` key. It provides access to various commands and features.

Key features:
- Command autocompletion
- History
- Tab completion of arguments
- Error display

```mermaid
flowchart TD
    MiniBuffer["Minibuffer Widget"] --> DialogWidget["Dialog Widget"]
    MiniBuffer --> EditWidget["Edit Widget (Input)"]
    MiniBuffer --> CompletionsHolder["Completions Holder"]
    MiniBuffer --> ActionRegistry["Action Registry"]
    
    CompletionsHolder --> SelectionsList["Selections List Widget"]
    
    EditWidget -- "Text changes" --> UpdateCompletions["Update Completions"]
    UpdateCompletions --> CompletionsHolder
    
    UserInput["User Input"] --> KeysHandler["Keys Handler"]
    KeysHandler -- "Tab/Enter" --> HandleSelection["Handle Selection"]
    KeysHandler -- "Printable chars" --> EditWidget
    KeysHandler -- "Navigation" --> SelectionsList
    
    HandleSelection -- "Command execution" --> ActionExecution["Execute Command"]
    ActionExecution -- "Success" --> CloseMiniBuffer["Close Minibuffer"]
```

Sources: [widgets/minibuffer/minibuffer.go:32-453](widgets/minibuffer/minibuffer.go:32-453), [docs/UserGuide.md:386-418](docs/UserGuide.md:386-418)

## UI Interaction and Navigation

### Focus Management

Termshark implements a system for managing focus between different components. Users can navigate between the main views using keyboard shortcuts.

Key interactions:
- `Tab` or `Ctrl-W Ctrl-W`: Move between packet views
- `\`: Maximize current view
- `|`: Move hex view to right-hand side (alternative layout)
- `<`,`>`,`+`,`-`: Adjust relative size of views
- `Ctrl-W =`: Reset to original layout

Sources: [docs/UserGuide.md:209-219](docs/UserGuide.md:209-219)

### Vim-Style Navigation

Termshark incorporates Vim-like navigation patterns throughout the interface.

| Key Binding | Function |
|-------------|----------|
| `h`,`j`,`k`,`l` | Basic movement (left, down, up, right) |
| `gg` | Go to top of list |
| `G` | Go to bottom of list |
| `5gg` | Go to 5th packet |
| `ma`-`mz` | Mark current packet (local) |
| `mA`-`mZ` | Mark current packet (global) |
| `'a`-`'z` | Jump to marked packet |
| `''` | Jump back to previous position |
| `ZZ` | Quit without confirmation |

Sources: [docs/UserGuide.md:419-437](docs/UserGuide.md:419-437)

### Copy Mode

Both the structure and hex views support "copy mode" for copying ranges of packet data.

Usage:
1. Move focus to desired packet section
2. Press `c` to enter copy mode (highlighted in yellow)
3. Use arrow keys to adjust selection
4. Press `Ctrl-C` to copy in selected format

Sources: [docs/UserGuide.md:284-306](docs/UserGuide.md:284-306)

## Alternative Views

In addition to the main UI, Termshark provides specialized views for specific analysis tasks.

### Stream Reassembly View

Shows reassembled TCP and UDP streams, similar to Wireshark's "Follow TCP Stream" functionality.

Features:
- Client/server payloads colored differently
- Search functionality
- Display options (ASCII, hex, raw)
- Copy mode support

Sources: [docs/UserGuide.md:315-345](docs/UserGuide.md:315-345)

### Conversations View

Displays tables of conversations by protocol (Ethernet, IPv4, IPv6, TCP, UDP).

Features:
- Protocol-specific conversation details
- Filter creation based on selected conversation
- Filter combining options

Sources: [docs/UserGuide.md:347-359](docs/UserGuide.md:347-359)

## UI State Management

The UI maintains several state variables to track the current display state and user selections.

```mermaid
graph TD
    UIState["UI State Variables"] --> PacketState["Packet-related State"]
    UIState --> ViewState["View-related State"]
    UIState --> ThemeState["Theme State"]
    
    PacketState --> curSearchPosition["curSearchPosition"]
    PacketState --> curExpandedStructNodes["curExpandedStructNodes"]
    PacketState --> curStructPosition["curStructPosition"]
    PacketState --> curPdmlPosition["curPdmlPosition"]
    PacketState --> curStructWidgetState["curStructWidgetState"]
    PacketState --> marksMap["marksMap"]
    PacketState --> globalMarksMap["globalMarksMap"]
    
    ViewState --> keyState["keyState"]
    ViewState --> progressOwner["progressOwner"]
    ViewState --> QuitRequested["QuitRequested"]
    ViewState --> Running["Running"]
    
    ThemeState --> DarkMode["DarkMode"]
    ThemeState --> PacketColors["PacketColors"]
    ThemeState --> PacketColorsSupported["PacketColorsSupported"]
```

Sources: [ui/ui.go:219-256](ui/ui.go:219-256)

## Theming and Colors

Termshark supports customizable themes with both light and dark modes.

### Palette System

The UI uses a palette system to manage colors throughout the interface. Two main palettes are defined:

1. `RegularPalette`: Light mode colors
2. `DarkModePalette`: Dark mode colors

Each palette defines color pairs for different UI elements:

| Element | Description |
|---------|-------------|
| `default` | Default text/background |
| `packet-list-row-focus` | Focused row in packet list |
| `packet-list-cell-focus` | Focused cell in packet list |
| `packet-struct-focus` | Focused item in structure view |
| `filter-valid` | Valid filter expression |
| `filter-invalid` | Invalid filter expression |
| `filter-intermediate` | Partially complete filter |
| `hex-byte-selected` | Selected byte in hex view |
| `stream-client` | Client data in stream view |
| `stream-server` | Server data in stream view |

Sources: [ui/palette.go:28-115](ui/palette.go:28-115)

### Theme Configuration

Themes can be configured through:
- Runtime toggle: `Esc` menu → "Toggle Dark Mode"
- Command-line: `:set dark-mode on/off`
- Configuration file: `~/.config/termshark/termshark.toml`

Sources: [docs/FAQ.md:94-95](docs/FAQ.md:94-95), [docs/FAQ.md:106-131](docs/FAQ.md:106-131)

## UI Initialization and Rendering Process

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant cmain as "cmain()"
    participant Build as "ui.Build()"
    participant SetupColors as "SetupColors()"
    participant Runner as "appRunner"
    
    Main->>cmain: Call
    cmain->>Build: Call with TTY path
    Build->>SetupColors: Initialize colors
    Build-->>cmain: Return app instance
    cmain->>Runner: Get app runner
    
    Runner->>Runner: Start UI event loop
    
    loop Event Processing
        Runner->>Runner: Handle user input
        Runner->>Runner: Update UI state
        Runner->>Runner: Redraw screen
    end
```

The UI initialization process involves several steps:
1. Loading configuration
2. Setting up color palettes based on theme
3. Creating UI widgets and layouts
4. Starting the event loop to handle user input

Sources: [cmd/termshark/termshark.go:55-109](cmd/termshark/termshark.go:55-109), [cmd/termshark/termshark.go:868-876](cmd/termshark/termshark.go:868-876)

## Progress Indicators

Termshark provides progress indicators for time-consuming operations like loading large pcap files or capturing from interfaces.

Types of progress indicators:
- Determinate progress bar (for file operations with known size)
- Indeterminate spinner (for interface capture or unknown duration operations)

Sources: [ui/ui.go:489-632](ui/ui.go:489-632)

## Dialog System

Termshark includes a dialog system for displaying messages, confirmations, and specialized UI elements.

Dialog types:
- Message dialogs
- Confirmation dialogs
- Copy format selection
- Capture file properties
- Column configuration

The dialog system uses an overlay approach to display UI elements on top of the main interface.

Sources: [ui/ui.go:142-149](ui/ui.go:142-149)

## Platform-Specific UI Considerations

Termshark's UI adapts to different platforms and terminal capabilities:

- Color support (16-color, 256-color, truecolor)
- Terminal size constraints
- Clipboard interaction differences
- Terminal type detection and adaptation

Sources: [docs/FAQ.md:97-146](docs/FAQ.md:97-146), [cmd/termshark/termshark.go:319-332](cmd/termshark/termshark.go:319-332)

## UI Limitations and Known Issues

- On Windows, the console may need manual resizing (see FAQ)
- X11 forwarding required for clipboard functionality in remote sessions
- Some color issues with certain terminal configurations

Sources: [docs/FAQ.md:192-196](docs/FAQ.md:192-196), [docs/FAQ.md:296-302](docs/FAQ.md:296-302)

---

# Page: Main UI Components

# Main UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/termshark/termshark.go](cmd/termshark/termshark.go)
- [ui/ui.go](ui/ui.go)
- [widgets/withscrollbar/withscrollbar.go](widgets/withscrollbar/withscrollbar.go)
- [widgets/withscrollbar/withscrollbar_test.go](widgets/withscrollbar/withscrollbar_test.go)

</details>



This page describes the primary user interface components of termshark, including the packet list, packet details, and packet bytes view. It explains how these components are organized, interact with each other, and how user input is processed. For information about stream and conversation analysis views, see [Stream and Conversation Views](#3.2).

## Overview of the UI Layout

Termshark's user interface is organized into three main sections arranged vertically:

1. **Filter Bar** - Located at the top, allows for filtering packets using Wireshark display filter syntax
2. **Packet List** - Shows summary information for all packets matching the current filter
3. **Packet Details/Bytes Split View** - Shows either:
   - Detailed breakdown of the selected packet's structure
   - Hexadecimal representation of the packet's raw bytes

The UI supports multiple views and layouts, which can be toggled with keyboard shortcuts.

```mermaid
graph TD
    subgraph "Termshark Main UI"
        FilterBar["Filter Bar Widget"]
        
        subgraph "MainView"
            PacketList["Packet List View"]
            
            subgraph "PacketInspection"
                PacketDetails["Packet Details View (PDML)"]
                PacketBytes["Packet Bytes View (Hex)"]
            end
        end
    end
    
    FilterBar --> PacketList
    PacketList --> PacketDetails
    PacketList --> PacketBytes
```

Sources: [ui/ui.go:90-100](), [cmd/termshark/termshark.go:867-880]()

## Core UI Components and Organization

Termshark uses a hierarchical UI system where components are nested within holder widgets. The application supports multiple view arrangements that can be toggled by the user.

```mermaid
graph TD
    App["appView (Application Container)"]
    MB["mbView (Minibuffer)"]
    Main["mainView (Main UI)"]
    Alt1["altview1 (Alternate View 1)"]
    Alt2["altview2 (Alternate View 2)"]
    
    App --> Main
    App --> Alt1
    App --> Alt2
    App --> MB
    
    subgraph "Main Components in Each View"
        Main --> FilterW["filterCols (Filter Widget)"]
        Main --> PacketL["packetListViewHolder"]
        Main --> PacketD["packetStructureViewHolder"]
        Main --> PacketH["packetHexViewHolder"]
    end
    
    subgraph "Scrollable Components with Scrollbars"
        PacketL --> ListScroll["withscrollbar.Widget"]
        PacketD --> DetailsScroll["withscrollbar.Widget"]
        PacketH --> HexScroll["withscrollbar.Widget"]
    end
```

Sources: [ui/ui.go:95-123](), [ui/ui.go:140-156]()

## Component Details

### Filter Bar

The filter bar at the top of the UI allows users to enter Wireshark display filters. It includes a text input field with syntax highlighting and autocompletion.

```mermaid
graph LR
    FilterW["FilterWidget"] --> Validator["DisplayFilterValidator"]
    FilterW --> Completer["FilterCompleter"]
    FilterW --> SearchW["SearchWidget (optional)"]
    
    Completer --> TShark["tshark fields database"]
    Validator --> TShark
```

Sources: [ui/ui.go:115-127](), [ui/ui.go:208-214](), [ui/ui.go:886-891]()

### Packet List View

The packet list view displays a tabular summary of captured packets, with columns showing information like packet number, time, source, destination, protocol, length, and info. This component is implemented as a table with row highlighting.

Key features:
- Color-coded packet rows based on packet type
- Sortable columns
- Customizable column format
- Row selection with keyboard navigation

```mermaid
graph TD
    PListView["packetListView (psmlTableRowWidget)"]
    PListTable["packetListTable (table.BoundedWidget)"]
    RowFocus["rowFocusTableWidget"]
    Scrollbar["withscrollbar.Widget"]
    
    PListView --> RowFocus
    RowFocus --> PListTable
    PListView --> Scrollbar
    
    PListTable --> PsmlModel["PSML Model (packet summaries)"]
    PsmlModel --> TShark["tshark PSML data"]
```

The packet list uses PSML (Packet Summary Markup Language) data from tshark, which provides a summary of each packet. This data is loaded and processed by the `pcap.PacketLoader` component.

Sources: [ui/ui.go:141-146](), [ui/ui.go:927-1060]()

### Packet Details View

The packet details view shows a hierarchical breakdown of the currently selected packet's structure. It is implemented as a tree widget where each node represents a protocol layer or field.

Key features:
- Expandable/collapsible tree nodes
- Filtering based on selected fields
- Context menu for applying filters
- Structured representation of packet fields

```mermaid
graph TD
    PDetailsView["packetStructureViewHolder"]
    Tree["copymodetree.Widget"]
    PdmlTree["pdmltree.Model"]
    Scrollbar["withscrollbar.Widget"]
    
    PDetailsView --> Tree
    Tree --> PdmlTree
    PDetailsView --> Scrollbar
    
    PdmlTree --> TShark["tshark PDML data"]
    
    subgraph "Node Components"
        NodeDecoration["makeStructNodeDecoration()"]
        NodeWidget["makeStructNodeWidget()"]
        ExpandButton["button.Widget (+/-)"]
        TextWidget["text.Widget (field info)"]
    end
    
    Tree --> NodeDecoration
    NodeDecoration --> NodeWidget
    NodeDecoration --> ExpandButton
    NodeWidget --> TextWidget
    NodeWidget --> FilterMenu["pdmlFilterMenu"]
```

The packet details view uses PDML (Packet Details Markup Language) data from tshark, which provides a detailed breakdown of each packet. The view is implemented as a tree structure where nodes can be expanded or collapsed.

Sources: [ui/ui.go:147-152](), [ui/ui.go:702-890]()

### Packet Bytes View

The packet bytes view displays the raw bytes of the selected packet in a hexadecimal format with corresponding ASCII representation.

Key features:
- Hexadecimal and ASCII representations side by side
- Highlighting of selected bytes
- Automatic scrolling to match packet structure selection

```mermaid
graph TD
    PHexView["packetHexViewHolder"]
    HexDumper["hexdumper2.Widget"]
    Scrollbar["withscrollbar.Widget"]
    
    PHexView --> HexDumper
    PHexView --> Scrollbar
    
    HexDumper --> RawBytes["Raw packet bytes from tshark"]
    HexDumper --> HexFormatter["Hex format display"]
    HexDumper --> AsciiFormatter["ASCII format display"]
```

The hex view is synchronized with the packet details view - selecting a field in the details view will highlight the corresponding bytes in the hex view.

Sources: [ui/ui.go:153-156](), [ui/ui.go:190-198](), [ui/ui.go:66]()

## Scrolling and Navigation

Termshark implements a custom scrollbar system to navigate through content that doesn't fit in the current view. The `withscrollbar` package provides widgets that render with a scrollbar on the right side.

```mermaid
graph LR
    subgraph "Scrollbar System"
        WSB["withscrollbar.Widget"]
        IScrollValues["IScrollValues interface"]
        IScrollOneLine["IScrollOneLine interface"]
        IScrollOnePage["IScrollOnePage interface"]
        
        WSB --> IScrollValues
        WSB --> IScrollOneLine
        WSB --> IScrollOnePage
    end
    
    subgraph "Implementation"
        Table["table.Widget"] -.implements.-> IScrollValues
        List["list.Widget"] -.implements.-> IScrollValues
        RowFocus["rowFocusTableWidget"] -.implements.-> IScrollOneLine
        PacketList["psmlTableRowWidget"] -.implements.-> IScrollOnePage
    end
```

The scrollbar system supports various navigation methods:
- Line-by-line scrolling (up/down)
- Page scrolling (PgUp/PgDn)
- Jump to position (click on scrollbar)
- Home/End navigation

Sources: [widgets/withscrollbar/withscrollbar.go:17-67](), [widgets/withscrollbar/withscrollbar.go:68-99](), [widgets/withscrollbar/withscrollbar.go:135-188]()

## Input Handling and Focus Management

Termshark manages keyboard and mouse input using a focus system. Only one component can have focus at a time, and key events are directed to the focused component.

```mermaid
flowchart LR
    UserInput["User Input (Keyboard/Mouse)"] --> App["App.TCellEvents"]
    App --> FocusedWidget["Currently Focused Widget"]
    
    FocusedWidget --> |"Up/Down/Tab"| TableNav["Table Navigation"]
    FocusedWidget --> |"PgUp/PgDn"| PageNav["Page Navigation"]
    FocusedWidget --> |"Ctrl+F"| SearchMode["Search Mode"]
    FocusedWidget --> |"Ctrl+Z"| Suspend["Suspend UI"]
    FocusedWidget --> |"Shortcuts"| KeyMapping["Key Mapping"]
    
    subgraph "Focus Hierarchy"
        MainView["Main View"]
        PacketList["Packet List"]
        PacketDetails["Packet Details"]
        PacketHex["Packet Hex"]
        
        MainView --> PacketList
        MainView --> PacketDetails
        MainView --> PacketHex
    end
```

Termshark uses a combination of Tcell events and Gowid widgets to handle user input. Key mappings can be customized through configuration files.

Sources: [cmd/termshark/termshark.go:1134-1136](), [cmd/termshark/termshark.go:1156-1186](), [cmd/termshark/termshark.go:1284-1299]()

## Progress Indicators and Loading States

Termshark uses progress bars and spinners to indicate loading states when operations are taking place, such as loading packets or applying filters.

```mermaid
graph TD
    subgraph "Progress Indicators"
        Progress["progressHolder"]
        LoadProgress["loadProgress (progress.Widget)"]
        LoadSpinner["loadSpinner (spinner.Widget)"]
        SearchProgress["searchProg"]
    end
    
    Progress --> LoadProgress
    Progress --> LoadSpinner
    Progress --> SearchProgress
    
    Loader["Loader (pcap.PacketLoader)"] --> UpdateProgress["UpdateProgressBarForFile()"]
    UpdateProgress --> Progress
```

The UI updates progress indicators based on the status of various loaders (PSML, PDML, and pcap).

Sources: [ui/ui.go:113-119](), [ui/ui.go:489-632]()

## UI State Management

Termshark maintains various states to track the current UI configuration and user interactions.

| State Variable | Purpose |
|----------------|---------|
| `curPacketStructWidget` | Current packet structure tree widget |
| `packetHexWidgets` | Cache of packet hex widgets |
| `curSearchPosition` | Current search position in the struct view |
| `curExpandedStructNodes` | Track which nodes are expanded in the struct view |
| `curPdmlPosition` | Current PDML path in the struct view |
| `DarkMode` | Whether dark mode is enabled |
| `PacketColors` | Whether packet coloring is enabled |
| `AutoScroll` | Whether auto-scrolling is enabled |
| `Running` | Whether the UI is currently running |

Sources: [ui/ui.go:190-255](), [cmd/termshark/termshark.go:763-766]()

## Layout Switching and View Management

Termshark provides multiple layout options for viewing packet data, which can be toggled with keyboard shortcuts.

```mermaid
graph TD
    App["appView (holder.Widget)"]
    
    subgraph "Available Views"
        mainView["mainView"]
        altview1["altview1 (Alternate View 1)"]
        altview2["altview2 (Alternate View 2)"]
        viewOnlyPacketList["viewOnlyPacketList"]
        viewOnlyPacketStructure["viewOnlyPacketStructure"] 
        viewOnlyPacketHex["viewOnlyPacketHex"]
    end
    
    App --> mainView
    App --> altview1
    App --> altview2
    
    mainView --> mainviewRows["mainviewRows (resizable.PileWidget)"]
    altview1 --> altview1OuterRows["altview1OuterRows (resizable.PileWidget)"]
    altview2 --> altview2OuterRows["altview2OuterRows (resizable.PileWidget)"]
    
    altview1OuterRows --> altview1Pile["altview1Pile"]
    altview1OuterRows --> altview1Cols["altview1Cols"]
    
    altview2OuterRows --> altview2Pile["altview2Pile"]
    altview2OuterRows --> altview2Cols["altview2Cols"]
```

The UI provides different layouts to accommodate various user preferences and use cases, such as focusing solely on the packet list or packet details.

Sources: [ui/ui.go:101-112](), [ui/ui.go:120-134]()

## Dialog and Menu System

Termshark implements a dialog and menu system for user interactions beyond the main UI components.

```mermaid
graph TD
    subgraph "Menu System"
        generalMenu["generalMenu"]
        analysisMenu["analysisMenu"]
        savedMenu["savedMenu"]
        profileMenu["profileMenu"]
        multiMenu["multiMenu"]
        multiMenu2["multiMenu2"]
    end
    
    subgraph "Dialog System"
        YesNo["YesNo dialog"]
        OpenError["OpenError function"]
        OpenMessage["OpenMessage function"]
        OpenTemplatedDialog["OpenTemplatedDialog function"]
    end
    
    MenuItem["menuutil.SimpleMenuItem"] --> MenuCallback["Click Callback"]
    MenuCallback --> ActionFunction["Action Function"]
    
    Dialog["dialog.Widget"] --> DialogButtons["Dialog Buttons"]
    DialogButtons --> ButtonCallback["Button Callback"]
```

Menus and dialogs provide additional functionality, such as saving/loading captures, managing profiles, and displaying error messages.

Sources: [ui/ui.go:135-138](), [ui/ui.go:293-320](), [ui/ui.go:1203-1219]()

## UI Building and Initialization

When termshark starts, it initializes its UI components through a process managed by the `Build` function.

```mermaid
flowchart TB
    Start["Application Start"] --> CmdMain["cmain()"]
    CmdMain --> Config["Load Configuration"]
    Config --> BuildUI["ui.Build()"]
    BuildUI --> ActivateScreen["app.ActivateScreen()"]
    ActivateScreen --> ApplyTheme["ui.ApplyCurrentTheme()"]
    ApplyTheme --> SetupColors["ui.SetupColors()"]
    SetupColors --> Start_Runner["appRunner.Start()"]
    Start_Runner --> UIRunning["ui.Running = true"]
    
    subgraph "UI Component Initialization"
        BuildUI --> InitFilter["Initialize FilterWidget"]
        BuildUI --> InitPacketList["Initialize Packet List"]
        BuildUI --> InitPacketDetails["Initialize Packet Details"]
        BuildUI --> InitPacketHex["Initialize Packet Hex"]
        BuildUI --> InitMenus["Initialize Menus"]
    end
```

The UI building process involves creating and configuring all of the UI components, setting up event handlers, and applying the current theme.

Sources: [cmd/termshark/termshark.go:868-880](), [cmd/termshark/termshark.go:1179-1233]()

## Summary

Termshark's main UI components provide a comprehensive interface for analyzing network packets in a terminal environment. The three primary views (packet list, packet details, and packet bytes) work together to give users different perspectives on the captured network traffic. The UI is designed to be keyboard-navigable and customizable, allowing users to work efficiently in a terminal environment.

---

# Page: Stream and Conversation Views

# Stream and Conversation Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/capinfo/loader.go](pkg/capinfo/loader.go)
- [ui/capinfoui.go](ui/capinfoui.go)
- [ui/convscallbacks.go](ui/convscallbacks.go)
- [ui/convsui.go](ui/convsui.go)
- [ui/convsui_test.go](ui/convsui_test.go)
- [ui/filterconvs.go](ui/filterconvs.go)
- [ui/menuutil/menu.go](ui/menuutil/menu.go)
- [ui/prochandlers.go](ui/prochandlers.go)
- [ui/streamui.go](ui/streamui.go)
- [widgets/streamwidget/streamwidget.go](widgets/streamwidget/streamwidget.go)
- [widgets/utils.go](widgets/utils.go)

</details>



The Stream and Conversation Views in termshark provide powerful analysis capabilities for network traffic, allowing users to examine reassembled protocol streams and analyze conversation statistics between network endpoints. This page documents the purpose, functionality, and implementation of these two specialized views, which complement the main packet list view. For information about the main UI components, see [Main UI Components](#3.1).

## Overview

Stream and Conversation Views offer analysis capabilities similar to Wireshark's "Follow Stream" and "Conversations" features. These views provide different perspectives for analyzing network traffic:

1. **Stream View**: Reassembles TCP or UDP streams from individual packets, showing the complete data exchange between two endpoints in various formats (hex, ASCII, or raw).

2. **Conversations View**: Provides statistical summaries of all conversations in the capture, organized by protocol layers (Ethernet, IPv4, IPv6, TCP, UDP).

```mermaid
graph TD
    subgraph "Stream and Conversation Views Architecture"
        User --> MainUI["Main UI"]
        MainUI -->|"Opens via follow stream menu"| StreamView["Stream View"]
        MainUI -->|"Opens via Statistics menu"| ConvsView["Conversations View"]
        
        StreamView --> StreamWidget["streamwidget.Widget"]
        ConvsView --> ConvsUiWidget
        
        StreamWidget -->|"Uses"| StreamLoader["StreamLoader"]
        ConvsUiWidget -->|"Uses"| ConvsLoader["convs.Loader"]
        
        StreamLoader -->|"Executes"| TsharkFollow["tshark -z follow"]
        ConvsLoader -->|"Executes"| TsharkConvs["tshark -z conv,TYPE"]
    end
```

Sources: [ui/streamui.go:9-45]()/[widgets/streamwidget/streamwidget.go:9-31]()/[ui/convsui.go:9-35]()

## Stream View

The Stream View reassembles and displays the contents of TCP or UDP conversations, allowing users to view the complete data exchange between network endpoints rather than examining individual packets.

### Functionality and Components

The Stream View consists of several key components:

1. **Header** - Shows the protocol type, stream ID, and capture information
2. **Stream Content Panel** - Displays the reassembled stream data in the selected format
3. **Footer Controls** - Provides options for display format, filtering, and searching
4. **Directional Coloring** - Client and server data are distinguished by different color schemes

```mermaid
flowchart TD
    subgraph "Stream View Architecture"
        direction TB
        
        Packet["Selected Packet"] -->|"TCP/UDP stream identified"| StreamKey["streamKey{proto, idx}"]
        
        StreamKey -->|"Initiates reassembly"| StartStream["startStreamReassembly()"]
        
        StartStream -->|"Creates/retrieves"| StreamWidget["streamwidget.Widget"]
        StartStream -->|"Starts data load"| StreamLoader
        
        StreamLoader -->|"Executes"| TsharkCmd["tshark -z follow"]
        TsharkCmd -->|"Processes output"| StreamHandler["streamParseHandler"]
        
        StreamHandler -->|"OnStreamChunk()"| StreamWidget
        
        StreamWidget -->|"Renders via"| DisplayFormats["Display Formats:
        - Hex
        - ASCII
        - Raw"]
        
        StreamWidget -->|"Provides"| ConvFilter["Conversation Filters:
        - Entire
        - Client Only
        - Server Only"]
    end
```

Sources: [ui/streamui.go:45-95]()/[widgets/streamwidget/streamwidget.go:55-168]()

### Opening and Using the Stream View

To open the Stream View, users select a TCP or UDP packet in the main packet list and then activate the "Follow Stream" function. This triggers the `startStreamReassembly` function which:

1. Retrieves the TCP/UDP stream index from the selected packet
2. Creates a display filter for the stream (e.g., `tcp.stream eq 0`)
3. Creates or retrieves a cached stream widget for displaying the data
4. Starts the `StreamLoader` to fetch and process stream data

The Stream View supports three display formats:
- **Hex**: Shows data in hexadecimal format with ASCII interpretation
- **ASCII**: Shows only printable characters (non-printable replaced with dots)
- **Raw**: Shows raw hexadecimal byte values

Sources: [ui/streamui.go:80-162]()/[widgets/streamwidget/streamwidget.go:380-440]()

### Stream Reassembly Process

The stream reassembly process is handled by the `StreamLoader` and `streamParseHandler` components:

1. `StreamLoader` executes tshark with a specialized follow stream command
2. `streamParseHandler` processes the output, tracking chunks of data and their directions
3. Data chunks are processed and added to the `StreamWidget` for display
4. Statistics are maintained (client packets, server packets, turns in conversation)

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI (streamui.go)"
    participant SWidget as "StreamWidget"
    participant SLoader as "StreamLoader"
    participant Tshark as "tshark"
    
    User->>UI: Select TCP/UDP packet and follow stream
    UI->>UI: startStreamReassembly()
    UI->>SWidget: Create/retrieve streamwidget
    UI->>SLoader: StartLoad(pcap, filter, streamIndex)
    SLoader->>Tshark: Execute tshark with follow stream parameters
    Tshark-->>SLoader: Stream data chunks
    SLoader-->>UI: Process via streamParseHandler
    UI->>SWidget: AddChunkEntire(chunk)
    SWidget-->>UI: Update display with new chunk
    UI-->>User: Display reassembled stream
```

Sources: [ui/streamui.go:165-211]()/[ui/streamui.go:310-354]()

### Additional Stream View Features

1. **Search Functionality**: Users can search through stream contents using regular expressions
2. **Click Navigation**: Clicking on a stream chunk navigates to the corresponding packet in the packet list
3. **Filter Operations**: The "Filter Out" button allows creating a display filter to exclude the current stream
4. **Copy Mode**: Enables selecting and copying stream data in different formats

Sources: [widgets/streamwidget/streamwidget.go:470-506]()/[widgets/streamwidget/streamwidget.go:967-1061]()

## Conversation View

The Conversation View provides statistical information about all conversations in the capture file, organized by protocol layers. This view helps identify trends and high-volume conversations.

### Functionality and Components

The Conversation View has the following key components:

1. **Conversation Type Tabs** - Select between different protocol types (Ethernet, IPv4, IPv6, TCP, UDP)
2. **Conversation Table** - Shows details for each conversation of the selected type
3. **Options Panel** - Provides settings for name resolution, time display, and filtering
4. **Filter Controls** - Prepare or apply filters based on selected conversations

```mermaid
flowchart TD
    subgraph "Conversations View Architecture"
        PCap["PCAP File"] -->|"Loaded by"| OpenConvsUi["openConvsUi()"]
        OpenConvsUi -->|"Creates"| ConvsUiWidget
        
        ConvsUiWidget -->|"Contains"| ConvsTabs["Conversation Type Tabs"]
        ConvsUiWidget -->|"Contains"| FilterControls["Filter Controls"]
        ConvsUiWidget -->|"Contains"| OptionsPanel["Options Panel"]
        
        ConvsTabs -->|"Includes"| EthConvs["Ethernet"]
        ConvsTabs -->|"Includes"| IPv4Convs["IPv4"]
        ConvsTabs -->|"Includes"| IPv6Convs["IPv6"]
        ConvsTabs -->|"Includes"| TCPConvs["TCP"]
        ConvsTabs -->|"Includes"| UDPConvs["UDP"]
        
        ConvsUiWidget -->|"Loads data via"| ConvsLoader["convs.Loader"]
        ConvsLoader -->|"Executes"| TsharkConvs["tshark -z conv,TYPE"]
        TsharkConvs -->|"Parsed by"| ConvsHandler["convsParseHandler"]
        ConvsHandler -->|"Updates"| ConvsUiWidget
    end
```

Sources: [ui/convsui.go:56-137]()/[ui/convsui.go:276-535]()

### Conversation Types and Data

The Conversation View displays the following types of conversations:

| Conversation Type | Information Displayed |
|-------------------|------------------------|
| Ethernet | MAC addresses, packet counts, bytes, durations |
| IPv4 | IP addresses, packet counts, bytes, durations |
| IPv6 | IPv6 addresses, packet counts, bytes, durations |
| TCP | IP:port pairs, packet counts, bytes, durations |
| UDP | IP:port pairs, packet counts, bytes, durations |

For each conversation, the following statistics are typically shown:
- Addresses of both endpoints
- Total packets and bytes exchanged
- Packets and bytes in each direction
- Start time and duration

Sources: [ui/convsui.go:739-938]()

### Filtering Options

The Conversation View provides powerful filtering capabilities:

1. **Filter Construction** - Choose between preparing a filter or applying it immediately
2. **Logical Operations** - Apply various combinations (AND, OR, NOT) to build complex filters
3. **Directional Filtering** - Filter based on traffic direction (A↔B, A→B, B→A, etc.)
4. **Integration with Display Filter** - Apply filters to the main packet list view

```mermaid
flowchart LR
    subgraph "Conversation Filtering"
        ConvSelection["Selected Conversation"] -->|"Click Prep/Apply Filter"| FilterMenu1["Filter Combination Menu"]
        
        FilterMenu1 -->|"Select combination"| FilterOptions["Filter Options:
        - Selected
        - Not Selected
        - ...and Selected
        - ...or Selected
        - ...and not Selected
        - ...or not Selected"]
        
        FilterOptions -->|"Select direction"| DirectionMenu["Direction Menu"]
        
        DirectionMenu -->|"Select direction"| DirectionOptions["Direction Options:
        - A ↔ B
        - A → B
        - B → A
        - A ↔ Any
        - A → Any
        - Any → A
        - Any ↔ B
        - Any → B
        - B → Any"]
        
        DirectionOptions -->|"Constructs"| FilterString["Display Filter String"]
        
        FilterString -->|"Prep: Sets in filter widget"| DisplayFilter["Display Filter Widget"]
        FilterString -->|"Apply: Activates filter"| PacketList["Packet List View"]
    end
```

Sources: [ui/filterconvs.go:17-139]()/[ui/convsui.go:626-688]()

### Additional Conversation View Options

1. **Name Resolution** - Option to resolve addresses to hostnames
2. **Absolute Time** - Display timestamps as absolute time rather than relative
3. **Display Filter Limitation** - Option to limit conversations to the current display filter

Sources: [ui/convsui.go:329-452]()

## Implementation Details

### Stream View Implementation

The Stream View is implemented primarily through the following components:

1. `streamui.go`: Contains the UI logic and integration with termshark
   - `StreamLoader`: Loads stream data using tshark
   - `streamKey`: Identifies streams by protocol and index
   - `streamParseHandler`: Processes stream data from tshark

2. `streamwidget.go`: Defines the UI widget for displaying stream data
   - `Widget`: The main widget structure
   - `DisplayFormat`: Enum for display formats (Hex, Ascii, Raw)
   - `ConversationFilter`: Enum for filtering (Entire, ClientOnly, ServerOnly)

Stream data is cached using an LRU cache to improve performance when switching between streams:

```go
// Cache of stream widgets to quickly re-open streams that have been viewed before
var streamWidgets *lru.Cache // map[streamKey]*streamwidget.Widget
```

Sources: [ui/streamui.go:40-44]()/[widgets/streamwidget/streamwidget.go:67-131]()

### Conversation View Implementation

The Conversation View is implemented through:

1. `convsui.go`: Contains the UI logic and integration with termshark
   - `ConvsUiWidget`: The main UI widget for conversations
   - `ConvsModel`: Model for conversation data
   - `oneConvWidget`: Widget for individual conversation types

2. `convscallbacks.go`: Contains callback handlers for conversation data loading
   - `convsParseHandler`: Processes conversation data from tshark

The conversation data is loaded dynamically when the view is opened:

```go
func (w *ConvsUiWidget) Render(size gowid.IRenderSize, focus gowid.Selector, app gowid.IApp) gowid.ICanvas {
    if !w.started {
        w.started = true
        ld := convs.NewLoader(convs.MakeCommands(), w.Context())
        // Start loading conversation data...
    }
    // ...
}
```

Sources: [ui/convsui.go:542-571]()/[ui/convscallbacks.go:16-90]()

## Integration with Termshark

The Stream and Conversation Views integrate with the main termshark interface:

1. **Main Menu Integration** - Available through the main menu or context menu
2. **Display Filter Integration** - Can generate filters for the main packet list
3. **Navigation Integration** - Stream view allows jumping to related packets
4. **Consistent UI** - Uses the same styling and keyboard shortcuts as the main UI

Both views are designed to be opened as overlays on top of the main UI, replacing it temporarily, and then returning to the main view when closed.

```mermaid
flowchart TB
    subgraph "Integration with Main UI"
        MainUI["Main UI (mainView)"] <-->|"Replace in appViewNoKeys"| StreamView["Stream View (streamView)"]
        MainUI <-->|"Replace in appViewNoKeys"| ConvsView["Conversations View (convsView)"]
        
        StreamView -->|"Focus on packet on close"| PacketList["Packet List"]
        ConvsView -->|"Focus on filter/packet list on close"| UITarget["Filter or Packet List"]
        
        PacketList -->|"Follow Stream menu item"| StreamView
        MainUI -->|"Statistics > Conversations menu"| ConvsView
        
        StreamView -->|"Filter Out button"| DisplayFilter["Display Filter Widget"]
        ConvsView -->|"Apply/Prep Filter"| DisplayFilter
    end
```

Sources: [ui/streamui.go:471-488]()/[ui/convsui.go:262-274]()

## Conclusion

The Stream and Conversation Views in termshark provide powerful analysis capabilities similar to their counterparts in Wireshark. They allow users to:

1. View reassembled TCP/UDP streams in different formats
2. Analyze conversation statistics across different protocol layers
3. Generate filters based on streams or conversations
4. Navigate between related packets

These views demonstrate termshark's strength as a terminal-based network analyzer by bringing complex visualization and analysis features to the terminal environment.

---

# Page: Filter and Search

# Filter and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/fields/fields.go](pkg/fields/fields.go)
- [pkg/fields/fields_test.go](pkg/fields/fields_test.go)
- [ui/searchalg.go](ui/searchalg.go)
- [ui/searchbyfilter.go](ui/searchbyfilter.go)
- [ui/searchcommon.go](ui/searchcommon.go)
- [ui/searchpktbytes.go](ui/searchpktbytes.go)
- [ui/searchpktlist.go](ui/searchpktlist.go)
- [ui/searchpktstruct.go](ui/searchpktstruct.go)
- [widgets/filter/filter.go](widgets/filter/filter.go)
- [widgets/search/search.go](widgets/search/search.go)

</details>



This page documents Termshark's filtering and searching capabilities. It covers the display filter system used to limit which packets are displayed and the search functionality that allows finding specific content within packets or packet lists.

## Overview

Termshark provides two primary methods for finding and isolating specific network traffic:

1. **Display filters** - Used to show only packets matching specific criteria (similar to Wireshark's display filters)
2. **Search functionality** - Used to find specific content within the current view (packet list, packet details, or packet bytes)

```mermaid
flowchart TD
    User["User"] -->|"enters"| Filter["Display Filter"]
    User -->|"initiates"| Search["Search"]
    
    Filter -->|"limits"| PacketDisplay["Displayed Packets"]
    Search -->|"finds in"| SearchTarget["Search Target"]
    
    SearchTarget --> PacketList["Packet List"]
    SearchTarget --> PacketDetails["Packet Details"]
    SearchTarget --> PacketBytes["Packet Bytes"]
```

Sources: [widgets/filter/filter.go:4-10](), [widgets/search/search.go:5-7]()

## Display Filter System

The display filter system allows users to limit which packets are displayed in the interface using the same filter syntax as Wireshark.

### Filter Widget

The filter widget appears at the top of the interface and provides:
- Real-time filter validation with color feedback
- Auto-completion for filter terms
- Drop-down menu showing completion suggestions

```mermaid
flowchart TD
    FW["Filter Widget"]
    
    FW -->|"contains"| ED["Edit Widget"]
    FW -->|"contains"| VS["Validity Site"]
    FW -->|"contains"| DD["Drop Down Menu"]
    FW -->|"contains"| DS["Drop Down Site"]
    
    VS -->|"swaps between"| V["Valid State\n(Green)"]
    VS -->|"swaps between"| I["Invalid State\n(Red)"]
    VS -->|"swaps between"| IT["Intermediate State\n(Orange)"]
    VS -->|"swaps between"| E["Empty State"]
    
    FW -->|"validates using"| VAL["IValidator"]
    FW -->|"gets completions from"| PC["IPrefixCompleter"]
    
    VAL -->|"validates with"| TSHARK["tshark -Y filter"]
    PC -->|"queries"| FIELDS["fields.IPrefixCompleter"]
```

Sources: [widgets/filter/filter.go:54-80](), [widgets/filter/filter.go:112-128]()

### Filter Validation

Filters are validated in real-time as the user types, with the widget changing color to indicate the current status:

- **Green**: Valid filter
- **Red**: Invalid filter
- **Orange**: Filter being validated
- **White/Empty**: Empty filter

The validation is performed by running the `tshark` command with the `-Y` parameter to check if the filter syntax is correct.

Sources: [widgets/filter/filter.go:766-803]()

### Filter Completion

As the user types in the filter field, a drop-down menu appears showing possible completions for the current term. These completions are based on the Wireshark field database, which includes all available protocol fields.

The completion engine supports:
- Protocol names
- Field names (including nested fields like `tcp.flags.syn`)
- Operator completion

```mermaid
sequenceDiagram
    participant User
    participant Filter as "Filter Widget"
    participant Validator as "Filter Validator"
    participant Completer as "Prefix Completer"
    participant TShark as "tshark process"
    
    User->>Filter: types "tcp.f"
    Filter->>Completer: request completions
    Completer->>Filter: ["tcp.flags", "tcp.fin", ...]
    Filter->>User: shows dropdown with completions
    
    User->>Filter: selects "tcp.flags"
    Filter->>Validator: validate "tcp.flags"
    Validator->>TShark: run -Y "tcp.flags"
    TShark->>Validator: valid result
    Validator->>Filter: set valid state
    Filter->>User: green highlight
```

Sources: [widgets/filter/filter.go:460-545](), [pkg/fields/fields.go:302-374]()

## Search Functionality

Termshark's search system allows finding specific content within the current view. The search widget combines search term input with controls for selecting search type and target.

### Search Widget Components

The search widget includes:

- Filter input for entering the search term
- Search type selector (Filter, Hex, String, Regex)
- Search target selector (Packet List, Packet Details, Packet Bytes)
- Case sensitivity toggle (for String and Regex searches)
- Find button to initiate the search

```mermaid
flowchart TD
    SW["Search Widget"]
    
    SW -->|"contains"| FH["Filter Holder"]
    SW -->|"contains"| STB["Search Type Button"]
    SW -->|"contains"| DBtn["Data Target Button"]
    SW -->|"contains"| FB["Find Button"]
    
    FH -->|"holds"| FW["Filter Widget"]
    
    SW -->|"manages"| CAlg["Current Algorithm"]
    CAlg -->|"can be"| LA["List Algorithm"]
    CAlg -->|"can be"| SA["Structure Algorithm"]
    CAlg -->|"can be"| BA["Bytes Algorithm"]
    CAlg -->|"can be"| FA["Filter Algorithm"]
    
    SW -->|"creates"| NT["Search Needle"]
    NT -->|"can be"| ST["simpleTerm"]
    NT -->|"can be"| HT["hexTerm"]
    NT -->|"can be"| STR["stringTerm"]
    NT -->|"can be"| RT["regexTerm"]
```

Sources: [widgets/search/search.go:244-272](), [widgets/search/search.go:335-512]()

### Search Types

Termshark supports four search types:

1. **Filter**: Uses display filters to find packets (e.g., `tcp.port == 80`)
2. **Hex**: Searches for hexadecimal patterns in packet bytes (e.g., `48656c6c6f` for "Hello")
3. **String**: Searches for text strings in packet data (case-sensitive or insensitive)
4. **Regex**: Searches for regular expression patterns in packet data

Each search type has its own validator and creates a specific type of search needle:

| Search Type | Validator | Needle Type | Example |
|-------------|-----------|------------|---------|
| Filter | DisplayFilterValidator | simpleTerm | `tcp.port == 80` |
| Hex | HexSearchValidator | hexTerm | `48656c6c6f` |
| String | StringSearchValidator | stringTerm | `HTTP/1.1` |
| Regex | RegexSearchValidator | regexTerm | `HTTP/\d\.\d` |

Sources: [widgets/search/search.go:41-47](), [widgets/search/search.go:514-536](), [widgets/search/search.go:810-943]()

### Search Targets

Searches can be performed in three different areas of the interface:

1. **Packet List**: Searches in the summary information shown in the packet list
2. **Packet Details**: Searches in the structured protocol information in the packet details view
3. **Packet Bytes**: Searches in the raw hexadecimal and ASCII data in the packet bytes view

The appropriate search algorithm is selected based on the chosen target:

```mermaid
flowchart LR
    T["Search Target"]
    
    T -->|"Packet List"| LS["ListSearchCallbacks"]
    T -->|"Packet Details"| SS["StructSearchCallbacks"]
    T -->|"Packet Bytes"| BS["BytesSearchCallbacks"]
    T -->|"Filter"| FS["FilterSearchCallbacks"]
    
    LS -->|"searches in"| PSML["PSML Data"]
    SS -->|"searches in"| PDML["PDML Tree"]
    BS -->|"searches in"| RAW["Raw Packet Bytes"]
    FS -->|"uses"| DF["Display Filter"]
```

Sources: [ui/searchpktlist.go:18-166](), [ui/searchpktstruct.go:19-272](), [ui/searchpktbytes.go:18-241](), [ui/searchbyfilter.go:30-525]()

### Search Algorithm

The search process is coordinated by the `PacketSearcher` which:

1. Gets the starting position from the search callbacks
2. Launches a goroutine to perform the search
3. Updates the UI with progress information
4. Handles search results or errors

The search is performed asynchronously, with results communicated back via a channel. If packets needed for the search are not yet loaded, the search will pause and resume once the packets are available.

```mermaid
sequenceDiagram
    participant UI
    participant PS as "PacketSearcher"
    participant CB as "Search Callbacks"
    participant Loader as "Packet Loader"
    
    UI->>PS: SearchPackets(needle, callbacks)
    PS->>CB: Reset()
    PS->>CB: StartingPosition()
    PS->>PS: Start search goroutine
    
    activate PS
    PS->>CB: SearchPacketsFrom(pos, term)
    
    loop Until match found or search complete
        CB->>Loader: Check if packet loaded
        alt Packet loaded
            Loader->>CB: Return packet data
            CB->>CB: Search packet
            alt Match found
                CB->>PS: Return result with match
            else No match
                CB->>CB: Move to next packet
            end
        else Packet not loaded
            CB->>PS: Return resumeAt
            PS->>Loader: Request packet load
            Loader->>PS: Packet loaded
            PS->>CB: Resume search
        end
    end
    deactivate PS
    
    PS->>CB: SearchPacketsResult(result)
    CB->>UI: Update display with match
```

Sources: [ui/searchalg.go:27-126]()

## Integration with UI

The filter and search systems are tightly integrated with Termshark's UI to provide a responsive user experience.

### Filter UI Integration

The filter widget appears at the top of the main interface. As users type, the filter is validated in real-time, with the widget changing color to indicate validity. When a valid filter is applied (by pressing Enter), only packets matching the filter are displayed in the packet list.

### Search UI Integration

The search interface is typically accessed via keyboard shortcut (Ctrl+F). After entering a search term and initiating the search:

1. A progress indicator appears while the search is running
2. When a match is found, the UI highlights the matching packet and content
3. The user can continue searching for the next match
4. If no match is found, an error message is displayed

### Search Result Handling

Each search implementation has its own way of handling results:

- **List Search**: Moves to the matching packet and column in the packet list
- **Structure Search**: Expands the protocol tree to show the matching field
- **Bytes Search**: Moves to the matching packet and highlights the matching bytes
- **Filter Search**: Moves to the first packet matching the filter

Sources: [ui/searchpktlist.go:168-211](), [ui/searchpktstruct.go:191-261](), [ui/searchpktbytes.go:181-240](), [ui/searchbyfilter.go:311-371]()

## Conclusion

Termshark's filter and search systems provide powerful capabilities for analyzing network traffic. The filter system allows narrowing down the displayed packets based on specific criteria, while the search system enables finding specific content within different views of the packet data.

Understanding these systems is essential for effectively using Termshark to analyze network captures and locate specific network events or patterns.

---

# Page: Minibuffer Commands

# Minibuffer Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/profiles/profiles.go](configs/profiles/profiles.go)
- [ui/lastline.go](ui/lastline.go)
- [ui/newprofile.go](ui/newprofile.go)
- [ui/switchterm.go](ui/switchterm.go)

</details>



## Overview

Termshark's minibuffer provides a command-line interface within the application that allows users to execute commands without leaving the TUI. The minibuffer enables quick access to various functions such as loading files, applying filters, changing themes, configuring settings, and managing profiles. This page documents the available commands, their syntax, arguments, and the command completion system.

For information about key mappings that can be configured via the minibuffer, see [Key Mappings](#5.2).

Sources: [ui/lastline.go:29-891]()

## Command System Architecture

The minibuffer command system in termshark follows a structured approach with defined interfaces and implementations for different command types.

### Command System Components

```mermaid
classDiagram
    class "minibuffer.IAction" {
        <<interface>>
        Run(app, args)
        OfferCompletion()
        Arguments(toks, app)
    }
    
    class "minibuffer.IArg" {
        <<interface>>
        OfferCompletion()
        Completions()
    }
    
    class "Command Types" {
        setCommand
        readCommand
        recentsCommand
        filterCommand
        themeCommand
        profileCommand
        mapCommand
        unmapCommand
        helpCommand
    }
    
    class "Argument Types" {
        substrArg
        unhelpfulArg
        fileArg
        recentsArg
        filterArg
        themeArg
        profileArg
    }
    
    "minibuffer.IAction" <|-- "Command Types" : implements
    "minibuffer.IArg" <|-- "Argument Types" : implements
    "Command Types" --> "Argument Types" : uses
```

The command system consists of:
- **IAction Interface**: Defines the behavior for command execution and argument completion
- **IArg Interface**: Provides completion functionality for command arguments
- **Command Implementations**: Specific commands like set, read, filter, etc.
- **Argument Implementations**: Specialized argument handlers for different data types

Sources: [ui/lastline.go:29-67](), [ui/lastline.go:69-143](), [ui/lastline.go:159-891]()

### Command Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant MinibufferWidget
    participant CommandHandler
    participant ArgumentHandler
    participant SystemAction
    
    User->>MinibufferWidget: Enter command
    MinibufferWidget->>CommandHandler: Parse command
    CommandHandler->>ArgumentHandler: Request completions
    ArgumentHandler-->>CommandHandler: Provide completions
    CommandHandler-->>MinibufferWidget: Display completions
    User->>MinibufferWidget: Select or refine command
    MinibufferWidget->>CommandHandler: Execute command
    CommandHandler->>SystemAction: Invoke action
    SystemAction-->>User: Display result
```

This diagram illustrates how user input is processed through the minibuffer system:
1. User enters a command in the minibuffer
2. The command is parsed and matched to a handler
3. Arguments are validated and completions offered
4. The command is executed with the provided arguments
5. Results are displayed to the user

Sources: [ui/lastline.go:40-53](), [ui/lastline.go:360-467]()

## Available Commands

### Set Command

The `set` command allows changing various application settings:

| Setting | Description | Values |
|---------|-------------|--------|
| auto-scroll | Toggle automatic scrolling to newest packets | on/off |
| copy-command-timeout | Set timeout for copy operations | seconds (integer) |
| dark-mode | Toggle dark mode | on/off |
| disable-shark-fin | Disable the shark fin animation | true/false |
| packet-colors | Toggle colored packet display | on/off |
| suppress-tshark-errors | Hide tshark error messages | on/off |
| term | Set terminal type | terminal string |
| pager | Set the pager program | program name |
| noterm | Unset the terminal type | - |
| nopager | Unset the pager | - |

**Examples:**
```
:set auto-scroll on
:set packet-colors off
:set pager less
:set nopager
```

Sources: [ui/lastline.go:115-130](), [ui/lastline.go:360-467]()

### Read Command

The `read` command loads a pcap file for analysis:

**Syntax:** `:read <filename>`

The command supports file path completion based on the current directory.

**Example:**
```
:read captures/http.pcap
```

Sources: [ui/lastline.go:469-503]()

### Recents Command

The `recents` command opens a recently used pcap file:

**Syntax:** `:recents <filename>`

The command provides completion based on the list of recently opened files.

**Example:**
```
:recents http_session.pcap
```

Sources: [ui/lastline.go:507-539]()

### Filter Command

The `filter` command sets the display filter in the main UI:

**Syntax:** `:filter <expression>`

The command offers completion based on recent filter expressions.

**Example:**
```
:filter http.request
```

Sources: [ui/lastline.go:543-579]()

### Theme Command

The `theme` command changes the UI theme:

**Syntax:** `:theme <theme-name>`

The command provides completion based on available themes for the current terminal color mode (16, 256, or truecolor).

**Example:**
```
:theme dark
```

Sources: [ui/lastline.go:583-628]()

### Profile Commands

The profile commands allow management of termshark profiles:

| Subcommand | Description |
|------------|-------------|
| create | Create a new profile |
| use | Switch to an existing profile |
| delete | Remove a profile |
| link | Link to a Wireshark profile |
| unlink | Remove Wireshark profile link |

**Examples:**
```
:profile create
:profile use work
:profile delete old-profile
:profile link Default
:profile unlink
```

The `profile create` subcommand opens a dialog for creating a new profile, while other subcommands offer completion based on available profiles.

Sources: [ui/lastline.go:632-763](), [ui/newprofile.go:32-271]()

### Map Commands

The map commands allow customizing key mappings:

**Syntax:** 
- `:map <from-key> <to-keys>` - Create a key mapping
- `:unmap <key>` - Remove a key mapping

**Examples:**
```
:map j Down
:map k Up
:unmap j
```

Executing `:map` without arguments opens a dialog displaying current key mappings.

Sources: [ui/lastline.go:767-851]()

### Help Command

The `help` command displays help information:

**Syntax:** `:help [topic]`

Available topics:
- cmdline - Command line help
- map - Key mapping help
- set - Configuration help
- vim - Vim key navigation help

Without a topic, general UI help is displayed.

**Example:**
```
:help set
```

Sources: [ui/lastline.go:855-891]()

## Command Argument Completion

The minibuffer provides context-sensitive argument completion to assist users in entering valid arguments for commands.

### Completion Types

```mermaid
flowchart TD
    Input["User Input"] --> CommandParser["Command Parser"]
    CommandParser --> CommandType{"Command Type?"}
    
    CommandType -->|"set"| SetCompletion["Set Completion"]
    CommandType -->|"read"| FileCompletion["File Completion"]
    CommandType -->|"recents"| RecentsCompletion["Recents Completion"]
    CommandType -->|"filter"| FilterCompletion["Filter Completion"]
    CommandType -->|"theme"| ThemeCompletion["Theme Completion"]
    CommandType -->|"profile"| ProfileCompletion["Profile Completion"]
    CommandType -->|"help"| HelpCompletion["Help Topic Completion"]
    
    SetCompletion --> CompletionDisplay["Display Completions"]
    FileCompletion --> CompletionDisplay
    RecentsCompletion --> CompletionDisplay
    FilterCompletion --> CompletionDisplay
    ThemeCompletion --> CompletionDisplay
    ProfileCompletion --> CompletionDisplay
    HelpCompletion --> CompletionDisplay
    
    CompletionDisplay --> UserSelection["User Selection"]
    UserSelection --> ExecuteCommand["Execute Command"]
```

Different command types use specialized completion handlers:
- `fileArg`: Completes file paths in the file system
- `recentsArg`: Offers recently opened files
- `filterArg`: Suggests recent display filters
- `themeArg`: Lists available themes for the current terminal
- `profileArg`: Shows available profile names
- `substrArg`: Generic substring matching for enum types (boolean, on/off)

Sources: [ui/lastline.go:69-313](), [ui/lastline.go:440-467]()

## Configuration Integration

The minibuffer commands work closely with the profile configuration system to store and retrieve settings.

### Profile Storage and Access

Commands like `set` write settings to the current profile configuration, while commands like `profile use` switch between profiles. The configuration is managed through the `profiles` package, which provides functions to access and modify configuration values.

| Configuration Operation | Profile Function |
|------------------------|------------------|
| Read string value | `profiles.ConfString()` |
| Read boolean value | `profiles.ConfBool()` |
| Read integer value | `profiles.ConfInt()` |
| Read string slice | `profiles.ConfStringSlice()` |
| Write value | `profiles.SetConf()` |
| Delete value | `profiles.DeleteConf()` |

Settings changed via minibuffer commands persist across application restarts because they are written to configuration files.

Sources: [configs/profiles/profiles.go:29-326](), [ui/lastline.go:360-467]()

## UI Integration

The minibuffer commands integrate with the termshark UI to provide user feedback and interactive components.

### Command Result Rendering

Commands display results through:
- Message dialogs for confirmations and errors
- UI updates for visual settings (theme, colors)
- Modal dialogs for complex operations like profile creation

For operations that require confirmation or additional input, such as profile deletion or creation, the system uses dialog widgets to gather user input.

Sources: [ui/lastline.go:412-433](), [ui/newprofile.go:58-271]()

## Best Practices

### Effective Use of the Minibuffer

1. **Use tab completion**: Most commands offer completion - press Tab to see available options
2. **Quick access to recent files**: Use `:recents` to quickly open previously viewed files
3. **Customize terminal experience**: Use `:set term` and theme commands to optimize the terminal display
4. **Create specialized profiles**: Use `:profile create` to make context-specific configurations
5. **Learn keyboard shortcuts**: Check `:help` to learn keyboard shortcuts and commands

### Troubleshooting

1. If commands don't take effect, ensure you're using the correct syntax
2. For profile issues, check if you're using the intended profile with `:profile use`
3. Check the terminal capabilities for theme issues (some terminals don't support all colors)
4. Use `:set suppress-tshark-errors off` to see underlying tshark errors

---

# Page: Theming

# Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/statik/statik.go](assets/statik/statik.go)
- [assets/themes/base16-256.toml](assets/themes/base16-256.toml)
- [assets/themes/default-16.toml](assets/themes/default-16.toml)
- [assets/themes/default-256.toml](assets/themes/default-256.toml)
- [assets/themes/default-8.toml](assets/themes/default-8.toml)
- [assets/themes/dracula-256.toml](assets/themes/dracula-256.toml)
- [assets/themes/solarized-256.toml](assets/themes/solarized-256.toml)
- [ui/palette.go](ui/palette.go)
- [widgets/minibuffer/minibuffer.go](widgets/minibuffer/minibuffer.go)

</details>



This document explains how to customize the appearance of Termshark's terminal user interface through its theming system. Termshark supports multiple built-in themes and allows users to create custom themes to match their preferences.

## Overview of Termshark's Theming System

Termshark uses a theming system based on TOML configuration files to define colors and styles for various UI elements. The system supports both dark and light modes, as well as different color depths (8, 16, and 256 colors) to accommodate various terminal capabilities.

```mermaid
flowchart TD
    subgraph "Theme Configuration"
        ThemeFiles["Theme TOML Files"]
        ConfigSystem["Configuration System"]
    end

    subgraph "Theme Processing"
        ThemeLoader["Theme Loader"]
        PaletteGenerator["Palette Generator"]
    end

    subgraph "UI Application"
        Palette["Color Palettes"]
        UIComponents["UI Components"]
    end

    ThemeFiles --> ThemeLoader
    ConfigSystem --> ThemeLoader
    ThemeLoader --> PaletteGenerator
    PaletteGenerator --> Palette
    Palette --> UIComponents

    classDef component fill:white,stroke:#333,stroke-width:1px;
    class ThemeFiles,ConfigSystem,ThemeLoader,PaletteGenerator,Palette,UIComponents component;
```

Sources: [ui/palette.go:16-117](), [assets/statik/statik.go:10-14]()

## Theme File Structure

Termshark theme files follow a consistent structure composed of color definitions and UI element style mappings.

```mermaid
flowchart TD
    subgraph "TOML Theme File"
        BaseColors["Base Color Definitions"]
        DarkTheme["Dark Mode Styles"]
        LightTheme["Light Mode Styles"]
    end

    BaseColors --> DarkTheme
    BaseColors --> LightTheme

    subgraph "UI Element Examples"
        button["button"]
        button_focus["button-focus"]
        dialog["dialog"]
        progress["progress-default"]
        list_focus["packet-list-row-focus"]
    end

    DarkTheme --- UI
    LightTheme --- UI
    
    UI[("UI Element to\nColor Mapping")] --- button
    UI --- button_focus
    UI --- dialog
    UI --- progress
    UI --- list_focus
```

Sources: [assets/themes/default-256.toml:1-105](), [assets/themes/dracula-256.toml:1-105]()

### Color Definition Section

Each theme defines a set of base colors under a namespace (e.g., `[default]`, `[dracula]`, `[solarized]`). These colors are referenced in the UI element style mappings.

```
[default]
  black = "#000000"
  gray02 = "#464752"
  gray03 = "#565761"
  gray04 = "#969692"
  gray05 = "#ccccc7"
  white = "#ffffff"
  red = "#ff0000"
  ...
```

### UI Element Style Mappings

Each theme contains two sections for UI element styles:
- `[dark]`: Style mappings for dark mode
- `[light]`: Style mappings for light mode

Each UI element is mapped to a pair of colors in the format `[foreground, background]`:

```
[dark]
  button = ["default.black","default.gray04"]
  button-focus = ["default.white","default.magenta"]
  dialog = ["default.black","default.yellow"]
  ...
```

Sources: [assets/themes/default-256.toml:21-62](), [assets/themes/default-256.toml:64-105]()

## Built-in Themes

Termshark includes several built-in themes to suit different preferences and terminal capabilities:

| Theme | Description | Color Depth |
|-------|-------------|-------------|
| Default | The standard Termshark theme | 8, 16, 256 colors |
| Dracula | Dark theme based on the popular Dracula color scheme | 256 colors |
| Solarized | Theme based on the Solarized color scheme | 256 colors |
| Base16 | Theme compatible with Base16 terminal colors | 256 colors |

Sources: [assets/themes/default-256.toml](), [assets/themes/dracula-256.toml](), [assets/themes/solarized-256.toml](), [assets/themes/base16-256.toml]()

## How Themes Are Applied

Termshark loads theme definitions and applies them to UI elements through a palette system. The `ui/palette.go` file defines two main palettes:

1. `RegularPalette` (for light mode)
2. `DarkModePalette` (for dark mode)

The `SetupColors()` function initializes these palettes by mapping UI element names to color definitions from the theme files.

```mermaid
flowchart LR
    subgraph "Theme Loading"
        ThemeFile["Theme TOML File"]
        ThemeConfig["Theme Configuration"]
    end

    subgraph "Palette Generation"
        SetupColors["SetupColors()"]
        RegularPalette["RegularPalette"]
        DarkModePalette["DarkModePalette"]
        TomlCol["tomlCol()"]
    end

    subgraph "UI Application"
        UIWidget["UI Widget"]
        PaletteRef["gowid.MakePaletteRef()"]
        WidgetDisplay["Widget Display"]
    end

    ThemeFile --> ThemeConfig
    ThemeConfig --> SetupColors
    SetupColors --> TomlCol
    TomlCol --> RegularPalette
    TomlCol --> DarkModePalette
    RegularPalette --> PaletteRef
    DarkModePalette --> PaletteRef
    UIWidget --> PaletteRef
    PaletteRef --> WidgetDisplay
```

Sources: [ui/palette.go:23-117](), [widgets/minibuffer/minibuffer.go:176-178]()

### UI Element Theme Referencing

UI components reference named palette entries using `gowid.MakePaletteRef()`. For example, in the minibuffer widget:

```
BackgroundStyle: gowid.MakePaletteRef("cmdline"),
ButtonStyle:     gowid.MakePaletteRef("cmdline-button"),
BorderStyle:     gowid.MakePaletteRef("cmdline-border"),
```

This connects UI elements to the named theme entries defined in the theme files.

Sources: [widgets/minibuffer/minibuffer.go:176-178]()

## Themeable UI Elements

Termshark allows theming for numerous UI elements, as can be seen in the theme files. Some key themeable elements include:

| Element Category | Examples |
|------------------|----------|
| General UI | default, title, button, dialog |
| Packet Display | packet-list-row-focus, packet-list-cell-selected, packet-struct-focus |
| Hex View | hex-byte-selected, hex-field-unselected, hex-layer-selected |
| Filter Bar | filter-valid, filter-invalid, filter-menu |
| Stream View | stream-client, stream-server, stream-match |
| Misc | progress-spinner, copy-mode, cmdline |

Sources: [assets/themes/default-256.toml:21-62](), [ui/palette.go:28-67]()

## Creating Custom Themes

To create a custom theme for Termshark:

1. Start by copying one of the existing theme files as a template
2. Modify the color definitions and UI element style mappings
3. Place your custom theme file in the appropriate location (see below)

### Theme File Location

Termshark looks for theme files in the following locations:

- Embedded themes (built-in)
- User configuration directory:
  - Linux: ~/.config/termshark/themes/
  - macOS: ~/Library/Application Support/termshark/themes/
  - Windows: %APPDATA%\termshark\themes\

### Example Theme Structure

A minimal custom theme should follow this structure:

```
[mytheme]
  black = "#000000"
  white = "#ffffff"
  red = "#ff0000"
  # ... other base colors

[dark]
  default = ["mytheme.white", "mytheme.black"]
  title = ["mytheme.red", "unused"]
  # ... other UI element styles

[light]
  default = ["mytheme.black", "mytheme.white"]
  title = ["mytheme.red", "unused"]
  # ... other UI element styles
```

## Theme Selection

You can select a theme in Termshark using the minibuffer command interface:

1. Press `:` to open the minibuffer
2. Type `set theme <theme-name>` to change the theme
3. Press Enter to apply

Alternatively, you can set the default theme in your Termshark configuration file.

## Terminal Color Support

Termshark automatically selects the appropriate theme based on your terminal's color capabilities:

- 256-color terminals: Uses full color themes (default-256.toml, dracula-256.toml, etc.)
- 16-color terminals: Falls back to the 16-color theme (default-16.toml)
- 8-color terminals: Uses the basic 8-color theme (default-8.toml)

The theme files for different color depths have slight variations to ensure optimal display across different terminal types.

Sources: [assets/themes/default-8.toml](), [assets/themes/default-16.toml](), [assets/themes/default-256.toml]()

## Dark and Light Mode

Termshark supports both dark and light modes. You can switch between them using the minibuffer command:

1. Press `:` to open the minibuffer
2. Type `set dark-mode on` or `set dark-mode off`
3. Press Enter to apply

The theme system maintains separate style definitions for dark and light modes, allowing for optimized visibility in different lighting conditions.

Sources: [ui/palette.go:19-21](), [ui/palette.go:28-67](), [ui/palette.go:74-114]()

---

# Page: Packet Analysis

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

# Page: Packet Capture and Display

# Packet Capture and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/termshark/termshark.go](cmd/termshark/termshark.go)
- [ui/psmlcols.go](ui/psmlcols.go)
- [ui/psmlcolsmodel.go](ui/psmlcolsmodel.go)
- [ui/ui.go](ui/ui.go)
- [utils.go](utils.go)
- [utils_test.go](utils_test.go)

</details>



This document describes how termshark captures packets from various sources and displays them in the terminal interface. It covers the packet capture process, the underlying data formats, and how packets are rendered in the user interface.

## Packet Capture Sources

Termshark can capture packets from various sources, including pcap files, live network interfaces, pipes, and named FIFOs. The source is determined by command-line arguments passed to termshark.

```mermaid
graph TD
    User[User] -->|"specifies source"| TermShark["termshark"]
    
    subgraph "Packet Sources"
        FileSource["FileSource"]
        InterfaceSource["InterfaceSource"]
        PipeSource["PipeSource"]
        FifoSource["FifoSource"]
        TempFileSource["TemporaryFileSource"]
    end
    
    TermShark --> FileSource
    TermShark --> InterfaceSource
    TermShark --> PipeSource
    TermShark --> FifoSource
    TermShark --> TempFileSource
    
    FileSource -->|"reads from"| PcapFile["PCAP File"]
    InterfaceSource -->|"captures from"| NetworkIf["Network Interface"]
    PipeSource -->|"reads from"| StdinPipe["stdin"]
    FifoSource -->|"reads from"| NamedPipe["Named Pipe"]
    TempFileSource -->|"reads from"| TempFile["Temporary File"]
    
    NetworkIf --> Dumpcap["dumpcap"]
    Dumpcap -->|"writes to"| TempPcap["Temporary PCAP"]
    
    PcapFile --> TShark["tshark"]
    TempPcap --> TShark
    StdinPipe --> TShark
    NamedPipe --> TShark
    TempFile --> TShark
```

Sources: [cmd/termshark/termshark.go:335-466]()

The capture source handling is implemented in the main function of termshark. The program parses command line arguments to determine the packet source and constructs the appropriate `IPacketSource` implementation:

| Source Type | Description | Implementation | Command-line Flag |
|-------------|-------------|----------------|-------------------|
| File | PCAP file on disk | `pcap.FileSource` | `-r filename` |
| Interface | Live network interface | `pcap.InterfaceSource` | `-i interface` |
| Pipe | Standard input pipe | `pcap.PipeSource` | `-r -` |
| FIFO | Named pipe | `pcap.FifoSource` | `-r fifo` or `-i fifo` |
| Temporary | Temporary file (e.g., from Android) | `pcap.TemporaryFileSource` | (used internally) |

When capturing from a live network interface, termshark uses `dumpcap` (configurable via `main.dumpcap` setting) to write packets to a temporary file, which is then processed using `tshark`.

## Packet Processing Pipeline

Once the source is determined, termshark establishes a packet processing pipeline to convert raw packet data into formats suitable for display.

```mermaid
sequenceDiagram
    participant User
    participant Main as "Main Program"
    participant Loader as "PacketLoader"
    participant TShark as "tshark"
    participant UI as "UI Components"
    
    User->>Main: Start termshark with source
    Main->>Loader: Initialize with source
    
    Loader->>TShark: Start PSML process
    TShark-->>Loader: Return PSML data
    Loader->>UI: Update packet list
    
    User->>UI: Select packet
    UI->>Loader: Request packet details
    
    Loader->>TShark: Start PDML process for packet
    TShark-->>Loader: Return PDML data
    Loader->>UI: Update packet details
    
    Loader->>TShark: Request raw bytes
    TShark-->>Loader: Return raw bytes
    Loader->>UI: Update hex view
```

Sources: [cmd/termshark/termshark.go:880-888](), [ui/ui.go:258-256]()

Termshark uses three separate formats to represent packet data:

1. **PSML** (Packet Summary Markup Language): A lightweight XML format used for the packet list. Each packet is represented by a summary row with configurable columns.

2. **PDML** (Packet Details Markup Language): A detailed XML format describing the complete structure of each packet, used for the packet details view.

3. **Raw Bytes**: The actual binary content of the packet, used for the hex dump view.

The packet loader (`pcap.PacketLoader`) manages three separate processes:

1. **PSML Loader**: Loads summary information for all packets.
2. **PDML Loader**: Loads detailed information for packets on demand.
3. **PCAP Loader**: Loads the raw bytes of packets on demand.

Each loader spawns a separate `tshark` process with different arguments to generate the required data format.

## Display Components

Termshark's UI consists of three main views for displaying packet data:

```mermaid
graph TD
    subgraph "Terminal UI"
        MainView["Main View"]
        
        subgraph "Packet Views"
            PacketListView["Packet List View"]
            PacketDetailsView["Packet Details View"]
            PacketHexView["Packet Hex View"]
        end
        
        FilterBar["Filter Bar"]
    end
    
    MainView --> FilterBar
    MainView --> PacketListView
    MainView --> PacketDetailsView
    MainView --> PacketHexView
    
    PacketListView -->|"displays"| PSMLData["PSML Data"]
    PacketDetailsView -->|"displays"| PDMLData["PDML Data"]
    PacketHexView -->|"displays"| RawBytes["Raw Bytes"]
    
    PSMLData -->|"from"| PSMLLoader["PSML Loader"]
    PDMLData -->|"from"| PDMLLoader["PDML Loader"]
    RawBytes -->|"from"| PcapLoader["PCAP Loader"]
    
    PSMLLoader -->|"uses"| TShark["tshark -T psml"]
    PDMLLoader -->|"uses"| TShark2["tshark -T pdml"]
    PcapLoader -->|"uses"| TShark3["tshark -r"]
```

Sources: [ui/ui.go:95-149]()

### Packet List View

The packet list view displays summary information for all packets. It's implemented as a table with configurable columns based on PSML data.

The columns in the packet list are configurable through the columns dialog (accessible via the 'Columns' menu). The configuration is managed by the `psmlColumnsModel` in [ui/psmlcolsmodel.go]().

Termshark supports both standard columns (such as number, time, source, destination) and custom columns. Custom columns are created using Wireshark display filters.

### Packet Details View

The packet details view shows a tree representation of the selected packet's structure based on PDML data. It's implemented using a custom tree widget that allows expanding and collapsing nodes.

When a node is selected in the tree, termshark highlights the corresponding bytes in the hex view and provides context menus for applying filters based on the field.

The widget is managed by `curPacketStructWidget`, a `copymodetree.Widget` that wraps a `pdmltree.Model` representing the packet's structure.

### Packet Hex View

The packet hex view displays the raw bytes of the selected packet in hexadecimal format. It's implemented using a `hexdumper2.Widget` that shows both hex and ASCII representations.

When a field is selected in the details view, the corresponding bytes are highlighted in the hex view, and vice versa. This synchronization is handled by callbacks that update both views when selections change.

## Packet Loading and Caching

Termshark implements a sophisticated caching mechanism to efficiently handle large capture files.

```mermaid
graph TD
    subgraph "Packet Sources"
        PcapFile["PCAP File"]
        LiveCapture["Live Capture"]
    end
    
    subgraph "Processing"
        TSharkPSML["tshark -T psml"]
        TSharkPDML["tshark -T pdml"]
        TSharkRaw["tshark -r"]
    end
    
    subgraph "Cache"
        PSMLCache["PSML Cache"]
        PDMLCache["PDML Cache (LRU)"]
        RawCache["Raw Bytes Cache (LRU)"]
    end
    
    subgraph "UI Views"
        ListView["Packet List View"]
        DetailsView["Packet Details View"]
        HexView["Packet Hex View"]
    end
    
    PcapFile --> TSharkPSML
    PcapFile --> TSharkPDML
    PcapFile --> TSharkRaw
    
    LiveCapture --> DumpcapProc["dumpcap"]
    DumpcapProc --> TempFile["Temporary File"]
    TempFile --> TSharkPSML
    TempFile --> TSharkPDML
    TempFile --> TSharkRaw
    
    TSharkPSML --> PSMLCache
    TSharkPDML --> PDMLCache
    TSharkRaw --> RawCache
    
    PSMLCache --> ListView
    PDMLCache --> DetailsView
    RawCache --> HexView
```

Sources: [cmd/termshark/termshark.go:784-781](), [ui/ui.go:689-697]()

Termshark uses different caching strategies for different types of data:

1. **PSML Cache**: Contains summary information for all packets. This is loaded completely when opening a capture file.

2. **PDML Cache**: Contains detailed information for packets. This is an LRU (Least Recently Used) cache that loads packet details on demand and evicts less recently used entries when the cache size limit is reached.

3. **Raw Bytes Cache**: Contains the raw bytes of packets. This is also an LRU cache that loads packet bytes on demand.

The cache sizes are configurable through settings:
- `main.pcap-cache-size`: Controls the number of packets to keep in memory (default: 64)
- `main.pcap-bundle-size`: Controls how many packets to load at once (default: 1000)

## Filtering and Search

Termshark provides robust filtering capabilities using Wireshark's display filter syntax.

```mermaid
graph TD
    User[User] -->|"enters"| FilterBar["Filter Bar"]
    
    FilterBar -->|"validates"| FilterValidator["Filter Validator"]
    
    FilterValidator -->|"invalid"| ErrorMessage["Error Message"]
    FilterValidator -->|"valid"| TShark["tshark"]
    
    TShark -->|"applies filter"| PSMLProcess["PSML Process"]
    TShark -->|"applies filter"| PDMLProcess["PDML Process"]
    
    PSMLProcess --> PSMLData["PSML Data"]
    PDMLData["PDML Data"] <-- PDMLProcess
    
    PSMLData -->|"updates"| PacketList["Packet List"]
    PDMLData -->|"updates"| PacketDetails["Packet Details"]
```

Sources: [cmd/termshark/termshark.go:906-984](), [ui/ui.go:207-214]()

The filter bar allows users to enter Wireshark display filters. When a filter is entered, termshark:

1. Validates the filter using tshark to ensure it's valid
2. If valid, restarts the packet loading process with the filter applied
3. Updates the display with the filtered packets

Termshark also supports searching within packet details through the search widget, which allows finding specific content in the packet details view.

## Column Configuration

A key aspect of the packet display is the ability to customize the columns shown in the packet list view.

```mermaid
graph TD
    subgraph "Column Configuration"
        ColsModel["psmlColumnsModel"]
        
        StandardCols["Standard Columns"]
        CustomCols["Custom Columns"]
        
        WiresharkConfig["Wireshark Configuration"]
        DefaultConfig["Default Configuration"]
        PreviousConfig["Previous Configuration"]
    end
    
    ColsModel --> StandardCols
    ColsModel --> CustomCols
    
    WiresharkConfig -->|"import from"| ColsModel
    DefaultConfig -->|"restore"| ColsModel
    PreviousConfig -->|"restore"| ColsModel
    
    ColsModel -->|"configures"| PSMLFormat["PSML Format"]
    PSMLFormat -->|"determines"| PacketListColumns["Packet List Columns"]
```

Sources: [ui/psmlcolsmodel.go:36-93](), [ui/psmlcols.go:167-350]()

Termshark allows you to customize the columns displayed in the packet list through the columns dialog. You can:

1. Add, remove, and reorder columns
2. Configure which standard fields to display (time, source, destination, etc.)
3. Create custom columns based on display filters
4. Import column configurations from Wireshark
5. Save and restore different column configurations

Custom columns are particularly powerful as they allow you to extract and display specific fields from packets using Wireshark's display filter syntax.

## Conclusion

Termshark's packet capture and display system is built on top of Wireshark's powerful tools (`tshark` and `dumpcap`), providing a terminal-based interface with similar capabilities. The system efficiently handles various packet sources, processes packets into different formats for display, and provides extensive customization options for viewing and filtering packet data.

The three-view interface (list, details, hex) provides a comprehensive way to examine network traffic, while the caching mechanisms ensure good performance even with large capture files.

---

# Page: Stream Reassembly

# Stream Reassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/summary/summary.go](pkg/summary/summary.go)
- [ui/convsui.go](ui/convsui.go)
- [ui/convsui_test.go](ui/convsui_test.go)
- [ui/filterconvs.go](ui/filterconvs.go)
- [ui/menuutil/menu.go](ui/menuutil/menu.go)
- [ui/prochandlers.go](ui/prochandlers.go)
- [ui/streamui.go](ui/streamui.go)
- [widgets/streamwidget/streamwidget.go](widgets/streamwidget/streamwidget.go)
- [widgets/utils.go](widgets/utils.go)

</details>



Stream reassembly is a critical feature in termshark that reconstructs TCP and UDP streams from individual network packets. This functionality allows users to view the complete data exchange between network endpoints, providing context that is difficult to see when viewing packets individually. This document explains how stream reassembly is implemented in termshark, including the key components, processes, and user interface.

## Overview

In network protocol analysis, stream reassembly refers to the process of reconstructing higher-level protocol streams (like HTTP, FTP, or raw TCP/UDP data) from individual packets. Termshark's stream reassembly leverages tshark's "follow stream" capability to provide this functionality with a user-friendly terminal interface.

Key capabilities of termshark's stream reassembly include:
- Support for both TCP and UDP protocols
- Multiple display formats (Hex, ASCII, Raw)
- Filtering options (entire conversation, client-only, or server-only)
- Stream searching with regular expression support
- Packet correlation (clicking on stream data to view the corresponding packet)

Sources: [ui/streamui.go:80-161](), [widgets/streamwidget/streamwidget.go:5-9]()

## Stream Reassembly Architecture

The stream reassembly feature in termshark consists of several interconnected components that work together to load, process, and display stream data.

```mermaid
graph TD
    User["User"] -->|"selects packet & activates"| StreamReassembly["Stream Reassembly"]
    
    subgraph "Stream Reassembly Components"
        StreamReassembly -->|"initiates"| StreamLoader["StreamLoader"]
        StreamLoader -->|"executes"| Tshark["tshark"]
        Tshark -->|"generates stream data"| StreamParseHandler["streamParseHandler"]
        StreamParseHandler -->|"processes chunks"| StreamWidget["StreamWidget"]
        StreamWidget -->|"displays in"| UI["Stream UI"]
    end
    
    subgraph "Data Storage"
        StreamWidget -.->|"stored in"| WidgetCache["streamWidgets LRU Cache"]
        WidgetCache -.->|"retrieved from"| StreamWidget
    end
    
    UI -->|"interacts with"| User
```

**Stream Reassembly Component Diagram**

Sources: [ui/streamui.go:42-43](), [ui/streamui.go:19-26](), [ui/streamui.go:166-187]()

### Key Components

1. **StreamLoader**: Main controller for loading stream data from tshark
   - Located in `ui/streamui.go`
   - Executes tshark commands to generate stream data
   - Manages the stream loading process

2. **streamParseHandler**: Processes stream data as it arrives
   - Located in `ui/streamui.go`
   - Handles tshark output in real-time
   - Organizes data into client and server chunks
   - Updates the UI as chunks become available

3. **StreamWidget**: Displays reassembled stream data
   - Located in `widgets/streamwidget/streamwidget.go`
   - Renders stream data in different formats
   - Provides navigation and search functionality
   - Handles user interactions

4. **Widget Cache**: Stores previously viewed streams
   - Uses LRU cache to maintain recently viewed streams
   - Allows quick access to previously analyzed streams
   - Configurable size limit

Sources: [ui/streamui.go:35-42](), [ui/streamui.go:166-180](), [widgets/streamwidget/streamwidget.go:107-131]()

## Stream Reassembly Process

The stream reassembly process follows a defined flow from initiation to display and interaction.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Termshark UI"
    participant SRF as "startStreamReassembly()"
    participant SL as "StreamLoader"
    participant Tshark
    participant SPH as "streamParseHandler"
    participant SW as "StreamWidget"
    
    User->>UI: Select packet & activate stream reassembly
    UI->>SRF: Call startStreamReassembly()
    SRF->>SRF: Extract stream index from packet
    
    alt Stream already cached
        SRF->>SW: Retrieve cached widget
        SW->>UI: Open stream UI
    else Stream not cached
        SRF->>SW: Create new stream widget
        SRF->>SL: Start stream load
        SL->>Tshark: Execute follow stream command
        Tshark-->>SPH: Stream data (chunks)
        SPH->>SW: Process chunks
        SPH->>UI: Update UI with new data
    end
    
    SW->>UI: Display stream data
    User->>UI: Interact with stream view
```

**Stream Reassembly Process Flow**

Sources: [ui/streamui.go:80-161](), [ui/streamui.go:188-211](), [ui/streamui.go:275-313]()

### 1. Initiation

Stream reassembly begins when a user selects a TCP or UDP packet and activates the feature. The `startStreamReassembly` function:

1. Extracts the stream index from the selected packet
2. Checks if the stream is supported (TCP or UDP)
3. Constructs a display filter for the stream
4. Checks if the stream data is already cached
5. Creates or retrieves the stream widget

Sources: [ui/streamui.go:80-104]()

### 2. Loading Stream Data

If the stream is not cached, termshark:

1. Creates a new stream widget
2. Initializes a new `StreamLoader`
3. Sets up a `streamParseHandler`
4. Executes tshark with follow stream parameters
5. Displays a "please wait" indicator

Sources: [ui/streamui.go:105-161]()

### 3. Processing Stream Chunks

As stream data arrives from tshark, the `streamParseHandler`:

1. Processes data chunks in batches
2. Determines the direction (client or server)
3. Updates stream statistics (packets, bytes, turns)
4. Adds chunks to the stream widget
5. Updates the UI to show new data

The handler maintains separate processing for:
- Stream headers (containing endpoint information)
- Stream chunks (containing actual data)
- Stream packet indices (mapping chunks to packets)

Sources: [ui/streamui.go:166-352](), [widgets/streamwidget/streamwidget.go:865-908]()

### 4. Displaying Stream Data

The stream widget displays the data with:

1. Visual distinction between client and server data
2. Formatting according to the selected display mode
3. Filtering according to the selected conversation view
4. Navigation and search capabilities

Sources: [widgets/streamwidget/streamwidget.go:737-751](), [widgets/streamwidget/streamwidget.go:1082-1188]()

## Data Structures

The stream reassembly implementation uses several key data structures to manage and display stream data.

```mermaid
classDiagram
    class streamKey {
        +Protocol proto
        +int idx
    }
    
    class Widget {
        +DisplayFormat displayAs
        +ConversationFilter selectedConv
        +Data data
        +streamStats stats
        +FollowHeader streamHeader
        +bool clickActive
        +AddChunkEntire(chunk)
        +UpdateChunkModel(format)
        +SetFocusOnChunksIfPossible()
    }
    
    class IChunk {
        +Direction() Direction
        +StreamData() []byte
    }
    
    class streamStats {
        +bool started
        +Direction lastTurn
        +int turns
        +int clientPackets
        +int clientBytes
        +int serverPackets
        +int serverBytes
    }
    
    class DisplayFormat {
        +Hex
        +Ascii
        +Raw
    }
    
    class ConversationFilter {
        +Entire
        +ClientOnly
        +ServerOnly
    }
    
    class Direction {
        +Client
        +Server
    }
    
    Widget o-- DisplayFormat
    Widget o-- ConversationFilter
    Widget o-- streamStats
    Widget "1" *-- "*" IChunk : contains
    streamKey "1" -- "1" Widget : identifies
    IChunk -- Direction
    streamStats -- Direction
```

**Stream Data Structure Diagram**

Sources: [ui/streamui.go:46-50](), [widgets/streamwidget/streamwidget.go:69-74](), [widgets/streamwidget/streamwidget.go:77-84](), [widgets/streamwidget/streamwidget.go:85-93]()

### Key Data Structures

1. **streamKey**: Identifies a specific stream
   ```go
   type streamKey struct {
       proto streams.Protocol // TCP or UDP
       idx   int             // Stream index
   }
   ```

2. **Widget**: Main widget for displaying stream data
   ```go
   type Widget struct {
       displayAs      DisplayFormat      // Hex, ASCII, Raw
       selectedConv   ConversationFilter // Entire, ClientOnly, ServerOnly
       stats          streamStats        // Track turns, packets, bytes
       streamHeader   streams.FollowHeader // Endpoint information
       // ... other fields
   }
   ```

3. **IChunk**: Interface representing a piece of stream data
   ```go
   type IChunk interface {
       Direction() Direction   // Client or Server
       StreamData() []byte     // Actual data
   }
   ```

4. **streamStats**: Tracks statistics about the stream
   ```go
   type streamStats struct {
       started       bool
       lastTurn      streams.Direction
       turns         int // Conversation direction changes
       clientPackets int
       clientBytes   int
       serverPackets int
       serverBytes   int
   }
   ```

Sources: [ui/streamui.go:46-50](), [widgets/streamwidget/streamwidget.go:107-131](), [widgets/streamwidget/streamwidget.go:85-93]()

## User Interface

The stream reassembly UI consists of several components organized to provide a comprehensive view of the reassembled data.

```mermaid
graph TD
    SW["Stream UI"] --> Header["Header View"]
    SW --> ChunkList["Stream Chunk List"]
    SW --> Footer1["Footer - Statistics & Search"]
    SW --> Divider["Divider"]
    SW --> Footer2["Footer - Controls"]
    
    ChunkList --> ClientChunks["Client Chunks (highlighted)"]
    ChunkList --> ServerChunks["Server Chunks (highlighted)"]
    
    Footer1 --> TurnStats["Turns/Packets Stats"]
    Footer1 --> Search["Search Box"]
    Footer1 --> SearchOptions["Search Options"]
    
    Footer2 --> ConvButton["Conversation Button"]
    Footer2 --> FormatRadio["Format Radio Buttons"]
    Footer2 --> FilterButton["Filter Stream Out Button"]
    
    ConvButton --> EntireConv["Entire Conversation"]
    ConvButton --> ClientOnly["Client Only"]
    ConvButton --> ServerOnly["Server Only"]
    
    FormatRadio --> HexFormat["Hex Format"]
    FormatRadio --> AsciiFormat["ASCII Format"]
    FormatRadio --> RawFormat["Raw Format"]
```

**Stream UI Components**

Sources: [widgets/streamwidget/streamwidget.go:199-235](), [widgets/streamwidget/streamwidget.go:580-642]()

### UI Components

1. **Header**: Displays stream information
   - Protocol (TCP or UDP)
   - Display filter
   - Capture device

2. **Chunk List**: Main display area for stream data
   - Client data highlighted in one color
   - Server data highlighted in another color
   - Formatted according to selected display mode
   - Clickable to jump to corresponding packet

3. **Footer - Statistics & Search**: 
   - Stream statistics (client packets, server packets, turns)
   - Search box for finding text in stream
   - Search options (regex, case-sensitive)

4. **Footer - Controls**:
   - Conversation filter button (entire, client, server)
   - Format radio buttons (hex, ASCII, raw)
   - "Filter Stream Out" button

Sources: [widgets/streamwidget/streamwidget.go:234-379](), [widgets/streamwidget/streamwidget.go:470-617]()

### Display Formats

Termshark supports three display formats for stream data:

| Format | Description | Implementation |
|--------|-------------|----------------|
| Hex | Hexadecimal representation with ASCII | Uses `format.HexDump()` to format data |
| ASCII | Printable ASCII characters (non-printable as dots) | Uses `format.MakePrintableStringWithNewlines()` |
| Raw | Raw hexadecimal values without formatting | Uses `format.MakeHexStream()` |

Sources: [widgets/streamwidget/streamwidget.go:737-751](), [widgets/streamwidget/streamwidget.go:972-1001](), [widgets/streamwidget/streamwidget.go:1003-1061]()

### Conversation Filters

Users can filter the stream view to focus on specific directions of the communication:

| Filter | Description |
|--------|-------------|
| Entire Conversation | Shows both client and server data |
| Client Only | Shows only data from client to server |
| Server Only | Shows only data from server to client |

The conversation menu displays byte counts for each direction, allowing users to quickly see the data volume in each direction.

Sources: [widgets/streamwidget/streamwidget.go:257-306](), [widgets/streamwidget/streamwidget.go:362-379]()

## Implementation Details

### Stream Data Caching

Termshark maintains an LRU (Least Recently Used) cache of stream widgets to efficiently handle repeated views of the same stream:

1. Cache is initialized with configurable size from user profile
2. Each stream widget is cached using its `streamKey` (protocol and index)
3. Cache is cleared when a new pcap file is loaded
4. Cached widgets store full stream data and state

This caching mechanism improves performance by avoiding redundant tshark executions and UI rebuilding.

Sources: [ui/streamui.go:356-366](), [ui/streamui.go:55-66]()

### Search Functionality

The stream view includes comprehensive search capabilities:

1. Supports plain text and regular expression searches
2. Options for case-sensitive matching
3. Highlights matching content
4. Navigates between multiple occurrences within the same chunk
5. Navigates between chunks containing matches

The search process:
1. Compiles the search pattern (plain text or regex)
2. Starts from current position in stream
3. Searches through chunks until a match is found
4. Highlights the match and updates the display
5. Allows navigation to next/previous matches

Sources: [widgets/streamwidget/streamwidget.go:470-547]()

### Correlation with Packet List

One of the most useful features is the ability to click on a stream chunk and jump to the corresponding packet in the packet list:

1. Each stream chunk tracks the packet number that contained it
2. When a chunk is clicked, the UI:
   - Identifies the corresponding packet number
   - Updates the packet list selection
   - Sets focus to the packet list
   - Displays a message confirming the selection

This allows users to easily move between the stream view and packet details for more in-depth analysis.

Sources: [widgets/streamwidget/streamwidget.go:780-813](), [ui/streamui.go:373-421]()

## Keyboard Navigation

The stream reassembly interface provides several keyboard shortcuts for efficient navigation:

| Key | Action |
|-----|--------|
| `q`, `Q`, `Esc` | Close stream view |
| `Tab` | Cycle focus through UI elements |
| `Shift+Tab` | Cycle focus backward |
| `/` | Focus on search box |
| Arrow keys | Navigate within stream content |
| Vim keys (`h`, `j`, `k`, `l`) | Navigate within stream content (if enabled) |
| Enter (in search box) | Find next match |

Sources: [ui/streamui.go:70-78](), [widgets/streamwidget/streamwidget.go:817-836]()

## Conclusion

Stream reassembly is a powerful feature in termshark that enhances network analysis capabilities by allowing users to view complete communication streams rather than just individual packets. The implementation leverages tshark's capabilities while providing a user-friendly terminal interface for navigating, searching, and analyzing stream data.

The modular design with separate components for loading, parsing, and displaying stream data allows for efficient processing and a responsive user interface, while the caching mechanism improves performance for frequently viewed streams.

---

# Page: Conversation Analysis

# Conversation Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/convsui.go](ui/convsui.go)
- [ui/convsui_test.go](ui/convsui_test.go)
- [ui/filterconvs.go](ui/filterconvs.go)
- [ui/menuutil/menu.go](ui/menuutil/menu.go)
- [widgets/streamwidget/streamwidget.go](widgets/streamwidget/streamwidget.go)
- [widgets/utils.go](widgets/utils.go)

</details>



## Purpose and Scope

Conversation Analysis in Termshark allows users to view statistical summaries of network traffic between endpoint pairs. This feature helps identify communication patterns, bandwidth usage, and can assist in troubleshooting network issues by showing aggregate statistics for different protocol layers. 

For analyzing reassembled content of individual streams, see [Stream Reassembly](#4.2) instead. Conversation Analysis focuses on statistical summaries rather than the actual packet content.

## Conversation View Components

The Conversations view presents network traffic statistics grouped by protocol layers, allowing users to view and filter by communication endpoints.

![Conversation Analysis UI Layout](conversation-layout.png)

```mermaid
graph TD
    subgraph "Conversations UI Components"
        ConvsHeader["Header (Title, Filter)"]
        ProtocolTabs["Protocol Tabs (Ethernet, IPv4, IPv6, TCP, UDP)"]
        ConvsTable["Conversation Table"]
        FilterOptions["Filter Options"]
        DisplayOptions["Display Options"]
    end

    User -->|"Opens"| ConvsUI["ConvsUiWidget"]
    ConvsUI -->|"Contains"| ConvsHeader
    ConvsUI -->|"Contains"| ProtocolTabs
    ConvsUI -->|"Contains"| ConvsTable
    ConvsUI -->|"Contains"| FilterOptions
    ConvsUI -->|"Contains"| DisplayOptions

    FilterOptions -->|"Contains"| PrepFilterBtn["Prep Filter Button"]
    FilterOptions -->|"Contains"| ApplyFilterBtn["Apply Filter Button"]
    
    DisplayOptions -->|"Contains"| NameResCheck["Name Resolution Checkbox"]
    DisplayOptions -->|"Contains"| FilterCheck["Limit to Filter Checkbox"]
    DisplayOptions -->|"Contains"| AbsTimeCheck["Absolute Time Checkbox"]

    PrepFilterBtn -->|"Opens"| FilterMenu["Filter Menu"]
    ApplyFilterBtn -->|"Opens"| FilterMenu
    FilterMenu -->|"Creates"| DisplayFilter["Display Filter"]
```

Sources: [ui/convsui.go:308-536](), [ui/convsui.go:574-607]()

## Protocol Conversation Tables

Termshark presents separate conversation tables for different protocol layers, each showing appropriate statistics for that protocol type.

### Available Protocol Views

```mermaid
graph LR
    subgraph "Protocol Conversation Types"
        Ethernet["Ethernet Conversations"]
        IPv4["IPv4 Conversations"]
        IPv6["IPv6 Conversations"]
        TCP["TCP Conversations"]
        UDP["UDP Conversations"]
    end

    User -->|"Selects"| ProtocolTabs
    ProtocolTabs -->|"Shows"| Ethernet
    ProtocolTabs -->|"Shows"| IPv4
    ProtocolTabs -->|"Shows"| IPv6
    ProtocolTabs -->|"Shows"| TCP
    ProtocolTabs -->|"Shows"| UDP

    Ethernet -->|"Displays"| MacTable["MAC Addresses Table"]
    IPv4 -->|"Displays"| IPv4Table["IPv4 Addresses Table"]
    IPv6 -->|"Displays"| IPv6Table["IPv6 Addresses Table"]
    TCP -->|"Displays"| TCPTable["TCP Endpoints with Ports"]
    UDP -->|"Displays"| UDPTable["UDP Endpoints with Ports"]
```

Sources: [ui/convsui.go:111-115](), [ui/convsui.go:375-389]()

### Table Column Details

Each conversation table includes protocol-specific columns:

| Protocol Type | Address Columns | Port Columns | Statistics |
|---------------|----------------|--------------|------------|
| Ethernet | Addr A, Addr B | None | Packets, Bytes, Packets A→B, Bytes A→B, Packets B→A, Bytes B→A, Start, Duration |
| IPv4/IPv6 | Addr A, Addr B | None | Packets, Bytes, Packets A→B, Bytes A→B, Packets B→A, Bytes B→A, Start, Duration |
| TCP/UDP | Addr A, Port A, Addr B, Port B | Yes | Packets, Bytes, Packets A→B, Bytes A→B, Packets B→A, Bytes B→A, Start, Duration |

Sources: [ui/convsui.go:861-938]()

## Data Loading and Handling

The Conversation Analysis feature extracts and organizes packet statistics from the captured traffic.

```mermaid
flowchart TD
    subgraph "Conversation Data Loading"
        Pcap["Pcap File or Interface Capture"]
        TsharkConvs["tshark -z conversation=..."]
        Parser["Conversation Parser"]
        ConvsModel["ConvsModel"]
        ConvsTable["Conversation Tables"]
    end

    Pcap -->|"Input to"| TsharkConvs
    TsharkConvs -->|"Output parsed by"| Parser
    Parser -->|"Populates"| ConvsModel
    ConvsModel -->|"Displayed in"| ConvsTable

    ConvsModel -->|"Implements"| IFilterBuilder["IFilterBuilder Interface"]
    IFilterBuilder -->|"Creates"| FilterStrings["Filter Strings"]
```

Sources: [ui/convsui.go:140-175](), [ui/convsui.go:546-568]()

### Implementation Details

The conversation data is loaded and managed through several key components:

1. **`ConvsUiWidget`** - Main widget for the conversation UI that handles user interactions and displays the data
2. **`ConvsModel`** - Stores conversation data and provides methods for generating filters
3. **`IFilterBuilder`** - Interface implemented by each protocol type to build protocol-specific filters

Sources: [ui/convsui.go:308-360](), [ui/convsui.go:140-175](), [ui/convsui.go:99-106]()

## Filtering Based on Conversations

A powerful feature of the Conversation Analysis is the ability to generate and apply display filters based on selected conversations.

### Filter Creation Process

```mermaid
sequenceDiagram
    participant User
    participant ConvsUI as "ConvsUiWidget"
    participant FilterMenu1 as "Filter Combinator Menu"
    participant FilterMenu2 as "Filter Direction Menu"
    participant DisplayFilter as "Display Filter Widget"

    User->>ConvsUI: Select conversation
    User->>ConvsUI: Click "Prep Filter" button
    ConvsUI->>FilterMenu1: Open filter menu
    User->>FilterMenu1: Select combinator (e.g., "Selected")
    FilterMenu1->>FilterMenu2: Open direction menu
    User->>FilterMenu2: Select direction (e.g., "A ↔ B")
    FilterMenu2->>ConvsUI: Generate filter expression
    ConvsUI->>DisplayFilter: Set filter value
    
    Note over DisplayFilter: Filter prepared but not applied
    
    alt Apply Filter Button Clicked
        User->>ConvsUI: Click "Apply Filter" button
        ConvsUI->>FilterMenu1: Same process as "Prep Filter"
        ConvsUI->>DisplayFilter: Set filter value
        ConvsUI->>DisplayFilter: Apply filter
        Note over DisplayFilter: Filter applied immediately
    end
```

Sources: [ui/convsui.go:454-495](), [ui/filterconvs.go:1-146]()

### Available Filter Combinators

The following filter combinators are available when creating filters from conversations:

| Combinator | Description | Example Result |
|------------|-------------|----------------|
| Selected | Use the selected conversation | `ip.addr == 192.168.1.1 && ip.addr == 192.168.1.2` |
| Not Selected | Exclude the selected conversation | `!(ip.addr == 192.168.1.1 && ip.addr == 192.168.1.2)` |
| ...and Selected | Add the selected conversation with AND | `existing_filter && (ip.addr == 192.168.1.1 && ip.addr == 192.168.1.2)` |
| ...or Selected | Add the selected conversation with OR | `existing_filter || (ip.addr == 192.168.1.1 && ip.addr == 192.168.1.2)` |
| ...and not Selected | Exclude the selected conversation with AND | `existing_filter && !(ip.addr == 192.168.1.1 && ip.addr == 192.168.1.2)` |
| ...or not Selected | Exclude the selected conversation with OR | `existing_filter || !(ip.addr == 192.168.1.1 && ip.addr == 192.168.1.2)` |

Sources: [ui/filterconvs.go:84-95](), [ui/convsui.go:690-720]()

### Available Filter Directions

The following filter directions are available when creating filters from conversations:

| Direction | Description | Example Result |
|-----------|-------------|----------------|
| A ↔ B | Traffic between A and B | `ip.addr == 192.168.1.1 && ip.addr == 192.168.1.2` |
| A → B | Traffic from A to B | `ip.src == 192.168.1.1 && ip.dst == 192.168.1.2` |
| B → A | Traffic from B to A | `ip.src == 192.168.1.2 && ip.dst == 192.168.1.1` |
| A ↔ Any | Any traffic involving A | `ip.addr == 192.168.1.1` |
| A → Any | Traffic from A to anywhere | `ip.src == 192.168.1.1` |
| Any → A | Traffic from anywhere to A | `ip.dst == 192.168.1.1` |
| Any ↔ B | Any traffic involving B | `ip.addr == 192.168.1.2` |
| Any → B | Traffic from anywhere to B | `ip.dst == 192.168.1.2` |
| B → Any | Traffic from B to anywhere | `ip.src == 192.168.1.2` |

Sources: [ui/filterconvs.go:111-134](), [ui/convsui.go:664-687]()

## Display Options

The Conversation Analysis view provides several display options:

1. **Name Resolution** - When enabled, converts addresses to hostnames where possible
2. **Limit to Filter** - When enabled, shows only conversations matching the current display filter
3. **Absolute Time** - When enabled, shows timestamps in absolute time instead of relative time

Sources: [ui/convsui.go:411-451]()

## Implementation Details

### Data Structure

The conversation display is structured as tabs with different protocol types, with each tab containing a table of conversations for that protocol. The implementation uses several key components:

1. **`ConvsUiWidget`** - Main widget that constructs and manages the conversation UI
2. **`oneConvWidget`** - Widget for each protocol tab
3. **`ConvsModel`** - Model for storing and accessing conversation data
4. **Filter menu system** - For creating and applying filters based on conversations

Sources: [ui/convsui.go:308-360](), [ui/convsui.go:986-1019]()

### Conversation Data Parsing

The conversation data is parsed from tshark output, which is formatted as a text table. The parser extracts the relevant fields and converts them into the internal data structure.

The parsing code can handle different address formats and unit conversions (bytes, kilobytes, megabytes) appropriately.

Sources: [ui/convsui.go:725-985]()

### Filter Generation Process

When a user selects a conversation and requests a filter, the system:

1. Gets the current table selection
2. Uses the appropriate `IFilterBuilder` implementation for the protocol
3. Generates a filter string based on the selected filter direction and combinator
4. Either prepares the filter (sets it in the display filter widget) or applies it immediately

Sources: [ui/convsui.go:626-657](), [ui/convsui.go:664-687](), [ui/convsui.go:690-720]()

## Keyboard Navigation

The conversation view supports keyboard navigation:

- `Tab`/`Shift+Tab` - Move between UI elements
- `q`/`Q`/`Escape` - Close the conversation view
- Arrow keys - Navigate within tables
- Number keys (1-9) - Select options in filter menus

Sources: [ui/convsui.go:179-198]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/profiles/profiles.go](configs/profiles/profiles.go)
- [ui/lastline.go](ui/lastline.go)
- [ui/newprofile.go](ui/newprofile.go)
- [ui/switchterm.go](ui/switchterm.go)
- [utils.go](utils.go)
- [utils_test.go](utils_test.go)

</details>



This page documents termshark's configuration system, including configuration files, profiles, and common settings. Termshark offers a flexible configuration system allowing users to customize their experience through various options and profiles.

For information about key bindings specifically, see [Key Mappings](#5.2).

## Configuration Files and Locations

Termshark stores its configuration in TOML files using the viper configuration library. The main configuration file is named `termshark.toml` and is stored in a platform-specific location:

- Linux: `~/.config/termshark/`
- macOS: `~/Library/Application Support/termshark/`
- Windows: `%APPDATA%\termshark\`

Additional configuration files are stored in subdirectories within this location.

```mermaid
flowchart TD
    subgraph "Configuration System"
        MainConfig["main configuration\ntermshark.toml"]
        Profiles["Profile Configs\n/profiles/*/termshark.toml"]
        Themes["Theme Files\n/themes/*.toml"]
    end

    subgraph "Config Access"
        App["Termshark App"]
        ConfFunctions["Configuration Functions\nConfString, ConfInt, ConfBool"]
        Viper["Viper Library"]
    end

    App -->|"reads using"| ConfFunctions
    ConfFunctions -->|"uses"| Viper
    Viper -->|"reads"| MainConfig
    Viper -->|"reads"| Profiles
    Viper -->|"reads"| Themes
```

Sources: [utils.go:253-256](), [configs/profiles/profiles.go:17-29]()

## Configuration Profiles

Termshark supports multiple configuration profiles, allowing users to maintain different settings for different use cases. Each profile is stored as a separate configuration file in the `profiles` subdirectory.

### Default Profile

Termshark always includes a default profile that is used when no other profile is specified. This profile contains the base settings for the application.

### Creating and Managing Profiles

Profiles can be created, switched between, and deleted using the `:profile` command in the minibuffer or via the UI. When creating a new profile, it inherits settings from the currently active profile.

```mermaid
stateDiagram-v2
    [*] --> DefaultProfile: Initial startup
    DefaultProfile --> CustomProfile: ":profile create"
    CustomProfile --> DefaultProfile: ":profile use default"
    CustomProfile --> AnotherProfile: ":profile create"
    CustomProfile --> [*]: ":profile delete"
    AnotherProfile --> CustomProfile: ":profile use"
```

Sources: [configs/profiles/profiles.go:211-326](), [ui/newprofile.go:38-271](), [ui/lastline.go:632-758]()

### Wireshark Profile Integration

Termshark can link to Wireshark profiles, allowing it to use Wireshark's dissector and display settings. This integration provides a consistent experience between Wireshark and termshark.

```mermaid
flowchart TD
    subgraph "Termshark"
        TermProfile["Termshark Profile"]
    end

    subgraph "Wireshark"
        WireProfile["Wireshark Profile"]
        WireSettings["Dissector Settings\nColumn Layouts\nColor Rules"]
    end

    TermProfile -->|"links to"| WireProfile
    WireProfile -->|"contains"| WireSettings
    WireSettings -->|"affects packet display"| TermProfile
```

Sources: [utils.go:1135-1148](), [ui/lastline.go:665-724]()

## Accessing Configuration

### Command Line Interface

Termshark offers several commands for viewing and modifying configuration through its minibuffer interface:

| Command | Description |
|---------|-------------|
| `:set option value` | Set a configuration option |
| `:profile create` | Create a new profile |
| `:profile use PROFILE` | Switch to the specified profile |
| `:profile delete PROFILE` | Delete a profile |
| `:profile link WIRESHARK_PROFILE` | Link to a Wireshark profile |
| `:profile unlink` | Unlink from Wireshark profile |
| `:theme THEME_NAME` | Change the color theme |

Sources: [ui/lastline.go:361-626]()

### Programmatic Access

Termshark's code accesses configuration values using utility functions provided by the profiles package:

```
profiles.ConfString("key", "default")  // Get string config with default
profiles.ConfInt("key", defaultInt)    // Get integer config with default
profiles.ConfBool("key", defaultBool)  // Get boolean config with default
profiles.SetConf("key", value)         // Set config value
profiles.DeleteConf("key")             // Delete config value
```

Sources: [configs/profiles/profiles.go:92-146]()

## Key Configuration Options

### Main Settings

| Setting | Type | Description | Default |
|---------|------|-------------|---------|
| `main.tshark` | string | Path to tshark binary | "tshark" |
| `main.dumpcap` | string | Path to dumpcap binary | "dumpcap" |
| `main.capinfos` | string | Path to capinfos binary | "capinfos" |
| `main.capture-command` | string | Command used for capturing packets | OS-dependent |
| `main.term` | string | Terminal type | Environment TERM |
| `main.pager` | string | Pager program for output | system dependent |
| `main.copy-command` | string[] | Command for copying to clipboard | system dependent |
| `main.browse-command` | string[] | Command for opening URLs | system dependent |
| `main.disk-cache-size-mb` | int | Maximum size of pcap cache in MB | -1 (unlimited) |
| `main.pcap-cache-dir` | string | Directory for cached pcap files | ~/.cache/termshark/pcaps |
| `main.wireshark-profile` | string | Linked Wireshark profile name | "" |

Sources: [utils.go:296-354](), [utils.go:879-933]()

### UI Settings

| Setting | Type | Description | Default |
|---------|------|-------------|---------|
| `main.auto-scroll` | bool | Auto-scroll to new packets | true |
| `main.packet-colors` | bool | Enable packet coloring | true |
| `main.dark-mode` | bool | Use dark mode for UI | terminal dependent |
| `main.disable-shark-fin` | bool | Disable the shark fin screen saver | false |
| `main.suppress-tshark-errors` | bool | Hide tshark error messages | false |
| `main.disable-term-helper` | bool | Disable terminal type suggestions | false |

Sources: [ui/lastline.go:364-434](), [ui/switchterm.go:26-171]()

### Recent Items

Termshark maintains lists of recently used items:

| Setting | Type | Description |
|---------|------|-------------|
| `main.recent-files` | string[] | Recently opened pcap files |
| `main.recent-filters` | string[] | Recently used display filters |
| `main.marks` | JSON | Global position marks |

Sources: [utils.go:625-638](), [utils.go:714-765]()

## Configuration Implementation

Termshark's configuration system is built around the Viper library, with a custom profile management layer:

```mermaid
classDiagram
    class ConfigSystem {
        +vDefault *viper.Viper
        +vProfile *viper.Viper
        +currentName string
        +ConfString(name, default) string
        +ConfInt(name, default) int
        +ConfBool(name, default) bool
        +SetConf(name, value) void
        +DeleteConf(name) void
        +Use(profileName) error
        +Current() *viper.Viper
    }
    
    class ProfileManagement {
        +AllNames() []string
        +CurrentName() string
        +CopyToAndUse(name) error
        +Delete(name) error
    }
    
    class ThemeSystem {
        +Load(name, app) void
    }
    
    ConfigSystem -- ProfileManagement : uses
    ConfigSystem -- ThemeSystem : configures
```

Sources: [configs/profiles/profiles.go:17-326]()

## Practical Examples

### Setting Terminal Type

Termshark can automatically suggest a more feature-rich terminal configuration:

```mermaid
sequenceDiagram
    participant User
    participant Termshark
    participant Config as "Configuration System"
    
    User->>Termshark: Starts application
    Termshark->>Config: Check term settings
    alt No custom term set
        Termshark->>Termshark: Check if better term available
        alt Better term available
            Termshark->>User: Suggest switching TERM
            User->>Termshark: Confirm switch
            Termshark->>Config: Store term preference
        end
    end
```

Sources: [ui/switchterm.go:26-171]()

### Profile Creation

Creating a new profile follows this process:

1. User initiates profile creation via `:profile create` command
2. User enters profile name and optional Wireshark profile link
3. System validates profile name
4. System copies current profile settings to new profile
5. System switches to new profile
6. UI updates to reflect new profile settings

Sources: [ui/newprofile.go:58-271](), [ui/lastline.go:636-758](), [configs/profiles/profiles.go:221-326]()

## Configuration File Example

A typical `termshark.toml` file might contain:

```toml
[main]
auto-scroll = true
dark-mode = true
packet-colors = true
disk-cache-size-mb = 500
pager = "less -R"
recent-files = ["/path/to/recent1.pcap", "/path/to/recent2.pcap"]
theme-256 = "dracula"
wireshark-profile = "MyWiresharkProfile"
```

Sources: [utils.go:253-270](), [configs/profiles/profiles.go:43-70]()

## Disk Cache Management

Termshark manages a disk cache for captured packet files. The cache can be limited to control disk usage:

```mermaid
flowchart TD
    Settings["disk-cache-size-mb setting"]
    PcapDir["PCAP Directory\n~/.cache/termshark/pcaps"]
    CacheLogic["Cache Pruning Logic"]
    
    Settings -->|"configures"| CacheLogic
    CacheLogic -->|"manages"| PcapDir
    CacheLogic -->|"removes oldest files when\ncache exceeds limit"| PcapDir
```

The cache management works by:
1. Checking the current cache size
2. If it exceeds the configured limit, removing the oldest files first
3. Continuing until the cache size is below the limit

Settings in `main.disk-cache-size-mb` control the maximum cache size in megabytes. A value of `-1` disables cache pruning.

Sources: [utils.go:874-933]()

---

# Page: Profiles

# Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/profiles/profiles.go](configs/profiles/profiles.go)
- [ui/lastline.go](ui/lastline.go)
- [ui/newprofile.go](ui/newprofile.go)
- [ui/switchterm.go](ui/switchterm.go)

</details>



## Overview

Termshark's profile system allows users to maintain multiple configurations with different settings. Profiles can customize display preferences, key mappings, interface behaviors, and can even link to Wireshark profiles to share settings between the terminal and GUI versions of the packet analyzer.

The profiles feature allows you to:
- Create separate configurations for different analysis contexts
- Switch quickly between different configurations
- Link termshark settings with Wireshark profiles

For information about customizing key mappings within profiles, see [Key Mappings](#5.2). For configuring specific display columns, see [Column Configuration](#5.3).

## Profile System Architecture

The profile system uses a two-level configuration approach - a default profile and optional user-created profiles. When no custom profile is active, termshark uses the default profile. When a custom profile is active, it overlays the default, with custom settings taking precedence over default ones.

```mermaid
flowchart TD
    User["User"] -->|"interacts with"| UI["Profile UI"]
    
    subgraph "Storage"
        ConfigDir["Config Directory"]
        ConfigDir --> DefaultProfile["Default Profile (termshark.toml)"]
        ConfigDir --> ProfilesDir["Profiles Directory"]
        ProfilesDir --> Profile1["Profile 1 Directory"]
        ProfilesDir --> Profile2["Profile 2 Directory"]
        Profile1 --> Config1["termshark.toml"]
        Profile2 --> Config2["termshark.toml"]
    end
    
    subgraph "Runtime"
        VDefault["vDefault (Default Profile)"]
        VProfile["vProfile (Active Profile)"]
    end
    
    UI --> VProfile
    UI --> VDefault
    DefaultProfile -->|"loaded into"| VDefault
    Config1 -->|"may be loaded into"| VProfile
    Config2 -->|"may be loaded into"| VProfile
    
    subgraph "Access Functions"
        Current["Current()"]
        ConfString["ConfString()"]
        SetConf["SetConf()"]
        UseProfile["Use()"]
    end
    
    Current -->|"returns"| VProfile
    Current -->|"fallback to"| VDefault
    VProfile --> ConfString
    VDefault --> ConfString
    SetConf --> VProfile
    UseProfile -->|"loads"| VProfile
```

Diagram: Profile System Architecture

Sources: [configs/profiles/profiles.go:26-43](), [configs/profiles/profiles.go:72-84]()

## Managing Profiles

Termshark offers several ways to manage profiles, including a command interface and interactive dialogs.

### Creating Profiles

New profiles can be created using the command line interface or through an interactive dialog. When creating a profile, you have the option to link it to a Wireshark profile.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Termshark UI"
    participant ProfileSystem as "Profile System"
    participant FileSystem as "File System"
    
    User->>UI: Execute "profile create" command
    UI->>User: Show new profile dialog
    User->>UI: Enter profile name
    User->>UI: Optionally select Wireshark profile
    User->>UI: Confirm
    UI->>ProfileSystem: Call CopyToAndUse(name)
    ProfileSystem->>FileSystem: Create profile directory
    ProfileSystem->>FileSystem: Write termshark.toml
    ProfileSystem->>ProfileSystem: Set current profile
    ProfileSystem->>UI: Return success
    UI->>User: Display confirmation
```

Diagram: Profile Creation Process

Sources: [ui/lastline.go:714-720](), [ui/newprofile.go:58-271]()

### Switching Profiles

You can switch between profiles using the `profile use` command. When switching profiles, termshark will apply the new settings immediately.

```mermaid
flowchart LR
    Command["profile use <name>"] --> UseFunction["profiles.Use()"]
    UseFunction --> LoadConfig["Load profile config"]
    UseFunction --> SetCurrent["Set as current profile"]
    UseFunction --> Apply["Apply profile settings"]
    Apply --> ReloadUI["Reload UI components"]
    Apply --> ApplyTheme["Apply theme"]
    Apply --> ApplyDisplaySettings["Apply display settings"]
```

Diagram: Profile Switching Flow

Sources: [ui/lastline.go:651-666](), [configs/profiles/profiles.go:294-326]()

### Linking to Wireshark Profiles

One of the powerful features of termshark's profile system is the ability to link to Wireshark profiles, allowing you to share settings between the terminal and GUI applications.

```mermaid
flowchart TD
    subgraph "Termshark"
        TermProfile["Termshark Profile"]
        TermCfg["termshark.toml"]
    end
    
    subgraph "Wireshark"
        WireProfile["Wireshark Profile"]
        WireCustomCols["Custom Columns"]
        WireFilters["Display Filters"]
        WireColors["Color Settings"]
    end
    
    TermProfile -->|"contains"| TermCfg
    TermCfg -->|"main.wireshark-profile setting"| WireProfile
    WireProfile -->|"provides"| WireCustomCols
    WireProfile -->|"provides"| WireFilters
    WireProfile -->|"provides"| WireColors
    
    LinkCommand["profile link <name>"] -->|"sets"| TermCfg
    UnlinkCommand["profile unlink"] -->|"clears"| TermCfg
```

Diagram: Wireshark Profile Linking

Sources: [ui/lastline.go:666-676](), [ui/lastline.go:718-723]()

## Profile Storage and Configuration

Termshark profiles are stored in the configuration directory as TOML files. Each profile has its own directory containing a `termshark.toml` file.

### Profile Directory Structure

The default configuration is stored in the root of the configuration directory, while custom profiles are stored in subdirectories under a "profiles" directory:

```
~/.config/termshark/
├── termshark.toml        # Default profile
└── profiles/
    ├── profile1/
    │   └── termshark.toml
    └── profile2/
        └── termshark.toml
```

Sources: [configs/profiles/profiles.go:211-219](), [configs/profiles/profiles.go:246-292]()

### Configuration Values

Profiles can store various configuration values, including:

| Setting Type | Example | Purpose |
|--------------|---------|---------|
| Terminal settings | `main.term` | Terminal type for color support |
| Display settings | `main.auto-scroll` | Enable/disable auto-scrolling |
| Visual settings | `main.dark-mode` | Enable/disable dark mode |
| Feature toggles | `main.disable-shark-fin` | Control UI elements |
| External links | `main.wireshark-profile` | Link to Wireshark profile |
| Performance settings | `main.copy-command-timeout` | Timeouts for operations |

Sources: [ui/lastline.go:371-413](), [ui/switchterm.go:79]()

## Implementation Details

### Profile Loading and Access

Termshark uses the Viper configuration library to manage profiles. The core function for accessing configuration values is `Current()`, which returns the currently active profile or falls back to the default profile if none is active.

Configuration values are accessed through helper functions that check the current profile first, then fall back to the default profile if the value is not found:

- `ConfString()` - Get string values
- `ConfBool()` - Get boolean values
- `ConfInt()` - Get integer values
- `ConfStringSlice()` - Get string array values

Sources: [configs/profiles/profiles.go:72-84](), [configs/profiles/profiles.go:92-201]()

### Profile Selection Flow

When a user selects a profile, termshark:

1. Loads the profile's configuration file using Viper
2. Sets it as the current profile
3. Applies the profile settings to the UI
4. Reloads any necessary components

```mermaid
stateDiagram-v2
    [*] --> DefaultProfile: Start Application
    DefaultProfile --> CustomProfile: User selects profile
    CustomProfile --> CustomProfile: Modify settings
    CustomProfile --> DefaultProfile: Switch to default
    CustomProfile --> DifferentProfile: Switch profiles
    
    state DefaultProfile {
        [*] --> LoadDefault: Initialize
        LoadDefault --> UseDefaultSettings: Apply settings
    }
    
    state CustomProfile {
        [*] --> LoadCustom: Load from file
        LoadCustom --> CheckForDefault: Check for missing values
        CheckForDefault --> ApplyCustomValues: Apply custom settings
        CheckForDefault --> FallbackToDefault: Use default for missing settings
    }
```

Diagram: Profile Selection State Flow

Sources: [configs/profiles/profiles.go:294-326](), [ui/lastline.go:651-666]()

### Profile Command Interface

The termshark minibuffer provides a command interface for managing profiles. The available commands are:

- `profile create` - Open dialog to create a new profile
- `profile use <name>` - Switch to the specified profile
- `profile delete <name>` - Delete the specified profile
- `profile link <name>` - Link current profile to a Wireshark profile
- `profile unlink` - Remove link to Wireshark profile

The command interface provides tab completion for profile names and Wireshark profile names.

Sources: [ui/lastline.go:636-764](), [ui/lastline.go:144-156]()

## Creating Custom Profiles

To create a new profile:

1. Press <kbd>:</kbd> to open the command line
2. Type `profile create` and press <kbd>Enter</kbd>
3. Enter a name for the new profile
4. Optionally select a Wireshark profile to link to
5. Click "Ok" to create the profile

The new profile will be based on your current profile, so you can first configure settings as desired before creating a new profile.

Sources: [ui/lastline.go:714-720](), [ui/newprofile.go:58-271]()

## Best Practices

- **Create context-specific profiles**: Consider creating separate profiles for different types of network analysis (e.g., web traffic, malware analysis, IoT devices)
- **Link to Wireshark profiles**: If you use both termshark and Wireshark, link your profiles to maintain consistent settings
- **Use meaningful names**: Choose profile names that clearly indicate their purpose
- **Keep the default profile clean**: Use the default profile for general settings and create custom profiles for specialized configurations

Sources: [ui/newprofile.go:37-56](), [ui/lastline.go:651-666]()

---

# Page: Key Mappings

# Key Mappings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/profiles/profiles.go](configs/profiles/profiles.go)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/Packages.md](docs/Packages.md)
- [docs/UserGuide.md](docs/UserGuide.md)
- [ui/lastline.go](ui/lastline.go)
- [ui/newprofile.go](ui/newprofile.go)
- [ui/switchterm.go](ui/switchterm.go)

</details>



This page documents termshark's key mapping system, which allows you to create custom keyboard shortcuts and macros. Key mappings in termshark are similar to vim's key mappings, enabling you to redefine keys to execute sequences of other keys. For information about the default keyboard shortcuts and navigation in termshark, see [User Interface](#3).

## Overview of Key Mappings

Termshark's key mapping system allows users to create custom keyboard shortcuts by mapping single keys to sequences of other keystrokes. This feature provides:

1. The ability to create shortcuts for frequently used operations
2. Customization of the interface to match your preferred workflow
3. Implementation of complex actions through key sequences

Key mappings are stored in termshark's configuration file and are applied globally across the application.

```mermaid
flowchart TD
    A["User Input"] --> B["Key Press"]
    B --> C["Map Keys Widget"]
    C --> D{"Is Key Mapped?"}
    D -->|"Yes"| E["Execute Mapped Sequence"]
    D -->|"No"| F["Execute Default Behavior"]
    E --> G["UI System"]
    F --> G
```

Sources: [ui/lastline.go:771-793]()/[widgets/mapkeys]()

## Creating Key Mappings

### Using the Command-Line

To create a key mapping, use the `:map` command from termshark's command-line interface. The command syntax is:

```
:map <key> <key-sequence>
```

Where:
- `<key>` is the key you want to map (a single keystroke)
- `<key-sequence>` is a sequence of one or more keys to execute when `<key>` is pressed

### Key Syntax

Termshark uses vim-like syntax for keys:

- For printable characters (a-z, A-Z, 0-9, etc.), simply use the character itself
- For special keys, use angle brackets, e.g., `<space>`, `<esc>`, `<enter>`
- For function keys, use `<f1>` through `<f12>`
- For modifier keys, use `<C-x>` for Ctrl+x, `<A-x>` for Alt+x

The following special keys are supported:

| Key Name | Syntax |
|----------|--------|
| Space | `<space>` |
| Escape | `<esc>` |
| Enter | `<enter>` |
| Function keys | `<f1>` through `<f12>` |
| Ctrl+key | `<C-key>` (e.g., `<C-s>`) |
| Alt+key | `<A-key>` (e.g., `<A-/>`) |
| Arrow keys | `<up>`, `<down>`, `<left>`, `<right>` |
| Page Up/Down | `<pgup>`, `<pgdn>` |
| Home/End | `<home>`, `<end>` |

Sources: [docs/UserGuide.md:438-469]()

### Examples

Here are some useful key mapping examples:

1. Map Ctrl+s to open the display filter:
   ```
   :map <C-s> /
   ```

2. Map F1 to quit without confirmation:
   ```
   :map <f1> :quit<enter><enter>
   ```
   or
   ```
   :map <f1> ZZ
   ```

3. Map F2 to toggle dark mode:
   ```
   :map <f2> <esc>d
   ```

4. Navigate through packets while keeping focus on packet structure view:
   ```
   :map <f5> <tab><tab><down><tab>
   :map <f6> <tab><tab><up><tab>
   ```

Sources: [docs/UserGuide.md:454-467]()

## Key Mapping Architecture

The key mapping system consists of several components that work together to handle user input and execute mapped key sequences.

```mermaid
flowchart LR
    subgraph "User Interface"
        UI["UI Events"]
        CmdLine["Command Line"]
        MapView["Key Mappings View"]
    end
    
    subgraph "Key Mapping System"
        MapKeys["MapKeys Widget"]
        MapCommand["Map Command"]
        UnmapCommand["Unmap Command"]
    end
    
    subgraph "Configuration"
        Config["Termshark Config"]
    end
    
    UI --> MapKeys
    CmdLine --> MapCommand
    CmdLine --> UnmapCommand
    MapCommand --> MapKeys
    UnmapCommand --> MapKeys
    MapKeys <--> Config
    MapCommand --> Config
    UnmapCommand --> Config
    MapView <-- "Displays" --> Config
```

Sources: [ui/lastline.go:771-851]()/[widgets/mapkeys]()

## Viewing and Managing Key Mappings

### Viewing Current Mappings

To view your current key mappings, you can:

1. Type `:map` without arguments in the command-line interface
2. This will display a dialog showing all currently defined mappings

```mermaid
sequenceDiagram
    actor User
    participant CLI as "Command Line"
    participant MapCmd as "Map Command"
    participant Config as "Configuration"
    participant UI as "UI Dialog"
    
    User->>CLI: Type ":map"
    CLI->>MapCmd: Execute map command
    MapCmd->>Config: Fetch current mappings
    Config-->>MapCmd: Return mappings
    MapCmd->>UI: Display mappings dialog
    UI-->>User: Show dialog with mappings
```

Sources: [ui/lastline.go:788-790]()

### Removing Key Mappings

To remove a key mapping, use the `:unmap` command:

```
:unmap <key>
```

Where `<key>` is the key for which you want to remove the mapping.

For example, to remove a mapping for F1:

```
:unmap <f1>
```

Sources: [ui/lastline.go:819-838]()

## Storage and Configuration

Key mappings are stored in termshark's configuration file (`termshark.toml`), which is located at:

- Linux: `~/.config/termshark/termshark.toml` or `$XDG_CONFIG_HOME/termshark/termshark.toml`
- macOS: `~/Library/Application Support/termshark/termshark.toml`
- Windows: `%APPDATA%\termshark\termshark.toml`

The mappings are stored under the `[main]` section in the `key-mappings` array. Each mapping is stored as a string containing the key and the sequence it maps to, separated by a space.

Example configuration excerpt:

```toml
[main]
  key-mappings = [
    "<C-s> /",
    "<f1> ZZ",
    "<f2> <esc>d"
  ]
```

When termshark starts, it loads these mappings from the configuration file and applies them to the interface.

Sources: [docs/UserGuide.md:692-693]()

## Implementation Details

The key mapping system in termshark is implemented through several components:

1. **MapKeys Widget**: This widget intercepts key presses and substitutes mapped sequences
   
2. **Map Command**: Handles the `:map` command from the command line interface
   
3. **Unmap Command**: Handles the `:unmap` command from the command line interface

When a key is pressed in the termshark interface, it's processed through the following flow:

```mermaid
flowchart TD
    A["Key Press"] --> B["MapKeys Widget"]
    B --> C{"Key Mapped?"}
    C -->|"Yes"| D["Convert to mapped sequence"]
    C -->|"No"| E["Pass through unchanged"]
    D --> F["Process resulting keystrokes"]
    E --> F
    F --> G["UI Response"]
```

The implementation of key mappings uses a vim-inspired approach, allowing for a familiar experience for users accustomed to vim's key mapping system.

Sources: [ui/lastline.go:771-851]()/[widgets/mapkeys]()

## Profile-Specific Key Mappings

Key mappings are stored as part of termshark's configuration, which means they are profile-specific. When you switch between profiles using the profile system, each profile maintains its own set of key mappings.

This allows you to:

1. Have different key mappings for different use cases
2. Share configuration, including key mappings, between machines
3. Quickly switch between different key mapping setups

For more information about profiles, see [Profiles](#5.1).

Sources: [docs/UserGuide.md:498-524]()/[configs/profiles/profiles.go:1-332]()

## Best Practices

When creating key mappings, consider the following best practices:

1. **Avoid overriding essential keys** - Be careful not to map over keys that you use frequently for their default functionality

2. **Use function keys for complex operations** - Function keys (F1-F12) are often good choices for mapping as they're not used for common operations in termshark

3. **Create mappings for frequent workflows** - Identify patterns in your usage and create mappings to streamline them

4. **Document your custom mappings** - For complex mappings, it's helpful to keep notes on what each mapping does

5. **Backup your configuration** - Before making significant changes to your key mappings, consider backing up your configuration file

Sources: [docs/UserGuide.md:438-469]()

## Troubleshooting

If you experience issues with key mappings:

1. **Verify the mapping exists** - Use `:map` without arguments to view all current mappings

2. **Check for conflicts** - Ensure your mapped key isn't being captured by your terminal emulator or tmux

3. **Syntax check** - Verify that your key mapping syntax is correct, particularly for special keys

4. **Clear and recreate** - If a mapping isn't working, try unmapping it with `:unmap` and creating it again

5. **Check profile** - If a mapping seems to have disappeared, make sure you haven't switched to a different profile

Sources: [docs/UserGuide.md:438-469]()/[docs/FAQ.md:1-454]()

---

# Page: Column Configuration

# Column Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/psmlcols.go](ui/psmlcols.go)
- [ui/psmlcolsmodel.go](ui/psmlcolsmodel.go)

</details>



## Purpose and Scope

This document explains how to configure packet list columns in Termshark. Column configuration allows users to customize which packet fields are displayed in the main packet list view, their order, visibility, and appearance. 

This page focuses specifically on configuring the columns in the packet list. For information about filter configuration, see [Filter and Search](#3.3), and for information about general configuration options, see [Configuration](#5).

Sources: [ui/psmlcolsmodel.go:32-56](). [ui/psmlcols.go:5-34]()

## Column Configuration System Overview

The column configuration system in Termshark allows users to customize how packet information is displayed in the main packet list view. The system leverages Wireshark's PSML (Packet Summary Markup Language) format and extends it with Termshark-specific features.

```mermaid
flowchart TD
    subgraph "Configuration Storage"
        configFile["TOML Config File"]
        wiresharkConfig["Wireshark Config"]
        defaultColumns["Default Columns"]
    end

    subgraph "Column Model"
        psmlColumnsModel["psmlColumnsModel"]
        columnSpec["PsmlColumnSpec Array"]
        dialogWidgets["psmlDialogWidgets Array"]
    end

    subgraph "User Interface"
        columnDialog["Column Configuration Dialog"]
        addButton["Add Column Button"]
        importButton["Import Button"]
        restoreButton["Restore Button"]
        columnTable["Column Table"]
    end

    configFile --> psmlColumnsModel
    wiresharkConfig --> psmlColumnsModel
    defaultColumns --> psmlColumnsModel
    
    psmlColumnsModel --> columnSpec
    psmlColumnsModel --> dialogWidgets
    
    psmlColumnsModel --> columnTable
    columnDialog --> addButton
    columnDialog --> importButton
    columnDialog --> restoreButton
    columnDialog --> columnTable
    
    addButton --> psmlColumnsModel
    importButton --> wiresharkConfig
    restoreButton --> defaultColumns
    
    columnTable --> configFile
```

Sources: [ui/psmlcolsmodel.go:43-56](), [ui/psmlcols.go:166-351]()

## Column Properties

Each column in Termshark's packet list view has several properties that can be configured:

| Property   | Description                                        | Example                |
|------------|----------------------------------------------------|------------------------|
| Field      | The data field to display                          | %m (frame number)      |
| Name       | The display name for the column                    | "No."                  |
| Visibility | Whether the column is shown                        | true/false (checkbox)  |
| Position   | Order in which the column appears                  | (determined by index)  |

For custom columns (%Cus), additional properties are available:

| Property   | Description                                        | Example                |
|------------|----------------------------------------------------|------------------------|
| Filter     | Wireshark display filter to apply                  | "ip.addr == 192.168.1.1" |
| Occurrence | Which occurrence of the matching field to display  | 0, 1, 2, etc.          |

The column configuration dialog presents these properties in a table format, allowing users to modify them directly.

Sources: [ui/psmlcolsmodel.go:43-169]()

## Column Data Model

The column configuration is represented by the `psmlColumnsModel` struct, which maintains the column specifications and associated UI widgets.

```mermaid
classDiagram
    class "psmlColumnsModel" {
        -spec: []PsmlColumnSpec
        -widgets: []psmlDialogWidgets
        -haveCustom: bool
        -table.Widget
        +ToConfigList() []string
        +UpdateFromField(field string, idx int, app IApp)
        +moveDown(row int, app IApp)
        +moveUp(row int, app IApp)
        +deleteRow(row table.RowId, app IApp)
    }

    class "PsmlColumnSpec" {
        -Field: PsmlField
        -Name: string
        -Hidden: bool
    }

    class "PsmlField" {
        -Token: string
        -Filter: string
        -Occurrence: int
    }

    class "psmlDialogWidgets" {
        -customName: *edit.Widget
        -customFilter: *filter.Widget
        -occurrence: *number.Widget
        -visible: *checkbox.Widget
    }

    psmlColumnsModel "1" --> "*" PsmlColumnSpec: contains
    psmlColumnsModel "1" --> "*" psmlDialogWidgets: contains
    PsmlColumnSpec "1" --> "1" PsmlField: contains
```

Sources: [ui/psmlcolsmodel.go:43-56](), [ui/psmlcolsmodel.go:148-169]()

## Configuration Dialog

The column configuration dialog is opened via a function called `openEditColumns()` and provides a user interface for manipulating the column configuration.

```mermaid
flowchart TD
    subgraph "Column Configuration Dialog"
        columnTable["Column Table"]
        addButton["+"]
        importButton["Import from Wireshark"]
        restorePrevButton["Restore previous columns"]
        restoreDefButton["Restore default columns"]
        okButton["Ok"]
        cancelButton["Cancel"]
    end

    subgraph "Table Row Operations"
        moveUp["^"]
        moveDown["v"]
        delete["X"]
        toggleVisibility["[X]"]
        selectField["Field Dropdown"]
        customName["Custom Name Field"]
        filterField["Filter Field (for custom columns)"]
        occurrenceField["Occurrence Field (for custom columns)"]
    end

    columnTable --> moveUp
    columnTable --> moveDown
    columnTable --> delete
    columnTable --> toggleVisibility
    columnTable --> selectField
    columnTable --> customName
    columnTable --> filterField
    columnTable --> occurrenceField

    addButton --> "AddRow()"
    importButton --> "ReadFromWireshark()"
    restorePrevButton --> "NewPsmlColumnsModelFrom()"
    restoreDefButton --> "NewDefaultPsmlColumnsModel()"
    okButton --> "ToConfigList()"
    cancelButton --> "Close()"
```

Sources: [ui/psmlcols.go:166-351]()

## Configuration Workflow

The typical workflow for configuring columns is:

1. Open the column configuration dialog
2. Manipulate the columns using the provided controls:
   - Add new columns with the "+" button
   - Rearrange columns using the "^" and "v" buttons
   - Remove columns with the "X" button
   - Configure column properties (field, name, visibility)
3. Optionally import configurations from Wireshark or restore previous/default configurations
4. Click "Ok" to save changes or "Cancel" to discard them

If changes are made and saved, the configuration is written to the TOML configuration file and the packet list view is reloaded to reflect the changes.

Sources: [ui/psmlcols.go:166-351]()

## Column Field Types

Termshark supports various field types for columns, represented by tokens in the format `%X` where X is a character or string indicating the field type. Here's a selection of common field types:

| Token | Description           |
|-------|-----------------------|
| %m    | Frame number          |
| %t    | Time                  |
| %s    | Source address        |
| %d    | Destination address   |
| %p    | Protocol              |
| %L    | Frame length          |
| %i    | Info                  |
| %Cus  | Custom (user-defined) |

Custom fields (%Cus) allow users to define columns that display the result of a Wireshark display filter.

Sources: [ui/psmlcolsmodel.go:119-134]()

## Storage and Persistence

Column configurations are stored in Termshark's TOML configuration file under the `main.column-format` key as a list of strings. Each column is represented by three consecutive entries:

1. Field specification (including token, and for custom columns, filter and occurrence)
2. Display name
3. Visibility flag (true/false)

When saving a new configuration, the previous configuration is backed up to `main.column-format-bak`, allowing users to restore it if needed.

```mermaid
flowchart LR
    columnModel["psmlColumnsModel"]
    configList["String List"]
    tomlFile["TOML Config File"]
    backupConfig["Backup Configuration"]

    columnModel -- "ToConfigList()" --> configList
    configList -- "Write to main.column-format" --> tomlFile
    tomlFile -- "Read from main.column-format" --> columnModel
    tomlFile -- "Read from main.column-format-bak" --> backupConfig
    backupConfig -- "Restore" --> columnModel

    currentConfig["Current Configuration"] -- "Save as backup" --> backupConfig
```

Sources: [ui/psmlcolsmodel.go:138-146](), [ui/psmlcols.go:290-319]()

## Integration with Wireshark

Termshark can import column configurations from Wireshark's configuration files, allowing users to maintain consistent column layouts between Termshark and Wireshark. The `ReadFromWireshark` method reads Wireshark's column preferences and converts them to Termshark's format.

Sources: [ui/psmlcolsmodel.go:227-260](), [ui/psmlcols.go:191-223]()

## Conclusion

Termshark's column configuration system provides a flexible way to customize the packet list view. By allowing users to define which columns to display and how they appear, Termshark offers a more personalized packet analysis experience. The ability to import configurations from Wireshark and maintain backup configurations ensures a smooth transition between tools and protects against configuration errors.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page provides information for developers who want to contribute to Termshark. It covers setting up a development environment, building from source, understanding the system architecture, and the contribution process.

For information about installing and using Termshark, please see [Overview](#1).

## Development Environment Setup

### Prerequisites

To develop Termshark, you'll need:

1. Go programming language (version 1.14 or higher)
2. tshark (command-line version of Wireshark)
3. Git for version control

Sources: [README.md:30-44]()

### Development Workflow Diagram

```mermaid
graph TD
    Clone["Clone Repository"] --> SetupEnv["Setup Environment"]
    SetupEnv --> Build["Build from Source"]
    Build --> Test["Run Tests"]
    Test --> Modify["Make Code Changes"]
    Modify --> TestChanges["Test Changes"]
    TestChanges --> CreatePR["Create Pull Request"]
```

Sources: [README.md:28-44](), [.github/ISSUE_TEMPLATE/bug_report.md:10-47]()

## Build System

Termshark uses Go modules for dependency management, making it straightforward to build from source.

### Building from Source

For Go 1.18 and newer:

```bash
# Set Go modules mode
export GO111MODULE=on

# Install the latest release
go install github.com/gcla/termshark/v2/cmd/termshark@v2.4.0

# Add to your PATH (if not already there)
export PATH=$PATH:~/go/bin/
```

For Go versions between 1.14 and 1.17:

```bash
export GO111MODULE=on
go get github.com/gcla/termshark/v2/cmd/termshark
```

For local development, you can build directly from your cloned repository:

```bash
cd cmd/termshark
go build
```

This creates the `termshark` executable in the current directory, which you can use for testing your changes.

Sources: [README.md:29-44](), [.gitignore:6]()

## System Architecture

Understanding the system architecture is essential for effective development. Termshark is structured around several key components that work together to provide terminal-based packet analysis.

### Termshark Architecture Diagram

```mermaid
graph TD
    User["User"] -->|"interacts with"| TUI["Termshark TUI"]
    
    subgraph CoreComponents
        Main["Main Application"]
        Utils["Utility Functions"]
        Config["Configuration System"]
    end
    
    subgraph UIComponents
        UISystem["UI System"]
        Widgets["Widgets"]
        Palette["Color Palettes/Themes"]
        StreamUI["Stream UI"]
        ConvsUI["Conversations UI"]
        FilterUI["Filter UI"]
        ColumnsUI["Columns UI"]
    end
    
    subgraph NetworkAnalysis
        PacketLoader["Packet Loader"]
        StreamLoader["Stream Loader"]
        ConvsLoader["Conversations Loader"]
        CapInfo["Capture Info"]
    end
    
    subgraph ExternalDependencies
        Tshark["tshark"]
        Dumpcap["dumpcap"]
        Capinfos["capinfos"]
    end
    
    TUI --> Main
    Main --> UISystem
    Main --> PacketLoader
    
    UISystem --> Widgets
    UISystem --> Palette
    UISystem --> StreamUI
    UISystem --> ConvsUI
    UISystem --> FilterUI
    UISystem --> ColumnsUI
    
    PacketLoader --> Tshark
    StreamLoader --> Tshark
    ConvsLoader --> Tshark
    CapInfo --> Capinfos
    PacketLoader --> Dumpcap
    
    Utils --> Main
    Utils --> UISystem
    Utils --> NetworkAnalysis
    
    Config --> Main
    Config --> UISystem
    Config --> NetworkAnalysis
```

### Data Flow Diagram

```mermaid
flowchart LR
    subgraph InputSources
        PcapFile["PCAP File"]
        LiveInterface["Network Interface"]
    end

    subgraph Processing
        Dumpcap["dumpcap"]
        Tshark["tshark"]
        PsmlParser["PSML Parser"]
        PdmlParser["PDML Parser"]
        StreamReassembly["Stream Reassembly"]
        ConvsAnalysis["Conversations Analysis"]
    end

    subgraph UIViews
        PacketList["Packet List View"]
        PacketDetails["Packet Details View"]
        PacketBytes["Packet Hex View"]
        StreamView["Stream View"]
        ConversationsView["Conversations View"]
        FilterWidget["Filter Widget"]
    end

    PcapFile --> Tshark
    LiveInterface --> Dumpcap --> Tshark
    
    Tshark -- "PSML output" --> PsmlParser
    Tshark -- "PDML output" --> PdmlParser
    Tshark -- "Raw bytes" --> PacketBytes
    Tshark -- "Stream data" --> StreamReassembly
    Tshark -- "Conversations data" --> ConvsAnalysis
    
    PsmlParser --> PacketList
    PdmlParser --> PacketDetails
    StreamReassembly --> StreamView
    ConvsAnalysis --> ConversationsView
    
    FilterWidget -- "Display filter" --> Tshark
```

The diagrams illustrate how data flows through the system and how the components interact. Termshark uses tshark to process pcap files or data from live network interfaces, then parses the output into different formats (PSML, PDML, raw bytes, etc.) for display in the UI.

## Testing

Termshark employs Go's standard testing framework. To run tests on your local development environment:

```bash
go test ./...
```

This command runs all tests in the project, ensuring your changes maintain compatibility with existing functionality.

Sources: [.gitignore:7-9]()

## Contributing

### Issue Reporting

When reporting bugs or issues:

1. Verify you're running the latest versions of Termshark and Wireshark
2. Check the README and User Guide for existing solutions
3. Search existing issues to avoid duplicates
4. Provide detailed information:
   - Current behavior
   - Expected behavior
   - Steps to reproduce
   - Screenshots if applicable
   - Environment details (use `termshark -v` output)

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:10-47]()

### Feature Requests

When requesting new features:

1. Describe the problem your feature request addresses
2. Explain your proposed solution
3. Mention alternatives you've considered
4. Provide additional context if helpful

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:10-22]()

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes following the project's coding standards
4. Test your changes thoroughly
5. Submit a pull request with a clear description of the changes

## Release Process

The release process for Termshark involves:

1. Version bumping in relevant files
2. Updating the changelog
3. Creating release builds for various platforms
4. Publishing the release on GitHub

Pre-compiled executables are available via GitHub releases, and the latest build from the master branch is available through continuous integration.

Sources: [README.md:62-64]()

## External Dependencies

Termshark relies on several external dependencies:

| Dependency | Purpose |
|------------|---------|
| tshark | Command-line network protocol analyzer |
| tcell | Cell-based terminal handling package |
| gowid | Compositional terminal UI widgets |

Note that tshark must be in your `PATH` for Termshark to function. Version 1.10.2 or higher is required.

Sources: [README.md:70-78]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.travis.yml](.travis.yml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [ui/dialog.go](ui/dialog.go)
- [ui/messages.go](ui/messages.go)

</details>



This document provides a comprehensive overview of termshark's build system, including how to build from source, manage dependencies, and understand the continuous integration and release processes. For information about running termshark itself, see [Overview](#1).

## Build System Architecture

Termshark uses Go's standard build toolchain with Go modules for dependency management. The build system includes both local development tools and continuous integration pipelines for automated testing and releases.

```mermaid
graph TD
    subgraph "Build System Components"
        GoMod["go.mod/go.sum"] --> DependencyResolution["Dependency Resolution"]
        DependencyResolution --> GoCompiler["Go Compiler"]
        SourceCode["Source Code"] --> GoCompiler
        GoCompiler --> BinaryOutput["Binary Artifacts"]
        
        CIConfig["CI Configuration"] --> CICD["CI/CD Pipelines"]
        CICD --> Testing["Testing"]
        Testing --> ReleaseProcess["Release Process"]
        BinaryOutput --> ReleaseProcess
    end
    
    subgraph "External Dependencies"
        Tshark["tshark"] --> RuntimeDeps["Runtime Dependencies"]
        Dumpcap["dumpcap"] --> RuntimeDeps
        Capinfos["capinfos"] --> RuntimeDeps
    end
    
    RuntimeDeps -.-> Testing
```

Sources: [go.mod](), [.travis.yml](), [.github/workflows/go.yml]()

## Dependencies

### Go Dependencies

Termshark depends on several Go libraries as defined in the `go.mod` file:

| Dependency | Purpose |
|------------|---------|
| github.com/gcla/gowid | Terminal UI widgets and components |
| github.com/gdamore/tcell/v2 | Terminal cell handling and events |
| github.com/jessevdk/go-flags | Command-line argument parsing |
| github.com/spf13/viper | Configuration management |
| github.com/blang/semver | Semantic versioning |
| github.com/mitchellh/go-homedir | Home directory path resolution |
| github.com/sirupsen/logrus | Structured logging |

The minimum required Go version is 1.13, as specified in `go.mod`.

### External Dependencies

Building and running termshark requires these external tools:

| Tool | Purpose |
|------|---------|
| tshark | Core packet analysis functionality (part of Wireshark) |
| dumpcap | Packet capture (part of Wireshark) |
| capinfos | Capture file information (part of Wireshark) |

Sources: [go.mod:3-36]()

## Building From Source

### Prerequisites

1. Go 1.13 or later (1.19 recommended)
2. Wireshark tools (tshark, dumpcap, capinfos) installed
3. Git for cloning the repository

### Build Steps

```mermaid
flowchart LR
    Clone["Clone Repository"] --> GetDeps["Get Dependencies"]
    GetDeps --> Build["Build Project"]
    Build --> Test["Run Tests"]
    
    subgraph "Commands"
        GitClone["git clone github.com/gcla/termshark"]
        GoGet["go get -v -t -d ./..."]
        GoBuild["go build"]
        GoTest["go test -v ./..."]
    end
    
    Clone --- GitClone
    GetDeps --- GoGet
    Build --- GoBuild
    Test --- GoTest
```

1. Clone the repository:
   ```sh
   git clone https://github.com/gcla/termshark.git
   cd termshark
   ```

2. Get dependencies:
   ```sh
   go get -v -t -d ./...
   ```

3. Build the project:
   ```sh
   go build
   ```

4. Run tests:
   ```sh
   go test -v ./...
   ```

Sources: [.github/workflows/go.yml:20-30]()

## Continuous Integration

Termshark uses two CI systems to ensure code quality and automate releases:

### Travis CI

The Travis CI pipeline is defined in `.travis.yml` and includes:

- Testing on multiple Go versions (1.14.x through 1.19.x)
- Installing prerequisites (tshark, socat, coreutils)
- Running tests via `go test` and `scripts/simple-tests.sh`
- Deploying releases when conditions are met

### GitHub Actions

The GitHub Actions workflow is defined in `.github/workflows/go.yml` and performs:

- Setting up Go 1.19
- Getting dependencies
- Building the project
- Installing tshark for testing
- Running the test suite

```mermaid
flowchart TB
    GitRepo["Git Repository"] --> GitPush["Git Push Event"]
    
    GitPush --> TravisCI["Travis CI"]
    GitPush --> GHActions["GitHub Actions"]
    
    subgraph "Travis CI Pipeline"
        TravisSetup["Setup Go Environment<br>(1.14.x - 1.19.x)"] --> TravisInstall["Install Dependencies<br>(tshark, socat, coreutils)"]
        TravisInstall --> TravisTest["Run Tests<br>go test -v ./..."]
        TravisTest --> SimpleTests["Run Simple Tests<br>scripts/simple-tests.sh"]
        SimpleTests --> ReleaseCheck{"Release Condition?<br>Linux + Go 1.19.x"}
        ReleaseCheck -->|"Yes"| DoRelease["Execute scripts/do-release.sh"]
        ReleaseCheck -->|"No"| EndTravis["End Pipeline"]
    end
    
    subgraph "GitHub Actions Pipeline"
        GHSetup["Setup Go 1.19"] --> GHGet["Get Dependencies"]
        GHGet --> GHBuild["Build Project"]
        GHBuild --> GHInstallTshark["Install tshark"]
        GHInstallTshark --> GHTest["Run Tests"]
    end
    
    DoRelease --> GCSUpload["Upload to GCS Bucket 'termshark'"]
```

Sources: [.travis.yml:1-52](), [.github/workflows/go.yml:1-31]()

## Release Process

The release process is automated through Travis CI and triggered when:

1. A build runs on Linux
2. Using Go version 1.19.x
3. All tests pass successfully

When these conditions are met, the `scripts/do-release.sh` script executes, which:

1. Creates release artifacts for different platforms
2. Packages the binaries with necessary files
3. Uploads artifacts to Google Cloud Storage
4. Makes them publicly accessible

The release artifacts are stored in a bucket named "termshark" with the commit hash as the directory name for version tracking.

```mermaid
flowchart TB
    TravisBuild["Travis CI Build"] --> ReleaseConditions{"Linux + Go 1.19.x + Tests Pass"}
    ReleaseConditions -->|"Yes"| ReleaseScript["scripts/do-release.sh"]
    ReleaseConditions -->|"No"| EndProcess["End Process"]
    
    ReleaseScript --> CrossCompilation["Cross-Compilation for Platforms"]
    CrossCompilation --> PackageBinaries["Package Binaries"]
    PackageBinaries --> UploadToGCS["Upload to GCS Bucket 'termshark'"]
    UploadToGCS --> PublicAccess["Make Publicly Accessible"]
```

Sources: [.travis.yml:33-52]()

## Cross-Platform Support

Termshark's build system supports building for multiple platforms:

- Linux (various architectures)
- macOS
- Windows

The release process typically builds binaries for all supported platforms automatically.

## Testing Framework

Termshark uses two main approaches for testing:

1. Standard Go testing (`go test -v ./...`)
2. Integration tests in `scripts/simple-tests.sh`

These tests verify that:
- Individual components function correctly
- The application can interact properly with tshark
- Features work as expected across environments

Tests are run automatically by CI systems before any release is created.

Sources: [.travis.yml:31-32](), [.github/workflows/go.yml:30]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.goreleaser.yml](.goreleaser.yml)
- [configs/termshark-dd01307f2423.json.enc](configs/termshark-dd01307f2423.json.enc)
- [scripts/do-release.sh](scripts/do-release.sh)
- [version.go](version.go)

</details>



This document describes the process for creating and publishing new versions of Termshark. It covers version management, build automation, and release publication steps.

## Purpose and Scope

This document details the end-to-end process of creating a new Termshark release. For information about building Termshark from source for development purposes, see [Build System](#6.1).

Sources: [version.go](), [.goreleaser.yml](), [scripts/do-release.sh]()

## Version Management

Termshark follows semantic versioning, with versions defined in the `version.go` file. The version string has a "v" prefix followed by the version number.

```mermaid
flowchart LR
    DevPhase["Development Phase\nversion.go: v2.4.0+"] --> PrepPhase["Release Preparation\nRemove + suffix"]
    PrepPhase --> ReleasePhase["Release\nversion.go: v2.4.0"]
    ReleasePhase --> NextDevPhase["Next Development Phase\nversion.go: v2.5.0+"]
```

The "+" suffix in the version string indicates a development version. During release preparation, this suffix is removed, and after release, the version is bumped to the next development version.

Sources: [version.go:7-7]()

## Release Workflow

The release process involves several steps, from preparing the code to publishing the release:

```mermaid
flowchart TD
    Step1["1. Update version.go"] --> Step2["2. Commit changes"]
    Step2 --> Step3["3. Create git tag"]
    Step3 --> Step4["4. Push tag to GitHub"]
    Step4 --> Step5["5. Run do-release.sh script"]
    Step5 --> Step6["6. GoReleaser builds binaries"]
    Step6 --> Step7["7. Archives created"]
    Step7 --> Step8["8. Checksums generated"]
    Step8 --> Step9["9. Release published to GitHub"]
    Step9 --> Step10["10. Update version.go to next dev version"]
```

Sources: [version.go](), [scripts/do-release.sh]()

## Release Automation with GoReleaser

Termshark uses GoReleaser to automate the build and release process. GoReleaser handles cross-compilation, archiving, checksum generation, and GitHub release creation.

### GoReleaser Configuration

The `.goreleaser.yml` file contains the configuration for GoReleaser:

```mermaid
flowchart TD
    ConfigFile[".goreleaser.yml"] --> BuildsConfig["Build Configuration"]
    ConfigFile --> ArchivesConfig["Archive Configuration"]
    ConfigFile --> ChecksumsConfig["Checksum Configuration"]
    ConfigFile --> ChangelogConfig["Changelog Configuration"]
    
    BuildsConfig --> TargetPlatforms["Target Platforms"]
    TargetPlatforms --> OSTypes["OS: Linux, macOS, Windows, *BSD"]
    TargetPlatforms --> ArchTypes["Arch: amd64, arm, arm64"]
    
    ArchivesConfig --> ArchiveFormat["Archive Format"]
    ArchiveFormat --> TarGzFormat["tar.gz (default)"]
    ArchiveFormat --> ZipFormat["zip (Windows)"]
    
    ArchivesConfig --> ArchiveNaming["Archive Naming"]
    ArchiveNaming --> OsArchReplacements["OS/Arch Replacements"]
```

The configuration specifies:

- Build targets for multiple operating systems and architectures
- Archive formats and naming conventions
- Checksum generation
- Changelog management

Sources: [.goreleaser.yml:3-64]()

### Supported Platforms

GoReleaser is configured to build Termshark for the following platforms:

| Operating System | Architectures           |
|------------------|-------------------------|
| Linux            | amd64, arm, arm64       |
| macOS            | amd64, arm64            |
| Windows          | amd64                   |
| FreeBSD          | amd64                   |
| NetBSD           | amd64                   |
| OpenBSD          | amd64                   |

Sources: [.goreleaser.yml:10-39]()

## Release Script

The `scripts/do-release.sh` script automates the release process by:

1. Fetching git tags for accurate versioning
2. Setting the `TERMSHARK_GIT_DESCRIBE` environment variable
3. Downloading and running GoReleaser

```mermaid
flowchart TD
    ScriptFile["do-release.sh"] --> FetchTags["Fetch git tags"]
    FetchTags --> SetEnvVar["Set TERMSHARK_GIT_DESCRIBE env var"]
    SetEnvVar --> DownloadTool["Download GoReleaser"]
    DownloadTool --> RunTool["Run GoReleaser"]
    RunTool --> TestMode["Test Mode (--snapshot)"]
    RunTool --> ReleaseMode["Release Mode"]
```

The script has two operational modes:
- **Test mode** (default): Uses `--snapshot` and `--skip-sign` flags for testing
- **Release mode**: Commented out by default, performs an actual release

Sources: [scripts/do-release.sh:1-14]()

## Step-by-Step Release Guide

### 1. Prepare the Release

1. **Update Version**:
   - Edit `version.go` to set the release version
   - Remove the "+" suffix
   - Example: Change `var Version string = "v2.4.0+"` to `var Version string = "v2.4.0"`

2. **Commit Changes**:
   ```bash
   git add version.go
   git commit -m "Release v2.4.0"
   ```

3. **Create and Push Tag**:
   ```bash
   git tag v2.4.0
   git push origin v2.4.0
   ```

Sources: [version.go:7-7]()

### 2. Build and Publish Release

1. **Edit Release Script** (if needed):
   - Modify `scripts/do-release.sh` to use release mode instead of test mode
   - Comment out line 10 and uncomment line 12

2. **Run Release Script**:
   ```bash
   ./scripts/do-release.sh
   ```

3. **Verify Release**:
   - Check GitHub Releases to ensure all artifacts were uploaded
   - Verify checksums for important files

Sources: [scripts/do-release.sh:9-12]()

### 3. Post-Release Tasks

1. **Update to Next Development Version**:
   - Edit `version.go` to set the next development version
   - Add the "+" suffix
   - Example: Change `var Version string = "v2.4.0"` to `var Version string = "v2.5.0+"`

2. **Commit Changes**:
   ```bash
   git add version.go
   git commit -m "Bump version to v2.5.0+"
   git push
   ```

Sources: [version.go:7-7]()

## Security Considerations

The release process may involve secure elements, as suggested by the encrypted configuration file (`configs/termshark-dd01307f2423.json.enc`). This file likely contains credentials or other sensitive information needed for the release process.

Sources: [configs/termshark-dd01307f2423.json.enc]()

## Troubleshooting

If issues occur during the release process:

1. **GoReleaser Errors**:
   - Check the GoReleaser output for specific error messages
   - Verify that all required dependencies are installed

2. **GitHub API Issues**:
   - Ensure GitHub credentials are properly configured
   - Check GitHub API rate limits

3. **Build Failures**:
   - Verify that the code builds correctly locally before attempting a release
   - Check for platform-specific build issues

Sources: [.goreleaser.yml](), [scripts/do-release.sh]()

## Conclusion

Termshark's release process is designed to be straightforward and reproducible, leveraging GoReleaser to automate most of the work. By following the steps outlined in this document, maintainers can create consistent releases across multiple platforms.

For information on building Termshark from source for development purposes, see [Build System](#6.1).