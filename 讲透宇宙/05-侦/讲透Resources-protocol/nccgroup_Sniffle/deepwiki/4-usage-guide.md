<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/Sniffle · page 4 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fw/makefile](fw/makefile)
- [python_cli/scanner.py](python_cli/scanner.py)
- [python_cli/sniff_receiver.py](python_cli/sniff_receiver.py)
- [python_cli/sniffle_extcap.py](python_cli/sniffle_extcap.py)

</details>



This guide provides practical instructions for using Sniffle to perform Bluetooth Low Energy (BLE) sniffing tasks. It covers installation, basic operation, advanced features, and Wireshark integration. For a high-level overview of Sniffle's architecture, see [System Architecture](#1.1). For details on the firmware running on the TI hardware, see [Firmware Architecture](#2).

## Installation and Setup

Before using Sniffle, you need to set up the hardware and software components.

### Hardware Requirements

Sniffle supports several TI hardware platforms:

| Hardware Platform | Support Status | Notes |
|------------------|----------------|-------|
| TI CC26x2R Launchpad | Full support | Default platform |
| TI CC1352R Launchpad | Full support | |
| TI CC1352P Launchpad | Full support | |
| TI CC2652R7 Launchpad | Full support | |
| SONOFF CC2652P USB Dongle Plus | Full support | Requires different flashing method |
| EC Catsniffer V3 | Full support | Requires Catnip Uploader |

### Firmware Installation

#### TI Launchpad Boards

1. Install DSLite (available through TI UniFlash)
2. Navigate to the `fw` directory
3. Run `make load` for the default CC26x2R platform
4. For other platforms, specify the platform:
   ```
   make PLATFORM=CC1352R1F load
   ```

#### SONOFF USB Dongle

Use the cc2538-bsl utility to flash the firmware:

```
python3 cc2538-bsl.py -p /dev/ttyUSB0 --bootloader-sonoff-usb -ewv sniffle_cc1352p1_cc2652p1.hex
```

#### Catsniffer V3

Use the Catnip Uploader tool:

```
python3 catnip_uploader.py load 2 COMPORT
```

### Python Requirements

Install the required Python package:

```
pip install pyserial
```

Sources: [README.md:22-43](), [README.md:95-148](), [README.md:159-206](), [fw/makefile:11-38]()

## Basic BLE Sniffing

### Command Line Interface Overview

```mermaid
flowchart TD
    User["User"]
    CLI["CLI Tool\nsniff_receiver.py"]
    HW["SniffleHW\nHardware Interface"]
    Firmware["Sniffer Firmware"]
    
    User -->|"Command-line arguments"| CLI
    CLI -->|"setup_sniffer()"| HW
    HW -->|"UART Commands"| Firmware
    Firmware -->|"BLE Packets"| HW
    HW -->|"Decoded Packets"| CLI
    CLI -->|"Formatted Output"| User
    
    class User,CLI,HW,Firmware box
```

Sniffle's primary CLI tool is `sniff_receiver.py`, which supports various command-line arguments to control sniffing behavior. The basic usage is:

```
./sniff_receiver.py [options]
```

