<!-- source: DeepWiki mcp.deepwiki.com · repo dekuNukem/Nintendo_Switch_Reverse_Engineering · extra page Input, Output, and Feature Reports · fetched 2026-11-16 -->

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

