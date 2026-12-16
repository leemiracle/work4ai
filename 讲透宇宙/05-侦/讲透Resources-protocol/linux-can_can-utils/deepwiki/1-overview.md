<!-- source: DeepWiki mcp.deepwiki.com · repo linux-can/can-utils · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [cmake/make_uninstall.cmake](cmake/make_uninstall.cmake)

</details>



This document provides an introduction to the linux-can/can-utils repository, a comprehensive collection of userspace utilities for interacting with the Linux Controller Area Network (CAN) subsystem, known as SocketCAN. These utilities enable monitoring, testing, configuring, and interfacing with CAN networks directly from Linux systems.

Sources: [README.md:5-8]()

## Purpose and Scope

The can-utils repository provides command-line tools that serve as the interface between users and the Linux kernel's SocketCAN subsystem. These utilities allow users to:

- Monitor and analyze CAN bus traffic
- Record and replay CAN messages
- Test and diagnose CAN networks
- Configure CAN interfaces
- Work with higher-level protocols built on CAN (ISO-TP, J1939)
- Bridge CAN networks with IP networks
- Convert between different CAN log formats

For build system details, see [Build System](#1.1).  
For installation instructions, see [Installation](#1.2).

Sources: [README.md:7-9](), [README.md:10-62]()

## Architecture Overview

### SocketCAN Subsystem Architecture

The following diagram illustrates the high-level architecture of the SocketCAN system and how can-utils interact with it:

```mermaid
flowchart TD
    subgraph "Physical Layer"
        canbus["CAN Bus Hardware"]
    end

    subgraph "Kernel Space"
        socketcan["SocketCAN Kernel Subsystem"]
        subgraph "Socket Interfaces"
            rawsock["CAN_RAW<br>(Raw CAN frames)"]
            bcmsock["CAN_BCM<br>(Broadcast Manager)"]
            isotpsock["CAN_ISOTP<br>(ISO-TP Protocol)"]
            j1939sock["CAN_J1939<br>(J1939 Protocol)"]
        end
        drivers["CAN Interface Drivers<br>(vcan, slcan, can_raw, etc)"]
    end

    subgraph "User Space (can-utils)"
        direction LR
        subgraph "Basic Utilities"
            candump["candump"]
            cansend["cansend"]
            cangen["cangen"]
            canplayer["canplayer"]
        end

        subgraph "Protocol-Specific Utilities"
            isotptools["ISO-TP Tools<br>(isotpsend, isotprecv, etc)"]
            j1939tools["J1939 Tools<br>(j1939cat, j1939spy, etc)"]
        end

        subgraph "Analysis Tools"
            canbusload["canbusload"]
            cansniffer["cansniffer"]
        end

        subgraph "Configuration Tools"
            slcan["SLCAN Tools<br>(slcan_attach, slcand)"]
            cangw["cangw"]
        end

        subgraph "Libraries"
            lib["lib.c/lib.h<br>Common Functionality"]
            libj1939["libj1939.c/libj1939.h<br>J1939 Protocol Support"]
        end
    end

    canbus <--> drivers
    drivers <--> socketcan
    socketcan <--> rawsock & bcmsock & isotpsock & j1939sock
    
    rawsock <--> Basic Utilities
    rawsock <--> Analysis Tools
    isotpsock <--> isotptools
    j1939sock <--> j1939tools
    bcmsock <--> canplayer
    
    Basic Utilities & Protocol-Specific Utilities & Analysis Tools --> lib
    j1939tools --> libj1939
    libj1939 --> lib
```

Sources: [Makefile:64-132](), [README.md:10-49]()

### Data Flow in CAN Utilities

The following diagram shows how data flows between the utilities and the CAN subsystem:

```mermaid
flowchart LR
    subgraph "Physical CAN Network"
        canbus["CAN Bus"]
    end
    
    subgraph "Linux Kernel"
        socketcan["SocketCAN Subsystem"]
    end
    
    subgraph "can-utils Tools"
        subgraph "Input Tools"
            cansend["cansend<br>Send single frame"]
            cangen["cangen<br>Generate frames"]
            canplayer["canplayer<br>Replay log files"]
        end
        
        subgraph "Monitoring Tools"
            candump["candump<br>Monitor and log"]
            cansniffer["cansniffer<br>Visualize changes"]
            canbusload["canbusload<br>Measure bus load"]
        end
        
        subgraph "Processing"
            logs["CAN Log Files<br>(.log format)"]
            converters["Format Converters<br>log2asc, asc2log"]
        end
    end
    
    canbus <--> socketcan
    socketcan <--> Input Tools
    socketcan <--> Monitoring Tools
    candump --> logs
    logs --> canplayer
    logs <--> converters
```

Sources: [README.md:10-17](), [README.md:54-57]()

## Utility Categories

The can-utils repository includes over 30 utilities organized into several functional categories:

### Basic CAN Tools

These tools form the core of can-utils, allowing users to interact directly with the CAN bus:

| Utility | Description | Source File |
|---------|-------------|-------------|
| `candump` | Display, filter and log CAN data to files | [candump.c]() |
| `cansend` | Send a single CAN frame | [cansend.c]() |
| `cangen` | Generate random or specified CAN traffic | [cangen.c]() |
| `canplayer` | Replay CAN logfiles | [canplayer.c]() |
| `cansequence` | Send and check sequence of frames with incrementing payload | [cansequence.c]() |
| `cansniffer` | Display CAN data content differences | [cansniffer.c]() |

Sources: [README.md:10-17](), [Makefile:112-126]()

### Protocol-Specific Utilities

These tools support higher-level protocols built on top of CAN:

#### ISO-TP Tools

| Utility | Description |
|---------|-------------|
| `isotpsend` | Send an ISO-TP PDU (ISO 15765-2) |
| `isotprecv` | Receive ISO-TP PDUs |
| `isotpsniffer` | Monitor ISO-TP PDUs |
| `isotpdump` | Monitor and interpret CAN messages |
| `isotpserver` | TCP/IP to ISO-TP bridge server |
| `isotptun` | Create IP tunnel over ISO-TP |
| `isotpperf` | ISO-TP protocol performance visualization |

#### J1939 Tools

| Utility | Description |
|---------|-------------|
| `j1939acd` | Address claim daemon |
| `j1939cat` | Transfer files over J1939 |
| `j1939spy` | Monitor J1939 messages |
| `j1939sr` | Send/receive from stdin/stdout |
| `testj1939` | Test packet transmission |

Sources: [README.md:34-48](), [Makefile:80-98]()

### Analysis and Testing Tools

| Utility | Description |
|---------|-------------|
| `canbusload` | Calculate and display CAN bus load |
| `can-calc-bit-timing` | Calculate CAN bit timing parameters |
| `canfdtest` | Full-duplex test program |
| `canerrsim` | CAN error message simulator |

Sources: [README.md:28-33](), [Makefile:113-118]()

### Interface Configuration Tools

| Utility | Description |
|---------|-------------|
| `slcan_attach` | Configure serial line CAN interface |
| `slcand` | Daemon for serial line CAN configuration |
| `slcanpty` | Create PTY for slcan ASCII protocol |
| `cangw` | Configure CAN gateway via netlink |

Sources: [README.md:25-27](), [README.md:58-62](), [Makefile:64-65](), [Makefile:100-103]()

### Log File Converters

| Utility | Description |
|---------|-------------|
| `asc2log` | Convert ASC logfile to compact format |
| `log2asc` | Convert compact logfile to ASC format |
| `log2long` | Convert compact format to readable format |

Sources: [README.md:54-57](), [Makefile:112-124]()

### Network Integration Tools

| Utility | Description |
|---------|-------------|
| `canlogserver` | Server for logging CAN frames |
| `bcmserver` | Interactive BCM configuration |

Sources: [README.md:19-23](), [Makefile:130-132]()

## Socket Interfaces

SocketCAN implements several different socket interfaces, each serving a specific purpose:

```mermaid
flowchart TD
    subgraph "SocketCAN Socket Types"
        direction LR
        
        raw["CAN_RAW<br>PF_CAN, SOCK_RAW"]
        bcm["CAN_BCM<br>PF_CAN, SOCK_DGRAM"]
        isotp["CAN_ISOTP<br>PF_CAN, SOCK_DGRAM"]
        j1939["CAN_J1939<br>PF_CAN, SOCK_DGRAM"]
    end
    
    subgraph "Frame Types"
        classic["Classical CAN<br>8 bytes max"]
        fd["CAN FD<br>64 bytes max"]
        xl["CAN XL<br>2048 bytes max"]
    end
    
    subgraph "can-utils Applications"
        rawapps["candump, cansend,<br>cangen, cansniffer"]
        bcmapps["canplayer, bcmserver"]
        isotpapps["isotpsend, isotprecv,<br>isotpsniffer, isotptun"]
        j1939apps["j1939cat, j1939spy,<br>j1939sr, j1939acd"]
    end
    
    classic --> raw
    fd --> raw
    xl --> raw
    
    raw --> bcm
    raw --> isotp
    
    raw --> rawapps
    bcm --> bcmapps
    isotp --> isotpapps
    j1939 --> j1939apps
```

Sources: [Makefile:52-62]()

### Socket Interface Descriptions

| Socket Type | Description |
|-------------|-------------|
| `CAN_RAW` | Basic CAN frame transmission and reception |
| `CAN_BCM` | Broadcast Manager for cyclic and event-driven frame transmission |
| `CAN_ISOTP` | ISO 15765-2 Transport Protocol support |
| `CAN_J1939` | SAE J1939 protocol support |

Sources: [Makefile:52-62]()

## Core Libraries

The utilities in can-utils share common functionality through reusable libraries:

| Library | Purpose | Source |
|---------|---------|--------|
| `lib.c`/`lib.h` | Basic CAN functions and frame parsing/formatting | [lib.h](), [lib.c]() |
| `libj1939.c`/`libj1939.h` | J1939 protocol support | [libj1939.h](), [libj1939.c]() |
| `canframelen.c`/`canframelen.h` | CAN frame length calculation | [canframelen.h](), [canframelen.c]() |

The dependencies between utilities and libraries are defined in the Makefile:

```mermaid
flowchart TD
    subgraph "Common Libraries"
        lib["lib.c/lib.h"]
        libj1939["libj1939.c/libj1939.h"]
        canframelen["canframelen.c/canframelen.h"]
    end
    
    subgraph "CAN Utilities"
        candump["candump"]
        cansend["cansend"]
        cangen["cangen"]
        canplayer["canplayer"]
        j1939tools["J1939 Tools"]
        canbusload["canbusload"]
    end
    
    lib --> candump & cansend & cangen & canplayer
    libj1939 --> j1939tools
    libj1939 --> lib
    canframelen --> canbusload
```

Sources: [Makefile:147-184]()

## Build System

The project supports two build systems:

1. Traditional Makefile-based build
2. CMake-based build (for cross-platform support)

For detailed information about the build system configuration and options, see [Build System](#1.1).

For installation instructions, see [Installation](#1.2).

Sources: [Makefile:1-40](), [README.md:63-73]()

---

