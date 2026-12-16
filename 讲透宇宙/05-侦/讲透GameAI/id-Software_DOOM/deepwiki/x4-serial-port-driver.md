<!-- source: DeepWiki mcp.deepwiki.com · repo id-Software/DOOM · extra page Serial Port Driver · fetched 2026-11-12 -->

# Serial Port Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sersrc/PORT.C
- sersrc/SERSETUP.H

</details>



## Introduction

The Serial Port Driver is a low-level component of DOOM's networking system that enables direct communication through the computer's serial port. It handles hardware detection, port initialization, data transmission, and interrupt-based I/O operations for multiplayer gameplay over serial connections or modems. This driver sits beneath the higher-level serial connection setup layer (see [Serial Connection Setup](#2.1.2)) and provides the fundamental communication capabilities required for DOOM's serial networking.

Sources: [sersrc/PORT.C:1-6](), [sersrc/SERSETUP.H:1-12]()

## Architecture Overview

The Serial Port Driver is designed around interrupt-driven I/O, supporting both 8250 and 16550 UART (Universal Asynchronous Receiver-Transmitter) chips commonly found in DOS-era PCs. The system uses circular buffer queues to manage incoming and outgoing data, with interrupt service routines handling the actual data transfer between these queues and the hardware.

### Serial Port Driver Architecture

```mermaid
flowchart TD
    subgraph "Higher Layers"
        SerialSetup["SERSETUP.C"]
        DoomNet["DOOMNET.C"]
    end

    subgraph "Serial Port Driver"
        InitPort["InitPort()"]
        GetUart["GetUart()"]
        ShutdownPort["ShutdownPort()"]
        
        subgraph "Data Queues"
            inque["inque (Input Queue)"]
            outque["outque (Output Queue)"]
            read_byte["read_byte()"]
            write_byte["write_byte()"]
        end
        
        subgraph "Interrupt Handlers"
            ISR_8250["isr_8250()"]
            ISR_16550["isr_16550()"]
            jump_start["jump_start()"]
        end
    end
    
    subgraph "Hardware"
        UART["UART (8250/16550)"]
        IRQ["IRQ Line"]
    end
    
    SerialSetup --> InitPort
    SerialSetup --> ShutdownPort
    DoomNet --> read_byte
    DoomNet --> write_byte
    
    InitPort --> GetUart
    InitPort --> ISR_8250
    InitPort --> ISR_16550
    
    read_byte --> inque
    write_byte --> outque
    outque --> jump_start
    
    ISR_8250 --> UART
    ISR_16550 --> UART
    UART --> ISR_8250
    UART --> ISR_16550
    IRQ --> ISR_8250
    IRQ --> ISR_16550
    
    jump_start --> UART
```

Sources: [sersrc/PORT.C:11-33](), [sersrc/SERSETUP.H:82-96]()

## Data Structures

### Queue System

The driver uses circular buffer queues to manage data. These are defined in the `que_t` structure:

```mermaid
classDiagram
    class que_t {
        +long head
        +long tail
        +unsigned char data[QUESIZE]
    }
    
    class "Global Variables" {
        +que_t inque
        +que_t outque
        +int uart
        +enum uart_type
        +int irq
        +int modem_status
        +int line_status
        +void interrupt (*oldirqvect)(void)
        +int irqintnum
        +int comport
        +int baudbits
    }
```

The queues operate on a simple principle:
- Data is added at the `head` position
- Data is removed from the `tail` position
- When `head` > `tail`, there is data available
- The queue can hold up to `QUESIZE` (2048) bytes

Sources: [sersrc/SERSETUP.H:84-90](), [sersrc/PORT.C:17-33]()

## Hardware Detection and Configuration

### UART Detection

The driver detects the type of UART (8250 or 16550) and its I/O address and IRQ through the `GetUart()` function. It handles both ISA and MCA bus architectures and supports custom port and IRQ specifications through command-line parameters.

```mermaid
flowchart TD
    Start["`GetUart() begins`"] --> CommandLine["`Check for -com parameters`"]
    CommandLine --> CheckBIOS["`Query BIOS for system type`"]
    CheckBIOS --> BIOSCheck{"`BIOS query successful?`"}
    BIOSCheck -- Yes --> SystemCheck{"`MCA system?`"}
    BIOSCheck -- No --> UseISA["`Use ISA defaults`"]
    SystemCheck -- Yes --> UseMCA["`Use MCA port/IRQ values`"]
    SystemCheck -- No --> UseISA
    UseISA --> CustomParams["`Check for custom -port/-irq parameters`"]
    UseMCA --> CustomParams
    CustomParams --> End["`Return with uart and irq values set`"]
```

Sources: [sersrc/PORT.C:35-90]()

### Port Initialization

The `InitPort()` function configures the serial port hardware for communication:

1. Calls `GetUart()` to determine the UART address and IRQ
2. Disables UART interrupts during setup
3. Sets the baud rate, line configuration (No parity, 8 data bits, 1 stop bit)
4. Configures the modem control register (sets DTR, RTS, and OUT2)
5. Detects if the UART is a 16550 type (with FIFO capabilities)
6. Clears any pending UART events
7. Hooks the appropriate interrupt vector based on UART type
8. Enables RX and TX interrupts at the UART level
9. Enables interrupts through the interrupt controller

Sources: [sersrc/PORT.C:92-222](), [sersrc/SERSETUP.H:23-81]()

## Interrupt Service Routines

The driver implements two different interrupt service routines (ISRs) depending on the detected UART type:

### ISR Handling Process

```mermaid
flowchart TD
    Interrupt["`Hardware Interrupt Triggered`"] --> ISRType{"`UART Type?`"}
    ISRType -- 8250 --> ISR8250["`isr_8250() called`"]
    ISRType -- 16550 --> ISR16550["`isr_16550() called`"]
    
    ISR8250 --> CheckIIR8250["`Check Interrupt ID Register`"]
    ISR16550 --> CheckIIR16550["`Check Interrupt ID Register`"]
    
    CheckIIR8250 --> InterruptType8250{"`Interrupt Type?`"}
    CheckIIR16550 --> InterruptType16550{"`Interrupt Type?`"}
    
    InterruptType8250 -- Transmit --> TX8250["`Process one byte for transmission`"]
    InterruptType8250 -- Receive --> RX8250["`Process one received byte`"]
    InterruptType8250 -- Other --> Other8250["`Handle other interrupt types`"]
    InterruptType8250 -- Done --> EOI8250["`Send EOI, return from interrupt`"]
    
    InterruptType16550 -- Transmit --> TX16550["`Process up to 16 bytes for transmission`"]
    InterruptType16550 -- Receive --> RX16550["`Process all available received bytes`"]
    InterruptType16550 -- Other --> Other16550["`Handle other interrupt types`"]
    InterruptType16550 -- Done --> EOI16550["`Send EOI, return from interrupt`"]
    
    TX8250 --> CheckIIR8250
    RX8250 --> CheckIIR8250
    Other8250 --> CheckIIR8250
    
    TX16550 --> CheckIIR16550
    RX16550 --> CheckIIR16550
    Other16550 --> CheckIIR16550
```

The main differences between the two ISRs:
- `isr_8250()` processes one byte at a time
- `isr_16550()` takes advantage of the 16550's FIFO capabilities:
  - Transmits up to 16 bytes at once
  - Receives multiple bytes until the FIFO is empty

Sources: [sersrc/PORT.C:277-404]()

## Data Flow

### Reading and Writing Data

The driver provides two main functions for interacting with the data queues:

1. `read_byte()`: Reads a byte from the input queue if available
2. `write_byte()`: Writes a byte to the output queue

```mermaid
sequenceDiagram
    participant HigherLayer as "Higher Layers"
    participant Queues as "Data Queues"
    participant ISR as "Interrupt Handlers"
    participant HW as "UART Hardware"
    
    Note over HigherLayer,HW: Receiving Data
    HW->>ISR: Hardware interrupt (RX data ready)
    ISR->>Queues: Add received byte to inque
    HigherLayer->>Queues: Call read_byte()
    Queues->>HigherLayer: Return data from inque
    
    Note over HigherLayer,HW: Sending Data
    HigherLayer->>Queues: Call write_byte(data)
    Queues->>Queues: Add data to outque
    HigherLayer->>ISR: Call jump_start() if needed
    ISR->>HW: Write first byte to UART
    HW->>ISR: Hardware interrupt (TX register empty)
    ISR->>Queues: Get next byte from outque
    ISR->>HW: Write next byte to UART
```

The `jump_start()` function is needed to initiate transmission by sending the first byte. After that, the interrupt-driven system takes over, with each completed transmission triggering an interrupt that processes the next byte.

Sources: [sersrc/PORT.C:254-426]()

## Port Shutdown

When serial communication is no longer needed, the `ShutdownPort()` function:

1. Disables UART interrupts
2. Clears modem control signals
3. Empties the receive buffer
4. Restores the original interrupt vector
5. Resets the serial port to default settings (9600 baud, no parity, 8 data bits, 1 stop bit)

Sources: [sersrc/PORT.C:223-253]()

## UART Register Map

The driver interacts with the UART through a set of registers at specific offsets from the base I/O address. The key registers and their functions are:

| Register Name | Offset | Purpose |
|---------------|--------|---------|
| Transmit Holding Register | 0x00 | Holds data to be transmitted |
| Receive Buffer Register | 0x00 | Contains received data |
| Interrupt Enable Register | 0x01 | Controls which conditions generate interrupts |
| Interrupt ID Register | 0x02 | Identifies which interrupt occurred |
| FIFO Control Register | 0x02 | Controls FIFO behavior (16550 only) |
| Line Control Register | 0x03 | Sets data format (bits, parity, stop bits) |
| Modem Control Register | 0x04 | Controls modem signals (RTS, DTR, etc.) |
| Line Status Register | 0x05 | Indicates transmit/receive status |
| Modem Status Register | 0x06 | Indicates modem signal states |

Sources: [sersrc/SERSETUP.H:23-80]()

## Command Line Parameters

The Serial Port Driver supports several command-line parameters for customization:

| Parameter | Purpose |
|-----------|---------|
| `-com2`, `-com3`, `-com4` | Selects which COM port to use (default is COM1) |
| `-port <address>` | Specifies a custom I/O port address (in hex, e.g., `-port 0x3f8`) |
| `-irq <number>` | Specifies a custom IRQ number |
| `-8250` | Forces the driver to use 8250 UART mode even if a 16550 is detected |

Sources: [sersrc/PORT.C:42-87](), [sersrc/PORT.C:139-159]()

## Integration with Higher Layers

The Serial Port Driver is used by higher-level components in the DOOM networking architecture:

```mermaid
flowchart TD
    DOOM["DOOM Game"] --> DoomNet["DOOMNET.C - Network Interface"]
    DoomNet --> SerSetup["SERSETUP.C - Connection Setup"]
    SerSetup --> SerPort["PORT.C - Serial Port Driver"]
    SerPort --> Hardware["PC Serial Hardware"]
    
    subgraph "This Document's Scope"
        SerPort
    end
```

The driver provides the low-level foundation for serial communication, while the higher layers handle connection establishment, network protocol, and game integration.

Sources: [sersrc/PORT.C:1-6]()

---

