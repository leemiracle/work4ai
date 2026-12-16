<!-- source: DeepWiki mcp.deepwiki.com · repo dekuNukem/Nintendo_Switch_Reverse_Engineering · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [push.sh](push.sh)

</details>



This document provides a comprehensive introduction to the Nintendo Switch Joy-Con reverse engineering project. It covers the high-level architecture, core components, and communication interfaces of the Nintendo Switch controllers. For detailed information about specific aspects such as hardware components, protocol specifications, or firmware, please refer to the corresponding sections in this wiki.

## System Context

The Nintendo Switch Joy-Con controllers represent sophisticated input devices with multiple sensors, wireless capabilities, and programmable feedback systems. This reverse engineering project aims to document their internal workings to enable custom implementations, modifications, and integration with other systems.

```mermaid
graph TD
    subgraph "Nintendo Switch Ecosystem"
        Console["Nintendo Switch Console"]
        Left["Left Joy-Con"]
        Right["Right Joy-Con"]
        Switch["Nintendo Switch\nOperating System"]
    end
    
    subgraph "External Systems"
        PC["PC/Development\nEnvironment"]
        Custom["Custom Hardware/\nApplications"]
    end
    
    Console --- Left
    Console --- Right
    Switch --- Left
    Switch --- Right
    PC -.-> Left
    PC -.-> Right
    Custom -.-> Left
    Custom -.-> Right
    
    classDef primary stroke-width:2px;
    class Left,Right primary;
```

Sources: [README.md:1-7]()

## Core Architecture

Joy-Con controllers feature a sophisticated architecture centered around a BCM20734 microcontroller that interfaces with numerous input mechanisms, sensors, and communication channels.

```mermaid
graph TD
    MCU["BCM20734 Microcontroller"]
    
    subgraph "Input Systems"
        Buttons["Button Matrix"]
        Joystick["Analog Joystick"]
        JoystickButton["Joystick Button"]
    end
    
    subgraph "Feedback Systems"
        HDRumble["HD Rumble Motor"]
        PlayerLEDs["Player LEDs"]
    end
    
    subgraph "Communication"
        BT["Bluetooth Interface"]
        Rail["Rail Connection Interface"]
    end
    
    subgraph "Sensors"
        IMU["LSM6DS3 IMU\n(Accelerometer/Gyroscope)"]
        IR_NFC["IR/NFC Module"]
    end
    
    subgraph "Storage"
        Flash["MX25U4033E\n4Mb Flash Memory"]
    end
    
    MCU --- Buttons
    MCU --- Joystick
    MCU --- JoystickButton
    MCU --- HDRumble
    MCU --- PlayerLEDs
    MCU --- BT
    MCU --- Rail
    MCU --- IMU
    MCU --- IR_NFC
    MCU --- Flash
```

Sources: [README.md:13-27](), [README.md:32-37]()

The Joy-Con architecture employs several noteworthy design choices:

- Operating voltage of 1.8V throughout the system
- Buttons arranged in a keypad matrix configuration (scanned by the BCM20734 at 128KHz), rather than traditional pull-up/pull-down configurations
- Joystick button is the only input that uses a traditional pull-down activation method
- All communication with peripherals occurs through standardized protocols including SPI, I2C, UART, and Bluetooth

Sources: [README.md:21-30]()

## Key Hardware Components

| Component | Description | Notes |
|-----------|-------------|-------|
| BCM20734 | Primary microcontroller | Central processor that handles all input processing, communication, and peripheral control |
| MX25U4033E | 4Mb SPI flash memory | Stores firmware, calibration data, color information, and pairing data |
| LSM6DS3 | 6-axis IMU (accelerometer/gyroscope) | 1.66KHz accelerometer (±8g), 208Hz gyroscope (2000dps) |
| HD Rumble | Precision haptic feedback system | Capable of much more nuanced vibration than traditional rumble motors |
| Button Matrix | Physical input interface | Unique matrix configuration to prevent spoofing |
| Joystick | Analog input device | Reports raw 8-bit ADC data |

Sources: [README.md:32-53](), [README.md:185-197]()

## Communication Interfaces

The Joy-Con controllers utilize multiple communication interfaces to interact with the Nintendo Switch console and internal components:

```mermaid
graph TD
    Console["Nintendo Switch Console"]
    JoyCon["Joy-Con Controller"]
    
    subgraph "External Communication"
        BT["Bluetooth HID\n(Wireless Mode)"]
        Rail["Physical Rail Connection\n(Docked Mode)"]
    end
    
    subgraph "Rail Protocol"
        UART["UART\n(1M/3.125M bps)"]
    end
    
    subgraph "Internal Communication"
        SPI["SPI Bus\n(6.25/12.5 MHz)"]
        I2C["I2C Bus"]
    end
    
    Console --- BT
    Console --- Rail
    Rail --- UART
    BT --- JoyCon
    UART --- JoyCon
    JoyCon --- SPI
    JoyCon --- I2C
    
    SPI --- Flash["MX25U4033E Flash"]
    SPI --- IMU["LSM6DS3 IMU"]
    
    classDef protocol stroke-width:2px;
    class SPI,UART,BT,I2C protocol;
```