### Core Command Line Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `-s`, `--serport` | Specify serial port | `--serport /dev/ttyACM0` |
| `-b`, `--baudrate` | Set baud rate (for 1M models) | `--baudrate 921600` |
| `-c`, `--advchan` | Select advertising channel (37, 38, 39) | `--advchan 38` |
| `-r`, `--rssi` | Filter by minimum RSSI | `--rssi -50` |
| `-m`, `--mac` | Filter by advertiser MAC | `--mac 12:34:56:78:9A:BC` |
| `-a`, `--advonly` | Passive scanning (don't follow connections) | `--advonly` |
| `-o`, `--output` | PCAP output file | `--output capture.pcap` |

### Basic Sniffing Examples

1. **Capture all advertisements on channel 38 with RSSI filter**:
   ```
   ./sniff_receiver.py -c 38 -r -50 -a
   ```

2. **Capture advertisements from a specific MAC address**:
   ```
   ./sniff_receiver.py -m 12:34:56:78:9A:BC -a -o data1.pcap
   ```

3. **Automatically lock onto the first device with strong signal**:
   ```
   ./sniff_receiver.py -m top -r -40 -o data2.pcap
   ```

### Packet Capture Process

```mermaid
sequenceDiagram
    participant User
    participant CLI as "sniff_receiver.py"
    participant HW as "SniffleHW"
    participant FW as "Firmware"
    participant BLE as "BLE Environment"
    
    User->>CLI: Launch with arguments
    CLI->>HW: make_sniffle_hw()
    CLI->>HW: setup_sniffer()
    HW->>FW: Configure sniffer parameters
    FW-->>BLE: Listen for packets
    
    loop Until Ctrl-C
        BLE->>FW: BLE packet
        FW->>HW: Packet data
        HW->>CLI: recv_and_decode()
        CLI->>User: Display packet info
        opt If -o specified
            CLI->>PCAP: Write to PCAP file
        end
    end
    
    User->>CLI: Ctrl-C
    CLI->>HW: cancel_recv()
```

Sources: [python_cli/sniff_receiver.py:25-86](), [python_cli/sniff_receiver.py:138-171](), [README.md:208-250](), [README.md:378-401]()

## Advanced Features

### MAC Address and Identity Filtering

The sniffer supports three mutually exclusive ways to identify devices:

1. **Static MAC Address** (`-m`): Filter by a fixed MAC address
2. **Identity Resolving Key** (`-i`): Track devices using Resolvable Private Addresses
3. **Advertisement String** (`-S`): Find devices based on advertisement content

```mermaid
graph TD
    subgraph "Target Device Filtering"
        MAC["MAC Filter\n-m option\nTargets specific address"]
        IRK["IRK Filter\n-i option\nTracks device across RPA changes"]
        STR["String Filter\n-S option\nSearches in advertisement data"]
    end
    
    subgraph "Sniffle Implementation"
        CMDT["CommandTask"]
        RADIOT["RadioTask"]
        RPA["RPA Resolver\nrpa_resolver.c"]
    end
    
    MAC -->|"Used by"| RADIOT
    IRK -->|"Configured in"| CMDT
    IRK -->|"Used by"| RPA
    STR -->|"Processed in"| RADIOT
    RPA -->|"Supports"| RADIOT

    class MAC,IRK,STR,CMDT,RADIOT,RPA box
```

#### IRK-based Filtering

For devices using Resolvable Private Addresses (RPAs), you can provide an Identity Resolving Key:

```
./sniff_receiver.py -i 4E0BEA5355866BE38EF0AC2E3F0EBC22
```

The IRK must be in big-endian format (MSB first).

#### Advertisement String Filtering

To find a device by content in its advertisement:

```
./sniff_receiver.py -S "hello"
```

For hexadecimal sequences, use escape sequences:

```
./sniff_receiver.py -S "\xDE\xAD\xBE\xEF"
```

### Extended Advertising

Bluetooth 5 introduced extended advertising with auxiliary packets. Sniffle supports capturing these with the `-e` option:

```
./sniff_receiver.py -e -r -55
```

For combined legacy and extended advertising:

```
./sniff_receiver.py -eH -m 12:34:56:78:9A:BC
```

### Coded PHY (Long Range) Mode

To capture on long range PHY:

```
./sniff_receiver.py -le -c 38
```

### Encrypted Connection Parameter Updates

For encrypted connections, you can preload expected connection parameters:

```
./sniff_receiver.py -Q 6:6,39:6
```

Format: `<interval>:<deltaInstant>`, where:
- `interval`: Connection interval in units of 1.25ms
- `deltaInstant`: Connection events between update command and application

### Additional Options

| Option | Description |
|--------|-------------|
| `-q`, `--quiet` | Hide empty data packets |
| `-n`, `--nophychange` | Ignore encrypted PHY mode changes |
| `-C`, `--crcerr` | Capture packets with CRC errors |
| `-p`, `--pause` | Pause sniffer after disconnect |
| `-d`, `--decode` | Decode advertising data |

Sources: [python_cli/sniff_receiver.py:87-132](), [README.md:251-337](), [README.md:402-432]()

## Active Scanning and Device Discovery

### Scanner Mode

Sniffle includes a dedicated scanner utility (`scanner.py`) for device discovery:

```mermaid
flowchart LR
    subgraph "Scanner Components"
        Scanner["scanner.py\nCommand-line Interface"]
        ScanMode["SnifferMode.ACTIVE_SCAN\nSends scan requests"]
        AdvList["advertisers Dictionary\nTracks discovered devices"]
    end
    
    subgraph "Packet Processing"
        HandlePkt["handle_packet()\nProcesses advertisements"]
        AdvClass["Advertiser Class\nStores device information"]
        DecodeAdv["decode_adv_data()\nParses advertisement fields"]
    end
    
    Scanner -->|"Configures"| ScanMode
    Scanner -->|"Maintains"| AdvList
    HandlePkt -->|"Updates"| AdvList
    AdvList -->|"Contains"| AdvClass
    Scanner -->|"Uses"| DecodeAdv
    
    class Scanner,ScanMode,AdvList,HandlePkt,AdvClass,DecodeAdv box
```

The scanner performs active scanning, sending scan requests to scannable devices and collecting both advertisements and scan responses.

### Basic Scanner Usage

```
./scanner.py -c 39 -r -50
```

Key options:
- `-c`: Advertising channel (37, 38, or 39)
- `-r`: RSSI filter
- `-l`: Use long range PHY
- `-d`: Decode advertising data
- `-o`: Save to PCAP file

### Scanner Output

The scanner provides a summary of discovered devices, showing:
- MAC address
- RSSI statistics (average, minimum, maximum)
- Number of received packets
- Advertisement and scan response content
- Decoded advertising data (with `-d`)

Sources: [python_cli/scanner.py:1-156](), [README.md:343-377]()

## Wireshark Integration

Sniffle includes a Wireshark plugin that allows capturing BLE traffic directly from the Wireshark interface.

### Plugin Installation

#### Linux/macOS
```
mkdir -p ~/.local/lib/wireshark/extcap
ln -s $(pwd)/python_cli/sniffle_extcap.py ~/.local/lib/wireshark/extcap
```

#### Windows
Copy the following files to your Wireshark personal extcap folder:
```
sniffle/
sniffle_extcap.py
sniffle_extcap.bat
```

The personal extcap folder can be found at: *Help* > *About Wireshark* > *Folders* > *Personal Extcap path*

### Using Sniffle with Wireshark

```mermaid
flowchart TD
    subgraph "Wireshark Integration"
        WS["Wireshark"]
        Extcap["sniffle_extcap.py\nExtcap Interface"]
        Config["extcap_config()\nDefines available options"]
        Capture["capture()\nManages BLE packet capture"]
    end
    
    subgraph "Hardware Interface"
        HW["make_sniffle_hw()\nHardware connection"]
        Setup["setup_sniffer()\nConfigure sniffer"]
        PCAP["PcapBleWriter\nFormat packets for Wireshark"]
    end
    
    WS -->|"Launch"| Extcap
    Extcap -->|"Register options"| Config
    Extcap -->|"Start capture"| Capture
    Capture -->|"Initialize"| HW
    Capture -->|"Configure"| Setup
    Capture -->|"Write packets"| PCAP
    PCAP -->|"Display packets"| WS
    
    class WS,Extcap,Config,Capture,HW,Setup,PCAP box
```

After installation:

1. Start Wireshark
2. Select *Capture* > *Refresh Interfaces* (if needed)
3. The "Sniffle BLE sniffer" interface should appear in the capture interfaces list
4. Select the Sniffle interface and click on the gear icon to configure:
   - Serial port
   - Sniffer mode
   - Advertising channel
   - Filters (RSSI, MAC, IRK, etc.)
   - Other options (extended advertising, long range, etc.)
5. Click "Start" to begin capturing

### Wireshark Plugin Features

The Wireshark plugin provides the same functionality as the command-line tools with a graphical interface:

- Selecting the serial port from a dropdown list
- Setting all sniffer options through a configuration dialog
- Viewing packets in real-time with Wireshark's analysis capabilities
- Using Wireshark's built-in filters and display features
- Logging sniffer status through a dedicated control button

Sources: [python_cli/sniffle_extcap.py:62-128](), [python_cli/sniffle_extcap.py:280-354](), [python_cli/sniffle_extcap.py:356-428](), [README.md:457-497]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| No packets being captured | Check RSSI filter, try different advertising channel |
| Cannot find serial port | Check device connections, try specifying port with `-s` |
| High latency in packet display | For TI Launchpad boards, consider firmware modification |
| Sniffer stopped responding | Reset the board using the reset button |
| Wrong baud rate for SONOFF | Use `-b 921600` for CP2102 (non-N) models |

### Hardware Reset

If the sniffer firmware locks up, press the reset button:
- On Launchpad boards: Located beside the micro USB port
- On SONOFF dongles: May require power cycling

### UART Latency Issues

TI XDS110 debuggers can exhibit latency at high baud rates. For critical timing applications, consider modifying the XDS110 firmware as described in the README.

Sources: [README.md:536-571](), [README.md:143-158]()

---

