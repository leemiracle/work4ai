<!-- source: DeepWiki mcp.deepwiki.com · repo dekuNukem/Nintendo_Switch_Reverse_Engineering · page 6 Firmware & Memory · fetched 2026-11-16 -->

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