Sources: [README.md:64-96](), [README.md:32-37]()

### Communication Methods

1. **Console to Joy-Con (Physical Connection)**
   - Uses 10-pin connector with UART protocol
   - Initial communication at 1,000,000 bps, then switches to 3,125,000 bps
   - Includes handshake procedure and checksum validation
   - Status updates sent every 15ms (66.6Hz)

2. **Console to Joy-Con (Wireless)**
   - Uses Bluetooth Low Energy with HID protocol
   - Structured command/response system with subcommands

3. **Internal Component Communication**
   - SPI bus runs at 12.5MHz for flash memory access
   - SPI bus runs at 6.25MHz for IMU sensor access
   - IMU sensor polled at 740Hz (every 1.35ms)

Sources: [README.md:93-96](), [README.md:98-131](), [README.md:36-37](), [README.md:51-53]()

## Data Formats

### SPI Flash Memory Map

The SPI flash memory stores critical configuration data, calibration values, and firmware:

```mermaid
graph TB
    SPI["MX25U4033E SPI Flash\n(4Mb Total)"]
    
    SPI --> Initial["0x0000-0x1000\nInitial PatchRAM"]
    SPI --> Failsafe["0x1000-0x2000\nFailsafe Mechanism"]
    SPI --> Pairing["0x2000-0x3000\nPairing Information"]
    SPI --> FactoryPair1["0x3000-0x4000\nFactory Pairing 1"]
    SPI --> FactoryPair2["0x4000-0x5000\nFactory Pairing 2"]
    SPI --> Shipment["0x5000-0x6000\nShipment Info"]
    SPI --> Config["0x6000-0x10000\nConfiguration & Calibration"]
    SPI --> PatchRAM["0x10000-0x80000\nPatchRAM Section"]
    
    Config --> SerialNumber["0x6000-0x600F\nSerial Number"]
    Config --> DeviceType["0x6012\nDevice Type"]
    Config --> ColorInfo["0x601B\nColor Information"]
    Config --> FactoryCal1["0x6020-0x6055\nFactory Calibration 1"]
    Config --> FactoryCal2["0x6080-0x60A9\nFactory Calibration 2"]
    Config --> UserCal["0x8000-0x803F\nUser Calibration"]
```

Sources: [README.md:55-62]()

### Controller Status Packets

The Joy-Con reports its status to the console in structured data packets that include:

- Button states (16-bit bitmap)
- Joystick position (8-bit ADC values)
- Accelerometer data (16-bit values for X/Y/Z axes)
- Gyroscope data (16-bit values for X/Y/Z axes)

Sources: [README.md:139-197]()

## Wiki Navigation

This wiki is organized into hierarchical sections to facilitate understanding of the Joy-Con system:

1. **Overview** (current page) - High-level understanding of the Joy-Con system
   - [Project Purpose & Goals](#1.1) - Explains the goals and objectives
   - [Repository Structure](#1.2) - Outlines the codebase organization
   - [Key Components](#1.3) - Summarizes critical hardware/software elements

2. **[Hardware Architecture](#2)** - Detailed hardware documentation
   - [Joy-Con PCB Layout](#2.1)
   - [Key Hardware Components](#2.2)
   - [Starlink Toy Joycon System](#2.3)

3. **[Communication Protocols](#3)** - Protocol specifications
   - [UART Communication](#3.1)
   - [SPI Protocol](#3.2)
   - [I2C Protocol](#3.3)
   - [Bluetooth HID Protocol](#3.4)

4. **[Data Processing & Sensors](#4)** - Sensor data processing
   - [IMU Sensor](#4.1)
   - [Rumble Data Processing](#4.2)
   - [Button & Input Processing](#4.3)

5. **[Software & Analysis Tools](#5)** - Tools for working with Joy-Con
   - [NXBT Protocol Dissector](#5.1)
   - [Packet Parsing Tools](#5.2)
   - [Logic Capture Analysis](#5.3)

6. **[Firmware & Memory](#6)** - Firmware structure and memory organization
   - [SPI Flash Memory Map](#6.1)
   - [OTA Firmware Updates](#6.2)
   - [Failsafe Mechanisms](#6.3)

Sources: [README.md:1-7]()

## Community Contributions

This reverse engineering project represents collective efforts from many contributors. For questions, discussions, or contributions, please refer to the [repository issue section](https://github.com/dekuNukem/Nintendo_Switch_Reverse_Engineering/issues).

Sources: [README.md:5-11]()

---

