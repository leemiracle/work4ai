<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/packetry · page 6 USB Protocol Analysis · fetched 2026-11-16 -->

# USB Protocol Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/analyzer-test-bad-cable/capture.pcap](tests/analyzer-test-bad-cable/capture.pcap)
- [tests/analyzer-test-bad-cable/reference.txt](tests/analyzer-test-bad-cable/reference.txt)
- [tests/emf2022-badge/devices-reference.txt](tests/emf2022-badge/devices-reference.txt)
- [tests/emf2022-badge/reference.txt](tests/emf2022-badge/reference.txt)
- [tests/hackrf-connect/reference.txt](tests/hackrf-connect/reference.txt)
- [tests/hackrf-dfu-enum/capture.pcap](tests/hackrf-dfu-enum/capture.pcap)
- [tests/hackrf-dfu-enum/reference.txt](tests/hackrf-dfu-enum/reference.txt)
- [tests/hackrf-restart-failure/reference.txt](tests/hackrf-restart-failure/reference.txt)
- [tests/iso-unambiguous/capture.pcap](tests/iso-unambiguous/capture.pcap)
- [tests/iso-unambiguous/devices-reference.txt](tests/iso-unambiguous/devices-reference.txt)
- [tests/iso-unambiguous/reference.txt](tests/iso-unambiguous/reference.txt)
- [tests/ksolti-core-enum/devices-reference.txt](tests/ksolti-core-enum/devices-reference.txt)
- [tests/mouse/devices-reference.txt](tests/mouse/devices-reference.txt)
- [tests/mouse/reference.txt](tests/mouse/reference.txt)
- [tests/split-enum/capture.pcap](tests/split-enum/capture.pcap)
- [tests/split-enum/devices-reference.txt](tests/split-enum/devices-reference.txt)
- [tests/split-enum/reference.txt](tests/split-enum/reference.txt)
- [tests/split-poll/capture.pcap](tests/split-poll/capture.pcap)
- [tests/split-poll/reference.txt](tests/split-poll/reference.txt)
- [tests/ui/split-poll-step/reference.txt](tests/ui/split-poll-step/reference.txt)

</details>



