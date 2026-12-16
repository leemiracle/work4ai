# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [meson.build](meson.build)
- [setup_vcan.sh](setup_vcan.sh)

</details>



This page provides detailed instructions for installing the ICSim (Instrument Cluster Simulator) environment, building the application from source, and setting up the virtual CAN network required for simulation. For information about the overall system architecture, see [System Architecture](#1.2).

## Prerequisites

Before installing ICSim, ensure your system meets the following requirements:

| Dependency | Purpose | Ubuntu Installation Command |
|------------|---------|----------------------|
| SDL2 | Graphics rendering | `sudo apt-get install libsdl2-dev` |
| SDL2_Image | Image loading for GUI | `sudo apt-get install libsdl2-image-dev` |
| can-utils | CAN bus utilities | `sudo apt-get install can-utils` |

Sources: [README.md:8-17]()

## Installation Process

```mermaid
flowchart TB
    A["Install Dependencies"] --> B["Set Up Virtual CAN"]
    B --> C["Build ICSim"]
    C --> D["Verify Installation"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

Sources: [README.md:6-26]()

### Installing Dependencies

1. On Ubuntu-based systems, install the required dependencies with:
   ```
   sudo apt-get install libsdl2-dev libsdl2-image-dev can-utils
   ```

2. For other Linux distributions, install equivalent packages using your distribution's package manager.

Sources: [README.md:15-17]()

### Setting Up the Virtual CAN Interface

Before running ICSim, you need to set up a virtual CAN interface. You can use the provided script or set it up manually.

#### Option 1: Using the Setup Script

Execute the included setup script:
```
sudo ./setup_vcan.sh
```

#### Option 2: Manual Setup

Run the following commands:
```
sudo modprobe can
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set up vcan0
```

To verify the interface was created correctly, run:
```
ifconfig vcan0
```
You should see a vcan0 interface listed.

```mermaid
flowchart TB
    A["Load Kernel Modules:
    modprobe can
    modprobe vcan"] --> B["Create Virtual CAN:
    ip link add dev vcan0 type vcan"]
    B --> C["Activate Interface:
    ip link set up vcan0"]
    C --> D["Verify Interface:
    ifconfig vcan0"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

Sources: [README.md:26-38](), [setup_vcan.sh:1-4]()

## Building ICSim

ICSim can be built using either the Makefile or the Meson build system.

### Option 1: Using Make

```
make
```

This will compile both the `icsim` and `controls` executables.

### Option 2: Using Meson

```
meson setup builddir && cd builddir
meson compile
```

```mermaid
flowchart LR
    subgraph "Build Systems"
        M1["Makefile"]
        M2["meson.build"]
    end
    
    subgraph "Source Files"
        S1["icsim.c"]
        S2["controls.c"]
        S3["lib.c/lib.o"]
    end
    
    subgraph "Build Process"
        C["GCC Compiler"]
    end
    
    subgraph "Output Executables"
        E1["icsim"]
        E2["controls"]
    end
    
    M1 --> C
    M2 --> C
    S1 --> C
    S2 --> C
    S3 --> C
    C --> E1
    C --> E2
    
    style M1 fill:#f9f9f9,stroke:#333
    style M2 fill:#f9f9f9,stroke:#333
    style S1 fill:#f9f9f9,stroke:#333
    style S2 fill:#f9f9f9,stroke:#333
    style S3 fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style E1 fill:#f9f9f9,stroke:#333
    style E2 fill:#f9f9f9,stroke:#333
```

Sources: [Makefile:1-17](), [meson.build:1-26](), [README.md:19-24]()

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| lib.o not linking | Architecture mismatch | Compile can-utils from source and copy the lib.o file to the ICSim directory |
| "read: Bad address" | Outdated SDL libraries | Update to latest SDL2 libraries or create symlinks to SDL.h files |
| canplayer error | can-utils not in PATH | Ensure can-utils is properly installed and in your PATH |
| Controller not responding | Controls window not active | Make sure the controls window is selected and active |
| Missing SDL.h | SDL2 headers not found | Edit the Makefile CFLAGS to point to your SDL headers location |

Some systems (like Arch Linux) may require additional libraries like sdl2_gfx.

Sources: [README.md:61-79]()

## Verifying Your Installation

After successfully building and setting up the environment:

1. Start the Instrument Cluster simulator:
   ```
   ./icsim vcan0
   ```

2. In a separate terminal, start the controls application:
   ```
   ./controls vcan0
   ```

If everything is set up correctly, the controls should interact with the instrument cluster simulator. Pressing buttons on the controller will generate CAN packets that update the instrument cluster display.

Sources: [README.md:40-59]()

## Next Steps

Once you have successfully installed and set up ICSim, refer to [Basic Usage](#3.1) for instructions on how to use the simulator effectively. For advanced usage including the CAN hacking training mode, see [CAN Hacking Training Mode](#3.2).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [controls.c](controls.c)
- [icsim.c](icsim.c)
- [lib.o](lib.o)

</details>



This page documents the overall system architecture of the ICSim (Instrument Cluster Simulator) project. It explains how the main components interact and how data flows through the system. For detailed information about installing and using the simulator, see [Installation and Setup](#1.1). For information about the individual components, see [Core Components](#2).

## Overview

ICSim is designed to simulate the interaction between a vehicle's control systems and its instrument cluster via the CAN (Controller Area Network) bus. The architecture consists of two main applications that communicate over a CAN bus interface, allowing users to simulate vehicle control inputs and observe their effects on the instrument cluster display.

```mermaid
graph TD
    subgraph "System Components"
        controls["controls (Control Panel)"]
        icsim["icsim (Instrument Cluster)"]
        can["CAN Bus Interface (vcan0)"]
        lib["lib.c (CAN Frame Library)"]
    end

    controls -- "sends CAN messages" --> can
    can -- "receives CAN messages" --> icsim
    icsim -- "uses" --> lib
    
    style controls stroke-width:2px
    style icsim stroke-width:2px
    style can stroke-width:1px
    style lib stroke-width:1px
```

Sources: [icsim.c:434-489](), [controls.c:493-517](), [controls.c:560-573]()

## Core Components

The system consists of the following primary components:

1. **Instrument Cluster Simulator (icsim)** - Visualizes the instrument panel and responds to CAN messages
2. **Control Panel (controls)** - Provides a user interface for vehicle controls and generates CAN messages
3. **CAN Bus Interface** - Communication channel between the control panel and instrument cluster
4. **CAN Frame Library (lib.c/lib.o)** - Utilities for handling CAN frame parsing and formatting

### Instrument Cluster Simulator (icsim)

The Instrument Cluster Simulator creates a graphical representation of a vehicle's instrument panel and updates it based on CAN messages received over the CAN bus.

```mermaid
graph TD
    subgraph "icsim Component Architecture"
        socket["Socket Interface"]
        parser["CAN Message Parser"]
        renderer["SDL Renderer"]
        
        subgraph "Display Elements"
            speed["Speedometer"]
            doors["Door Locks"]
            signals["Turn Signals"]
        end
    end
    
    socket -- "receive CAN frames" --> parser
    parser -- "update_speed_status()" --> speed
    parser -- "update_door_status()" --> doors
    parser -- "update_signal_status()" --> signals
    speed --> renderer
    doors --> renderer
    signals --> renderer
```

Sources: [icsim.c:235-251](), [icsim.c:270-297](), [icsim.c:253-269](), [icsim.c:429-443]()

### Control Panel (controls)

The Control Panel provides a user interface for interacting with the vehicle controls. It captures user input (keyboard, joystick) and translates it into CAN messages that are sent over the CAN bus.

```mermaid
graph TD
    subgraph "controls Component Architecture"
        input["Input Handler (SDL)"]
        translator["Input-to-CAN Translator"]
        sender["CAN Message Sender"]
        
        subgraph "Controls"
            doors["Door Controls"]
            signals["Turn Signals"]
            speed["Speed Controls"]
        end
    end
    
    input -- "User Input" --> translator
    doors --> translator
    signals --> translator
    speed --> translator
    translator -- "send_lock()/send_unlock()" --> sender
    translator -- "send_turn_signal()" --> sender
    translator -- "send_speed()" --> sender
```

Sources: [controls.c:577-613](), [controls.c:168-238](), [controls.c:615-804]()

## Communication Architecture

The components communicate via CAN messages sent over a CAN bus interface. Each message has a specific CAN ID and data structure that determines what vehicle function it affects.

```mermaid
sequenceDiagram
    participant User
    participant Controls as "controls.c"
    participant CAN as "CAN Bus (vcan0)"
    participant ICSim as "icsim.c"
    
    User->>Controls: Input (keyboard/joystick)
    Controls->>Controls: Map input to CAN message
    Controls->>CAN: Send CAN frame (send_pkt())
    Note over CAN: CAN frame with ID and data
    CAN->>ICSim: Receive CAN frame
    ICSim->>ICSim: Parse CAN data
    ICSim->>ICSim: Update display
    ICSim->>User: Visual feedback
```

Sources: [controls.c:168-172](), [icsim.c:462-488]()

### CAN Message Format

The system uses standard CAN frames for communication. Each frame includes an ID that identifies the type of message and data bytes that contain the actual information.

| Component | Default CAN ID | Data Position | Function |
|-----------|---------------|--------------|----------|
| Door Locks | 411 (0x19B) | Byte 2 | Controls the lock status of all doors |
| Turn Signals | 392 (0x188) | Byte 0 | Controls left and right turn signals |
| Speed | 580 (0x244) | Bytes 3-4 | Sets the vehicle speed display |

Sources: [icsim.c:34-45](), [controls.c:32-37]()

## Training Mode Architecture

ICSim includes a training mode designed for learning CAN bus hacking. In this mode, CAN IDs and data positions are randomized based on a seed value.

```mermaid
graph TD
    subgraph "Training Mode"
        seed["Seed Value"]
        difficulty["Difficulty Level"]
        
        rnd_ids["Randomized CAN IDs"]
        rnd_pos["Randomized Data Positions"]
        rnd_data["Randomized Data Padding"]
        
        controls_r["controls (with randomization)"]
        icsim_r["icsim (with randomization)"]
    end
    
    seed --> rnd_ids
    seed --> rnd_pos
    difficulty --> rnd_data
    
    rnd_ids --> controls_r
    rnd_pos --> controls_r
    rnd_data --> controls_r
    
    rnd_ids --> icsim_r
    rnd_pos --> icsim_r
    
    controls_r -- "randomized CAN messages" --> icsim_r
```

Sources: [controls.c:523-542](), [controls.c:175-181](), [icsim.c:395-407]()

### Randomization Logic

The randomization logic works as follows:

1. Both `icsim` and `controls` use the same seed value to ensure they generate the same randomization
2. CAN IDs are randomized to values between 1 and 2046
3. Data byte positions are randomized within the CAN data field
4. At higher difficulty levels, additional random data is added to unused bytes

| Difficulty Level | Effect |
|------------------|--------|
| 0 | Only ID and position randomization |
| 1 | Adds NULL padding to unused bytes |
| 2 | Randomizes all unused bytes |

Sources: [controls.c:28-31](), [controls.c:544-560](), [controls.c:175-181]()

## Software Dependencies

The system relies on several external libraries:

```mermaid
graph LR
    subgraph "ICSim Applications"
        icsim["icsim.c"]
        controls["controls.c"]
    end
    
    subgraph "External Dependencies"
        sdl["SDL2"]
        sdl_image["SDL2_Image"]
        can_utils["can-utils"]
        linux_can["Linux CAN API"]
    end
    
    controls --> sdl
    controls --> sdl_image
    controls --> linux_can
    
    icsim --> sdl
    icsim --> sdl_image
    icsim --> can_utils
    icsim --> linux_can
```

Sources: [icsim.c:7-22](), [controls.c:8-21](), [README.md:8-17]()

## Environment Setup

Before running the system, a virtual CAN interface needs to be set up. This is typically done using the `setup_vcan.sh` script or manually using the commands provided in the README.

```mermaid
graph TD
    subgraph "Environment Setup"
        can_mod["can kernel module"]
        vcan_mod["vcan kernel module"]
        vcan0["vcan0 interface"]
        
        can_mod --> vcan_mod
        vcan_mod --> vcan0
        
        vcan0 --> icsim
        vcan0 --> controls
    end
```

Sources: [README.md:30-35]()

This system architecture provides a lightweight but effective simulation of a vehicle's instrument cluster and control systems, making it suitable for education and testing purposes related to automotive CAN bus systems.

---

# Page: Core Components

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

# Page: Instrument Cluster Simulator (icsim)

# Instrument Cluster Simulator (icsim)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/ic.png](data/ic.png)
- [data/needle.png](data/needle.png)
- [data/spritesheet.png](data/spritesheet.png)
- [icsim.c](icsim.c)

</details>



The Instrument Cluster Simulator (icsim) is a graphical application that simulates a vehicle's instrument cluster display. It receives Controller Area Network (CAN) messages to display real-time vehicle information, including speedometer, door lock status, and turn signals. The simulator is designed to work in tandem with the Control Panel component ([Controls Panel](#2.2)) which sends CAN messages over a virtual CAN bus interface.

For information about the CAN frame parsing library used by icsim, see [CAN Frame Library](#2.3).

Sources: [icsim.c:1-5]()

## Architecture Overview

The icsim program implements a graphical dashboard that listens for CAN messages on a specified CAN interface (typically a virtual CAN interface named `vcan0`). When relevant CAN messages are received, icsim updates its display to reflect changes in the vehicle state.

### Component Diagram

```mermaid
graph TB
    subgraph "icsim Internal Architecture"
        canInterface["CAN Interface Module"]
        frameParser["CAN Frame Parser"]
        carState["Vehicle State"]
        displayRenderer["Display Renderer"]
        eventHandler["SDL Event Handler"]
    end

    canBus["CAN Bus (vcan0)"] --> canInterface
    canInterface --> frameParser
    frameParser --> carState
    carState --> displayRenderer
    eventHandler --> displayRenderer

    style canInterface fill:#fff,stroke:#000
    style frameParser fill:#fff,stroke:#000
    style carState fill:#fff,stroke:#000
    style displayRenderer fill:#fff,stroke:#000
    style eventHandler fill:#fff,stroke:#000
    style canBus fill:#fff,stroke:#000
```

Sources: [icsim.c:444-489]()

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant C as "CAN Bus"
    participant I as "icsim"
    participant F as "Frame Parser"
    participant S as "Vehicle State"
    participant R as "Renderer"

    C->>I: CAN frame with ID and data
    I->>F: Process received frame
    Note over F: Check frame ID to determine type
    alt Speed frame (ID 580 default)
        F->>S: Update current_speed
        S->>R: Call update_speed()
    else Door frame (ID 411 default)
        F->>S: Update door_status array
        S->>R: Call update_doors()
    else Signal frame (ID 392 default)
        F->>S: Update turn_status array
        S->>R: Call update_turn_signals()
    end
    R->>R: Present rendered frame
```

Sources: [icsim.c:235-297](), [icsim.c:486-488]()

## Core Components

### CAN Interface

The icsim application connects to a CAN bus interface (usually `vcan0`) to receive CAN frames. It creates a raw CAN socket and binds to the specified interface.

```mermaid
graph LR
    socket["socket()"] --> bind["bind()"]
    bind --> recvmsg["recvmsg()"]
    recvmsg --> parse["Parse CAN frame"]
    
    style socket fill:#fff,stroke:#000
    style bind fill:#fff,stroke:#000
    style recvmsg fill:#fff,stroke:#000
    style parse fill:#fff,stroke:#000
```

Sources: [icsim.c:359-387](), [icsim.c:462-474]()

### Vehicle State Tracking

The simulator maintains the vehicle state in several global variables:

| Variable | Type | Description |
|----------|------|-------------|
| `current_speed` | long | Current vehicle speed (in mph) |
| `door_status[4]` | int array | Lock status of each door (locked/unlocked) |
| `turn_status[2]` | int array | Status of left/right turn signals (on/off) |

Sources: [icsim.c:63-65](), [icsim.c:90-98]()

### Frame Processing

Incoming CAN frames are processed based on their ID. The simulator has three primary message handlers:

```mermaid
graph TB
    canFrame["CAN Frame"] --> idCheck["Check frame.can_id"]
    
    idCheck -->|Speed ID| updateSpeed["update_speed_status()"]
    idCheck -->|Door ID| updateDoor["update_door_status()"]
    idCheck -->|Signal ID| updateSignal["update_signal_status()"]
    
    updateSpeed --> updateUI["Update Display"]
    updateDoor --> updateUI
    updateSignal --> updateUI
    
    style canFrame fill:#fff,stroke:#000
    style idCheck fill:#fff,stroke:#000
    style updateSpeed fill:#fff,stroke:#000
    style updateDoor fill:#fff,stroke:#000
    style updateSignal fill:#fff,stroke:#000
    style updateUI fill:#fff,stroke:#000
```

Sources: [icsim.c:486-488]()

#### Speed Frame Handler

The `update_speed_status()` function processes CAN frames containing speed information:

- Extracts speed data from the CAN frame
- Converts to speed in MPH (or uses model-specific conversion for BMW)
- Updates the global `current_speed` variable
- Calls `update_speed()` to redraw the speedometer

Sources: [icsim.c:235-251]()

#### Door Frame Handler

The `update_door_status()` function processes CAN frames containing door lock information:

- Checks each relevant bit in the frame data
- Updates the `door_status` array for each door
- Calls `update_doors()` to redraw the door lock indicators

Sources: [icsim.c:271-297]()

#### Signal Frame Handler

The `update_signal_status()` function processes CAN frames containing turn signal information:

- Checks the bits for left and right turn signals
- Updates the `turn_status` array
- Calls `update_turn_signals()` to redraw the turn signal indicators

Sources: [icsim.c:253-269]()

### Display Rendering

The simulator uses SDL2 and SDL2_image libraries to render the instrument cluster display. It consists of a base image with overlaid elements that change based on vehicle state.

#### Display Components

```mermaid
graph TB
    base["Base Texture (ic.png)"]
    needle["Needle Texture (needle.png)"]
    sprites["Sprite Texture (spritesheet.png)"]
    
    base --> renderer["SDL Renderer"]
    needle -->|For speedometer| renderer
    sprites -->|For signals and doors| renderer
    
    renderer --> display["Rendered Display"]
    
    style base fill:#fff,stroke:#000
    style needle fill:#fff,stroke:#000
    style sprites fill:#fff,stroke:#000
    style renderer fill:#fff,stroke:#000
    style display fill:#fff,stroke:#000
```

Sources: [icsim.c:418-442](), [data/ic.png](), [data/needle.png](), [data/spritesheet.png]()

#### Rendering Functions

The renderer has specialized functions for updating each part of the display:

| Function | Purpose |
|----------|---------|
| `blank_ic()` | Clears the display with the base image |
| `update_speed()` | Redraws the speedometer needle based on current speed |
| `update_doors()` | Draws door lock/unlock indicators |
| `update_turn_signals()` | Draws turn signal indicators |
| `redraw_ic()` | Performs a complete redraw of all components |

Sources: [icsim.c:100-233]()

## Randomization Feature

The icsim application includes a randomization feature designed for CAN hacking training purposes. When enabled, it randomizes the CAN message IDs and byte positions.

```mermaid
flowchart TB
    start["Start Program"] --> checkRandom{"Randomize?"}
    checkRandom -->|Yes| genSeed["Generate or use seed"]
    genSeed --> randomize["Randomize:
    - door_id
    - signal_id
    - speed_id
    - byte positions"]
    randomize --> saveSeed["Save seed to /tmp/icsim_seed.txt"]
    checkRandom -->|No| checkModel{"Model Specified?"}
    checkModel -->|Yes| setModel["Set model-specific IDs"]
    checkModel -->|No| useDefault["Use default IDs"]
    saveSeed --> continue
    setModel --> continue
    useDefault --> continue
    continue["Continue with initialization"]
    
    style start fill:#fff,stroke:#000
    style checkRandom fill:#fff,stroke:#000
    style genSeed fill:#fff,stroke:#000
    style randomize fill:#fff,stroke:#000
    style saveSeed fill:#fff,stroke:#000
    style checkModel fill:#fff,stroke:#000
    style setModel fill:#fff,stroke:#000
    style useDefault fill:#fff,stroke:#000
    style continue fill:#fff,stroke:#000
```

Sources: [icsim.c:395-416]()

## Command Line Options

The simulator supports several command-line options for configuration:

| Option | Description |
|--------|-------------|
| `-r` | Randomize IDs for CAN hacking training |
| `-s <value>` | Set specific seed value for randomization |
| `-d` | Enable debug mode |
| `-m <name>` | Specify vehicle model (e.g., "bmw") |

Sources: [icsim.c:299-307](), [icsim.c:326-346]()

### CAN IDs and Byte Positions

The following table shows the default CAN IDs and data positions used by the simulator:

| Information | Default CAN ID (decimal) | Default Byte Position |
|-------------|--------------------------|------------------------|
| Door Locks  | 411 (0x19b)             | 2                     |
| Turn Signals| 392 (0x188)             | 0                     |
| Speed       | 580 (0x244)             | 3                     |

For the BMW X1 model, different IDs are used:

| Information | BMW X1 CAN ID (hex) | BMW X1 Byte Position |
|-------------|---------------------|----------------------|
| Speed       | 0x1B4               | 0                    |
| RPM         | 0x0AA               | 4                    |

Sources: [icsim.c:34-50]()

## Program Initialization and Main Loop

The initialization and main loop structure of icsim is shown in the following diagram:

```mermaid
stateDiagram-v2
    [*] --> ParseOptions
    ParseOptions --> SetupCANInterface
    SetupCANInterface --> InitCarState
    InitCarState --> SetupIDs
    SetupIDs --> InitSDL
    InitSDL --> LoadImages
    LoadImages --> MainLoop
    
    state MainLoop {
        [*] --> PollSDLEvents
        PollSDLEvents --> ReceiveCANFrames
        ReceiveCANFrames --> ProcessFrames
        ProcessFrames --> UpdateUI
        UpdateUI --> PollSDLEvents
        PollSDLEvents --> [*]: Exit Signal
    }
    
    MainLoop --> CleanupResources
    CleanupResources --> [*]
```

Sources: [icsim.c:309-502]()

## Integration with Other Components

The Instrument Cluster Simulator is designed to work with the Controls component, which sends CAN messages that icsim receives and displays. Both components rely on a virtual CAN bus interface (typically `vcan0`) for communication.

```mermaid
graph LR
    controls["Controls\n(CAN sender)"] -->|"CAN messages\nover vcan0"| canBus["Virtual CAN Bus\n(vcan0)"]
    canBus -->|"CAN messages"| icsim["icsim\n(CAN receiver)"]
    
    style controls fill:#fff,stroke:#000
    style canBus fill:#fff,stroke:#000
    style icsim fill:#fff,stroke:#000
```

Sources: [icsim.c:444-489]()

---

# Page: Control Panel (controls)

# Control Panel (controls)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controls.c](controls.c)
- [data/joypad.png](data/joypad.png)

</details>



The Control Panel is a core component of the ICSim project that simulates vehicle control inputs to generate CAN messages. It provides a graphical interface for interacting with the simulated vehicle, allowing users to control aspects such as vehicle speed, turn signals, and door locks. These inputs are translated into CAN messages that are sent over a virtual CAN bus, which can then be interpreted by the Instrument Cluster Simulator ([Instrument Cluster Simulator (icsim)](#2.1)).

Sources: [controls.c:1-7]()

## System Overview

The Control Panel serves as the input simulator within the ICSim architecture. It handles user input via keyboard and joystick controls, maps these inputs to vehicle states, generates appropriate CAN messages, and sends them over the CAN bus interface.

```mermaid
flowchart LR
    subgraph "User Input Devices"
        keyboard["Keyboard"]
        joystick["Joystick/Controller"]
    end

    subgraph "controls.c"
        input["Input Processing"]
        mapping["Control Mapping"]
        generator["CAN Message Generation"]
        sender["CAN Message Sender"]
    end

    subgraph "CAN Bus"
        canbus["Virtual CAN Interface (vcan0)"]
    end

    keyboard --> input
    joystick --> input
    input --> mapping
    mapping --> generator
    generator --> sender
    sender --> canbus
```

Sources: [controls.c:8-20](), [controls.c:448-518]()

## Key Components and Data Flow

The Control Panel consists of several key components that work together to process user input and generate CAN messages:

```mermaid
sequenceDiagram
    participant User
    participant InputHandler as "Input Handler (SDL Events)"
    participant StateManager as "Vehicle State Manager"
    participant MessageGenerator as "CAN Message Generator"
    participant CANInterface as "CAN Bus Interface"
    
    User->>InputHandler: Keyboard/Joystick Input
    InputHandler->>StateManager: Update vehicle state variables
    Note over StateManager: door_state, signal_state, throttle, current_speed, turning
    StateManager->>MessageGenerator: Request message generation
    Note over MessageGenerator: send_lock(), send_unlock(), send_speed(), send_turn_signal()
    MessageGenerator->>CANInterface: Send CAN message
    Note over CANInterface: send_pkt()
```

Sources: [controls.c:168-172](), [controls.c:183-248](), [controls.c:614-804]()

## Input Handling

The Control Panel uses SDL (Simple DirectMedia Layer) to capture and process user input from both keyboard and game controllers.

### Keyboard Controls

| Key | Function |
|-----|----------|
| Up Arrow | Accelerate |
| Left Arrow | Turn Left / Activate Left Turn Signal |
| Right Arrow | Turn Right / Activate Right Turn Signal |
| Left Shift | Enable Lock Mode |
| Right Shift | Enable Unlock Mode |
| A | Lock/Unlock Driver Door |
| B | Lock/Unlock Passenger Door |
| X | Lock/Unlock Rear Left Door |
| Y | Lock/Unlock Rear Right Door |

Sources: [controls.c:629-677](), [controls.c:680-694]()

### Controller Support

The Control Panel supports various game controllers, with special mapping for PS3 controllers. Controller detection and initialization happens at startup, with dynamic mapping based on the detected controller type.

```mermaid
flowchart TD
    init["Controller Initialization"]
    detect["Controller Detection"]
    map["Button/Axis Mapping"]
    input["Input Processing"]
    
    init --> detect
    detect --> map
    map --> input
    
    subgraph "Controller Types"
        usb["USB Controller"]
        ps3["PS3 Controller"]
    end
    
    detect --> usb
    detect --> ps3
    usb --> map
    ps3 --> map
```

Sources: [controls.c:380-434](), [controls.c:575-603](), [controls.c:767-797]()

## CAN Message Generation

The Control Panel generates four main types of CAN messages:

1. **Door Lock/Unlock Messages**: Controls the locking state of vehicle doors
2. **Turn Signal Messages**: Activates left or right turn signals
3. **Speed Messages**: Updates the vehicle's current speed
4. **Background CAN Traffic**: Simulates other CAN messages on the bus

### Message Format

Each message consists of:
- **CAN ID**: Identifier for the message type
- **Data Length**: Number of bytes in the message
- **Data Payload**: The actual data containing the vehicle state information

```mermaid
graph TB
    subgraph "CAN Message Structure"
        id["CAN ID"]
        len["Data Length"]
        
        subgraph "Data Payload"
            data1["Position Byte"]
            data2["Additional Data"]
            data3["Optional Padding"]
        end
    end
    
    subgraph "Message Types"
        door["Door State Message"]
        signal["Turn Signal Message"]
        speed["Speed Message"]
    end
    
    id --> door
    id --> signal
    id --> speed
    len --> door
    len --> signal
    len --> speed
    data1 --> door
    data1 --> signal
    data1 --> speed
```

Sources: [controls.c:183-248](), [controls.c:175-181]()

## Randomization for Training Mode

The Control Panel includes a training mode that randomizes CAN message IDs and data positions to simulate real-world CAN bus reverse engineering challenges.

### Randomization Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Seed | Random number generator seed | Defined by command line |
| Difficulty Level | Determines randomization complexity | 1 |
| Door ID | CAN ID for door control messages | 411 |
| Signal ID | CAN ID for turn signal messages | 392 |
| Speed ID | CAN ID for speed messages | 580 |
| Door Position | Byte position in message for door data | 2 |
| Signal Position | Byte position in message for signal data | 0 |
| Speed Position | Byte position in message for speed data | 3 |

Difficulty levels:
- Level 0: Only randomize message IDs and data positions
- Level 1: Add NULL padding
- Level 2: Randomize unused bytes in messages

Sources: [controls.c:28-45](), [controls.c:175-181](), [controls.c:519-560]()

## Vehicle Model Support

The Control Panel supports specific vehicle models with customized message formats. Currently, it includes specialized support for BMW X1.

```mermaid
flowchart LR
    input["User Input"] --> modelCheck["Model Detection"]
    modelCheck -->|"model=bmw"| bmwFormat["BMW-specific Message Format"]
    modelCheck -->|"model=null"| genericFormat["Generic Message Format"]
    bmwFormat --> canBus["CAN Bus"]
    genericFormat --> canBus
```

Sources: [controls.c:87-92](), [controls.c:205-237](), [controls.c:535-542]()

## Command Line Interface

The Control Panel offers various command-line options for configuration:

| Option | Description |
|--------|-------------|
| -s | Seed value for randomization |
| -l | Difficulty level (0-2) |
| -t | Traffic file for background CAN traffic |
| -m | Vehicle model (e.g., bmw) |
| -X | Disable background CAN traffic |
| -d | Enable debug mode |

Sources: [controls.c:436-446](), [controls.c:457-483]()

## Graphical Interface

The Control Panel provides a graphical interface showing a controller layout, implemented using SDL and SDL_image libraries.

Sources: [controls.c:575-613](), [controls.c:614-804]()

## Implementation Details

### Socket Communication

The Control Panel uses a raw socket to communicate with the CAN bus interface. It binds to the specified CAN interface (e.g., vcan0) and uses this socket to send CAN messages.

```mermaid
graph LR
    controls["controls.c"] -->|"socket(PF_CAN, SOCK_RAW, CAN_RAW)"| socket["Socket Creation"]
    socket -->|"bind(s, addr, sizeof(addr))"| binding["Socket Binding"]
    binding -->|"write(s, &cf, mtu)"| writing["Message Writing"]
    writing --> canbus["CAN Bus Interface"]
```

Sources: [controls.c:493-517](), [controls.c:168-172]()

### Background CAN Traffic

To simulate a realistic CAN bus environment, the Control Panel can play background CAN traffic from a sample file using the `canplayer` utility. This is implemented as a child process.

Sources: [controls.c:362-368](), [controls.c:370-372](), [controls.c:562-573]()

## Integration with ICSim

The Control Panel is designed to work in conjunction with the Instrument Cluster Simulator (ICSim). The Control Panel generates CAN messages based on user input, while ICSim interprets these messages and updates the instrument cluster display accordingly.

```mermaid
graph TD
    subgraph "Controls Component"
        input["User Input"]
        process["Input Processing"]
        generate["Message Generation"]
        send["Message Sending"]
    end
    
    subgraph "CAN Bus"
        vcan0["Virtual CAN Interface (vcan0)"]
    end
    
    subgraph "ICSim Component"
        receive["Message Reception"]
        parse["Message Parsing"]
        display["Display Update"]
    end
    
    input --> process
    process --> generate
    generate --> send
    send --> vcan0
    vcan0 --> receive
    receive --> parse
    parse --> display
```

Sources: [controls.c:1-7](), [controls.c:493-517](), [controls.c:168-172]()

---

# Page: CAN Frame Library

# CAN Frame Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib.c](lib.c)
- [lib.h](lib.h)
- [lib.o](lib.o)

</details>



## Overview

The CAN Frame Library provides essential functions for parsing, formatting, and manipulating CAN (Controller Area Network) frames within the ICSim project. This library serves as the core communication layer that enables the Instrument Cluster Simulator ([icsim](#2.1)) and Control Panel ([controls](#2.2)) components to properly exchange CAN messages.

The library supports both standard CAN 2.0 frames and CAN FD (Flexible Data-rate) frames, offering a comprehensive set of utilities for working with automotive network communications.

Sources: [lib.h:44-211](), [lib.c:1-42]()

## System Context

The following diagram illustrates how the CAN Frame Library fits within the overall ICSim architecture:

```mermaid
graph TD
    subgraph "Applications"
        controls["controls.c (Control Panel)"]
        icsim["icsim.c (Instrument Cluster)"]
    end
    
    subgraph "CAN Frame Library (lib.c, lib.h)"
        parse["parse_canframe()"]
        sprint["sprint_canframe()"]
        fprint["fprint_canframe()"]
        helpers["Helper Functions"]
        error["Error Handling Functions"]
    end
    
    subgraph "Linux CAN Interface"
        socket["CAN Socket API"]
        vcan["Virtual CAN Interface (vcan0)"]
    end
    
    controls -- "generates CAN frames" --> parse
    controls -- "formats CAN frames" --> sprint
    icsim -- "parses received frames" --> parse
    icsim -- "displays frame data" --> sprint
    icsim -- "logs frames" --> fprint
    
    parse --- helpers
    sprint --- helpers
    fprint --- error
    
    controls --> socket
    socket --> vcan
    vcan --> socket
    socket --> icsim
```

Sources: [lib.h:57-143](), [lib.c:131-212](), [lib.c:225-268]()

## Core Components

The CAN Frame Library consists of several key components:

### Data Length Functions

Functions that handle conversion between CAN Data Length Code (DLC) and actual data length, which is especially important for CAN FD frames where the relationship is non-linear.

```mermaid
graph LR
    subgraph "Data Length Conversion"
        dlc2len["can_dlc2len()"]
        len2dlc["can_len2dlc()"]
    end
    
    dlc["DLC (0-15)"] --> dlc2len
    dlc2len --> len["Actual Length (0-64)"]
    len --> len2dlc
    len2dlc --> dlc
```

Sources: [lib.h:58-62](), [lib.c:59-86]()

### Parsing Functions

Functions that convert ASCII representations of CAN frames into binary format and vice versa.

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `asc2nibble` | Converts ASCII hex character to decimal value | Decimal value or 16 (error) |
| `hexstring2data` | Converts ASCII hex string to binary data | 0 (success) or 1 (error) |
| `parse_canframe` | Parses ASCII CAN frame string into struct | CAN_MTU, CANFD_MTU, or 0 (error) |

Sources: [lib.h:64-143](), [lib.c:88-212]()

### Formatting Functions

Functions that convert binary CAN frames into human-readable formats for display and logging.

```mermaid
flowchart TD
    subgraph "Formatting Functions"
        sprint["sprint_canframe()"]
        fprint["fprint_canframe()"]
        sprint_long["sprint_long_canframe()"]
        fprint_long["fprint_long_canframe()"]
    end
    
    canfd_frame["struct canfd_frame"] --> sprint
    sprint --> buf["char buffer"]
    
    canfd_frame --> fprint
    fprint --> sprint
    fprint --> stream["FILE stream"]
    
    canfd_frame --> sprint_long
    sprint_long --> long_buf["char buffer (long format)"]
    
    canfd_frame --> fprint_long
    fprint_long --> sprint_long
    fprint_long --> stream
```

Sources: [lib.h:145-204](), [lib.c:214-386]()

### Error Handling

Functions specifically for handling and formatting CAN error frames.

| Function | Purpose |
|----------|---------|
| `snprintf_can_error_frame` | Creates human-readable output for CAN error frames |
| `snprintf_error_data` | Internal helper for formatting error data |
| `snprintf_error_lostarb` | Internal helper for lost arbitration errors |
| `snprintf_error_ctrl` | Internal helper for controller problem errors |
| `snprintf_error_prot` | Internal helper for protocol violation errors |

Sources: [lib.h:206-211](), [lib.c:388-564]()

## Data Structures

### CAN Frame Format

The library operates on the `struct canfd_frame` data structure, which represents a CAN frame in memory.

```mermaid
classDiagram
    class canfd_frame {
        canid_t can_id
        __u8 len
        __u8 flags
        __u8 data[64]
    }
    
    class canid_t {
        __u32 value
    }
    
    canfd_frame -- canid_t
    
    note for canfd_frame "CAN frame with flexible data rate"
    note for canid_t "Special encoding of CAN ID including:\n- CAN_EFF_FLAG (extended format)\n- CAN_RTR_FLAG (remote transmission)\n- CAN_ERR_FLAG (error frame)"
```

Special flags for `canid_t`:
- `CAN_EFF_FLAG`: Extended frame format (29-bit ID)
- `CAN_RTR_FLAG`: Remote Transmission Request
- `CAN_ERR_FLAG`: Error frame
- `CAN_EFF_MASK`: Mask for extended ID bits
- `CAN_SFF_MASK`: Mask for standard ID bits

For `flags` in CAN FD frames:
- `CANFD_BRS`: Bit Rate Switch (higher data rate)
- `CANFD_ESI`: Error State Indicator

Sources: [lib.h:44-55](), [lib.c:143](), [lib.c:231-241]()

## ASCII Representation Format

The library defines a specific ASCII format for representing CAN frames in text form:

### Standard CAN 2.0 Frame Format
- `<can_id>#<data>` - Standard frame (e.g., `123#1122`)
- `<can_id>#R[len]` - RTR frame (e.g., `123#R` or `123#R5`)

### CAN FD Frame Format
- `<can_id>##<flags><data>` - CAN FD frame (e.g., `123##01122`)

Where:
- `<can_id>` is 3 hex digits for standard frames or 8 for extended frames
- `<flags>` is a single hex digit representing CAN FD flags
- `<data>` is hex data bytes, optionally separated by periods

Examples:
- `123#00` - Standard ID 0x123, 1 byte of data (0x00)
- `12345678#1122334455667788` - Extended ID 0x12345678, 8 bytes of data
- `123##11122` - CAN FD frame, ID 0x123, flags=1 (BRS), 2 bytes of data (0x1122)

Sources: [lib.h:91-143](), [lib.c:131-212](), [lib.c:225-268]()

## Usage Examples

### Parsing a CAN Frame String

```c
struct canfd_frame cf;
char *can_string = "123#1122";
int nbytes = parse_canframe(can_string, &cf);

if (nbytes) {
    // Successfully parsed
    // nbytes contains frame size (CAN_MTU or CANFD_MTU)
} else {
    // Parse error
}
```

### Formatting a CAN Frame

```c
struct canfd_frame cf;
char buf[CL_CFSZ]; // Buffer for output

// ... populate cf with CAN frame data ...

sprint_canframe(buf, &cf, 1, CAN_MAX_DLEN); // Format with separators
printf("CAN frame: %s\n", buf);

// Or directly to a file/stream
fprint_canframe(stdout, &cf, "\n", 0, CAN_MAX_DLEN);
```

Sources: [lib.h:91-168](), [lib.c:131-212](), [lib.c:214-268]()

## Integration with ICSim

The CAN Frame Library serves as a critical component in ICSim for:

1. **Message Generation**: The Controls application uses the library to format CAN messages before sending them over the virtual CAN bus
2. **Message Interpretation**: The Instrument Cluster uses the library to parse incoming CAN messages and extract data values
3. **Debugging and Display**: Both components may use the library's formatting functions for logging and debugging

### Data Flow in ICSim

```mermaid
sequenceDiagram
    participant User
    participant Controls as "controls.c"
    participant Library as "lib.c/lib.o"
    participant CANBus as "vcan0"
    participant ICSim as "icsim.c"
    
    User->>Controls: Input action
    Controls->>Controls: Generate CAN frame data
    Controls->>Library: sprint_canframe()
    Library->>Controls: Formatted CAN frame
    Controls->>CANBus: Send CAN frame
    CANBus->>ICSim: Receive CAN frame
    ICSim->>Library: parse_canframe()
    Library->>ICSim: Parsed frame data
    ICSim->>User: Update display
    
    note over Library: CAN Frame Library handles<br>all frame formatting,<br>parsing and validation
```

Sources: [lib.c:131-212](), [lib.c:214-268](), [lib.h:91-168]()

## Performance Considerations

The CAN Frame Library is designed for efficient CAN frame processing:

1. It uses fixed-size buffers (`CL_CFSZ`, `CL_LONGCFSZ`) to avoid dynamic memory allocation
2. The parsing and formatting functions perform validation to prevent buffer overflows
3. Helper functions like `asc2nibble` and conversion tables optimize common operations

These design choices ensure that the library can handle CAN traffic efficiently for real-time simulation purposes.

Sources: [lib.h:46-54](), [lib.c:59-86](), [lib.c:88-100]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [controls.c](controls.c)
- [icsim.c](icsim.c)

</details>



This document provides comprehensive instructions for using the ICSim (Instrument Cluster Simulator) system. It covers basic setup, running the simulators, control interactions, and training modes. For installation instructions, see [Installation and Setup](#1.1). For details about the system architecture, refer to [System Architecture](#1.2).

## System Overview

ICSim consists of two main components that communicate over a CAN bus interface:

1. **Instrument Cluster Simulator (icsim)**: Displays a vehicle dashboard that reacts to CAN messages
2. **Control Panel (controls)**: Converts user input into CAN messages sent to the instrument cluster

```mermaid
sequenceDiagram
    participant "User" as user
    participant "Controls" as controls
    participant "CAN Bus" as can
    participant "Instrument Cluster" as icsim
    
    user->>controls: Input (keyboard/joystick)
    controls->>controls: Map input to CAN message
    controls->>can: Send CAN frame
    can->>icsim: Receive CAN frame
    icsim->>icsim: Process CAN data
    icsim->>user: Update visual display
```

Sources: [controls.c:42-46](), [icsim.c:30-46](), [README.md:40-60]()

## Basic Setup

Before using ICSim, you need to set up a virtual CAN interface on your system.

### Setting up Virtual CAN Interface

Run the following commands to create a virtual CAN interface (`vcan0`):

```bash
sudo modprobe can
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set up vcan0
```

Alternatively, you can use the provided `setup_vcan.sh` script.

Sources: [README.md:26-38]()

## Running the Simulators

### Starting the Instrument Cluster

Start the instrument cluster simulator first:

```bash
./icsim vcan0
```

This will open a window displaying a vehicle dashboard with:
- Speedometer
- Turn signal indicators
- Door lock/unlock indicators

### Starting the Control Panel

Then start the controls in a separate terminal:

```bash
./controls vcan0
```

This will open a control panel window that accepts keyboard and joystick input.

Sources: [README.md:42-55](), [icsim.c:309-443](), [controls.c:448-574]()

## Controls and Interaction

The control panel maps user input to CAN messages that affect the instrument cluster display.

```mermaid
graph TD
    subgraph "Control Inputs"
        kbInput["Keyboard Input"]
        joyInput["Joystick Input"]
    end
    
    subgraph "CAN Messages"
        doorMsg["Door Messages<br>ID: 411 (default)"]
        signalMsg["Signal Messages<br>ID: 392 (default)"]
        speedMsg["Speed Messages<br>ID: 580 (default)"]
    end
    
    subgraph "Instrument Cluster Display"
        doorDisplay["Door Lock Indicators"]
        signalDisplay["Turn Signal Indicators"]
        speedDisplay["Speedometer"]
    end
    
    kbInput --> doorMsg
    kbInput --> signalMsg
    kbInput --> speedMsg
    
    joyInput --> doorMsg
    joyInput --> signalMsg
    joyInput --> speedMsg
    
    doorMsg --> doorDisplay
    signalMsg --> signalDisplay
    speedMsg --> speedDisplay
```

Sources: [controls.c:155-304](), [icsim.c:91-222]()

### Keyboard Controls

| Key | Function |
|-----|----------|
| Up Arrow | Accelerate |
| Down Arrow | Decelerate |
| Left Arrow | Left Turn Signal |
| Right Arrow | Right Turn Signal |
| Left Shift | Enable Lock Mode |
| Right Shift | Enable Unlock Mode |
| A (with Lock/Unlock) | Lock/Unlock Door 1 |
| B (with Lock/Unlock) | Lock/Unlock Door 2 |
| X (with Lock/Unlock) | Lock/Unlock Door 3 |
| Y (with Lock/Unlock) | Lock/Unlock Door 4 |

Sources: [controls.c:630-694]()

### Joystick Controls

The system supports both standard USB controllers and PlayStation 3 controllers:

| Control | Function |
|---------|----------|
| Left Analog Stick (Vertical) | Turn signals when pushed left/right |
| Right Analog Stick (Horizontal) | Accelerate/Decelerate |
| Button A/X (PS3: ■) | Lock/Unlock Door 1 when Lock/Unlock enabled |
| Button B/O (PS3: ○) | Lock/Unlock Door 2 when Lock/Unlock enabled |
| Button X/□ (PS3: ×) | Lock/Unlock Door 3 when Lock/Unlock enabled |
| Button Y/△ (PS3: △) | Lock/Unlock Door 4 when Lock/Unlock enabled |
| Button LB (PS3: L1) | Enable Lock Mode |
| Button RB (PS3: R1) | Enable Unlock Mode |

Sources: [controls.c:94-116](), [controls.c:380-418](), [controls.c:697-765]()

## CAN Message Details

### Default CAN IDs and Data Positions

| Function | Default CAN ID | Default Byte Position |
|----------|---------------|------------------------|
| Door Locks | 411 (0x19B) | 2 |
| Turn Signals | 392 (0x188) | 0 |
| Speed | 580 (0x244) | 3,4 |

Sources: [icsim.c:34-45](), [controls.c:32-37]()

### Door Lock Message Format

```
CAN ID: 411 (default)
Data[door_pos]: 
  - Bit 0: Door 1 lock (1=locked, 0=unlocked)
  - Bit 1: Door 2 lock (2=locked, 0=unlocked)
  - Bit 2: Door 3 lock (4=locked, 0=unlocked)
  - Bit 3: Door 4 lock (8=locked, 0=unlocked)
```

Sources: [icsim.c:36-39](), [controls.c:38-41]()

### Turn Signal Message Format

```
CAN ID: 392 (default)
Data[signal_pos]:
  - Bit 0: Left signal (1=on, 0=off)
  - Bit 1: Right signal (2=on, 0=off)
```

Sources: [icsim.c:40-43](), [controls.c:42-44]()

### Speed Message Format

```
CAN ID: 580 (default)
Data[speed_pos] and Data[speed_pos+1]: 16-bit value representing speed
  - For standard mode: Value is in kph * 100, converted to mph in display
  - For BMW model: Special encoding used
```

Sources: [icsim.c:44-45](), [controls.c:205-238](), [icsim.c:236-251]()

## CAN Hacking Training Mode

ICSim includes a special training mode that randomizes CAN IDs and data positions, allowing users to practice reverse engineering automotive CAN bus systems in a safe environment.

```mermaid
graph TD
    seed["Random Seed"] --> randomIDs["Randomize CAN IDs"]
    seed --> randomPos["Randomize Data Positions"]
    difficulty["Difficulty Level"] --> randomPadding["Add NULL/Random Padding"]
    
    randomIDs --> icsim["icsim (Receives Messages)"]
    randomPos --> icsim
    randomIDs --> controls["controls (Sends Messages)"]
    randomPos --> controls
    randomPadding --> controls
    
    icsim --> userAnalysis["User Analysis Task"]
    controls --> userAnalysis
```

Sources: [README.md:81-109](), [controls.c:175-180](), [icsim.c:395-407]()

### Starting Training Mode

1. Start the instrument cluster with randomization:
   ```bash
   ./icsim -r vcan0
   ```
   This will output a seed number.

2. Start the controls with the same seed:
   ```bash
   ./controls -s <seed_number> vcan0
   ```

3. Optionally, set a difficulty level (0-2):
   ```bash
   ./controls -s <seed_number> -l 2 vcan0
   ```

Sources: [README.md:86-105](), [controls.c:457-482](), [icsim.c:326-345]()

### Difficulty Levels

| Level | Description |
|-------|-------------|
| 0 | Only randomize CAN IDs and data positions |
| 1 | Add NULL padding to messages (default) |
| 2 | Add random data to unused bytes in messages |

Sources: [controls.c:28-31](), [controls.c:544-560](), [controls.c:175-180]()

## Command Line Options

### Instrument Cluster (icsim) Options

| Option | Description |
|--------|-------------|
| -r | Randomize CAN IDs and data positions |
| -s \<seed\> | Use specified seed for randomization |
| -d | Enable debug mode |
| -m \<model\> | Use specified vehicle model (e.g., "bmw") |

Sources: [icsim.c:299-307](), [icsim.c:326-345]()

### Control Panel (controls) Options

| Option | Description |
|--------|-------------|
| -s \<seed\> | Use specified seed for randomization |
| -l \<level\> | Set difficulty level (0-2) |
| -t \<file\> | Specify traffic file for background CAN traffic |
| -m \<model\> | Use specified vehicle model (e.g., "bmw") |
| -X | Disable background CAN traffic |
| -d | Enable debug mode |

Sources: [controls.c:436-446](), [controls.c:457-482]()

## Vehicle Models

ICSim supports specific vehicle models with predefined CAN IDs and data positions:

### BMW X1

| Function | CAN ID | Byte Position |
|----------|--------|---------------|
| Speed | 0x1B4 | 0 |
| RPM | 0x0AA | 4 |
| Handbrake | 0x1B4 | 5 (not implemented yet) |

To use BMW X1 model:
```bash
./icsim -m bmw vcan0
./controls -m bmw vcan0
```

Sources: [icsim.c:47-54](), [controls.c:87-92](), [icsim.c:408-416](), [controls.c:535-542]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Controller not responding | Ensure the controls window is selected and active |
| "Error about canplayer" | Make sure can-utils is properly installed and in your path |
| "read: Bad address" error | Recompile with updated SDL libraries |
| Controls and IC not syncing | Ensure both are using the same CAN interface and options |

Sources: [README.md:61-78]()

### Additional Tips

- If playing on a real CAN bus (not recommended for beginners), use the `-X` option with controls to disable background CAN traffic
- For accurate synchronization in training mode, always use the same seed value for both icsim and controls
- Check that the SDL libraries are correctly installed if you encounter display issues

Sources: [controls.c:473-476](), [README.md:86-98]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [controls.c](controls.c)
- [icsim.c](icsim.c)

</details>



This document provides instructions for the basic setup and usage of the Instrument Cluster Simulator (ICSim). It explains how to start both simulator components, configure your environment, and interact with the system. For advanced usage, including the CAN hacking training mode, see [CAN Hacking Training Mode](#3.2).

## Prerequisites

Before using ICSim, ensure you have the following prerequisites installed:

- SDL2 and SDL2_Image libraries
- can-utils package
- Linux kernel with CAN support

On Ubuntu, you can install the required dependencies with:

```
sudo apt-get install libsdl2-dev libsdl2-image-dev can-utils
```

Sources: [README.md:8-17]()

## Setting Up the Environment

Before running ICSim, you need to set up a virtual CAN interface (unless you're using a physical CAN interface).

### Creating a Virtual CAN Interface

Run the following commands to create a virtual CAN interface named `vcan0`:

```
sudo modprobe can
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set up vcan0
```

You can verify the interface was created successfully with `ifconfig vcan0`.

Alternatively, you can use the provided setup script:

```
./setup_vcan.sh
```

Sources: [README.md:26-38]()

## Basic Operation

### System Interaction Diagram

```mermaid
sequenceDiagram
    participant User as "User"
    participant Controls as "controls"
    participant CAN as "Virtual CAN Bus (vcan0)"
    participant ICSim as "icsim"
    
    User->>Controls: Input (keyboard/joystick)
    Controls->>CAN: Send CAN messages
    Note over CAN: Messages include door locks, turn signals, speed
    CAN->>ICSim: Receive CAN messages
    ICSim->>User: Display instrument cluster updates
```

### Starting the Instrument Cluster Simulator

To start the Instrument Cluster Simulator, run:

```
./icsim vcan0
```

This will open a window displaying a simulated car dashboard with a speedometer, turn signals, and door lock indicators.

Sources: [README.md:44-48](), [icsim.c:309-439]()

### Starting the Control Panel

To start the Control Panel simulator, run:

```
./controls vcan0
```

This will open a window with a gamepad image that helps visualize the controls.

Sources: [README.md:50-54](), [controls.c:447-613]()

## Component Overview Diagram

```mermaid
graph TD
    subgraph "User Input"
        keyboard["Keyboard Controls"]
        gamepad["Gamepad/Joystick"]
    end
    
    subgraph "Control Panel (controls.c)"
        controls["Controls Application"]
        input_handler["Input Handler"]
        can_gen["CAN Message Generator"]
    end
    
    subgraph "CAN Bus"
        vcan0["vcan0 Interface"]
    end
    
    subgraph "Instrument Cluster (icsim.c)"
        icsim["ICSim Application"]
        display["Dashboard Display"]
        can_parser["CAN Message Parser"]
    end
    
    keyboard --> input_handler
    gamepad --> input_handler
    input_handler --> can_gen
    can_gen --> vcan0
    vcan0 --> can_parser
    can_parser --> display
    
    classDef component fill:#eee,stroke:#333,stroke-width:1px
    class controls,icsim,vcan0 component
```

## Using the Control Interface

ICSim provides two modes of interaction:

1. Keyboard Controls
2. Game Controller (preferred, similar to an Xbox controller)

### Keyboard Controls

- **Arrow Keys**: Control steering (left/right) and acceleration (up/down)
- **Shift Keys**: Lock (left shift) and unlock (right shift) doors
- **Letter Keys**: Control individual doors
  - A: Door 1
  - B: Door 2 
  - X: Door 3
  - Y: Door 4

Sources: [controls.c:630-677]()

### Game Controller

The system automatically detects and maps inputs from both standard USB controllers and PlayStation 3 controllers. Button mappings include:

| Function | USB Controller | PS3 Controller |
|----------|---------------|----------------|
| Lock | Button 4 | Button 10 |
| Unlock | Button 5 | Button 11 |
| Door 1 | Button 0 (A) | Button 14 |
| Door 2 | Button 1 (B) | Button 13 |
| Door 3 | Button 2 (X) | Button 15 |
| Door 4 | Button 3 (Y) | Button 12 |
| Acceleration | Right Trigger (R2) | Right Trigger (R2) |
| Steering | Left Joystick | Left Joystick |

Sources: [controls.c:382-418](), [controls.c:51-83]()

## CAN Message Flow Diagram

```mermaid
graph LR
    subgraph "Controls Application"
        input["Input Processing"]
        mapping["Action Mapping"]
        gen["CAN Message Generation"]
        send["send_pkt()"]
    end
    
    subgraph "CAN Bus"
        socket["Socket Interface"]
        bus["vcan0"]
    end
    
    subgraph "Instrument Cluster"
        recv["Message Reception"]
        parse["Message Parsing"]
        update["Display Update"]
    end
    
    input --> mapping
    mapping --> gen
    gen --> send
    send --> socket
    socket --> bus
    bus --> recv
    recv --> parse
    parse --> update
    
    classDef process fill:#eee,stroke:#333,stroke-width:1px
    class input,mapping,gen,send,recv,parse,update process
```

## Command-Line Options

### Instrument Cluster Simulator Options

The Instrument Cluster Simulator (`icsim`) supports the following command-line options:

| Option | Description |
|--------|-------------|
| `-r` | Randomize CAN IDs (for training purposes) |
| `-s <seed>` | Set specific seed value for randomization |
| `-d` | Enable debug mode |
| `-m <model>` | Specify vehicle model (e.g., `-m bmw`) |

Example:
```
./icsim -r vcan0
```

Sources: [icsim.c:299-307](), [icsim.c:326-345]()

### Control Panel Options

The Control Panel simulator (`controls`) supports the following command-line options:

| Option | Description |
|--------|-------------|
| `-s <seed>` | Seed value (should match icsim's seed when using randomization) |
| `-l <level>` | Difficulty level (0-2, default: 1) |
| `-t <file>` | Traffic file to use for background CAN traffic |
| `-m <model>` | Specify vehicle model (e.g., `-m bmw`) |
| `-X` | Disable background CAN traffic |
| `-d` | Enable debug mode |

Example:
```
./controls -s 1401717026 -l 2 vcan0
```

Sources: [controls.c:436-446](), [controls.c:457-482]()

## Data Flow Between Components

The following diagram illustrates how data flows between the control panel and instrument cluster simulator:

```mermaid
graph TD
    subgraph "controls.c"
        joy["Joystick/Keyboard Input"]
        turn["turn()"]
        accel["accelerate()"]
        door["send_lock()/send_unlock()"]
        speed["send_speed()"]
        signals["send_turn_signal()"]
        send["send_pkt()"]
    end
    
    subgraph "CAN Bus"
        can["vcan0 Interface"]
    end
    
    subgraph "icsim.c"
        recv["recvmsg()"]
        door_update["update_door_status()"]
        speed_update["update_speed_status()"]
        signal_update["update_signal_status()"]
        render["SDL_RenderPresent()"]
    end
    
    joy --> turn
    joy --> accel
    joy --> door
    accel --> speed
    turn --> signals
    door --> send
    speed --> send
    signals --> send
    
    send --> can
    can --> recv
    
    recv --> door_update
    recv --> speed_update
    recv --> signal_update
    
    door_update --> render
    speed_update --> render
    signal_update --> render
```

Sources: [controls.c:168-202](), [controls.c:236-269](), [icsim.c:236-297](), [icsim.c:462-488]()

## Default CAN Message IDs and Byte Positions

ICSim uses specific CAN message IDs and byte positions for different vehicle functions. The default values are:

| Function | Default ID | Default Byte Position |
|----------|------------|----------------------|
| Door Locks | 411 (0x19B) | 2 |
| Turn Signals | 392 (0x188) | 0 |
| Speed | 580 (0x244) | 3 |
| BMW Speed (if using `-m bmw`) | 0x1B4 | 0 |
| BMW RPM (if using `-m bmw`) | 0x0AA | 4 |

Sources: [icsim.c:34-54](), [controls.c:32-42](), [controls.c:87-93]()

## Troubleshooting

### Common Issues

1. **Error about canplayer**: Ensure can-utils is properly installed and in your path
2. **Controller not responding**: Make sure the controls window is selected and active
3. **lib.o not linking**: May need to recompile can-utils for your architecture
4. **"read: Bad address" error**: Typically requires recompiling with updated SDL libraries

Sources: [README.md:61-79]()

### CAN Message Debugging

If you need to debug CAN messages, try running `candump vcan0` in a separate terminal window to monitor all CAN traffic:

```
candump vcan0
```

This will show all CAN messages being transmitted on the virtual CAN interface.

Sources: [icsim.c:334-336](), [controls.c:468-470]()

---

# Page: CAN Hacking Training Mode

# CAN Hacking Training Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [controls.c](controls.c)
- [data/sample-can.log](data/sample-can.log)
- [icsim.c](icsim.c)

</details>



## Purpose and Scope

The CAN Hacking Training Mode provides a safe environment for practicing Controller Area Network (CAN) bus reverse engineering skills without access to a real vehicle. This mode randomizes CAN message IDs and data positions to simulate the challenge of identifying and analyzing unknown CAN messages. This page documents how to use the training mode, its technical implementation, and the various difficulty levels available.

For information about basic usage of the ICSim system without randomization, see [Basic Usage](#3.1).

## Overview

The CAN Hacking Training Mode works by randomizing critical aspects of the CAN communication between the controls application and the instrument cluster simulator. By using a shared seed value, both applications maintain synchronized randomization patterns while presenting users with the challenge of identifying which CAN messages control specific vehicle functions.

```mermaid
flowchart TD
    subgraph "Training Mode Initialization"
        initSeed["Initialize Seed"]
        genIDs["Generate Random CAN IDs"]
        randPos["Randomize Data Positions"]
        diffLevel["Apply Difficulty Level"]
    end

    subgraph "Runtime Flow"
        userInput["User Input"] --> controlsProcess["Controls Processing"]
        controlsProcess --> randPacket["Randomize Packet"]
        randPacket --> canBus["CAN Bus"]
        canBus --> icsimProcess["ICSim Processing"]
        icsimProcess --> display["Update Display"]
    end

    initSeed --> genIDs
    genIDs --> randPos
    randPos --> diffLevel
    diffLevel --> controlsProcess
```

Sources: [README.md:82-109](), [controls.c:522-534](), [icsim.c:395-408]()

## Randomization Mechanism

The training mode randomizes three key aspects of CAN communication:

1. **Arbitration IDs** - The message identifiers are randomized to make it harder to identify which messages control specific functions
2. **Data Positions** - The byte positions within packets that contain relevant data are randomized
3. **Packet Length and Padding** - Depending on difficulty level, unused bytes may be padded or randomized

### Seed-Based Synchronization

Both the instrument cluster simulator (`icsim`) and the control panel (`controls`) applications use the same seed value to ensure their randomizations remain in sync. This allows the controls to send properly randomized messages that the instrument cluster can correctly interpret.

```mermaid
sequenceDiagram
    participant User
    participant ICSim as "icsim (cluster)"
    participant Controls as "controls (panel)"
    participant CANBus as "CAN Bus"

    User->>ICSim: Start with -r switch
    ICSim->>ICSim: Generate and display seed
    ICSim->>ICSim: Randomize IDs/positions
    User->>Controls: Start with -s [seed]
    Controls->>Controls: Randomize IDs/positions
    
    Note over ICSim,Controls: Both applications now use the same randomized values
    
    User->>Controls: Operate controls
    Controls->>CANBus: Send randomized CAN messages
    CANBus->>ICSim: Deliver messages
    ICSim->>ICSim: Parse messages using randomized positions
    ICSim->>User: Update display
```

Sources: [controls.c:522-534](), [icsim.c:395-408]()

### Randomization Parameters

The following parameters are randomized when using the training mode:

| Parameter | Default Value | Randomized Range | Description |
|-----------|---------------|-----------------|-------------|
| Door ID | 411 | 1-2047 | CAN ID for door lock status |
| Signal ID | 392 | 1-2047 | CAN ID for turn signals |
| Speed ID | 580 | 1-2047 | CAN ID for vehicle speed |
| Door Position | 2 | 0-8 | Byte position for door data |
| Signal Position | 0 | 0-8 | Byte position for signal data |
| Speed Position | 3 | 0-7 | Starting byte position for speed data |

Sources: [controls.c:32-37](), [controls.c:526-530](), [icsim.c:34-45](), [icsim.c:399-403]()

## Difficulty Levels

The training mode offers different difficulty levels to progressively challenge users as they improve their CAN hacking skills.

### Level 0: Basic Randomization

At this level, only the CAN IDs and data positions are randomized. The packets contain only the essential data without any additional padding or noise.

### Level 1: Null Padding

This level adds null (zero) padding to packets, making them longer than necessary and requiring users to identify which bytes contain the actual data.

### Level 2: Full Randomization

The most challenging level adds random values to unused bytes in the packets, simulating real-world CAN traffic where multiple signals may share the same arbitration ID.

```mermaid
graph LR
    subgraph "Level 0: Basic"
        L0["CAN Frame"] --- L0ID["Random ID"]
        L0 --- L0Data["Data at Random Position"]
    end
    
    subgraph "Level 1: Null Padding"
        L1["CAN Frame"] --- L1ID["Random ID"]
        L1 --- L1Data["Data at Random Position"]
        L1 --- L1Pad["Null Padding (0x00)"]
    end
    
    subgraph "Level 2: Full Randomization"
        L2["CAN Frame"] --- L2ID["Random ID"]
        L2 --- L2Data["Data at Random Position"]
        L2 --- L2Rand["Random Data in Other Positions"]
    end
```

Sources: [controls.c:28-31](), [controls.c:174-181](), [controls.c:544-560]()

## Using the Training Mode

### Step 1: Start the Instrument Cluster Simulator with Randomization

Run the icsim application with the `-r` (randomize) flag:

```
./icsim -r vcan0
Using CAN interface vcan0
Seed: 1401717026
```

The application will display a seed number that you'll need for the next step.

### Step 2: Start the Controls Application with the Same Seed

Use the `-s` flag to pass the seed value to the controls application:

```
./controls -s 1401717026 vcan0
```

### Step 3: Set Difficulty Level (Optional)

To increase the challenge, use the `-l` flag to set a difficulty level (0-2):

```
./controls -s 1401717026 -l 2 vcan0
```

### Step 4: Analyze CAN Traffic

Use CAN analysis tools like `candump` from the can-utils package to monitor the CAN traffic:

```
candump vcan0
```

Your goal is to identify which arbitration IDs and which bytes within them control specific vehicle functions.

Sources: [README.md:82-109]()

## Technical Implementation

### Randomization in controls.c

The `controls.c` file handles generating randomized CAN messages based on the seed value and difficulty level.

```mermaid
flowchart TD
    seed["Seed Value"] --> srand["Initialize Random Generator"]
    srand --> randomizeIDs["Randomize CAN IDs"]
    randomizeIDs --> randomizePositions["Randomize Data Positions"]
    
    difficulty["Difficulty Level"] --> adjustLength["Adjust Packet Length"]
    
    userInput["User Input"] --> genMsg["Generate CAN Message"]
    genMsg --> applyPosition["Apply Data at Random Position"]
    
    difficulty --> randomizeUnused["Randomize Unused Bytes?"]
    randomizeUnused -- "If Level 2" --> randomize_pkt["Call randomize_pkt()"]
    
    applyPosition --> randomize_pkt
    randomize_pkt --> send_pkt["Send CAN Packet"]
```

Key functions:
- `randomize_pkt()` - Adds random values to unused bytes in CAN packets at difficulty level 2
- `send_lock()`, `send_unlock()`, `send_speed()`, `send_turn_signal()` - Generate and send appropriate CAN messages with randomization applied

Sources: [controls.c:174-181](), [controls.c:168-172](), [controls.c:183-247]()

### Randomization in icsim.c

The `icsim.c` file handles receiving and interpreting the randomized CAN messages:

```mermaid
flowchart TD
    seed["Seed Value"] --> srand["Initialize Random Generator"]
    srand --> randomizeIDs["Randomize CAN IDs"]
    randomizeIDs --> randomizePositions["Randomize Data Positions"]
    
    canRx["Receive CAN Frame"] --> checkID["Check Frame ID"]
    
    checkID -- "Matches Door ID" --> updateDoor["Update Door Status"]
    checkID -- "Matches Signal ID" --> updateSignal["Update Signal Status"]
    checkID -- "Matches Speed ID" --> updateSpeed["Update Speed Status"]
    
    updateDoor --> updateDisplay["Update Display"]
    updateSignal --> updateDisplay
    updateSpeed --> updateDisplay
```

Key functions:
- `update_door_status()` - Parses door lock/unlock messages using randomized position
- `update_signal_status()` - Parses turn signal messages using randomized position
- `update_speed_status()` - Parses speed messages using randomized position

Sources: [icsim.c:235-250](), [icsim.c:254-269](), [icsim.c:272-297](), [icsim.c:486-488]()

## Packet Structure Analysis

To successfully reverse engineer the CAN messages in training mode, you'll need to understand how the randomization affects the packet structure.

### Door Lock/Unlock Message

```
+--------+---------------+---------------+---------------+
| CAN ID | Byte 0        | ... | Byte N  | ... | Byte 7  |
+--------+---------------+---------------+---------------+
| Random | May contain   | ... | Contains| ... | May be  |
| Value  | random data   |     | door    |     | random  |
|        | if door_pos>0 |     | status  |     | or null |
+--------+---------------+---------------+---------------+
```

The door status byte uses bit flags to represent each door:
- Bit 0 (0x01): Driver's door
- Bit 1 (0x02): Passenger door
- Bit 2 (0x04): Rear left door
- Bit 3 (0x08): Rear right door

A value of 1 indicates locked, 0 indicates unlocked.

Sources: [controls.c:183-203](), [icsim.c:272-297]()

### Turn Signal Message

```
+--------+---------------+---------------+---------------+
| CAN ID | Byte 0        | ... | Byte N  | ... | Byte 7  |
+--------+---------------+---------------+---------------+
| Random | May contain   | ... | Contains| ... | May be  |
| Value  | random data   |     | signal  |     | random  |
|        | if signal_pos>0|     | status  |     | or null |
+--------+---------------+---------------+---------------+
```

The signal status byte uses bit flags:
- Bit 0 (0x01): Left signal
- Bit 1 (0x02): Right signal

Sources: [controls.c:240-248](), [icsim.c:254-269]()

### Speed Message

```
+--------+---------------+---------------+---------------+---------------+
| CAN ID | Byte 0        | ... | Byte N  | Byte N+1     | ... | Byte 7  |
+--------+---------------+---------------+---------------+---------------+
| Random | May contain   | ... | Speed   | Speed        | ... | May be  |
| Value  | random data   |     | MSB     | LSB          |     | random  |
|        | if speed_pos>0|     |         |              |     | or null |
+--------+---------------+---------------+---------------+---------------+
```

The speed value is encoded in two bytes, representing KPH * 100 (kilometers per hour multiplied by 100).

Sources: [controls.c:205-238](), [icsim.c:235-250]()

## Conducting a CAN Hacking Exercise

### Identifying CAN IDs

1. Start by monitoring all CAN traffic on the interface
2. Perform one action at a time (e.g., press lock button)
3. Observe which CAN IDs appear or change when performing the action
4. Repeat the action to confirm the correlation

### Identifying Data Bytes

1. Once a CAN ID is identified, observe the data payload when performing the action
2. Look for patterns of change in specific byte positions
3. Test your hypothesis by observing if the byte always changes in the expected way

### Dealing with Difficulty Level 2

At the highest difficulty level, you'll need to account for random noise in unused bytes:

1. Perform the same action multiple times
2. Look for bytes that consistently change in the same way
3. Disregard bytes that change unpredictably (likely randomized)

Sources: [README.md:82-109](), [controls.c:174-181]()

## Conclusion

The CAN Hacking Training Mode in ICSim provides a realistic environment for developing CAN bus reverse engineering skills. By randomizing CAN IDs and data positions and adding various levels of noise, it presents challenges similar to those faced when working with real vehicle networks. With practice in this training mode, users can develop the analytical skills needed for automotive security research and analysis.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [meson.build](meson.build)

</details>



This guide provides developers with the information needed to modify, extend, and contribute to the ICSim (Instrument Cluster Simulator) project. It covers the development environment, build systems, and guidelines for making changes to the codebase. For information about using ICSim as an end user, see [Usage Guide](#3), and for details about the build system specifically, see [Build System](#4.1).

## Development Environment Setup

Before beginning development on ICSim, you'll need to set up your environment with the necessary dependencies:

1. C compiler (gcc)
2. SDL2 and SDL2_image libraries and development headers
3. CAN utilities (can-utils package on most Linux distributions)
4. Git for version control

The ICSim project uses virtual CAN interfaces for simulation, so no physical CAN hardware is required for development.

```mermaid
graph TD
    subgraph "Development Requirements"
        ide["Code Editor/IDE"]
        git["Git"]
        compiler["GCC Compiler"]
        libs["SDL2 & SDL2_image"]
        canutils["can-utils"]
    end
    
    subgraph "Development Process"
        clone["Clone Repository"]
        build["Build Project"]
        test["Test Changes"]
        commit["Commit Changes"]
    end
    
    git --> clone
    compiler --> build
    libs --> build
    clone --> build
    build --> test
    canutils --> test
    test --> commit
```

Sources: [Makefile:1-4](), [meson.build:10-14]()

## Build Systems

ICSim supports two build systems: the traditional Make system and Meson. Developers can use either system based on their preference.

### Make Build System

The Make build system is defined in the project's `Makefile`. It compiles the source code and links with the necessary libraries.

```mermaid
graph TD
    subgraph "Make Build System"
        makefile["Makefile"]
        makeall["make all"]
        makeicsim["make icsim"]
        makecontrols["make controls"]
        makeclean["make clean"]
    end
    
    subgraph "Compilation Units"
        icsimc["icsim.c"]
        libc["lib.c"]
        controlsc["controls.c"]
    end
    
    subgraph "Output"
        icsimbin["icsim executable"]
        controlsbin["controls executable"]
        libo["lib.o object file"]
    end
    
    makefile --> makeall
    makeall --> makeicsim
    makeall --> makecontrols
    makeicsim --> icsimc
    makeicsim --> libo
    icsimc --> icsimbin
    libc --> libo
    libo --> icsimbin
    makecontrols --> controlsc
    controlsc --> controlsbin
    makeclean --> icsimbin
    makeclean --> controlsbin
```

The Makefile defines compilation flags, linking options, and build targets:

- `all`: Builds both the `icsim` and `controls` executables
- `icsim`: Builds the instrument cluster simulator
- `controls`: Builds the control panel simulator
- `clean`: Removes all built artifacts

Sources: [Makefile:1-17]()

### Meson Build System

The Meson build system provides an alternative, modern build process defined in `meson.build`.

```mermaid
graph TD
    subgraph "Meson Build System"
        mesonbuild["meson.build"]
        mesonsetup["meson setup builddir"]
        mesoncompile["meson compile -C builddir"]
    end
    
    subgraph "Inputs"
        icsimc2["icsim.c"]
        controlsc2["controls.c"]
        libo2["lib.o (pre-compiled)"]
        subdirs["art/ and data/ subdirectories"]
    end
    
    subgraph "Dependencies"
        sdl2["SDL2"]
        sdl2image["SDL2_image"]
        candump["candump utility"]
    end
    
    subgraph "Outputs"
        icsimbin2["icsim executable"]
        controlsbin2["controls executable"]
    end
    
    mesonbuild --> mesonsetup
    mesonsetup --> mesoncompile
    icsimc2 --> mesoncompile
    controlsc2 --> mesoncompile
    libo2 --> mesoncompile
    subdirs --> mesoncompile
    sdl2 --> mesoncompile
    sdl2image --> mesoncompile
    candump --> mesoncompile
    mesoncompile --> icsimbin2
    mesoncompile --> controlsbin2
```

The Meson build system:
- Defines project metadata and licensing
- Checks for required dependencies
- Copies the pre-compiled `lib.o` object file
- Processes subdirectories for assets and data
- Compiles the executables with proper dependencies

Sources: [meson.build:1-26]()

## Project Structure

Understanding the ICSim project structure is essential for development work:

```mermaid
graph LR
    subgraph "Source Code"
        icsimc3["icsim.c (Instrument Cluster)"]
        controlsc3["controls.c (Control Panel)"]
        libc3["lib.c (CAN Frame Library)"]
    end
    
    subgraph "Build Files"
        makefile2["Makefile"]
        mesonbuild2["meson.build"]
    end
    
    subgraph "Resources"
        art["art/ (Graphics)"]
        data["data/ (Configuration)"]
    end
    
    subgraph "Runtime"
        vcan["Virtual CAN Interface"]
        icsim3["icsim process"]
        controls3["controls process"]
    end
    
    icsimc3 --> icsim3
    controlsc3 --> controls3
    libc3 --> icsim3
    controls3 --> vcan
    vcan --> icsim3
    art --> icsim3
    data --> icsim3
    art --> controls3
    data --> controls3
```

The project consists of three main components:
- **Instrument Cluster Simulator (icsim.c)**: Renders the dashboard display and responds to CAN messages
- **Control Panel (controls.c)**: Simulates user inputs and generates CAN messages
- **CAN Frame Library (lib.c)**: Provides utilities for parsing and formatting CAN frames

Sources: [Makefile:5-14](), [meson.build:22-26]()

## Extending ICSim Components

### Modifying the Instrument Cluster

The instrument cluster simulator (`icsim.c`) is responsible for receiving CAN messages and updating the dashboard display accordingly. When extending this component:

1. Understand the SDL rendering pipeline
2. Add new display elements by loading additional assets
3. Map new CAN messages to visual changes

```mermaid
flowchart TD
    subgraph "icsim.c Component Architecture"
        main["main()"]
        init["SDL Initialization"]
        loadAssets["Load Graphics Assets"]
        canSetup["CAN Interface Setup"]
        
        subgraph "Main Loop"
            processEvents["Process SDL Events"]
            readCAN["Read CAN Messages"]
            parseCAN["Parse CAN Data"]
            updateDisplay["Update Display Elements"]
            render["Render Frame"]
        end
        
        quit["Cleanup and Exit"]
    end
    
    main --> init
    init --> loadAssets
    loadAssets --> canSetup
    canSetup --> processEvents
    processEvents --> readCAN
    readCAN --> parseCAN
    parseCAN --> updateDisplay
    updateDisplay --> render
    render -->|Loop| processEvents
    processEvents -->|Exit| quit
```

Sources: This is a general overview based on the project architecture

### Extending the Controls Simulator

The control panel simulator (`controls.c`) generates CAN messages based on user input. When extending this component:

1. Add new input handlers for additional controls
2. Define CAN message formats for new vehicle functions
3. Implement the message generation logic

```mermaid
flowchart TD
    subgraph "controls.c Component Architecture"
        mainCtrl["main()"]
        initCtrl["SDL Initialization"]
        canSetupCtrl["CAN Interface Setup"]
        
        subgraph "Main Loop"
            processEventsCtrl["Process Input Events"]
            mapToVehicle["Map Input to Vehicle State"]
            generateCAN["Generate CAN Messages"]
            sendCAN["Send CAN Messages"]
        end
        
        quitCtrl["Cleanup and Exit"]
    end
    
    mainCtrl --> initCtrl
    initCtrl --> canSetupCtrl
    canSetupCtrl --> processEventsCtrl
    processEventsCtrl --> mapToVehicle
    mapToVehicle --> generateCAN
    generateCAN --> sendCAN
    sendCAN -->|Loop| processEventsCtrl
    processEventsCtrl -->|Exit| quitCtrl
```

Sources: This is a general overview based on the project architecture

### CAN Message Protocol

When extending ICSim, it's important to understand the CAN message protocol used for communication between components:

```mermaid
graph TD
    subgraph "CAN Message Structure"
        id["CAN ID (11 or 29 bits)"]
        dlc["Data Length Code (DLC)"]
        data["Data Payload (0-8 bytes)"]
    end
    
    subgraph "Common Vehicle Messages"
        speedID["Speed CAN ID"]
        rpmID["RPM CAN ID"]
        turnID["Turn Signal CAN ID"]
        doorID["Door Status CAN ID"]
    end
    
    id --> speedID
    id --> rpmID
    id --> turnID
    id --> doorID
    data --> speedData["Speed Value"]
    data --> rpmData["RPM Value"]
    data --> turnData["Turn Signal State"]
    data --> doorData["Door Open/Closed State"]
```

To add a new vehicle function:
1. Define a new CAN ID for the function
2. Implement the message generation in `controls.c`
3. Add the message handling and visualization in `icsim.c`

Sources: This is a general overview based on the project architecture

## Testing and Debugging

Effective testing and debugging are essential for ICSim development:

```mermaid
flowchart TD
    subgraph "Testing Methods"
        manual["Manual Testing"]
        canSniffer["CAN Bus Sniffing"]
        debugOutput["Debug Output"]
    end
    
    subgraph "Debugging Tools"
        candump["candump utility"]
        cansend["cansend utility"]
        gdb["GDB Debugger"]
    end
    
    subgraph "Testing Process"
        buildTest["Build with Debug Flags"]
        runComponents["Run icsim and controls"]
        monitorCAN["Monitor CAN Messages"]
        verify["Verify Behavior"]
    end
    
    manual --> runComponents
    canSniffer --> candump
    candump --> monitorCAN
    debugOutput --> gdb
    buildTest --> runComponents
    runComponents --> monitorCAN
    monitorCAN --> verify
    cansend --> verify
```

### CAN Bus Monitoring

For debugging CAN communication issues, use:
- `candump vcan0` to monitor all CAN traffic on the virtual interface
- `cansend vcan0 <id>#<data>` to manually inject CAN messages for testing

### Debugging Tips

1. Build with debug symbols: `CC=gcc CFLAGS="-g -I/usr/include/SDL2 -Wall -Wextra" make`
2. Use printf statements for simple debugging
3. Verify CAN message formats using candump
4. Test individual components in isolation when possible

Sources: This is a general overview based on standard development practices

## Contributing Guidelines

When contributing to ICSim:

1. Fork the repository and create a feature branch
2. Make your changes following the development practices outlined in this guide
3. Test your changes thoroughly
4. Submit a pull request with a clear description of the changes and their purpose

```mermaid
flowchart LR
    fork["Fork Repository"]
    branch["Create Feature Branch"]
    develop["Make Changes"]
    test["Test Changes"]
    pr["Submit Pull Request"]
    
    fork --> branch
    branch --> develop
    develop --> test
    test -->|Issues Found| develop
    test -->|Working Correctly| pr
```

## Advanced Development Topics

### Adding New Vehicle Components

To add a new component to the instrument cluster:

1. Create or obtain the graphical assets
2. Define the CAN message format for controlling the component
3. Add the rendering code to `icsim.c`
4. Add the control logic to `controls.c`

### Randomization for Training Mode

The training mode randomizes CAN message IDs and data positions. When extending this functionality:

1. Ensure that randomization is consistent between components
2. Maintain backward compatibility with the normal mode
3. Consider adding difficulty levels for new features

Sources: This is a general overview based on the project architecture

## Conclusion

This guide covers the key aspects of developing for the ICSim project. For more specific information about the build system, see [Build System](#4.1), and for details about asset management, see [Asset Management](#4.2). For questions not covered by this documentation, refer to the project's issue tracker on GitHub.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [art/meson.build](art/meson.build)
- [data/meson.build](data/meson.build)
- [meson.build](meson.build)

</details>



## Purpose and Scope

This document details the build system used in the ICSim (Instrument Cluster Simulator) project. It covers both the traditional Makefile and the newer Meson build systems available in the codebase, explaining how source files are compiled and linked to create the final executables. For information about the assets used in the project, see [Asset Management](#4.2).

## Overview

ICSim provides two distinct build systems:

1. A traditional GNU `make` based build system
2. A more modern Meson build system

Both systems compile the same source files to produce two main executables: `icsim` (the instrument cluster simulator) and `controls` (the control panel simulator).

```mermaid
graph TD
    subgraph "Build Systems"
        make["Makefile"]
        meson["Meson Build"]
    end

    subgraph "Source Files"
        icsim_c["icsim.c"]
        controls_c["controls.c"]
        lib_c["lib.c"]
    end

    subgraph "Dependencies"
        sdl["SDL2"]
        sdl_img["SDL2_image"]
        candump["candump tool"]
    end

    subgraph "Output"
        icsim_bin["icsim executable"]
        controls_bin["controls executable"]
    end

    make --> icsim_bin
    make --> controls_bin
    meson --> icsim_bin
    meson --> controls_bin
    
    icsim_c --> icsim_bin
    controls_c --> controls_bin
    lib_c --> icsim_bin
    
    sdl --> icsim_bin
    sdl --> controls_bin
    sdl_img --> icsim_bin
    sdl_img --> controls_bin
    candump -.-> meson
```

Sources: [Makefile:1-17](), [meson.build:1-27]()

## Makefile Build System

The project includes a traditional GNU Makefile that compiles the source files using GCC. This is the original and most straightforward way to build the project.

### Compilation Process

```mermaid
graph TD
    subgraph "Source Files"
        icsim_c["icsim.c"]
        controls_c["controls.c"]
        lib_c["lib.c"]
    end
    
    subgraph "Object Files"
        icsim_o["icsim.o"]
        controls_o["controls.o"]
        lib_o["lib.o"]
    end
    
    subgraph "Executables"
        icsim_bin["icsim"]
        controls_bin["controls"]
    end
    
    icsim_c --> icsim_o
    controls_c --> controls_o
    lib_c --> lib_o
    
    icsim_o --> icsim_bin
    lib_o --> icsim_bin
    controls_o --> controls_bin
```

Sources: [Makefile:7-14]()

### Makefile Structure

The Makefile uses standard GCC compilation flags and defines the dependencies between the source files and the resulting executables.

| Variable | Value | Purpose |
|----------|-------|---------|
| `CC` | `gcc` | C compiler to use |
| `CFLAGS` | `-I/usr/include/SDL2 -Wall -Wextra` | Compiler flags including SDL2 headers and warning options |
| `LDFLAGS` | `-lSDL2 -lSDL2_image` | Linker flags specifying required libraries |

Sources: [Makefile:1-3]()

### Build Targets

| Target | Dependencies | Command |
|--------|--------------|---------|
| `all` | `icsim controls` | Default target that builds both executables |
| `icsim` | `icsim.o lib.o` | Links the instrument cluster simulator |
| `controls` | `controls.o` | Links the controls simulator |
| `lib.o` | `lib.c` | Compiles the library code |
| `clean` | None | Removes all built files |

Sources: [Makefile:5-17]()

## Meson Build System

The project also includes a more modern Meson build system. Meson provides better dependency handling and cross-platform support compared to traditional Makefiles.

### Project Configuration

The Meson build system defines the project with its dependencies and build targets in a hierarchical structure:

```mermaid
graph TD
    subgraph "Root meson.build"
        project_def["Project Definition"]
        deps["Dependencies"]
        lib_target["lib.o Custom Target"]
        exec_target["Executables"]
    end
    
    subgraph "Subdirectories"
        art_build["art/meson.build"]
        data_build["data/meson.build"]
    end
    
    project_def --> deps
    deps --> lib_target
    lib_target --> exec_target
    project_def --> art_build
    project_def --> data_build
```

Sources: [meson.build:1-27]()

### Dependency Management

The Meson build system explicitly checks for required dependencies:

| Dependency | Type | Required |
|------------|------|----------|
| `candump` | Program | Yes |
| `sdl2` | Library | Yes |
| `SDL2_image` | Library | Yes |

Sources: [meson.build:10-14]()

### Asset Handling

The Meson build handles assets by copying files from the source directories to the build directories:

```mermaid
graph LR
    subgraph "Source Directories"
        art_src["art/"]
        data_src["data/"]
    end
    
    subgraph "Build Directories"
        art_build["build/art/"]
        data_build["build/data/"]
    end
    
    art_files["art files\n(svg, ora, xcf)"]
    data_files["data files\n(png, log)"]
    
    art_src --> art_files
    data_src --> data_files
    
    art_files --"configure_file()"--> art_build
    data_files --"configure_file()"--> data_build
```

Sources: [art/meson.build:1-19](), [data/meson.build:1-29]()

## Build Dependencies

Both build systems require the following external dependencies:

1. **SDL2**: Simple DirectMedia Layer library used for graphics and input handling
2. **SDL2_image**: Extension library for SDL2 to handle image loading
3. **CAN utilities**: For the Meson build, the `candump` utility is required

```mermaid
graph TD
    subgraph "External Dependencies"
        sdl["SDL2"]
        sdl_img["SDL2_image"]
        can_utils["CAN Utilities"]
    end
    
    subgraph "ICSim Components"
        icsim_bin["icsim"]
        controls_bin["controls"]
    end
    
    sdl --> icsim_bin
    sdl --> controls_bin
    sdl_img --> icsim_bin
    sdl_img --> controls_bin
    can_utils --> icsim_bin
    can_utils --> controls_bin
```

Sources: [Makefile:2-3](), [meson.build:10-14]()

## Comparison of Build Systems

| Feature | Makefile | Meson |
|---------|----------|-------|
| Simplicity | Higher | Moderate |
| Dependency handling | Manual | Automatic |
| Cross-platform support | Limited | Extensive |
| Asset management | Not handled | Handled via configure_file() |
| Build customization | Limited | Extensive |

Both build systems accomplish the same tasks, but they differ in their approach. The Makefile is simpler and more direct, while the Meson build offers better dependency tracking and asset management.

## Build Artifacts

The build process produces the following artifacts:

| Artifact | Type | Description |
|----------|------|-------------|
| `icsim` | Executable | Instrument Cluster Simulator program |
| `controls` | Executable | Control Panel Simulator program |
| Various `.o` files | Object files | Compiled source code before linking |

Sources: [Makefile:7-11](), [meson.build:25-26]()

## Using the Build Systems

### Makefile

To build using the Makefile:

```
# Build both executables
make

# Build specific executable
make icsim
make controls

# Clean build artifacts
make clean
```

### Meson

To build using Meson:

```
# Setup build directory
meson setup build

# Build all targets
meson compile -C build

# Install (optional)
meson install -C build
```

## Build System Integration with Source Code

The build systems are responsible for compiling and linking the core components of ICSim:

1. `icsim.c` - The instrument cluster simulator display
2. `controls.c` - The control panel simulator for input
3. `lib.c` - Helper library for CAN frame parsing

These components are integrated into the project architecture as shown below:

```mermaid
graph TD
    subgraph "Build Systems"
        make["Makefile"]
        meson["Meson Build"]
    end
    
    subgraph "Source Code Components"
        icsim_c["icsim.c (Display)"]
        controls_c["controls.c (Input)"]
        lib_c["lib.c (CAN Frame Parser)"]
    end
    
    subgraph "Runtime Components"
        icsim_exe["icsim (Instrument Cluster)"]
        controls_exe["controls (Control Panel)"]
        vcan["Virtual CAN Bus (vcan0)"]
    end
    
    make --> icsim_c
    make --> controls_c
    make --> lib_c
    meson --> icsim_c
    meson --> controls_c
    meson --> lib_c
    
    icsim_c --> icsim_exe
    controls_c --> controls_exe
    lib_c --> icsim_exe
    
    controls_exe --"CAN messages"--> vcan
    vcan --"CAN messages"--> icsim_exe
```

Sources: [Makefile:7-14](), [meson.build:25-26]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [art/ic.svg](art/ic.svg)
- [art/joypad.xcf](art/joypad.xcf)
- [art/meson.build](art/meson.build)
- [data/ic.png](data/ic.png)
- [data/meson.build](data/meson.build)
- [data/needle.png](data/needle.png)
- [data/spritesheet.png](data/spritesheet.png)

</details>



This document describes the management of graphical and data assets within the ICSim (Instrument Cluster Simulator) project. It explains how assets are organized, built, and utilized throughout the system to create the visual interfaces for both the instrument cluster simulator and control panel components.

## 1. Asset Overview

ICSim utilizes various graphical assets to create realistic instrument cluster and control panel interfaces. These assets include:

- Background images for the instrument cluster
- Gauge needle graphics
- Controller/joypad interface elements
- Other UI elements and sprites

```mermaid
graph TD
    subgraph "Asset Types"
        source["Source Files (.svg, .xcf, .ora)"]
        runtime["Runtime Assets (.png)"]
        data["Data Files (.log)"]
    end
    
    source --> runtime
    
    subgraph "Applications"
        icsim["Instrument Cluster (icsim)"]
        controls["Control Panel (controls)"]
    end
    
    runtime --> icsim
    runtime --> controls
    data --> icsim
    data --> controls
```

Sources: [art/meson.build](), [data/meson.build](), [art/ic.svg](), [art/joypad.xcf](), [data/ic.png](), [data/needle.png](), [data/joypad.png](), [data/spritesheet.png]()

## 2. Asset Organization

Assets in ICSim are organized into two main directories:

- `art/`: Contains source files used for creating and editing assets
- `data/`: Contains exported/processed assets used directly by the applications

The separation allows for clear distinction between editable source files and optimized runtime assets.

| Directory | Purpose | File Types |
|-----------|---------|------------|
| `art/`    | Source art files for editing | SVG, XCF, ORA |
| `data/`   | Runtime assets used by the applications | PNG, LOG |

```mermaid
graph TD
    subgraph "Asset Structure"
        root["ICSim Root"]
        art["art/ (Source Files)"]
        data["data/ (Runtime Assets)"]
        
        root --> art
        root --> data
        
        art_files["ic.svg, joypad.xcf, joypad.ora"]
        data_files["ic.png, needle.png, joypad.png, spritesheet.png, sample-can.log"]
        
        art --> art_files
        data --> data_files
    end
```

Sources: [art/meson.build](), [data/meson.build](), [art/ic.svg](), [art/joypad.xcf](), [data/ic.png](), [data/needle.png](), [data/joypad.png](), [data/spritesheet.png]()

## 3. Build Integration

ICSim uses the Meson build system to manage assets. Asset files are copied to the build directory at configure time using `configure_file` directives in the respective `meson.build` files.

### 3.1. Art Directory Build Configuration

```mermaid
flowchart LR
    subgraph "art/meson.build"
        art_src["Source Files (.svg, .xcf, .ora)"]
        configure["configure_file()"]
        art_build["Build Directory"]
        
        art_src --> configure
        configure --> art_build
    end
```

The `art/meson.build` file copies the source art files to the build directory:

```
configure_file(
    input: 'ic.svg',
    output: 'ic.svg',
    copy: true
)
configure_file(
    input: 'joypad.ora',
    output: 'joypad.ora',
    copy: true
)
configure_file(
    input: 'joypad.xcf',
    output: 'joypad.xcf',
    copy: true
)
```

Sources: [art/meson.build:1-19]()

### 3.2. Data Directory Build Configuration

Similarly, the `data/meson.build` file copies runtime assets to the build directory:

```mermaid
flowchart LR
    subgraph "data/meson.build"
        data_src["Runtime Assets (.png, .log)"]
        configure["configure_file()"]
        data_build["Build Directory"]
        
        data_src --> configure
        configure --> data_build
    end
```

Sources: [data/meson.build:1-29]()

## 4. Key Assets

### 4.1. Instrument Cluster Background (ic.svg/ic.png)

The instrument cluster background provides the static elements of the dashboard display, including the speedometer scale (0-260 MPH) and door lock indicators.

### 4.2. Gauge Needle (needle.png)

A simple red pointer image used for the gauge displays in the instrument cluster. This asset rotates to show different speed values.

### 4.3. Controller Interface (joypad.xcf/joypad.png)

The controller interface represents the physical controls used to interact with the vehicle simulator. It includes buttons for:

- Directional controls (A, B, X, Y)
- Shift controls (Left Shift, Right Shift)
- Door lock controls (Lock, Unlock)

### 4.4. Spritesheet (spritesheet.png)

Contains multiple UI elements combined into a single image for efficient rendering.

```mermaid
graph LR
    subgraph "Key Visual Assets"
        ic["ic.png (Instrument Cluster Background)"]
        needle["needle.png (Gauge Pointer)"]
        joypad["joypad.png (Controller Interface)"]
        sprites["spritesheet.png (UI Elements)"]
    end
    
    subgraph "Applications"
        icsim_node["icsim (Cluster Simulator)"]
        controls_node["controls (Control Panel)"]
    end
    
    ic --> icsim_node
    needle --> icsim_node
    joypad --> controls_node
    sprites --> icsim_node
    sprites --> controls_node
```

Sources: [art/ic.svg](), [data/ic.png](), [data/needle.png](), [art/joypad.xcf](), [data/joypad.png](), [data/spritesheet.png]()

## 5. Asset Management Workflow

The workflow for creating and updating assets in ICSim follows these steps:

1. Create or edit source files in the `art/` directory using appropriate tools
   - Inkscape for SVG files
   - GIMP for XCF files
   - Any OpenRaster-compatible editor for ORA files
2. Export to optimized PNG format for runtime use
3. Place exported files in the `data/` directory
4. Run the build system to incorporate changes

```mermaid
flowchart LR
    create["Create/Edit Source Files"]
    export["Export to PNG"]
    place["Place in data/ Directory"]
    build["Run Build System"]
    use["Use in Application"]
    
    create --> export
    export --> place
    place --> build
    build --> use
    
    subgraph "Tools"
        inkscape["Inkscape (.svg)"]
        gimp["GIMP (.xcf)"]
        ora["OpenRaster Editor (.ora)"]
    end
    
    inkscape --> create
    gimp --> create
    ora --> create
    
    subgraph "Build System"
        meson["Meson Build"]
    end
    
    build --> meson
    
    subgraph "Applications"
        icsim["Instrument Cluster (icsim)"]
        controls["Control Panel (controls)"]
    end
    
    use --> icsim
    use --> controls
```

Sources: [art/meson.build](), [data/meson.build](), [art/ic.svg](), [art/joypad.xcf](), [data/ic.png](), [data/needle.png](), [data/joypad.png](), [data/spritesheet.png]()

## 6. Runtime Asset Loading

During execution, ICSim applications load assets using SDL2 and SDL2_image libraries. The assets are loaded as textures and rendered on screen using SDL's rendering capabilities.

```mermaid
graph TD
    subgraph "Runtime Asset Loading"
        data_files["PNG Files in data/ Directory"]
        sdl_load["SDL_LoadTexture()"]
        textures["GPU Textures"]
        render["SDL Renderer"]
        display["Display"]
        
        data_files --> sdl_load
        sdl_load --> textures
        textures --> render
        render --> display
    end
    
    subgraph "ICSim Components"
        icsim["icsim.c (Instrument Cluster)"]
        controls["controls.c (Control Panel)"]
    end
    
    icsim --> sdl_load
    controls --> sdl_load
```

Sources: [data/ic.png](), [data/needle.png](), [data/joypad.png](), [data/spritesheet.png]()

## 7. Future Improvements

The current asset management system uses `configure_file` with `copy: true` option to copy assets at configure time. As noted in comments in the `meson.build` files, a future improvement could be to use `fs.copyfile` in newer versions of Meson (0.64+), which would copy files at build time instead.

Sources: [art/meson.build:1-3](), [data/meson.build:1-3]()

---

# Page: License and Contributing

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides comprehensive information about the licensing terms that govern the ICSim project, as well as guidelines for contributing to its development. For information about the technical architecture and components of the system, see [System Architecture](#1.2) and [Core Components](#2).

## 1. License Information

The ICSim (Instrument Cluster Simulator) project is released under the GNU General Public License version 3 (GPL-3.0), a free and open-source license that grants users the freedom to use, study, share, and modify the software.

### 1.1. License Overview

The GPL-3.0 is a copyleft license that requires anyone who distributes the code or derivative works to make the source available under the same terms. Key aspects include:

- Freedom to use the software for any purpose
- Freedom to study how the software works and modify it
- Freedom to redistribute copies
- Freedom to distribute modified versions

The full text of the license is available in the LICENSE file in the root directory of the project.

### 1.2. Copyright Information

The ICSim project is maintained by OpenGarages, with the primary contact being agent.craig@gmail.com. According to the repository information, the copyright is attributed to the project maintainers.

```mermaid
graph TD
    subgraph "License Application"
        ICSim["ICSim Repository"]
        icsim_exe["icsim executable"]
        controls_exe["controls executable"]
        lib["lib.c/lib.o"]
        assets["Images and Assets"]
    end
    
    License["GNU GPL v3"]
    ICSim --> icsim_exe
    ICSim --> controls_exe
    ICSim --> lib
    ICSim --> assets
    
    License --> ICSim
```

**Title: License Application to ICSim Components**

Sources: [LICENSE]()

## 2. Contributing to ICSim

The ICSim project welcomes contributions from the community. This section outlines the process for making contributions and the standards expected of contributors.

### 2.1. Development Environment Setup

Before contributing to ICSim, you need to set up your development environment:

1. Clone the repository:
   ```
   git clone https://github.com/zombieCraig/ICSim.git
   ```

2. Install dependencies:
   ```
   sudo apt-get install libsdl2-dev libsdl2-image-dev can-utils
   ```

3. Build the project using the Meson build system:
   ```
   meson setup builddir && cd builddir
   meson compile
   ```

4. Set up the virtual CAN interface for testing:
   ```
   sudo ./setup_vcan.sh
   ```

Sources: [README.md:6-38]()

### 2.2. Contribution Workflow

The standard contribution workflow for the ICSim project follows typical open-source contribution practices:

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork
    participant Pull_Request as "Pull Request"
    participant Maintainer
    participant Repository
    
    Contributor->>Repository: Fork repository
    Repository-->>Fork: Creates fork
    Contributor->>Fork: Clone fork locally
    Contributor->>Fork: Make changes
    Contributor->>Fork: Commit changes
    Contributor->>Fork: Push changes
    Contributor->>Pull_Request: Create pull request
    Pull_Request->>Maintainer: Notify of PR
    Maintainer->>Pull_Request: Review changes
    alt Changes approved
        Maintainer->>Repository: Merge changes
        Repository-->>Contributor: Notify of merge
    else Changes need revision
        Maintainer->>Pull_Request: Request changes
        Pull_Request-->>Contributor: Notify of requested changes
        Contributor->>Fork: Make requested changes
        Contributor->>Pull_Request: Update pull request
    end
```

**Title: Standard Contribution Workflow for ICSim**

Sources: [README.md]()

### 2.3. Issue Reporting

When reporting issues with ICSim, please include:

1. A clear description of the problem
2. Steps to reproduce the issue
3. Expected vs. actual behavior
4. System information (OS version, dependency versions)
5. Any relevant logs or error messages

Issues can be reported through the GitHub issue tracker.

### 2.4. Pull Request Guidelines

When submitting pull requests:

1. Ensure your code builds and functions correctly
2. Include a clear description of the changes
3. Link to any related issues
4. Keep changes focused on a single issue/feature
5. Follow the existing code style

### 2.5. Code Style and Standards

While the project does not explicitly define coding standards, contributors should follow the existing code style for consistency. Based on the codebase:

- Use consistent indentation (preferably spaces)
- Include meaningful comments
- Follow existing naming conventions
- Ensure code is well-tested

## 3. Code Organization and Contribution Areas

Understanding the code organization can help potential contributors identify areas where they can make contributions.

```mermaid
graph TD
    subgraph "Core Components"
        icsim["icsim.c - Instrument Cluster Display"]
        controls["controls.c - Control Panel Simulator"]
        lib["lib.c - CAN Frame Parsing Library"]
    end
    
    subgraph "Build System"
        makefile["Makefile"]
        meson["meson.build"]
    end
    
    subgraph "Documentation"
        readme["README.md"]
        license["LICENSE"]
    end
    
    subgraph "Setup Scripts"
        setup["setup_vcan.sh"]
    end
    
    subgraph "Potential Contribution Areas"
        code_contrib["Code Improvements"]
        docs_contrib["Documentation"]
        test_contrib["Testing"]
        build_contrib["Build System"]
    end
    
    icsim --> code_contrib
    controls --> code_contrib
    lib --> code_contrib
    
    readme --> docs_contrib
    license --> docs_contrib
    
    makefile --> build_contrib
    meson --> build_contrib
    
    setup --> code_contrib
```

**Title: ICSim Code Organization and Potential Contribution Areas**

Sources: [README.md](), [LICENSE]()

## 4. Communication and Community

### 4.1. Contact Information

The primary contact for the ICSim project is:

- OpenGarages: agent.craig@gmail.com

### 4.2. Resources and Support

- GitHub Repository: https://github.com/zombieCraig/ICSim
- Documentation: Available in the README.md file and this wiki

Sources: [README.md:4-5]()

## 5. License Compliance for Contributors

When contributing to ICSim, it's important to understand the implications of the GPL-3.0 license:

1. All contributions must be compatible with GPL-3.0
2. Contributors implicitly agree to release their contributions under the same license
3. Third-party code or libraries incorporated into the project must be compatible with GPL-3.0

The table below summarizes key license requirements that contributors should be aware of:

| Requirement | Description |
|-------------|-------------|
| Source Availability | Modified versions must make source code available |
| License Inclusion | The GPL-3.0 license must be included with distributions |
| Attribution | Original copyright notices must be preserved |
| Modifications Notice | Modified files should include notices stating they were changed |
| No Additional Restrictions | Cannot impose restrictions beyond those in GPL-3.0 |

Sources: [LICENSE:210-234]()

## 6. Future Contribution Roadmap

While there is no explicit roadmap in the repository, potential areas for contribution include:

1. Improved documentation
2. Enhanced functionality for the instrument cluster simulator
3. Additional vehicle components simulation
4. Bug fixes and performance improvements
5. Testing and validation tools

Contributors are encouraged to discuss significant changes or new features with the maintainers before beginning work to ensure alignment with project goals.