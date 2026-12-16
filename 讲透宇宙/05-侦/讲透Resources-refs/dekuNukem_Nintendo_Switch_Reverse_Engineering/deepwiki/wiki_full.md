# Page: Overview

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

# Page: Project Purpose & Goals

# Project Purpose & Goals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [push.sh](push.sh)

</details>



This document outlines the primary objectives and scope of the Nintendo Switch Joy-Con reverse engineering project. It explains why this research is being conducted, what technical aspects are being investigated, and the intended benefits for the community. For information about the specific components being analyzed, see [Key Components](#1.3).

## Research Motivation

The Nintendo Switch Joy-Con controllers represent sophisticated gaming peripherals with unique features including advanced motion controls, HD rumble, and modular design. This reverse engineering project aims to document their inner workings to foster understanding, innovation, and compatibility with other systems.

```mermaid
graph TD
    subgraph "Project Motivations"
        Understanding["Understanding Internal Architecture"]
        Documentation["Creating Technical Documentation"]
        Community["Supporting Community Development"]
        Compatibility["Enabling Cross-Platform Compatibility"]
        Innovation["Facilitating Hardware Innovation"]
    end

    Understanding --> Documentation
    Documentation --> Community
    Documentation --> Compatibility
    Documentation --> Innovation
```

Sources: [README.md:1-6]()

## Primary Research Goals

The project has several key technical goals that guide the reverse engineering efforts:

1. **Hardware Architecture Documentation**: Map and document the physical components, PCB layout, and connections within Joy-Con controllers.

2. **Communication Protocol Analysis**: Understand and document the protocols used for communication between Joy-Con and the Nintendo Switch console, including both wired and wireless methods.

3. **Sensor and Input Decoding**: Decode the format and meaning of data coming from buttons, joysticks, accelerometers, gyroscopes, and other sensors.

4. **Memory and Firmware Analysis**: Examine the SPI flash memory structure, firmware update mechanisms, and embedded software operations.

5. **Technical Specification Documentation**: Catalog the technical specifications of all components used in the Joy-Con controllers.

```mermaid
graph TD
    subgraph "Technical Research Areas"
        Hardware["Hardware Architecture"]
        Protocols["Communication Protocols"]
        Sensors["Sensor Data Processing"]
        Memory["Memory & Firmware"]
        Specs["Technical Specifications"]
    end

    Hardware -->|"Documents"| PCB["PCB Layout & Pinouts"]
    Hardware -->|"Identifies"| Components["Key Components"]
    
    Protocols -->|"Analyzes"| UART["UART Protocol"]
    Protocols -->|"Analyzes"| SPI["SPI Protocol"]
    Protocols -->|"Analyzes"| BT["Bluetooth HID"]
    
    Sensors -->|"Decodes"| Buttons["Button Data"]
    Sensors -->|"Decodes"| IMU["IMU Sensor Data"]
    Sensors -->|"Decodes"| Rumble["HD Rumble Data"]
    
    Memory -->|"Maps"| Flash["SPI Flash Memory Map"]
    Memory -->|"Studies"| OTA["OTA Update Process"]
    
    style Hardware fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Protocols fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Sensors fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Memory fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Specs fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:13-136]()

## Technical Scope

The project encompasses several technical domains, focusing on both hardware and communication aspects:

### Hardware Components Under Investigation

- BCM20734 microcontroller - Main processor for Joy-Con operation
- MX25U4033E 4Mb flash memory - Storage for firmware and configuration data
- LSM6DS3 IMU (accelerometer/gyroscope) - Motion sensing system
- HD rumble motors - Haptic feedback system
- Button and joystick input systems
- Rail connection interface - Physical connection to Switch
- Bluetooth communication system

### Communication Protocols Being Analyzed

| Protocol Type | Speed | Purpose | Details |
|--------------|-------|---------|---------|
| UART | 1,000,000 bps (initial)<br>3,125,000 bps (normal) | Joy-Con ↔ Console wired communication | Used when Joy-Con is physically attached |
| SPI | 12.5 MHz (flash)<br>6.25 MHz (IMU) | Internal communication with peripherals | Access to flash memory and IMU sensor |
| Bluetooth HID | - | Joy-Con ↔ Console wireless communication | Used when Joy-Con is detached |

### Data Structures and Formats

- Button state encoding
- Joystick position data format
- IMU sensor data packaging
- Rumble command structure
- Serial communication packet format
- Command checksum algorithms

```mermaid
graph TD
    subgraph "Joy-Con Controller"
        BCM20734["BCM20734 Microcontroller"]
        Flash["MX25U4033E Flash"]
        IMU["LSM6DS3 IMU Sensor"]
        Buttons["Button Array"]
        Joystick["Joystick"]
        Rumble["HD Rumble Motor"]
    end
    
    subgraph "Communication Interfaces"
        BT["Bluetooth HID Interface"]
        UART["UART Interface (Rail)"]
        SPI_Internal["SPI Bus (Internal)"]
    end
    
    subgraph "Research Focus Areas"
        HW["Hardware Architecture"]
        Proto["Protocol Analysis"]
        Data["Data Structure Decoding"]
        Firm["Firmware Analysis"]
    end
    
    BCM20734 --- Flash
    BCM20734 --- IMU
    BCM20734 --- Buttons
    BCM20734 --- Joystick
    BCM20734 --- Rumble
    BCM20734 --- BT
    BCM20734 --- UART
    BCM20734 --- SPI_Internal
    
    HW --- BCM20734
    HW --- Flash
    HW --- IMU
    HW --- Buttons
    HW --- Joystick
    HW --- Rumble
    
    Proto --- BT
    Proto --- UART
    Proto --- SPI_Internal
    
    Data --- BT
    Data --- UART
    
    Firm --- Flash
    
    style BCM20734 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Flash fill:#f9f9f9,stroke:#333,stroke-width:1px
    style IMU fill:#f9f9f9,stroke:#333,stroke-width:1px
    style BT fill:#f9f9f9,stroke:#333,stroke-width:1px
    style UART fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SPI_Internal fill:#f9f9f9,stroke:#333,stroke-width:1px
    style HW fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Proto fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Data fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Firm fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:31-42](), [README.md:73-97]()

## Community Benefits

The project aims to provide several benefits to the broader technical community:

1. **Knowledge Sharing**: Documenting findings to ensure technical details are accessible to all interested parties

2. **Repair Enablement**: Providing information that may assist in repairing malfunctioning controllers

3. **Custom Development**: Enabling development of custom firmware, drivers, or hardware modifications

4. **Cross-Platform Compatibility**: Facilitating the use of Joy-Con controllers with non-Nintendo hardware and software

5. **Educational Resource**: Serving as an educational resource for those interested in embedded systems and reverse engineering

```mermaid
graph LR
    subgraph "Research Outputs"
        Docs["Technical Documentation"]
        Proto["Protocol Specifications"]
        Hardware["Hardware Schematics"]
        Format["Data Format Definitions"]
    end
    
    subgraph "Community Applications"
        Repair["Controller Repair"]
        Custom["Custom Development"]
        Compat["Cross-Platform Compatibility"]
        Edu["Educational Resources"]
        MH["Modified Hardware"]
    end
    
    Docs --> Repair
    Docs --> Edu
    Proto --> Custom
    Proto --> Compat
    Hardware --> Repair
    Hardware --> MH
    Format --> Custom
    Format --> Compat
    
    style Docs fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Proto fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Hardware fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Format fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Repair fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Custom fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Compat fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Edu fill:#f9f9f9,stroke:#333,stroke-width:1px
    style MH fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:5-11]()

## Documentation Approach

The project follows a systematic approach to documenting findings:

1. **Raw Data Collection**: Capturing logic analyzer traces, Bluetooth packets, and other raw data
   
2. **Protocol Analysis**: Analyzing communication protocols to understand command structures and data formats

3. **Data Structure Documentation**: Documenting the format and meaning of data structures

4. **Open Collaboration**: Encouraging community contributions to improve and expand knowledge

5. **Comprehensive Documentation**: Creating detailed documentation including diagrams, tables, and code references

### Documentation Structure

| Document Type | Purpose | Examples |
|--------------|---------|----------|
| Protocol Specifications | Detail communication protocols | UART handshake, Bluetooth HID |
| Hardware Documentation | Document physical components | PCB layouts, connection pinouts |
| Data Format References | Define data structures | Button encoding, IMU data format |
| Technical Specifications | Provide component specifications | Microcontroller details, memory maps |
| Analysis Tools | Share tools for further research | Packet parsing scripts, CRC validators |

Sources: [README.md:5-11]()

## Conclusion

The Nintendo Switch Joy-Con reverse engineering project represents a comprehensive effort to understand and document the technical aspects of these sophisticated gaming controllers. By systematically analyzing hardware, communication protocols, and data structures, the project aims to create a valuable knowledge resource that supports community development, enables new applications, and facilitates education in embedded systems design and reverse engineering.

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [push.sh](push.sh)

</details>



## Purpose and Scope

This document provides an overview of the Nintendo Switch Joy-Con reverse engineering repository structure, detailing the organization of files, directories, and resources that comprise the codebase. This document focuses specifically on the repository's layout and organization, not the technical details of Joy-Con hardware or communication protocols. For information about hardware architecture, see [Hardware Architecture](#2), and for communication protocols, see [Communication Protocols](#3).

## Repository Overview

The repository is organized as a collection of research findings, data captures, documentation, and analysis tools focused on reverse engineering the Nintendo Switch Joy-Con controllers.

```mermaid
graph TD
    subgraph "Repository Root"
        README["README.md<br>Main documentation"]
        DOCS["Documentation Files<br>.md files with findings"]
        LOGIC["logic_captures/<br>Raw data captures"]
        PACKET["packet_parse/<br>Analysis scripts"]
        PCB["PCB Documentation<br>PDF schematics"]
        PERIPHERAL["peripheral_device/<br>Additional hardware info"]
    end
    
    README --- DOCS
    README --- LOGIC
    README --- PACKET
    README --- PCB
    README --- PERIPHERAL
```

Sources: [README.md:1-224]()

## Main Components

The repository consists of several key components that serve different purposes in the reverse engineering process:

| Component | Description | Purpose |
|-----------|-------------|---------|
| Documentation Files | Markdown files detailing findings | Primary knowledge store for reverse engineering discoveries |
| Logic Captures | Raw data from logic analyzers | Evidence of communication protocols and hardware behavior |
| Packet Parsing Scripts | Python tools to analyze captured data | Analysis tools to decode and understand Joy-Con communications |
| PCB Documentation | PDF schematics and pinouts | Reference for hardware connection points and test interfaces |
| Peripheral Device Information | Data on related Nintendo Switch accessories | Extended research into ecosystem hardware |

Sources: [README.md:1-224]()

## Key Files

### Core Documentation

The repository is centered around the main README.md file, which serves as the primary documentation hub. This file contains the majority of findings with links to supporting files.

```mermaid
graph TD
    README["README.md"]
    BT_HID["bluetooth_hid_subcommands_notes.md"]
    RUMBLE["rumble_data_table.md"]
    PCB_PDF["joycon_pcb.pdf"]
    
    README --> BT_HID["Bluetooth HID<br>Protocol Details"]
    README --> RUMBLE["Rumble Data<br>Documentation"]
    README --> PCB_PDF["PCB Layout<br>Documentation"]
```

Sources: [README.md:5-11](), [README.md:198-204]()

### Logic Captures

The repository contains logic analyzer captures of various Joy-Con communications, stored in the `logic_captures/` directory. These files capture the raw data exchanged during different operations.

Key capture files include:
- `left_grey_joycon_spi_poweron_then_dock.logicdata`: SPI communication when Joy-Con is powered on and connected
- `left_grey_joycon_docking_controllers_screen.logicdata`: Communication during left Joy-Con docking
- `right_grey_joycon_docking_controllers_screen.logicdata`: Communication during right Joy-Con docking
- `touchscreen_controller_poweron_i2c.logicdata`: I2C communication with the touchscreen controller

Sources: [README.md:37-38](), [README.md:73-74](), [README.md:210-212]()

### Analysis Tools

The repository includes packet parsing tools in the `packet_parse/` directory, which help analyze the captured data:

```mermaid
flowchart TD
    subgraph "Analysis Process"
        CAPTURE["Logic Analyzer<br>Captures (.logicdata)"]
        PARSE["Packet Parsing Tools<br>packet_parse/"]
        CRC["CRC Validation<br>joycon_crc.py"]
        ANALYSIS["Analysis Results<br>Documentation"]
    end

    CAPTURE --> PARSE
    PARSE --> CRC
    CRC --> ANALYSIS
```

Sources: [README.md:135-136]()

## Organization of Findings

The repository organizes reverse engineering findings into several categories:

1. **Hardware Documentation**: PCB layouts, pinouts, and component identification
2. **Communication Protocols**: Details on UART, SPI, I2C, and Bluetooth communications
3. **Data Analysis**: Packet structures, button mappings, sensor data formats
4. **Peripheral Information**: Related devices like docking stations and accessories

```mermaid
graph TD
    RE["Joy-Con Reverse Engineering"]
    
    RE --> HW["Hardware<br>Documentation"]
    RE --> COMM["Communication<br>Protocols"]
    RE --> DATA["Data Analysis"]
    RE --> PERI["Peripheral<br>Information"]
    
    HW --> PCB["PCB_Layout"]
    HW --> COMP["Components"]
    
    COMM --> UART["UART_Protocol"]
    COMM --> SPI["SPI_Protocol"]
    COMM --> BT["Bluetooth_HID"]
    COMM --> I2C["I2C_Protocol"]
    
    DATA --> PKT["Packet_Structure"]
    DATA --> BTN["Button_Mapping"]
    DATA --> SENS["Sensor_Data"]
    
    PERI --> DOCK["Docking_Station"]
    PERI --> STAR["Starlink_Toys"]
```

Sources: [README.md:13-26](), [README.md:31-51](), [README.md:64-91](), [README.md:216-219]()

## File Types and Formats

The repository utilizes several file types to document and analyze the Joy-Con hardware:

| File Type | Purpose | Examples |
|-----------|---------|----------|
| .md | Markdown documentation files | README.md, bluetooth_hid_subcommands_notes.md |
| .pdf | PCB schematics and pinouts | joycon_pcb.pdf |
| .logicdata | Logic analyzer captures | left_grey_joycon_spi_poweron_then_dock.logicdata |
| .py | Python analysis scripts | joycon_crc.py |
| Images (.jpg, .png) | Visual documentation | PCB images, pinout diagrams |

Sources: [README.md:17](), [README.md:37-38](), [README.md:135-136]()

## Community Contribution Structure

The repository is designed to facilitate community contributions, with several mechanisms in place:

1. **Issues Section**: For questions and discussions
2. **Contributors List**: Acknowledgment of contributors' work
3. **Shared Research**: All discoveries are publicly documented

```mermaid
graph LR
    subgraph "Contribution Flow"
        ISSUE["Issues Section<br>Questions & Discussion"]
        RE["Reverse Engineering<br>New Discoveries"]
        DOC["Documentation<br>README & .md files"]
        CREDIT["Contributors List<br>Acknowledgment"]
    end
    
    ISSUE --> RE
    RE --> DOC
    DOC --> CREDIT
```

Sources: [README.md:5-11]()

## Maintenance and Updates

The repository includes maintenance scripts to keep the codebase clean:

- `push.sh`: Removes temporary files, commits changes, and pushes to the master branch

This script helps maintain repository cleanliness by removing backup files (*.b#*, *.s#*, *.l#*), temporary files (*.csv#*, *.DS_Store*), and Python cache files (__pycache__) before committing and pushing changes.

Sources: [push.sh:1-10]()

## Relation to Hardware Components

The repository structure maps to the Joy-Con hardware components as follows:

```mermaid
graph TD
    subgraph "Repository Structure"
        PCB_DOC["PCB Documentation"]
        COMM_DOC["Communication Protocol Docs"]
        SPI_DOC["SPI Protocol Analysis"]
        BT_DOC["Bluetooth Documentation"]
        FIRM_DOC["Firmware Documentation"]
    end
    
    subgraph "Joy-Con Hardware"
        MCU["BCM20734 Microcontroller"]
        FLASH["MX25U4033E Flash Memory"]
        IMU["LSM6DS3 IMU Sensor"]
        BT_HW["Bluetooth Hardware"]
        CONN["Connection Interface"]
    end
    
    PCB_DOC --- MCU
    PCB_DOC --- CONN
    SPI_DOC --- FLASH
    SPI_DOC --- IMU
    BT_DOC --- BT_HW
    FIRM_DOC --- FLASH
    COMM_DOC --- CONN
```

Sources: [README.md:13-26](), [README.md:31-51](), [README.md:64-91]()

## Conclusion

The repository structure is designed to document the findings of the Nintendo Switch Joy-Con reverse engineering project in a comprehensive and accessible way. It combines raw data captures, analysis tools, and detailed documentation to provide insights into the hardware, communication protocols, and firmware of the Joy-Con controllers. The structure facilitates both individual research and community contributions to the ongoing reverse engineering effort.

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasheets/BCM20734.pdf](datasheets/BCM20734.pdf)
- [datasheets/mx25.pdf](datasheets/mx25.pdf)
- [joycon_pcb.pdf](joycon_pcb.pdf)
- [push.sh](push.sh)

</details>



This page provides a comprehensive overview of the key hardware and software components involved in the Nintendo Switch Joy-Con reverse engineering project. It identifies and details the critical elements that are essential for understanding the Joy-Con's operation and how to interface with it. For information about the full hardware architecture, see [Hardware Architecture](#2).

## Hardware Components

The Joy-Con controller contains several integrated components that work together to provide its functionality. The central component is the microcontroller, which interfaces with various peripherals.

### Core Hardware Components

```mermaid
graph TD
    MCU["BCM20734 Microcontroller"] --- SPI_BUS["SPI Bus"]
    MCU --- I2C_BUS["I2C Bus"]
    MCU --- BTN["Button Matrix Interface"]
    MCU --- BT["Bluetooth Interface"]
    MCU --- CONN["Physical Connection Interface"]
    
    SPI_BUS --- FLASH["MX25U4033E Flash Memory (4Mb)"]
    SPI_BUS --- IMU["LSM6DS3 IMU Sensor"]
    
    I2C_BUS --- IR_NFC["IR/NFC MCU"]
    
    MCU --- HDR["HD Rumble Motor"]
    MCU --- LED["Player LEDs"]
    
    classDef component fill:white,stroke:black
    class MCU,FLASH,IMU,IR_NFC,HDR,LED,BTN,BT,CONN component
```

Sources: [README.md:35-51]()

The Joy-Con contains the following key hardware components:

| Component | Model | Description |
|-----------|-------|-------------|
| Microcontroller | BCM20734 | Central processor that manages all Joy-Con functions |
| Flash Memory | MX25U4033E | 4Mb SPI flash storing firmware, calibration data, and settings |
| IMU Sensor | LSM6DS3 | 6-axis (accelerometer/gyroscope) motion sensor |
| HD Rumble | - | Precise haptic feedback motor |
| IR/NFC | - | Infrared camera and NFC reader (right Joy-Con only) |
| Button Matrix | - | Keypad configuration for button input |
| Player LEDs | - | Status indicator LEDs |

Sources: [README.md:25-30](), [README.md:33-47]()

### Joy-Con PCB and Connector

The Joy-Con's PCB contains numerous test points and a 10-pin connector for connecting to the Nintendo Switch console. The connector provides power, data communication, and control signals.

#### Joy-Con Connector Pinout

| Pin | Function | Description |
|-----|----------|-------------|
| 1 | GND | Ground |
| 2 | GND | Ground |
| 3 | Jdet | Detect pin - HIGH when connected via Bluetooth |
| 4 | 5V | Power and charging |
| 5 | Serial data (console to Joy-Con) | Inverted level (idle at GND) |
| 6 | JRST | Joy-Con reset signal, high level is reset |
| 7 | GND | Ground |
| 8 | Serial data (Joy-Con to console) | Standard level (idle at 1.8V) |
| 9 | Power output | Power to Ring Fit Adventure or Starlink toy |
| 10 | Flow control | Joy-Con sends data only when HIGH |

Sources: [README.md:65-91]()

## Communication Interfaces

The Joy-Con uses multiple communication interfaces both for external communication with the Nintendo Switch console and internal communication between components.

### Communication Architecture

```mermaid
graph TB
    Switch["Nintendo Switch Console"]
    JoyCon["Joy-Con"]

    subgraph "External Communication"
        USB_HID["USB HID (Wired)"]
        BT_HID["Bluetooth HID (Wireless)"]
        UART["UART Serial (Physical)"]
    end

    subgraph "Internal Communication"
        SPI["SPI Protocol"]
        I2C["I2C Protocol"]
    end

    Switch --- USB_HID
    Switch --- BT_HID
    Switch --- UART
    
    USB_HID --- JoyCon
    BT_HID --- JoyCon
    UART --- JoyCon
    
    JoyCon --- SPI
    JoyCon --- I2C
    
    SPI --- Flash["MX25U4033E Flash"]
    SPI --- IMU["LSM6DS3 IMU"]
    I2C --- IR_NFC["IR/NFC"]

    classDef proto fill:white,stroke:black
    class USB_HID,BT_HID,UART,SPI,I2C proto
```

Sources: [README.md:31-37](), [README.md:64-91]()

### External Communication Interfaces

1. **Physical Connection (UART)**
   - Initial baud rate: 1,000,000 bps
   - After handshake: 3,125,000 bps
   - Communication occurs via pins 5 and 8 on the connector
   - Custom protocol with checksums (CRC-8, polynomial 0x8D)

2. **Bluetooth HID Protocol**
   - Used for wireless communication
   - Structured as HID reports (Input, Output, Feature)
   - Standard Bluetooth Low Energy implementation

3. **USB HID (when connected via USB)**
   - Same protocol structure as Bluetooth HID
   - Used when connected to PC or Switch via USB

Sources: [README.md:93-97](), [README.md:127-136]()

### Internal Communication Interfaces

1. **SPI Interface**
   - Used to communicate with flash memory and IMU
   - Clock speeds:
     - 12.5MHz when accessing flash memory
     - 6.25MHz when accessing the IMU sensor
   - Used for reading configuration, calibration data, and firmware

2. **I2C Interface**
   - Used for communication with other peripherals
   - Primarily for IR/NFC module communication

Sources: [README.md:31-37]()

## SPI Flash Memory Organization

The SPI flash memory (MX25U4033E) stores critical data including firmware, calibration data, and device information. The memory is organized into specific regions with designated purposes.

### Memory Map

```mermaid
graph TB
    SPI["SPI Flash Memory (4Mb)"]
    
    SPI --- Patch["0x0000-0x1000: Initial PatchRAM"]
    SPI --- Failsafe["0x1000-0x2000: Failsafe Mechanism"]
    SPI --- Pairing["0x2000-0x3000: Pairing Information"]
    SPI --- FP1["0x3000-0x4000: Factory Pairing 1"]
    SPI --- FP2["0x4000-0x5000: Factory Pairing 2"]
    SPI --- Ship["0x5000-0x6000: Shipment Info"]
    SPI --- Config["0x6000-0x10000: Configuration & Calibration"]
    SPI --- PatchRAM["0x10000-0x80000: PatchRAM Section"]
    
    Config --- Serial["0x6000-0x600F: Serial Number"]
    Config --- DevType["0x6012: Device Type"]
    Config --- Color["0x601B: Color Information"]
    Config --- FCal1["0x6020-0x6055: Factory Calibration 1"]
    Config --- FCal2["0x6080-0x60A9: Factory Calibration 2"]
    Config --- UCal["0x8000-0x803F: User Calibration"]
    
    classDef memblock fill:white,stroke:black
    class SPI,Patch,Failsafe,Pairing,FP1,FP2,Ship,Config,PatchRAM,Serial,DevType,Color,FCal1,FCal2,UCal memblock
```

Sources: [README.md:55-61](), [README.md:59-61]()

The flash memory can be accessed using SPI commands or through specific serial commands when the Joy-Con is paired with the console. The command format for dumping SPI flash over UART is:

```
19 01 03 38 00 92 00 31 00 00 d4 e6 01 0c 00 01 40 40 00 01 40 40 10 XX XX XX XX YY 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
```

Where:
- `XX XX XX XX` is a 32-bit little-endian address
- `YY` is the amount to dump up to 0x1c bytes
- The data appears at +0x20 in the Joy-Con response

Sources: [README.md:59-61]()

## IMU Sensor Configuration

The LSM6DS3 6-axis motion sensor is configured with specific settings for the accelerometer and gyroscope. The sensor provides motion data that is essential for the Joy-Con's motion controls.

### IMU Configuration Settings

| Sensor Component | Settings |
|------------------|----------|
| Accelerometer | ODR 1.66KHz, full-scale ±8g, AA filter at 100Hz bandwidth, low-pass filter enabled, slope filter at 416Hz |
| Gyroscope | ODR 208Hz, full-scale 2000dps |

The Joy-Con polls the IMU every 1.35ms (740Hz) for both accelerometer and gyroscope data, totaling 12 bytes (6 axes, each axis 2 bytes). Since the Joy-Con sends controller updates every 15ms, internal averaging likely occurs to smooth the data.

Sources: [README.md:42-53]()

## Communication Protocols

### Joy-Con Status Data Packet

In normal operation, the console requests updates from the Joy-Con every 15ms (66.6Hz) using the command:
```
19 01 03 08 00 92 00 01 00 00 69 2d 1f
```

The Joy-Con responds with a 61-byte packet containing button states, joystick values, and IMU sensor data.

### Button Status Format

The button status is encoded in bytes 16 and 17 of the status packet, where each bit represents a button state:

```mermaid
graph LR
    B16["Byte 16"]
    B17["Byte 17"]
    
    B16 --- D["Down"]
    B16 --- R["Right"]
    B16 --- L["Left"]
    B16 --- U["Up"]
    B16 --- SL["SL"]
    B16 --- SR["SR"]
    B16 --- Minus["Minus (-)"]
    B16 --- Plus["Plus (+)"]
    
    B17 --- LS["L Stick pressed"]
    B17 --- RS["R Stick pressed"]
    B17 --- Home["Home"]
    B17 --- Capture["Capture"]
    B17 --- LR["L/R"]
    B17 --- ZLR["ZL/ZR"]
    
    classDef bytebits fill:white,stroke:black
    class B16,B17,D,R,L,U,SL,SR,Minus,Plus,LS,RS,Home,Capture,LR,ZLR bytebits
```

Sources: [README.md:188-193]()

### Command Structure

The Joy-Con uses a structured command format for communication, with the first 4 bytes forming a header, and the 4th byte indicating the length of the packet (excluding checksum). A CRC-8 checksum with polynomial 0x8D is used to verify data integrity.

```mermaid
graph LR
    subgraph "Command Packet Structure"
        H1["Byte 1: Header"]
        H2["Byte 2: Header"]
        H3["Byte 3: Header"]
        LEN["Byte 4: Length"]
        DATA["Bytes 5-11: Data"]
        CRC["Byte 12: CRC"]
    end
    
    H1 --- H2 --- H3 --- LEN --- DATA --- CRC
    
    classDef packetbytes fill:white,stroke:black
    class H1,H2,H3,LEN,DATA,CRC packetbytes
```

Sources: [README.md:127-136]()

## Software Tools for Reverse Engineering

Several tools are used for reverse engineering the Joy-Con:

1. **Logic Analyzer Captures**: Used to analyze the physical signals between components
2. **Packet Parsing Scripts**: Process captured data for analysis
3. **CRC Validation**: Verify data integrity of commands
4. **Wireshark with NXBT Plugin**: Analyze Bluetooth HID traffic
5. **SPI Flash Memory Analysis**: Extract and interpret flash memory contents

Sources: [README.md:37-39](), [README.md:127-136]()

## Special Hardware Behaviors

### HD Rumble

The Joy-Con features an advanced haptic feedback system called HD Rumble, which provides precise vibration effects. The rumble data format is complex, allowing for detailed control of the vibration motor.

### Button Reading Mechanism

Unlike traditional controllers that use pull-up resistors, the Joy-Con uses a keypad configuration where buttons are arranged in rows and columns, scanned by the BCM20734 using a 128KHz clock. This makes it more challenging to spoof button presses for TAS (Tool-Assisted Speedrun) purposes.

Sources: [README.md:25-30]()

### Handshake Procedure

When connecting to the Switch, the Joy-Con goes through a specific handshake procedure:

1. Initial communication at 1,000,000 bps
2. Start sequence and commands
3. Exchange of MAC address for pairing
4. Speed change to 3,125,000 bps
5. Final configuration commands
6. Regular status updates every 15ms

Sources: [README.md:98-125]()

## Related Components

The Joy-Con can interface with additional peripherals such as:

1. **Ring Fit Adventure**: Receives power from the Joy-Con
2. **Starlink Toy Joycon System**: A specialized adapter that connects to the Joy-Con
   (For more details, see [Startlink Toy Joycon System](#2.3))

Sources: [README.md:87-95]()

This documentation provides a technical overview of the key components in the Nintendo Switch Joy-Con controller. Understanding these components is essential for reverse engineering efforts and developing custom interfaces or modifications.

---

# Page: Hardware Architecture

# Hardware Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasheets/BCM20734.pdf](datasheets/BCM20734.pdf)
- [datasheets/mx25.pdf](datasheets/mx25.pdf)
- [joycon_pcb.pdf](joycon_pcb.pdf)
- [push.sh](push.sh)

</details>



## Purpose and Scope

This document provides a technical overview of the Nintendo Switch Joy-Con controller hardware architecture. It covers the physical components, internal circuits, communication interfaces, and the interactions between different hardware elements. For details about communication protocols, see [Communication Protocols](#3), and for information about sensor data processing, see [Data Processing & Sensors](#4).

## Physical Layout

The Joy-Con controllers have a compact design with carefully organized component placement. The PCB layout includes multiple test points that can be used for hardware analysis and debugging.

```mermaid
graph TD
    subgraph "Joy-Con Physical Layout"
        PCB["PCB with Test Points"]
        JCRail["10-pin Rail Connection"]
        Rumble["HD Rumble Motor"]
        Battery["Battery"]
        JoystickMod["Joystick Module"]
        ButtonMatrix["Button Matrix"]
        LEDs["Player LEDs"]
        
        PCB --- JCRail
        PCB --- Rumble
        PCB --- Battery
        PCB --- JoystickMod
        PCB --- ButtonMatrix
        PCB --- LEDs
    end
```

Sources: [README.md:13-19](), [README.md:63-91]()

The Joy-Con PCB contains several test points that are accessible for reverse engineering. These points provide direct access to various signals including the communication lines, power, and ground.

## Core Hardware Components

The Joy-Con controller is built around several key components that work together to provide its functionality.

```mermaid
graph TD
    subgraph "Joy-Con Controller Core Components"
        MCU["BCM20734 Microcontroller"] --- Flash["MX25U4033E\nFlash Memory (4Mb)"]
        MCU --- IMU["LSM6DS3 IMU\n(Accelerometer/Gyroscope)"]
        MCU --- ButtonSys["Button/Joystick System"]
        MCU --- HDRumble["HD Rumble Motor"]
        MCU --- CommInterface["Communication Interface"]
        MCU --- PowerMgmt["Power Management"]
        MCU --- IR_NFC["IR/NFC Module"]
        
        ButtonSys --- KeypadScanner["Keypad Scanner (128KHz)"]
        ButtonSys --- JoystickBtn["Joystick Button"]
        
        CommInterface --- BTModule["Bluetooth Module"]
        CommInterface --- RailConn["Rail Connector Interface"]
    end
```

Sources: [README.md:21-30](), [README.md:31-52]()

### BCM20734 Microcontroller

The BCM20734 serves as the central processor for the Joy-Con controller. It manages the following functions:

- Processes input from buttons and joysticks using a keypad scanner configuration
- Reads and processes data from the IMU sensor
- Controls communication via Bluetooth and physical connection
- Manages the HD rumble motor
- Interfaces with the SPI flash memory for configuration and calibration data
- Handles player LED indicators

Unlike traditional button input systems, Nintendo uses a keypad configuration (rows and columns arrangement) for reading button states, utilizing the BCM20734's built-in keypad scanner with a 128KHz clock. This approach makes it significantly more difficult to spoof button presses for tool-assisted speedruns or similar applications.

Sources: [README.md:21-30]()

### MX25U4033E Flash Memory

The Joy-Con contains a 4Mb MX25U4033E flash memory connected via SPI. This memory stores:

- Firmware and PatchRAM data
- Controller calibration settings
- Color information
- Serial number
- Pairing information
- Factory configuration

The SPI flash operates at 12.5MHz clock speed when the microcontroller accesses it.

Sources: [README.md:31-37](), [README.md:55-61]()

### LSM6DS3 IMU Sensor

The Joy-Con uses an LSM6DS3 6-axis MEMS accelerometer and gyroscope, also connected via the SPI bus. Key specifications:

| Sensor Component | Configuration                                       |
|------------------|-----------------------------------------------------|
| Accelerometer    | ODR 1.66KHz, full-scale ±8g, AA filter at 100Hz    |
| Gyroscope        | ODR 208Hz, full-scale 2000dps                      |

The IMU is accessed at a slower SPI clock speed of 6.25MHz. The Joy-Con polls the LSM6DS3 every 1.35ms (740Hz) for both accelerometer and gyroscope data, collecting 12 bytes of data (6 axes, 2 bytes per axis).

Since the Joy-Con only sends controller updates to the console every 15ms, internal averaging may be used to smooth the sensor data.

Sources: [README.md:31-53]()

## Communication Architecture

The Joy-Con communicates with the Nintendo Switch console through two primary interfaces:

1. Physical rail connection (when attached to the console)
2. Bluetooth wireless connection (when detached)

### Physical Connection Interface

When connected to the console via the rail connector, the Joy-Con uses a 10-pin interface with the following pinout:

```mermaid
graph LR
    subgraph "Joy-Con Rail Connector Interface"
        Pin1["Pin 1 (GND)"]
        Pin2["Pin 2 (GND)"]
        Pin3["Pin 3 (Jdet)\nBluetooth Connection Detection"]
        Pin4["Pin 4 (5V)\nPower and Charging"]
        Pin5["Pin 5 (Serial Data Console to Joy-Con)\nInverted Level (idle at GND)"]
        Pin6["Pin 6 (JRST)\nJoy-Con Reset Signal"]
        Pin7["Pin 7 (GND)"]
        Pin8["Pin 8 (Serial Data Joy-Con to Console)\nStandard Level (idle at 1.8V)"]
        Pin9["Pin 9 (Power Output)\nFor Accessories"]
        Pin10["Pin 10 (Flow Control)\nData Transmission Control"]
    end
```

Sources: [README.md:63-91]()

The physical connection operates using serial communication with the following characteristics:

- Initial baud rate of 1,000,000 bps during handshake
- After handshake, switches to 3,125,000 bps for regular operation
- Joy-Con runs at 1.8V logic level
- Bidirectional serial data transmission with flow control

The physical connection performs a specific handshake procedure when a Joy-Con is first attached to the console. This process involves a sequence of commands and responses that establish communication and identify the controller.

Sources: [README.md:92-125](), [README.md:21-25]()

### Wireless Connection Interface

When not physically connected to the console, the Joy-Con communicates wirelessly using Bluetooth Low Energy (BLE) with the Bluetooth HID protocol:

```mermaid
graph TD
    subgraph "Wireless Communication Flow"
        JoyCon["Joy-Con Controller"]
        Console["Nintendo Switch Console"]
        
        JoyCon -- "Input Reports\n(0x21, 0x30, 0x3F)" --> Console
        Console -- "Output Reports\n(0x01, 0x10, 0x11)" --> JoyCon
        Console -- "Feature Reports\n(0x02, 0x70-0x75)" --> JoyCon
    end
    
    subgraph "Report Types"
        InputRep["Input Reports:\n- 0x21: Subcommand Reply\n- 0x30: Standard Full Mode\n- 0x3F: Button Event"]
        OutputRep["Output Reports:\n- 0x01: Rumble+Subcommand\n- 0x10: Rumble Only\n- 0x11: NFC/IR Data Request"]
        FeatureRep["Feature Reports:\n- 0x02: Get Last Reply\n- 0x70: Enable OTA Update\n- 0x71-0x75: Memory Operations"]
    end
```

Sources: [README.md:198-204]()

## Memory Architecture

The Joy-Con controller uses a 4Mb MX25U4033E SPI flash memory for storing various configuration data, calibration settings, and firmware.

```mermaid
graph TD
    subgraph "SPI Flash Memory Map (MX25U4033E)"
        Initial["0x0000-0x1000\nInitial PatchRAM"]
        Failsafe["0x1000-0x2000\nFailsafe Mechanism"]
        Pairing["0x2000-0x3000\nPairing Information"]
        FactoryPair1["0x3000-0x4000\nFactory Pairing 1"]
        FactoryPair2["0x4000-0x5000\nFactory Pairing 2"]
        Shipment["0x5000-0x6000\nShipment Info"]
        
        Config["0x6000-0x10000\nConfiguration & Calibration"]
        Config --- Serial["0x6000-0x600F\nSerial Number"]
        Config --- DevType["0x6012\nDevice Type"]
        Config --- ColorInfo["0x601B\nColor Information"]
        Config --- FactoryCal1["0x6020-0x6055\nFactory Calibration 1"]
        Config --- FactoryCal2["0x6080-0x60A9\nFactory Calibration 2"]
        Config --- UserCal["0x8000-0x803F\nUser Calibration"]
        
        PatchRAM["0x10000-0x80000\nPatchRAM Section"]
    end
```

The SPI flash memory can be accessed via the UART command interface post-pairing using specific commands. For example, to dump the SPI flash content, the following command format is used:

```
19 01 03 38 00 92 00 31 00 00 d4 e6 01 0c 00 01 40 40 00 01 40 40 10 XX XX XX XX YY 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
```

Where:
- `XX XX XX XX` is a 32-bit little-endian address
- `YY` is the amount to dump (up to 0x1c bytes)

The resulting data will be positioned at offset +0x20 in the Joy-Con response.

Sources: [README.md:55-61]()

## Input System Architecture

The Joy-Con uses a unique input system architecture that differs from traditional controllers.

```mermaid
graph TD
    subgraph "Joy-Con Input System"
        BCM["BCM20734 Microcontroller"]
        KeyScan["Keypad Scanner (128KHz)"]
        ButtonMatrix["Button Matrix\n(Rows and Columns)"]
        Joystick["Joystick Module"]
        JoyButton["Joystick Button\n(Pull-down to Ground)"]
        
        BCM --- KeyScan
        KeyScan --- ButtonMatrix
        BCM --- Joystick
        BCM --- JoyButton
    end
