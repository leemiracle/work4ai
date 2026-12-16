<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/ubertooth · page 3 Firmware · fetched 2026-11-16 -->

# Firmware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [firmware/blinky/README](firmware/blinky/README)
- [firmware/blinky/blinky.c](firmware/blinky/blinky.c)
- [firmware/bluetooth_rxtx/bluetooth_le.c](firmware/bluetooth_rxtx/bluetooth_le.c)
- [firmware/bluetooth_rxtx/bluetooth_le.h](firmware/bluetooth_rxtx/bluetooth_le.h)
- [firmware/bluetooth_rxtx/bluetooth_rxtx.c](firmware/bluetooth_rxtx/bluetooth_rxtx.c)
- [firmware/bluetooth_rxtx/fault.c](firmware/bluetooth_rxtx/fault.c)
- [firmware/bluetooth_rxtx/le_phy.c](firmware/bluetooth_rxtx/le_phy.c)
- [firmware/bluetooth_rxtx/ubertooth_usb.c](firmware/bluetooth_rxtx/ubertooth_usb.c)
- [firmware/bluetooth_rxtx/ubertooth_usb.h](firmware/bluetooth_rxtx/ubertooth_usb.h)
- [firmware/common/cc2400.h](firmware/common/cc2400.h)
- [firmware/common/lpc17.h](firmware/common/lpc17.h)
- [firmware/common/types.h](firmware/common/types.h)
- [firmware/common/ubertooth.c](firmware/common/ubertooth.c)
- [firmware/common/ubertooth.h](firmware/common/ubertooth.h)
- [firmware/common/usb_serial.c](firmware/common/usb_serial.c)
- [host/libubertooth/src/ubertooth_control.c](host/libubertooth/src/ubertooth_control.c)
- [host/libubertooth/src/ubertooth_control.h](host/libubertooth/src/ubertooth_control.h)
- [host/libubertooth/src/ubertooth_interface.h](host/libubertooth/src/ubertooth_interface.h)
- [host/ubertooth-tools/src/ubertooth-util.c](host/ubertooth-tools/src/ubertooth-util.c)

</details>



## Purpose and Scope

This document covers the embedded software that runs on Ubertooth devices. The firmware layer provides the core functionality for Bluetooth monitoring, analysis, and transmission capabilities. It handles hardware initialization, radio control, USB communication with host software, and various operational modes.

For information about the host software that communicates with this firmware, see [Host Software](#4). For hardware-specific details, see [Hardware](#2).

## Firmware Architecture

The Ubertooth firmware is organized into several key components that work together to provide Bluetooth functionality:

```mermaid
graph TB
    subgraph "Firmware Components"
        MAIN["bluetooth_rxtx.c<br/>Main Bluetooth Firmware"]
        VRH["vendor_request_handler<br/>USB Command Processing"]
        COMMON["ubertooth.c<br/>Common Hardware Control"]
        USB["ubertooth_usb.c<br/>USB Communication"]
        LE["le_phy.c<br/>Bluetooth LE PHY Layer"]
        BLE["bluetooth_le.c<br/>Bluetooth LE Protocol"]
    end
    
    subgraph "Hardware Interface"
        CC2400["CC2400 Radio Control"]
        DMA["DMA Interrupt Handlers"]
        TIMERS["Timer Interrupts"]
        GPIO["GPIO Control"]
    end
    
    subgraph "Host Communication"
        HOSTCMD["Host Commands"]
        USBDATA["USB Data Transfer"]
    end
    
    HOSTCMD --> VRH
    VRH --> MAIN
    MAIN --> USB
    USB --> USBDATA
    
    MAIN --> CC2400
    MAIN --> DMA
    MAIN --> TIMERS
    
    COMMON --> CC2400
    COMMON --> GPIO
    
    LE --> DMA
    BLE --> LE
    
    style MAIN fill:#f9f,stroke:#333,stroke-width:2px
    style VRH fill:#bbf,stroke:#333,stroke-width:2px
```

**Core Firmware Architecture**

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:1-2000](), [firmware/common/ubertooth.c:1-676](), [firmware/bluetooth_rxtx/ubertooth_usb.c:1-400]()

## Main Bluetooth Firmware

