<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/Sniffle · page 5 Developer Reference · fetched 2026-11-16 -->

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fw/RadioTask.c](fw/RadioTask.c)
- [fw/RadioTask.h](fw/RadioTask.h)
- [python_cli/sniffle/packet_decoder.py](python_cli/sniffle/packet_decoder.py)
- [python_cli/sniffle/pcap.py](python_cli/sniffle/pcap.py)
- [python_cli/sniffle/sniffer_state.py](python_cli/sniffle/sniffer_state.py)
- [python_cli/sniffle/sniffle_hw.py](python_cli/sniffle/sniffle_hw.py)

</details>



This document provides comprehensive technical information for developers who want to extend or modify the Sniffle Bluetooth Low Energy sniffer. It covers key APIs, interfaces, and design patterns used throughout the codebase. For user documentation and usage guides, please refer to the [Usage Guide](#4) section. For information on building the firmware from source, see [Building from Source](#5.1).

## System Architecture Overview

Before diving into development details, it's important to understand Sniffle's overall architecture from a developer's perspective. The following diagram illustrates the key interfaces and components developers will interact with:

```mermaid
classDiagram
    class RadioTask {
        +init()
        +reactToPDU()
        +setChanAAPHYCRCI()
        +setFollowConnections()
        +setAuxAdvEnabled()
    }
    
    class RadioWrapper {
        +init()
        +recvFrames()
        +recvAdv3()
        +advertise3()
        +scan()
    }
    
    class PacketTask {
        +indicatePacket()
    }
    
    class SniffleHW {
        +cmd_chan_aa_phy()
        +cmd_rssi()
        +cmd_mac()
        +cmd_follow()
        +recv_and_decode()
        +setup_sniffer()
    }
    
    class PacketDecoder {
        +PacketMessage
        +DPacketMessage
        +AdvertMessage
        +DataMessage
    }
    
    class PcapWriter {
        +write_packet()
        +write_packet_message()
    }
    
    RadioTask --> RadioWrapper : uses
    RadioTask --> PacketTask : sends packets to
    SniffleHW --> PacketDecoder : decodes using
    SniffleHW --> PcapWriter : writes to
    PacketTask --> "Serial/UART" : transmits to host
    "Serial/UART" --> SniffleHW : receives from device
```

Sources: [fw/RadioTask.c:1-590](), [python_cli/sniffle/sniffle_hw.py:1-557](), [python_cli/sniffle/packet_decoder.py:1-604]()

## Core Components and Interfaces

### Firmware Components

#### RadioTask

RadioTask is the central component of the firmware, managing BLE radio operations. It coordinates different operational modes like passive sniffing, connection following, and advertising.

Key interfaces:

```mermaid
flowchart LR
    subgraph "RadioTask API"
        RT_init["RadioTask_init()"]
        RT_react["reactToPDU()"]
        RT_setChan["setChanAAPHYCRCI()"]
        RT_setFollow["setFollowConnections()"]
        RT_setAux["setAuxAdvEnabled()"]
    end
    
    subgraph "State Management"
        RT_init --> State["State Machine\n(SnifferState enum)"]
        RT_react --> State
    end
    
    subgraph "External Components"
        State --> RadioWrapper["RadioWrapper\n(Radio hardware abstraction)"]
        State --> PacketTask["PacketTask\n(Packet processing)"]
        State --> TXQueue["TXQueue\n(Transmit queue)"]
        State --> AuxAdvScheduler["AuxAdvScheduler\n(Secondary adv timing)"]
    end
```

The RadioTask state machine operates in several modes defined in the `SnifferState` enum:

- STATIC: Fixed channel listening
- ADVERT_SEEK: Looking for advertisements
- ADVERT_HOP: Following advertisements on channels 37/38/39
- DATA: Following a BLE connection
- PAUSED: Temporarily suspended operation
- INITIATING: Establishing a connection as central
- CENTRAL: Connected as central device
- PERIPHERAL: Connected as peripheral device
- ADVERTISING: Sending advertisements
- SCANNING: Active scanning
- ADVERTISING_EXT: Sending extended advertisements

Sources: [fw/RadioTask.c:47-60](), [fw/RadioTask.h:7-110](), [python_cli/sniffle/sniffer_state.py:7-19]()

#### RadioWrapper

RadioWrapper provides an abstraction layer for TI's RF Core driver, allowing RadioTask to control radio operations without dealing with hardware-specific details. It handles:

- Packet reception and transmission
- Channel and PHY mode configuration
- Access address and CRC initialization

Sources: [fw/RadioTask.c:26-33](), [fw/RadioTask.h:13-14]()

#### PacketTask

PacketTask processes received BLE packets before sending them to the host computer. It applies filters, formats packet data, and queues it for transmission over UART.

Sources: [fw/RadioTask.c:30-31]()

### Python Client Components

#### SniffleHW

SniffleHW is the primary interface to the Sniffle hardware from Python. It sends commands to control the device and receives and processes packet data.

```mermaid
flowchart TD
    subgraph "SniffleHW Class"
        Init["__init__(serport, logger, timeout, baudrate)"]
        SendCmd["_send_cmd(cmd_byte_list)"]
        CmdMethods["Command Methods\ncmd_chan_aa_phy()\ncmd_rssi()\ncmd_mac()\ncmd_follow()\netc."]
        RecvMsg["_recv_msg(desync)"]
        RecvDecode["recv_and_decode(desync)"]
        SetupSniffer["setup_sniffer(mode, chan, targ_mac, ...)"]
    end
    
    Init --> SendCmd
    CmdMethods --> SendCmd
    RecvMsg --> RecvDecode
    SetupSniffer --> CmdMethods
    
    SendCmd --> Serial["Serial Communication"]
    Serial --> RecvMsg
    RecvDecode --> PacketDecode["Packet Decoding"]
```

The SniffleHW class provides methods for configuring the sniffer:

- Channel, PHY, and access address configuration
- RSSI filtering
- MAC address filtering
- Connection following
- Extended advertising support
- Encrypted connection parameter handling

Each configuration option corresponds to a command method (e.g., `cmd_chan_aa_phy()`, `cmd_rssi()`) that sends a specific command code to the hardware.

Sources: [python_cli/sniffle/sniffle_hw.py:101-557]()

#### Packet Decoder

The packet decoder consists of a hierarchy of classes that interpret raw BLE packets and provide meaningful representations:

```mermaid
classDiagram
    PacketMessage <|-- DPacketMessage
    DPacketMessage <|-- AdvertMessage
    DPacketMessage <|-- DataMessage
    AdvertMessage <|-- AdvaMessage
    AdvertMessage <|-- AdvExtIndMessage
    AdvaMessage <|-- AdvIndMessage
    AdvaMessage <|-- AdvNonconnIndMessage
    DataMessage <|-- LlControlMessage
    DataMessage <|-- LlDataMessage
    
    class PacketMessage {
        +ts
        +aa
        +rssi
        +chan
        +phy
        +body
        +data_dir
        +crc_err
        +event
    }
    
    class DPacketMessage {
        +decode()
        +str_decode()
    }
    
    class AdvertMessage {
        +ChSel
        +TxAdd
        +RxAdd
        +ad_length
    }
    
    class DataMessage {
        +NESN
        +SN
        +MD
        +data_length
    }
```

This hierarchical design allows for specialized handling of different packet types while sharing common functionality.

Sources: [python_cli/sniffle/packet_decoder.py:37-603]()

#### PCAP Writer

The PCAP writer enables saving captured BLE packets to PCAP files for analysis in Wireshark:

```mermaid
flowchart LR
    PcapBleWriter["PcapBleWriter Class"] --> write_header["write_header()"]
    PcapBleWriter --> write_packet["write_packet(ts_usec, aa, chan, ...)"]
    PcapBleWriter --> write_packet_message["write_packet_message(pkt)"]
    PcapBleWriter --> payload["payload(aa, packet, ...)"]
    
    write_packet_message --> write_packet
    write_packet --> payload
    payload --> PCAP["PCAP File Format"]
```

The PCAP writer handles the correct formatting of BLE packets according to the Wireshark BLE Link Layer dissector requirements.

Sources: [python_cli/sniffle/pcap.py:64-187]()

## Packet Processing Flow

Understanding the packet flow through the system is essential for developers who want to modify or extend Sniffle. The following diagram illustrates how BLE packets are captured, processed, and presented to the user:

```mermaid
sequenceDiagram
    participant Radio as "Radio Hardware"
    participant RW as "RadioWrapper"
    participant RT as "RadioTask"
    participant PT as "PacketTask"
    participant UART as "UART/Serial"
    participant SHW as "SniffleHW"
    participant PD as "PacketDecoder"
    participant PCAP as "PcapWriter"

    Radio->>RW: Raw RF signal
    RW->>RT: BLE_Frame
    RT->>RT: reactToPDU(frame)
    RT->>PT: indicatePacket(frame)
    PT->>UART: Base64 encoded packet
    UART->>SHW: Serial data
    SHW->>SHW: _recv_msg()
    SHW->>PD: Decode packet
    PD->>SHW: PacketMessage/DPacketMessage
    SHW->>PCAP: write_packet_message()
```

1. The radio hardware captures RF signals and passes them to RadioWrapper
2. RadioWrapper processes the signals into BLE_Frame structures and passes them to RadioTask
3. RadioTask updates its state based on the packet content via reactToPDU()
4. RadioTask sends the packet to PacketTask via indicatePacket()
5. PacketTask formats and base64-encodes the packet for transmission over UART
6. SniffleHW receives and decodes the base64 data
7. SniffleHW uses PacketDecoder to interpret the packet contents
8. The decoded packet can be displayed to the user or written to a PCAP file

Sources: [fw/RadioTask.c:641-890](), [python_cli/sniffle/sniffle_hw.py:317-409](), [python_cli/sniffle/packet_decoder.py:126-169]()

## Command Processing Flow

Commands flow from the Python client to the firmware to control the sniffer's behavior:

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant SHW as "SniffleHW"
    participant UART as "UART/Serial"
    participant CMD as "CommandTask"
    participant RT as "RadioTask"

    App->>SHW: Call command method (e.g., cmd_chan_aa_phy())
    SHW->>SHW: _send_cmd([command code, parameters...])
    SHW->>UART: Base64 encoded command
    UART->>CMD: Binary command data
    CMD->>RT: Process command (e.g., setChanAAPHYCRCI())
    RT->>RT: Update state
```

1. The Python application calls a command method on SniffleHW
2. SniffleHW formats the command and encodes it in base64
3. The command is sent over UART to the firmware
4. CommandTask (not fully shown in provided files) receives and decodes the command
5. CommandTask calls the appropriate function in RadioTask
6. RadioTask updates its state based on the command

Sources: [python_cli/sniffle/sniffle_hw.py:125-315]()

## Extending the Firmware

### Adding a New Command

To add a new command to the firmware:

1. Define a new command code in the firmware
2. Add a handler for the command in CommandTask
3. Implement the necessary functionality in RadioTask or other components
4. Add a corresponding command method in the SniffleHW class

For example, to add a command to control TX power:

1. In firmware, define a new command code
2. In CommandTask, add handling for the new command
3. In RadioTask, implement TX power adjustment functionality
4. In SniffleHW, add a method like `cmd_tx_power()` that sends the command to the device

Sources: [python_cli/sniffle/sniffle_hw.py:312-315]()

### Modifying Packet Processing

To modify how packets are processed:

1. Update the `reactToPDU()` function in RadioTask.c for firmware-side processing
2. Extend the packet decoder hierarchy in packet_decoder.py for client-side processing

For example, to add support for a new advertisement type:

1. Add a new case in the switch statement in `reactToPDU()`
2. Create a new subclass of AdvertMessage in the packet decoder
3. Update the `decode()` static method to handle the new packet type

Sources: [fw/RadioTask.c:641-890](), [python_cli/sniffle/packet_decoder.py:189-229]()

## Development Guidelines

### Firmware Development

1. **State Management**: The RadioTask state machine is central to the firmware's operation. Be careful when modifying state transitions, and ensure all states are properly handled.

2. **Timing Considerations**: BLE timing is critical, especially for connection following. When modifying code that affects timing, be aware of the timing constraints specified in the BLE specification.

3. **Memory Constraints**: The firmware runs on a resource-constrained device. Be mindful of memory usage, especially when adding new features.

### Python Client Development

1. **Error Handling**: The SniffleHW class includes extensive error handling for communication with the hardware. Maintain this pattern when adding new functionality.

2. **Class Hierarchy**: The packet decoder uses a class hierarchy to represent different packet types. Follow this pattern when adding support for new packet types.

3. **Backward Compatibility**: Consider backward compatibility when modifying APIs, especially those that might be used by external tools.

## Command Reference Table

The following table lists the commands supported by the SniffleHW class:

| Command Method | Purpose | Parameters |
|----------------|---------|------------|
| cmd_chan_aa_phy | Configure channel, access address, and PHY | chan, aa, phy, crci |
| cmd_rssi | Set minimum RSSI threshold | rssi |
| cmd_mac | Set MAC address filter | mac_bytes, hop3 |
| cmd_follow | Enable/disable connection following | enable |
| cmd_auxadv | Enable/disable auxiliary advertising | enable |
| cmd_reset | Reboot the firmware | None |
| cmd_marker | Send synchronization marker | data |
| cmd_transmit | Queue a PDU for transmission | llid, pdu, event |
| cmd_connect | Initiate a connection | peerAddr, llData, is_random |
| cmd_setaddr | Set sniffer's own address | addr, is_random |
| cmd_advertise | Configure legacy advertising | advData, scanRspData, mode |
| cmd_adv_interval | Set advertising interval | intervalMs |
| cmd_irk | Set Identity Resolving Key | irk, hop3 |
| cmd_instahop | Enable immediate channel hopping | enable |
| cmd_setmap | Manually set channel map | chmap |
| cmd_interval_preload | Preload encrypted connection parameters | pairs |
| cmd_scan | Enter active scanning mode | None |
| cmd_phy_preload | Preload encrypted PHY change | phy |
| cmd_version | Query firmware version | None |
| cmd_advertise_ext | Configure extended advertising | advData, mode, phy1, phy2, adi |
| cmd_crc_valid | Enable/disable CRC validation | validate |
| cmd_tx_power | Set transmit power | power |

Sources: [python_cli/sniffle/sniffle_hw.py:133-315]()

## Packet Decoder Class Reference

The packet decoder uses a hierarchical class structure to represent different types of BLE packets:

| Class | Purpose | Notable Attributes |
|-------|---------|-------------------|
| PacketMessage | Base class for all packets | ts, aa, rssi, chan, phy, body, crc_err |
| DPacketMessage | Base class for decoded packets | Inherits from PacketMessage |
| AdvertMessage | Base class for advertising packets | ChSel, TxAdd, RxAdd, ad_length |
| DataMessage | Base class for data packets | NESN, SN, MD, data_length |
| AdvIndMessage | ADV_IND packet | AdvA, adv_data |
| ConnectIndMessage | CONNECT_IND packet | InitA, AdvA, aa_conn, CRCInit, etc. |
| AdvExtIndMessage | ADV_EXT_IND packet | AdvMode, AdvA, TargetA, AuxPtr, etc. |
| LlControlMessage | LL Control packet | opcode |

To decode a raw packet, use the static `decode()` method in DPacketMessage, which returns the appropriate specialized packet class based on the packet type.

Sources: [python_cli/sniffle/packet_decoder.py:37-314]()

## Sniffer State Machine

The sniffer firmware operates as a state machine, with transitions triggered by commands and packet events. Understanding this state machine is crucial for developers extending the firmware.

```mermaid
stateDiagram-v2
    [*] --> STATIC: Initial state
    
    STATIC --> ADVERT_SEEK: cmd_mac() with hop3=True
    ADVERT_SEEK --> ADVERT_HOP: After sufficient ads
    ADVERT_HOP --> DATA: On CONNECT_IND
    ADVERT_HOP --> STATIC: Cancel
    
    STATIC --> SCANNING: cmd_scan()
    STATIC --> INITIATING: cmd_connect()
    INITIATING --> CENTRAL: After connection established
    
    STATIC --> ADVERTISING: cmd_advertise()
    ADVERTISING --> PERIPHERAL: On received CONNECT_IND
    
    STATIC --> ADVERTISING_EXT: cmd_advertise_ext()
    ADVERTISING_EXT --> PERIPHERAL: On received CONNECT_IND
    
    DATA --> PAUSED: Connection lost & pause_when_done=True
    DATA --> ADVERT_SEEK: Connection lost & pause_when_done=False
    
    CENTRAL --> PAUSED: Connection lost & pause_when_done=True
    CENTRAL --> ADVERT_SEEK: Connection lost & pause_when_done=False
    
    PERIPHERAL --> PAUSED: Connection lost & pause_when_done=True
    PERIPHERAL --> ADVERT_SEEK: Connection lost & pause_when_done=False
    
    PAUSED --> STATIC: cmd_chan_aa_phy()
```

State transitions are managed by the `stateTransition()` function in RadioTask.c, which updates the current state and notifies the host.

Sources: [fw/RadioTask.c:200-220](), [python_cli/sniffle/sniffer_state.py:7-32]()

## Conclusion

This Developer Reference provides the technical information needed to understand, modify, and extend the Sniffle BLE sniffer. The system is built with a clean separation between firmware and host components, with well-defined interfaces between them. By following the patterns and guidelines established in the codebase, developers can add new functionality while maintaining compatibility with existing tools.

For specific implementation details, refer to the source code files referenced throughout this document. For build instructions, see the [Building from Source](#5.1) page.

---