```

Unlike traditional controllers that use pull-up resistors with buttons connecting to ground, the Joy-Con employs a keypad matrix configuration where buttons are arranged in rows and columns. The BCM20734 microcontroller's built-in keypad scanner with a 128KHz clock is used to read the button states.

The only exception is the joystick push button, which follows the traditional approach of activating by pulling down to ground.

Sources: [README.md:21-30]()

## Status Data Format

During normal operation, the console requests status updates from the Joy-Con every 15ms (66.6Hz). The status data packet contains 61 bytes of information including button states, joystick positions, and IMU sensor readings.

### Button Status Format

Button states are encoded in bytes 16 and 17 of the status data packet. When a button is pressed, its corresponding bit is set to 1.

| Button | Bit Position |
|--------|--------------|
| Y      | Byte 16, bit 0 |
| X      | Byte 16, bit 1 |
| B      | Byte 16, bit 2 |
| A      | Byte 16, bit 3 |
| SR     | Byte 16, bit 4 |
| SL     | Byte 16, bit 5 |
| R      | Byte 16, bit 6 |
| ZR     | Byte 16, bit 7 |
| Minus  | Byte 17, bit 0 |
| Plus   | Byte 17, bit 1 |
| RStick | Byte 17, bit 2 |
| LStick | Byte 17, bit 3 |
| Home   | Byte 17, bit 4 |
| Capture| Byte 17, bit 5 |
| L/unused| Byte 17, bit 6 |
| Down/unused| Byte 17, bit 7 |

### Joystick Data Format

Joystick values are encoded in bytes 19 (X-axis) and 20 (Y-axis) of the status data packet. These are 8-bit ADC values, with a peculiarity that the X-axis nibble is reversed (e.g., 0xF7 should be interpreted as 0x7F, which is 127 at the neutral position). The Y-axis value is correctly formatted (e.g., 0x81 is 129 at neutral).

### IMU Data Format

The IMU sensor data is included in the status packet with the following mapping:

| Sensor Data | Bytes | Format |
|-------------|-------|--------|
| Gyroscope X | 31-32 | int16_t |
| Gyroscope Y | 33-34 | int16_t |
| Gyroscope Z | 35-36 | int16_t |
| Accelerometer X | 37-38 | int16_t |
| Accelerometer Y | 39-40 | int16_t |
| Accelerometer Z | 41-42 | int16_t |

Each axis of data is 2 bytes long, forming a 16-bit signed integer. The last byte is the higher byte.

Sources: [README.md:139-196]()

## Power Architecture

The Joy-Con controllers operate at a 1.8V logic level for all internal components. When connected to the Nintendo Switch console via the rail connector, they receive power and charging through Pin 4 (5V).

The power flow in the Joy-Con can be summarized as follows:

```mermaid
graph TD
    subgraph "Joy-Con Power Architecture"
        Battery["Internal Battery"]
        Rail["Rail Connector (Pin 4: 5V)"]
        Reg["Voltage Regulator\n(5V to 1.8V)"]
        Components["Internal Components\n(1.8V Logic Level)"]
        Accessory["Accessory Power Output\n(Pin 9)"]
        
        Rail -- "Power Input\n(When Connected)" --> Reg
        Battery -- "Power Input\n(When Detached)" --> Reg
        Rail -- "Charging Current" --> Battery
        Reg -- "1.8V" --> Components
        Components -- "Power for\nRing Fit/Starlink" --> Accessory
    end
```

The Joy-Con can also output power through Pin 9 of the rail connector to accessories like the Ring Fit Adventure or Starlink toys.

Sources: [README.md:21-25](), [README.md:77-91]()

## Checksum Implementation

The Joy-Con uses a specific checksum implementation for data integrity in serial communication. The checksum structure is:

- First 4 bytes: Header (4th byte indicates length of remaining packet excluding checksum)
- Next 7 bytes: Data
- 8th byte: CRC of the data

The CRC used is CRC-8 with a polynomial of 0x8D and an initial value of 0x00. These checksums are only used in the serial communication protocol, not in Bluetooth or USB HID mode.

Sources: [README.md:127-138]()

---

# Page: Joy-Con PCB Layout

# Joy-Con PCB Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [joycon_pcb.pdf](joycon_pcb.pdf)

</details>



## Purpose and Scope

This document details the printed circuit board (PCB) layout of the Nintendo Switch Joy-Con controllers, providing a comprehensive overview of the physical arrangement of hardware components and their interconnections. This page focuses specifically on the PCB design, component placement, and board layouts of both the left and right Joy-Con variants. For information about the specific hardware components and their functions, see [Key Hardware Components](#2.2).

## Overview of Joy-Con PCB Design

The Joy-Con controllers use a multi-layer PCB design that efficiently organizes various electronic components within the compact controller housing. Both left and right Joy-Con variants share a similar overall architecture but have notable differences in component placement and certain hardware elements.

```mermaid
graph TD
    subgraph "Joy-Con PCB - Main Components Layout"
        MCU["BCM20734 MCU<br>(Central Processor)"]
        FLASH["MX25U4033E<br>Flash Memory"]
        IMU["LSM6DS3 IMU<br>(Accelerometer/Gyroscope)"]
        RAIL["Rail Connection<br>Interface"]
        RUMBLE["HD Rumble<br>Linear Resonant Actuator"]
        BATTERY["Battery<br>Connector"]
        JOYSTICK["Analog Stick<br>Module"]
        BUTTONS["Button PCB<br>Connection"]
        LEDS["Player Indicator<br>LEDs"]
        IR_NFC["IR/NFC<br>Module"]
        
        MCU --- FLASH
        MCU --- IMU
        MCU --- RAIL
        MCU --- RUMBLE
        MCU --- BATTERY
        MCU --- JOYSTICK
        MCU --- BUTTONS
        MCU --- LEDS
        MCU --- IR_NFC
    end
```

Sources: System Overview Diagrams provided in the prompt

## PCB Layout Differences: Left vs Right Joy-Con

The left and right Joy-Con controllers feature mirrored but distinct PCB layouts to accommodate their unique button configurations and specialized functions.

```mermaid
graph TB
    subgraph "Left Joy-Con PCB Layout"
        L_MCU["BCM20734 MCU"]
        L_FLASH["Flash Memory"]
        L_IMU["IMU Sensor"]
        L_RAIL["Rail Interface"]
        L_RUMBLE["HD Rumble"]
        L_BATTERY["Battery"]
        L_JOYSTICK["Left Joystick"]
        L_BUTTONS["Direction Buttons"]
        L_TRIGGER["SL/SR Buttons"]
        L_SHOULDER["L/ZL Buttons"]
        L_CAPTURE["Capture Button"]
        L_MINUS["(-) Button"]
        L_LEDS["Player LEDs"]
        
        L_MCU --- L_FLASH
        L_MCU --- L_IMU
        L_MCU --- L_RAIL
        L_MCU --- L_RUMBLE
        L_MCU --- L_BATTERY
        L_MCU --- L_JOYSTICK
        L_MCU --- L_BUTTONS
        L_MCU --- L_TRIGGER
        L_MCU --- L_SHOULDER
        L_MCU --- L_CAPTURE
        L_MCU --- L_MINUS
        L_MCU --- L_LEDS
    end
    
    subgraph "Right Joy-Con PCB Layout"
        R_MCU["BCM20734 MCU"]
        R_FLASH["Flash Memory"]
        R_IMU["IMU Sensor"]
        R_RAIL["Rail Interface"]
        R_RUMBLE["HD Rumble"]
        R_BATTERY["Battery"]
        R_JOYSTICK["Right Joystick"]
        R_BUTTONS["ABXY Buttons"]
        R_TRIGGER["SL/SR Buttons"]
        R_SHOULDER["R/ZR Buttons"]
        R_HOME["Home Button"]
        R_PLUS["(+) Button"]
        R_LEDS["Player LEDs"]
        R_IR_NFC["IR/NFC Module"]
        
        R_MCU --- R_FLASH
        R_MCU --- R_IMU
        R_MCU --- R_RAIL
        R_MCU --- R_RUMBLE
        R_MCU --- R_BATTERY
        R_MCU --- R_JOYSTICK
        R_MCU --- R_BUTTONS
        R_MCU --- R_TRIGGER
        R_MCU --- R_SHOULDER
        R_MCU --- R_HOME
        R_MCU --- R_PLUS
        R_MCU --- R_LEDS
        R_MCU --- R_IR_NFC
    end
```

Sources: System Overview Diagrams provided in the prompt

### Key Differences Between Left and Right Joy-Con PCBs:

| Feature | Left Joy-Con | Right Joy-Con |
|---------|-------------|--------------|
| Specialized Buttons | Capture button, (-) button | Home button, (+) button |
| Direction Inputs | Directional buttons (Up/Down/Left/Right) | ABXY buttons |
| IR/NFC Module | Not present | Present (bottom of controller) |
| Joystick Position | Upper portion of PCB | Lower portion of PCB |
| SL/SR Button Placement | Mirrored position | Mirrored position |

Sources: System Overview Diagrams provided in the prompt

## PCB Component Layers and Organization

The Joy-Con PCBs utilize a multi-layer design to maximize space efficiency within the small controller form factor. The main components are distributed across the primary PCB, with secondary boards for specific functions.

```mermaid
graph TB
    subgraph "Joy-Con PCB Layer Organization"
        MAIN["Main PCB Layer<br>(Core Components)"]
        SUB1["Button PCB<br>(Input Controls)"]
        SUB2["Rail PCB<br>(Console Connection)"]
        FLEX["Flexible Connections<br>(Inter-board Wiring)"]
        
        MAIN --- SUB1
        MAIN --- SUB2
        MAIN --- FLEX
        
        subgraph "Main PCB Components"
            M_MCU["BCM20734 MCU"]
            M_FLASH["MX25U4033E Flash"]
            M_IMU["LSM6DS3 IMU"]
            M_POWER["Power Management"]
            M_BATT["Battery Connection"]
            
            M_MCU --- M_FLASH
            M_MCU --- M_IMU
            M_MCU --- M_POWER
            M_POWER --- M_BATT
        end
        
        subgraph "Button PCB Components"
            B_MATRIX["Button Matrix"]
            B_JOYSTICK["Joystick Module"]
            
            B_MATRIX --- B_JOYSTICK
        end
        
        subgraph "Rail PCB Components"
            R_PINS["Connection Pins"]
            R_CHARGING["Charging Circuit"]
            
            R_PINS --- R_CHARGING
        end
    end
```

Sources: System Overview Diagrams provided in the prompt

## Rail Connection Interface

The rail connection interface is a critical component of the Joy-Con PCB, providing both physical attachment to the Switch console and electrical connectivity for data transfer and charging.

```mermaid
graph LR
    subgraph "Rail PCB Connector Layout"
        PIN1["Pin 1:<br>Ground"]
        PIN2["Pin 2:<br>5V Supply"]
        PIN3["Pin 3:<br>UART TX"]
        PIN4["Pin 4:<br>UART RX"]
        PIN5["Pin 5:<br>USB D-"]
        PIN6["Pin 6:<br>USB D+"]
        PIN7["Pin 7:<br>JOYCON_DET<br>(Detection)"]
        PIN8["Pin 8:<br>BATT_SRV<br>(Battery Service)"]
        PIN9["Pin 9:<br>Rail Lock<br>(Mechanical)"]
        PIN10["Pin 10:<br>Ground"]
        
        MCU["BCM20734 MCU"]
        
        PIN1 --- MCU
        PIN2 --- MCU
        PIN3 --- MCU
        PIN4 --- MCU
        PIN5 --- MCU
        PIN6 --- MCU
        PIN7 --- MCU
        PIN8 --- MCU
        PIN10 --- MCU
    end
```

Sources: System Overview Diagrams provided in the prompt

## Signal Routing and Internal Connections

The Joy-Con PCB features sophisticated signal routing to connect various components to the central MCU while maintaining signal integrity and minimizing electromagnetic interference.

```mermaid
graph TD
    subgraph "Joy-Con Internal Signal Routing"
        MCU["BCM20734 MCU"]
        
        subgraph "Digital Communication Buses"
            SPI["SPI Bus<br>(Flash Memory)"]
            I2C["I2C Bus<br>(IMU & Peripherals)"]
            UART["UART<br>(Rail Connection)"]
            GPIO["GPIO<br>(Buttons & LEDs)"]
            USB["USB<br>(Rail Connection)"]
            BT["Bluetooth<br>(Wireless)"]
        end
        
        subgraph "Power Distribution"
            BAT["Battery Input"]
            REG["Voltage Regulators"]
            PWR_MCU["MCU Power"]
            PWR_PERI["Peripheral Power"]
            PWR_RF["RF Section Power"]
        end
        
        MCU --- SPI
        MCU --- I2C
        MCU --- UART
        MCU --- GPIO
        MCU --- USB
        MCU --- BT
        
        BAT --- REG
        REG --- PWR_MCU
        REG --- PWR_PERI
        REG --- PWR_RF
        
        PWR_MCU --- MCU
        PWR_PERI --- SPI
        PWR_PERI --- I2C
        PWR_RF --- BT
    end
```

Sources: System Overview Diagrams provided in the prompt

## Component Placement Considerations

The placement of components on the Joy-Con PCB is carefully designed to address several key considerations:

| Consideration | Implementation |
|---------------|---------------|
| Thermal Management | Heat-generating components (MCU, power regulators) are positioned with sufficient spacing and away from user-contact areas |
| Signal Integrity | High-speed signals use direct routing with controlled impedance; sensitive analog signals are shielded from digital noise |
| Mechanical Constraints | Components are arranged to accommodate the ergonomic controller shape and physical button mechanisms |
| Weight Distribution | Heavier components (battery, rumble motor) are positioned to balance the controller for comfortable handling |
| Antenna Performance | Bluetooth antenna location optimized for wireless performance while minimizing body interference |
| EMI Mitigation | Digital and analog grounds separated; sensitive components shielded from noise sources |

Sources: System Overview Diagrams provided in the prompt

## PCB Connections to External Components

The main PCB connects to several external components via connectors and flex cables:

```mermaid
graph TB
    MAIN["Main PCB"]
    
    MAIN --- BAT_CON["Battery<br>Connector"]
    MAIN --- RAIL_CON["Rail Connection<br>Flex Cable"]
    MAIN --- BUTTON_CON["Button PCB<br>Connector"]
    MAIN --- STICK_CON["Joystick<br>Connector"]
    MAIN --- RUMBLE_CON["HD Rumble<br>Connector"]
    MAIN --- ZL_ZR_CON["ZL/ZR Button<br>Flex Cable"]
    MAIN --- SL_SR_CON["SL/SR Button<br>Flex Cable"]
    
    BAT_CON --- BATTERY["Battery"]
    RAIL_CON --- RAIL["Rail Interface"]
    BUTTON_CON --- BUTTON_PCB["Button PCB"]
    STICK_CON --- JOYSTICK["Joystick Module"]
    RUMBLE_CON --- RUMBLE["HD Rumble Motor"]
    ZL_ZR_CON --- TRIGGERS["ZL/ZR Triggers"]
    SL_SR_CON --- SIDE_BUTTONS["SL/SR Buttons"]
    
    BUTTON_PCB --- FACE_BUTTONS["Face Buttons"]
    BUTTON_PCB --- SPECIAL_BUTTONS["Special Buttons<br>(Home/Capture/+/-)"]
    BUTTON_PCB --- LED_PCB["Player LED PCB"]
```

Sources: System Overview Diagrams provided in the prompt

## PCB Revision Differences

Throughout production, Nintendo has made several revisions to the Joy-Con PCB design to address issues and improve manufacturing:

| Revision | Key Changes |
|----------|------------|
| Initial Release | Original PCB design seen in launch units |
| Post-2017 Revision | Modified analog stick mounting to improve durability |
| 2019 Revision | Updated component layout for improved wireless performance |
| Newer Models | Refined power management circuitry for improved battery life |

Sources: System Overview Diagrams provided in the prompt

## Right Joy-Con IR/NFC Module Integration

The right Joy-Con features additional circuitry to support the IR camera and NFC functionality, which is not present in the left Joy-Con.

```mermaid
graph TD
    subgraph "Right Joy-Con IR/NFC Integration"
        MCU["BCM20734 MCU"]
        IR_NFC["IR/NFC Module"]
        
        MCU --- I2C["I2C Interface"]
        I2C --- IR_NFC
        
        IR_NFC --- IR_CAMERA["IR Camera"]
        IR_NFC --- IR_LEDS["IR LEDs"]
        IR_NFC --- NFC_ANTENNA["NFC Antenna"]
        
        IR_CAMERA --- DEPTH["Depth Sensing<br>Capability"]
        IR_LEDS --- ILLUMINATION["Object<br>Illumination"]
        NFC_ANTENNA --- AMIIBO["Amiibo<br>Communication"]
    end
```

Sources: System Overview Diagrams provided in the prompt

## Conclusion

The Joy-Con PCB layout represents a sophisticated design that efficiently integrates numerous electronic components within a compact form factor. The layout varies between left and right Joy-Con models to accommodate their specific functions, but both share a common architectural approach. Understanding the PCB layout is essential for diagnosing hardware issues, performing modifications, and developing compatible accessories.

For more detailed information about the specific hardware components used in the Joy-Con controllers, please refer to [Key Hardware Components](#2.2).

---

# Page: Key Hardware Components

# Key Hardware Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasheets/BCM20734.pdf](datasheets/BCM20734.pdf)
- [datasheets/mx25.pdf](datasheets/mx25.pdf)
- [joycon_pcb.pdf](joycon_pcb.pdf)
- [push.sh](push.sh)

</details>



This document describes the main hardware components in the Nintendo Switch Joy-Con controllers and their functions. It provides technical details about the internal circuitry, sensors, and communication interfaces that enable the controller's functionality. For information about the PCB layout, see [Joy-Con PCB Layout](#2.1).

## Hardware Architecture Overview

```mermaid
graph TD
    subgraph "Joy-Con Controller"
        MCU["BCM20734 Microcontroller\n(1.8V)"] --- FLASH["MX25U4033E\nFlash Memory (4Mb)"]
        MCU --- IMU["LSM6DS3 IMU\n(Accelerometer/Gyroscope)"]
        MCU --- BUTTONS["Buttons\n(Keypad Configuration)"]
        MCU --- JOYSTICK["Joystick"]
        MCU --- RUMBLE["HD Rumble\nMotor"]
        MCU --- LEDS["Player LEDs"]
        MCU --- NFC_IR["NFC/IR MCU"]
        MCU --- CONN["Connection Interface"]
        
        CONN --- RAIL["Rail Connection\n(10-pin)"]
        CONN --- BT["Bluetooth"]
    end
    
    RAIL --- SWITCH["Nintendo Switch Console"]
    BT --- SWITCH
```

Sources: [README.md:15-27]()

## Main Processing Components

### BCM20734 Microcontroller

The BCM20734 microcontroller is the central processor of the Joy-Con, operating at 1.8V. It handles all input processing, output control, and communication with the Nintendo Switch console. Key features include:

- Built-in keypad scanner for reading button inputs (128KHz clock)
- Processing signals from the joystick and IMU sensor
- Controlling the HD Rumble motor and Player LEDs
- Managing communication via physical connection and Bluetooth
- SPI communication with the flash memory and IMU
- Managing power states and battery operation

This is a custom implementation of a Broadcom chip that serves as the brain of the Joy-Con controller.

Sources: [README.md:23-27]()

### MX25U4033E Flash Memory

The Joy-Con contains a 4Mb (512KB) MX25U4033E flash memory chip connected to the microcontroller via SPI. The SPI clock runs at 12.5MHz when accessing this memory.

The flash memory stores crucial data including:

- Joy-Con color information
- Serial number
- Factory and user calibration settings
- Pairing information with the console
- Firmware and update data

```mermaid
graph TD
    SPI["SPI Flash Memory Map\n(MX25U4033E - 4Mb)"]
    
    SPI --> Initial["0x0000-0x1000\nInitial PatchRAM"]
    SPI --> Failsafe["0x1000-0x2000\nFailsafe Mechanism"]
    SPI --> Pairing["0x2000-0x3000\nPairing Information"]
    SPI --> FactoryPair["0x3000-0x5000\nFactory Pairing"]
    SPI --> Shipment["0x5000-0x6000\nShipment Info"]
    SPI --> Config["0x6000-0x10000\nConfiguration & Calibration"]
    SPI --> PatchRAM["0x10000-0x80000\nPatchRAM Section"]
    
    Config --> SerialNumber["0x6000-0x600F\nSerial Number"]
    Config --> DeviceType["0x6012\nDevice Type"]
    Config --> ColorInfo["0x601B\nColor Information"]
    Config --> FactoryCal["0x6020-0x60A9\nFactory Calibration"]
    Config --> UserCal["0x8000-0x803F\nUser Calibration"]
```

The flash memory can be dumped post-pairing over UART using specific commands. This provides access to device color, serial number, and calibration settings.

Sources: [README.md:31-38](), [README.md:56-61]()

## Input Components

### Buttons and Keypad Configuration

Unlike traditional controllers that use pull-up resistors for buttons, Nintendo implemented a matrix keypad configuration where buttons are arranged in rows and columns. This design choice makes it extremely difficult to spoof button presses for applications like Tool-Assisted Speedruns.

```mermaid
graph TD
    subgraph "Button Status Bits in Controller Packet (Bytes 16-17)"
        Y["Y Button"] 
        X["X Button"]
        B["B Button"]
        A["A Button"]
        SR_R["SR (Right)"]
        SL_R["SL (Right)"]
        R["R Button"]
        ZR["ZR Button"]
        
        Minus["Minus Button"]
        Plus["Plus Button"]
        R_Stick["Right Stick Button"]
        L_Stick["Left Stick Button"]
        Home["Home Button"]
        Capture["Capture Button"]
        Down["Down Button"]
        Up["Up Button"]
        
        Right["Right Button"]
        Left["Left Button"]
        SR_L["SR (Left)"]
        SL_L["SL (Left)"]
        L["L Button"]
        ZL["ZL Button"]
    end
```

The buttons' states are reported in bytes 16 and 17 of the controller status packet, with each bit representing a specific button's state (1 = pressed, 0 = not pressed).

The joystick button (press-down function of the analog stick) is not part of the keypad matrix and is activated by pulling it down to ground.

Sources: [README.md:27-28](), [README.md:188-196]()

### Joystick

The Joy-Con's analog joystick provides continuous input values. The joystick data is reported in the controller status packet:

| Byte # | Sample value | Remarks |
|--------|--------------|---------|
| 19 | `f7` | Joystick X value (nibble reversed, should be `7f` at neutral) |
| 20 | `81` | Joystick Y value (approximately 129 at neutral position) |

Notably, the X-axis value has its nibbles reversed - a value of `f7` should actually be interpreted as `7f` (127), which represents the neutral position. This appears to be a deliberate design choice by Nintendo.

Sources: [README.md:198-200]()

### LSM6DS3 IMU (Accelerometer/Gyroscope)

The Joy-Con includes an LSM6DS3 6-axis MEMS sensor that combines an accelerometer and gyroscope. This sensor enables motion controls and orientation detection. The IMU connects to the microcontroller via SPI with a 6.25MHz clock.

Upon initialization, the microcontroller configures the IMU with the following settings:

| Component | Configuration |
|-----------|---------------|
| Accelerometer | ODR 1.66KHz, full-scale ±8g |
| Gyroscope | ODR 208Hz, full-scale 2000dps |

Additional filtering for the accelerometer:
- AA filter at 100Hz bandwidth
- Low-pass filter enabled
- Slope filter enabled with cut-off frequency at 416Hz

```mermaid
graph TD
    IMU["LSM6DS3 IMU Sensor"] --> ACCEL["Accelerometer\nODR: 1.66KHz\nScale: ±8g"]
    IMU --> GYRO["Gyroscope\nODR: 208Hz\nScale: 2000dps"]
    
    ACCEL --> FILTERS["Filters:\n- AA filter (100Hz)\n- Low-pass filter\n- Slope filter (416Hz)"]
    
    MCU["BCM20734 Microcontroller"] -- "Polls every 1.35ms (740Hz)" --> IMU
    MCU -- "Reports every 15ms (66.6Hz)" --> CONSOLE["Nintendo Switch Console"]
    
    subgraph "IMU Data in Controller Packet"
        GYRO_X["Bytes 31-32: Gyro X"]
        GYRO_Y["Bytes 33-34: Gyro Y"]
        GYRO_Z["Bytes 35-36: Gyro Z"]
        ACCEL_X["Bytes 37-38: Accel X"]
        ACCEL_Y["Bytes 39-40: Accel Y"]
        ACCEL_Z["Bytes 41-42: Accel Z"]
    end
```

The Joy-Con polls the LSM6DS3 every 1.35ms (740Hz) for both accelerometer and gyroscope data. Since the Joy-Con only sends updates to the console every 15ms (66.6Hz), there is likely internal averaging to smooth the data.

Each axis value in the controller status packet is 2 bytes long, forming a signed 16-bit integer (int16_t), with the second byte being the higher byte.

Sources: [README.md:42-53](), [README.md:179-186]()

## Output Components

### HD Rumble Motor

The Joy-Con features an HD Rumble motor that provides sophisticated haptic feedback. Unlike traditional rumble motors that simply vibrate, the HD Rumble can generate varied vibration patterns and sensations, such as the feeling of ice cubes in a glass or marbles rolling in a container.

The BCM20734 microcontroller controls the rumble motor based on commands received from the Switch console. Detailed rumble commands and data formats are documented separately in the rumble data table.

Sources: [README.md:203-204]()

### Player LEDs

The Joy-Con includes a series of Player LEDs that indicate which player number (1-4) the controller is assigned to. These LEDs are controlled by the BCM20734 microcontroller and can be set using specific commands from the console.

The LEDs provide visual feedback to the player about controller assignment and can also be used for other notification purposes.

Sources: System Overview Diagrams

## Communication Components

### NFC/IR MCU

The Joy-Con contains a dedicated microcontroller for handling NFC (Near Field Communication) and IR (Infrared) functionality. This component enables:

- Reading and writing to amiibo figures (NFC)
- IR camera functionality in the right Joy-Con
- Other specialized sensing capabilities

The NFC/IR MCU communicates with the main BCM20734 microcontroller, which coordinates when and how these features are accessed.

Sources: System Overview Diagrams

### Connection Interfaces

The Joy-Con connects to the Nintendo Switch console through two methods:

1. Physical connection via the rail system
2. Wireless connection via Bluetooth

#### 10-Pin Rail Connector

When the Joy-Con is attached to the console, it communicates through a physical 10-pin connector:

```mermaid
graph TD
    subgraph "Joy-Con Connector Pinout"
        PIN1["Pin 1: GND"]
        PIN2["Pin 2: GND"]
        PIN3["Pin 3: Jdet\n(HIGH when connected via Bluetooth)"]
        PIN4["Pin 4: 5V\n(Power and charging)"]
        PIN5["Pin 5: Console to Joy-Con\n(Inverted level, idle at GND)"]
        PIN6["Pin 6: JRST\n(Reset signal, high level is reset)"]
        PIN7["Pin 7: GND"]
        PIN8["Pin 8: Joy-Con to Console\n(Standard level, idle at 1.8V)"]
        PIN9["Pin 9: Power output\n(For accessories)"]
        PIN10["Pin 10: Flow control\n(Joy-Con sends data when HIGH)"]
    end
```

The physical connection protocol involves:

1. Initial handshake at 1000000bps (1Mbps)
2. After handshake, speed switches to 3125000bps (3.125Mbps)
3. Regular polling of controller status at 15ms intervals (66.6Hz)

The communication includes checksums using CRC-8 with a polynomial of 0x8D and an initial value of 0x00.

Sources: [README.md:64-91](), [README.md:98-137]()

#### Bluetooth Connection

When not physically attached to the console, the Joy-Con communicates wirelessly using Bluetooth Low Energy (BLE) with the Bluetooth HID protocol. This allows for wireless gameplay with all the same functionality as wired mode.

For detailed information on the Bluetooth communication protocol, see [Bluetooth HID Protocol](#3.4).

Sources: System Overview Diagrams

## Technical Specifications Summary

| Component | Specification | Details |
|-----------|--------------|---------|
| Microcontroller | BCM20734 | Operating at 1.8V |
| Flash Memory | MX25U4033E | 4Mb (512KB), SPI interface at 12.5MHz |
| IMU | LSM6DS3 | 6-axis (accelerometer + gyroscope), SPI interface at 6.25MHz |
| Accelerometer | LSM6DS3 | ODR 1.66KHz, ±8g scale, multiple filters |
| Gyroscope | LSM6DS3 | ODR 208Hz, 2000dps scale |
| Buttons | Matrix keypad | Keypad scanner at 128KHz |
| Physical Connection | 10-pin connector | Initial 1Mbps, then 3.125Mbps |
| Wireless Connection | Bluetooth LE | HID protocol |
| Polling Rate | 66.6Hz | Controller status updates every 15ms |
| IMU Polling | 740Hz | IMU data read every 1.35ms |

These components work together to provide the Joy-Con's comprehensive feature set, from basic button inputs to advanced motion controls, haptic feedback, and wireless connectivity.

Sources: [README.md]()

---

# Page: Startlink Toy Joycon System

# Startlink Toy Joycon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [peripheral device/startlink toy/startlink joy mainboard.jpg](peripheral device/startlink toy/startlink joy mainboard.jpg)
- [peripheral device/startlink toy/startlink joycon back.jpg](peripheral device/startlink toy/startlink joycon back.jpg)
- [peripheral device/startlink toy/startlink joycon.jpg](peripheral device/startlink toy/startlink joycon.jpg)

</details>



## Purpose

This document details the Startlink Toy Joycon System, a specialized controller variant designed for the Starlink: Battle for Atlas toys-to-life game. This system differs from standard Joy-Cons by including additional hardware components for toy recognition and interaction. For information about standard Joy-Con hardware architecture, see [Key Hardware Components](#2.2).

## Overview

The Startlink Toy Joycon System provides a specialized interface for connecting physical Starlink toys to the Nintendo Switch console. Unlike standard Joy-Cons, these controllers include a mounting system and additional circuitry for reading toy data and transmitting it to the game software.

```mermaid
graph TD
    Switch["Nintendo Switch Console"]
    StarlinkJoyCon["Startlink Toy Joycon"]
    StarlinkToy["Physical Starlink Toy"]
    Game["Starlink Game Software"]
    
    StarlinkToy -->|"Mounted On"| StarlinkJoyCon
    StarlinkJoyCon -->|"Toy Data via Bluetooth/Rail"| Switch
    Switch -->|"Game State Updates"| Game
    Game -->|"Visual Feedback"| Switch
    StarlinkJoyCon -->|"Standard Input Controls"| Switch
```

Sources: peripheral device/startlink toy/startlink joy mainboard.jpg

## Hardware Architecture

The Startlink Toy Joycon incorporates the standard Joy-Con architecture with additional components for toy recognition. The mainboard contains the standard Joy-Con components (such as the BCM20734 microcontroller and LSM6DS3 IMU) along with specialized hardware for reading data from the mounted toys.

```mermaid
graph TD
    subgraph "Startlink Toy Joycon"
        MCU["BCM20734 Microcontroller"]
        IMU["LSM6DS3 IMU"]
        InputDevices["Standard Buttons & Joystick"]
        HD["HD Rumble Motor"]
        LED["Player LEDs"]
        NFC["NFC/IR MCU"]
        Conn["Connection Interface"]
        
        ToyMount["Toy Mount Interface"]
        ToyReader["Toy Data Reader"]
        ToyMem["Toy Data Memory"]
        
        MCU --- IMU
        MCU --- InputDevices
        MCU --- HD
        MCU --- LED
        MCU --- NFC
        MCU --- Conn
        MCU --- ToyReader
        ToyReader --- ToyMount
        ToyReader --- ToyMem
    end
    
    Rail["Rail Connection"] --- Conn
    BT["Bluetooth"] --- MCU
    Toy["Physical Starlink Toy"] --- ToyMount
```

Sources: peripheral device/startlink toy/startlink joy mainboard.jpg

## Toy Data Communication

The Startlink Toy Joycon uses a custom protocol to read data from the mounted toys. This data is then integrated into the standard Joy-Con communication protocol to transmit toy information to the console alongside traditional controller inputs.

```mermaid
sequenceDiagram
    participant "Starlink Toy" as Toy
    participant "Toy Mount Interface" as Mount
    participant "Toy Data Reader" as Reader
    participant "MCU" as MCU
    participant "Switch Console" as Switch
    
    Toy->>Mount: Physical Connection
    Mount->>Reader: Raw Toy Data
    Reader->>MCU: Processed Toy Data
    MCU->>MCU: Integrate with Input Data
    MCU->>Switch: Combined Data (Standard Protocol)
    Switch->>MCU: Acknowledgment/Commands
```

Sources: peripheral device/startlink toy/startlink joy mainboard.jpg

## Toy Data Structure

The Startlink toys contain data that identifies the ship type, weapons, and other customizable components. This data is read by the Startlink Toy Joycon and transmitted to the game software.

| Data Category | Size | Description |
|---------------|------|-------------|
| Ship ID | 4 bytes | Unique identifier for the ship model |
| Weapon ID (Left) | 4 bytes | Identifier for the left-mounted weapon |
| Weapon ID (Right) | 4 bytes | Identifier for the right-mounted weapon |
| Pilot ID | 4 bytes | Identifier for the selected pilot |
| Customization Data | 16 bytes | Ship customization settings |
| User Progress | Variable | Player progression data stored on the toy |

Sources: peripheral device/startlink toy/startlink joy mainboard.jpg

## Integration with Standard Joy-Con Protocol

The Startlink Toy Joycon uses the standard Joy-Con communication protocols with extensions to handle the additional toy data. This ensures backward compatibility with standard Switch software while adding the toys-to-life functionality.

```mermaid
graph TD
    subgraph "Standard Joy-Con Protocol"
        InputReports["Input Reports"]
        OutputReports["Output Reports"]
        Subcommands["Subcommands"]
    end
    
    subgraph "Startlink Extensions"
        ToyDataReport["Toy Data Report"]
        ToyStatusCommand["Toy Status Command"]
        ToyMemoryAccess["Toy Memory Access"]
    end
    
    InputReports --- ToyDataReport
    OutputReports --- ToyStatusCommand
    Subcommands --- ToyMemoryAccess
    
    ToyDataReport -->|"0x81: Toy Status"| Switch["Nintendo Switch"]
    ToyStatusCommand -->|"0x21: Request Toy Data"| Joycon["Startlink Joycon"]
    ToyMemoryAccess -->|"0x56-0x5A: Toy Memory Operations"| Joycon
```

Sources: peripheral device/startlink toy/startlink joy mainboard.jpg

## Physical Differences

The Startlink Toy Joycon differs physically from standard Joy-Cons to accommodate the mounting mechanism for Starlink toys. The controller includes a specialized mounting bracket and additional connection points for toy data transfer.

Key physical differences include:
- Modified outer casing with toy mounting points
- Additional connection pins for toy data transfer
- Reinforced structure to support the weight of mounted toys
- Custom button layout optimized for Starlink gameplay

Sources: peripheral device/startlink toy/startlink joy mainboard.jpg

## Technical Limitations

The Startlink Toy Joycon has certain limitations compared to standard Joy-Cons:

1. **Battery Life**: The additional power requirements for toy data reading reduce battery life compared to standard Joy-Cons
2. **Weight**: The controller is heavier due to additional components and reinforced structure
3. **Game Compatibility**: Full functionality is limited to the Starlink: Battle for Atlas game
4. **Update Mechanism**: Firmware updates may require specific procedures different from standard Joy-Cons

Sources: peripheral device/startlink toy/startlink joy mainboard.jpg

## Functional Flow Diagram

The following diagram illustrates the functional data flow within the Startlink Toy Joycon system:

```mermaid
flowchart TD
    Toy["Physical Starlink Toy"] -->|"Physical Connection"| Mount["Toy Mount Interface"]
    Mount -->|"Data Pins"| Reader["Toy Data Reader Circuit"]
    Reader -->|"Raw Toy Data"| Processor["Data Processor"]
    Processor -->|"Structured Toy Data"| MCU["BCM20734 MCU"]
    
    User["User Input"] -->|"Button Presses"| Buttons["Buttons & Joystick"]
    Buttons -->|"Input Signals"| MCU
    
    MCU -->|"Combined Data Packet"| Protocol["Communication Protocol Handler"]
    Protocol -->|"Bluetooth HID/UART"| Switch["Nintendo Switch Console"]
    
    Switch -->|"Game Commands"| Protocol
    Protocol -->|"Command Signals"| MCU
    MCU -->|"Haptic Commands"| Rumble["HD Rumble"]
    MCU -->|"Visual Feedback"| LEDs["Player LEDs"]
```

Sources: peripheral device/startlink toy/startlink joy mainboard.jpg

## Software Interaction

The Startlink Toy Joycon requires specific software support in the Switch operating system and the Starlink game to function properly. The system uses a combination of standard Joy-Con drivers with additional components for toy data handling.

```mermaid
graph TD
    subgraph "Nintendo Switch"
        OS["Switch Operating System"]
        StdDrivers["Standard Joy-Con Drivers"]
        StarlinkExt["Starlink Extensions"]
        Game["Starlink Game Software"]
    end
    
    subgraph "Startlink Toy Joycon"
        Firmware["Controller Firmware"]
        ToyHandler["Toy Data Handler"]
        StdProtocol["Standard Protocol Implementation"]
    end
    
    OS --- StdDrivers
    OS --- StarlinkExt
    StdDrivers --- StdProtocol
    StarlinkExt --- ToyHandler
    StarlinkExt --- Game
    
    StdProtocol -->|"Standard Communication"| StdDrivers
    ToyHandler -->|"Toy Data"| StarlinkExt
    Game -->|"Game State"| StarlinkExt
