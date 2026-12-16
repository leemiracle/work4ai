<!-- source: DeepWiki mcp.deepwiki.com · repo dekuNukem/Nintendo_Switch_Reverse_Engineering · page 2 Hardware Architecture · fetched 2026-11-16 -->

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

