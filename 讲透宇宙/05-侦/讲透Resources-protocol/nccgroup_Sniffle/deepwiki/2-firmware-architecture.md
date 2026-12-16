<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/Sniffle · page 2 Firmware Architecture · fetched 2026-11-16 -->

# Firmware Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/CommandTask.c](fw/CommandTask.c)
- [fw/CommandTask.h](fw/CommandTask.h)
- [fw/PacketTask.c](fw/PacketTask.c)
- [fw/PacketTask.h](fw/PacketTask.h)
- [fw/RadioTask.c](fw/RadioTask.c)
- [fw/RadioTask.h](fw/RadioTask.h)
- [fw/RadioWrapper.c](fw/RadioWrapper.c)
- [fw/RadioWrapper.h](fw/RadioWrapper.h)
- [fw/debug.c](fw/debug.c)
- [fw/debug.h](fw/debug.h)
- [fw/messenger.h](fw/messenger.h)

</details>



The Sniffle firmware is the embedded software that runs on TI CC1352/CC26x2 radio hardware, enabling it to operate as a versatile Bluetooth Low Energy sniffer. This document explains the architecture and design of this firmware, detailing how its components work together to capture, process, and transmit BLE packets. For information about the host-side Python software that interfaces with this firmware, see [Python Client Architecture](#3).

## Overview of Firmware Components

The Sniffle firmware is organized around several concurrent tasks running on the TI-RTOS (Real-Time Operating System). These components work together to provide a flexible system that can passively monitor BLE traffic, actively follow connections, and even participate in BLE communications.

```mermaid
graph TD
    subgraph "Core Components"
        RadioTask["RadioTask"]
        RadioWrapper["RadioWrapper"]
        CommandTask["CommandTask"]
        PacketTask["PacketTask"]
    end
    
    subgraph "Supporting Components"
        Messenger["messenger"]
        Debug["debug"]
        TXQueue["TXQueue"]
        AuxScheduler["AuxAdvScheduler"]
        DelayTrigger["DelayHopTrigger"]
    end
    
    subgraph "Interfaces"
        Host["Host Computer (UART)"]
        Radio["Radio Hardware"]
    end
    
    Host -->|"Commands"| CommandTask
    CommandTask -->|"Configure"| RadioTask
    RadioTask -->|"Control"| RadioWrapper
    RadioWrapper -->|"Low-level API"| Radio
    Radio -->|"RF Events"| RadioWrapper
    RadioWrapper -->|"Frame Callbacks"| RadioTask
    RadioTask -->|"Packet Data"| PacketTask
    PacketTask -->|"Formatted Data"| Messenger
    Messenger -->|"UART Transmission"| Host
    
    RadioTask -->|"Trigger Delayed Hops"| DelayTrigger
    RadioTask -->|"Schedule Aux Adv"| AuxScheduler
    RadioTask -->|"Debug Messages"| Debug
    Debug -->|"Logging"| PacketTask
    RadioTask -->|"TX Data"| TXQueue
```

Sources: [fw/RadioTask.c](), [fw/RadioWrapper.c](), [fw/CommandTask.c](), [fw/PacketTask.c]()

## Core Components

### RadioTask

The RadioTask ([fw/RadioTask.c](), [fw/RadioTask.h]()) is the central component of the firmware, responsible for managing the BLE radio operations. It implements a state machine that controls radio behavior and processes BLE packets.

#### RadioTask State Machine

```mermaid
stateDiagram-v2
    [*] --> STATIC: Initialize
    
    STATIC --> ADVERT_SEEK: Track advertisements
    ADVERT_SEEK --> ADVERT_HOP: Found advertisements
    ADVERT_HOP --> DATA: Connection established
    
    STATIC --> DATA: Follow connection
    DATA --> STATIC: Connection ended
    
    STATIC --> PAUSED: Pause
    PAUSED --> STATIC: Resume
    
    STATIC --> INITIATING: Initiate connection
    INITIATING --> CENTRAL: Connection established
    CENTRAL --> STATIC: Connection ended
    
    STATIC --> ADVERTISING: Legacy advertising
    ADVERTISING --> PERIPHERAL: Connection received
    ADVERTISING --> STATIC: Stop advertising
    
    STATIC --> ADVERTISING_EXT: Extended advertising
    ADVERTISING_EXT --> PERIPHERAL: Connection received
    ADVERTISING_EXT --> STATIC: Stop advertising
    
    STATIC --> PERIPHERAL: Accept connection
    PERIPHERAL --> STATIC: Connection ended
    
    STATIC --> SCANNING: Scan for devices
    SCANNING --> STATIC: Stop scanning
```

Sources: [fw/RadioTask.c:47-60](), [fw/RadioTask.c:342-589]()

The RadioTask operates in different states defined by the `SnifferState` enum:

- **STATIC**: Passive sniffing on a fixed channel
- **ADVERT_SEEK**: Identify an advertiser to follow
- **ADVERT_HOP**: Track advertisements across channels
- **DATA**: Follow an established BLE connection
- **PAUSED**: Temporarily paused
- **INITIATING**: Actively establishing a connection
- **CENTRAL**: Acting as a BLE central device
- **PERIPHERAL**: Acting as a BLE peripheral device
- **ADVERTISING**: Broadcasting as a BLE device
- **SCANNING**: Actively scanning for BLE devices
- **ADVERTISING_EXT**: Extended advertising (BLE 5.0+)

The main task loop in `radioTaskFunction()` executes different operations based on the current state, configuring the radio appropriately and processing received packets.

### RadioWrapper

The RadioWrapper ([fw/RadioWrapper.c](), [fw/RadioWrapper.h]()) provides an abstraction layer between the RadioTask and the hardware. It encapsulates the complexity of configuring and controlling the TI radio hardware through the RF driver.

Key functions include:

- `RadioWrapper_init()`: Initialize radio hardware
- `RadioWrapper_recvFrames()`: Configure radio to receive packets on a specific channel
- `RadioWrapper_recvAdv3()`: Receive advertisements across channels 37, 38, 39
- `RadioWrapper_scan()`: Perform active scanning
- `RadioWrapper_central()`: Operate as a BLE central device
- `RadioWrapper_peripheral()`: Operate as a BLE peripheral device
- `RadioWrapper_advertise3()`: Advertise on all primary advertising channels

The RadioWrapper uses callback mechanisms to route received packets back to the RadioTask.

Sources: [fw/RadioWrapper.c:62-149](), [fw/RadioWrapper.h:10-120]()

### CommandTask

The CommandTask ([fw/CommandTask.c](), [fw/CommandTask.h]()) receives and processes commands from the host computer via the UART interface.

#### Command Processing Flow

```mermaid
sequenceDiagram
    participant Host as "Host Computer"
    participant Messenger as "messenger"
    participant Command as "CommandTask"
    participant Radio as "RadioTask"
    
    Host->>Messenger: Send command bytes
    Messenger->>Command: messenger_recv()
    note right of Command: Decode command opcode
    
    alt COMMAND_SETCHANAAPHY
        Command->>Radio: setChanAAPHYCRCI()
    else COMMAND_ADVHOP
        Command->>Radio: advHopSeekMode()
    else COMMAND_FOLLOW
        Command->>Radio: setFollowConnections()
    else COMMAND_TRANSMIT
        Command->>TXQueue: TXQueue_insert()
    else COMMAND_CONNECT
        Command->>Radio: initiateConn()
    else Other commands
        Command->>Radio: Various configuration functions
    end
    
    Radio->>Host: Status response (via PacketTask)
```

Sources: [fw/CommandTask.c:59-221](), [fw/CommandTask.h:13-36]()

The CommandTask supports numerous commands including:
- Setting radio parameters (channel, access address, PHY mode)
- Configuring packet filtering
- Controlling connection following
- Initiating connections
- Transmitting BLE packets
- Configuring advertising and scanning

### PacketTask

The PacketTask ([fw/PacketTask.c](), [fw/PacketTask.h]()) processes received BLE packets, applies filters, and transmits them to the host computer.

#### Packet Processing Flow

```mermaid
graph TD
    RadioHardware["Radio Hardware"] -->|"Raw Signal"| RadioWrapper
    RadioWrapper -->|"BLE_Frame"| RadioTask
    RadioTask -->|"indicatePacket()"| PacketFilter["Packet Filtering"]
    PacketFilter -->|"RSSI Filter"| CheckRSSI{"RSSI ≥ threshold?"}
    CheckRSSI -->|"No"| Discard["Discard Packet"]
    CheckRSSI -->|"Yes"| MACFilter["MAC Filter"]
    MACFilter -->|"If enabled"| CheckMAC{"MAC matches?"}
    CheckMAC -->|"No"| Discard
    CheckMAC -->|"Yes"| QueueCheck{"Queue full?"}
    QueueCheck -->|"Yes"| Discard
    QueueCheck -->|"No"| Queue["Queue Packet"]
    Queue -->|"Post semaphore"| ProcessTask["PacketTask Thread"]
    ProcessTask -->|"sendPacket()"| Format["Format Packet"]
    Format -->|"messenger_send()"| UART["Send to Host"]
```

Sources: [fw/PacketTask.c:192-260](), [fw/PacketTask.c:64-74]()

The PacketTask maintains a queue of packets to ensure efficient processing:

```c
// Queue implementation with atomic operations for thread safety
#define JANKY_QUEUE_SIZE 8u
#define JANKY_QUEUE_MASK (JANKY_QUEUE_SIZE - 1)

static uint8_t packet_buf[PACKET_SIZE*JANKY_QUEUE_SIZE];
static BLE_Frame s_frames[JANKY_QUEUE_SIZE];

static volatile atomic_uint queue_head; // insert here
static volatile atomic_uint queue_tail; // take out item from here
```

It also handles various special message types:
- BLE frames (normal packets)
- Debug messages
- Marker messages (for timing)
- State change notifications
- Measurement reports

## Connection Following

One of Sniffle's core features is the ability to follow BLE connections as they hop across data channels. This requires understanding and implementing the BLE channel selection algorithms.

### Connection Parameters

When following a connection, Sniffle tracks connection parameters in the `RadioConfig` structure:

```c
struct RadioConfig {
    uint64_t chanMap;
    uint32_t hopIntervalTicks;
    uint32_t connTimeoutTicks;
    uint16_t offset;
    uint16_t peripheralLatency;
    PHY_Mode phy;
    bool intervalCertain:1;
    bool chanMapCertain:1;
    bool winOffsetCertain:1;
};
```

Sources: [fw/RadioTask.h:92-102]()

These parameters are extracted from connection request packets and used to predict the timing and channel for each connection event.

### Channel Selection Algorithms

Sniffle implements both Channel Selection Algorithm #1 (legacy) and Channel Selection Algorithm #2 (introduced in BLE 5.0):

```c
static inline uint8_t getCurrChan()
{
    if (use_csa2)
        return csa2_computeChannel(connEventCount);
    else
        return mapping_table[curUnmapped];
}
```

Sources: [fw/RadioTask.c:222-229](), [fw/RadioTask.c:590-625]()

When a connection is established, Sniffle:
1. Detects the CONNECT_IND or AUX_CONNECT_REQ packet
2. Extracts connection parameters
3. Determines if CSA#1 or CSA#2 will be used
4. Starts following the connection by hopping to the appropriate channel for each connection event

## Supporting Components

### TXQueue

The TXQueue component manages packets to be transmitted when Sniffle is actively participating in a connection (as central or peripheral). It provides a queue that allows the host to enqueue packets for transmission.

Sources: [fw/RadioTask.c:24](), [fw/RadioTask.c:919-922]()

### AuxAdvScheduler

The AuxAdvScheduler handles scheduling for auxiliary advertising channels in BLE 5.0 extended advertising. This allows Sniffle to capture advertising data sent on data channels rather than just the primary advertising channels.

Sources: [fw/RadioTask.c:32](), [fw/RadioTask.c:360-370]()

### DelayHopTrigger

The DelayHopTrigger provides precise timing for channel hopping, which is critical for following advertisements and connections effectively.

Sources: [fw/RadioTask.c:30](), [fw/RadioTask.c:789-790]()

### Message Communication

The messenger component ([fw/messenger.h]()) provides communication between the firmware and host computer via UART. It defines message formats for:

| Message Type | ID | Description |
|--------------|---|-------------|
| MESSAGE_BLEFRAME | 0x10 | BLE packet frame |
| MESSAGE_DEBUG | 0x11 | Debug text message |
| MESSAGE_MARKER | 0x12 | Timing marker |
| MESSAGE_STATE | 0x13 | State change notification |
| MESSAGE_MEASURE | 0x14 | Measurement report |

Sources: [fw/messenger.h:12-18](), [fw/PacketTask.c:107-190]()

## BLE Frame Structure

The central data structure used throughout the firmware is the `BLE_Frame`, which represents a captured BLE packet:

```c
typedef struct
{
    uint32_t timestamp; // 4 MHz radio ticks
    uint16_t length:14;
    uint16_t crcError:1;
    uint16_t direction:1; // 0 is C->P, 1 is P->C
    uint16_t eventCtr;
    int8_t rssi;
    uint8_t channel:6;
    PHY_Mode phy:2;
    uint8_t *pData;
} BLE_Frame;
```

Sources: [fw/RadioWrapper.h:42-53]()

This structure contains all relevant metadata about a packet, including timing information, signal strength, channel, and PHY mode, as well as a pointer to the actual packet data.

## Initialization Sequence

When the firmware starts, the components are initialized in the following sequence:

1. RadioTask_init() - Configure the radio task
2. RadioWrapper_init() - Initialize the radio hardware
3. TXQueue_init() - Set up the transmission queue
4. PacketTask_init() - Initialize packet processing
   - Configure LED for packet activity indication
   - Initialize messenger (UART)
5. CommandTask_init() - Configure command processing

The tasks then run concurrently, communicating through function calls, callbacks, and message queues.

Sources: [fw/RadioTask.c:179-186](), [fw/RadioWrapper.c:62-88](), [fw/PacketTask.c:77-105](), [fw/CommandTask.c:47-56]()

## Summary

The Sniffle firmware architecture provides a flexible and capable platform for BLE packet capture and analysis. Its multi-task design allows it to efficiently handle radio operations, packet processing, and host communication concurrently. The RadioTask state machine enables various modes of operation, from passive sniffing to active participation in BLE communications, making Sniffle a versatile tool for BLE development and security research.

Sources: [fw/RadioTask.c](), [fw/RadioWrapper.c](), [fw/CommandTask.c](), [fw/PacketTask.c]()

---

