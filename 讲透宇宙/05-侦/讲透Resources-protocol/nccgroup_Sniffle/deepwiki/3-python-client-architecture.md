<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/Sniffle · page 3 Python Client Architecture · fetched 2026-11-16 -->

# Python Client Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python_cli/scanner.py](python_cli/scanner.py)
- [python_cli/sniff_receiver.py](python_cli/sniff_receiver.py)
- [python_cli/sniffle/constants.py](python_cli/sniffle/constants.py)
- [python_cli/sniffle/decoder_state.py](python_cli/sniffle/decoder_state.py)
- [python_cli/sniffle/sdr_utils.py](python_cli/sniffle/sdr_utils.py)
- [python_cli/sniffle/sniffle_hw.py](python_cli/sniffle/sniffle_hw.py)
- [python_cli/sniffle/sniffle_sdr.py](python_cli/sniffle/sniffle_sdr.py)
- [python_cli/sniffle/whitening_ble.py](python_cli/sniffle/whitening_ble.py)

</details>



## Purpose and Scope

This document describes the architecture of the Sniffle Python client, which interfaces with Sniffle hardware to capture, decode, and analyze Bluetooth Low Energy (BLE) traffic. It covers the core hardware interfaces, packet decoding mechanisms, and command-line utilities provided by the Python client. For information about the firmware that runs on the hardware devices, see [Firmware Architecture](#2).

## High-Level Architecture Overview

The Python client architecture consists of several key components that work together to provide BLE sniffing functionality:

```mermaid
flowchart TB
    subgraph "Hardware Interfaces"
        SniffleHW["SniffleHW\nSerial interface to hardware"]
        SniffleSDR["SniffleSDR\nSoftware-Defined Radio interface"]
    end
    
    subgraph "Core Libraries"
        PacketDecoder["PacketDecoder\nParse raw BLE packets"]
        PcapWriter["PCAP Writer\nExport captured packets"]
        AdvDataDecoder["Advertisement Data Decoder\nParse advertisement fields"]
    end
    
    subgraph "Command Line Applications"
        SniffReceiver["sniff_receiver.py\nCapture and analyze BLE traffic"]
        Scanner["scanner.py\nActive BLE device scanner"]
        WiresharkPlugin["Wireshark extcap plugin"]
    end
    
    Hardware["Sniffle Hardware\nor SDR Device"]
    Wireshark["Wireshark"]
    PCAP["PCAP Files"]
    
    Hardware <--> SniffleHW
    Hardware <--> SniffleSDR
    
    SniffleHW --> PacketDecoder
    SniffleSDR --> PacketDecoder
    
    PacketDecoder --> AdvDataDecoder
    PacketDecoder --> PcapWriter
    
    SniffReceiver --> SniffleHW
    SniffReceiver --> SniffleSDR
    SniffReceiver --> PcapWriter
    
    Scanner --> SniffleHW
    Scanner --> PacketDecoder
    
    WiresharkPlugin --> SniffleHW
    PcapWriter --> PCAP
    PCAP --> Wireshark
    WiresharkPlugin --> Wireshark
```

Sources: [python_cli/sniffle/sniffle_hw.py:101-505](), [python_cli/sniffle/sniffle_sdr.py:116-173](), [python_cli/sniff_receiver.py:24-75](), [python_cli/scanner.py:48-72]()

## Hardware Interface Components

The hardware interfaces are the foundation of the Python client, providing communication with physical BLE sniffing hardware or Software-Defined Radio alternatives.

```mermaid
classDiagram
    class SniffleHW {
        +decoder_state: SniffleDecoderState
        +ser: Serial
        +cmd_chan_aa_phy()
        +cmd_rssi()
        +cmd_mac()
        +cmd_follow()
        +cmd_auxadv()
        +recv_and_decode()
        +setup_sniffer()
        +mark_and_flush()
        +cancel_recv()
    }
    
    class SniffleSDR {
        +decoder_state: SniffleDecoderState
        +pktq: Queue
        +chan_processors: List
        +cmd_chan_aa_phy()
        +cmd_rssi()
        +cmd_mac()
        +recv_and_decode()
        +setup_sniffer()
        +mark_and_flush()
        +cancel_recv()
    }
    
    SniffleSDR <|-- SniffleSoapySDR
    SniffleSDR <|-- SniffleFileSDR
    
    class SniffleSoapySDR {
        +sdr: SoapyDevice
        +source_start()
        +source_stop()
        +source_read()
    }
    
    class SniffleFileSDR {
        +file: File
        +source_read()
    }
    
    class ChannelProcessor {
        +chan: int
        +fs: float
        +feed()
        +process_pkt()
    }
    
    SniffleSDR --> ChannelProcessor: uses
```

Sources: [python_cli/sniffle/sniffle_hw.py:101-155](), [python_cli/sniffle/sniffle_sdr.py:116-148](), [python_cli/sniffle/sniffle_sdr.py:390-449](), [python_cli/sniffle/sniffle_sdr.py:450-462]()

### SniffleHW

The `SniffleHW` class provides the primary interface to physical Sniffle hardware through a serial port. It handles:

- Command transmission to configure the hardware
- Packet reception and decoding
- Connection following
- Advertisement scanning 
- Hardware auto-detection for multiple supported devices

Communication with the hardware follows a simple command-response pattern, where base64-encoded commands are sent over serial and responses are received as packets or status messages.

Sources: [python_cli/sniffle/sniffle_hw.py:101-505]()

### SniffleSDR

The `SniffleSDR` class provides an alternative interface using Software-Defined Radio hardware for BLE packet capture. It offers the same function call interface as `SniffleHW` but uses completely different hardware. It supports:

- Multiple receiver modes based on hardware capabilities
- Sample rate management
- Frequency selection based on BLE channels
- Channel processing for decoding BLE packets

The SDR interface processes raw samples through signal processing techniques to extract BLE packets, requiring more computational resources but potentially offering more flexibility.

Sources: [python_cli/sniffle/sniffle_sdr.py:116-388](), [python_cli/sniffle/sniffle_sdr.py:54-114]()

## Packet Processing Flow

The packet processing system is responsible for converting raw BLE radio data into structured packet objects that can be analyzed.

```mermaid
flowchart LR
    Radio["Radio Data\n(Serial or SDR)"] --> RawPacket["Raw Packet Data"]
    
    RawPacket --> PacketMessage["PacketMessage\nLow-level packet container"]
    
    PacketMessage --> DPacketMessage["DPacketMessage.decode()\nDecode packet type"]
    
    DPacketMessage --> AdvMessage["Advertisement Messages\n(AdvaMessage, AdvDirectIndMessage, etc.)"]
    DPacketMessage --> DataMessage["Data Messages\nConnection data"]
    
    AdvMessage --> AdvDataDecoder["Advertisement Data Decoder\nDecode payload fields"]
    
    PacketMessage --> PcapWriter["PCAP Writer\nWrite to Wireshark format"]
```

Sources: [python_cli/sniffle/sniffle_hw.py:382-392](), [python_cli/sniffle/sniffle_sdr.py:246-272](), [python_cli/sniff_receiver.py:149-170]()

### Packet Decoding Process

The packet decoding process follows these steps:

1. Raw data is received from the hardware interface (`SniffleHW` or `SniffleSDR`)
2. For hardware interface, packets come pre-formatted; for SDR, they must be extracted from raw samples
3. Basic packets are parsed into `PacketMessage` objects containing metadata and payload
4. `PacketMessage` objects are decoded into specific packet types based on BLE protocol specifications
5. For advertisements, the payload is further decoded to extract advertisement data fields

The `SniffleDecoderState` class maintains contextual information needed for decoding, including:
- Current access address and CRC initialization values
- Timestamp handling
- State tracking for multi-part transmissions (like extended advertisements)

Sources: [python_cli/sniffle/decoder_state.py:9-38](), [python_cli/sniffle/sniffle_hw.py:382-410](), [python_cli/sniffle/sniffle_sdr.py:48-52]()

## Command and Control Flow

The command and control flow manages how the Python client configures and controls the hardware.

```mermaid
sequenceDiagram
    participant CLI as "CLI Tool (sniff_receiver.py)"
    participant HW as "SniffleHW / SniffleSDR"
    participant Firmware as "Sniffle Firmware"
    participant Decoder as "Packet Decoder"
    
    CLI->>HW: setup_sniffer(mode, chan, ...)
    activate HW
    HW->>HW: Configure parameters
    HW->>Firmware: Send commands (cmd_*)
    deactivate HW
    
    CLI->>HW: mark_and_flush()
    HW->>Firmware: Send marker command
    Firmware-->>HW: Return marker
    
    loop Packet Reception
        CLI->>HW: recv_and_decode()
        activate HW
        HW->>Firmware: Await packet
        Firmware-->>HW: Send packet
        HW->>Decoder: Decode packet
        Decoder-->>HW: Return decoded packet
        HW-->>CLI: Return result
        deactivate HW
        
        CLI->>CLI: process_packet()
    end
    
    CLI->>HW: cancel_recv()
    HW->>Firmware: Cancel reception
```

Sources: [python_cli/sniff_receiver.py:73-129](), [python_cli/sniffle/sniffle_hw.py:444-505](), [python_cli/sniffle/sniffle_sdr.py:295-341]()

### Hardware Configuration Commands

The client libraries provide a rich set of commands to configure the sniffer hardware:

| Command | Purpose |
|---------|---------|
| `cmd_chan_aa_phy` | Set channel, access address, and PHY mode |
| `cmd_rssi` | Set minimum RSSI filter threshold |
| `cmd_mac` | Set MAC address filter |
| `cmd_irk` | Set Identity Resolving Key for RPA resolution |
| `cmd_follow` | Enable/disable connection following |
| `cmd_auxadv` | Enable/disable extended advertising |
| `cmd_scan` | Enable active scanning mode |
| `cmd_advertise` | Configure advertisement transmission |

These commands are wrapped in a higher-level `setup_sniffer()` method that configures multiple aspects of the sniffer in a single call.

Sources: [python_cli/sniffle/sniffle_hw.py:131-316](), [python_cli/sniffle/sniffle_hw.py:444-505](), [python_cli/sniffle/sniffle_sdr.py:177-341]()

## Command Line Applications

The Python client includes several command-line applications that provide practical tools for BLE analysis.

### sniff_receiver.py

The `sniff_receiver.py` tool is the primary interface for capturing and analyzing BLE traffic. It provides:

- Passive sniffing of BLE advertisements
- Active scanning for BLE devices
- Connection following to monitor BLE connections
- Filtering by MAC address, IRK, RSSI, or advertisement content
- PCAP export for Wireshark analysis
- Support for extended advertising and coded PHY
- Advertisement data decoding

Usage example:
```
./sniff_receiver.py -c 37 -r -60 -e -d -o capture.pcap
```

Sources: [python_cli/sniff_receiver.py:24-148]()

### scanner.py

The `scanner.py` tool provides active scanning functionality to discover BLE devices and their capabilities:

- Sends scan requests to devices to obtain more information
- Displays a summary of discovered devices
- Records both advertisements and scan responses
- Tracks signal strength (RSSI) statistics
- Can export PCAP files

Usage example:
```
./scanner.py -c 38 -r -70 -d
```

Sources: [python_cli/scanner.py:48-156]()

## SDR Signal Processing

When using the SDR interface, additional signal processing is applied to extract BLE packets from raw radio samples.

```mermaid
flowchart TB
    subgraph "SDR Signal Processing"
        Samples["RF Samples"] --> Resampler["Resampler\nAdjust sample rate"]
        Resampler --> Channelizer["Channelizer\nSeparate BLE channels"]
        Channelizer --> FMDemod["FM Demodulator\nExtract digital signal"]
        FMDemod --> SyncDetector["Sync Detector\nFind packet boundaries"]
        SyncDetector --> PacketExtract["Packet Extraction\nExtract packet bytes"]
        PacketExtract --> Dewhitening["Dewhitening\nUndo BLE whitening"]
        Dewhitening --> CRCCheck["CRC Check\nValidate packet integrity"]
        CRCCheck --> Packet["BLE Packet\n_SDRPacket object"]
    end
    
    Packet --> PacketMessage["PacketMessage\nStandard packet format"]
```

Sources: [python_cli/sniffle/sniffle_sdr.py:165-272](), [python_cli/sniffle/sdr_utils.py:165-253](), [python_cli/sniffle/whitening_ble.py:5-36]()

Key signal processing components include:

1. **Resampling** - Adjust sample rate for BLE packet detection
2. **Channelization** - Separate multiple BLE channels from wideband capture
3. **FM Demodulation** - Extract digital signal from frequency-modulated carrier
4. **Sync Detection** - Find BLE packet boundaries using access address
5. **Packet Extraction** - Convert demodulated bits to byte sequences
6. **Dewhitening** - Remove whitening applied by BLE specification
7. **CRC Checking** - Validate packet integrity

Sources: [python_cli/sniffle/sdr_utils.py:155-191](), [python_cli/sniffle/sniffle_sdr.py:54-114]()

## Factory Method Pattern for Hardware Interface

The system uses a factory method pattern to create the appropriate hardware interface based on the provided parameters:

```mermaid
flowchart TD
    make_sniffle_hw["make_sniffle_hw()"] --> CheckPort{Check port\nparameter}
    
    CheckPort -->|"starts with 'rfnm'"| CreateSDR["Create SniffleSoapySDR\nSDR interface"]
    CheckPort -->|"starts with 'file:'"| CreateFile["Create SniffleFileSDR\nFile replay interface"]
    CheckPort -->|"regular serial port\nor auto-detect"| CreateHW["Create SniffleHW\nHardware interface"]
    
    CreateSDR --> ReturnInterface["Return interface object"]
    CreateFile --> ReturnInterface
    CreateHW --> ReturnInterface
```

This pattern allows client applications to use the same code regardless of the hardware interface type, simplifying application development and enabling flexible hardware options.

Sources: [python_cli/sniffle/sniffle_hw.py:83-99]()

## Summary

The Python Client Architecture provides a flexible system for BLE packet capture and analysis. It supports multiple hardware interfaces (direct serial connection or Software-Defined Radio), comprehensive packet decoding, and practical command-line tools. The architecture follows a modular design that separates hardware interfacing, packet processing, and application logic.

---

