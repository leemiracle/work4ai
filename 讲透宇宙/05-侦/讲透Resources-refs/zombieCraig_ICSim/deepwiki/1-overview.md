<!-- source: DeepWiki mcp.deepwiki.com · repo zombieCraig/ICSim · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive introduction to the Instrument Cluster Simulator (ICSim) for SocketCAN, a tool designed to simulate automotive instrument clusters and controls using the Controller Area Network (CAN) bus protocol. The system enables users to simulate vehicle interactions and provides a platform for CAN bus experimentation and security training.

For installation instructions, see [Installation and Setup](#1.1).
For detailed system architecture information, see [System Architecture](#1.2).

## Purpose and Scope

ICSim simulates two primary automotive components:

1. An instrument cluster display (dashboard)
2. A control panel interface (steering wheel controls, pedals, etc.)

These components communicate over a virtual CAN bus, allowing users to:
- Observe how CAN messages affect vehicle instruments
- Send control commands and see real-time responses
- Practice CAN bus analysis and hacking techniques in a safe environment
- Learn automotive network security principles

Sources: [README.md:1-6](), [README.md:40-59]()

## System Components

```mermaid
graph TD
    subgraph "Main Applications"
        icsim["icsim\nInstrument Cluster Simulator"]
        controls["controls\nVehicle Control Panel"]
    end
    
    subgraph "Communication Layer"
        vcan0["vcan0\nVirtual CAN Bus Interface"]
    end
    
    subgraph "Support Libraries"
        libcan["lib.c/lib.o\nCAN Frame Parsing"]
        sdl["SDL2/SDL2_Image\nGraphics Rendering"]
    end
    
    controls -->|"Sends CAN messages"| vcan0
    vcan0 -->|"Transmits CAN frames"| icsim
    icsim -->|"Uses"| libcan
    icsim -->|"Uses"| sdl
    controls -->|"Uses"| sdl
```

The ICSim system consists of the following key components:

| Component | File | Description |
|-----------|------|-------------|
| Instrument Cluster | `icsim.c` | Displays vehicle dashboard with speedometer, turn signals, etc. |
| Control Panel | `controls.c` | Simulates vehicle controls through keyboard/controller input |
| CAN Frame Library | `lib.c` | Provides functions for parsing and formatting CAN frames |
| Virtual CAN | `setup_vcan.sh` | Sets up the virtual CAN bus interface for communication |

Sources: [README.md:6-17](), [README.md:44-59]()

## How It Works

### Data Flow

```mermaid
sequenceDiagram
    participant User
    participant controls as "controls.c"
    participant vcan0 as "vcan0 (Virtual CAN Bus)"
    participant icsim as "icsim.c"
    participant display as "Vehicle Dashboard Display"
    
    User->>controls: Input (keyboard/joystick)
    Note over controls: Maps user input to CAN messages
    controls->>vcan0: send_pkt()
    Note over vcan0: CAN frames with arbitration IDs
    vcan0->>icsim: CAN frame reception
    Note over icsim: parse_canframe()
    icsim->>display: Update dashboard elements
    display->>User: Visual feedback
```

1. The user interacts with the `controls` application using keyboard or controller inputs
2. `controls` translates these inputs into appropriate CAN messages
3. CAN messages are sent over the virtual CAN bus (`vcan0`)
4. The `icsim` application continuously monitors the CAN bus
5. When relevant CAN messages are received, `icsim` updates the instrument cluster display
6. The user observes the changes in the instrument cluster

Sources: [README.md:44-59]()

## Key Features

### Basic Simulation Mode

The default mode allows users to:
- Control the instrument cluster using keyboard/controller inputs
- Generate and observe CAN traffic
- Experience realistic vehicle interface interactions

### CAN Hacking Training Mode

This specialized mode introduces randomization to facilitate CAN security training:

```mermaid
graph LR
    subgraph "Training Configuration"
        seed["Random Seed\nSynchronizes randomization"]
        difficulty["Difficulty Level\nControls complexity"]
    end
    
    subgraph "controls.c"
        randomControls["Randomized CAN Messages\n-s and -l parameters"]
    end
    
    subgraph "icsim.c"
        randomIcsim["Randomized CAN Processing\n-r parameter"]
    end
    
    seed -->|"Same seed"| randomControls
    seed -->|"Same seed"| randomIcsim
    difficulty -->|"Sets complexity"| randomControls
    
    randomControls -->|"Randomized CAN traffic"| vcan["vcan0"]
    vcan -->|"Randomized messages"| randomIcsim
```

The training mode offers:

- Randomized arbitration IDs
- Randomized byte positions for data
- Difficulty levels (1-2) that determine randomization complexity
- Realistic CAN "noise" to simulate normal vehicle network traffic

To use the training mode, start `icsim` with the `-r` flag and then provide the displayed seed to `controls` using the `-s` flag.

Sources: [README.md:81-109]()

## System Requirements

The ICSim system requires:

- Linux operating system with SocketCAN support
- SDL2 and SDL2_Image libraries for graphics
- can-utils package for CAN utilities
- Virtual CAN kernel modules or physical CAN interface

For installation instructions and troubleshooting, see [Installation and Setup](#1.1).

Sources: [README.md:6-17](), [README.md:26-38](), [README.md:61-80]()

## Next Steps

- [Installation and Setup](#1.1) - Learn how to install dependencies and set up the virtual CAN environment
- [System Architecture](#1.2) - Explore the detailed system architecture and component interactions
- [Instrument Cluster Simulator](#2.1) - Understand the icsim component in depth
- [Control Panel](#2.2) - Learn about the controls component and its implementation
- [Usage Guide](#3) - Get started with using ICSim for various purposes

---