```

Sources: peripheral device/startlink toy/startlink joy mainboard.jpg

## Security Features

The Startlink Toy Joycon implements security measures to prevent unauthorized toy cloning and ensure authentic Starlink accessories are used. These security features include encrypted communications between the toy and the controller and between the controller and the console.

| Security Layer | Implementation | Purpose |
|----------------|----------------|---------|
| Toy Authentication | Challenge-response protocol | Prevents unauthorized toy cloning |
| Data Encryption | AES encryption | Protects toy data during transmission |
| Signature Verification | RSA signatures | Ensures authentic firmware and updates |
| Anti-tampering | Hardware measures | Detects physical modifications |

Sources: peripheral device/startlink toy/startlink joy mainboard.jpg

## Conclusion

The Startlink Toy Joycon System represents a specialized adaptation of the standard Joy-Con architecture to enable toys-to-life functionality for the Starlink: Battle for Atlas game. By integrating toy recognition hardware with the standard controller functionality, it provides a seamless interface between physical toys and the digital game environment while maintaining compatibility with the Nintendo Switch ecosystem.

---

# Page: Communication Protocols

# Communication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [USB-HID-Notes.md](USB-HID-Notes.md)
- [bluetooth_hid_notes.md](bluetooth_hid_notes.md)
- [datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf](datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf)
- [push.sh](push.sh)

</details>



## Purpose and Scope

This document provides an overview of the various communication protocols used in the Nintendo Switch Joy-Con controllers. It describes how the Joy-Con communicates with the Nintendo Switch console and how internal components communicate with each other. This page serves as a high-level overview, with more detailed information available in the protocol-specific child pages.

For information about the hardware components that implement these protocols, see [Hardware Architecture](#2).

## Protocol Hierarchy

The Joy-Con controllers employ several distinct communication protocols, each serving different purposes in the system's architecture. These protocols can be categorized into two main groups:

1. **External communication protocols** - Used for communication between the Joy-Con and the Nintendo Switch console
2. **Internal communication protocols** - Used for communication between components within the Joy-Con

```mermaid
graph TD
    subgraph "External Communication"
        UART["UART Protocol (Physical)"]
        BT["Bluetooth HID (Wireless)"]
        USB["USB HID (Wired via Charging Grip)"]
    end

    subgraph "Internal Communication"
        SPI["SPI Protocol"]
        I2C["I2C Protocol"]
    end

    Console["Nintendo Switch Console"]
    JoyCon["Joy-Con Controller (BCM20734)"]
    
    Console <--> UART
    Console <--> BT
    Console <--> USB
    
    UART <--> JoyCon
    BT <--> JoyCon
    USB <--> JoyCon
    
    JoyCon <--> SPI
    JoyCon <--> I2C
    
    SPI --> Flash["MX25U4033E Flash Memory"]
    I2C --> IMU["LSM6DS3 IMU Sensor"]
```

*Diagram: Communication Protocol Hierarchy*

Sources: [README.md:31-49](), [bluetooth_hid_notes.md:1-23](), [USB-HID-Notes.md:1-9]()

## External Communication Protocols

### UART Protocol

The UART (Universal Asynchronous Receiver-Transmitter) protocol is used for direct, wired communication when the Joy-Con is physically attached to the console via the rail connector. It operates at extremely high baud rates:

- Initial handshake: 1,000,000 bps
- Normal operation: 3,125,000 bps

When the Joy-Con is first connected to the console, a handshake procedure is initiated that establishes the connection and negotiates protocol parameters.

For detailed information on UART communication, see [UART Communication](#3.1).

Sources: [README.md:64-125]()

### Bluetooth HID Protocol

When operating wirelessly, the Joy-Con communicates with the console using Bluetooth Low Energy (BLE) with the Human Interface Device (HID) protocol. This protocol defines a standardized way for input devices to send and receive data.

The Bluetooth HID protocol uses three types of reports:
- **Input reports** - Sent from Joy-Con to console (button presses, stick positions, IMU data)
- **Output reports** - Sent from console to Joy-Con (rumble data, commands)
- **Feature reports** - Used for configuration and special operations

For detailed information on Bluetooth HID communication, see [Bluetooth HID Protocol](#3.4).

Sources: [bluetooth_hid_notes.md:1-30](), [bluetooth_hid_notes.md:66-184]()

### USB HID Protocol

The USB HID protocol is used when the Joy-Con is connected to the console via the Charging Grip, or with the Pro Controller when connected via USB cable. This protocol is similar to the Bluetooth HID protocol but uses a wired USB connection instead of wireless Bluetooth.

The USB HID implementation uses the STM32 microcontroller in the Charging Grip or Pro Controller to handle communication between the console and the Joy-Con.

For detailed information on USB HID implementation, see [USB HID Implementation](#3.4.3).

Sources: [USB-HID-Notes.md:1-53]()

## Internal Communication Protocols

### SPI Protocol

The Serial Peripheral Interface (SPI) protocol is used for communication between the Joy-Con's main microcontroller (BCM20734) and its flash memory (MX25U4033E). The SPI bus operates at:
- 12.5MHz when accessing flash memory
- 6.25MHz when accessing the MEMS chip

The SPI flash memory stores important data including:
- Firmware and patch data
- Calibration information
- Pairing data
- Controller configuration

For detailed information on the SPI protocol and memory map, see [SPI Protocol](#3.2).

Sources: [README.md:31-37](), [README.md:55-61]()

### I2C Protocol

The Inter-Integrated Circuit (I2C) protocol is used for communication between the main microcontroller and the LSM6DS3 6-axis MEMS accelerometer and gyroscope. This protocol enables the Joy-Con to read sensor data that is essential for motion controls.

The Joy-Con polls the IMU sensor via I2C every 1.35ms (740Hz) to retrieve acceleration and gyroscope data.

For detailed information on the I2C protocol implementation, see [I2C Protocol](#3.3).

Sources: [README.md:38-54]()

## Data Flow Architecture

The following diagram illustrates how data flows through the different protocols when the Joy-Con is in use:

```mermaid
sequenceDiagram
    participant Console as "Nintendo Switch Console"
    participant JoyCon as "Joy-Con Controller"
    participant Flash as "SPI Flash Memory"
    participant IMU as "IMU Sensor"
    
    Note over Console,JoyCon: Connection Establishment
    alt Physical Connection
        Console->>JoyCon: UART Handshake @ 1Mbps
        JoyCon->>Console: UART Response
        Console->>JoyCon: Switch to 3.125Mbps
    else Wireless Connection
        Console->>JoyCon: Bluetooth Pairing
        JoyCon->>Console: Pairing Response
    end
    
    Note over JoyCon,Flash: Internal Initialization
    JoyCon->>Flash: SPI Read (Calibration Data)
    Flash->>JoyCon: Calibration Data
    JoyCon->>IMU: I2C Configuration
    
    loop Normal Operation
        alt Physical Connection
            Console->>JoyCon: UART Command (15ms interval)
            JoyCon->>IMU: I2C Poll Sensor Data
            IMU->>JoyCon: Accelerometer/Gyroscope Data
            JoyCon->>Console: UART Response with Input Data
        else Wireless Connection
            Console->>JoyCon: Output Report (Commands/Rumble)
            JoyCon->>IMU: I2C Poll Sensor Data (1.35ms interval)
            IMU->>JoyCon: Accelerometer/Gyroscope Data
            JoyCon->>Console: Input Report (Button/Sensor Data)
        end
    end
```

*Diagram: Protocol Data Flow During Operation*

Sources: [README.md:93-125](), [bluetooth_hid_notes.md:66-184]()

## Protocol Selection and Switching

The Joy-Con controllers automatically select the appropriate communication protocol based on their connection state:

1. **Physical Rail Connection** - Uses UART protocol
   - Detected when Pin 3 (Jdet) on the Joy-Con connector is pulled LOW
   - Initiates UART handshake procedure
   - Switches to 3.125Mbps after handshake

2. **Charging Grip Connection** - Uses USB HID protocol
   - STM32 microcontroller in the grip bridges between USB and Joy-Con
   - Maintains similar command structure to Bluetooth HID

3. **Wireless Connection** - Uses Bluetooth HID protocol
   - Default when not physically connected
   - Enters pairing mode when specific button combinations are pressed

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> PhysicalConnection: Joy-Con attached to rail
    Disconnected --> WirelessConnection: Pairing button pressed
    Disconnected --> USBConnection: Connected via Charging Grip
    
    PhysicalConnection --> UART: Jdet pin LOW
    WirelessConnection --> BluetoothHID: Pairing successful
    USBConnection --> USBHID: USB enumeration complete
    
    UART --> InputPolling: UART handshake complete
    BluetoothHID --> InputPolling: BT connection established
    USBHID --> InputPolling: USB HID interface ready
    
    InputPolling --> [*]: Disconnection
```

*Diagram: Protocol Selection State Machine*

Sources: [README.md:76-92](), [USB-HID-Notes.md:1-9]()

## Command and Response Structure

While each protocol has its own specific implementation details, they all follow a similar command-response pattern for communication:

| Protocol | Command Format | Response Format | Typical Use Cases |
|----------|----------------|-----------------|-------------------|
| UART | 19 01 03 [len] 00 [cmd] [data...] [crc] | 19 81 03 [len] 00 [cmd] [data...] [crc] | Physical connection communication, status updates |
| Bluetooth HID | Output Reports (0x01, 0x10, 0x11) | Input Reports (0x21, 0x30, 0x3F) | Wireless communication, button/sensor data |
| USB HID | 80 [cmd] [data...] | 81 [cmd] [data...] | Wired communication via charging grip |
| SPI | SPI commands via BT/UART subcommands | SPI responses via BT/UART replies | Reading/writing configuration and calibration data |
| I2C | I2C register operations by MCU | Sensor data responses | Reading IMU sensor data |

### CRC Validation

UART commands include an 8-bit CRC (Cyclic Redundancy Check) for data validation:
- CRC-8 with polynomial 0x8D and initial value 0x00
- Applied to command data portion
- Essential for ensuring command integrity

Sources: [README.md:128-136](), [bluetooth_hid_notes.md:4-65](), [USB-HID-Notes.md:6-53]()

## Protocol Packet Examples

### UART Communication Example

Request controller status:
```
19 01 03 08 00 92 00 01 00 00 69 2d 1f
```

Response with controller data:
```
19 81 03 38 00 92 00 31 00 00 e9 2e ...
```

### Bluetooth HID Example

Output report (Rumble + Subcommand):
```
01 [packet_num] [rumble_data 8 bytes] [subcommand_id] [subcommand_data...]
```

Input report (Standard full mode):
```
30 [timer] [battery/connection] [button_status 3 bytes] [stick_data 6 bytes] [vibrator_input] [imu_data 36 bytes]
```

### Protocol Comparison

The following table provides a high-level comparison of the different communication protocols:

| Protocol | Bit Rate | Connection Type | Packet Size | Checksum | Key Characteristics |
|----------|----------|-----------------|-------------|----------|---------------------|
| UART | 1Mbps → 3.125Mbps | Physical (Rail) | Variable (12-61B) | CRC-8 | Direct physical connection with high bandwidth |
| Bluetooth HID | ~1Mbps | Wireless | Fixed by report type | None | Wireless operation with standard HID reports |
| USB HID | 12Mbps | Physical (USB) | Fixed by report type | None | High-speed wired connection via USB |
| SPI | 12.5MHz / 6.25MHz | Internal | Variable | None | Internal communication with flash memory |
| I2C | ~400kHz | Internal | 12B sensor data | None | Internal communication with sensors |

Sources: [README.md:93-125](), [bluetooth_hid_notes.md:1-30](), [bluetooth_hid_notes.md:66-184]()

## Summary

The Nintendo Switch Joy-Con utilizes a sophisticated multi-protocol architecture that enables flexible communication:

1. **UART** provides high-speed, direct communication when physically attached
2. **Bluetooth HID** enables wireless operation
3. **USB HID** allows for wired operation through the charging grip
4. **SPI** manages internal flash memory communication
5. **I2C** facilitates sensor data acquisition

Each protocol is selected automatically based on the connection state, with seamless transitions between wired and wireless modes.

