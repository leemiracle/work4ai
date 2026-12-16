<!-- source: DeepWiki mcp.deepwiki.com · repo dekuNukem/Nintendo_Switch_Reverse_Engineering · extra page USB HID Implementation · fetched 2026-11-16 -->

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