The primary firmware is implemented in `bluetooth_rxtx.c`, which serves as the main operational core for Bluetooth functionality. This firmware provides multiple operational modes and handles the complex state management required for Bluetooth monitoring and transmission.

### Operational Modes

The firmware supports various operational modes defined in the `operating_modes` enum:

| Mode | Constant | Purpose |
|------|----------|---------|
| Idle | `MODE_IDLE` | Default state, low power |
| RX Symbols | `MODE_RX_SYMBOLS` | Basic symbol reception |
| BT Follow | `MODE_BT_FOLLOW` | Follow Bluetooth connections |
| BT Follow LE | `MODE_BT_FOLLOW_LE` | Follow Bluetooth LE connections |
| Spectrum Analysis | `MODE_SPECAN` | Spectrum analyzer mode |
| Range Test | `MODE_RANGE_TEST` | RF range testing |

### Vendor Request Handler

The central command processing occurs in the `vendor_request_handler` function, which processes USB control requests from the host:

```mermaid
graph LR
    HOST["Host Application"] --> USBCTRL["USB Control Transfer"]
    USBCTRL --> VRH["vendor_request_handler()"]
    VRH --> MODE["Mode State Machine"]
    VRH --> CC2400["CC2400 Configuration"]
    VRH --> RESP["Response Data"]
    RESP --> HOST
    
    subgraph "Command Types"
        PING["UBERTOOTH_PING"]
        RXSYM["UBERTOOTH_RX_SYMBOLS"]
        BTLE["UBERTOOTH_BTLE_SNIFFING"]
        CHAN["UBERTOOTH_SET_CHANNEL"]
        LED["LED Controls"]
    end
    
    VRH --> PING
    VRH --> RXSYM
    VRH --> BTLE
    VRH --> CHAN
    VRH --> LED
```

**Vendor Request Processing Flow**

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:190-737]()

### Interrupt Handlers

The firmware uses several interrupt handlers for real-time operation:

- **`TIMER0_IRQHandler`**: Updates the master clock (`clkn`) and manages frequency hopping timing
- **`DMA_IRQHandler`**: Handles data reception from the CC2400 via DMA transfers  
- **`EINT3_IRQHandler`**: Processes carrier sense triggers from the CC2400

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:740-823](), [firmware/bluetooth_rxtx/bluetooth_rxtx.c:845-903]()

### Bluetooth LE Support

Bluetooth LE functionality is implemented across multiple files with specialized handling for LE physical layer operations:

```mermaid
graph TB
    subgraph "LE Packet Processing"
        LEDMA["le_DMA_IRQHandler()"]
        BUFF["LE Buffer Pool"]
        QUEUE["Packet Queue"]
        PROC["packet_handler()"]
    end
    
    subgraph "LE Connection Tracking"
        CONN["le_conn_t Structure"]
        EVENT["Connection Events"]
        HOP["Channel Hopping"]
        ANCHOR["Anchor Points"]
    end
    
    LEDMA --> BUFF
    BUFF --> QUEUE
    QUEUE --> PROC
    
    PROC --> CONN
    CONN --> EVENT
    EVENT --> HOP
    EVENT --> ANCHOR
    
    style LEDMA fill:#f9f,stroke:#333,stroke-width:2px
```

**Bluetooth LE Processing Architecture**

Sources: [firmware/bluetooth_rxtx/le_phy.c:300-400](), [firmware/bluetooth_rxtx/bluetooth_le.c:1-243]()

## Common Firmware Components

The `ubertooth.c` file provides shared functionality used across all firmware variants:

### Hardware Initialization

Core initialization functions set up the microcontroller and radio:

- **`ubertooth_init()`**: Main initialization sequence
- **`gpio_init()`**: Configure GPIO pins for different hardware variants
- **`cc2400_init()`**: Initialize the CC2400 radio transceiver
- **`clock_start()`**: Configure and start the main 16MHz oscillator from CC2400

### CC2400 Radio Interface

The firmware provides a complete SPI interface to the CC2400 radio:

- **`cc2400_spi()`**: Bit-banged SPI communication
- **`cc2400_get()`** / **`cc2400_set()`**: Register read/write operations  
- **`cc2400_strobe()`**: Send command strobes to the radio
- **`cc2400_tune_rx()`** / **`cc2400_tune_tx()`**: Frequency tuning