This document explains how Packetry analyzes USB 2.0 protocol traffic, covering packet-level decoding, transaction reconstruction, device enumeration analysis, and higher-level transfer interpretation. For information about the capture system that feeds data into the protocol analyzer, see [USB Capture and Decoding System](#4.1). For details about the user interface that displays analyzed protocol information, see [User Interface System](#4.3).

## USB Protocol Fundamentals

USB 2.0 communication occurs in a hierarchical structure that Packetry analyzes at multiple layers. The protocol stack consists of packets (lowest level), transactions (groups of related packets), and transfers (complete operations).

```mermaid
graph TD
    Transfer["USB Transfer<br/>(Complete Operation)"] --> Transaction1["Transaction 1"]
    Transfer --> Transaction2["Transaction 2"] 
    Transfer --> TransactionN["Transaction N"]
    
    Transaction1 --> Packet1["SETUP Packet"]
    Transaction1 --> Packet2["DATA0 Packet"]
    Transaction1 --> Packet3["ACK Packet"]
    
    Transaction2 --> Packet4["IN Packet"]
    Transaction2 --> Packet5["DATA1 Packet"]
    Transaction2 --> Packet6["ACK Packet"]
    
    subgraph "Protocol Analysis Layers"
        PacketLayer["Packet Layer<br/>PID, CRC, Data"]
        TransactionLayer["Transaction Layer<br/>SETUP/IN/OUT + Response"]
        TransferLayer["Transfer Layer<br/>Control/Bulk/Interrupt/Iso"]
    end
```

Sources: [tests/mouse/reference.txt:1-50](), [tests/hackrf-connect/reference.txt:120-145]()

## Protocol Layer Analysis

Packetry's `Decoder` analyzes USB traffic by reconstructing the protocol hierarchy from captured packets. The analysis distinguishes between different packet types and their roles in forming complete transactions.

```mermaid
graph LR
    RawPackets["Raw USB Packets"] --> Decoder["decoder::Decoder"]
    Decoder --> PacketType["Packet Classification"]
    
    PacketType --> SOF["SOF Packets<br/>(Frame Timing)"]
    PacketType --> Token["Token Packets<br/>(SETUP/IN/OUT)"]
    PacketType --> Data["Data Packets<br/>(DATA0/DATA1)"]
    PacketType --> Handshake["Handshake Packets<br/>(ACK/NAK/STALL)"]
    
    Token --> TransactionBuilder["Transaction Reconstruction"]
    Data --> TransactionBuilder
    Handshake --> TransactionBuilder
    
    TransactionBuilder --> CompleteTx["Complete Transactions"]
    CompleteTx --> TransferAnalysis["Transfer Analysis"]
```

The decoder identifies packet types by their Packet ID (PID) and validates packet integrity using CRC fields. Each packet contains timing information and endpoint addressing that enables transaction reconstruction.

| Packet Type | Purpose | Example from Capture |
|-------------|---------|---------------------|
| SOF | Frame timing synchronization | `SOF packet with frame number 597, CRC 07` |
| SETUP | Control transfer initiation | `SETUP packet on 0.0, CRC 02` |
| IN/OUT | Data transfer direction | `IN packet on 4.1, CRC 13` |
| DATA0/DATA1 | Payload with toggle bit | `DATA0 packet with CRC 94DD and 8 data bytes` |
| ACK/NAK/STALL | Transaction status | `ACK packet`, `NAK packet` |

Sources: [tests/mouse/reference.txt:5-15](), [tests/emf2022-badge/reference.txt:3-8](), [src/decoder.rs](), [src/usb.rs]()

## Device Enumeration Process

USB device enumeration follows a standardized sequence that Packetry tracks and displays as high-level operations. The process involves multiple control transfers to retrieve device information and configure the device for operation.

```mermaid
sequenceDiagram
    participant Host
    participant Device["USB Device<br/>(Address 0)"]
    participant ConfiguredDevice["USB Device<br/>(Assigned Address)"]
    
    Host->>Device: Get Device Descriptor (64 bytes max)
    Device->>Host: Device Descriptor (partial)
    
    Host->>Device: Set Address (assign unique address)
    Device->>Host: ACK
    
    Host->>ConfiguredDevice: Get Device Descriptor (full)
    ConfiguredDevice->>Host: Complete Device Descriptor
    
    Host->>ConfiguredDevice: Get Configuration Descriptor
    ConfiguredDevice->>Host: Configuration Descriptor
    
    Host->>ConfiguredDevice: Get String Descriptors
    ConfiguredDevice->>Host: Manufacturer, Product, Serial
    
    Host->>ConfiguredDevice: Set Configuration
    ConfiguredDevice->>Host: Device Ready
```

The enumeration process appears in Packetry's analysis as hierarchical entries like:

- `Getting device descriptor #0 for device 0, reading 18 of 64 requested bytes`
- `Setting address to 4 for device 0`  
- `Getting configuration descriptor #0 for device 4, reading 9 bytes`
- `Setting configuration 1 for device 4`

Sources: [tests/mouse/reference.txt:4-34](), [tests/hackrf-connect/reference.txt:120-200](), [tests/emf2022-badge/devices-reference.txt:1-50]()

## Transfer Types and Transaction Analysis

Packetry recognizes and analyzes the four USB transfer types, each optimized for different communication patterns and reliability requirements.

### Control Transfers

Control transfers use a three-phase protocol for device configuration and command execution. Each control transfer consists of a SETUP transaction, optional DATA transactions, and a STATUS transaction.

```mermaid
graph LR
    Setup["SETUP Transaction<br/>[SETUP][DATA0][ACK]"] --> DataPhase["Data Phase<br/>(Optional)"]
    DataPhase --> DataIn["IN Transaction<br/>[IN][DATA1][ACK]"]
    DataPhase --> DataOut["OUT Transaction<br/>[OUT][DATA0][ACK]"]
    DataIn --> Status["STATUS Transaction<br/>[OUT][DATA1][ACK]"]
    DataOut --> Status2["STATUS Transaction<br/>[IN][DATA1][ACK]"]
```

### Interrupt Transfers

Interrupt transfers provide guaranteed bandwidth for time-sensitive data like HID reports. Packetry tracks polling patterns and successful data deliveries.

Example from mouse capture:
```
Polling 423 times for interrupt transfer on endpoint 4.1 IN
├── IN transaction on 4.1, NAK (422 times)
└── IN transaction on 4.1 with 7 data bytes, ACK: [01, 00, FF, 0F, 00, 00, 00]
```

### Bulk and Isochronous Transfers

Bulk transfers handle large data volumes without timing guarantees, while isochronous transfers provide real-time streaming with no error recovery. The `iso-unambiguous` test demonstrates isochronous endpoint analysis for audio devices.

Sources: [tests/mouse/reference.txt:303-398](), [tests/iso-unambiguous/devices-reference.txt:78-163](), [tests/hackrf-restart-failure/reference.txt:1-10]()

## USB Descriptors and Device Information

Packetry parses and displays USB descriptors that define device capabilities and configuration. The descriptor hierarchy provides complete device characterization.

```mermaid
graph TD
    DeviceDesc["Device Descriptor<br/>usb::DeviceDescriptor"] --> ConfigDesc["Configuration Descriptor"]
    ConfigDesc --> InterfaceDesc["Interface Descriptor"]
    InterfaceDesc --> EndpointDesc["Endpoint Descriptor"]
    
    DeviceDesc --> StringDesc["String Descriptors<br/>(Manufacturer, Product, Serial)"]
    InterfaceDesc --> ClassDesc["Class-Specific Descriptors<br/>(HID, Audio, etc.)"]
    
    subgraph "Descriptor Fields"
        VendorID["Vendor ID<br/>(e.g., 0x1BCF)"]
        ProductID["Product ID<br/>(e.g., 0x0005)"]
        DeviceClass["Device Class<br/>(HID, Audio, CDC)"]
        Endpoints["Endpoint Configuration<br/>(Address, Type, Max Packet)"]
    end
```

Example descriptor analysis from mouse device:

| Field | Value | Meaning |
|-------|-------|---------|
| Vendor ID | `0x1BCF` | Sunplus Innovation Technology |
| Product ID | `0x0005` | Optical Mouse |
| Device Class | `0x03` | Human Interface Device |
| Max Packet Size | `7 bytes` | Endpoint 1 IN packet size |
| Polling Interval | `0x0A` | 10ms interrupt interval |

Sources: [tests/mouse/devices-reference.txt:1-52](), [tests/emf2022-badge/devices-reference.txt:112-222](), [tests/ksolti-core-enum/devices-reference.txt:1-50]()

## Error Detection and Protocol Violations

Packetry identifies various protocol errors and non-standard conditions that can occur during USB communication. Error detection helps diagnose hardware issues and protocol violations.

Common error types detected:

- **Malformed Packets**: Invalid PID or corrupted data
- **CRC Errors**: Data integrity failures  
- **Protocol Violations**: Unexpected packet sequences
- **Timeout Conditions**: Missing responses or excessive NAKs

Example error detection:
```
1 invalid groups
└── 1 malformed packet
    └── Malformed packet (invalid PID) of 1 byte: [FF]
```

The `analyzer-test-bad-cable` test demonstrates how Packetry handles degraded signal conditions and protocol errors caused by hardware issues.

Sources: [tests/mouse/reference.txt:1-3](), [tests/analyzer-test-bad-cable/reference.txt:1-50](), [tests/hackrf-restart-failure/reference.txt:1-20]()

## Split Transactions and USB Hubs

USB 2.0 hubs use split transactions to support low/full-speed devices on high-speed buses. Packetry analyzes the complete split transaction protocol including start and complete phases.

```mermaid
sequenceDiagram
    participant Host
    participant Hub["USB Hub<br/>(High Speed)"]
    participant Device["Low Speed Device<br/>(via Hub Port)"]
    
    Host->>Hub: SPLIT Start Transaction
    Hub->>Device: Low Speed Transaction
    Host->>Hub: SPLIT Complete Transaction  
    Hub->>Host: Transaction Result
    
    Note over Host,Device: Split transaction enables<br/>mixed-speed USB networks
```

Split transaction analysis example:
```
Starting low speed interrupt transaction on hub 12 port 2
├── SPLIT packet starting low speed interrupt transaction on hub 12 port 2
└── IN packet on 14.1, CRC 0A

Completing low speed interrupt transaction on hub 12 port 2  
├── SPLIT packet completing low speed interrupt transaction on hub 12 port 2
├── IN packet on 14.1, CRC 0A
└── NAK packet
```

Sources: [tests/split-poll/reference.txt:1-50](), [tests/split-enum/reference.txt:120-200](), [tests/ui/split-poll-step/reference.txt:1-30]()

---

