<!-- source: DeepWiki mcp.deepwiki.com · repo zombieCraig/ICSim · page 2 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls.c](controls.c)
- [icsim.c](icsim.c)

</details>



This page provides an overview of the primary components that make up the ICSim (Instrument Cluster Simulator) system. It describes the main functional units, their responsibilities, and how they interact with each other. For details about specific components, see the dedicated pages for [Instrument Cluster Simulator](#2.1), [Control Panel](#2.2), and [CAN Frame Library](#2.3).

## Component Overview

ICSim consists of two main executable components that communicate over a virtual CAN bus interface, plus a supporting library for CAN frame handling.

```mermaid
graph TD
    subgraph "Core Components"
        controls["controls (CAN Input Simulator)"]
        icsim["icsim (Instrument Cluster Display)"]
        lib["lib.c (CAN Frame Parsing Library)"]
    end
    
    subgraph "Interface"
        can["Virtual CAN Bus (vcan0)"]
    end
    
    controls -->|"Sends CAN messages"| can
    can -->|"Receives CAN messages"| icsim
    icsim -->|"Uses"| lib
    
    classDef component fill:#f5f5f5,stroke:#333,stroke-width:1px
    class controls,icsim,lib component
```

Sources: [controls.c:168-172](), [icsim.c:358-373](), [icsim.c:22]()

## Component Responsibilities

Each component in the ICSim system has specific responsibilities:

| Component | File | Primary Responsibility |
|-----------|------|------------------------|
| Instrument Cluster Simulator | icsim.c | Displays a simulated car dashboard that responds to CAN messages |
| Control Panel | controls.c | Accepts user input and translates it into CAN messages |
| CAN Frame Library | lib.c | Provides utilities for parsing and formatting CAN frames |

Sources: [icsim.c:1-5](), [controls.c:1-7]()

## Control Panel (controls)

The Control Panel component provides a user interface for simulating vehicle controls. It translates user input from keyboard or game controllers into CAN messages that are sent to the Instrument Cluster.

### Key Features

- Sends CAN messages for door locks, turn signals, and vehicle speed
- Supports keyboard and joystick/gamepad input
- Provides visual feedback through an SDL2 interface
- Can generate randomized CAN packets for hacking/training purposes
- Supports playback of background CAN traffic

### Control Panel Data Flow

```mermaid
graph TD
    subgraph "controls.c"
        input["Input Processing"]
        canGen["CAN Message Generation"]
        send["send_pkt()"]
    end
    
    user["User Input"] -->|"Keyboard/Joystick"| input
    input -->|"Maps to vehicle state"| canGen
    canGen -->|"Creates CAN frame"| send
    send -->|"Transmits to CAN bus"| can["CAN Bus (vcan0)"]
```

Sources: [controls.c:168-172](), [controls.c:615-802]()

### CAN Message Generation

The Control Panel generates several types of CAN messages based on user input:

| Function | Purpose | CAN ID (Default) | Data Position |
|----------|---------|------------------|---------------|
| `send_lock()` | Lock vehicle doors | 411 | 2 |
| `send_unlock()` | Unlock vehicle doors | 411 | 2 |
| `send_speed()` | Update vehicle speed | 580 | 3-4 |
| `send_turn_signal()` | Activate turn signals | 392 | 0 |

Sources: [controls.c:183-248]()

## Instrument Cluster Simulator (icsim)

The Instrument Cluster Simulator displays a graphical representation of a vehicle dashboard that responds to CAN messages. It monitors the CAN bus for specific message IDs and updates the display accordingly.

### Key Features

- Displays speedometer, door status, and turn signals
- Processes CAN messages to update the display
- Supports randomized CAN IDs for security training
- Renders using SDL2 graphics library

### Instrument Cluster Data Flow

```mermaid
graph TD
    can["CAN Bus (vcan0)"] -->|"CAN Messages"| recv["Message Reception"]
    
    subgraph "icsim.c"
        recv
        parse["Message Parsing"]
        update["Update Display Elements"]
        render["Render UI"]
    end
    
    recv -->|"Filters by CAN ID"| parse
    parse -->|"Updates internal state"| update
    update --> render
```

Sources: [icsim.c:445-488]()

### Display Updates

The Instrument Cluster updates specific display elements based on the received CAN messages:

| Function | Triggered by CAN ID | Purpose |
|----------|---------------------|---------|
| `update_speed_status()` | 580 (default) | Updates the speedometer |
| `update_door_status()` | 411 (default) | Updates door lock indicators |
| `update_signal_status()` | 392 (default) | Updates turn signal indicators |

Sources: [icsim.c:236-297]()

## Communication Protocol

The Control Panel and Instrument Cluster communicate exclusively through CAN messages. Each message consists of a CAN ID and a data payload, with specific positions in the data payload representing different vehicle states.

```mermaid
sequenceDiagram
    participant Controls as "controls.c"
    participant CAN as "CAN Bus (vcan0)"
    participant ICSim as "icsim.c"
    
    Note over Controls,ICSim: Default message formats
    
    Controls->>CAN: ID:411, Data[2]=door_state
    CAN->>ICSim: ID:411, Data[2]=door_state
    ICSim->>ICSim: update_door_status()
    
    Controls->>CAN: ID:392, Data[0]=signal_state
    CAN->>ICSim: ID:392, Data[0]=signal_state
    ICSim->>ICSim: update_signal_status()
    
    Controls->>CAN: ID:580, Data[3-4]=speed
    CAN->>ICSim: ID:580, Data[3-4]=speed
    ICSim->>ICSim: update_speed_status()
```

Sources: [controls.c:183-248](), [icsim.c:236-297](), [icsim.c:486-488]()

## Training Mode

Both components support a training mode where CAN message IDs and data positions are randomized. This feature is designed for security training purposes, allowing users to practice reverse engineering CAN bus traffic.

```mermaid
graph TD
    subgraph "Randomization Parameters"
        seed["Random Seed"]
        difficulty["Difficulty Level"]
    end
    
    seed -->|"Synchronizes randomization"| controls["controls.c"]
    seed -->|"Synchronizes randomization"| icsim["icsim.c"]
    difficulty -->|"Controls packet complexity"| controls
    
    controls -->|"Randomized CAN messages"| can["CAN Bus"]
    can -->|"Randomized CAN messages"| icsim
```

Sources: [controls.c:175-181](), [controls.c:523-559](), [icsim.c:395-407]()

## Model-Specific Support

The system includes support for specific vehicle models, with hardcoded CAN IDs and data positions for each model:

| Model | Speed ID | Speed Position | RPM ID | RPM Position |
|-------|----------|----------------|--------|--------------|
| BMW X1 | 0x1B4 | 0 | 0x0AA | 4 |
| Default | 580 (0x244) | 3 | N/A | N/A |

Sources: [controls.c:85-93](), [icsim.c:47-54](), [controls.c:535-541](), [icsim.c:408-415]()

## Code Structure Overview

The ICSim codebase is structured around these core components, with additional supporting files for environment setup and building:

```mermaid
graph LR
    subgraph "Core Components"
        controls["controls.c\nControl Panel Simulator"]
        icsim["icsim.c\nInstrument Cluster Simulator"]
        lib["lib.c\nCAN Frame Library"]
    end
    
    subgraph "Supporting Files"
        setup["setup_vcan.sh\nVirtual CAN Setup"]
        makefile["Makefile/meson.build\nBuild System"]
        assets["data/*.png\nGraphical Assets"]
    end
    
    makefile --> controls
    makefile --> icsim
    makefile --> lib
    
    controls --> assets
    icsim --> assets
    icsim --> lib
```

Sources: [controls.c](), [icsim.c]()

## Initialization Flow

When the ICSim system starts up, the components initialize in the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant Setup as "setup_vcan.sh"
    participant Controls as "controls"
    participant ICSim as "icsim"
    
    User->>Setup: Execute script
    Setup->>Setup: Load CAN modules
    Setup->>Setup: Create vcan0 interface
    
    User->>Controls: Launch with options
    Controls->>Controls: Initialize SDL
    Controls->>Controls: Setup CAN socket
    Controls->>Controls: Start background CAN traffic
    
    User->>ICSim: Launch with matching options
    ICSim->>ICSim: Initialize SDL
    ICSim->>ICSim: Setup CAN socket
    ICSim->>ICSim: Draw initial dashboard
    
    Controls->>ICSim: Send CAN messages
    ICSim->>ICSim: Update dashboard display
```

Sources: [controls.c:447-617](), [icsim.c:309-443]()

## Conclusion

The ICSim system provides a complete environment for simulating and visualizing CAN bus communication in automotive systems. The Control Panel and Instrument Cluster components work together to create a realistic simulation, while the training mode offers valuable tools for security research and education.

For more detailed information about specific components, see the dedicated pages for [Instrument Cluster Simulator](#2.1), [Control Panel](#2.2), and [CAN Frame Library](#2.3).

---

