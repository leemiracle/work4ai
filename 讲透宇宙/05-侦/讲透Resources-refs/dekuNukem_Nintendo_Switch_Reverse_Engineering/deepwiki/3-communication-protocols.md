<!-- source: DeepWiki mcp.deepwiki.com · repo dekuNukem/Nintendo_Switch_Reverse_Engineering · page 3 Communication Protocols · fetched 2026-11-16 -->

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