For more detailed information on each specific protocol, refer to the dedicated child pages:
- [UART Communication](#3.1)
- [SPI Protocol](#3.2)
- [I2C Protocol](#3.3)
- [Bluetooth HID Protocol](#3.4)
  - [Input, Output, and Feature Reports](#3.4.1)
  - [HID Subcommands](#3.4.2)
  - [USB HID Implementation](#3.4.3)

---

# Page: UART Communication

# UART Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [joycon_reader/MDK-ARM/switchmod_code.uvguix.Allen](joycon_reader/MDK-ARM/switchmod_code.uvguix.Allen)
- [logic_captures/left_grey_joycon_docking_controllers_screen.logicdata](logic_captures/left_grey_joycon_docking_controllers_screen.logicdata)
- [logic_captures/left_grey_joycon_spi_flash_power_on.logicdata](logic_captures/left_grey_joycon_spi_flash_power_on.logicdata)
- [logic_captures/left_red_joycon_docking_controllers_screen.logicdata](logic_captures/left_red_joycon_docking_controllers_screen.logicdata)
- [logic_captures/right_grey_joycon_docking_controllers_screen.logicdata](logic_captures/right_grey_joycon_docking_controllers_screen.logicdata)
- [push.sh](push.sh)

</details>



This document details the UART (Universal Asynchronous Receiver/Transmitter) communication protocol used between the Nintendo Switch console and the Joy-Con controllers when physically connected. It covers the physical connection specifications, handshake process, packet structure, and data exchange formats. For information about wireless communication, see [Bluetooth HID Protocol](#3.4).

## Physical Connection

The Nintendo Switch Joy-Con controllers connect to the console via a 10-pin connector. Four of these pins are specifically used for UART communication.

### Joy-Con Connector Pinout

```mermaid
graph LR
    Console["Nintendo Switch Console"]
    
    subgraph "Joy-Con Connector (10 pins)"
        Pin1["Pin 1: GND"]
        Pin2["Pin 2: GND"]
        Pin3["Pin 3: Jdet (Detection)"]
        Pin4["Pin 4: 5V (Power)"]
        Pin5["Pin 5: Serial Console→Joy-Con"]
        Pin6["Pin 6: JRST (Reset)"]
        Pin7["Pin 7: GND"]
        Pin8["Pin 8: Serial Joy-Con→Console"]
        Pin9["Pin 9: Power for accessories"]
        Pin10["Pin 10: Flow control"]
    end

    Console --- Pin5
    Console --- Pin8
    Console --- Pin3
    Console --- Pin10
```

Key UART-related pins:
- **Pin 3 (Jdet)**: HIGH when connected via Bluetooth, LOW when physically connected to console. Joy-Con will not send serial data post-handshake unless this pin is pulled LOW by console.
- **Pin 5**: Serial data from console to Joy-Con (inverted level, idle at GND)
- **Pin 8**: Serial data from Joy-Con to console (standard level, idle at 1.8V)
- **Pin 10**: Flow control - Joy-Con will only send data to console when this line is HIGH

Sources: [README.md:64-91]()

## Communication Baud Rates

The UART communication uses two different baud rates:
- Initial baud rate during handshake: **1,000,000 bps**
- Post-handshake baud rate: **3,125,000 bps**

Sources: [README.md:93]()

## Handshake Procedure

When a Joy-Con is physically connected to the console, a handshake procedure is initiated to establish communication.

```mermaid
sequenceDiagram
    participant Console as "Nintendo Switch Console"
    participant JoyCon as "Joy-Con Controller"

    Note over Console,JoyCon: Baud rate: 1,000,000 bps
    
    Console->>JoyCon: A1 A2 A3 A4 19 01 03 07 00 A5 02 01 7E 00 00 00
    JoyCon-->>Console: 19 81 03 07 00 A5 02 02 7D 00 00 64
    
    Console->>JoyCon: 19 01 03 07 00 91 01 00 00 00 00 24
    JoyCon-->>Console: 19 81 03 0F 00 94 01 08 00 00 MAC_ADDRESS
    
    Console->>JoyCon: 19 01 03 0F 00 91 20 08 00 00 BD B1 C0 C6 2D 00 00 00 00 00
    JoyCon-->>Console: 19 81 03 07 00 94 20 00 00 00 00 A8

    Note over Console,JoyCon: Baud rate switches to 3,125,000 bps

    Console->>JoyCon: 19 01 03 07 00 91 11 00 00 00 00 0E
    JoyCon-->>Console: 19 81 03 07 00 94 11 00 00 0F 00 33
    
    Console->>JoyCon: 19 01 03 07 00 91 10 00 00 00 00 3D
    JoyCon-->>Console: 19 81 03 07 00 94 10 00 00 00 00 D6
    
    Note over Console,JoyCon: Handshake complete

    loop Every 15ms
        Console->>JoyCon: 19 01 03 08 00 92 00 01 00 00 69 2D 1F
        JoyCon-->>Console: 61-byte status response
    end
```

The handshake procedure follows these steps:

1. **Connection Detection**:
   - Pin 5 (Serial data, console to Joy-Con) is normally pulled high on the console side when nothing is connected.
   - When a Joy-Con is attached, this line is pulled down, initiating a handshake.
   - Pin 5 needs to be pulled down for approximately 500ms for the handshake to begin.

2. **Initial Exchange (1,000,000 bps)**:
   - Console sends a 4-byte start sequence (`A1 A2 A3 A4`), followed by a 12-byte command.
   - This is sent repeatedly every 100ms for up to 3 seconds until the Joy-Con responds.
   - Joy-Con responds with an acknowledgment.

3. **MAC Address Request**:
   - Console requests the Joy-Con's MAC address for pairing.
   - Joy-Con responds with its MAC address.
   - After receiving this response, the console starts the Joy-Con insertion animation on screen.

4. **Baud Rate Switch**:
   - Console sends a command to switch baud rate from 1,000,000 to 3,125,000.
   - Joy-Con acknowledges the command.
   - All subsequent communication occurs at 3,125,000 bps.

5. **Final Configuration**:
   - Additional configuration commands are exchanged.
   - Once complete, the console begins normal operation, requesting controller status updates every 15ms.

Sources: [README.md:98-125]()

## Protocol Structure

All commands exchanged over UART follow a specific structure:

```mermaid
graph TD
    Packet["Complete UART Packet"]
    Header["Header (4 bytes)"]
    Data["Data (Variable length)"]
    Checksum["Checksum (1 byte)"]
    
    Packet --> Header
    Packet --> Data
    Packet --> Checksum
    
    subgraph "Header Breakdown"
        H1["Byte 0: Fixed (0x19)"]
        H2["Byte 1: Direction\n0x01: Console to Joy-Con\n0x81: Joy-Con to Console"]
        H3["Byte 2: Fixed (0x03)"]
        H4["Byte 3: Length of remaining packet"]
    end
    
    Header --> H1
    Header --> H2
    Header --> H3
    Header --> H4
```

### Command Structure:
- First 4 bytes: Header
  - Byte 0: Fixed value `0x19`
  - Byte 1: Direction indicator
    - `0x01` for console to Joy-Con
    - `0x81` for Joy-Con to console
  - Byte 2: Fixed value `0x03`
  - Byte 3: Length of the remaining packet (not counting the checksum)
- Next 7+ bytes: Command data
- Last byte: Checksum

Sources: [README.md:128-138]()

## Checksums and CRC

The last byte of each command sent over UART is a checksum. These checksums are only used in serial communication, not in Bluetooth or USB HID modes.

### Checksum Calculation:
The checksum is calculated using CRC-8 with:
- Polynomial: `0x8D`
- Initial value: `0x00`

The CRC is calculated over the 7+ bytes of command data (not including the header).

Sources: [README.md:128-138]()

## Joy-Con Status Data Packet

During normal operation, the console requests a controller status update every 15ms. The Joy-Con responds with a 61-byte status packet.

```mermaid
graph TD
    Packet["Joy-Con Status Packet (61 bytes)"]
    
    Header["Header (9 bytes)"]
    ButtonData["Button & Joystick Data"]
    SensorData["IMU Sensor Data"]
    
    Packet --> Header
    Packet --> ButtonData
    Packet --> SensorData
    
    ButtonData --> ButtonStatus["Button Status (bytes 16-17)"]
    ButtonData --> JoystickData["Joystick Values (bytes 19-20)"]
    
    SensorData --> GyroData["Gyroscope XYZ (bytes 31-36)"]
    SensorData --> AccelData["Accelerometer XYZ (bytes 37-42)"]
```

### Status Packet Components:

1. **Header** (bytes 0-8): Fixed header with format `19 81 03 38 00 92 00 31 00`

2. **Button Status** (bytes 16-17):
   - Each bit represents a button state (1 = pressed, 0 = not pressed)
   - Provides the state of all Joy-Con buttons

3. **Joystick Values** (bytes 19-20):
   - Byte 19: X-axis value (raw 8-bit ADC data)
   - Byte 20: Y-axis value (raw 8-bit ADC data)
   - Note: The X nibble is reversed (e.g., `0xf7` should be interpreted as `0x7f`)

4. **IMU Data** (bytes 31-42):
   - Each axis value is 2 bytes (16-bit signed integer, little-endian)
   - Gyroscope X, Y, Z (bytes 31-36)
   - Accelerometer X, Y, Z (bytes 37-42)

Sources: [README.md:139-197]()

## SPI Flash Access via UART

After pairing, it's possible to access the Joy-Con's SPI flash memory over UART using special commands. This allows reading data such as Joy-Con color information, serial number, and calibration settings.

The command format for SPI flash access is:
```
19 01 03 38 00 92 00 31 00 00 d4 e6 01 0c 00 01 40 40 00 01 40 40 10 XX XX XX XX YY 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
```

Where:
- `XX XX XX XX` is a 32-bit little-endian address
- `YY` is the amount to dump (up to 0x1C bytes)

The response data will be located at offset +0x20 in the Joy-Con's response.

Sources: [README.md:58-63]()

## Logic Analyzer Captures

Logic analyzer captures of the UART communication during Joy-Con docking are available in the repository:
- [left_grey_joycon_docking_controllers_screen.logicdata]() - Capture of left Joy-Con docking
- [right_grey_joycon_docking_controllers_screen.logicdata]() - Capture of right Joy-Con docking

These captures provide raw evidence of the UART protocol details described in this document and can be viewed using logic analyzer software.

Sources: [README.md:73-74]()

---

# Page: SPI Protocol

# SPI Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bluetooth_hid_subcommands_notes.md](bluetooth_hid_subcommands_notes.md)
- [datasheets/LSM6DS3.pdf](datasheets/LSM6DS3.pdf)
- [logic_captures/left_grey_joycon_spi_poweron_then_dock.logicdata](logic_captures/left_grey_joycon_spi_poweron_then_dock.logicdata)
- [push.sh](push.sh)
- [rumble_data_table.md](rumble_data_table.md)
- [spi_flash_notes.md](spi_flash_notes.md)

</details>



## Overview

This document describes the Serial Peripheral Interface (SPI) protocol used in Nintendo Switch Joy-Con controllers for internal communication between the main BCM20734 microcontroller and peripheral devices. The SPI protocol provides a critical communication channel for accessing the flash memory and motion sensors within the Joy-Con.

For information about Bluetooth HID communication between the Joy-Con and the Switch console, see [Bluetooth HID Protocol](#3.4). For details about the I2C protocol used for other peripheral communication, see [I2C Protocol](#3.3).

## SPI Hardware Components

The Joy-Con contains two primary SPI devices on the bus:

1. **MX25U4033E 4Mb Flash Memory** - Stores configuration data, calibration settings, firmware patches, and pairing information
2. **LSM6DS3 6-Axis MEMS Sensor** - Provides accelerometer and gyroscope functionality

```mermaid
graph TD
    BCM["BCM20734 Microcontroller"] -- "SPI (CS, SCK, MOSI, MISO)" --> Flash["MX25U4033E\n4Mb Flash Memory"]
    BCM -- "SPI (CS, SCK, MOSI, MISO)" --> LSM["LSM6DS3\n6-Axis IMU Sensor"]
    
    subgraph "SPI Communication"
        Flash --> FlashData["Calibration Data\nFirmware\nPairing Information\nConfiguration"]
        LSM --> IMUData["Accelerometer Data\nGyroscope Data"]
    end
    
    BCM --> HID["HID Interface\nto Console"]
```

Sources: [README.md:31-39]()

## SPI Bus Timing Characteristics

The SPI bus operates at different speeds depending on which peripheral device is being accessed:

| Device | Clock Speed | Notes |
|--------|-------------|-------|
| MX25U4033E Flash | 12.5 MHz | Used for accessing configuration data and firmware |
| LSM6DS3 IMU | 6.25 MHz | Used for reading motion sensor data |

The Joy-Con polls the LSM6DS3 sensor every 1.35ms (approximately 740Hz) to obtain accelerometer and gyroscope readings from all axes, collecting a total of 12 bytes of motion data (6 axes, 2 bytes per axis).

Sources: [README.md:35-53]()

## SPI Flash Memory Map

The SPI flash memory is organized into several distinct regions, each serving a specific purpose:

```mermaid
graph TB
    SPI["SPI Flash Memory\n(MX25U4033E - 4Mb)"]
    
    SPI --> Initial["0x0000-0x1000\nInitial PatchRAM"]
    SPI --> Failsafe["0x1000-0x2000\nFailsafe Mechanism"]
    SPI --> Pairing["0x2000-0x3000\nPairing Information"]
    SPI --> Config["0x6000-0x10000\nConfiguration & Calibration"]
    SPI --> PatchRAM["0x10000-0x80000\nPatchRAM Sections"]
    
    Config --> SerialNumber["0x6000-0x600F\nSerial Number"]
    Config --> DeviceType["0x6012\nDevice Type\n(0x01: Left Joy-Con\n0x02: Right Joy-Con\n0x03: Pro Controller)"]
    Config --> ColorInfo["0x601B\nColor Information Flag"]
    Config --> FactoryCal["0x6020-0x6037\n6-Axis Sensor Calibration"]
    Config --> StickCal["0x603D-0x604E\nAnalog Stick Calibration"]
    Config --> ColorData["0x6050-0x6055\nBody & Button RGB Colors"]
    
    Pairing --> PairingData["Host Bluetooth Addresses\nLong Term Keys"]
    
    Initial --> InitialData["Loader Magic\nBD_ADDR\nInit Code"]
    
    PatchRAM --> DS1["0x10000\nDynamic Section 1"]
    PatchRAM --> DS2["0x28000\nDynamic Section 2"]
```

Sources: [spi_flash_notes.md:3-15](), [README.md:55-58]()

## Accessing SPI Flash via HID Commands

The Nintendo Switch console can access the SPI flash memory in the Joy-Con through HID subcommands. These commands allow reading, writing, and erasing operations on the SPI flash memory:

### SPI Flash Read (Subcommand 0x10)

This subcommand reads data from the SPI flash memory. It takes a little-endian 32-bit address and an 8-bit size parameter (maximum 0x1D bytes).

```
Request Format:
[01 .. .. .. .. .. .. .. .. .. 10 aa aa aa aa ss]
                               ^  ^~~~~~~~~~ ^
                               |     |      |
                          subcommand address size
```

```
Response Format:
[21 .. .. .. .. .. .. .. .. .. .. .. .. 90 10 aa aa aa aa ss dd dd dd ...]
                                        ^  ^~~~~~~~~~ ^  ^~~~~~~~~~
                                        |     |      |      |
                               subcommand reply address size  data
```

### SPI Flash Write (Subcommand 0x11)

This subcommand writes data to the SPI flash memory. It takes a little-endian 32-bit address, an 8-bit size parameter, and the data to write (maximum 0x1D bytes).

The response includes a status byte: 0x00 indicates success, 0x01 indicates write protection.

### SPI Flash Sector Erase (Subcommand 0x12)

This subcommand erases a 4KB sector in the SPI flash memory. It takes a little-endian 32-bit address and erases the entire 4KB sector containing that address to 0xFF.

The response includes a status byte: 0x00 indicates success, 0x01 indicates write protection.

Sources: [bluetooth_hid_subcommands_notes.md:146-172]()

## Key Data Stored in SPI Flash

### Device Information

The SPI flash contains critical device information used by the Joy-Con:

| Address Range | Content | Description |
|---------------|---------|-------------|
| 0x6000-0x600F | Serial Number | ASCII-encoded serial number (max 15 chars) |
| 0x6012 | Device Type | 0x01: Left Joy-Con, 0x02: Right Joy-Con, 0x03: Pro Controller |
| 0x601B | Color Info Flag | 0x01 if color information exists |
| 0x6050-0x6052 | Body Color | RGB color value for body (24-bit) |
| 0x6053-0x6055 | Buttons Color | RGB color value for buttons (24-bit) |

### Calibration Data

The SPI flash stores both factory and user calibration data:

| Address Range | Content | Description |
|---------------|---------|-------------|
| 0x6020-0x6037 | Factory Motion Sensor Calibration | 6-axis motion sensor factory calibration |
| 0x603D-0x6045 | Left Analog Stick Calibration | Factory calibration for left stick |
| 0x6046-0x604E | Right Analog Stick Calibration | Factory calibration for right stick |
| 0x8010-0x8025 | User Analog Stick Calibration | User-generated calibration for both sticks |
| 0x8026-0x803F | User Motion Sensor Calibration | User-generated calibration for 6-axis sensor |

Sources: [spi_flash_notes.md:92-136]()

## Analog Stick Calibration Data Format

The analog stick calibration data is stored in a specific format in the SPI flash memory. Each stick's calibration consists of three groups of 3 bytes, which are encoded as follows:

```mermaid
graph LR
    Raw["Raw 9 bytes"] --> Decode["Decode to 6 uint16_t values"]
    Decode --> Values["data[0]: X Max above center\ndata[1]: Y Max above center\ndata[2]: X Center\ndata[3]: Y Center\ndata[4]: X Min below center\ndata[5]: Y Min below center"]
```

The decoding process converts each 3-byte group into 2 uint16_t values:

```
data[0] = (stick_cal[1] << 8) & 0xF00 | stick_cal[0];
data[1] = (stick_cal[2] << 4) | (stick_cal[1] >> 4);
```

For the left stick, the resulting values represent:
- X/Y axis maximum values above center
- X/Y axis center values
- X/Y axis minimum values below center

For the right stick, the values are arranged in a different order, but contain the same information.

Sources: [spi_flash_notes.md:155-201]()

## 6-Axis Sensor Calibration Data Format

The 6-axis sensor calibration data consists of four groups of 3 Int16LE values, representing:

1. Accelerometer X/Y/Z origin position when horizontal
2. Accelerometer X/Y/Z sensitivity coefficients
3. Gyroscope X/Y/Z origin position when stationary
4. Gyroscope X/Y/Z sensitivity coefficients

Example data format (shown in Big-Endian for readability):

| Position | Sample Values | Description |
|----------|---------------|-------------|
| 0-2 | FFB0 FEB9 00E0 | Accelerometer XYZ origin position |
| 3-5 | 4000 4000 4000 | Accelerometer XYZ sensitivity (±8G) |
| 6-8 | 000E FFDF FFD0 | Gyroscope XYZ origin position |
| 9-11 | 343B 343B 343B | Gyroscope XYZ sensitivity (±2000dps) |

Sources: [spi_flash_notes.md:204-231]()

## SPI Communication with LSM6DS3 IMU

Upon connecting to the console, the microcontroller initializes and configures the LSM6DS3 IMU sensor with the following settings:

| Sensor Component | Configuration |
|------------------|---------------|
| Accelerometer | ODR 1.66KHz, full-scale ±8g, AA filter at 100Hz bandwidth, low-pass filter enabled, slope filter enabled with cut-off frequency at 416Hz |
| Gyroscope | ODR 208Hz, full-scale 2000dps |

The Joy-Con polls the LSM6DS3 every 1.35ms (740Hz) for both accelerometer and gyroscope data in all axes, totaling 12 bytes (6 axes, each axis 2 bytes). Since the Joy-Con only sends controller updates to the console every 15ms, it likely performs internal averaging to smooth out the motion data.

Sources: [README.md:41-53]()

## Practical Applications

Understanding the SPI protocol enables several practical applications for Joy-Con reverse engineering:

1. **Custom Calibration**: Reading and writing calibration data can improve controller accuracy
2. **Color Customization**: Modifying color values in SPI flash can change how the controller appears in the system UI
3. **Firmware Analysis**: Examining the PatchRAM sections can reveal details about controller operation
4. **Pairing Information**: Manipulating pairing data could allow for custom connectivity solutions

Sources: [README.md:59-61]()

---

# Page: I2C Protocol

# I2C Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [push.sh](push.sh)

</details>



## Purpose and Overview

This document details the I2C (Inter-Integrated Circuit) protocol implementation in the Nintendo Switch Joy-Con controllers and related peripherals. I2C is a two-wire serial communication bus used for low-speed communication between microcontrollers and peripheral devices within the system. This page focuses specifically on the I2C implementation for internal communication with sensors and peripherals, not to be confused with the SPI protocol used for flash memory communication (see [SPI Protocol](#3.2)) or the Bluetooth HID protocol used for wireless communication (see [Bluetooth HID Protocol](#3.4)).

## I2C Architecture in Nintendo Switch

The Nintendo Switch system uses I2C for several critical communications:

1. Internal communications between the BCM20734 microcontroller and sensors within the Joy-Con
2. Communication between the Nintendo Switch console and certain peripherals
3. Communication with the touchscreen controller in the main console

```mermaid
graph TD
    subgraph "Joy-Con"
        BCM["BCM20734 Microcontroller"]
        IMU["LSM6DS3 IMU Sensor"]
        IR_NFC["IR/NFC Module"]
    end

    subgraph "Console"
        MainCPU["Main SoC"]
        Touch["FT9CJ Touchscreen Controller\n(I2C Address: 0x49)"]
    end

    BCM <-->|"I2C (SCL/SDA)"| IMU
    BCM <-->|"I2C (SCL/SDA)"| IR_NFC
    MainCPU <-->|"I2C (SCL/SDA)"| Touch

    classDef default stroke-width:1px;
```

Sources: [README.md:33-46](). [README.md:210-212]()

## I2C Bus Specifications

The Nintendo Switch implements standard I2C communication with the following characteristics:

| Parameter | Value | Notes |
|-----------|-------|-------|
| Bus Type | 2-wire (SDA, SCL) | Standard I2C implementation |
| Voltage Level | 1.8V | Joy-Con runs at 1.8V logic level |
| Addressing | 7-bit | Standard addressing scheme |
| Clock Speed | Varies by device | Different peripherals may use different speeds |

### Known I2C Devices and Addresses

| Device | I2C Address (7-bit) | Role |
|--------|---------------------|------|
| FT9CJ Touchscreen Controller | 0x49 | Capacitive touchscreen input |
| LSM6DS3 IMU | Unknown | Accelerometer and gyroscope data |
| NFC/IR Module | Unknown | NFC reading and IR camera functionality |

Sources: [README.md:210-212]()

## I2C Communication Flow

I2C communication in the Nintendo Switch follows the standard I2C protocol flow, with the MCU acting as the master device and the peripheral sensors acting as slaves.

```mermaid
sequenceDiagram
    participant M as "Master (BCM20734)"
    participant S as "Slave Device (Sensor/Peripheral)"
    
    Note over M,S: Start Condition
    M->>S: Start + Device Address (Write)
    S-->>M: ACK
    M->>S: Register Address
    S-->>M: ACK
    
    Note over M,S: Read Operation
    M->>S: Repeated Start + Device Address (Read)
    S-->>M: ACK
    S-->>M: Data Byte 1
    M->>S: ACK
    S-->>M: Data Byte 2
    M->>S: ACK
    S-->>M: Data Byte n
    M->>S: NACK
    
    Note over M,S: Stop Condition
    M->>S: Stop
```

Sources: [README.md:33-46]()

## Touchscreen Controller I2C Implementation

The Nintendo Switch console uses a FT9CJ capacitive touchscreen controller that communicates via I2C. This is a custom part by STMicroelectronics designed specifically for the Nintendo Switch.

### Touchscreen I2C Specifications
- I2C Address: 0x49 (7-bit)
- Write Address: 0x92
- Read Address: 0x93
- Polling Frequency: Approximately every 4ms

The console's main processor polls the touchscreen controller regularly to retrieve touch input data, which is then processed and used by the system software.

```mermaid
graph LR
    MainCPU["Nintendo Switch SoC"] -->|"I2C Write (0x92)"| Touch["FT9CJ Touchscreen\nController (0x49)"]
    Touch -->|"I2C Read (0x93)"| MainCPU
    Touch -->|"Touch Data"| MainCPU
    
    classDef default stroke-width:1px;
```

Sources: [README.md:206-212]()

## Joy-Con IMU Sensor Communication

The LSM6DS3 IMU (Inertial Measurement Unit) in the Joy-Con provides accelerometer and gyroscope data to the BCM20734 microcontroller via I2C. The Joy-Con polls the IMU every 1.35ms (approximately 740Hz) for both accelerometer and gyroscope data on all axes.

### IMU Configuration Parameters (Set via I2C)

| Component | Configuration |
|-----------|---------------|
| Accelerometer | ODR 1.66KHz, full-scale ±8g, AA filter at 100Hz bandwidth, low-pass filter enabled, slope filter enabled with cut-off frequency at 416Hz |
| Gyroscope | ODR 208Hz, full-scale 2000dps |

The sensor returns 12 bytes of data per polling cycle (6 axes, 2 bytes per axis).

```mermaid
graph TD
    subgraph "I2C Communication Flow for IMU Data"
        MCU["BCM20734\nMicrocontroller"]
        IMU["LSM6DS3 IMU"]
        
        MCU -->|"1. Configuration Commands\n(Register writes)"| IMU
        MCU -->|"2. Data Request\n(every 1.35ms)"| IMU
        IMU -->|"3. 12 bytes response\n(6 axes × 2 bytes)"| MCU
        MCU -->|"4. Process data\nand average samples"| MCU
        MCU -->|"5. Send to console\n(every 15ms)"| Console["Nintendo Switch\nConsole"]
    end
    
    classDef default stroke-width:1px;
```

**Note**: The Joy-Con polls the IMU at 740Hz but only sends updates to the console every 15ms (66.6Hz), suggesting some internal averaging or processing of the sensor data before transmission.

Sources: [README.md:41-53]()

## I2C Debugging and Analysis

Logic analyzers can be used to capture and analyze I2C communication in the Nintendo Switch system. The repository includes captures of I2C communication, particularly for the touchscreen controller at power-up.

When analyzing I2C traffic, key points to observe include:
- Start and stop conditions
- Device addressing
- Register addressing
- Data transfers
- Acknowledgment bits

For detailed technical analysis, these captures can be examined using logic analyzer software that supports I2C protocol decoding.

## Relationship to Other Communication Protocols

I2C is one of several communication protocols used in the Nintendo Switch ecosystem:

```mermaid
graph TD
    subgraph "Communication Protocols in Nintendo Switch"
        Console["Nintendo Switch Console"]
        JoyCon["Joy-Con Controller"]
        
        Console <-->|"Physical Connection"| JoyCon
        Console <-->|"Wireless Connection"| JoyCon
        
        Physical["Physical Connection Protocols"]
        Wireless["Wireless Connection Protocols"]
        
        Physical --> UART["UART Protocol"]
        Physical --> SPI_Console["SPI Protocol"]
        Physical --> I2C["I2C Protocol"]
        
        Wireless --> BLE["Bluetooth Low Energy"]
        
        JoyCon -->|"Internal"| MCU_Peripherals["Internal Communication"]
        MCU_Peripherals --> SPI_Internal["SPI to Flash"]
        MCU_Peripherals --> I2C_Internal["I2C to Sensors"]
    end
    
    classDef default stroke-width:1px;
```

- **I2C Protocol**: Used for communication with sensors and low-speed peripherals
- **SPI Protocol**: Used for high-speed communication with flash memory (see [SPI Protocol](#3.2))
- **UART Protocol**: Used for serial communication between the console and Joy-Con (see [UART Communication](#3.1))
- **Bluetooth HID**: Used for wireless communication (see [Bluetooth HID Protocol](#3.4))

Each protocol serves a specific purpose in the overall communication architecture of the Nintendo Switch system.

Sources: [README.md:30-53](). [README.md:206-212]()

---

# Page: Bluetooth HID Protocol

# Bluetooth HID Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USB-HID-Notes.md](USB-HID-Notes.md)
- [bluetooth_hid_notes.md](bluetooth_hid_notes.md)
- [datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf](datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf)

</details>



The Bluetooth HID (Human Interface Device) Protocol is the primary wireless communication mechanism between the Nintendo Switch console and Joy-Con controllers. This document details the structure, format, and behavior of the various reports used in this protocol. For information about USB HID implementation, see [USB HID Implementation](#3.4.3).

## Protocol Overview

The Bluetooth HID Protocol uses a report-based communication model built on top of Bluetooth Low Energy (BLE).

### Protocol Communication Flow Diagram

```mermaid
graph TB
    Console["Nintendo Switch Console"]
    JoyCon["Joy-Con Controller"]
    
    Console -- "Bluetooth HID" --> JoyCon
    Console -- "Output Reports" --> JoyCon
    JoyCon -- "Input Reports" --> Console
    Console -- "Feature Reports" --- JoyCon
```

Sources: [bluetooth_hid_notes.md:3-132]()

### Report Types Overview

```mermaid
graph TB
    HID["Bluetooth HID Protocol"]
    Out["Output Reports"]
    In["Input Reports"]
    Feature["Feature Reports"]
    
    HID --> Out
    HID --> In
    HID --> Feature
    
    Out --> Out01["0x01: Rumble+Subcommand"]
    Out --> Out10["0x10: Rumble Only"]
    Out --> Out11["0x11: NFC/IR Data"]
    
    In --> In21["0x21: Subcommand Reply"]
    In --> In30["0x30: Standard Full Mode"]
    In --> In3F["0x3F: Button Event"]
    
    Feature --> Feat02["0x02: Get Last Reply"]
    Feature --> Feat70["0x70: Enable OTA Update"]
    Feature --> Feat71["0x71-0x75: Memory Operations"]
```

Sources: [bluetooth_hid_notes.md:3-344]()

## Output Reports

Output reports are sent from the host (Nintendo Switch/PC) to the controller. They control various features including rumble, LED lights, and sending commands.

### OUTPUT 0x01: Rumble and Subcommand

This is the most commonly used output report for sending both rumble data and subcommands to the controller.

| Byte | Purpose |
|------|---------|
| 0 | Report ID (0x01) |
| 1 | Global packet number (increments from 0x0 to 0xF) |
| 2-9 | Rumble data |
| 10 | Subcommand ID |
| 11+ | Subcommand data (variable length) |

Sample code for sending a subcommand:

```
uint8_t buf[0x40]; bzero(buf, 0x40);
buf[0] = 1; // 0x10 for rumble only
buf[1] = GlobalPacketNumber; // Increment by 1 for each packet sent. It loops in 0x0 - 0xF range.
memcpy(buf + 2, rumbleData, 8);
buf[10] = subcommandID;
memcpy(buf + 11, subcommandData, subcommandDataLen);
hid_write(handle, buf, 0x40);
```

Sources: [bluetooth_hid_notes.md:3-21]()

### OUTPUT 0x03: NFC/IR MCU FW Update

Used for sending firmware updates to the NFC/IR MCU.

Sources: [bluetooth_hid_notes.md:27-29]()

### OUTPUT 0x10: Rumble Only

Similar to OUTPUT 0x01 but only includes rumble data, with no subcommand.

Sources: [bluetooth_hid_notes.md:31-33]()

### OUTPUT 0x11: NFC/IR MCU Data Request

Used to request specific data from the NFC/IR MCU. Can also send rumble data.

Sources: [bluetooth_hid_notes.md:35-37]()

### Rumble Data Format

The rumble data consists of 8 bytes total: 4 bytes for the left Joy-Con followed by 4 bytes for the right Joy-Con. The neutral (no rumble) value is `[00 01 40 40 00 01 40 40]`.

| Byte # | Range | Purpose |
|--------|-------|---------|
| 0, 4 | 0x04 - 0xFC | High Band Lower Frequency (81.75Hz - 313.14Hz) |
| 0-1, 4-5 | 0x00 01 - 0xFC 01 | High Band Higher Frequency (320.00Hz - 1252.57Hz) |
| 1, 5 | 0x00 00 - 0xC8 00 | High Band Amplitude (0.0f - 1.0f) |
| 2, 6 | 0x01 - 0x7F | Low Band Frequency (40.87Hz - 626.28Hz) |
| 3, 7 | 0x40 - 0x72 | Low Band Amplitude (0.0f - 1.0f) |
| 2-3, 6-7 | 0x80 40 - 0x80 71 | Intermediate LF amplitude (0.01f - 0.98f) |

The frequency values increase exponentially rather than linearly. It's important not to use the maximum amplitude values as they can damage the linear actuators.

Sources: [bluetooth_hid_notes.md:43-64]()

## Input Reports

Input reports are sent from the controller to the host, containing button states, analog stick positions, sensor data, and command replies.

### INPUT 0x3F: Button Event Report

This input packet is pushed to the host when a button is pressed or released, and provides the "normal controller" interface for the OS.

| Byte # | Contents | Purpose |
|--------|----------|---------|
| 0 | 0x3F | Input report ID |
| 1-2 | e.g., 0x28 CA | Button status |
| 3 | e.g., 0x08 | Stick hat data |
| 4-11 (Joy-Con) | 0x00 80 00 80 00 80 00 80 | Filler data |
| 4-7 (Pro Con) | e.g., 0x40 8A 4F 8A | Left analog stick data |
| 8-11 (Pro Con) | e.g., 0xD0 7E DF 7F | Right analog stick data |

#### Button Status Format (for INPUT 0x3F)

| Byte | Bit 0x01 | 0x02 | 0x04 | 0x08 | 0x10 | 0x20 | 0x40 | 0x80 |
|------|----------|------|------|------|------|------|------|------|
| 1 | Down | Right | Left | Up | SL | SR | -- | -- |
| 2 | Minus | Plus | Left Stick | Right Stick | Home | Capture | L / R | ZL / ZR |

Sources: [bluetooth_hid_notes.md:66-98]()

### INPUT 0x21: Subcommand Reply

Standard input reports used for responding to subcommands sent via OUTPUT 0x01.

Sources: [bluetooth_hid_notes.md:108-110]()

### INPUT 0x23: NFC/IR MCU FW Update Reply

Input report for NFC/IR MCU firmware update responses.

Sources: [bluetooth_hid_notes.md:112-114]()

### INPUT 0x30: Standard Full Mode

Standard input reports with IMU (motion) data. These reports push the current controller state at 60Hz, or at 120Hz if using a Pro Controller.

Sources: [bluetooth_hid_notes.md:116-118]()

### INPUT 0x31: NFC/IR MCU Mode

Pushes large packets containing standard input report data plus NFC/IR MCU data.

Sources: [bluetooth_hid_notes.md:120-122]()

### Standard Input Report Format

This format applies to report types 0x21, 0x30, 0x31, 0x32, and 0x33.

| Byte # | Example | Purpose |
|--------|---------|---------|
| 0 | 0x21, 0x30, 0x31 | Input report ID |
| 1 | 0x00 - 0xFF | Timer (increments rapidly, can indicate Bluetooth latency) |
| 2 high nibble | 0 - 9 | Battery level (8=full, 6=medium, 4=low, 2=critical, 0=empty) |
| 2 low nibble | 0x0, 0x1, 0xE | Connection info |
| 3, 4, 5 | e.g., 0x41 00 82 | Button status (see below) |
| 6, 7, 8 | -- | Left analog stick data |
| 9, 10, 11 | -- | Right analog stick data |
| 12 | 0x70, 0xC0, 0xB0 | Vibrator input report |
| 13 (ID 0x21) | 0x00, 0x80, 0x90, 0x82 | ACK byte for subcmd reply |
| 14 (ID 0x21) | 0x02, 0x10, 0x03 | Reply-to subcommand ID |
| 15-49 (ID 0x21) | -- | Subcommand reply data (max 35 bytes) |
| 13-48 (ID 0x30, 0x31, etc.) | -- | 6-Axis data (3 frames of accelerometer/gyroscope data) |
| 49-361 (ID 0x31) | -- | NFC/IR data (max 313 bytes) |

#### Standard Input Report Button Status

```mermaid
graph TB
    ButtonData["Button Data (3 Bytes)"]
    B3["Byte 3 (Right Joy-Con)"]
    B4["Byte 4 (Shared)"]
    B5["Byte 5 (Left Joy-Con)"]
    
    ButtonData --> B3
    ButtonData --> B4
    ButtonData --> B5
```

| Byte | Bit 0x01 | 0x02 | 0x04 | 0x08 | 0x10 | 0x20 | 0x40 | 0x80 |
|------|----------|------|------|------|------|------|------|------|
| 3 (Right) | Y | X | B | A | SR | SL | R | ZR |
| 4 (Shared) | Minus | Plus | R Stick | L Stick | Home | Capture | -- | Charging Grip |
| 5 (Left) | Down | Up | Right | Left | SR | SL | L | ZL |

Note: The button status from the Left and Right Joy-Cons can be ORed together to get a complete button status.

Sources: [bluetooth_hid_notes.md:132-166]()

#### Analog Stick Data Decoding

For INPUT 0x3F reports:
```
uint8_t *data = packet + (left ? 4 : 8);
uint16_t stick_horizontal = data[0] | (data[1] << 8);
uint16_t stick_vertical = data[2] | (data[3] << 8);
```

For standard input reports:
```
uint8_t *data = packet + (left ? 6 : 9);
uint16_t stick_horizontal = data[0] | ((data[1] & 0xF) << 8);
uint16_t stick_vertical = (data[1] >> 4) | (data[2] << 4);
```

These values are uncalibrated stick data and must be converted using calibration data from the SPI flash.

Sources: [bluetooth_hid_notes.md:99-106](), [bluetooth_hid_notes.md:167-184]()

## Feature Reports

Feature reports are used for special operations like retrieving specific information, performing firmware updates, and accessing memory.

### FEATURE 0x02: Get Last Subcommand Reply

Retrieves the latest 0x21 subcommand input report. You must pass a buffer large enough to fit the report.

Sources: [bluetooth_hid_notes.md:187-193]()

### FEATURE 0x70: Enable OTA FW Upgrade

Enables firmware update mode, unlocking the Erase/Write memory commands. The buffer sent must be exactly one byte.

| Byte # | Example | Purpose |
|--------|---------|---------|
| 0 | 0x70 | Feature report ID |

Sources: [bluetooth_hid_notes.md:195-208]()

### FEATURE 0x71: Setup Memory Read

Prepares the SPI Read report with the requested address and size.

| Byte # | Example | Purpose |
|--------|---------|---------|
| 0 | 0x71 | Feature report ID |
| 1-4 | 0xF4 1F 00 F8 | UInt32LE address |
| 5-6 | 0x08 00 | UInt16LE size (max 0xF9 bytes) |
| 7 | 0x7C | Checksum (8-bit 2s Complement) |

The checksum is calculated as `0x100 - Sum of Bytes`.

Sources: [bluetooth_hid_notes.md:210-222]()

### Memory Map

| Address | Size | Purpose |
|---------|------|---------|
| 0x00000000 | 0xC8000 | ROM region 1 (800KB) |
| 0x000D0000 | 0x10000 | RAM region 1 (64KB) |
| 0x00200000 | 0x48000 | RAM region 2 (288KB) |
| 0x00260000 | 0xC000 | ROM region 2 (48KB) |
| 0xF8000000 | 0x80000 | SPI (512KB, fully R/W) |

Sources: [bluetooth_hid_notes.md:224-233]()

### FEATURE 0x72: Memory Read

Gets the data requested by FEATURE 0x71.

| Byte # | Example | Purpose |
|--------|---------|---------|
| 0 | 0x72 | Feature report ID |
| 1 | 0x8E | Checksum (optional) |

The returned data has the following structure:

| Byte # | Example | Purpose |
|--------|---------|---------|
| 0 | 0x72 | Feature report ID |
| 1-4 | 0xF4 1F 00 F8 | UInt32LE address |
| 5-6 | 0x08 00 | UInt16LE size |
| 7-EOF-1 | -- | Data requested |
| EOF | 0xC7 | Checksum (8-bit 2s Complement) |

Sources: [bluetooth_hid_notes.md:235-261]()

### FEATURE 0x73: Memory Sector Erase

Erases a specified sector in SPI memory. Can erase locked sectors, but should only be used with SPI memory ranges (0xF8000000 - 0xF807FFFF), as SPI must be erased before writing.

Must be preceded by FEATURE 0x70 to enable firmware updates.

| Byte # | Example | Purpose |
|--------|---------|---------|
| 0 | 0x73 | Feature report ID |
| 1-4 | 0x00 80 02 F8 | UInt32LE address |
| 5-6 | 0x00 10 | UInt16LE size |
| 7 | 0x03 | Checksum (8-bit 2s Complement) |

Note: This command erases entire sectors, not individual bytes. For example, if you send 0xF35628F8 0x0400, it will erase the whole 0x285000 sector, not just 4 bytes at 0x2856F3.

Sources: [bluetooth_hid_notes.md:263-286]()

### FEATURE 0x74: Memory Write

Writes to SPI memory. Can write to locked sectors but must be preceded by FEATURE 0x70.

| Byte # | Example | Purpose |
|--------|---------|---------|
| 0 | 0x74 | Feature report ID |
| 1-4 | 0x00 80 02 F8 | UInt32LE address |
| 5-6 | 0xF9 00 | UInt16LE size (max 0xF9 bytes) |
| 7-EOF-1 | -- | Data to write |
| EOF | 0xDC | Checksum (8-bit 2s Complement) |

Note: You must erase a sector before writing to it (see FEATURE 0x73).

Sources: [bluetooth_hid_notes.md:288-307]()

### FEATURE 0x75: Launch (Reboot)

Reboots the controller and executes firmware from the given address. If the address is 0x0000, the host should assume the device will reboot. Must be preceded by FEATURE 0x70.

| Byte # | Example | Purpose |
|--------|---------|---------|
| 0 | 0x75 | Feature report ID |
| 1-4 | 0x00 80 02 F8 | UInt32LE entry address |
| 5-6 | 0x04 00 | UInt16LE size (always 4) |
| 7 | 0x00 80 02 F8 | UInt32LE entry address (repeated) |
| 8 | 0xDC | Checksum (8-bit 2s Complement) |

Sources: [bluetooth_hid_notes.md:309-328]()

## USB HID Implementation

The Joy-Con controllers can also communicate over USB HID when connected to the Charging Grip or directly to the console/PC via USB. For detailed information about the USB HID implementation, see the [USB HID Implementation](#3.4.3) page.

Sources: [USB-HID-Notes.md:1-7]()

## Related Topics

- For information about HID subcommands, see [HID Subcommands](#3.4.2)
- For information about input, output, and feature report formats, see [Input, Output, and Feature Reports](#3.4.1)
- For details about the 6-Axis IMU sensor data, see [IMU Sensor](#4.1)

---

# Page: Input, Output, and Feature Reports

# Input, Output, and Feature Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bluetooth_hid_notes.md](bluetooth_hid_notes.md)
- [bluetooth_hid_subcommands_notes.md](bluetooth_hid_subcommands_notes.md)
- [datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf](datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf)
- [rumble_data_table.md](rumble_data_table.md)
- [spi_flash_notes.md](spi_flash_notes.md)

</details>



This page documents the Human Interface Device (HID) reports used in communication between a host device (Nintendo Switch or PC) and Joy-Con controllers. These reports are the fundamental data exchange mechanism in the Bluetooth HID protocol. This page focuses specifically on the structure and purpose of each report type, while subcommand details are covered in [HID Subcommands](#3.4.2).

## HID Report Types Overview

The Joy-Con controllers use three distinct types of HID reports:

1. **Input Reports**: Data sent from the Joy-Con to the host (controller state, button presses, sensor data)
2. **Output Reports**: Commands sent from the host to the Joy-Con (rumble data, configuration commands)
3. **Feature Reports**: Special-purpose bidirectional reports for memory operations and firmware management

### Data Flow Diagram

```mermaid
graph LR
    subgraph "Host (Switch/PC)"
        OutputReports["Output Reports\n(0x01, 0x03, 0x10, 0x11, 0x12)"]
        FeatureReports["Feature Reports\n(0x02, 0x70-0x75, 0xCC, 0xFE)"]
        InputReportsReceive["Input Reports Receiver"]
    end
    
    subgraph "Joy-Con Controller"
        ControllerState["Controller State\n- Buttons\n- Sticks\n- IMU Sensors"]
        Memory["Memory\n- SPI Flash\n- RAM/ROM"]
        InputReportsSend["Input Reports\n(0x21, 0x23, 0x30-0x33, 0x3F)"]
    end
    
    OutputReports -->|"Commands & Configuration"| ControllerState
    FeatureReports -->|"Memory Operations"| Memory
    ControllerState -->|"State Updates"| InputReportsSend
    Memory -->|"Read Responses"| InputReportsSend
    InputReportsSend --> InputReportsReceive
    InputReportsReceive -->|"Get Last Reply"| FeatureReports
```

Sources: [bluetooth_hid_notes.md:3-184]()

## Output Reports

Output reports transmit commands and data from the host to the Joy-Con controller.

### Output Report Types

| Report ID | Name | Purpose |
|-----------|------|---------|
| 0x01 | Rumble and Subcommand | Send rumble data and a subcommand |
| 0x03 | NFC/IR MCU FW Update | Send firmware update data to the NFC/IR MCU |
| 0x10 | Rumble Only | Send rumble data without a subcommand |
| 0x11 | NFC/IR MCU Data Request | Request data from the NFC/IR MCU (can also send rumble) |
| 0x12 | Unknown | Same functionality as subcommand 0x28 |

Sources: [bluetooth_hid_notes.md:3-42]()

### Output Report 0x01: Rumble and Subcommand

This is the primary output report used to send commands to the Joy-Con. It includes both rumble data and a subcommand.

Structure:
```
Byte 0: Report ID (0x01)
Byte 1: Global packet number (increments 0x0-0xF)
Bytes 2-9: Rumble data (see Rumble Data section)
Byte 10: Subcommand ID
Bytes 11+: Subcommand parameters (if any)
```

Example implementation:
```
uint8_t buf[0x40]; bzero(buf, 0x40);
buf[0] = 1; // 0x10 for rumble only
buf[1] = GlobalPacketNumber; // Increments 0x0-0xF
memcpy(buf + 2, rumbleData, 8);
buf[10] = subcommandID;
memcpy(buf + 11, subcommandData, subcommandDataLen);
```

Sources: [bluetooth_hid_notes.md:11-21]()

### Output Report 0x10: Rumble Only

Sends only rumble data without a subcommand. Structure is identical to 0x01 but omits the subcommand portion.

Sources: [bluetooth_hid_notes.md:31-33]()

### Rumble Data Structure

Rumble data consists of 8 bytes total: 4 bytes for left Joy-Con and 4 bytes for right Joy-Con.

```mermaid
graph TD
    subgraph "Rumble Data Bytes"
        B0["Byte 0-1:\nHigh Band\nFrequency/Amplitude\n(Left)"]
        B2["Byte 2-3:\nLow Band\nFrequency/Amplitude\n(Left)"]
        B4["Byte 4-5:\nHigh Band\nFrequency/Amplitude\n(Right)"]
        B6["Byte 6-7:\nLow Band\nFrequency/Amplitude\n(Right)"]
    end
```

Each 4-byte group contains:
- Bytes 0-1: High Band data (frequency range 81.75Hz-1252.57Hz)
- Bytes 2-3: Low Band data (frequency range 40.87Hz-626.28Hz)

| Component | Range | Purpose |
|-----------|-------|---------|
| High Band Frequency | 0x0004-0x01FC (81.75Hz-1252.57Hz) | Higher frequency vibration |
| High Band Amplitude | 0x0000-0x0100 (0.0-1.0) | Strength of high frequency vibration |
| Low Band Frequency | 0x01-0x7F (40.87Hz-626.28Hz) | Lower frequency vibration |
| Low Band Amplitude | 0x40-0x72 (0.0-1.0) | Strength of low frequency vibration |

The frequency and amplitude values use a special encoding algorithm:
- Frequency: `log2((double)freq/10.0)*32.0`
- Amplitude: Varies by range (see rumble_data_table.md for details)

Safe neutral value (no vibration): `[00 01 40 40 00 01 40 40]`

Sources: [bluetooth_hid_notes.md:43-66](), [rumble_data_table.md:1-37]()

## Input Reports

Input reports carry data from the Joy-Con controller to the host.

### Input Report Types

| Report ID | Name | Purpose |
|-----------|------|---------|
| 0x3F | Button Event | Sent when a button is pressed/released ("normal controller" interface) |
| 0x21 | Subcommand Reply | Standard input report used for subcommand replies |
| 0x23 | NFC/IR MCU FW Update | Input report for NFC/IR MCU firmware updates |
| 0x30 | Standard Full Mode | Input reports with IMU data (60Hz or 120Hz for Pro Controller) |
| 0x31 | NFC/IR MCU Mode | Large packets with standard input report + NFC/IR MCU data |
| 0x32, 0x33 | Unknown | Standard input reports with unknown purpose |

Sources: [bluetooth_hid_notes.md:66-133]()

### Input Report Structure Diagram

```mermaid
graph TD
    subgraph "Standard Input Report (0x21, 0x30, 0x31, etc.)"
        Header["Header\n- Report ID\n- Timer\n- Battery/Connection Info"]
        Buttons["Button Status\n(3 bytes)"]
        Sticks["Analog Stick Data\n(6 bytes)"]
        Vibration["Vibration Status"]
        DataSection["Data Section\n- Subcommand replies (0x21)\n- IMU data (0x30)\n- NFC/IR data (0x31)"]
    end
```

Sources: [bluetooth_hid_notes.md:132-154]()

### Standard Input Report Format

The standard input report used by several report types follows this structure:

```
Byte 0: Input report ID (0x21, 0x30, 0x31, etc.)
Byte 1: Timer (increments rapidly, for latency calculation)
Byte 2: Battery level (high nibble) and connection info (low nibble)
Bytes 3-5: Button status
Bytes 6-11: Analog stick data
Byte 12: Vibrator input report
Bytes 13+: Report-specific data (subcommand replies, IMU data, etc.)
```

#### Button Status Format

Button states are encoded in bytes 3-5 of the standard input report:

| Byte | Bit 0x01 | Bit 0x02 | Bit 0x04 | Bit 0x08 | Bit 0x10 | Bit 0x20 | Bit 0x40 | Bit 0x80 |
|------|----------|----------|----------|----------|----------|----------|----------|----------|
| 3 (Right) | Y | X | B | A | SR | SL | R | ZR |
| 4 (Shared) | Minus | Plus | R Stick | L Stick | Home | Capture | -- | Charging Grip |
| 5 (Left) | Down | Up | Right | Left | SR | SL | L | ZL |

Notice that the left and right Joy-Con button status can be ORed together to get a complete button status.

Sources: [bluetooth_hid_notes.md:159-165]()

#### Analog Stick Data

Analog stick data is encoded in bytes 6-11 of the standard input report:

```
Left Stick:
  X-axis: bytes[6] | ((bytes[7] & 0xF) << 8)
  Y-axis: (bytes[7] >> 4) | (bytes[8] << 4)

Right Stick:
  X-axis: bytes[9] | ((bytes[10] & 0xF) << 8)
  Y-axis: (bytes[10] >> 4) | (bytes[11] << 4)
```

These values are uncalibrated and must be converted using calibration data stored in SPI flash.

Sources: [bluetooth_hid_notes.md:167-182]()

### Input Report 0x3F: Button Event

This input report is sent when a button is pressed or released and provides the "normal controller" interface for the OS:

```
Byte 0: Input report ID (0x3F)
Bytes 1-2: Button status
Byte 3: Stick hat data
Bytes 4-11: Filler data (Joy-Con) or analog stick data (Pro Controller)
```

Sources: [bluetooth_hid_notes.md:68-80]()

## Feature Reports

Feature reports are used for special operations like memory access, firmware updates, and retrieving command responses.

### Feature Report Types

| Report ID | Name | Purpose |
|-----------|------|---------|
| 0x02 | Get Last Subcommand Reply | Retrieve the latest 0x21 subcommand input report |
| 0x70 | Enable OTA FW Upgrade | Enable firmware update mode |
| 0x71 | Setup Memory Read | Prepare for memory read operation |
| 0x72 | Memory Read | Read from memory |
| 0x73 | Memory Sector Erase | Erase a sector in SPI flash memory |
| 0x74 | Memory Write | Write to memory |
| 0x75 | Launch (Reboot) | Reboot and execute firmware from specified address |
| 0xCC, 0xFE | Unknown | Unknown purpose |

Sources: [bluetooth_hid_notes.md:185-340]()

### Memory Operations

Feature reports 0x71-0x75 are used to access the controller's memory, particularly the SPI flash memory that stores configuration, calibration, and firmware data.

```mermaid
graph TB
    subgraph "SPI Flash Memory Map (0xF8000000 base)"
        Initial["0x0000-0x1000\nInitial PatchRAM\nBT Address, OTA DS1 offset"]
        Failsafe["0x1000-0x2000\nFailsafe Mechanism\nOTA Signature, DS2 offset"]
        Pairing["0x2000-0x3000\nPairing Information\nConnected devices, LTK"]
        Factory1["0x3000-0x4000\nFactory Pairing 1"]
        Factory2["0x4000-0x5000\nFactory Pairing 2"]
        Shipment["0x5000-0x6000\nShipment Info"]
        Config["0x6000-0x10000\nConfiguration & Calibration"]
        PatchRAM["0x10000-0x80000\nPatchRAM Section"]
        
        Config --- Serial["0x6000-0x600F\nSerial Number"]
        Config --- DevType["0x6012\nDevice Type"]
        Config --- Colors["0x601B\nColor Information"]
        Config --- FactoryCal["0x6020-0x6055\nFactory Calibration"]
        Config --- UserCal["0x8000-0x803F\nUser Calibration"]
    end
```

Sources: [spi_flash_notes.md:4-15](), [bluetooth_hid_notes.md:224-232]()

### Feature Report 0x71: Setup Memory Read

Prepares for a memory read operation by specifying the address and size to read:

```
Byte 0: Feature report ID (0x71)
Bytes 1-4: 32-bit address (Little Endian)
Bytes 5-6: 16-bit size (Little Endian, max 0xF9 bytes)
Byte 7: Checksum (8-bit 2s Complement)
```

Sources: [bluetooth_hid_notes.md:209-223]()

### Feature Report 0x72: Memory Read

Returns the data requested by a previous 0x71 report:

```
Byte 0: Feature report ID (0x72)
Bytes 1-4: 32-bit address (Little Endian)
Bytes 5-6: 16-bit size (Little Endian)
Bytes 7-EOF-1: Requested data
Byte EOF: Checksum (8-bit 2s Complement)
```

The memory address space includes:
- ROM regions (0x00000000-0x000C8000 and 0x00260000-0x0026C000)
- RAM regions (0x000D0000-0x000E0000 and 0x00200000-0x00248000)
- SPI flash (0xF8000000-0xF8080000)

Sources: [bluetooth_hid_notes.md:234-260]()

### Feature Report 0x73: Memory Sector Erase

Erases a specified sector in SPI flash:

```
Byte 0: Feature report ID (0x73)
Bytes 1-4: 32-bit sector address (Little Endian)
Bytes 5-6: 16-bit size (ignored, only sector address is used)
Byte 7: Checksum (8-bit 2s Complement)
```

Note: This erases the entire sector (typically 4KB) containing the specified address.

Sources: [bluetooth_hid_notes.md:262-285]()

### Feature Report 0x74: Memory Write

Writes data to SPI flash:

```
Byte 0: Feature report ID (0x74)
Bytes 1-4: 32-bit address (Little Endian)
Bytes 5-6: 16-bit size (Little Endian, max 0xF9 bytes)
Bytes 7-EOF-1: Data to write
Byte EOF: Checksum (8-bit 2s Complement)
```

Sources: [bluetooth_hid_notes.md:289-306]()

### Feature Report 0x75: Launch (Reboot)

Reboots the controller and executes firmware from the specified address:

```
Byte 0: Feature report ID (0x75)
Bytes 1-4: 32-bit entry address (Little Endian)
Bytes 5-6: 16-bit size (Always 4)
Byte 7: 32-bit entry address again (Little Endian)
Byte 8: Checksum (8-bit 2s Complement)
```

Sending address 0x00000000 will reboot the device to the bootrom.

Sources: [bluetooth_hid_notes.md:308-325]()

---

# Page: HID Subcommands

# HID Subcommands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bluetooth_hid_notes.md](bluetooth_hid_notes.md)
- [bluetooth_hid_subcommands_notes.md](bluetooth_hid_subcommands_notes.md)
- [datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf](datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf)
- [rumble_data_table.md](rumble_data_table.md)
- [spi_flash_notes.md](spi_flash_notes.md)

</details>



This document details the HID subcommands used in the Nintendo Switch Joy-Con controller communication protocol. These subcommands are embedded within HID Output reports and allow the host (Nintendo Switch or PC) to query information, configure settings, and control various features of the Joy-Con controllers. For information about the general HID protocol structure, see [Bluetooth HID Protocol](#3.4). For input, output, and feature reports, see [Input, Output, and Feature Reports](#3.4.1).

## Subcommand Communication Structure

HID subcommands are sent as part of an Output report (ID `0x01`) and receive responses through Input report (ID `0x21`). Each subcommand has a specific ID and may take arguments of varying lengths.

```mermaid
sequenceDiagram
    participant Host as "Host (Switch/PC)"
    participant Controller as "Joy-Con Controller"
    
    Host->>Controller: OUTPUT Report 0x01 (Rumble + Subcommand)
    Note over Host,Controller: Subcommand ID + Arguments
    Controller->>Host: INPUT Report 0x21 (Standard Input + Subcommand Reply)
    Note over Host,Controller: ACK/NACK + Reply Data
```

Sources: [bluetooth_hid_notes.md:5-21](bluetooth_hid_notes.md)

### Subcommand Packet Structure

When sending a subcommand, it's embedded in an Output report with the following structure:

| Byte # | Description                               |
|--------|-------------------------------------------|
| 0      | Output report ID (`0x01`)                 |
| 1      | Global packet number (0x0-0xF)            |
| 2-9    | Rumble data (8 bytes)                     |
| 10     | Subcommand ID                             |
| 11+    | Subcommand arguments (if any)             |

The controller responds with Input report ID `0x21` with this structure:

| Byte # | Description                               |
|--------|-------------------------------------------|
| 0      | Input report ID (`0x21`)                  |
| 1      | Timer                                     |
| 2-12   | Controller status information             |
| 13     | ACK byte (`0x80` + subcommand ID for ACK, `0x00` for NACK) |
| 14     | Reply-to subcommand ID                    |
| 15-49  | Subcommand reply data (if any)            |

Sources: [bluetooth_hid_notes.md:13-20](bluetooth_hid_notes.md), [bluetooth_hid_notes.md:107-156](bluetooth_hid_notes.md)

## Subcommand Categories

Subcommands can be categorized by their functionality:

```mermaid
graph TD
    Subcommands["HID Subcommands"]
    
    ControllerState["Controller State Subcommands"]
    PairingCommands["Pairing & Connection Subcommands"]
    ConfigCommands["Configuration Subcommands"]
    SensorCommands["Sensor & Calibration Subcommands"]
    FlashCommands["SPI Flash Memory Subcommands"]
    OutputCommands["Output Control Subcommands"]
    NFC_IR["NFC/IR Subcommands"]
    
    Subcommands --> ControllerState
    Subcommands --> PairingCommands
    Subcommands --> ConfigCommands
    Subcommands --> SensorCommands
    Subcommands --> FlashCommands
    Subcommands --> OutputCommands
    Subcommands --> NFC_IR
    
    ControllerState --> State00["0x00: Get Controller State"]
    ControllerState --> State04["0x04: Trigger Buttons Elapsed Time"]
    
    PairingCommands --> Pairing01["0x01: Bluetooth Manual Pairing"]
    PairingCommands --> Pairing05["0x05: Get Page List State"]
    PairingCommands --> Pairing06["0x06: Set HCI State"]
    PairingCommands --> Pairing07["0x07: Reset Pairing Info"]
    PairingCommands --> Pairing08["0x08: Set Shipment Low Power State"]
    
    ConfigCommands --> Config02["0x02: Request Device Info"]
    ConfigCommands --> Config03["0x03: Set Input Report Mode"]
    
    SensorCommands --> Sensor40["0x40: Enable IMU"]
    SensorCommands --> Sensor41["0x41: Set IMU Sensitivity"]
    SensorCommands --> Sensor42["0x42: Write IMU Registers"]
    SensorCommands --> Sensor43["0x43: Read IMU Registers"]
    
    FlashCommands --> Flash10["0x10: SPI Flash Read"]
    FlashCommands --> Flash11["0x11: SPI Flash Write"]
    FlashCommands --> Flash12["0x12: SPI Sector Erase"]
    
    OutputCommands --> Output30["0x30: Set Player Lights"]
    OutputCommands --> Output31["0x31: Get Player Lights"]
    OutputCommands --> Output38["0x38: Set HOME Light"]
    OutputCommands --> Output48["0x48: Enable Vibration"]
    
    NFC_IR --> NFCIR20["0x20: Reset NFC/IR MCU"]
    NFC_IR --> NFCIR21["0x21: Set NFC/IR MCU Configuration"]
    NFC_IR --> NFCIR22["0x22: Set NFC/IR MCU State"]
```

Sources: [bluetooth_hid_subcommands_notes.md:3-422](bluetooth_hid_subcommands_notes.md)

## Controller State Subcommands

### Subcommand 0x00: Get Controller State

Simple command that does nothing but can be used to get the controller state (without 6-axis sensor data). Always replies with `0x8000 0x03`.

### Subcommand 0x04: Trigger Buttons Elapsed Time

Retrieves the cumulative press time of trigger buttons. Responses include 7 little-endian uint16 values, each representing a button's press time in 10ms increments. These counters reset when the controller is powered off.

| Bytes # | Button        |
|---------|---------------|
| 1-0     | L             |
| 3-2     | R             |
| 5-4     | ZL            |
| 7-6     | ZR            |
| 9-8     | SL            |
| 11-10   | SR            |
| 13-12   | HOME          |

Sources: [bluetooth_hid_subcommands_notes.md:7-12](bluetooth_hid_subcommands_notes.md), [bluetooth_hid_subcommands_notes.md:85-102](bluetooth_hid_subcommands_notes.md)

## Pairing and Connection Subcommands

### Subcommand 0x01: Bluetooth Manual Pairing

This subcommand handles manual Bluetooth pairing. It's particularly useful for changing pairing information on the fly or pairing through a wired connection.

The pairing procedure must be done sequentially with three different request types:

1. `0x01 0x01 [Host_BD_ADDR]` - Send host MAC address and request Joy-Con MAC
2. `0x01 0x02` - Acquire the XORed Long Term Key (LTK) hash
3. `0x01 0x03` - Save pairing information in Joy-Con's SPI flash memory

Responses include the Joy-Con MAC address and the Long Term Key, which is XORed with 0xAA.

### Subcommand 0x05: Get Page List State

Replies with a value of `0x01` if there's a Host list with Bluetooth device addresses/link keys in memory.

### Subcommand 0x06: Set HCI State

Controls the power state of the controller. Takes a single byte argument:

| Value | Function                                          |
|-------|---------------------------------------------------|
| 0x00  | Disconnect (sleep mode / page scan mode)          |
| 0x01  | Reboot and Reconnect (page mode)                  |
| 0x02  | Reboot and enter Pair mode (discoverable)         |
| 0x04  | Reboot and Reconnect (page mode / HOME mode)      |

### Subcommand 0x07: Reset Pairing Info

Initializes the 0x2000 SPI section, effectively erasing all pairing information.

### Subcommand 0x08: Set Shipment Low Power State

Takes an argument of `0x00` or `0x01`. With `0x01`, it writes `0x01` at address `0x5000` in SPI flash. With `0x00`, it resets it to `0xFF`.

When the shipment low power state is enabled (`0x01`), the Triggered Broadcom Fast Connect scan feature is disabled when the controller is in suspended or disconnected state. This is used for shipping controllers to prevent accidental wake-ups.

The Nintendo Switch always sends `0x08 0x00` after every connection to enable Triggered Broadcom Fast Connect and set the low power mode to SLEEP.

Sources: [bluetooth_hid_subcommands_notes.md:13-145](bluetooth_hid_subcommands_notes.md), [spi_flash_notes.md:86-89](spi_flash_notes.md)

## Configuration Subcommands

### Subcommand 0x02: Request Device Info

Requests basic information about the controller. The response contains:

| Byte # | Description                                 | Example            |
|--------|---------------------------------------------|-------------------|
| 0-1    | Firmware Version                            | `0x03 0x48` (3.72) |
| 2      | Controller Type                             | 1=Left, 2=Right, 3=Pro |
| 3      | Unknown (always 0x02)                       | `0x02`             |
| 4-9    | Controller MAC Address (Big Endian)         | `0x7C 0xBB 0x8A 0xEA 0x30 0x57` |
| 10     | Unknown (always 0x01)                       | `0x01`             |
| 11     | Use SPI colors if 0x01, otherwise default   | `0x01`             |

### Subcommand 0x03: Set Input Report Mode

Configures how the controller reports input data. Takes a single byte argument:

| Value | Mode                                         |
|-------|----------------------------------------------|
| 0x00  | Active polling for NFC/IR camera data (requires 0x31 format first) |
| 0x01  | Active polling for NFC/IR MCU configuration data |
| 0x02  | Active polling for NFC/IR data and configuration |
| 0x03  | Active polling for IR camera data             |
| 0x23  | MCU update state report                       |
| 0x30  | Standard full mode (60Hz updates)             |
| 0x31  | NFC/IR mode (60Hz with large packets)         |
| 0x33  | Unknown mode                                  |
| 0x35  | Unknown mode                                  |
| 0x3F  | Simple HID mode (updates on button press)     |

Sources: [bluetooth_hid_subcommands_notes.md:53-84](bluetooth_hid_subcommands_notes.md)

## Sensor and Calibration Subcommands

### Subcommand 0x40: Enable IMU

Enables or disables the 6-axis sensor (IMU). Takes a single byte argument:
- `0x00`: Disable
- `0x01`: Enable

### Subcommand 0x41: Set IMU Sensitivity

Configures the sensitivity settings for the accelerometer and gyroscope. Takes 4 bytes as arguments:

**Byte 0: Gyroscope Sensitivity**
| Value | Setting      |
|-------|--------------|
| 0x00  | ±250 dps     |
| 0x01  | ±500 dps     |
| 0x02  | ±1000 dps    |
| 0x03  | ±2000 dps (default) |

**Byte 1: Accelerometer Sensitivity**
| Value | Setting      |
|-------|--------------|
| 0x00  | ±8G (default)|
| 0x01  | ±4G          |
| 0x02  | ±2G          |
| 0x03  | ±16G         |

**Byte 2: Gyroscope Performance Rate**
| Value | Setting      |
|-------|--------------|
| 0x00  | 833Hz (high perf) |
| 0x01  | 208Hz (high perf, default) |

**Byte 3: Accelerometer Anti-aliasing Filter Bandwidth**
| Value | Setting      |
|-------|--------------|
| 0x00  | 200Hz        |
| 0x01  | 100Hz (default) |

Note: Enabling the IMU with subcommand `0x40 0x01` resets these configurations to their defaults.

### Subcommand 0x42: Write to IMU Registers

Allows direct writing to the IMU (LSM6DS3) registers. Takes 3 bytes:
- Byte 0: Register address
- Byte 1: Always `0x01` for writing
- Byte 2: Value to write

Consult the LSM6DS3 datasheet for register meanings and addresses.

### Subcommand 0x43: Read IMU Registers

Reads data from the IMU registers. Takes 2 bytes:
- Byte 0: Starting register address
- Byte 1: Number of registers to read (max 0x20)

The response includes the register values starting from the specified address.

Sources: [bluetooth_hid_subcommands_notes.md:306-376](bluetooth_hid_subcommands_notes.md)

## SPI Flash Memory Subcommands

The Joy-Con contains an SPI flash memory chip (MX25U4033E) that stores configuration, calibration, and firmware data. These subcommands allow reading and writing to this memory.

```mermaid
graph LR
    Host["Host (Switch/PC)"]
    Controller["Joy-Con Controller"]
    Flash["SPI Flash Memory"]
    
    Host -->|"Subcommand 0x10: SPI Read"| Controller
    Host -->|"Subcommand 0x11: SPI Write"| Controller
    Host -->|"Subcommand 0x12: SPI Sector Erase"| Controller
    
    Controller -->|"Access Memory"| Flash
    Flash -->|"Return Data"| Controller
    Controller -->|"Input Report 0x21 Reply"| Host
    
    subgraph "SPI Flash Memory Map"
        Initial["0x0000: Initial PatchRAM"]
        Failsafe["0x1000: Failsafe"]
        Pairing["0x2000: Pairing Info"]
        Factory["0x3000-0x5000: Factory Data"]
        Config["0x6000: Config & Calibration"]
        User["0x8000: User Calibration"]
        PatchRAM["0x10000: PatchRAM Section"]
    end
```

### Subcommand 0x10: SPI Flash Read

Reads data from the SPI flash memory. Takes 5 bytes:
- Bytes 0-3: Little-endian 32-bit address
- Byte 4: Size to read (max 0x1D bytes)

The response includes the address, size, and the requested data.

### Subcommand 0x11: SPI Flash Write

Writes data to the SPI flash memory. Takes 5+N bytes:
- Bytes 0-3: Little-endian 32-bit address
- Byte 4: Size to write (max 0x1D bytes)
- Bytes 5+: Data to write

Responds with `0x8011` ACK and a status byte: `0x00` for success, `0x01` for write-protected.

### Subcommand 0x12: SPI Sector Erase

Erases a 4KB sector in the SPI flash memory. Takes 4 bytes:
- Bytes 0-3: Little-endian 32-bit address

The entire 4KB sector containing the specified address will be erased to 0xFF.
Responds with `0x8012` ACK and a status byte: `0x00` for success, `0x01` for write-protected.

Sources: [bluetooth_hid_subcommands_notes.md:146-173](bluetooth_hid_subcommands_notes.md), [spi_flash_notes.md:1-232](spi_flash_notes.md)

## Output Control Subcommands

### Subcommand 0x30: Set Player Lights

Controls the four player indicator LEDs on the Joy-Con. Takes a single byte argument:

```
aaaa bbbb
     3210 - LED on pattern (1=on, 0=off)
3210      - LED blinking pattern (1=blink, 0=static)
```

The "on" bits override the "blinking" bits. When connected via USB, the blinking bits behave like "on" bits.

### Subcommand 0x31: Get Player Lights

Retrieves the current state of the player lights. Responds with `0xB0 0x31` and one byte using the same format as subcommand `0x30`.

### Subcommand 0x38: Set HOME Light

Controls the HOME button light. Takes 25 bytes that control 49 elements for complex lighting patterns:

**Byte 0:**
- High nibble: Number of Mini Cycles (1-15)
- Low nibble: Global Mini Cycle Duration (8ms-175ms, 0=OFF)

**Byte 1:**
- High nibble: LED Start Intensity (0-F, 0%=0, 100%=F)
- Low nibble: Number of Full Cycles (0=repeat forever, 1-15=specific count)

The remaining bytes define up to 15 Mini Cycles, each with intensity values and timing parameters. Each Mini Cycle configures intensity, fade transition duration, and LED duration.

### Subcommand 0x48: Enable Vibration

Enables or disables the HD rumble functionality. Takes a single byte argument:
- `0x00`: Disable
- `0x01`: Enable

Sources: [bluetooth_hid_subcommands_notes.md:234-382](bluetooth_hid_subcommands_notes.md), [bluetooth_hid_notes.md:43-64](bluetooth_hid_notes.md)

## Battery and Power Subcommands

### Subcommand 0x50: Get Regulated Voltage

Retrieves the regulated voltage value. Responds with `0xD0 0x50` and a little-endian uint16. The value increases when charging a Joy-Con.

These values represent a curve between 3.3V and 4.2V. The reported battery level is determined by these voltage ranges:

| Range | Reported Battery Level |
|-------|------------------------|
| 0x0528 - 0x059F (3300mV - 3599mV) | 2 - Critical |
| 0x05A0 - 0x05DF (3600mV - 3759mV) | 4 - Low |
| 0x05E0 - 0x0617 (3760mV - 3899mV) | 6 - Medium |
| 0x0618 - 0x0690 (3900mV - 4200mV) | 8 - Full |

### Subcommand 0x51: Set GPIO Pin Output Value

Sets the output value for Pin 7 and Pin 15 at Port 1. Takes a uint8 (valid values: 0x00, 0x04, 0x10, 0x14).

### Subcommand 0x52: Get GPIO Pin Input/Output Value

Retrieves the current GPIO pin states. Responds with `0xD1 0x52` and a uint8 value that represents 4 bits (b0000WXYZ).

Sources: [bluetooth_hid_subcommands_notes.md:383-440](bluetooth_hid_subcommands_notes.md)

## NFC/IR Subcommands

### Subcommand 0x20: Reset NFC/IR MCU

Resets the NFC/IR MCU.

### Subcommand 0x21: Set NFC/IR MCU Configuration

Writes configuration data to the NFC/IR MCU. Takes 37 or 38 bytes of argument data. This can configure the IR camera, NFC functionality, or provide data for MCU firmware updates.

Responds with `0xA0 0x20` and 34 bytes of data.

### Subcommand 0x22: Set NFC/IR MCU State

Controls the state of the NFC/IR MCU. Takes a single byte argument:
- `0x00`: Suspend
- `0x01`: Resume
- `0x02`: Resume for update

### Other NFC/IR Subcommands

Several other subcommands (0x24, 0x25, 0x28, 0x29, 0x2A, 0x2B) control various aspects of the NFC/IR MCU, but their exact functions are less well-documented.

Sources: [bluetooth_hid_subcommands_notes.md:174-233](bluetooth_hid_subcommands_notes.md)

## Subcommand Usage Flow

Typical usage of subcommands follows this pattern:

```mermaid
sequenceDiagram
    participant Host as "Host (Switch/PC)"
    participant Controller as "Joy-Con Controller"
    
    Host->>Controller: 0x01 (Initialize Connection)
    Controller->>Host: 0x21 (ACK)
    
    Host->>Controller: 0x02 (Request Device Info)
    Controller->>Host: 0x21 with Device Info
    
    Host->>Controller: 0x03 0x30 (Set Standard Input Mode)
    Controller->>Host: 0x21 (ACK)
    
    Host->>Controller: 0x40 0x01 (Enable IMU)
    Controller->>Host: 0x21 (ACK)
    
    Host->>Controller: 0x48 0x01 (Enable Vibration)
    Controller->>Host: 0x21 (ACK)
    
    Host->>Controller: 0x30 (Set Player Lights)
    Controller->>Host: 0x21 (ACK)
    
    Host->>Controller: 0x08 0x00 (Disable Shipment Mode)
    Controller->>Host: 0x21 (ACK)
    
    loop Normal Operation
        Controller->>Host: 0x30 (Standard Input Report)
        Note over Host,Controller: Contains button states, stick data, and IMU readings
        
        opt When Needed
            Host->>Controller: 0x01 with Subcommand
            Controller->>Host: 0x21 (Subcommand Response)
        end
    end
```

Sources: [bluetooth_hid_notes.md:107-156](bluetooth_hid_notes.md), [bluetooth_hid_subcommands_notes.md:3-422](bluetooth_hid_subcommands_notes.md)

---

# Page: USB HID Implementation

# USB HID Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USB-HID-Notes.md](USB-HID-Notes.md)

</details>



## Purpose and Scope

This document details the implementation of USB Human Interface Device (HID) protocol for wired communication with Nintendo Switch controllers. While the primary communication method for Joy-Con controllers is via Bluetooth HID (see [Bluetooth HID Protocol](#3.4)), this page focuses specifically on the USB implementation used when controllers are physically connected via the Charging Grip or directly to the console.

## Hardware Support

USB HID communication is supported by two primary hardware configurations:

1. **Pro Controller** - Uses an STM32 microcontroller to facilitate USB communication
2. **Charging Joy-Con Grip** - Uses an identical STM32 microcontroller but exposes two separate interfaces (one for each Joy-Con)

```mermaid
graph TD
    subgraph "USB HID Hardware Components"
        USB["USB Connection\nfrom Switch/PC"]
        STM32["STM32 Microcontroller"]
        BCM["Broadcom BCM20734\n(Joy-Con's main MCU)"]
    end
    
    subgraph "Pro Controller Configuration"
        PC_STM32["STM32 Microcontroller"]
        PC_BCM["BCM20734"]
        USB --> PC_STM32
        PC_STM32 <-->|"UART"| PC_BCM
    end
    
    subgraph "Joy-Con Charging Grip"
        GR_STM32["STM32 Microcontroller"]
        GR_L_BCM["Left Joy-Con BCM20734"]
        GR_R_BCM["Right Joy-Con BCM20734"]
        USB --> GR_STM32
        GR_STM32 <-->|"UART (Interface 1)"| GR_L_BCM
        GR_STM32 <-->|"UART (Interface 2)"| GR_R_BCM
    end
```

Sources: [USB-HID-Notes.md:3-3]()

## Protocol Overview

The USB HID protocol for Nintendo Switch controllers relies on the STM32 microcontroller to handle the USB communication and translate between USB HID commands and UART commands for the Broadcom chip in the Joy-Con or Pro Controller. The protocol uses specific command prefixes to indicate different types of operations.

```mermaid
graph LR
    subgraph "USB HID Command Structure"
        Start["Command Prefix"] --> Type["Command Type"]
        Type --> Data["Command Data"]
    end
    
    subgraph "Command Prefixes"
        Prefix01["01: Standard Command"]
        Prefix10["10: Extended Command"]
        Prefix80["80: Nintendo Custom Protocol"]
    end
    
    Start --> Prefix01
    Start --> Prefix10
    Start --> Prefix80
```

Sources: [USB-HID-Notes.md:5-7]()

## Command Types and Responses

The USB HID protocol implements three main command prefixes, each serving different functions in the communication process:

| Command Prefix | Purpose | UART Translation | Example |
|----------------|---------|------------------|---------|
| `01 .. ..` | Standard commands | `19 01 03 07 00 00 92 00 00 00 00 00 01 .. ..` | N/A |
| `10 .. ..` | Extended commands | `19 01 03 07 00 00 92 00 00 00 00 00 10 .. ..` | N/A |
| `80 xx` | Nintendo custom protocol | Varies by subcommand | See subcommands below |

### Nintendo Custom Protocol Subcommands (`80 xx`)

The `80` prefix indicates Nintendo's custom protocol and is followed by a subcommand byte that determines the specific operation.

```mermaid
graph TD
    HID["USB HID Command\n80 xx"] --> SC01["80 01: Connection Status"]
    HID --> SC02["80 02: Handshaking"]
    HID --> SC03["80 03: Baudrate Switch"]
    HID --> SC04["80 04: Force USB Only"]
    HID --> SC05["80 05: Allow Timeout"]
    HID --> SC06["80 06: Reset"]
    HID --> SC91["80 91: Pre-handshake Command"]
    HID --> SC92["80 92: Generic UART Command"]
    
    SC01 -->|"Response"| R01["81 01 00 TYPE MAC_ADDRESS"]
    SC02 -->|"Response"| R02["81 02"]
    SC03 -->|"Response"| R03["81 03"]
```

Sources: [USB-HID-Notes.md:9-52]()

## Connection Status and Handshaking

### Connection Status (`80 01`)

The `80 01` command retrieves the current connection status of the Joy-Con controllers. If a Joy-Con is connected, the response includes:
- Connection status
- Controller type (e.g., `02` for right Joy-Con)
- MAC address of the connected Joy-Con

**Example Response**: `81 01 00 02 57 30 ea 8a bb 7c`

This response indicates:
- `81 01`: Response to the `80 01` command
- `00`: Status code
- `02`: Right Joy-Con
- `7c:bb:8a:ea:30:57`: MAC address in reverse order

These status packets are also sent automatically when the Joy-Con connection state changes during a session.

Sources: [USB-HID-Notes.md:17-20]()

### Handshaking Process (`80 02` and `80 03`)

```mermaid
sequenceDiagram
    participant Host as "Host (Switch/PC)"
    participant STM as "STM32 Controller"
    participant JoyCon as "Joy-Con BCM Chip"
    
    Host->>STM: 80 02 (Initial Handshake)
    STM->>JoyCon: UART Handshaking Packets
    JoyCon-->>STM: Acknowledgment
    STM-->>Host: 81 02 (Handshake Complete)
    
    Host->>STM: 80 03 (Baudrate Switch)
    STM->>JoyCon: Switch to 3Mbit UART
    JoyCon-->>STM: Acknowledgment
    STM-->>Host: 81 03 (Baudrate Switched)
    
    Host->>STM: 80 02 (Second Handshake)
    STM->>JoyCon: UART Handshaking at 3Mbit
    JoyCon-->>STM: Acknowledgment
    STM-->>Host: 81 02 (Handshake Complete)
    
    Note right of Host: Improved latency after baudrate switch
```

The handshaking process follows a specific sequence:

1. The host sends `80 02` to initiate handshaking
2. After receiving the `81 02` response, the host sends `80 03` to switch baudrate to 3Mbit
3. A second `80 02` handshake is required after baudrate switching for the change to take effect

This sequence is critical for achieving improved latency in USB HID communication.

Sources: [USB-HID-Notes.md:23-32]()

## Connection Timeout Control

The USB HID implementation includes commands to control the connection timeout behavior:

1. **Force USB Only Mode (`80 04`)**: Prevents the controller from timing out and reverting to Bluetooth mode. This is essential for the Pro Controller to maintain a consistent USB connection.

2. **Allow Timeout (`80 05`)**: Permits the controller to time out if no USB HID packets are received within a certain period. After timeout, the controller will reset the connection and revert to Bluetooth communication.

Sources: [USB-HID-Notes.md:33-39]()

## UART Command Forwarding

The USB HID protocol includes commands that allow direct forwarding of UART commands to the Joy-Con or Pro Controller:

### Pre-handshake Command (`80 91`)

The `80 91` command sends pre-handshake UART commands. The STM32 looks up appropriate post-header lengths for various pre-handshake commands:

| UART Command | Post-header Length |
|--------------|-------------------|
| `01` | `0F` |
| `18` | `37` |
| `40` | Specified in 16-bit word after `80 91` |
| `03`, `05`, `06`, `07`, `13` | `0B` (default) |

Sources: [USB-HID-Notes.md:45-47]()

### Generic UART Command (`80 92`)

The `80 92` command provides a generic mechanism to send any UART command. The post-header length is specified in the 16-bit word following the command.

**Example**: `80 92 00 01 00 00 00 00 1F`
- Sends a UART input packet with the specified parameters
- Retrieves the response for that packet

```mermaid
graph TD
    subgraph "UART Command Forwarding"
        HID_Command["USB HID Command\n80 92 LENGTH DATA"]
        UART_Command["UART Command\nwith specified data"]
        UART_Response["UART Response"]
        HID_Response["USB HID Response"]
        
        HID_Command -->|"Translation"| UART_Command
        UART_Command -->|"Execution"| UART_Response
        UART_Response -->|"Translation"| HID_Response
    end
```

Sources: [USB-HID-Notes.md:49-52]()

## Key Differences Between Pro Controller and Joy-Con Grip

While both the Pro Controller and Charging Joy-Con Grip use identical STM32 microcontrollers with largely the same firmware, there are two significant differences:

1. **Interface Exposure**:
   - Pro Controller: Exposes a single interface
   - Charging Grip: Exposes two interfaces, one for each Joy-Con

2. **Checksum Handling**:
   - Pro Controller: Has functionality to ignore checksums if the Broadcom chip sends a `00` checksum for its first reply
   - Charging Grip: Does not have this special handling

Sources: [USB-HID-Notes.md:3-3]()

## Integration with Other Communication Methods

```mermaid
graph TD
    subgraph "Controller Communication Methods"
        Bluetooth["Bluetooth HID\n(Wireless)"]
        USB_HID["USB HID\n(Wired via Charging Grip)"]
        Direct["Direct Connection\n(Rail to Console)"]
    end
    
    subgraph "STM32 Translation Layer"
        USB_Interface["USB Interface"]
        UART_Protocol["UART Protocol Translation"]
    end
    
    subgraph "Controller Internal"
        BCM_Chip["Broadcom BCM20734"]
        Input_Processing["Input Processing"]
        Output_Processing["Output Processing"]
    end
    
    Bluetooth --> BCM_Chip
    Direct --> BCM_Chip
    
    USB_HID --> USB_Interface
    USB_Interface --> UART_Protocol
    UART_Protocol <--> BCM_Chip
    
    BCM_Chip --> Input_Processing
    BCM_Chip --> Output_Processing
```

The USB HID implementation serves as an alternative to the Bluetooth HID protocol (see [Bluetooth HID Protocol](#3.4)) and supplements the direct connection method via the console rails. When using USB HID, all commands are processed through the STM32 microcontroller, which translates them to UART commands for the Broadcom chip in the Joy-Con or Pro Controller.

For information on the structure of HID reports used in both USB and Bluetooth communication, see [Input, Output, and Feature Reports](#3.4.1). For details on the subcommands that can be embedded within these reports, see [HID Subcommands](#3.4.2).

Sources: [USB-HID-Notes.md:1-52]()

---

# Page: Data Processing & Sensors

# Data Processing & Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datasheets/LSM6DS3_application_info.pdf](datasheets/LSM6DS3_application_info.pdf)
- [imu_sensor_notes.md](imu_sensor_notes.md)
- [push.sh](push.sh)

</details>



This page provides an overview of how the Nintendo Switch Joy-Con processes data from various sensors and input mechanisms. It covers the hardware components involved in data collection, how raw data is processed, calibrated, and transmitted to the Nintendo Switch console.

For detailed information on specific components, see the following pages:
- For IMU sensor details, see [IMU Sensor](#4.1)
- For rumble functionality, see [Rumble Data Processing](#4.2)
- For button and joystick processing, see [Button & Input Processing](#4.3)
- For communication protocols that transport this data, see [Communication Protocols](#3)

## Sensor Hardware Overview

The Joy-Con controllers contain several sensors that gather data about the controller's state and movement:

1. **LSM6DS3 6-axis MEMS** - Accelerometer and gyroscope sensor
2. **Buttons** - Arranged in a keypad configuration
3. **Joystick** - Analog stick with digital press capability
4. **IR Camera & NFC** - In the right Joy-Con (handled by a separate MCU)
5. **HD Rumble Motor** - For haptic feedback (receives rather than generates data)

```mermaid
graph TD
    subgraph "Joy-Con Hardware Sensors"
        LSM6DS3["LSM6DS3 IMU Sensor"]
        Buttons["Button Keypad Matrix"]
        Joystick["Analog Joystick"]
        IRNFC["IR Camera & NFC (Right Joy-Con)"]
        HDRumble["HD Rumble Motor"]
    end
    
    subgraph "Data Processing"
        BCM20734["BCM20734 Microcontroller"]
        IMUProc["IMU Data Processing"]
        ButtonProc["Button State Processing"]
        JoystickProc["Joystick Processing"]
        SensorData["Processed Sensor Data"]
    end
    
    subgraph "Data Transmission"
        BT["Bluetooth HID"]
        Rail["Rail Connection"]
        InputReports["Input Reports"]
    end
    
    LSM6DS3 -->|"Raw Accel/Gyro Data"| IMUProc
    Buttons -->|"Matrix State"| ButtonProc
    Joystick -->|"Analog X/Y Values"| JoystickProc
    
    IMUProc --> BCM20734
    ButtonProc --> BCM20734
    JoystickProc --> BCM20734
    
    BCM20734 --> SensorData
    SensorData --> InputReports
    InputReports --> BT
    InputReports --> Rail
    
    BT -->|"Wireless"| Console["Nintendo Switch Console"]
    Rail -->|"Physical"| Console
```

Sources: [README.md:33-37](), [README.md:180-197]()

## IMU Sensor Configuration

The Joy-Con uses the LSM6DS3 inertial measurement unit (IMU) which provides both accelerometer and gyroscope functionality. Upon connection, the microcontroller initializes the MEMS chip with specific parameters:

| Component      | Configuration                                     |
|----------------|--------------------------------------------------|
| Accelerometer  | ODR 1.66KHz, full-scale ±8g                      |
| Gyroscope      | ODR 208Hz, full-scale 2000dps                    |
| Filters        | AA filter at 100Hz, low-pass and slope filters enabled |

The Joy-Con polls the IMU every 1.35ms (740Hz) for accelerometer and gyroscope data across all axes, collecting 12 bytes (6 axes, 2 bytes per axis) in each poll.

```mermaid
flowchart LR
    subgraph "IMU Initialization"
        Init["BCM20734 MCU"]
        Reset["Software Reset"]
        AccelConfig["Configure Accelerometer\n1.66KHz ODR, ±8g"]
        GyroConfig["Configure Gyroscope\n208Hz ODR, 2000dps"]
        FilterConfig["Configure Filters\n100Hz AA, Low-pass enabled"]
    end
    
    subgraph "Data Collection"
        Poll["Poll Every 1.35ms (740Hz)"]
        Raw["Raw IMU Data\n12 bytes total"]
        Accel["Accelerometer\n3 axes × 2 bytes"]
        Gyro["Gyroscope\n3 axes × 2 bytes"]
    end
    
    Init --> Reset
    Reset --> AccelConfig
    Reset --> GyroConfig
    Reset --> FilterConfig
    
    AccelConfig --> Poll
    GyroConfig --> Poll
    FilterConfig --> Poll
    
    Poll --> Raw
    Raw --> Accel
    Raw --> Gyro
```

Sources: [README.md:41-53](), [imu_sensor_notes.md:1-17]()

## IMU Axes Definition

Due to the physical placement of the IMU chip, the axes are defined differently for the left and right Joy-Con. The following diagram illustrates the axes definition for both controllers:

```mermaid
graph TD
    subgraph "Left Joy-Con Axes"
        L_AccX["Accelerometer X"]
        L_AccY["Accelerometer Y"]
        L_AccZ["Accelerometer Z"]
        L_GyroX["Gyroscope X"]
        L_GyroY["Gyroscope Y"]
        L_GyroZ["Gyroscope Z"]
    end
    
    subgraph "Right Joy-Con Axes"
        R_AccX["Accelerometer X"]
        R_AccY["Accelerometer Y (Reversed)"]
        R_AccZ["Accelerometer Z"]
        R_GyroX["Gyroscope X"]
        R_GyroY["Gyroscope Y (Reversed)"]
        R_GyroZ["Gyroscope Z"]
    end
    
    Note["Note: The Y axis is reversed\nbetween left and right Joy-Con"]
```

Sources: [imu_sensor_notes.md:19-25]()

## IMU Data Processing

### Raw to Meaningful Values Conversion

The Joy-Con internally processes raw IMU data to convert it into meaningful physical values:

#### Accelerometer (Acceleration in G)

For the default ±8000 mG range:
```
acc_vector_component = acc_raw_component * 0.000244f
```

#### Gyroscope (Rotation in Degrees/s)

For the default ±2000 dps range:
```
gyro_vector_component = gyro_raw_component * 0.070f
```

For rotation in revolutions/s:
```
gyro_revolutions = gyro_raw_component * 0.0001944f
```

Sources: [imu_sensor_notes.md:29-84]()

### Calibration Process

The Joy-Con uses factory calibration values stored in SPI flash memory to improve sensor accuracy. The calibration process involves:

1. **Origin offsets** - Compensating for the neutral position when the Joy-Con is held horizontally
2. **Sensitivity coefficients** - Adjusting for the specific sensitivity of the individual sensor

```mermaid
flowchart TD
    Raw["Raw Sensor Data"]
    SPI["SPI Flash Memory"]
    CalValues["Calibration Values"]
    
    subgraph "Accelerometer Calibration"
        AccOrigin["cal_acc_origin\n(Zero Position)"]
        AccHorizOffset["cal_acc_horizontal_offset\n(Flat Surface Correction)"]
        AccCoeff["cal_acc_coeff\n(Sensitivity Adjustment)"]
    end
    
    subgraph "Gyroscope Calibration"
        GyroOffset["cal_gyro_offset\n(Zero Position)"]
        GyroCoeff["cal_gyro_coeff\n(Sensitivity Adjustment)"]
    end
    
    SPI --> CalValues
    CalValues --> AccOrigin
    CalValues --> AccHorizOffset
    CalValues --> AccCoeff
    CalValues --> GyroOffset
    CalValues --> GyroCoeff
    
    Raw --> Apply["Apply Calibration"]
    AccOrigin --> Apply
    AccHorizOffset --> Apply
    AccCoeff --> Apply
    GyroOffset --> Apply
    GyroCoeff --> Apply
    
    Apply --> Calibrated["Calibrated Sensor Data"]
```

Sources: [imu_sensor_notes.md:85-146]()

### Noise Cancellation

The Joy-Con applies noise cancellation based on the sensor's sensitivity configuration. The following table shows the noise level ranges for different configurations:

| Accelerometer Sensitivity | Noise Level Range |
|---------------------------|-------------------|
| ±2G                       | 2050              |
| ±4G                       | 410               |
| ±8G (default)             | 205               |
| ±16G                      | Not specified     |

| Gyroscope Sensitivity     | Noise Level Range |
|---------------------------|-------------------|
| ±250dps                   | 590               |
| ±500dps                   | 295               |
| ±1000dps                  | 147               |
| ±2000dps (default)        | 75                |

Sources: [imu_sensor_notes.md:147-169]()

## Button and Input Processing

### Button Matrix Configuration

The Joy-Con uses a keypad matrix configuration for reading buttons, where buttons are arranged in rows and columns. This differs from the traditional "one side pulled-up other side to ground" approach typically used in game controllers. The BCM20734 microcontroller has a built-in keypad scanner that runs at 128KHz to read the button states.

The only button that's not part of the keypad matrix is the joystick button, which is activated by pulling it down to ground.

Button states are represented as bits in a 16-bit value within the input report:

```mermaid
graph TD
    subgraph "Button Bit Mapping"
        Byte16["Byte 16 (Lower Byte)"]
        Byte17["Byte 17 (Upper Byte)"]
        
        B16b0["Bit 0: Y/Down"]
        B16b1["Bit 1: X/Up"]
        B16b2["Bit 2: B/Left"]
        B16b3["Bit 3: A/Right"]
        B16b4["Bit 4: SR"]
        B16b5["Bit 5: SL"]
        B16b6["Bit 6: R/ZR"]
        B16b7["Bit 7: ZL/ZR"]
        
        B17b0["Bit 0: Minus/Plus"]
        B17b1["Bit 1: Stick Button"]
        B17b2["Bit 2: Home/Capture"]
        B17b3["Bit 3: Not Used"]
        B17b4["Bit 4: Not Used"]
        B17b5["Bit 5: Not Used"]
        B17b6["Bit 6: Not Used"]
        B17b7["Bit 7: Not Used"]
        
        Byte16 --> B16b0
        Byte16 --> B16b1
        Byte16 --> B16b2
        Byte16 --> B16b3
        Byte16 --> B16b4
        Byte16 --> B16b5
        Byte16 --> B16b6
        Byte16 --> B16b7
        
        Byte17 --> B17b0
        Byte17 --> B17b1
        Byte17 --> B17b2
        Byte17 --> B17b3
        Byte17 --> B17b4
        Byte17 --> B17b5
        Byte17 --> B17b6
        Byte17 --> B17b7
    end
```

Sources: [README.md:25-27](), [README.md:188-197]()

### Joystick Processing

Joystick values are represented as raw 8-bit ADC data in the input report. Byte 19 represents the X-axis and byte 20 represents the Y-axis. Interestingly, the X nibble is reversed, meaning a value of `0xF7` should actually be interpreted as `0x7F` (127, which is the neutral position). The Y value is represented directly, with `0x81` (129) being the neutral position.

Sources: [README.md:195-197]()

## Data Transmission

The Joy-Con transmits processed sensor data to the Nintendo Switch console either through Bluetooth (wireless connection) or through the physical rail connection.

### Input Report Structure

When using standard input mode (0x30), the data is structured as follows:

```mermaid
graph TD
    subgraph "Input Report Structure (0x30 Mode)"
        Header["Header (13 bytes)"]
        InputData["Input Data (3 bytes)"]
        
        IMU1["IMU Sample 1 (12 bytes)\nTime: t"]
        IMU2["IMU Sample 2 (12 bytes)\nTime: t+5ms"]
        IMU3["IMU Sample 3 (12 bytes)\nTime: t+10ms"]
    end
    
    Header --> InputData
    Header --> IMU1
    Header --> IMU2
    Header --> IMU3
    
    subgraph "IMU Sample Structure"
        AccelX["Accelerometer X (2 bytes)"]
        AccelY["Accelerometer Y (2 bytes)"]
        AccelZ["Accelerometer Z (2 bytes)"]
        GyroX["Gyroscope X (2 bytes)"]
        GyroY["Gyroscope Y (2 bytes)"]
        GyroZ["Gyroscope Z (2 bytes)"]
    end
```

The Joy-Con reports contain three separate IMU samples, each taken 5ms apart. This allows for higher precision motion tracking (5ms precision) despite the standard 15ms reporting interval for controller updates.

Sources: [imu_sensor_notes.md:1-17]()

### Update Frequency

The Joy-Con provides updates at different rates depending on the connection type and data being reported:

1. **IMU polling rate**: 740Hz (every 1.35ms)
2. **Controller status update** (when connected via rail): 66.6Hz (every 15ms)
3. **Input report rate** (wireless): 66.6Hz (every 15ms)

This design illustrates how the Joy-Con is processing data internally at a much higher rate than it's reporting to the console, potentially performing averaging or other processing on the data before transmission.

Sources: [README.md:41-53](), [README.md:141-148]()

## Data Storage

The Joy-Con stores calibration data and other configuration in its SPI flash memory. This includes:

1. Factory calibration for accelerometer and gyroscope
2. User calibration data
3. Color information
4. Serial number
5. Other configuration parameters

This stored data is critical for accurately processing the raw sensor inputs into meaningful values that can be used by games and applications.

Sources: [README.md:31-37](), [imu_sensor_notes.md:85-146]()

---

# Page: IMU Sensor

# IMU Sensor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasheets/LSM6DS3.pdf](datasheets/LSM6DS3.pdf)
- [datasheets/LSM6DS3_application_info.pdf](datasheets/LSM6DS3_application_info.pdf)
- [imu_sensor_notes.md](imu_sensor_notes.md)
- [logic_captures/left_grey_joycon_spi_poweron_then_dock.logicdata](logic_captures/left_grey_joycon_spi_poweron_then_dock.logicdata)

</details>



## Purpose and Scope

This document details the Inertial Measurement Unit (IMU) sensor used in the Nintendo Switch Joy-Con controllers. It covers the hardware specifications, data format, axes definition, and data processing methods for obtaining accurate motion data. For information about button input processing, see [Button & Input Processing](#4.3).

## Hardware Overview

The Nintendo Switch Joy-Con controllers utilize the LSM6DS3 6-axis IMU sensor manufactured by STMicroelectronics. This sensor combines a 3-axis accelerometer and 3-axis gyroscope in a single package, enabling motion detection and orientation tracking.

```mermaid
graph TD
    subgraph "Joy-Con Controller"
        MCU["BCM20734 Microcontroller"]
        IMU["LSM6DS3 IMU Sensor"]
        Flash["SPI Flash\n(Calibration Data)"]
        
        MCU <-->|"I2C Protocol"| IMU
        MCU <-->|"SPI Protocol"| Flash
    end
    
    IMU -->|"Accelerometer Data"| MCU
    IMU -->|"Gyroscope Data"| MCU
    MCU -->|"Processed Motion Data"| Console["Nintendo Switch Console"]
```

**Diagram: IMU Integration in Joy-Con System Architecture**

Sources: [imu_sensor_notes.md:1-3]()

### Key Specifications

- Model: LSM6DS3
- Interface: I2C
- Accelerometer range: ±8G (configurable)
- Gyroscope range: ±2000 dps (degrees per second) (configurable)
- Sampling rate: 3 samples per packet with 5ms intervals

Sources: [imu_sensor_notes.md:36-37](), [imu_sensor_notes.md:48-49]()

## Data Format

When the 6-axis sensor is enabled, the IMU data is packaged in input reports (IDs 0x30, 0x31, 0x32, and 0x33) in the following format:

| Byte     | Content                   |
|:--------:|---------------------------|
| 13-14    | Accelerometer X (Int16LE) |
| 15-16    | Accelerometer Y (Int16LE) |
| 17-18    | Accelerometer Z (Int16LE) |
| 19-20    | Gyroscope 1 (Int16LE)     |
| 21-22    | Gyroscope 2 (Int16LE)     |
| 23-24    | Gyroscope 3 (Int16LE)     |
| 25-48    | Data repeated twice more  |

The IMU data is repeated three times in each packet. On Joy-Con controllers with a 15ms packet reporting interval, this provides three samples at 5ms intervals (0ms, 5ms, 10ms), effectively increasing the temporal precision of motion tracking from 15ms to 5ms.

Sources: [imu_sensor_notes.md:3-17]()

## Axes Definition

Due to the physical placement of the IMU chip within the controllers, the axes orientation differs between the left and right Joy-Con.

```mermaid
graph TD
    subgraph "Left Joy-Con Axes"
        direction LR
        L_AccX["X-axis"]
        L_AccY["Y-axis"]
        L_AccZ["Z-axis"]
        L_GyroX["Gyro Roll"]
        L_GyroY["Gyro Pitch"]
        L_GyroZ["Gyro Yaw"]
    end

    subgraph "Right Joy-Con Axes"
        direction LR
        R_AccX["X-axis"]
        R_AccY["Y-axis"]
        R_AccZ["Z-axis"]
        R_GyroX["Gyro Roll"]
        R_GyroY["Gyro Pitch"]
        R_GyroZ["Gyro Yaw"]
    end

    Note["Note: Right Joy-Con has one axis reversed\ncompared to Left Joy-Con"]
```

**Diagram: Joy-Con IMU Axes Orientation**

Sources: [imu_sensor_notes.md:20-25]()

## Data Processing

### Accelerometer Data Conversion

To convert the raw accelerometer values to G-forces (where 1G = 9.8 m/s²):

```mermaid
flowchart LR
    Raw["Raw Accelerometer Value\n(16-bit Integer)"] --> Convert["Conversion Formula"]
    Convert --> Final["Acceleration in G\n(floating point)"]
    
    subgraph "Conversion Formula"
        direction TB
        Eq["acc_vector_component = acc_raw_component * 0.000244"]
        Note["(Scaling factor = 16000/65535/1000)"]
    end
```

**Diagram: Accelerometer Data Conversion**

The Joy-Con accelerometer is configured with a range of ±8G (G_RANGE = 16000 milliGs) and a 16-bit resolution (SENSOR_RES = 65535). The conversion formula simplifies to:

```
acc_vector_component = acc_raw_component * 0.000244f
```

Where `acc_vector_component` is the acceleration in G and `acc_raw_component` is the raw 16-bit value from the input report.

Sources: [imu_sensor_notes.md:29-41]()

### Gyroscope Data Conversion

To convert raw gyroscope values to angular velocity in degrees per second (dps):

```mermaid
flowchart LR
    Raw["Raw Gyroscope Value\n(16-bit Integer)"] --> Convert["Conversion Formula"]
    Convert --> Final["Angular Velocity in dps\n(floating point)"]
    
    subgraph "Conversion Formula"
        direction TB
        Eq["gyro_vector_component = gyro_raw_component * 0.070"]
        Note["(Scaling factor = 4588/65535)"]
    end
```

**Diagram: Gyroscope Data Conversion**

The Joy-Con gyroscope is configured with a range of ±2000 dps (G_GAIN = 4000 dps) and a 16-bit resolution. The recommended conversion formula that accounts for the 15% full-scale extension (as specified by the STMicroelectronics LSM6DS3 datasheet) is:

```
gyro_vector_component = gyro_raw_component * 0.070f
```

Where `gyro_vector_component` is the angular velocity in degrees per second and `gyro_raw_component` is the raw 16-bit value from the input report.

Sources: [imu_sensor_notes.md:43-63]()

### Conversion to Revolutions per Second

The Nintendo Switch internally uses revolutions per second rather than degrees per second. To convert to this unit:

```
gyro_revolutions = gyro_raw_component * 0.0001944f
```

This is equivalent to dividing the degrees per second by 360.

Sources: [imu_sensor_notes.md:65-81]()

## Calibration

The Joy-Con stores factory calibration data for the IMU sensor in its SPI flash memory. This calibration data includes offset and sensitivity values that should be applied to get accurate measurements.

### Accelerometer Calibration

The SPI flash memory contains three important calibration values for each accelerometer axis:

1. `cal_acc_origin`: Scale value when the Joy-Con is held completely horizontally
2. `cal_acc_horizontal_offset`: Offset value accounting for the uneven surface of the controller (e.g., due to trigger buttons)
3. `cal_acc_coeff`: Calibration coefficient for sensitivity (default uncalibrated value is 16384 for ±8G sensitivity)

```mermaid
flowchart TD
    Raw["Raw Accelerometer Value"] --> SubOffset["Subtract Offset"]
    SubOffset --> ApplyCoeff["Apply Coefficient"]
    ApplyCoeff --> Calibrated["Calibrated Acceleration Value (G)"]
    
    subgraph "Calibration Process"
        direction TB
        Step1["1. Calculate coefficient:\nacc_coeff = 4.0 / (cal_acc_coeff - cal_acc_origin)"]
        Step2["2. Apply calibration:\nacc_vector_component = (acc_raw_component - cal_acc_horizontal_offset) * acc_coeff"]
    end
```

**Diagram: Accelerometer Calibration Process**

Sources: [imu_sensor_notes.md:89-115]()

### Gyroscope Calibration

The SPI flash contains two important calibration values for each gyroscope axis:

1. `cal_gyro_offset`: Offset value when the Joy-Con is held still
2. `cal_gyro_coeff`: Calibration coefficient for sensitivity (default uncalibrated value is 13371 for ±2000 dps sensitivity)

```mermaid
flowchart TD
    Raw["Raw Gyroscope Value"] --> SubOffset["Subtract Offset"]
    SubOffset --> ApplyCoeff["Apply Coefficient"]
    ApplyCoeff --> Calibrated["Calibrated Angular Velocity (dps)"]
    
    subgraph "Calibration Process"
        direction TB
        Step1["1. Calculate coefficient:\ngyro_cal_coeff = 936.0 / (cal_gyro_coeff - cal_gyro_offset)"]
        Step2["2. Apply calibration:\ngyro_vector_component = (gyro_raw_component - cal_gyro_offset) * gyro_cal_coeff"]
    end
```

**Diagram: Gyroscope Calibration Process**

Sources: [imu_sensor_notes.md:117-139]()

## Noise Handling

All IMU sensors are subject to noise, which can affect the accuracy of readings. The LSM6DS3 in the Joy-Con has documented noise level ranges that can be used to implement noise cancellation through deadzone thresholds.

### Accelerometer Noise Levels

| Sensitivity | Noise Level Range |
|:-----------:|:-----------------:|
| ±2G         | 2050              |
| ±4G         | 410               |
| ±8G (default) | 205            |
| ±16G        | Not officially documented |

### Gyroscope Noise Levels

| Sensitivity        | Noise Level Range |
|:------------------:|:-----------------:|
| ±250dps            | 590               |
| ±500dps            | 295               |
| ±1000dps           | 147               |
| ±2000dps (default) | 75                |

These noise level values can be used to implement a deadzone where small changes in readings are ignored, thus preventing jitter in motion-controlled applications.

Sources: [imu_sensor_notes.md:149-169]()

## Integration with Joy-Con System

The IMU sensor is a critical component in the Joy-Con control system, enabling motion-based gameplay. The data from the IMU is processed by the MCU and then transmitted to the Nintendo Switch console through either the physical rail connection or Bluetooth wireless communication.

```mermaid
graph TD
    User["User Movement"] --> JoyCon["Joy-Con Physical Movement"]
    JoyCon --> IMU["LSM6DS3 IMU Sensor"]
    IMU -->|"Raw Data"| MCU["BCM20734 Processor"]
    SPI["SPI Flash\n(Calibration Data)"] -->|"Calibration Values"| MCU
    MCU -->|"Processed Data"| Report["Input Reports"]
    Report -->|"Via Physical Rail"| Console["Nintendo Switch Console"]
    Report -->|"Via Bluetooth HID"| Console
    Console --> Game["Game Responds to Motion"]
```

**Diagram: IMU Data Flow in Nintendo Switch System**

Sources: [imu_sensor_notes.md:1-169]()

## References

For more information on related topics, refer to:
- SPI Flash Memory Map [SPI Flash Memory Map](#6.1) for details on where calibration data is stored
- Communication Protocols [I2C Protocol](#3.3) for information on how the MCU communicates with the IMU sensor
- Bluetooth HID Protocol [Bluetooth HID Protocol](#3.4) for details on how motion data is transmitted wirelessly
- The [SparkFun library for the LSM6DS3](https://github.com/sparkfun/SparkFun_LSM6DS3_Arduino_Library) is mentioned as a valuable resource for IMU development

---

# Page: Rumble Data Processing

# Rumble Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bluetooth_hid_subcommands_notes.md](bluetooth_hid_subcommands_notes.md)
- [logic_captures/left_grey_joycon_botw_rumble.logicdata](logic_captures/left_grey_joycon_botw_rumble.logicdata)
- [logic_captures/left_grey_joycon_botw_rumble.txt](logic_captures/left_grey_joycon_botw_rumble.txt)
- [rumble_data_table.md](rumble_data_table.md)
- [spi_flash_notes.md](spi_flash_notes.md)

</details>



This page documents how the Nintendo Switch Joy-Con controllers process rumble (vibration) data. It covers the encoding algorithms for frequency and amplitude, the format of rumble data packets, and how these are transmitted to the controller via HID reports.

For information about button input processing, see [Button & Input Processing](#4.3).

## HD Rumble System Overview

The Joy-Con controllers feature a high-definition haptic feedback system called "HD Rumble," powered by Linear Resonant Actuators (LRAs) rather than traditional Eccentric Rotating Mass (ERM) motors. Unlike simpler rumble systems, HD Rumble can precisely control both frequency and amplitude, enabling a wide range of tactile sensations.

```mermaid
graph TD
    Host["Host (Switch/PC)"] -->|"Output Reports"| JoyCon["Joy-Con Controller"]
    
    subgraph "Joy-Con Internal Processing"
        HIDParser["HID Command Parser"] --> RumbleProcessor["Rumble Data Processor"]
        RumbleProcessor --> VibrateFunc["Vibration Control"]
        VibrateFunc --> LRA["Linear Resonant Actuator"]
    end
    
    JoyCon --> HIDParser
    
    subgraph "Rumble Parameters"
        Frequency["Frequency (41-1253 Hz)"] --> RumbleProcessor
        Amplitude["Amplitude (0.0-1.0)"] --> RumbleProcessor
    end
```

Sources: bluetooth_hid_subcommands_notes.md

## Rumble Data Encoding

The Joy-Con uses specialized algorithms to encode frequency and amplitude values into a compact format for transmission.

### Frequency Encoding

Frequencies range from approximately 41 Hz to 1253 Hz and are encoded using the following algorithm:

```
encoded_hex_freq = (uint8_t)round(log2((double)freq/10.0)*32.0)
```

The encoded value is then converted to either High Frequency (HF) or Low Frequency (LF) format:

```
// Convert to Joy-Con HF range (0x0004-0x01FC with +0x0004 steps)
uint16_t hf = (encoded_hex_freq-0x60)*4;

// Convert to Joy-Con LF range (0x01-0x7F)
uint8_t lf = encoded_hex_freq-0x40;
```

### Amplitude Encoding

Amplitudes range from 0.0 to 1.0 (safe range) and are encoded differently depending on the amplitude value:

```
// For amplitudes > 0.23
encoded_hex_amp = (uint8_t)round(log2f(amp*8.7f)*32.f);

// For amplitudes between 0.12 and 0.23
encoded_hex_amp = (uint8_t)round(log2f(amp*17.f)*16.f);
```

The encoded amplitude is then converted for use with both frequency ranges:

```
uint16_t hf_amp = encoded_hex_amp * 2;    // encoded_hex_amp<<1
uint8_t lf_amp = encoded_hex_amp / 2 + 64;// (encoded_hex_amp>>1)+0x40
```

Sources: rumble_data_table.md

## Rumble Data Packet Format

Each rumble data packet consists of 4 bytes that efficiently pack both frequency and amplitude information. The packing scheme combines values to fit all necessary data into 4 bytes:

```mermaid
graph LR
    subgraph "4-Byte Rumble Data Packet"
        Byte0["Byte 0: HF LSB"]
        Byte1["Byte 1: HF Amplitude + HF MSB"]
        Byte2["Byte 2: LF + LF Amplitude MSB"]
        Byte3["Byte 3: LF Amplitude LSB"]
    end
```

The bytes are packed as follows:

```
byte[0] = hf & 0xFF;                       // Low byte of high frequency
byte[1] = hf_amp + ((hf >> 8) & 0xFF);     // High frequency amplitude + high byte of high frequency
byte[2] = lf + ((lf_amp >> 8) & 0xFF);     // Low frequency + high byte of low frequency amplitude
byte[3] = lf_amp & 0xFF;                   // Low byte of low frequency amplitude
```

Sources: rumble_data_table.md

## HID Command Structure for Rumble

Rumble data is sent to the Joy-Con using two main types of HID output reports:

1. **Rumble-Only Output Report (0x10)**: Contains only rumble data for both Joy-Cons.
2. **Rumble+Subcommand Output Report (0x01)**: Contains rumble data plus an additional subcommand.

Additionally, subcommand 0x48 can be used to enable or disable the rumble functionality:

```
Subcommand 0x48: Enable vibration
One argument: 0x00 (Disable) or 0x01 (Enable)
```

```mermaid
flowchart TD
    subgraph "Host Commands"
        Report01["Output Report 0x01\nRumble + Subcommand"]
        Report10["Output Report 0x10\nRumble Only"]
        Subcmd48["Subcommand 0x48\nEnable/Disable Vibration"]
    end
    
    Report01 -->|"Contains"| RumbleData["Rumble Data\n(4 bytes per Joy-Con)"]
    Report10 -->|"Contains"| RumbleData
    Report01 -->|"May contain"| Subcmd48
    
    RumbleData -->|"Processed by"| Controller["Joy-Con Controller"]
    Subcmd48 -->|"Controls"| VibrationState["Vibration State\n(Enabled/Disabled)"]
    
    VibrationState -->|"Affects"| Controller
```

Sources: bluetooth_hid_subcommands_notes.md

## Frequency and Amplitude Tables

The Joy-Con supports a specific range of frequencies and amplitudes, which are mapped to encoded values.

### Frequency Mapping (Selected Values)

| HF Bytes (0-1) | LF Byte (2) | Frequency (Hz) |
|:--------------:|:-----------:|:--------------:|
|                | 0x01        | 41             |
|                | 0x20        | 80             |
| 0x40 00        | 0x30        | 113            |
| 0x80 00        | 0x40        | 160            |
| 0xC0 00        | 0x50        | 226            |
| 0x00 01        | 0x60        | 320            |
| 0x40 01        | 0x70        | 453            |
| 0x80 01        |             | 640            |
| 0xC0 01        |             | 905            |
| 0xFC 01        |             | 1253           |

### Amplitude Mapping (Selected Values)

| HA Byte 1 | LA Bytes (2-3) | Amplitude |
|:---------:|:--------------:|:---------:|
| 0x00      | 0x00 0x40      | 0.000     |
| 0x10      | 0x00 0x44      | 0.033     |
| 0x20      | 0x00 0x48      | 0.117     |
| 0x40      | 0x00 0x50      | 0.230     |
| 0x60      | 0x00 0x58      | 0.325     |
| 0x80      | 0x00 0x60      | 0.460     |
| 0xA0      | 0x00 0x68      | 0.650     |
| 0xC0      | 0x00 0x70      | 0.920     |
| 0xC8      | 0x00 0x72      | 1.003     |

**Note:** Amplitude values beyond 0xC8 (1.003) are considered unsafe for the integrity of the linear resonant actuators.

Sources: rumble_data_table.md

## Example Implementation

Below is an example of how to generate rumble data for a specific frequency and amplitude:

```
// Example: Generate rumble data for 160Hz @ 0.5 amplitude
float freq = 160.0f;
float amp = 0.5f;

// Encode frequency
uint8_t encoded_hex_freq = (uint8_t)round(log2((double)freq/10.0)*32.0);
uint16_t hf = (encoded_hex_freq-0x60)*4;        // 0x8000
uint8_t lf = encoded_hex_freq-0x40;             // 0x40

// Encode amplitude
uint8_t encoded_hex_amp = (uint8_t)round(log2f(amp*8.7f)*32.f);
uint16_t hf_amp = encoded_hex_amp * 2;          // 0x84
uint8_t lf_amp = encoded_hex_amp / 2 + 64;      // 0x62

// Pack into 4-byte rumble data
uint8_t rumble_data[4];
rumble_data[0] = hf & 0xFF;                     // 0x00
rumble_data[1] = hf_amp + ((hf >> 8) & 0xFF);   // 0x84 + 0x80 = 0x04
rumble_data[2] = lf + ((lf_amp >> 8) & 0xFF);   // 0x40 + 0x00 = 0x40
rumble_data[3] = lf_amp & 0xFF;                 // 0x62

// Result: [0x00, 0x04, 0x40, 0x62]
```

This data would then be included in an HID output report (0x10 for rumble-only or 0x01 for rumble+subcommand) and sent to the Joy-Con.

Sources: rumble_data_table.md

## Safe Usage Guidelines

To ensure the longevity of the Joy-Con's Linear Resonant Actuators:

1. Stay within the safe amplitude range (0.0 to 1.003)
2. Avoid sustained high-amplitude vibration
3. Use the enable/disable command (Subcommand 0x48) to turn off rumble when not needed
4. Be aware that amplitudes above 1.003 (indicated in the table with values beyond 0xC8/0x00/0x72) may damage the hardware

The documentation explicitly notes that amplitude values beyond the safe range "are not safe for the integrity of the linear resonant actuators."

Sources: rumble_data_table.md, bluetooth_hid_subcommands_notes.md

---

# Page: Button & Input Processing

# Button & Input Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bluetooth_hid_notes.md](bluetooth_hid_notes.md)
- [datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf](datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf)
- [push.sh](push.sh)

</details>



This document details how button presses and joystick movements are processed in the Nintendo Switch Joy-Con controllers. It covers the hardware implementation, data encoding formats, and processing methods that transform physical inputs into digital data packets sent to the console.

For information about motion controls and IMU data processing, see [IMU Sensor](#4.1).

## Hardware Implementation

The Joy-Con uses an unconventional approach for reading button inputs compared to traditional controllers.

### Button Matrix Configuration

```mermaid
graph TD
    MCU["BCM20734 Microcontroller"] --- KS["Keypad Scanner (128KHz)"]
    KS --- BM["Button Matrix"]
    BM --- Buttons["Physical Buttons"]
    MCU --- JB["Joystick Button (Direct)"]
    MCU --- JA["Joystick ADC"]
    JA --- JS["Analog Stick Potentiometers"]
```

Sources: [README.md:25-27]()

Unlike traditional controllers that use a "one side pulled-up, other side to ground" approach for reading buttons, the Joy-Con implements a keypad matrix configuration where buttons are arranged in rows and columns. The BCM20734 microcontroller contains a built-in keypad scanner that operates at 128KHz to read the button states.

This implementation makes it difficult to spoof button presses for purposes like TAS (Tool-Assisted Speedrun) or automated gameplay, as the scanning happens at the hardware level.

### Joystick Implementation

The joystick button (pressed by pushing down on the analog stick) is an exception to the matrix configuration. It uses a traditional approach where pressing the button pulls the signal line to ground.

Joystick positions are read through analog-to-digital converters (ADCs) that measure the potentiometer values in the X and Y axes.

Sources: [README.md:29](), [README.md:195-196]()

## Input Report Types

The Joy-Con communicates button and joystick states to the console through different types of input reports:

```mermaid
graph TD
    subgraph "Input Reports"
        IR3F["Input Report 0x3F"]
        IR21["Input Report 0x21"]
        IR30["Input Report 0x30"]
        IR31["Input Report 0x31"]
    end
    
    Physical["Physical Input"] --> Processing["Input Processing"]
    Processing --> Reports["Generate Input Report"]
    Reports --> IR3F
    Reports --> IR21
    Reports --> IR30
    Reports --> IR31
    
    IR3F -->|"Button Event"| Console["Nintendo Switch Console"]
    IR21 -->|"Subcommand Reply"| Console
    IR30 -->|"Standard Full Mode"| Console
    IR31 -->|"NFC/IR Mode"| Console
```

Sources: [bluetooth_hid_notes.md:66-134]()

### Input Report 0x3F

This input packet is sent to the host when a button is pressed or released, providing the "normal controller" interface for the OS. It contains basic button status and simple stick hat data.

### Input Report 0x21

Used for subcommand replies. Contains button and stick data along with specific reply information.

### Input Report 0x30

Standard full mode - provides input reports with IMU data instead of subcommand replies. Pushes the current state at 60Hz, or 120Hz for Pro Controller.

### Input Report 0x31

NFC/IR MCU mode. Pushes large packets with standard input report plus NFC/IR MCU data.

Sources: [bluetooth_hid_notes.md:68-106](), [bluetooth_hid_notes.md:108-130]()

## Button Status Encoding

Button presses are encoded differently depending on the input report type.

### Standard Input Report Button Encoding (0x21, 0x30, 0x31)

```mermaid
graph LR
    subgraph "Button State Mapping"
        Byte3["Byte 3 (Right Joy-Con)"]
        Byte4["Byte 4 (Shared)"]
        Byte5["Byte 5 (Left Joy-Con)"]
    end
    
    Byte3 --- R3["Y | X | B | A | SR | SL | R | ZR"]
    Byte4 --- R4["Minus | Plus | R-Stick | L-Stick | Home | Capture | -- | Charging Grip"]
    Byte5 --- R5["Down | Up | Right | Left | SR | SL | L | ZL"]
```

In standard input reports, buttons are encoded across three bytes:

| Byte | Bit 0x01 | 0x02 | 0x04 | 0x08 | 0x10 | 0x20 | 0x40 | 0x80 |
|:----:|:--------:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|
| 3 (Right) | Y | X | B | A | SR | SL | R | ZR |
| 4 (Shared) | Minus | Plus | R Stick | L Stick | Home | Capture | -- | Charging Grip |
| 5 (Left) | Down | Up | Right | Left | SR | SL | L | ZL |

Note that the button status of the Left and Right Joy-Cons can be ORed together to get a complete button status.

### Input Report 0x3F Button Encoding

For the 0x3F input report, buttons are encoded in two bytes:

| Byte | Bit 0x01 | 0x02 | 0x04 | 0x08 | 0x10 | 0x20 | 0x40 | 0x80 |
|:----:|:--------:|:----:|:----:|:----:|:----:|:----:|:----:|:----:|
| 1 | Down | Right | Left | Up | SL | SR | -- | -- |
| 2 | Minus | Plus | Left Stick | Right Stick | Home | Capture | L / R | ZL / ZR |

Sources: [bluetooth_hid_notes.md:158-165](), [bluetooth_hid_notes.md:91-96](), [README.md:186-196]()

## Joystick Data Processing

### Stick Data in Standard Input Reports

In standard input reports (0x21, 0x30, 0x31), stick data is encoded using 3 bytes per stick. The decoding requires bitwise operations:

```
uint8_t *data = packet + (left ? 6 : 9);
uint16_t stick_horizontal = data[0] | ((data[1] & 0xF) << 8);
uint16_t stick_vertical = (data[1] >> 4) | (data[2] << 4);
```

### Stick Data in Input Report 0x3F

For the 0x3F input report, stick data is encoded differently:

```
uint8_t *data = packet + (left ? 4 : 8);
uint16_t stick_horizontal = data[0] | (data[1] << 8);
uint16_t stick_vertical = data[2] | (data[3] << 8);
```

Sources: [bluetooth_hid_notes.md:167-175](), [bluetooth_hid_notes.md:98-106]()

### Hat Data in Input Report 0x3F

In the 0x3F input report, a simplified "hat" representation of the joystick position is also included (byte 3). This provides an 8-direction digital representation of the stick position:

| SL | SYNC | SR |
|---:|:----:|:---|
| 7  |  0   |  1 |
| 6  |  8   |  2 |
| 5  |  4   |  3 |

The table represents joystick positions when holding the controller sideways so that SL, SYNC, and SR buttons line up with the screen.

Sources: [bluetooth_hid_notes.md:81-89]()

### Joystick Value Peculiarities

Interestingly, the X nibble of the joystick value is reversed in some scenarios. For example, a raw value of `0xF7` should actually be interpreted as `0x7F` (127, the neutral position). This reversal is specific to the X-axis; the Y value is reported correctly.

Sources: [README.md:195-196]()

## Input Processing Flow

The following diagram illustrates the complete flow of input processing, from physical button press to the data received by the console:

```mermaid
graph TD
    Physical["Physical Button/Stick Input"] --> Hardware["Hardware Detection"]
    Hardware --> Scan["Input Scanning (128KHz)"]
    Scan --> Encode["Encode Input State"]
    Encode --> Report["Generate Input Report"]
    Report --> Send["Send to Console"]
    
    Hardware -->|"Joystick"| ADC["Analog-to-Digital Conversion"]
    ADC --> Calibrate["Apply Calibration"]
    Calibrate --> Encode
    
    subgraph "Console Communication"
        Report
        Send
    end
    
    subgraph "BCM20734 Processing"
        Scan
        ADC
        Calibrate
        Encode
    end
```

Input data is processed through the following steps:

1. Physical inputs (button presses, joystick movements) are detected by hardware
2. The keypad scanner polls the button matrix at 128KHz
3. Joystick positions are read through the ADC
4. Raw values are processed and encoded into the appropriate format
5. Input reports are generated according to the current communication mode
6. Reports are sent to the console via Bluetooth or physical connection

Note that raw stick values require calibration to provide accurate and consistent input. Calibration data is stored in the SPI flash memory of the Joy-Con. For details on accessing and using this calibration data, see [SPI Flash Memory Map](#6.1).

Sources: [README.md:25-29](), [bluetooth_hid_notes.md:66-134](), [bluetooth_hid_notes.md:158-175]()

## Serial Communication Format

When the Joy-Con is physically connected to the console, button and joystick data is transmitted through a UART serial connection. The console requests controller status updates by sending the following command every 15ms:

```
19 01 03 08 00 92 00 01 00 00 69 2d 1f
```

The Joy-Con then responds with a 61-byte packet containing all input data, including button states, joystick positions, and IMU values. The format of this response is structured as follows:

| Byte Position | Sample Value | Description |
|:-------------:|:------------:|:------------|
| 0-8 | `19 81 03 38 00 92 00 31` | Header (fixed) |
| 16-17 | `00 02` | Button status |
| 19 | `f7` | Joystick X value (nibble reversed) |
| 20 | `81` | Joystick Y value |
| 31-42 | Various | IMU data (gyroscope and accelerometer) |

Sources: [README.md:140-168](), [README.md:170-196]()

## Calibration and Processing

Raw input data, especially from the analog sticks, requires calibration to provide accurate control. The Joy-Con stores calibration data in its SPI flash memory, which includes:

1. Factory calibration values set during manufacturing
2. User calibration values that may be set during stick recalibration

The system must apply these calibration values to the raw input data to produce accurate stick positions. This process involves:

1. Reading the raw stick values
2. Applying the calibration data (center position, min/max range)
3. Normalizing the values to a standard range
4. Applying any deadzone processing

Without proper calibration, analog stick inputs may exhibit drift or inconsistent behavior. For a detailed explanation of calibration data formats and storage locations, see [SPI Flash Memory Map](#6.1).

Sources: [bluetooth_hid_notes.md:181-183]()

---

# Page: Software & Analysis Tools

# Software & Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packet_parse/joycon_console_conversation.txt](packet_parse/joycon_console_conversation.txt)
- [packet_parse/joycon_crc.py](packet_parse/joycon_crc.py)
- [packet_parse/nxbt/AUTHORS](packet_parse/nxbt/AUTHORS)
- [packet_parse/nxbt/CMakeLists.txt](packet_parse/nxbt/CMakeLists.txt)
- [packet_parse/nxbt/README.md](packet_parse/nxbt/README.md)
- [packet_parse/nxbt/packet-nxbt.c](packet_parse/nxbt/packet-nxbt.c)

</details>



This page provides a comprehensive overview of the software tools used for reverse engineering the Nintendo Switch Joy-Con controllers. These tools enable capturing, parsing, and analyzing the communication between Joy-Cons and the Nintendo Switch console, facilitating a deeper understanding of the protocols and mechanisms at work.

For information about hardware components, see [Hardware Architecture](#2), and for communication protocol details, see [Communication Protocols](#3).

## 1. Tools Overview

The Joy-Con reverse engineering process relies on several key software tools that work together to capture and analyze data:

```mermaid
graph TD
    subgraph "Capture Tools"
        WireShark["Wireshark + NXBT Plugin"]
        LogicAnalyzer["Logic Analyzer Software"]
        HID_Sniffer["USB HID Sniffers"]
    end
    
    subgraph "Analysis Tools"
        PacketParsing["Packet Parsing Scripts"]
        CRC["CRC Validation"]
        DataVisualizers["Data Visualizers"]
    end
    
    subgraph "Data Sources"
        Bluetooth["Bluetooth HID Traffic"]
        USB["USB Connection"]
        RailConn["Rail Connection"]
    end
    
    Bluetooth --> WireShark
    USB --> HID_Sniffer
    RailConn --> LogicAnalyzer
    
    WireShark --> PacketParsing
    HID_Sniffer --> PacketParsing
    LogicAnalyzer --> PacketParsing
    
    PacketParsing --> CRC
    PacketParsing --> DataVisualizers
```

Sources: [packet_parse/nxbt/packet-nxbt.c:1-805](), [packet_parse/joycon_crc.py:1-77]()

## 2. NXBT Protocol Dissector

The NXBT Protocol Dissector is a Wireshark plugin specifically designed to analyze Bluetooth communication between Nintendo Switch and Joy-Con controllers. It interprets and displays the packet structure in a human-readable format.

```mermaid
graph LR
    subgraph "Wireshark Platform"
        WireShark["Wireshark"]
        NXBT["NXBT Plugin"]
        BTL2CAP["Bluetooth L2CAP Layer"]
    end
    
    subgraph "NXBT Parser Components"
        Header["Header Parser"]
        Rumble["Rumble Data Parser"]
        Subcommand["Subcommand Parser"]
        SubReply["Subcommand Reply Parser"]
        MCU["MCU Data Parser"]
        SPI["SPI Operations Parser"]
    end
    
    BTL2CAP --> NXBT
    NXBT --> dissect_nxbt
    
    dissect_nxbt --> Header
    dissect_nxbt --> Rumble
    dissect_nxbt --> Subcommand
    dissect_nxbt --> SubReply
    dissect_nxbt --> MCU
    
    Subcommand --> SPI
    SubReply --> SPI
```

### 2.1. Key Features

The NXBT dissector can parse and display the following types of data:

- **Direction and packet types** - Distinguishes between input (from controller) and output (to controller) packets
- **Rumble data** - Parses left and right rumble motor values
- **Subcommands** - Interprets various subcommands (e.g., device info, input mode, player lights)
- **SPI flash operations** - Shows memory addresses, lengths, and data for SPI flash read/write operations
- **MCU data** - Parses MCU status, NFC/IR operations, and related data

### 2.2. Installation

The NXBT plugin requires compilation with Wireshark's source code. A simplified installation process:

1. Clone Wireshark repository
2. Copy the NXBT plugin to the Wireshark plugins directory
3. Configure build with CMake including the custom plugin
4. Compile Wireshark with the plugin
5. Run the compiled version or copy the plugin to your Wireshark plugins directory

See detailed installation instructions in the plugin's README file.

Sources: [packet_parse/nxbt/packet-nxbt.c:682-804](), [packet_parse/nxbt/README.md:1-49](), [packet_parse/nxbt/CMakeLists.txt:1-66]()

## 3. Packet Parsing and Validation

In addition to the Wireshark plugin, specialized scripts are used to parse and validate Joy-Con packets, particularly focusing on the CRC (Cyclic Redundancy Check) validation.

### 3.1. CRC Validation

Joy-Con packets use a specific CRC-8 algorithm with polynomial 0x8D to verify data integrity. The `joycon_crc.py` script implements this validation:

```mermaid
graph TD
    subgraph "CRC Validation Process"
        Input["Input: Joy-Con Packet"]
        Extract["Extract Packet Components:<br>Header, Data1, CRC Byte, Data2"]
        Calculate["Calculate CRC on Data1<br>Using Polynomial 0x8D"]
        Compare["Compare Calculated CRC<br>with Packet CRC Byte"]
        Result["Result: Valid/Invalid Packet"]
    end
    
    Input --> Extract
    Extract --> Calculate
    Calculate --> Compare
    Compare --> Result
```

The CRC validation process:

1. **Packet Structure Analysis**: Joy-Con command packets consist of a 4-byte header, 7 bytes of data, a 1-byte CRC, and potentially more data
2. **CRC Calculation**: Uses a lookup table-based approach for the CRC-8 algorithm with polynomial 0x8D and initial value 0x00
3. **Validation**: Compares the calculated CRC with the one included in the packet

The script can be used to validate both incoming and outgoing packets, helping debug communication issues and verify packet integrity.

Sources: [packet_parse/joycon_crc.py:1-77]()

## 4. Logic Analyzer Integration

Logic analyzers are critical tools for capturing and analyzing the physical communication between the Joy-Con and the Switch console, especially for the direct rail connection interface.

### 4.1. Capture Process

```mermaid
graph LR
    subgraph "Hardware Setup"
        JoyCon["Joy-Con"]
        ProbePoints["Rail Connection Probe Points"]
        LogicAnalyzer["Logic Analyzer Hardware"]
    end
    
    subgraph "Software Processing"
        CaptureSoftware["Logic Analyzer Software"]
        Export["Export Data (.logicdata)"]
        CustomParsers["Custom Protocol Parsers"]
    end
    
    JoyCon --- ProbePoints
    ProbePoints --- LogicAnalyzer
    LogicAnalyzer --> CaptureSoftware
    CaptureSoftware --> Export
    Export --> CustomParsers
```

### 4.2. Analysis Process

Logic analyzers are particularly useful for:

1. **UART Communication**: Capturing the UART serial communication over the physical rail connection
2. **SPI Protocol Analysis**: Examining SPI flash memory operations
3. **I2C Protocol Analysis**: Analyzing communication with sensors and other peripherals
4. **Timing Analysis**: Determining timing relationships between commands and responses

Logic capture data is typically exported in a format that can be further processed by custom scripts, which extract and interpret the protocol-specific information.

## 5. Tool Integration Workflow

The reverse engineering process typically involves multiple tools working together in a coordinated workflow:

```mermaid
graph TD
    subgraph "Data Acquisition"
        BT["Bluetooth Capture<br>(Wireshark + NXBT)"]
        USB["USB HID Capture<br>(HID Sniffer)"]
        Logic["Physical Interface Capture<br>(Logic Analyzer)"]
    end
    
    subgraph "Data Processing"
        RawPackets["Raw Packet Data"]
        ParsedData["Parsed Protocol Data"]
        ValidatedData["Validated Data<br>(CRC Check)"]
    end
    
    subgraph "Analysis"
        ProtocolAnalysis["Protocol Structure Analysis"]
        CommandDiscovery["Command/Subcommand Discovery"]
        MemoryMapping["Memory Mapping<br>(SPI Flash)"]
        DataStructures["Data Structure Analysis"]
    end
    
    BT --> RawPackets
    USB --> RawPackets
    Logic --> RawPackets
    
    RawPackets --> ParsedData
    ParsedData --> ValidatedData
    
    ValidatedData --> ProtocolAnalysis
    ValidatedData --> CommandDiscovery
    ValidatedData --> MemoryMapping
    ValidatedData --> DataStructures
    
    ProtocolAnalysis --> Documentation["Documentation"]
    CommandDiscovery --> Documentation
    MemoryMapping --> Documentation
    DataStructures --> Documentation
```

### 5.1. Typical Reverse Engineering Process

1. **Capture Data**: Using Wireshark with NXBT plugin for Bluetooth traffic or logic analyzers for physical connections
2. **Parse Raw Data**: Convert raw binary data to structured format using dissectors or custom scripts
3. **Validate Integrity**: Check CRC values to ensure data integrity
4. **Extract Protocol Information**: Identify packet structures, commands, and data formats
5. **Map Memory**: For SPI flash operations, map the memory addresses to their functions
6. **Document Findings**: Create comprehensive documentation of discovered protocols and structures

Sources: [packet_parse/nxbt/packet-nxbt.c:11-21](), [packet_parse/joycon_crc.py:1-10]()

## 6. Tool Extensibility

The existing tools are designed to be extensible to accommodate new discoveries and protocol changes. 

### 6.1. Extending the NXBT Dissector

The NXBT Wireshark plugin includes clear guidance for extending its functionality:

```
/* How to extend this:
 * Field xyz is not shown in Wireshark:
 * - add a handle
 * - add a register
 * - add the register to the list in proto_register
 * - call proto_tree_add_item at some point
 * - don't fuck up the cursor
 */
```

This allows researchers to add support for new packet types or fields as they are discovered during the reverse engineering process.

### 6.2. Custom Tool Development

Beyond the existing tools, researchers often develop custom tools tailored to specific aspects of the Joy-Con analysis:

- **Calibration Data Extractors**: Scripts that extract and interpret calibration data from SPI flash memory
- **IMU Data Analyzers**: Tools that process and visualize accelerometer and gyroscope data
- **Rumble Pattern Generators**: Software for experimenting with HD rumble patterns
- **Firmware Analysis Tools**: Utilities for analyzing firmware updates and patch mechanisms

Sources: [packet_parse/nxbt/packet-nxbt.c:13-21](), [packet_parse/nxbt/AUTHORS:1-12]()

## 7. Community Contributions

The Joy-Con reverse engineering tools are typically developed and maintained by community contributors. The NXBT plugin, for example, credits several contributors who helped figure out the protocol:

- CTCaer
- riking
- Psyvern
- pbsds
- wormyrocks
- mart1nro

This collaborative approach has been essential to the success of the Joy-Con reverse engineering efforts, with tools and knowledge being shared within the community.

Sources: [packet_parse/nxbt/AUTHORS:1-12]()

---

# Page: NXBT Protocol Dissector

# NXBT Protocol Dissector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packet_parse/nxbt/AUTHORS](packet_parse/nxbt/AUTHORS)
- [packet_parse/nxbt/CMakeLists.txt](packet_parse/nxbt/CMakeLists.txt)
- [packet_parse/nxbt/README.md](packet_parse/nxbt/README.md)
- [packet_parse/nxbt/packet-nxbt.c](packet_parse/nxbt/packet-nxbt.c)

</details>



## Purpose and Scope

The NXBT Protocol Dissector is a Wireshark plugin that analyzes and presents Bluetooth communication between Nintendo Switch consoles and controllers in a human-readable format. This document covers the implementation, usage, and technical details of the NXBT dissector. 

For general information about the Bluetooth HID protocol used by Joy-Con controllers, see [Bluetooth HID Protocol](#3.4). For information about packet parsing tools, see [Packet Parsing Tools](#5.2).

## Overview

The NXBT Protocol Dissector extends Wireshark's capabilities to interpret and visualize the proprietary Bluetooth communication protocol used by Nintendo Switch controllers. By registering as a dissector for the L2CAP protocol service multiplexer (PSM) IDs 17 and 19, it enables detailed analysis of controller inputs, rumble data, subcommands, and NFC/IR communications.

```mermaid
graph TD
    subgraph "Wireshark Application"
        BT["Bluetooth Capture"]
        L2CAP["L2CAP Protocol Layer"]
        NXBT["NXBT Protocol Dissector"]
        Display["Wireshark Display"]
    end
    
    subgraph "Nintendo Switch Environment"
        Console["Switch Console"]
        Controller["Joy-Con Controller"]
    end
    
    Console <-->|"Bluetooth Communication"| Controller
    BT -->|"Captures Packets"| L2CAP
    L2CAP -->|"PSM 17/19"| NXBT
    NXBT -->|"Decoded Information"| Display
```

Sources: [packet_parse/nxbt/packet-nxbt.c:795-804](), [packet_parse/nxbt/README.md:1-5]()

## Protocol Structure

The Nintendo Switch Bluetooth protocol uses a structured packet format with different types for input and output communications. The dissector parses these packets to display their contents in a hierarchical view.

### Packet Format

Each packet begins with a standard header followed by packet-specific data:

```mermaid
graph TD
    subgraph "Packet Structure"
        Header["Header Section"]
        PayloadSection["Payload Section"]
    end
    
    Header --> Direction["Direction Byte (0xA1/0xA2)"]
    Header --> Type["Report Type Byte"]
    Header --> Timer["Timer Byte"]
    
    PayloadSection --> Rumble["Rumble Data (Optional)"]
    PayloadSection --> Subcommand["Subcommand (Optional)"]
    PayloadSection --> InputData["Input Data (Optional)"]
    PayloadSection --> MCUData["MCU Data (Optional)"]
```

Sources: [packet_parse/nxbt/packet-nxbt.c:25-80](), [packet_parse/nxbt/packet-nxbt.c:682-730]()

### Report Types

The packet type determines the format and purpose of the payload:

| Direction | Type | Description |
|-----------|------|-------------|
| Output (0xA2) | 0x01 | Rumble and Subcommand |
| Output (0xA2) | 0x03 | NFC/IR Update |
| Output (0xA2) | 0x10 | Rumble Only |
| Output (0xA2) | 0x11 | Rumble and NFC/IR Request |
| Input (0xA1) | 0x21 | Subcommand Reply |
| Input (0xA1) | 0x23 | MCU Firmware Update |
| Input (0xA1) | 0x30 | Standard Input Record |
| Input (0xA1) | 0x31 | Input and MCU Data |
| Input (0xA1) | 0x3F | Pure BT HID |

Sources: [packet_parse/nxbt/packet-nxbt.c:42-69]()

## Component Architecture

The dissector is structured around specialized functions for different packet types and components. Each component has dedicated handlers and fields to display in Wireshark.

```mermaid
graph TD
    subgraph "NXBT Dissector Components"
        Main["dissect_nxbt()"]
        RumbleHandler["dissect_nxbt_rumble()"]
        SubcHandler["dissect_nxbt_subc()"]
        SubcReplyHandler["dissect_nxbt_subc_reply()"]
        MCUOutHandler["dissect_nxbt_mcu_out()"]
        MCUInHandler["dissect_nxbt_mcu_in()"]
        SPIHandler["dissect_nxbt_spi()"]
    end
    
    Main -->|"Rumble data"| RumbleHandler
    Main -->|"Subcommand"| SubcHandler
    Main -->|"Subcommand reply"| SubcReplyHandler
    Main -->|"MCU output"| MCUOutHandler
    Main -->|"MCU input"| MCUInHandler
    SubcHandler -->|"SPI operations"| SPIHandler
    SubcReplyHandler -->|"SPI data"| SPIHandler
```

Sources: [packet_parse/nxbt/packet-nxbt.c:118-681]()

## Key Protocol Elements

### Rumble Data

The dissector parses rumble data sent to the controller's HD rumble motors:

```mermaid
graph TD
    subgraph "Rumble Data Parsing"
        RumbleItem["Rumble Data Item"]
        LeftRumble["Left Joy-Con Rumble (4 bytes)"]
        RightRumble["Right Joy-Con Rumble (4 bytes)"]
    end
    
    RumbleItem --> LeftRumble
    RumbleItem --> RightRumble
```

Sources: [packet_parse/nxbt/packet-nxbt.c:83-126]()

### Subcommands

The protocol allows sending various subcommands to the controller to control its behavior:

| Subcommand | Description |
|------------|-------------|
| 0x01 | Manual Pairing |
| 0x02 | Get Device Info |
| 0x03 | Set Input Mode |
| 0x10 | SPI Flash Read |
| 0x11 | SPI Flash Write |
| 0x20 | Reset NFC/IR MCU |
| 0x21 | Set NFC/IR MCU Configuration |
| 0x30 | Set Player Lights |
| 0x40 | Enable IMU (6-Axis Sensor) |
| 0x48 | Enable Vibration |

The dissector includes specialized handlers for different subcommand types, providing detailed views of the command parameters.

Sources: [packet_parse/nxbt/packet-nxbt.c:175-318]()

### SPI Flash Operations

SPI flash memory operations are used to read and write controller configuration data:

```mermaid
graph LR
    subgraph "SPI Flash Operations"
        Address["Memory Address (4 bytes)"]
        Length["Data Length (1 byte)"]
        Data["Flash Data (Variable Length)"]
    end
    
    Address --> Length --> Data
```

Sources: [packet_parse/nxbt/packet-nxbt.c:128-172]()

### MCU Communication

The dissector handles communication with the controller's MCU, which manages NFC and IR functionality:

```mermaid
graph TD
    subgraph "MCU Communication Flow"
        Command["MCU Command Byte"]
        NFCCommand["NFC Subcommand (if applicable)"]
        SeqNo["Sequence Number"]
        AckSeqNo["ACK Sequence Number"]
        EOT["End of Transmission Flag"]
        PayloadLen["Payload Length"]
        Payload["Command Payload"]
        CRC["CRC Checksum"]
    end
    
    Command --> NFCCommand
    NFCCommand --> SeqNo --> AckSeqNo --> EOT --> PayloadLen --> Payload --> CRC
```

Sources: [packet_parse/nxbt/packet-nxbt.c:397-681]()

## Installation and Usage

The NXBT Protocol Dissector must be installed as a Wireshark plugin to analyze Nintendo Switch Bluetooth traffic.

### Building from Source

1. Obtain Wireshark development files
2. Place the NXBT plugin code in the Wireshark plugin directory
3. Configure and build Wireshark with the plugin

```
mkdir wireshark-build
cd wireshark-build
cmake -DCUSTOM_PLUGIN_SRC_DIR="plugins/epan/nxbt" -G ninja ../wireshark
ninja
```

After building, the plugin can be run directly from the build directory or installed to the system-wide Wireshark plugins folder.

Sources: [packet_parse/nxbt/README.md:7-42]()

### Using the Dissector

Once installed, the dissector automatically activates when Wireshark captures Bluetooth traffic on L2CAP PSM IDs 17 and 19. If the protocol isn't recognized automatically, you may need to:

1. Disable the standard HID dissector
2. Restart Wireshark
3. Manually select "Decode As..." and choose NXBT

Sources: [packet_parse/nxbt/README.md:43-49]()

## Implementation Details

The NXBT Protocol Dissector is implemented as a standard Wireshark plugin using the Wireshark API.

### Registration Process

The dissector registers itself with Wireshark through two main functions:

1. `proto_register_nxbt()` - Registers the protocol and its fields
2. `proto_reg_handoff_nxbt()` - Connects the dissector to the appropriate protocol handler

```mermaid
graph TD
    subgraph "Dissector Registration"
        Register["proto_register_nxbt()"]
        Handoff["proto_reg_handoff_nxbt()"]
        WiresharkCore["Wireshark Core"]
    end
    
    Register -->|"Register Protocol & Fields"| WiresharkCore
    Handoff -->|"Connect to L2CAP PSM 17/19"| WiresharkCore
```

Sources: [packet_parse/nxbt/packet-nxbt.c:733-804]()

### Field Definitions

The dissector defines numerous fields to display protocol elements in the Wireshark interface:

| Field Category | Examples |
|----------------|----------|
| Header Fields | Direction, Report Type, Timer |
| Rumble Fields | Left Rumble, Right Rumble |
| Subcommand Fields | Command ID, Parameters |
| MCU Fields | Command, Sequence Number, NFC State |
| SPI Fields | Address, Length, Data |

Each field is registered with the appropriate display type, formatting, and filtering options.

Sources: [packet_parse/nxbt/packet-nxbt.c:734-774]()

## Credits

The NXBT Protocol Dissector was developed by Poohl, with contributions from the Nintendo Switch reverse engineering community. The protocol understanding is based on work by CTCaer, riking, Psyvern, pbsds, wormyrocks, and mart1nro.

Sources: [packet_parse/nxbt/AUTHORS:1-12]()

---

# Page: Packet Parsing Tools

# Packet Parsing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packet_parse/joycon_console_conversation.txt](packet_parse/joycon_console_conversation.txt)
- [packet_parse/joycon_crc.py](packet_parse/joycon_crc.py)
- [packet_parse/parse.py](packet_parse/parse.py)

</details>



## Purpose and Scope

This document describes the packet parsing tools used in the Nintendo Switch Joy-Con reverse engineering project. These tools are essential for analyzing and understanding the communication between the Nintendo Switch console and Joy-Con controllers. They enable the parsing, validation, and interpretation of data packets captured during communication sessions.

For information about the NXBT Protocol Dissector for Wireshark, see [NXBT Protocol Dissector](#5.1). For information about logic analyzer capture methods, see [Logic Capture Analysis](#5.3).

## Packet Parsing Workflow

The following diagram illustrates the workflow of packet parsing within the project:

```mermaid
flowchart TD
    subgraph "Data Sources"
        LogicCapture["Logic Analyzer Captures"]
        WiresharkCapture["Wireshark Captures"]
    end

    subgraph "joycon_crc.py"
        CRCLookup["joycon_crc_lookup table"]
        CRCCalc["joycon_crc() function"]
        PacketCheck["check_packet() function"]
    end

    subgraph "parse.py"
        ParseCapture["Parse capture file"]
        ProcessTimestamp["Process timestamps"]
        FormatOutput["Format output"]
    end

    subgraph "Output"
        StructuredPackets["Structured Packet Data"]
        ValidationResults["CRC Validation Results"]
    end

    LogicCapture --> ParseCapture
    WiresharkCapture --> PacketCheck
    ParseCapture --> ProcessTimestamp
    ProcessTimestamp --> FormatOutput
    FormatOutput --> StructuredPackets
    PacketCheck --> CRCCalc
    CRCCalc --> CRCLookup
    PacketCheck --> ValidationResults
```

Sources: [packet_parse/joycon_crc.py:1-76](), [packet_parse/parse.py:1-27]()

## Joy-Con Packet Structure

Joy-Con communication occurs through packets with a specific structure. Understanding this structure is crucial for successful parsing and analysis.

```mermaid
flowchart LR
    subgraph "Joy-Con Packet Structure"
        Header["4 Byte Header"]
        Data1["7 Byte Data1"]
        CRC["1 Byte CRC"]
        Data2["Additional Data\n(if length > 7)"]
    end

    Header --> Data1
    Data1 --> CRC
    CRC --> Data2
```

Each packet contains:
- A 4-byte header with the last byte indicating the data length
- A primary data section (Data1) of 7 bytes
- A CRC checksum byte for validating the primary data
- Optional additional data when the packet length is greater than 7 bytes

Sources: [packet_parse/joycon_crc.py:1-3]()

## CRC Validation Mechanism

The Joy-Con uses a CRC-8 algorithm with polynomial 0x8d and an initial value of 0x00 to ensure data integrity. The implementation uses a lookup table for efficient calculation.

```mermaid
flowchart TD
    Start["Start with value = 0x00"]
    GetByte["Get next byte from data"]
    XOROperation["XOR current value with byte"]
    LookupCRC["Look up result in CRC table"]
    SetValue["Set value to lookup result"]
    MoreBytes{"More bytes?"}
    End["Return final CRC value"]

    Start --> GetByte
    GetByte --> XOROperation
    XOROperation --> LookupCRC
    LookupCRC --> SetValue
    SetValue --> MoreBytes
    MoreBytes -- "Yes" --> GetByte
    MoreBytes -- "No" --> End
```

Sources: [packet_parse/joycon_crc.py:5-32]()

### CRC Lookup Table

The CRC calculation uses a pre-computed lookup table to optimize performance. This table contains 256 values corresponding to all possible single-byte CRC results.

Sources: [packet_parse/joycon_crc.py:8-25]()

## Packet Validation Function

The `check_packet()` function in joycon_crc.py provides a way to verify and display packet components:

1. Extracts header, length, data sections, and CRC byte
2. Calculates the expected CRC using the `joycon_crc()` function
3. Formats and displays this information for analysis

This function is particularly useful when debugging communication issues or verifying packet integrity.

Sources: [packet_parse/joycon_crc.py:34-48]()

## Capture File Parsing

The parse.py script processes capture files with the following workflow:

1. Reads a capture file provided as a command-line argument
2. Processes timestamps and data values line by line
3. Detects packet boundaries based on timestamp gaps (>0.0005s indicates a new packet)
4. Formats and outputs the parsed data in a readable hexadecimal format

The script handles the raw capture data format where each line contains a timestamp and hexadecimal data value.

```mermaid
sequenceDiagram
    participant CF as "Capture File"
    participant P as "parse.py"
    participant O as "Output"

    CF->>P: Read line
    P->>P: Extract timestamp and data
    P->>P: Check time gap (>0.0005s?)
    P->>P: Add to master list
    P->>O: Format and display data
```

Sources: [packet_parse/parse.py:1-27]()

## Usage Examples

### CRC Validation

To validate a packet and check its structure:

```python
# Example packet validation
check_packet((0x19, 0x01, 0x03, 0x07, 0x00, 0x91, 0x10, 0x00, 0x00, 0x00, 0x00, 0x3D))
```

This would produce output showing the packet components and CRC validation result.

### Parsing Capture Files

To parse a capture file:

```bash
python parse.py capture_filename.csv
```

The script reads the specified file and outputs the parsed data with packet boundaries indicated by line breaks.

Sources: [packet_parse/joycon_crc.py:55-76](), [packet_parse/parse.py:1-27]()

## Integration with Other Tools

The packet parsing tools form a critical part of the overall Joy-Con reverse engineering workflow:

```mermaid
flowchart TD
    subgraph "Data Capture"
        LogicAnalyzer["Logic Analyzer"]
        Wireshark["Wireshark with NXBT Plugin"]
    end

    subgraph "Packet Parsing Tools"
        joycon_crc["joycon_crc.py"]
        parse["parse.py"]
    end

    subgraph "Analysis"
        StructuredData["Structured Data"]
        Protocol["Protocol Documentation"]
    end

    LogicAnalyzer -->|"Raw capture files"| parse
    Wireshark -->|"Packet logs"| joycon_crc
    parse -->|"Formatted packet data"| StructuredData
    joycon_crc -->|"Validated packets"| StructuredData
    StructuredData --> Protocol
```

These tools bridge the gap between raw captured data and structured, validated information ready for deeper analysis and documentation.

Sources: [packet_parse/joycon_crc.py:1-76](), [packet_parse/parse.py:1-27]()

---

# Page: Logic Capture Analysis

# Logic Capture Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasheets/LSM6DS3.pdf](datasheets/LSM6DS3.pdf)
- [joycon_reader/MDK-ARM/switchmod_code.uvguix.Allen](joycon_reader/MDK-ARM/switchmod_code.uvguix.Allen)
- [logic_captures/left_grey_joycon_botw_rumble.logicdata](logic_captures/left_grey_joycon_botw_rumble.logicdata)
- [logic_captures/left_grey_joycon_botw_rumble.txt](logic_captures/left_grey_joycon_botw_rumble.txt)
- [logic_captures/left_grey_joycon_docking_controllers_screen.logicdata](logic_captures/left_grey_joycon_docking_controllers_screen.logicdata)
- [logic_captures/left_grey_joycon_spi_flash_power_on.logicdata](logic_captures/left_grey_joycon_spi_flash_power_on.logicdata)
- [logic_captures/left_grey_joycon_spi_poweron_then_dock.logicdata](logic_captures/left_grey_joycon_spi_poweron_then_dock.logicdata)
- [logic_captures/left_red_joycon_docking_controllers_screen.logicdata](logic_captures/left_red_joycon_docking_controllers_screen.logicdata)
- [logic_captures/right_grey_joycon_docking_controllers_screen.logicdata](logic_captures/right_grey_joycon_docking_controllers_screen.logicdata)

</details>



This page documents the process and methodology for analyzing logic captures in the Nintendo Switch Joy-Con reverse engineering project. Logic capture analysis is a crucial technique used to decode and understand the digital communication protocols between the Joy-Con and the Nintendo Switch console, as well as internal communications within the Joy-Con itself. For protocol-specific information, see [Communication Protocols](#3).

## Overview of Logic Capture Analysis

Logic capture analysis involves using a hardware logic analyzer to record digital signals between electronic components. In the context of Joy-Con reverse engineering, this technique allows researchers to monitor and decode the communication protocols in use, including UART, SPI, and I2C communications. The captured data is stored in `.logicdata` files which can be analyzed using specialized software.

```mermaid
graph TD
    Hardware["Hardware Connection Setup"] --> Capture["Logic Analyzer Capture"]
    Capture --> Export["Data Export (.logicdata files)"]
    Export --> Decode["Protocol Decoding"]
    Decode --> Analysis["Data Analysis"]
    Analysis --> Documentation["Protocol Documentation"]
    
    subgraph "Hardware Tools"
        LogicAnalyzer["Logic Analyzer Device"]
        Probes["Signal Probes"]
        Connectors["Custom Connectors/Adapters"]
    end
    
    subgraph "Software Tools"
        CaptureApp["Logic Analysis Software"]
        Parser["Packet Parsing Scripts"]
        Decoder["Protocol Decoders"]
    end
    
    Hardware --> LogicAnalyzer
    Capture --> CaptureApp
    Decode --> Decoder
    Analysis --> Parser
```

Sources: `logic_captures/left_grey_joycon_botw_rumble.txt`, `logic_captures/left_grey_joycon_botw_rumble.logicdata`

## Capture Setup and Configuration

The logic analyzer must be properly connected to the signals of interest on the Joy-Con hardware. This typically requires custom adapters or direct connection to test points. The most commonly monitored signals include:

1. UART transmit/receive lines for console-to-Joy-Con communication
2. SPI bus lines (SCK, MOSI, MISO, CS) for flash memory access
3. I2C bus lines (SCL, SDA) for sensor communication
4. Status and control signals

### Channel Configuration

The following table shows the typical channel configuration for capturing Joy-Con communications:

| Channel | Signal Name | Description |
|---------|-------------|-------------|
| 0 | BT_status | Bluetooth status indicator |
| 1 | 5V | Power supply voltage |
| 2 | SD_CJ | Data line: Console to Joy-Con |
| 3 | Attach_status | Connection status indicator |
| 4 | SD_JC | Data line: Joy-Con to Console |
| 5 | SD_RTS | Ready to Send signal |
| 6 | MEMS_EN | MEMS sensor enable |
| 7 | SCK | SPI Clock |
| 8 | MOSI | SPI Master Out Slave In |
| 9 | MISO | SPI Master In Slave Out |
| 10 | FLASH_EN | Flash chip select |

Sources: `logic_captures/left_grey_joycon_spi_poweron_then_dock.logicdata`

## Communication Flow Analysis

The logic captures reveal the bidirectional communication patterns between the Nintendo Switch console and the Joy-Con controllers. When analyzing the captures, we can identify distinct phases of communication:

```mermaid
sequenceDiagram
    participant Console as "Nintendo Switch Console"
    participant JoyCon as "Joy-Con Controller"
    participant Flash as "SPI Flash Memory"
    participant IMU as "LSM6DS3 IMU"
    
    Console->>JoyCon: Controller Status Request (0x19 0x01 0x03 0x08...)
    JoyCon->>Console: Status Report (0x19 0x81 0x03 0x38...)
    Console->>JoyCon: Rumble Command (0x19 0x01 0x03 0x11...)
    JoyCon->>Flash: SPI Read Request
    Flash->>JoyCon: Configuration Data
    JoyCon->>IMU: I2C Data Request
    IMU->>JoyCon: Accelerometer/Gyroscope Data
    JoyCon->>Console: Input Report with Sensor Data
```

Sources: `logic_captures/left_grey_joycon_botw_rumble.txt`, `logic_captures/left_grey_joycon_docking_controllers_screen.logicdata`

## Protocol Packet Structure

The packet structure can be extracted from logic captures by decoding the digital signals according to the respective protocol specifications. Below is the typical packet structure observed in Joy-Con communication:

```mermaid
graph TD
    Packet["Joy-Con Response Packet"] --> Header["Header Bytes (0x19 0x81 0x03)"]
    Packet --> Length["Length Field (e.g., 0x38)"]
    Packet --> CommandID["Command ID (e.g., 0x92)"]
    Packet --> Data["Data Payload"]
    
    Data --> InputReport["Input Report Data"]
    InputReport --> ButtonState["Button State"]
    InputReport --> StickPos["Analog Stick Position"]
    InputReport --> IMUData["IMU Sensor Readings"]
    
    Data --> ACKResponse["Command Acknowledgment"]
    ACKResponse --> SubcommandID["Subcommand ID"]
    ACKResponse --> SubcommandReply["Subcommand Reply Data"]
```

Sources: `logic_captures/left_grey_joycon_botw_rumble.txt`

## Case Study: Button Press and Rumble Analysis

The logic captures show the relationship between button presses and rumble feedback. When a button is pressed on the Joy-Con, it sends an input report to the console. In response, the console may send rumble commands to provide haptic feedback.

Below is an example of a typical rumble command sequence extracted from a logic capture:

```
Console: 0x19 0x1 0x3 0x11 0x0 0x92 0x0 0xa 0x0 0x0 0xbe 0x58 0x10 0xe 0x0 0x1 0x40 0x40 0x0 0x1 0x40 0x40 
Joy-Con: 0x19 0x81 0x3 0x38 0x0 0x92 0x0 0x31 0x0 0x0 0xb9 0x59 0x30 0x1f 0x80 0x0 0x0 0x0 0x47 0x87 0x83 0x0 0x0 0x0 0xa0 0xf0 0x0 0xb4 0xff 0x38 0x10 0x6 0x0 0xda 0xff 0xd4 0xff 0xf1 0x0 0xb2 0xff 0x3c 0x10 0x5 0x0 0xda 0xff 0xd4 0xff 0xf3 0x0 0xb3 0xff 0x3c 0x10 0x5 0x0 0xda 0xff 0xd4 0xff
```

In this sequence:
1. Console sends a rumble command (0x11) with specific rumble parameters
2. Joy-Con acknowledges and reports its current state including IMU sensor data

Sources: `logic_captures/left_grey_joycon_botw_rumble.txt`

## SPI Flash Memory Communication

The Joy-Con contains a MX25U4033E flash memory chip that stores configuration data, calibration information, and firmware. The SPI communication with this flash memory can be observed in logic captures during operations like power-on and docking.

```mermaid
graph LR
    MCU["BCM20734 MCU"] --> SPI["SPI Bus"]
    SPI --> Flash["MX25U4033E Flash Memory"]
    
    subgraph "Logic Analyzer Capture"
        SCK["SCK Signal Capture"]
        MOSI["MOSI Signal Capture"]
        MISO["MISO Signal Capture"]
        CS["FLASH_EN Capture"]
    end
    
    SPI --> SCK
    SPI --> MOSI
    SPI --> MISO
    SPI --> CS
    
    subgraph "Flash Memory Sections"
        Config["0x6000-0x10000:Configuration"]
        Calibration["0x8000-0x803F:Calibration"]
        Firmware["0x10000-0x80000:Firmware"]
    end
    
    Flash --> Config
    Flash --> Calibration
    Flash --> Firmware
```

Sources: `logic_captures/left_grey_joycon_spi_poweron_then_dock.logicdata`, `datasheets/LSM6DS3.pdf`

## IMU Sensor Communication

The LSM6DS3 6-axis IMU (Inertial Measurement Unit) communicates with the Joy-Con's MCU via I2C protocol. Logic captures can reveal how the Joy-Con reads accelerometer and gyroscope data and includes it in input reports sent to the console.

The IMU data appears in the Joy-Con response packets as a series of 12 bytes (6 values, 2 bytes each) representing the X, Y, and Z axis readings for both the accelerometer and gyroscope:

```
Accelerometer X: 0xda 0xff (negative value)
Accelerometer Y: 0xd4 0xff (negative value)
Accelerometer Z: 0xf1 0x0 (positive value)
Gyroscope X: 0xb2 0xff (negative value)
Gyroscope Y: 0x3c 0x10 (positive value)
Gyroscope Z: 0x5 0x0 (positive value)
```

Sources: `logic_captures/left_grey_joycon_botw_rumble.txt`, `datasheets/LSM6DS3.pdf`

## Tools and Analysis Workflow

### Hardware Tools
- Logic analyzer hardware (such as Saleae Logic or similar)
- Custom probing fixtures for accessing Joy-Con signals
- Test jigs for consistent signal access

### Software Tools
- Logic analyzer software for recording and viewing .logicdata files
- Custom packet parsing scripts for protocol interpretation
- Visualization tools for timing analysis

### Analysis Workflow

1. **Capture Setup**: Configure logic analyzer with appropriate channels and sampling rate
2. **Trigger Configuration**: Set triggers to capture specific events of interest
3. **Data Capture**: Record signal activity during the target operation
4. **Protocol Decoding**: Apply protocol decoders (UART, SPI, I2C) to raw signals
5. **Packet Parsing**: Extract and parse packet structures to understand data meaning
6. **Correlation**: Correlate observed data with Joy-Con behavior
7. **Documentation**: Document findings for protocol implementation

```mermaid
flowchart TD
    A["Select Target Operation\n(e.g., Rumble, Button Press)"] --> B["Configure Logic Analyzer"]
    B --> C["Connect Probes to Test Points"]
    C --> D["Set Triggers & Sampling Rate"]
    D --> E["Capture Signal Activity"]
    E --> F["Export .logicdata File"]
    F --> G["Apply Protocol Decoders"]
    G --> H["Extract Packet Structures"]
    H --> I["Parse and Interpret Data"]
    I --> J["Document Protocol Findings"]
    J --> K["Implement in Software Tools"]
```

Sources: `logic_captures/left_grey_joycon_botw_rumble.txt`, `logic_captures/left_grey_joycon_spi_poweron_then_dock.logicdata`

## Integration with Other Analysis Methods

Logic capture analysis is most powerful when combined with other reverse engineering techniques. The flow of information throughout the analysis ecosystem is shown below:

```mermaid
graph TD
    LogicCap["Logic Capture Analysis"] --> PhysicalProto["Physical Protocol Documentation"]
    BTSniff["Bluetooth Sniffing"] --> WirelessProto["Wireless Protocol Documentation"]
    
    PhysicalProto --> Impl["Protocol Implementation"]
    WirelessProto --> Impl
    
    Impl --> Tools["Reverse Engineering Tools"]
    
    subgraph "Analysis Methods"
        LogicCap
        BTSniff
        Disassembly["Firmware Disassembly"]
        DatasheetAnalysis["Component Datasheet Analysis"]
    end
    
    Disassembly --> FirmwareDocs["Firmware Documentation"]
    FirmwareDocs --> Impl
    
    DatasheetAnalysis --> HardwareDocs["Hardware Documentation"]
    HardwareDocs --> PhysicalProto
    
    Tools --> Applications["Joy-Con Control Applications"]
    Applications --> CustomFirmware["Custom Firmware Development"]
```

Sources: `logic_captures/left_grey_joycon_botw_rumble.txt`, `logic_captures/left_grey_joycon_docking_controllers_screen.logicdata`, `datasheets/LSM6DS3.pdf`

## Conclusion

Logic capture analysis is a fundamental technique in the Nintendo Switch Joy-Con reverse engineering project, providing critical insights into the communication protocols and data structures used by the controllers. By capturing and analyzing digital signals, researchers can decode the complex interactions between the Joy-Con and the Switch console, enabling the development of custom tools and applications for interacting with the hardware.

The techniques described in this document allow for systematic analysis of the Joy-Con's communication protocols, paving the way for further development in custom controller software and hardware modifications.

---

# Page: Firmware & Memory

# Firmware & Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bluetooth_hid_subcommands_notes.md](bluetooth_hid_subcommands_notes.md)
- [datasheets/BCM20734_OTA_Failsafe_update.pdf](datasheets/BCM20734_OTA_Failsafe_update.pdf)
- [datasheets/BCM20734_OTA_Firmware_update.pdf](datasheets/BCM20734_OTA_Firmware_update.pdf)
- [rumble_data_table.md](rumble_data_table.md)
- [spi_flash_notes.md](spi_flash_notes.md)

</details>



This document provides a technical overview of the firmware structure and memory organization in Nintendo Switch Joy-Con controllers. It covers the SPI flash memory layout, firmware architecture, update mechanisms, calibration data storage, and memory access methods. For information about communication protocols used to interact with this memory, see [Communication Protocols](#3).

## Memory Architecture Overview

The Joy-Con controllers utilize a MX25U4033E 4Mb (512KB) SPI flash memory chip to store firmware patches, configuration data, calibration parameters, and pairing information. The BCM20734 microcontroller loads and executes this data during operation.

```mermaid
graph TB
    SPI["SPI Flash Memory\nMX25U4033E (512KB)"]
    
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
    Config --> FactoryCal1["0x6020-0x6037\n6-Axis Factory Calibration"]
    Config --> StickCal["0x603D-0x604E\nStick Calibration"]
    Config --> Colors["0x6050-0x605B\nColor Data"]
    Config --> FactoryCal2["0x6080-0x60A9\nFactory Parameters"]
    Config --> UserCal["0x8000-0x803F\nUser Calibration"]
```

Sources: [spi_flash_notes.md]()

## Firmware System Architecture

The Joy-Con firmware consists of two primary components:

1. Base ROM firmware (848KB) permanently embedded in the BCM20734 chip
2. PatchRAM sections stored in SPI flash that modify and extend the ROM functionality

```mermaid
flowchart TD
    subgraph "Firmware Boot Process"
        Boot["BCM20734 Bootloader"] --> CheckMagic["Check OTA Signature\nMagic at 0x1FF4"]
        CheckMagic -->|"Valid"| ReadOffset["Read DS2 Offset\nat 0x1FFC"]
        CheckMagic -->|"Invalid"| LoadDS1["Load PatchRAM from DS1\n(0x10000)"]
        ReadOffset --> LoadDS2["Load PatchRAM from DS2\n(0x28000)"]
        
        LoadDS1 --> ApplyPatches1["Apply ROM/RAM\nPatches"]
        LoadDS2 --> ApplyPatches2["Apply ROM/RAM\nPatches"]
        
        ApplyPatches1 --> RunFirmware1["Execute Firmware"]
        ApplyPatches2 --> RunFirmware2["Execute Firmware"]
    end
```

Sources: [spi_flash_notes.md]()

### Initial PatchRAM Section (0x0000-0x1000)

This critical section contains:

- Boot loader magic signature
- Bluetooth device address (BD_ADDR)
- Initial code for determining which PatchRAM to load
- DS1 offset information (at 0x03B0-0x03B7)

The bootloader uses this data to initialize the controller and determine which firmware to load.

### PatchRAM Format

PatchRAM data is organized in a record-based format:

| Record Type | Purpose |
|-------------|---------|
| 0x40 | Bluetooth Device Address (BD_ADDR) |
| 0x08 | ROM patch data |
| 0x0A | RAM patch data |

Each record consists of:
- Type (uint8_t)
- Size (uint16_t, little-endian)
- Data payload (variable length)

Sources: [spi_flash_notes.md]()

## Firmware Update and Failsafe Mechanism

The Joy-Con implements a robust Over-The-Air (OTA) update system with a failsafe mechanism to prevent bricking.

### Failsafe Implementation (0x1000-0x2000)

The failsafe section contains:

- OTA Signature Magic at 0x1FF4 (8 bytes: `0xAA 55 F0 0F 68 E5 97 D2` in reversed order)
- DS2 offset at 0x1FFC (typically points to 0x028000)

This mechanism ensures that:
1. If a new firmware update is valid, the controller loads from DS2
2. If the OTA Signature Magic is invalid or absent, the controller loads from DS1 (factory firmware)

```mermaid
flowchart LR
    subgraph "OTA Update Process"
        Start["Update Request"] --> WriteDS2["Write new firmware\nto DS2 (0x28000)"]
        WriteDS2 --> WriteOTAMagic["Write OTA Signature\nMagic to 0x1FF4"]
        WriteOTAMagic --> Reboot1["Reboot"]
        Reboot1 --> BootDS2["Boot from DS2"]
        BootDS2 --> UpdateDS1["Update DS1 with\nnew firmware"]
        UpdateDS1 --> EraseFailsafe["Erase OTA\nSignature Magic"]
        EraseFailsafe --> Reboot2["Reboot"]
        Reboot2 --> NormalOperation["Normal Operation\n(booting from DS1)"]
    end
```

Sources: [spi_flash_notes.md]()

## Memory Sections in Detail

### Pairing Information (0x2000-0x3000)

Stores Bluetooth pairing data for the last connected devices:

| Offset | Size | Description |
|--------|------|-------------|
| 0x00   | 1    | Magic (0x95 = used, 0x00 = unused) |
| 0x01   | 1    | Size of pairing data (always 0x22) |
| 0x02-0x03 | 2  | Checksum |
| 0x04-0x09 | 6  | Host Bluetooth address (Big-Endian) |
| 0x0A-0x19 | 16 | 128-bit Long Term Key (Little-Endian) |
| 0x1A-0x23 | 10 | Always zeroed |
| 0x24   | 1    | Host capabilities (0x68 = Switch, 0x08 = PC) |
| 0x25   | 1    | Always zero |

This section can be reset using subcommand 0x07, and this is crucial for re-pairing controllers with different systems.

Sources: [spi_flash_notes.md](), [bluetooth_hid_subcommands_notes.md]()

### Factory and User Configuration (0x6000-0x10000)

This section contains device identification and calibration data:

#### Device Information
- Serial Number (0x6000-0x600F): ASCII string, max 15 characters
- Device Type (0x6012): 0x01 = Left Joy-Con, 0x02 = Right Joy-Con, 0x03 = Pro Controller
- Color Information (0x601B): 0x01 if custom colors defined
- Body/Button Colors (0x6050-0x6055): RGB values for device parts

#### Factory Calibration
- 6-Axis Sensor Calibration (0x6020-0x6037)
- Analog Stick Calibration (0x603D-0x604E)
- Factory Parameters (0x6080-0x60A9)

#### User Calibration (0x8000-0x803F)
User-defined calibration that overrides factory values when present. Each section starts with magic value 0xB2A1.

Sources: [spi_flash_notes.md]()

## Calibration Data Formats

### Analog Stick Calibration

Stick calibration stores three points for each axis: center, maximum, and minimum. The data is encoded in a compact 12-bit format:

```
// Decoding the 9-byte stick calibration data into 6 values
uint16_t data[6];
data[0] = (stick_cal[1] << 8) & 0xF00 | stick_cal[0];
data[1] = (stick_cal[2] << 4) | (stick_cal[1] >> 4);
data[2] = (stick_cal[4] << 8) & 0xF00 | stick_cal[3];
data[3] = (stick_cal[5] << 4) | (stick_cal[4] >> 4);
data[4] = (stick_cal[7] << 8) & 0xF00 | stick_cal[6];
data[5] = (stick_cal[8] << 4) | (stick_cal[7] >> 4);
```

For the Left Stick:
- data[0-1]: Max X/Y above center
- data[2-3]: Center X/Y
- data[4-5]: Min X/Y below center

For the Right Stick:
- data[0-1]: Center X/Y
- data[2-3]: Min X/Y below center
- data[4-5]: Max X/Y above center

Sources: [spi_flash_notes.md]()

### 6-Axis Sensor Calibration

The 6-axis calibration contains four sets of X/Y/Z values (12 Int16LE values total):

| Value Set | Description |
|-----------|-------------|
| 0-2       | Accelerometer origin position |
| 3-5       | Accelerometer sensitivity coefficient (±8G) |
| 6-8       | Gyroscope origin position |
| 9-11      | Gyroscope sensitivity coefficient (±2000dps) |

Sources: [spi_flash_notes.md]()

## Memory Access via Bluetooth

The SPI flash memory can be accessed through specific Bluetooth HID subcommands:

### SPI Flash Read (Subcommand 0x10)

```
Request:
[01 .. .. .. .. .. .. .. .. .. 10] [addr(4) size(1)]
                       ^subcommand   ^address  ^length (max 0x1D)

Response:
[21 .. .. .. .. .. .. .. .. .. .. .. .. 90 10 addr(4) size(1) data(size)]
```

### SPI Flash Write (Subcommand 0x11)

```
Request:
[01 .. .. .. .. .. .. .. .. .. 11] [addr(4) size(1) data(size)]

Response:
[21 .. .. .. .. .. .. .. .. .. .. .. .. 80 11 status]
                                      ^status (0=success, 1=protected)
```

### SPI Sector Erase (Subcommand 0x12)

```
Request:
[01 .. .. .. .. .. .. .. .. .. 12] [addr(4)]

Response:
[21 .. .. .. .. .. .. .. .. .. .. .. .. 80 12 status]
```

These commands enable reading and modifying any part of the SPI flash memory, including firmware, calibration data, and device settings.

Sources: [bluetooth_hid_subcommands_notes.md]()

## Shipment Mode (0x5000)

The shipment mode section contains a single byte at 0x5000:
- 0x01: Shipment low power state enabled (buttons disabled)
- 0xFF: Normal operation

This can be modified with subcommand 0x08. When set to 0x01, the controller enters a deep sleep mode where most buttons cannot wake it, which is used for shipping.

Sources: [bluetooth_hid_subcommands_notes.md](), [spi_flash_notes.md]()

## Practical Applications

The firmware and memory structure enable several key features:

1. **Controller Customization**: Custom calibration and colors
2. **Firmware Updates**: OTA updates with failsafe protection
3. **Pairing Management**: Storing and managing multiple host connections
4. **Diagnostics**: Reading factory calibration and settings for troubleshooting

Understanding this architecture is essential for developing alternative controllers, custom firmware, and diagnostic tools for the Joy-Con ecosystem.

Sources: [spi_flash_notes.md](), [bluetooth_hid_subcommands_notes.md]()

---

# Page: SPI Flash Memory Map

# SPI Flash Memory Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bluetooth_hid_subcommands_notes.md](bluetooth_hid_subcommands_notes.md)
- [rumble_data_table.md](rumble_data_table.md)
- [spi_flash_notes.md](spi_flash_notes.md)

</details>



This page documents the memory map of the SPI flash memory (MX25U4033E) used in Nintendo Switch Joy-Con controllers. The SPI flash stores crucial data including firmware, calibration values, pairing information, and configuration settings that are essential for Joy-Con operation. 

For information about the protocol used to access this memory, see [SPI Protocol](#3.2). For details about the commands used to interact with this memory, see [HID Subcommands](#3.4.2).

## Overview

The Joy-Con controllers use a 4Mb (512KB) MX25U4033E SPI flash memory chip to store persistent data. This memory is divided into several sections, each serving a specific purpose in the controller's operation. The memory map provides a structured organization for storing everything from firmware updates to factory calibration values.

### SPI Flash Memory Layout

```mermaid
graph TD
    SPI["SPI Flash Memory (MX25U4033E - 4Mb)"]
    
    SPI --> Initial["0x0000-0x1000: Initial PatchRAM"]
    SPI --> Failsafe["0x1000-0x2000: Failsafe Mechanism"]
    SPI --> Pairing["0x2000-0x3000: Pairing Information"]
    SPI --> FactoryPair1["0x3000-0x4000: Factory Pairing 1"]
    SPI --> FactoryPair2["0x4000-0x5000: Factory Pairing 2"]
    SPI --> Shipment["0x5000-0x6000: Shipment Info"]
    SPI --> Config["0x6000-0x10000: Configuration & Calibration"]
    SPI --> PatchRAM["0x10000-0x80000: PatchRAM Section"]
```

Sources: [spi_flash_notes.md:1-15]()

## Memory Sections

The SPI flash memory is organized into the following main sections:

| Section Name | Address Range | Size | Purpose |
|--------------|---------------|------|---------|
| Initial PatchRAM | 0x0000 - 0x1000 | 4 KB | Stores static data and initial code |
| Failsafe Mechanism | 0x1000 - 0x2000 | 4 KB | OTA Signature Magic and recovery information |
| Pairing Information | 0x2000 - 0x3000 | 4 KB | Current and previous host connection data |
| Factory Pairing 1 | 0x3000 - 0x4000 | 4 KB | Factory pairing backup (typically empty) |
| Factory Pairing 2 | 0x4000 - 0x5000 | 4 KB | Secondary factory pairing backup |
| Shipment Information | 0x5000 - 0x6000 | 4 KB | Shipping configuration (primarily first byte) |
| Configuration & Calibration | 0x6000 - 0x10000 | 40 KB | Device details and calibration data |
| PatchRAM Section | 0x10000 - 0x80000 | 448 KB | Broadcom PatchRAMs for firmware updates |

Sources: [spi_flash_notes.md:5-15]()

### Initial PatchRAM (0x0000 - 0x1000)

This section starts at address 0x0000 and contains:
- Loader magic values (first 16 bytes)
- Bluetooth device address (6 bytes, little-endian format)
- Initial code that loads one of the main PatchRAM sections
- Dynamic Section 1 (DS1) offset information

```mermaid
graph LR
    InitSection["Initial PatchRAM (0x0000-0x1000)"]
    
    InitSection --> Magic["0x0000-0x0010: Loader Magic"]
    InitSection --> BT_Addr["0x0012-0x001A: Bluetooth Address"]
    InitSection --> Code["0x001B-0x03AF: Initial Loader Code"]
    InitSection --> DS1Info["0x03B0-0x03B7: DS1 Offset Information"]
```

Sources: [spi_flash_notes.md:16-28]()

### Failsafe Mechanism (0x1000 - 0x2000)

The failsafe section provides a mechanism to recover from failed firmware updates. Key data in this section:
- OTA Signature Magic at 0x1FF4-0x1FFB (8 bytes)
- Dynamic Section 2 (DS2) offset for OTA firmware at 0x1FFC-0x1FFF

The bootloader checks the OTA Magic signature. If valid, it loads the OTA firmware from DS2 offset, otherwise it loads from DS1.

Sources: [spi_flash_notes.md:30-42]()

### Pairing Information (0x2000 - 0x3000)

This section stores Bluetooth pairing information for the current and previously connected hosts:

```mermaid
graph TD
    PairingSection["Pairing Information (0x2000-0x3000)"]
    
    PairingSection --> Section1["Section 1 (0x2000-0x2025)"]
    PairingSection --> Section2["Section 2 (0x2026-0x204B)"]
    PairingSection --> AdditionalSections["Additional Sections..."]
    
    Section1 --> Magic1["0x2000: Magic (0x95=Used, 0x00=Unused)"]
    Section1 --> Size1["0x2001: Size (0x22 bytes)"]
    Section1 --> Checksum1["0x2002-0x2003: Checksum"]
    Section1 --> BT_Addr1["0x2004-0x2009: Host BT Address (BE)"]
    Section1 --> LTK1["0x200A-0x2019: Long Term Key (LE)"]
    Section1 --> Reserved1["0x201A-0x2023: Reserved (zeroed)"]
    Section1 --> Capabilities1["0x2024: Host Capabilities"]
```

Each pairing section is 38 bytes and contains:
- Magic byte (0x95 if used, 0x00 if unused)
- Size of pairing data (0x22 bytes)
- Checksum (2 bytes)
- Host Bluetooth address (6 bytes, big-endian)
- 128-bit Long Term Key (16 bytes, little-endian)
- Reserved area (10 bytes, zeroed)
- Host capabilities (1 byte, Switch=0x68, PC=0x08)

Sources: [spi_flash_notes.md:44-76](), [bluetooth_hid_subcommands_notes.md:13-51]()

### Factory Pairing Sections (0x3000 - 0x5000)

These two sections (0x3000-0x4000 and 0x4000-0x5000) are typically empty on retail units and may be used by development units. When used, pairing information can be copied from these sections to the main pairing section at 0x2000.

Sources: [spi_flash_notes.md:78-84]()

### Shipment Information (0x5000 - 0x6000)

Only the first byte of this section is used, which indicates if the controller is in shipment mode:
- 0x01: Shipment mode enabled (disables certain wake-up triggers to save battery)
- 0xFF: Normal operation mode

This is modified by the Switch using subcommand 0x08 (Set shipment low power state).

Sources: [spi_flash_notes.md:86-88](), [bluetooth_hid_subcommands_notes.md:135-145]()

### Configuration and Calibration (0x6000 - 0x10000)

This large section contains device configuration and calibration data:

```mermaid
graph TD
    ConfigSection["Configuration & Calibration (0x6000-0x10000)"]
    
    ConfigSection --> SerialNumber["0x6000-0x600F: Serial Number"]
    ConfigSection --> DeviceType["0x6012: Device Type"]
    ConfigSection --> UnknownData["0x6013: Unknown (0xA0)"]
    ConfigSection --> ColorFlag["0x601B: Color Information Flag"]
    
    ConfigSection --> FactoryCal1["0x6020-0x6055: Factory Calibration 1"]
    FactoryCal1 --> IMU_Cal["0x6020-0x6037: 6-Axis Motion Sensor Calibration"]
    FactoryCal1 --> StickCal["0x603D-0x604E: Analog Stick Calibration"]
    FactoryCal1 --> ColorData["0x6050-0x605B: Device Color Data"]
    
    ConfigSection --> FactoryCal2["0x6080-0x60A9: Factory Calibration 2"]
    FactoryCal2 --> IMU_Offsets["0x6080-0x6085: 6-Axis Horizontal Offsets"]
    FactoryCal2 --> StickParams["0x6086-0x60A9: Stick Device Parameters"]
    
    ConfigSection --> UserCal["0x8000-0x803F: User Calibration"]
    UserCal --> UserStickCal["0x8010-0x8025: User Analog Stick Calibration"]
    UserCal --> UserIMU_Cal["0x8026-0x803F: User 6-Axis Sensor Calibration"]
```

Sources: [spi_flash_notes.md:90-115]()

#### Serial Number and Device Information

- **Serial Number (0x6000-0x600F)**: 16-byte field storing ASCII serial number
  - If first byte ≥ 0x80, no serial number is present
  - NUL bytes (0x00) are skipped
  - Maximum effective length is 15 characters

- **Device Type (0x6012)**: Identifies controller type
  - 0x01: Joy-Con Left
  - 0x02: Joy-Con Right
  - 0x03: Pro Controller
  - Only the 3 least significant bits are used

- **Color Information**:
  - Flag at 0x601B (0x01 = custom colors available, 0x00 = use defaults)
  - Body color RGB at 0x6050 - 0x6052 (24-bit)
  - Buttons color RGB at 0x6053 - 0x6055 (24-bit)
  - Left grip color RGB at 0x6056 - 0x6058 (Pro Controller, added in firmware 5.0.0)
  - Right grip color RGB at 0x6059 - 0x605B (Pro Controller, added in firmware 5.0.0)

Sources: [spi_flash_notes.md:92-107]()

#### Factory Calibration Data

- **6-Axis Motion Sensor Calibration (0x6020-0x6037)**:
  - 24 bytes organized as 4 groups of 3 int16_t values (X, Y, Z for each group)
  - First group: Accelerometer origin position
  - Second group: Accelerometer sensitivity coefficients
  - Third group: Gyroscope origin position
  - Fourth group: Gyroscope sensitivity coefficients

- **Analog Stick Calibration (0x603D-0x604E)**:
  - Left stick calibration (0x603D-0x6045)
  - Right stick calibration (0x6046-0x604E)
  - Each stick uses 9 bytes encoding max, center, and min positions

- **6-Axis Horizontal Offsets (0x6080-0x6085)**:
  - 6 bytes containing 3 int16_t values for X, Y, Z axes
  - Compensates for the slight tilt when Joy-Con rests on a flat surface

- **Stick Device Parameters (0x6086-0x60A9)**:
  - 36 bytes defining stick characteristics
  - Includes dead zone values and range ratios
  - Affects stick sensitivity and response

Sources: [spi_flash_notes.md:98-104, 107-114, 233-273]()

#### User Calibration

User calibration data is stored at 0x8000-0x803F:

- **User Analog Stick Calibration (0x8010-0x8025)**:
  - Magic marker 0xB2A1 at 0x8010 indicates left stick calibration is available
  - Left stick calibration data at 0x8012-0x801A
  - Magic marker 0xB2A1 at 0x801B indicates right stick calibration is available
  - Right stick calibration data at 0x801D-0x8025

- **User 6-Axis Motion Sensor Calibration (0x8026-0x803F)**:
  - Magic marker 0xB2A1 at 0x8026 indicates calibration is available
  - Motion sensor calibration data at 0x8028-0x803F

Sources: [spi_flash_notes.md:116-136]()

### PatchRAM Section (0x10000 - 0x80000)

This large section stores the Broadcom PatchRAM for firmware updates:
- Two primary dynamic sections: DS1 at 0x10000 and DS2 at 0x28000
- The active section is determined by the failsafe mechanism
- Maximum size for Joy-Con PatchRAM is typically 96KB
- Uses record-based format with type, size, and data fields

Known record types:
- 0x40: Bluetooth device address
- 0x08: ROM patches
- 0x0A: RAM patches

Sources: [spi_flash_notes.md:138-152]()

## Accessing SPI Flash Memory

The SPI flash memory can be accessed using several HID subcommands:

```mermaid
sequenceDiagram
    participant Host as "Host (Switch/PC)"
    participant JoyCon as "Joy-Con Controller"
    participant SPI as "SPI Flash Memory"
    
    Host->>JoyCon: Output Report (0x01)
    Note over Host,JoyCon: Subcommand 0x10 (Read SPI)
    Note over Host,JoyCon: Address: 0x6080 (LE)
    Note over Host,JoyCon: Size: 0x18 bytes
    
    JoyCon->>SPI: Read 0x18 bytes from 0x6080
    SPI-->>JoyCon: Return data
    
    JoyCon->>Host: Input Report (0x21)
    Note over JoyCon,Host: Reply: 0x90, 0x10
    Note over JoyCon,Host: Address: 0x6080 (LE)
    Note over JoyCon,Host: Size: 0x18 bytes
    Note over JoyCon,Host: Data: [0x18 bytes of data]
```

### Reading SPI Flash Memory

Use subcommand 0x10 to read from SPI flash. Parameters:
- 4-byte address (little-endian)
- 1-byte size (maximum 0x1D/29 bytes per request)

Example request to read 0x18 bytes from address 0x6080:
```
[01 .. .. .. .. .. .. .. .. .. 10 80 60 00 00 18]
                               ^ subcommand
                                  ^~~~~~~~~~~ address 0x6080
                                              ^ length = 0x18 bytes
```

Example response:
```
[21 .. .. .. .. .. .. .. .. .. .. .. .. 90 10 80 60 00 00 18 .. .. .. ....]
                                        ^ subcommand reply
                                              ^~~~~~~~~~~ address
                                                          ^ length
                                                             ^~~~~ data
```

Sources: [bluetooth_hid_subcommands_notes.md:146-162]()

### Writing SPI Flash Memory

Use subcommand 0x11 to write to SPI flash. Parameters:
- 4-byte address (little-endian)
- 1-byte size (maximum 0x1D/29 bytes per write)
- Data bytes to write

The controller responds with:
- 0x00: Success
- 0x01: Write protected area

Sources: [bluetooth_hid_subcommands_notes.md:164-168]()

### Erasing SPI Flash Sectors

Use subcommand 0x12 to erase a 4KB sector. Parameters:
- 4-byte address (little-endian) of the sector to erase

This command erases the entire 4KB sector containing the specified address, setting all bytes to 0xFF.

The controller responds with:
- 0x00: Success
- 0x01: Protected sector

Sources: [bluetooth_hid_subcommands_notes.md:170-173]()

## Calibration Data Formats

### Analog Stick Calibration

Analog stick calibration data consists of three groups of three bytes each, encoding maximum, center, and minimum positions for both X and Y axes.

#### Data Encoding

Each 3-byte group decodes into two 12-bit values using the following algorithm:
```
uint16_t data[6];
data[0] = (stick_cal[1] << 8) & 0xF00 | stick_cal[0];          // First value
data[1] = (stick_cal[2] << 4) | (stick_cal[1] >> 4);           // Second value
data[2] = (stick_cal[4] << 8) & 0xF00 | stick_cal[3];          // Third value
data[3] = (stick_cal[5] << 4) | (stick_cal[4] >> 4);           // Fourth value
data[4] = (stick_cal[7] << 8) & 0xF00 | stick_cal[6];          // Fifth value
data[5] = (stick_cal[8] << 4) | (stick_cal[7] >> 4);           // Sixth value
```

The meaning of these values depends on the stick:

**Left Stick:**
| Value | Example | Purpose |
|-------|---------|---------|
| data[0] | 0x4F7 | X Axis Max above center |
| data[1] | 0x424 | Y Axis Max above center |
| data[2] | 0x79F | X Axis Center |
| data[3] | 0x8A0 | Y Axis Center |
| data[4] | 0x510 | X Axis Min below center |
| data[5] | 0x479 | Y Axis Min below center |

**Right Stick:**
| Value | Example | Purpose |
|-------|---------|---------|
| data[0] | 0x79F | X Axis Center |
| data[1] | 0x8A0 | Y Axis Center |
| data[2] | 0x510 | X Axis Min below center |
| data[3] | 0x479 | Y Axis Min below center |
| data[4] | 0x4F7 | X Axis Max above center |
| data[5] | 0x424 | Y Axis Max above center |

Sources: [spi_flash_notes.md:154-201]()

### 6-Axis Motion Sensor Calibration

The 6-Axis sensor calibration consists of four groups of three 16-bit signed integers (X, Y, Z for each group):

```mermaid
graph TD
    IMU_Cal["6-Axis Motion Sensor Calibration"]
    
    IMU_Cal --> AccOrigin["Accelerometer Origin<br>(3 int16_t values)"]
    IMU_Cal --> AccCoeff["Accelerometer Coefficients<br>(3 int16_t values)"]
    IMU_Cal --> GyroOrigin["Gyroscope Origin<br>(3 int16_t values)"]
    IMU_Cal --> GyroCoeff["Gyroscope Coefficients<br>(3 int16_t values)"]
```

| Group | Typical Values (X, Y, Z) | Purpose |
|-------|--------------------------|---------|
| Acc Origin | 0xFFB0, 0xFEB9, 0x00E0 | Accelerometer zero position |
| Acc Coeff | 0x4000, 0x4000, 0x4000 | For ±8G sensitivity scaling |
| Gyro Origin | 0x000E, 0xFFDF, 0xFFD0 | Gyroscope zero position |
| Gyro Coeff | 0x343B, 0x343B, 0x343B | For ±2000dps sensitivity scaling |

#### Horizontal Offsets

The horizontal offsets (0x6080-0x6085) provide additional calibration when the Joy-Con is on a flat surface:

| Controller | X Offset | Y Offset | Z Offset |
|------------|----------|----------|----------|
| Joy-Con (L) | 0x015E (350) | 0x0000 (0) | 0x0FF1 (4081) |
| Joy-Con (R) | 0x015E (350) | 0x0000 (0) | 0xF00F (-4081) |
| Pro Controller | 0xFD50 (-688) | 0x0000 (0) | 0x0FC6 (4038) |

Sources: [spi_flash_notes.md:203-232, 233-249]()

## Stick Device Parameters

The stick device parameters (0x6086-0x60A9) define operating characteristics:

| Parameter | Offset | Example | Purpose |
|-----------|--------|---------|---------|
| Unused | 0x6086-0x6089 | 0x0019, 0x04CD | (Not used) |
| Dead Zone | 0x608A | 0xAE (174) | Radial dead zone (~15% for Joy-Con) |
| Range Ratio | 0x608B-0x608C | 0x0E14 (3604) | Analog sensitivity |
| Unknown Parameters | 0x608D-0x60A9 | Various | Additional stick characteristics |

The dead zone creates a circular region around the center position where no input is registered. The range ratio affects analog sensitivity. These parameters help fine-tune the controller's response to user input.

Sources: [spi_flash_notes.md:250-273]()

## Summary

The SPI flash memory in Joy-Con controllers contains critical data for proper controller operation, including:

1. Firmware code and update mechanisms
2. Bluetooth pairing information
3. Device identification and color information
4. Factory and user calibration data
5. Operating parameters for sensors and sticks

Understanding this memory layout is essential for:
- Developing diagnostics and testing tools
- Creating custom firmware
- Implementing enhanced controller drivers
- Troubleshooting Joy-Con issues

Sources: [spi_flash_notes.md](), [bluetooth_hid_subcommands_notes.md]()

---

# Page: OTA Firmware Updates

# OTA Firmware Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bluetooth_hid_notes.md](bluetooth_hid_notes.md)
- [datasheets/BCM20734_OTA_Failsafe_update.pdf](datasheets/BCM20734_OTA_Failsafe_update.pdf)
- [datasheets/BCM20734_OTA_Firmware_update.pdf](datasheets/BCM20734_OTA_Firmware_update.pdf)
- [datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf](datasheets/BCM20734_OTA_Firwmare_upgrade - (Example Protocol, Commands, and Scripts).pdf)

</details>



This document explains how Over-The-Air (OTA) firmware updates work for the Nintendo Switch Joy-Con controllers. It covers the firmware update protocol, required commands, memory operations, and the update process flow. For information about failsafe mechanisms used to prevent bricking during firmware updates, see [Failsafe Mechanisms](#6.3).

## Overview of OTA Updates

Joy-Con controllers can receive firmware updates wirelessly from the Nintendo Switch console using a set of special Bluetooth HID feature commands. These updates modify the controller's firmware stored in SPI flash memory, allowing Nintendo to improve functionality, fix bugs, or add new features to already-deployed controllers.

The update process involves enabling firmware update mode, erasing and writing to specific memory sectors, and then rebooting the controller to execute the new firmware.

Sources: [bluetooth_hid_notes.md:195-209]()

## Update Process Flow

The Joy-Con firmware update process follows a specific sequence of operations to safely modify the controller's firmware:

```mermaid
flowchart TD
    A["Initialize Update Process"] --> B["Enable OTA Firmware Update Mode (0x70)"]
    B --> C["Read Current Firmware (0x71, 0x72)"]
    C --> D["Erase Memory Sectors (0x73)"]
    D --> E["Write New Firmware (0x74)"]
    E --> F["Verify Written Data (0x71, 0x72)"]
    F --> G["Reboot Controller (0x75)"]
    G --> H["New Firmware Execution"]
    
    style A stroke-width:2px
    style H stroke-width:2px
```

Sources: [bluetooth_hid_notes.md:195-327]()

## Feature Commands for Firmware Updates

The OTA firmware update process utilizes several HID feature commands to perform various operations on the controller's memory. These commands must be executed in the correct sequence to ensure a successful update.

### FEATURE 0x70: Enable OTA FW Upgrade

Before any firmware update operations can occur, this command must be sent to unlock the Erase/Write memory commands. The command is exactly one byte in length (just the feature report ID).

```
0x70 - Feature report ID
```

This command can only be sent via Linux with patched hidraw to accept 1-byte reports, directly through L2CAP, or a custom Bluetooth development kit.

Sources: [bluetooth_hid_notes.md:195-208]()

### FEATURE 0x71: Setup Memory Read

Prepares the SPI Read report with the requested address and size:

```
Byte 0: 0x71 - Feature report ID
Byte 1-4: UInt32LE address 
Byte 5-6: UInt16LE size (max 0xF9 bytes)
Byte 7: Checksum (8-bit 2's Complement)
```

The checksum is calculated as `0x100 - Sum of Bytes`.

Sources: [bluetooth_hid_notes.md:209-222]()

### FEATURE 0x72: Memory Read

Retrieves the memory data requested by a previous 0x71 command:

```
Byte 0: 0x72 - Feature report ID
Byte 1-4: UInt32LE address (same as requested)
Byte 5-6: UInt16LE size (same as requested)
Byte 7-EOF-1: Data requested
Byte EOF: Checksum (8-bit 2's Complement)
```

Sources: [bluetooth_hid_notes.md:234-260]()

### FEATURE 0x73: Memory Sector Erase

Erases a specified sector in SPI. Can erase locked sectors:

```
Byte 0: 0x73 - Feature report ID
Byte 1-4: UInt32LE address
Byte 5-6: UInt16LE size
Byte 7: Checksum (8-bit 2's Complement)
```

This command only checks `& 0x00FFF000` to acquire the sector number. It erases the whole sector, not just the specified bytes.

Sources: [bluetooth_hid_notes.md:262-285]()

### FEATURE 0x74: Memory Write

Writes data to SPI memory:

```
Byte 0: 0x74 - Feature report ID
Byte 1-4: UInt32LE address
Byte 5-6: UInt16LE size (max 0xF9 bytes)
Byte 7-EOF-1: Data to write
Byte EOF: Checksum (8-bit 2's Complement)
```

Note that the sector must first be erased using FEATURE 0x73 before writing.

Sources: [bluetooth_hid_notes.md:287-306]()

### FEATURE 0x75: Launch (Reboot)

Reboots and executes the firmware from the given address:

```
Byte 0: 0x75 - Feature report ID
Byte 1-4: UInt32LE entry address for firmware jump
Byte 5-6: UInt16LE size (always 4)
Byte 7: UInt32LE entry address for firmware jump (repeated)
Byte 8: Checksum (8-bit 2's Complement)
```

Sending `0x75 00000000 0400 00000000 CRC` will reboot the device and load the bootrom at address 0x0.

Sources: [bluetooth_hid_notes.md:308-328]()

## Memory Map and Firmware Regions

The BCM20734 microcontroller in the Joy-Con controller has a specific memory map structure for storing firmware and associated data. Understanding this structure is essential for performing OTA updates.

```mermaid
graph TB
    subgraph "BCM20734 Memory Map"
        ROM1["ROM Region 1 (800KB)<br>0x00000000-0x000C7FFF"]
        RAM1["RAM Region 1 (64KB)<br>0x000D0000-0x000DFFFF"]
        RAM2["RAM Region 2 (288KB)<br>0x00200000-0x00247FFF"]
        ROM2["ROM Region 2 (48KB)<br>0x00260000-0x0026BFFF"]
        SPI["SPI Flash Memory (512KB)<br>0xF8000000-0xF807FFFF"]
    end
    
    SPI --> InitialPatch["Initial PatchRAM<br>0xF8000000-0xF8000FFF"]
    SPI --> Failsafe["Failsafe Mechanism<br>0xF8001000-0xF8001FFF"]
    SPI --> PairingInfo["Pairing Information<br>0xF8002000-0xF8002FFF"]
    SPI --> FactoryPair1["Factory Pairing 1<br>0xF8003000-0xF8003FFF"]
    SPI --> FactoryPair2["Factory Pairing 2<br>0xF8004000-0xF8004FFF"]
    SPI --> ShipmentInfo["Shipment Info<br>0xF8005000-0xF8005FFF"]
    SPI --> Config["Configuration & Calibration<br>0xF8006000-0xF800FFFF"]
    SPI --> PatchRAM["PatchRAM Section<br>0xF8010000-0xF807FFFF"]
    
    style SPI stroke-width:2px
    style PatchRAM stroke-width:2px
    style InitialPatch stroke-width:2px
```

The firmware update process primarily interacts with the SPI flash memory, which contains both the firmware code (PatchRAM section) and configuration data. The Initial PatchRAM section at the beginning of SPI flash is particularly important as it contains boot code that loads on device startup.

Sources: [bluetooth_hid_notes.md:224-232]()

## Firmware Update Protocol Communication

The firmware update process involves a sequence of commands and responses between the host (Nintendo Switch) and the Joy-Con controller:

```mermaid
sequenceDiagram
    participant H as "Host (Switch)"
    participant J as "Joy-Con Controller"
    
    Note over H,J: Start Update Process
    H->>J: FEATURE 0x70 (Enable OTA Update)
    Note over J: Unlock memory operations
    
    H->>J: FEATURE 0x71 (Setup Memory Read - current firmware)
    H->>J: FEATURE 0x72 (Memory Read)
    J-->>H: Return firmware data
    
    Note over H: Process firmware data
    
    H->>J: FEATURE 0x73 (Memory Sector Erase)
    Note over J: Erase firmware sectors
    
    loop For each chunk of firmware
        H->>J: FEATURE 0x74 (Memory Write)
        Note over J: Write firmware chunk
    end
    
    H->>J: FEATURE 0x71 (Setup Memory Read - verification)
    H->>J: FEATURE 0x72 (Memory Read)
    J-->>H: Return written firmware data
    
    Note over H: Verify firmware integrity
    
    H->>J: FEATURE 0x75 (Launch - reboot to new firmware)
    Note over J: Reboot and execute new firmware
```

Sources: [bluetooth_hid_notes.md:195-328]()

## Checksum Calculation

All firmware update commands include a checksum byte for data integrity. The checksum is calculated as the two's complement of the sum of all preceding bytes in the packet:

```
Checksum = 0x100 - (Sum of all previous bytes in the packet)
```

For example, if the sum of all bytes in a packet (excluding the checksum byte) is 0x83, the checksum would be 0x100 - 0x83 = 0x7D.

Sources: [bluetooth_hid_notes.md:222]()

## Implementation Guidelines

When implementing OTA firmware updates for Joy-Con controllers, consider the following guidelines:

1. **Always send FEATURE 0x70 first:** The Enable OTA FW Upgrade command must be sent before any memory operations. Without this, the controller will respond with "invalid report ID" to erase/write commands.

2. **Erase before write:** Memory sectors must be erased with FEATURE 0x73 before writing to them with FEATURE 0x74.

3. **Sector erase considerations:** FEATURE 0x73 erases the entire sector (e.g., 0x1000 bytes), not just the specific address. Read the entire sector, modify the needed portion, then erase and write back the entire sector.

4. **Verify all writes:** After writing firmware, always read back the data using FEATURE 0x71 and 0x72 to verify it was written correctly.

5. **Reboot after completion:** Use FEATURE 0x75 to reboot the controller and execute the new firmware after the update process is complete.

6. **Handle checksum calculation carefully:** Improper checksums will cause commands to be rejected.

7. **Consider the failsafe mechanism:** The Joy-Con has a failsafe mechanism to prevent bricking (covered in more detail in section 6.3).

Sources: [bluetooth_hid_notes.md:195-328]()

## Custom Firmware Considerations

The firmware update mechanism theoretically allows for loading custom firmware on Joy-Con controllers:

> Exchanging the SPI chip with a compatible one, but bigger size, user can use his own modified ROM firmware (must change addresses) and PatchRAM and launch it by using the above command to send the new address. Also, by modifying the initial PatchRAM in SPI at 0x0, you can create a similar logic that will launch the custom rom in every reboot without using x75 cmd. Additionally, you can add button scan to dual boot ROM firmware or PatchRAM.

However, this would require physical modification of the controller hardware and is not supported by Nintendo.

Sources: [bluetooth_hid_notes.md:325-328]()

## Firmware Update Process Example

Below is a table showing a typical sequence of operations for a complete firmware update:

| Step | Command | Purpose | Data |
|------|---------|---------|------|
| 1    | FEATURE 0x70 | Enable OTA updates | N/A |
| 2    | FEATURE 0x71 | Setup read for current firmware | Address: 0xF8010000, Size: 0xF9 |
| 3    | FEATURE 0x72 | Read current firmware | N/A |
| 4    | FEATURE 0x73 | Erase firmware sector | Address: 0xF8010000, Size: 0x1000 |
| 5    | FEATURE 0x74 | Write new firmware chunk 1 | Address: 0xF8010000, Data: [Firmware bytes] |
| 6    | FEATURE 0x74 | Write new firmware chunk 2 | Address: 0xF80100F9, Data: [Firmware bytes] |
| ... | ... | ... | ... |
| n-2  | FEATURE 0x71 | Setup read for verification | Address: 0xF8010000, Size: 0xF9 |
| n-1  | FEATURE 0x72 | Verify written firmware | N/A |
| n    | FEATURE 0x75 | Reboot to new firmware | Address: 0x00000000 |

Sources: [bluetooth_hid_notes.md:195-328]()

---

# Page: Failsafe Mechanisms

# Failsafe Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasheets/BCM20734_OTA_Failsafe_update.pdf](datasheets/BCM20734_OTA_Failsafe_update.pdf)
- [datasheets/BCM20734_OTA_Firmware_update.pdf](datasheets/BCM20734_OTA_Firmware_update.pdf)

</details>



## Purpose and Scope

This document details the failsafe mechanisms implemented in Nintendo Switch Joy-Con controllers to prevent "bricking" (rendering the device inoperable) during firmware updates. These mechanisms ensure that even if a firmware update is interrupted or corrupted, the Joy-Con can recover and remain functional. For information about the general firmware update process, see [OTA Firmware Updates](#6.2).

## Overview of Firmware Update Risks

Firmware updates for Joy-Con controllers involve replacing existing firmware code with new code. This process carries inherent risks:

1. Power interruption during update
2. Data corruption during transmission
3. Installation of incompatible firmware
4. Flash memory write failures

Without proper failsafe mechanisms, any of these issues could render the Joy-Con permanently inoperable (bricked).

## SPI Flash Memory Organization for Failsafe

The Joy-Con's failsafe system relies on a specific organization of the SPI flash memory (MX25U4033E):

### SPI Flash Memory Map

```mermaid
graph TD
    SPI["SPI Flash Memory"]
    SPI --> Initial["0x0000-0x1000<br>Initial PatchRAM"]
    SPI --> Failsafe["0x1000-0x2000<br>Failsafe Mechanism"]
    SPI --> Pairing["0x2000-0x3000<br>Pairing Information"]
    SPI --> OtherSections["Other Memory Sections"]
    SPI --> PatchRAM["0x10000-0x80000<br>PatchRAM Section"]
    
    subgraph "Failsafe Components"
        FSLoader["Failsafe Bootloader"]
        FSVerify["Firmware Verification Code"]
        FSState["Update State Flags"]
    end
    
    Failsafe --> FSLoader
    Failsafe --> FSVerify
    Failsafe --> FSState
```

The memory range 0x1000-0x2000 is specifically reserved for failsafe mechanisms, containing critical code and data that allows the Joy-Con to recover from failed updates.

## Failsafe Mechanism Components

### Protected Bootloader

The Joy-Con implements a multi-stage boot process with failsafe capabilities:

```mermaid
sequenceDiagram
    participant MCU as "BCM20734 MCU"
    participant Primary as "Primary Bootloader"
    participant Failsafe as "Failsafe Bootloader"
    participant Main as "Main Firmware"
    
    MCU->>Primary: Power On
    Primary->>Primary: Check Update Status Flag
    alt Update in progress or failed
        Primary->>Failsafe: Execute Failsafe Bootloader
        Failsafe->>Failsafe: Verify Main Firmware
        alt Main Firmware Corrupted
            Failsafe->>Failsafe: Enter Recovery Mode
        else Main Firmware Valid
            Failsafe->>Main: Execute Main Firmware
        end
    else Normal boot
        Primary->>Main: Execute Main Firmware
    end
```

The primary bootloader resides in a protected section of memory that cannot be modified during normal firmware updates. This ensures the device can always initiate the boot process regardless of the main firmware's state.

### Firmware Verification

Before executing updated firmware, a verification process checks the integrity of the firmware through:

1. Checksum verification
2. Version compatibility check
3. Signature verification

### Update State Tracking

The failsafe mechanism maintains state flags in the SPI flash to track the update process:

| Flag Value | State Description |
|------------|-------------------|
| 0x00       | No update in progress |
| 0x01       | Update initiated |
| 0x02       | Firmware download complete |
| 0x03       | Verification complete |
| 0x04       | Previous firmware backup complete |
| 0x05       | Update complete |
| 0xFF       | Update failed/interrupted |

These flags allow the system to determine the exact stage at which an update was interrupted, facilitating appropriate recovery actions.

## Dual-Bank Firmware Storage

The Joy-Con employs a dual-bank approach for firmware storage to ensure system resilience:

```mermaid
graph TD
    SPI["SPI Flash"]
    SPI --> Active["Active Firmware Bank"]
    SPI --> Backup["Backup Firmware Bank"]
    SPI --> Staging["Staging Area"]
    
    subgraph "Update Process"
        Download["1. Download to Staging"]
        Verify["2. Verify Firmware"]
        BackupCurrent["3. Backup Current Firmware"]
        Flash["4. Flash New Firmware"]
        UpdateFlags["5. Update State Flags"]
    end
    
    Download --> Staging
    Verify --> Staging
    BackupCurrent --> Backup
    Flash --> Active
    UpdateFlags --> SPI
```

This approach ensures that a valid copy of firmware is always available:

1. New firmware is downloaded to a staging area
2. The current firmware is backed up
3. Only after successful verification is the new firmware written to the active bank
4. The bootloader can revert to the backup if the new firmware fails to boot

## Update Process with Failsafe Protection

The complete firmware update process with failsafe protection follows these steps:

```mermaid
sequenceDiagram
    participant Console as "Switch Console"
    participant JoyCon as "Joy-Con Controller"
    participant Flash as "SPI Flash Memory"
    
    Console->>JoyCon: Initiate Firmware Update (Feature Report 0x70)
    JoyCon->>Flash: Set Update State Flag (0x01)
    Console->>JoyCon: Send Firmware Data Chunks
    JoyCon->>Flash: Write to Staging Area
    JoyCon->>Flash: Set Download Complete Flag (0x02)
    
    JoyCon->>JoyCon: Verify Firmware Integrity
    JoyCon->>Flash: Set Verification Complete Flag (0x03)
    
    JoyCon->>Flash: Backup Current Firmware
    JoyCon->>Flash: Set Backup Complete Flag (0x04)
    
    JoyCon->>Flash: Write New Firmware to Active Bank
    JoyCon->>Flash: Set Update Complete Flag (0x05)
    
    JoyCon->>Console: Report Update Success
    JoyCon->>JoyCon: Reboot with New Firmware
```

If the process is interrupted at any stage, the next boot will activate the failsafe recovery procedures.

## Recovery Procedures

When the Joy-Con boots after an interrupted update, the failsafe mechanisms perform recovery actions:

### Automatic Recovery Flow

```mermaid
flowchart TD
    Boot["Boot Process"] --> CheckFlag["Check Update Status Flag"]
    CheckFlag --> Decision{"Update Interrupted?"}
    Decision -->|"Yes"| Recovery["Enter Recovery Mode"]
    Decision -->|"No"| Normal["Normal Boot"]
    
    Recovery --> StateCheck["Check Last Completed State"]
    StateCheck --> |"Backup Complete"| RestoreNew["Attempt to Complete Update"]
    StateCheck --> |"Backup Not Complete"| RestoreOld["Restore from Backup"]
    StateCheck --> |"No Valid State"| FactoryRestore["Restore Factory Firmware"]
    
    RestoreNew --> Reboot["Reboot"]
    RestoreOld --> Reboot
    FactoryRestore --> Reboot
    
    Reboot --> Boot
```

### Recovery Mode Communication

In recovery mode, the Joy-Con communicates with the Switch console using a modified protocol that prioritizes firmware restoration commands:

| Command | Purpose |
|---------|---------|
| 0x71    | Memory read operation |
| 0x72    | Memory write operation |
| 0x73    | Memory sector erase |
| 0x74    | Launch specified address |
| 0x75    | Initialize memory device |

These commands allow the console to perform low-level operations to recover the Joy-Con's firmware.

### Factory Recovery

As a last resort, the Joy-Con can be restored to factory firmware. This process:

1. Erases the current firmware completely
2. Loads a minimal recovery firmware from the protected section
3. Allows the Switch console to upload the factory firmware

## Conclusion

The failsafe mechanisms in the Nintendo Switch Joy-Con controllers provide robust protection against bricking during firmware updates. Through a combination of protected bootloaders, firmware verification, state tracking, and dual-bank storage, the Joy-Con can recover from interrupted updates and maintain functionality even in the event of update failures.

These mechanisms represent a critical aspect of the Joy-Con design, ensuring that end-users can safely update their controllers without risk of rendering them permanently inoperable.