Sources: [firmware/common/ubertooth.c:155-676]()

### Hardware Abstraction

The firmware abstracts hardware differences between Ubertooth variants (Zero, One, TC13Badge) through conditional compilation and pin definitions in `ubertooth.h`:

```mermaid
graph LR
    subgraph "Hardware Variants"
        UB0["UBERTOOTH_ZERO"]
        UB1["UBERTOOTH_ONE"] 
        TC13["TC13BADGE"]
    end
    
    subgraph "Pin Definitions"
        LED["LED Controls"]
        SPI["SPI Pins"]
        CC["CC2400 Control"]
        PA["Power Amplifier"]
    end
    
    UB0 --> LED
    UB1 --> LED
    TC13 --> LED
    
    UB0 --> SPI
    UB1 --> SPI
    TC13 --> SPI
    
    UB1 --> PA
```

**Hardware Variant Support**

Sources: [firmware/common/ubertooth.h:60-281]()

## USB Communication Interface

The USB interface, implemented in `ubertooth_usb.c`, provides the communication bridge between firmware and host software:

### USB Packet Structure

Data is exchanged using the `usb_pkt_rx` structure defined in the interface:

```c
typedef struct {
    uint8_t  pkt_type;      // BR_PACKET, LE_PACKET, etc.
    uint8_t  status;        // DMA_OVERFLOW, CS_TRIGGER, etc.
    uint8_t  channel;       // Physical channel
    uint8_t  clkn_high;     // High bits of clock
    uint32_t clk100ns;      // Timestamp in 100ns units
    int8_t   rssi_max;      // Maximum RSSI observed
    int8_t   rssi_min;      // Minimum RSSI observed  
    int8_t   rssi_avg;      // Average RSSI
    uint8_t  rssi_count;    // Number of RSSI samples
    uint8_t  reserved[2];
    uint8_t  data[DMA_SIZE]; // Captured symbols/data
} usb_pkt_rx;
```

### USB Queue Management

The firmware implements a circular buffer queue for USB transfers:

- **`usb_queue_init()`**: Initialize the USB packet queue
- **`usb_enqueue()`**: Get a buffer for outgoing data
- **`dequeue()`**: Get the next packet to send to host

Sources: [firmware/bluetooth_rxtx/ubertooth_usb.c:270-400](), [host/libubertooth/src/ubertooth_interface.h:171-183]()

## Interface Commands

The firmware supports a comprehensive set of USB vendor commands for host control:

### Core Commands

| Command | Purpose |
|---------|---------|
| `UBERTOOTH_PING` | Test connectivity |
| `UBERTOOTH_STOP` | Stop current operation |
| `UBERTOOTH_RESET` | Reset device |
| `UBERTOOTH_GET_BOARD_ID` | Identify hardware variant |

### Radio Control Commands

| Command | Purpose |
|---------|---------|
| `UBERTOOTH_SET_CHANNEL` | Set RF channel |
| `UBERTOOTH_SET_PALEVEL` | Set power amplifier level |
| `UBERTOOTH_SPECAN` | Start spectrum analyzer |
| `UBERTOOTH_RX_SYMBOLS` | Start symbol reception |

### Bluetooth LE Commands

| Command | Purpose |
|---------|---------|
| `UBERTOOTH_BTLE_SNIFFING` | Start LE sniffing |
| `UBERTOOTH_SET_ACCESS_ADDRESS` | Set LE access address |
| `UBERTOOTH_BTLE_SET_TARGET` | Set target MAC address |

Sources: [host/libubertooth/src/ubertooth_interface.h:42-117]()

## Build System and Variants

The firmware build system supports multiple targets and configurations through Makefiles that handle:

- Cross-compilation for ARM Cortex-M3 (LPC175x)
- Hardware variant selection (`UBERTOOTH_ZERO`, `UBERTOOTH_ONE`, `TC13BADGE`)
- Conditional compilation for features like `TX_ENABLE`
- Dependency management for common components

For detailed build instructions, see [Firmware Build System](#3.4).

Sources: [firmware/bluetooth_rxtx/bluetooth_rxtx.c:43-44](), [firmware/common/ubertooth.h:60-68]()

---

