<!-- source: DeepWiki mcp.deepwiki.com · repo dekuNukem/Nintendo_Switch_Reverse_Engineering · extra page HID Subcommands · fetched 2026-11-16 -->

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

