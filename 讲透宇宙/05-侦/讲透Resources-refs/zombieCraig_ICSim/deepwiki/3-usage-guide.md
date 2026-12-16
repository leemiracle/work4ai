<!-- source: DeepWiki mcp.deepwiki.com · repo zombieCraig/ICSim · page 3 Usage Guide · fetched 2026-11-16 -->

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

