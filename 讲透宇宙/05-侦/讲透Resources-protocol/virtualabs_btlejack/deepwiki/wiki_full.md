# Page: BTLEjack Overview

# BTLEjack Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.rst](README.rst)

</details>



## Purpose and Scope

BTLEjack is a Bluetooth Low Energy (BLE) security analysis and penetration testing tool designed to enable sniffing, jamming, and hijacking of BLE connections. It serves as a "Swiss-army knife" for BLE security researchers and penetration testers, providing capabilities for analyzing and manipulating BLE communications. This document provides an introduction to BTLEjack, its capabilities, key features, and typical use cases. For detailed installation instructions, see [Installation and Setup](#2), and for specific functionality details, see [Core Functionality](#3).

Sources: [README.rst:1-7]()

## What is BTLEjack?

BTLEjack is a command-line tool that allows users to interact with BLE devices in various ways:

1. **Sniffing** - Capture and analyze BLE packets between communicating devices
2. **Jamming** - Disrupt ongoing BLE communications between devices 
3. **Hijacking** - Take over an existing BLE connection and interact with devices

The tool relies primarily on BBC Micro:Bit devices running custom firmware as hardware interfaces, though it also supports Adafruit's Bluefruit LE sniffer and nRF51822 Eval Kit with appropriate firmware.

BTLEjack supports both BLE 4.x and BLE 5.x standards, though BLE 5.x support is limited to the 1Mbps Uncoded PHY and does not include channel map updates.

Sources: [README.rst:1-7](), [README.rst:320-328]()

## System Architecture

BTLEjack follows a layered architecture design that separates concerns between user interface, operational logic, hardware abstraction, and physical device interaction.

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface<br>(btlejack command)"]
    end
    
    subgraph "Supervisor Layer"
        AAS["AccessAddressSniffer<br>(Discover connections)"]
        CR["ConnectionRecovery<br>(Follow connections)"]
        CS["ConnectionSniffer<br>(Detect new connections)"]
    end
    
    subgraph "Interface Layer"
        SSI["SingleSnifferInterface<br>(One Micro:Bit)"]
        MSI["MultiSnifferInterface<br>(Multiple Micro:Bits)"]
    end
    
    subgraph "Link Layer"
        Link["Serial Link<br>(Communication Protocol)"]
        PR["PacketRegistry<br>(Packet Processing)"]
    end
    
    subgraph "Hardware Layer"
        MBFW["Micro:Bit Firmware"]
        BLERadio["BLE Radio Hardware"]
    end

    CLI --> AAS & CR & CS
    AAS & CR & CS --> SSI & MSI
    SSI & MSI --> Link
    Link <--> PR
    Link <--> MBFW
    MBFW --> BLERadio
```

The architecture demonstrates separation of concerns through distinct layers:

1. **User Interface Layer**: Command-line interface for user interaction
2. **Supervisor Layer**: Houses the business logic for different BLE operations
3. **Interface Layer**: Abstracts hardware interaction, supporting single or multiple devices
4. **Link Layer**: Manages serial communication with the hardware
5. **Hardware Layer**: Physical BLE radio devices running BTLEjack firmware

Sources: [README.rst:45-53]()

## Key Features and Capabilities

### BLE Connection Sniffing

BTLEjack can detect and sniff BLE traffic in two primary ways:

1. **Existing Connection Sniffing**: Discover and follow ongoing BLE connections using their access addresses
2. **New Connection Sniffing**: Capture the establishment of new connections, including the connection parameters

```mermaid
sequenceDiagram
    participant User
    participant BTLEjack
    participant MicroBit
    participant BLEDevices

    Note over User,BLEDevices: Existing Connection Sniffing
    User->>BTLEjack: btlejack -s (scan)
    BTLEjack->>MicroBit: Configure for scanning
    MicroBit->>BLEDevices: Monitor for BLE packets
    BLEDevices-->>MicroBit: BLE traffic
    MicroBit-->>BTLEjack: Access addresses and signal strength
    BTLEjack-->>User: Display connection candidates
    
    User->>BTLEjack: btlejack -f 0xACCESSADDR (follow)
    BTLEjack->>MicroBit: Configure for following
    BTLEjack->>User: Display connection parameters
    
    Note over User,BLEDevices: New Connection Sniffing
    User->>BTLEjack: btlejack -c any (or specific address)
    BTLEjack->>MicroBit: Monitor for CONNECT_REQ
    MicroBit-->>BTLEjack: Connection establishment packets
    BTLEjack-->>User: Display connection parameters
```

Sources: [README.rst:70-142]()

### Connection Parameter Recovery

When tracking an existing connection, BTLEjack recovers the following parameters:

| Parameter | Description | Usage |
|-----------|-------------|-------|
| Access Address | 32-bit identifier for the connection | Used to filter relevant packets |
| CRCInit | Initial value for the CRC calculator | Used for packet integrity verification |
| Channel Map | 37-bit value defining used channels | Used to determine frequency hopping pattern |
| Hop Interval | Time between channel switches | Used in calculating timing of channel switches |
| Hop Increment | Value used in hop sequence calculation | Used in determining the channel sequence |
| PRNG Counter (BLE 5.x) | Counter for Channel Selection Algorithm #2 | Used for BLE 5.x channel hopping |

These parameters are crucial for successfully following a connection and are recovered sequentially:

```mermaid
graph LR
    AA["Access Address<br>(User Input)"] --> CRC["CRCInit<br>Recovery"]
    CRC --> CHM["Channel Map<br>Recovery"]
    CHM --> HI["Hop Interval<br>Recovery"]
    HI --> HINC["Hop Increment<br>Recovery"]
    
    subgraph "BLE 5.x Only"
        HINC --> PRNG["PRNG Counter<br>Recovery"]
    end
```

Sources: [README.rst:94-106](), [README.rst:348-368]()

### Connection Jamming and Hijacking

After parameter recovery, BTLEjack can:

- **Jam** connections by transmitting interference on the same channels
- **Hijack** connections by taking over the master role in the communication

When a connection is hijacked, BTLEjack provides an interactive prompt for communication with the slave device:

| Command | Description |
|---------|-------------|
| `discover` | Enumerate BLE services and characteristics |
| `write <handle> <format> <data>` | Write data to a specific characteristic |
| `read <handle>` | Read data from a specific characteristic |
| `ll <data>` | Send raw Link Layer packets (advanced) |

Sources: [README.rst:148-185](), [README.rst:189-257]()

## Data Export and Analysis

BTLEjack supports real-time and post-capture analysis through:

1. **PCAP Export**: Save captured packets in various formats:
   - DLT_BLUETOOTH_LE_LL_WITH_PHDR (compatible with crackle for encrypted connections)
   - DLT_NORDIC_BLE (format used by Nordic's sniffer)
   - DLT_BLUETOOTH_LE_LL (supported by recent Wireshark versions)

2. **Wireshark Integration**: Live packet analysis through FIFO pipes:

```mermaid
graph LR
    BTLEjack["BTLEjack<br>Capture Process"] -->|"Write packets"| FIFO["FIFO<br>(/tmp/blepipe)"]
    FIFO -->|"Read packets"| Wireshark["Wireshark<br>Analysis"]
    BTLEjack -->|"Optional<br>simultaneous export"| PCAP["PCAP File<br>(permanent storage)"]
```

Sources: [README.rst:260-286](), [README.rst:300-314]()

## BLE 5.x Support

BTLEjack has extended its capabilities to support Bluetooth Low Energy 5.x:

- Supports the Channel Selection Algorithm #2 (CSA #2) introduced in BLE 5
- Limited to the 1Mbps Uncoded PHY (does not support 2Mbps or Coded PHYs)
- Does not support channel map updates
- Provides specific command-line options for BLE 5 connections

For BLE 5 connections, the parameter recovery process includes an additional step to determine the CSA #2 PRNG counter value, which is essential for predicting the channel hopping sequence.

Sources: [README.rst:320-328](), [README.rst:329-388](), [CHANGELOG.md:1-5]()

## Hardware Requirements

BTLEjack is designed to work with:

1. **Primary Hardware**: BBC Micro:Bit devices
   - Optimal setup: Three Micro:Bits (one for each advertising channel)
   - Minimal setup: One Micro:Bit (limited functionality)

2. **Alternative Hardware**:
   - Adafruit Bluefruit LE sniffer
   - nRF51822 Eval Kit (such as Waveshare BLE400)

All hardware requires specific firmware to be compatible with BTLEjack. The firmware can be installed using the BTLEjack command-line tool for Micro:Bit devices, while alternative hardware requires external SWD programmers.

Sources: [README.rst:10-16](), [README.rst:26-39]()

## Data Flow

The following diagram illustrates the typical data flow when using BTLEjack to capture and analyze BLE connections:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Supervisor as "Supervisor (AAS/CR/CS)"
    participant Interface as "Interface Layer"
    participant MicroBit as "Micro:Bit Hardware"
    participant BLEDevices as "BLE Devices"
    participant Wireshark
    
    User->>CLI: Issue command (scan/follow/hijack)
    CLI->>Supervisor: Create appropriate supervisor
    Supervisor->>Interface: Configure for operation
    Interface->>MicroBit: Send configuration commands
    MicroBit->>BLEDevices: Monitor/interact with BLE traffic
    BLEDevices-->>MicroBit: BLE packets
    MicroBit-->>Interface: Forward captured packets
    Interface-->>Supervisor: Process and decode packets
    Supervisor-->>CLI: Present results
    CLI-->>User: Display information
    
    alt PCAP Export Enabled
        Supervisor->>Wireshark: Write to FIFO or file
    end
    
    alt Hijacking Mode
        User->>CLI: Interactive commands
        CLI->>Supervisor: Process commands
        Supervisor->>Interface: Create and send packets
        Interface->>MicroBit: Transmit packets
        MicroBit->>BLEDevices: Modified BLE traffic
        BLEDevices-->>MicroBit: Response packets
        MicroBit-->>Interface: Forward responses
        Interface-->>Supervisor: Process responses
        Supervisor-->>CLI: Format results
        CLI-->>User: Display results
    end
```

Sources: [README.rst:70-142](), [README.rst:189-257]()

## Command Line Interface Overview

BTLEjack provides a comprehensive command-line interface with various options:

| Option | Description |
|--------|-------------|
| `-s` | Scan for existing connections |
| `-f <addr>` | Follow a specific connection by access address |
| `-c <bdaddr/any>` | Capture new connections (specific or any) |
| `-j` | Jam a connection |
| `-t` | Hijack a connection |
| `-o <file>` | Export to PCAP file |
| `-x <format>` | Specify export format (ll_phdr, nordic, pcap) |
| `-w <fifo>` | Output to FIFO for live Wireshark analysis |
| `-d <device>` | Specify device path for sniffer(s) |
| `-z` | Flush the connection cache |
| `-i` | Install firmware on connected Micro:Bit devices |
| `-5` | Specify BLE 5.x connection mode |
| `-m <map>` | Specify channel map (optimization) |
| `-p <interval>` | Specify hop interval (optimization) |
| `-n <timeout>` | Control channel map recovery timeout |

Sources: [README.rst:45-53](), [README.rst:70-142](), [README.rst:300-314](), [CHANGELOG.md:1-5](), [CHANGELOG.md:8-10]()

## Conclusion

BTLEjack represents a powerful and flexible tool for BLE security analysis and research. By leveraging affordable hardware like BBC Micro:Bit devices, it provides capabilities previously available only in expensive commercial tools. The modular architecture allows for different operational modes, from passive monitoring to active manipulation of BLE connections.

For detailed installation instructions, see [Installation and Setup](#2), and for specific usage details of each feature, refer to the corresponding sections in [Core Functionality](#3).

Sources: [README.rst:1-7](), [README.rst:45-53]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/__init__.py](btlejack/__init__.py)
- [btlejack/version.py](btlejack/version.py)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing BTLEjack and setting up the required hardware. BTLEjack is a Bluetooth Low Energy Swiss-army knife that enables sniffing, jamming, and hijacking of BLE connections using BBC Micro:Bit devices as hardware interfaces. For information about using BTLEjack's features after installation, see [Core Functionality](#3).

## System Requirements

Before installing BTLEjack, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | UNIX-based system (e.g., Raspberry Pi, Linux) |
| Python | Version >3.5.2 |
| Hardware | 1-3 BBC Micro:Bit devices (3 recommended for optimal performance) |
| USB | One USB port per device (can use a passive hub) |

**Note**: While a single BBC Micro:Bit will work, using three devices significantly improves the ability to capture connection requests across all advertising channels.

Sources: [README.rst:10-13](), [setup.py:21-22]()

## Installation Process

### Software Installation

The BTLEjack software installation consists of the Python client package which communicates with the BBC Micro:Bit firmware to perform BLE operations.

```bash
sudo pip3 install btlejack
```

This installs the following dependencies:
- pyserial (for device communication)
- argparse (for command-line parsing)
- halo (for CLI interface elements)

Sources: [README.rst:20-24](), [setup.py:31-35]()

## Hardware Setup

### Supported Hardware Devices

BTLEjack supports the following hardware devices:

1. **BBC Micro:Bit** (primary supported device)
2. **Adafruit's Bluefruit LE sniffer**
3. **nRF51822 Eval Kit** (e.g., Waveshare BLE400)

The diagram below illustrates the hardware setup:

```mermaid
graph TD
    subgraph "Host System"
        A["Host Computer"]
    end
    
    subgraph "Sniffer Hardware"
        B["BBC Micro:Bit"]
        C["Bluefruit LE Sniffer (optional)"]
        D["nRF51822 Eval Kit (optional)"]
    end
    
    subgraph "Target Environment"
        E["BLE Target Devices"]
    end
    
    A -- "USB Connection" --> B
    A -- "USB Connection" --> C
    A -- "USB Connection" --> D
    
    B -- "BLE Radio" --> E
    C -- "BLE Radio" --> E
    D -- "BLE Radio" --> E
```

Sources: [README.rst:4-5](), [README.rst:13-15]()

### Multi-Device Setup

For optimal performance, it's recommended to connect three BBC Micro:Bit devices simultaneously. This allows BTLEjack to monitor all advertising channels in parallel, dramatically increasing the chance of capturing connection requests.

Sources: [README.rst:15]()

## Firmware Installation

### BBC Micro:Bit Firmware

After installing the BTLEjack software, you need to install the appropriate firmware on your hardware devices:

1. Connect your BBC Micro:Bit device(s) to your computer via USB
2. Mount them as mass storage devices (this should happen automatically in most systems)
3. Install the firmware using the BTLEjack installer command:

```bash
btlejack -i
```

This command:
- Identifies all connected Micro:Bit devices
- Determines the appropriate firmware version for each device
- Installs the firmware on all connected devices

The firmware installation process is illustrated below:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "BTLEjack CLI"
    participant MicroBit as "BBC Micro:Bit"
    
    User->>CLI: btlejack -i
    CLI->>MicroBit: Check firmware version
    CLI->>CLI: Select appropriate firmware
    CLI->>MicroBit: Flash firmware
    CLI->>User: Display result
```

Sources: [README.rst:27-34](), [__init__.py:204-221](), [__init__.py:222-263]()

### Alternative Hardware Firmware

For Adafruit's Bluefruit LE sniffer or nRF51822 Eval Kit:

1. Use an external SWD programmer to flash your device
2. Use the appropriate firmware file from the BTLEjack-firmware repository
3. The firmware file can be found at: https://github.com/virtualabs/btlejack-firmware/raw/master/dist/btlejack-firmware-ble400.hex

Sources: [README.rst:36-37]()

## Firmware Selection Logic

BTLEjack automatically selects the appropriate firmware based on the Micro:Bit interface version:

```mermaid
flowchart TD
    A["Detect Micro:Bit"] --> B["Read DETAILS.TXT"]
    B --> C{"Extract Interface Version"}
    
    C -->|"v234, v241, v249, v253"| D["Use btlejack-fw-v1.hex"]
    C -->|"v255, v256, v257, v258"| E["Use btlejack-fw-v2.hex"]
    C -->|"Unknown Version"| F["Display Error"]
    
    D --> G["Flash Firmware"]
    E --> G
```

Sources: [__init__.py:212-221](), [__init__.py:235-252]()

## Verification

To verify that your installation is working correctly:

1. Ensure all devices remain connected via USB
2. Run a basic command to test the setup:

```bash
btlejack -s
```

This command scans for active BLE connections and should display detected sniffers if the installation was successful.

Expected output:
```
BtleJack version X.X

[i] Detected sniffers:
 > Sniffer #0: fw version X.X
 > Sniffer #1: fw version X.X
 > Sniffer #2: fw version X.X

[i] Enumerating existing connections ...
```

Sources: [README.rst:38](), [README.rst:74-88]()

## System Architecture

The following diagram illustrates how the installed components interact:

```mermaid
graph TD
    subgraph "Host Software"
        A["btlejack CLI"] --> B["BTLEjack Core"]
        B --> C["Interface Handler"]
    end
    
    subgraph "Communication"
        C --> D["Serial Link"]
    end
    
    subgraph "Hardware"
        D --> E["Firmware"]
        E --> F["BLE Radio"]
    end
    
    subgraph "Target"
        F --> G["BLE Devices"]
    end
```

Sources: [System Architecture Diagram]()

## BTLEjack Installation Components

The BTLEjack installation consists of the following key components:

```mermaid
classDiagram
    class BTLEjackInstallation {
        +Python Package
        +Firmware Files
        +Hardware Devices
    }
    
    class PythonPackage {
        +btlejack/__init__.py
        +btlejack/version.py
        +btlejack/pcap.py
        +btlejack/ui.py
        +btlejack/link.py
    }
    
    class FirmwareFiles {
        +btlejack-fw-v1.hex
        +btlejack-fw-v2.hex
    }
    
    class HardwareDevices {
        +BBC Micro:Bit
        +Bluefruit LE Sniffer
        +nRF51822 Eval Kit
    }
    
    BTLEjackInstallation *-- PythonPackage
    BTLEjackInstallation *-- FirmwareFiles
    BTLEjackInstallation *-- HardwareDevices
```

Sources: [__init__.py:1-397](), [__init__.py:209-211](), [setup.py:41-42]()

## Troubleshooting

### Raspberry Pi Issues

If you are using a Raspberry Pi and have previously enabled virtual ethernet over USB (RNDIS):

1. Disable this feature by removing the following from configuration files:
   - Remove `dtoverlay=dwc2` from `boot/config.txt`
   - Remove `modules-load=dwc2,g_ether` from `boot/cmdline.txt`
2. Reboot your Raspberry Pi

This is necessary because the virtual ethernet interferes with the sniffers' USB connections.

### Connection Cache Issues

BTLEjack maintains a connection cache to store connection parameters. If you experience issues with previously seen connections:

1. Clear the connection cache using:
   ```bash
   btlejack -z
   ```

Sources: [README.rst:317-319](), [README.rst:289-298]()

### Device Not Found

If BTLEjack cannot detect your devices:

1. Ensure the devices are properly connected and mounted
2. Check if the device appears as a mass storage device
3. Verify you have sufficient permissions to access the device
4. Try reconnecting the device or using a different USB port

Sources: [README.rst:289-298](), [__init__.py:299-301]()

## Next Steps

After completing the installation and setup, you can proceed to use BTLEjack's core functionality. For detailed information about using BTLEjack to sniff, jam, and hijack BLE connections, see [Core Functionality](#3).

Sources: [README.rst:42-53]()

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/__init__.py](btlejack/__init__.py)

</details>



## Purpose and Scope

This document provides an overview of the main capabilities of BTLEjack, a Bluetooth Low Energy (BLE) Swiss-army knife for security analysis and penetration testing. It explains the core functions of scanning for connections, sniffing existing connections, recovering connection parameters, jamming, and hijacking. For detailed usage instructions for each feature, see the respective sub-pages [BLE Connection Sniffing](#3.1), [Connection Parameter Recovery](#3.2), [BLE Connection Jamming](#3.3), and [BLE Connection Hijacking](#3.4).

Sources: [README.rst:1-10](), [btlejack/__init__.py:1-10]()

## Key Capabilities Overview

BTLEjack provides five main capabilities that form its core functionality:

```mermaid
graph TD
    User["User"] --> CLI["Command Line Interface"]
    
    CLI --> Scan["Scan BLE Connections"]
    CLI --> Follow["Follow Existing Connection"]
    CLI --> Sniff["Sniff New Connections"]
    CLI --> Jam["Jam Connection"]
    CLI --> Hijack["Hijack Connection"]
    
    Scan --> Display["Display Active Connections"]
    
    Follow --> RecoverParams["Recover Connection Parameters"]
    RecoverParams --> PassiveSniff["Passive Sniffing"]
    
    Follow -.-> Jam
    Follow -.-> Hijack
    
    Hijack --> Interactive["Interactive Mode"]
    Interactive --> ServiceDiscovery["Service Discovery"]
    Interactive --> ReadValue["Read Values"]
    Interactive --> WriteValue["Write Values"]
    Interactive --> SendLL["Send Raw LL Packets"]
    
    Sniff --> CaptureConn["Capture New Connections"]
    
    subgraph "Output Options"
        PassiveSniff --> PCAP["PCAP Export"]
        CaptureConn --> PCAP
        PCAP --> Files["File Output"]
        PCAP --> Wireshark["Wireshark FIFO"]
    end
```

Sources: [README.rst:43-54](), [btlejack/__init__.py:48-188]()

## Scanning for BLE Connections

The connection scanning capability allows BTLEjack to identify existing BLE connections in the environment by scanning for access addresses currently in use.

**Command**: `-s` or `--scan-connections`

When executed, BTLEjack scans for BLE packets in the environment and displays a list of detected access addresses, along with signal strength and packet counts. This provides a starting point for further analysis.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (btlejack)"
    participant Supervisor as "AccessAddressSniffer"
    participant Interface as "Interface Layer"
    participant Sniffer as "Micro:Bit Sniffer"
    
    User->>CLI: btlejack -s
    CLI->>Supervisor: Create AccessAddressSniffer
    Supervisor->>Interface: scan_access_addresses()
    Interface->>Sniffer: Send scan command
    
    loop Scanning
        Sniffer->>Interface: Report access address
        Interface->>Supervisor: on_access_address()
        Supervisor->>CLI: Display access address, RSSI, packet count
    end
```

Sources: [README.rst:70-88](), [btlejack/__init__.py:296-301]()

## Following Existing Connections

Once an access address is identified, BTLEjack can follow an existing connection to recover all connection parameters and sniff the communication between devices.

**Command**: `-f <access_address>` or `--follow <access_address>`

When following a connection, BTLEjack performs the following steps:
1. Synchronizes with the specified access address
2. Recovers the CRCInit value 
3. Recovers the channel map
4. Recovers hop interval and hop increment values
5. Begins passive sniffing of the connection

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (btlejack)"
    participant Supervisor as "ConnectionRecovery"
    participant Interface as "Interface Layer"
    participant Sniffer as "Micro:Bit Sniffer"
    participant Cache as "Session Cache"
    
    User->>CLI: btlejack -f 0xAABBCCDD
    CLI->>Cache: Check for cached parameters
    
    alt Parameters in cache
        Cache->>CLI: Return cached parameters
    end
    
    CLI->>Supervisor: Create ConnectionRecovery
    Supervisor->>Interface: recover_crcinit(access_address)
    Interface->>Sniffer: Command to recover CRCInit
    Sniffer-->>Interface: CRCInit value
    Interface-->>Supervisor: on_crc(crc)
    
    Supervisor->>Interface: recover_chm()
    Interface->>Sniffer: Command to recover Channel Map
    Sniffer-->>Interface: Channel Map
    Interface-->>Supervisor: on_chm(chm)
    
    Supervisor->>Interface: recover_hop()
    Interface->>Sniffer: Command to recover Hop parameters
    Sniffer-->>Interface: Hop interval and increment
    Interface-->>Supervisor: on_hopinterval/on_hopincrement
    
    Supervisor->>Cache: Store connection parameters
    
    loop Sniffing
        Sniffer-->>Interface: BLE packets
        Interface-->>Supervisor: on_ll_packet(packet)
        Supervisor-->>CLI: Display packet data
    end
```

Sources: [README.rst:90-110](), [btlejack/__init__.py:303-347]()

## Sniffing New Connections

BTLEjack can monitor for new BLE connections being established between devices.

**Command**: `-c <bd_address>` or `--connreq <bd_address>` (use "any" to capture any new connection)

When sniffing for new connections, BTLEjack:
1. Monitors BLE advertising channels for connection requests
2. When a connection request is detected, extracts all connection parameters
3. Automatically follows the new connection

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (btlejack)"
    participant Supervisor as "ConnectionSniffer"
    participant Interface as "Interface Layer"
    participant Sniffer as "Micro:Bit Sniffer"
    
    User->>CLI: btlejack -c any
    CLI->>Supervisor: Create ConnectionSniffer
    Supervisor->>Interface: sniff_connection()
    Interface->>Sniffer: Command to monitor advertising channels
    
    loop Monitoring
        Sniffer-->>Interface: CONNECT_REQ packet
        Interface-->>Supervisor: on_connection(parameters)
        Supervisor-->>CLI: Display connection details
        
        Note over Supervisor,Interface: Begin sniffing the new connection
    end
```

Sources: [README.rst:114-146](), [btlejack/__init__.py:352-370]()

## Connection Jamming

BTLEjack allows jamming an existing BLE connection, disrupting the communication between devices.

**Command**: `-f <access_address> -j` (must be used with the follow command)

When jamming a connection, BTLEjack:
1. First recovers all connection parameters (as in the "follow" mode)
2. Activates the jamming feature on the sniffer
3. The sniffer transmits interference on the connection's frequency hopping sequence

This feature is useful for testing device behavior when connections are disrupted or for denial-of-service testing.

Sources: [README.rst:148-155]()

## Connection Hijacking

One of BTLEjack's most powerful features is its ability to hijack an existing BLE connection, allowing the user to interact with a connected device.

**Command**: `-f <access_address> -t` (must be used with the follow command)

The hijacking process:
1. Recovers all connection parameters (as in the "follow" mode)
2. Takes over the connection from the master device
3. Provides an interactive prompt for controlling the connection

The interactive prompt supports several commands:
- `discover`: Enumerate services and characteristics
- `read`: Read values from specific handles
- `write`: Write values to specific handles
- `ll`: Send raw link-layer packets

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (btlejack)"
    participant Recovery as "ConnectionRecovery"
    participant Interface as "Interface Layer"
    participant Sniffer as "Micro:Bit Sniffer"
    participant Slave as "BLE Slave Device"
    
    User->>CLI: btlejack -f 0xAABBCCDD -t
    CLI->>Recovery: Create ConnectionRecovery(hijack=True)
    Recovery->>Interface: recover_connection_parameters()
    
    Note over Recovery,Interface: After parameters recovered
    
    Recovery->>Interface: enable_hijacking(True)
    Interface->>Sniffer: Enable hijacking mode
    Sniffer->>Slave: Take over connection
    
    alt Hijacking successful
        Sniffer-->>Interface: Hijacking confirmed
        Interface-->>Recovery: Hijacking successful
        Recovery-->>CLI: Display interactive prompt
        
        loop Interactive session
            User->>CLI: discover/read/write/ll commands
            CLI->>Recovery: Process command
            Recovery->>Interface: send_packet()
            Interface->>Sniffer: Forward command
            Sniffer->>Slave: Send BLE packets
            Slave-->>Sniffer: Response
            Sniffer-->>Interface: Response packets
            Interface-->>Recovery: process_response()
            Recovery-->>CLI: Display result
        end
    end
```

Sources: [README.rst:157-257](), [btlejack/__init__.py:303-347]()

## PCAP Export and Wireshark Integration

BTLEjack supports exporting captured BLE packets to PCAP files for later analysis or sending them directly to Wireshark via a FIFO (named pipe).

**Commands**:
- `-o <filename>` or `--output <filename>`: Specify output file
- `-w <fifo_path>` or `--wireshark-fifo <fifo_path>`: Specify FIFO path for Wireshark
- `-x <format>` or `--output-format <format>`: Specify output format (ll_phdr, nordic, or pcap)

These capabilities enable integration with existing Bluetooth analysis tools and can assist in extracting encryption keys from captured connection data using tools like Crackle.

For more detailed information on PCAP export and Wireshark integration, see [PCAP Export and Wireshark Integration](#3.5).

Sources: [README.rst:260-315](), [btlejack/__init__.py:280-293]()

## Command Options Summary

The following table summarizes the core command options available in BTLEjack:

| Option | Long Option | Description | Required Parameters |
|--------|-------------|-------------|---------------------|
| `-s` | `--scan-connections` | Scan for active BLE connections | None |
| `-f` | `--follow` | Follow an existing connection | Access Address (hex) |
| `-c` | `--connreq` | Sniff for new connections | BD Address or "any" |
| `-j` | `--jamming` | Jam an active connection | Used with `-f` |
| `-t` | `--hijack` | Hijack an active connection | Used with `-f` |
| `-o` | `--output` | Save captured packets to file | Filename |
| `-w` | `--wireshark-fifo` | Send packets to Wireshark | FIFO path |
| `-x` | `--output-format` | Specify PCAP format | "ll_phdr", "nordic", or "pcap" |
| `-d` | `--device` | Specify a sniffer device | Device path |
| `-m` | `--channel-map` | Set channel map | Channel map (hex) |
| `-p` | `--hop-interval` | Set hop interval | Interval (decimal) |
| `-k` | `--crc` | Set CRCInit value | CRCInit (hex) |
| `-z` | `--clear` | Clear cached connections | None |
| `-i` | `--install` | Install firmware on sniffers | None |

Sources: [btlejack/__init__.py:52-187]()

## Core Components and Code Structure

The core functionality of BTLEjack is implemented through several key components:

```mermaid
classDiagram
    class CommandLineInterface {
        parse_arguments()
        setup_supervisor()
        process_packets()
    }
    
    class Supervisor {
        +process_packets()
        +on_packet_received()
    }
    
    class AccessAddressSniffer {
        +on_access_address()
    }
    
    class ConnectionRecovery {
        +on_crc()
        +on_chm()
        +on_hopinterval()
        +on_hopincrement()
        +jam()
        +hijack()
    }
    
    class ConnectionSniffer {
        +on_connection()
        +sniff()
    }
    
    class AbstractInterface {
        +scan_access_addresses()
        +recover_crcinit()
        +recover_chm()
        +recover_hop()
        +sniff_connection()
    }
    
    class SingleSnifferInterface {
        +send_packet()
        +read_packet()
    }
    
    class MultiSnifferInterface {
        +enable_jamming()
        +enable_hijacking()
    }
    
    class PcapWriter {
        +write_packet()
    }
    
    class SessionCache {
        +store_connection()
        +find_connection()
        +clear()
    }
    
    CommandLineInterface --> Supervisor
    Supervisor <|-- AccessAddressSniffer
    Supervisor <|-- ConnectionRecovery
    Supervisor <|-- ConnectionSniffer
    
    Supervisor --> AbstractInterface
    AbstractInterface <|-- SingleSnifferInterface
    AbstractInterface <|-- MultiSnifferInterface
    
    ConnectionRecovery --> PcapWriter
    CommandLineInterface --> SessionCache
    ConnectionRecovery --> SessionCache
```

Sources: [btlejack/__init__.py:1-397]()

---

# Page: BLE Connection Sniffing

# BLE Connection Sniffing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/jobs.py](btlejack/jobs.py)
- [btlejack/supervisors.py](btlejack/supervisors.py)
- [btlejack/ui.py](btlejack/ui.py)

</details>



This page documents how BTLEjack scans for and sniffs Bluetooth Low Energy (BLE) connections. It covers both sniffing existing connections (connection recovery) and capturing new connections as they are established. For information about connection parameter recovery mechanics, see [Connection Parameter Recovery](#3.2), and for hijacking connections, see [BLE Connection Hijacking](#3.4).

## Overview

BTLEjack offers two primary modes for connection sniffing:

1. **Existing Connection Sniffing**: Scans for and identifies active BLE connections in the vicinity by their access addresses, then recovers the connection parameters to follow the data exchange.

2. **New Connection Sniffing**: Monitors BLE advertising channels to capture connection requests and automatically follow newly established connections.

Both modes leverage BBC Micro:Bit devices running custom firmware that interfaces with BTLEjack's software components.

```mermaid
flowchart TB
    subgraph "Connection Sniffing Workflows"
        direction TB
        
        subgraph "Existing Connection Recovery"
            direction TB
            scan["Scan for Access Addresses"] --> choose["Select Access Address"]
            choose --> recover["Recover Connection Parameters"]
            recover --> follow1["Follow Connection"]
        end
        
        subgraph "New Connection Sniffing"
            direction TB
            monitor["Monitor Advertising Channels"] --> detect["Detect Connection Request"]
            detect --> extract["Extract Connection Parameters"]
            extract --> follow2["Follow Connection"]
        end
    end
    
    user([User]) --> cmd1["btlejack -s"]
    user --> cmd2["btlejack -f {access_address}"]
    user --> cmd3["btlejack -c {bd_address}"]
    
    cmd1 --> scan
    cmd2 --> recover
    cmd3 --> monitor
    
    follow1 --> packets["Capture LL Data Packets"]
    follow2 --> packets
    
    packets --> export["Export to PCAP / Live Wireshark"]
```

Sources: [btlejack/supervisors.py:71-132](), [btlejack/supervisors.py:134-405](), [btlejack/supervisors.py:407-559](), [README.rst:70-140]()

## Connection Sniffing Components

BTLEjack uses a layered architecture for connection sniffing, with specialized classes handling different aspects of the process:

```mermaid
classDiagram
    class Supervisor {
        +process_packets()
        +on_packet_received()
        +send_packet()
        +on_ll_packet()
    }
    
    class AccessAddressSniffer {
        +on_access_address()
    }
    
    class ConnectionRecovery {
        +on_crc()
        +on_chm()
        +on_hopinterval()
        +on_hopincrement()
    }
    
    class ConnectionSniffer {
        +on_connection()
        +sniff()
    }
    
    class CLIAccessAddressSniffer {
        -output
        -verbose
    }
    
    class CLIConnectionRecovery {
        -output
        -debug
        -verbose
        -spinner
    }
    
    class CLIConnectionSniffer {
        -output
        -verbose
    }
    
    Supervisor <|-- AccessAddressSniffer
    Supervisor <|-- ConnectionRecovery
    Supervisor <|-- ConnectionSniffer
    
    AccessAddressSniffer <|-- CLIAccessAddressSniffer
    ConnectionRecovery <|-- CLIConnectionRecovery
    ConnectionSniffer <|-- CLIConnectionSniffer
```

Sources: [btlejack/supervisors.py:26-69](), [btlejack/ui.py:331-678]()

### Key Components:

1. **Supervisor Classes**:
   - `AccessAddressSniffer`: Scans for and identifies active BLE connections by their access addresses
   - `ConnectionRecovery`: Recovers parameters of existing connections to enable following
   - `ConnectionSniffer`: Detects connection requests on advertising channels to capture new connections

2. **Hardware Interface Classes**:
   - `SingleSnifferInterface`: Manages communication with a single sniffer device
   - `MultiSnifferInterface`: Coordinates multiple sniffers for parallel operations

3. **UI Classes**:
   - `CLIAccessAddressSniffer`: Command-line interface for scanning access addresses
   - `CLIConnectionRecovery`: Command-line interface for connection recovery
   - `CLIConnectionSniffer`: Command-line interface for new connection sniffing

Sources: [btlejack/supervisors.py:26-559](), [btlejack/jobs.py:13-357](), [btlejack/ui.py:331-678]()

## Scanning for Existing Connections

To identify existing BLE connections, BTLEjack scans for access addresses, which are 32-bit values that uniquely identify a link between two BLE devices.

### Command Usage

```
btlejack -s
```

This command initializes the `AccessAddressSniffer` to scan for access addresses. The output shows the signal strength (in dBm), access address (in hex), and packet count for each detected connection.

### Access Address Scanning Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLIAccessAddressSniffer"
    participant Sniffer as "AccessAddressSniffer"
    participant Interface as "SingleSnifferInterface"
    participant Hardware as "Micro:Bit Device"
    
    User->>CLI: btlejack -s
    CLI->>Sniffer: __init__()
    Sniffer->>Interface: scan_access_addresses()
    Interface->>Hardware: ScanConnectionsCommand()
    
    Hardware-->>Interface: AccessAddressNotification
    Interface-->>Sniffer: on_packet_received()
    Sniffer-->>CLI: on_access_address()
    CLI-->>User: "[ -XX dBm] 0xAAAAAAAA | pkts: N"
    
    Note over CLI,Hardware: Process repeats for each detected access address
```

Sources: [btlejack/supervisors.py:71-132](), [btlejack/ui.py:331-364](), [btlejack/jobs.py:60-68](), [README.rst:70-90]()

## Following an Existing Connection

Once an access address is identified, BTLEjack can follow the connection to capture the exchanged packets.

### Command Usage

```
btlejack -f <access_address>
```

This command instantiates the `ConnectionRecovery` to recover the connection parameters for the specified access address. It recovers parameters in the following sequence:

1. CRCInit (CRC initialization value)
2. Channel Map (which data channels are used)
3. Hop Interval (interval between hopping)
4. Hop Increment (increment for hop selection)

For BLE 5.x connections with CSA #2, it also recovers the PRNG counter state.

### Parameter Recovery Workflow

```mermaid
stateDiagram-v2
    [*] --> RECOVER_CRC: "-f <access_address>"
    
    RECOVER_CRC --> RECOVER_CHM: CRCInit recovered
    RECOVER_CRC --> RECOVER_CCHM: CRCInit recovered (multiple interfaces)
    
    RECOVER_CCHM --> RECOVER_HOPINTER: Channel Map recovered
    RECOVER_CHM --> RECOVER_HOPINTER: Channel Map recovered
    
    RECOVER_HOPINTER --> RECOVER_HOPINC: Hop Interval recovered (BLE 4.x)
    RECOVER_HOPINTER --> RECOVER_PRNG: Hop Interval recovered (BLE 5.x)
    
    RECOVER_HOPINC --> FOLLOWING: Hop Increment recovered
    RECOVER_PRNG --> FOLLOWING: PRNG state recovered
    
    FOLLOWING --> [*]: Capture packets
```

Sources: [btlejack/supervisors.py:134-405](), [btlejack/ui.py:449-678](), [README.rst:90-110]()

### Connection Recovery Process

The connection recovery proceeds through multiple states:
1. `STATE_RECOVER_CRC`: Recovering the CRC initialization value
2. `STATE_RECOVER_CHM` or `STATE_RECOVER_CCHM`: Recovering the channel map (standard or collaborative)
3. `STATE_RECOVER_HOPINTER`: Recovering the hop interval
4. `STATE_RECOVER_HOPINC`: Recovering the hop increment (BLE 4.x)
5. `STATE_RECOVER_PRNG`: Recovering the PRNG state (BLE 5.x with CSA #2)
6. `STATE_FOLLOWING`: Actively following the connection

BTLEjack provides real-time status updates during this process:

```
[i] Synchronizing with connection 0xdda4845e ...
✓ CRCInit: 0x2a035e
✓ Channel Map = 0x1fffffffff
✓ Hop interval = 39
✓ Hop increment = 15
[i] Synchronized, packet capture in progress ...
```

Once synchronized, BTLEjack captures and displays Link Layer data packets in real-time.

Sources: [btlejack/supervisors.py:134-405](), [btlejack/ui.py:504-619](), [README.rst:90-110]()

## Sniffing New Connections

BTLEjack can also monitor advertising channels to capture new connections as they are established.

### Command Usage

```
btlejack -c any                # Sniff any new connection
btlejack -c 03:e1:f0:00:11:22  # Sniff connections involving a specific device
```

This command initializes the `ConnectionSniffer` to monitor advertising channels for connection requests. When a connection request is detected, BTLEjack extracts all connection parameters and starts following the new connection.

### New Connection Sniffing Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLIConnectionSniffer"
    participant Sniffer as "ConnectionSniffer"
    participant Interface as "MultiSnifferInterface"
    participant Hardware as "Multiple Micro:Bit Devices"
    
    User->>CLI: btlejack -c any
    CLI->>Sniffer: __init__()
    Sniffer->>Interface: sniff_connection(bd_address)
    Interface->>Hardware: Deploy sniffers on channels 37, 38, 39
    
    Hardware-->>Interface: ConnectionRequestNotification
    Interface-->>Sniffer: on_packet_received()
    Sniffer-->>CLI: on_connection()
    CLI-->>User: Display connection details
    
    Note over CLI,Hardware: Start capturing packets from the new connection
```

Sources: [btlejack/supervisors.py:407-559](), [btlejack/ui.py:366-446](), [btlejack/jobs.py:119-125](), [README.rst:114-140]()

### Connection Parameters Extraction

When a new connection is established, BTLEjack extracts and displays all connection parameters:

```
LL Data: 05 22 df b4 6f 95 c5 55 c0 0a f6 99 23 40 1d 7b 2f 0a 9a f4 93 01 12 00 27 00 00 00 d0 07 ff ff ff ff 1f 0b
[i] Got CONNECT_REQ packet from 55:c5:95:6f:b4:df to 40:23:99:f6:0a:c0
 |-- Access Address: 0x0a2f7b1d
 |-- CRC Init value: 0x93f49a
 |-- Hop interval: 39
 |-- Hop increment: 11
 |-- Channel Map: 1fffffffff
 |-- Timeout: 20000 ms
```

These parameters are used to follow the new connection and capture packets.

Sources: [btlejack/ui.py:384-401](), [README.rst:127-135]()

## Using Multiple Sniffers for Enhanced Performance

BTLEjack can leverage multiple BBC Micro:Bit devices to enhance connection sniffing performance:

1. **For New Connection Sniffing**: Multiple sniffers can monitor different advertising channels simultaneously (37, 38, 39), increasing the chances of capturing connection requests.

2. **For Channel Map Recovery**: Multiple sniffers can recover different segments of the channel map in parallel, significantly speeding up the recovery process.

The `MultiSnifferInterface` class manages the distribution of tasks across available sniffers:

```mermaid
flowchart TD
    user([User]) --> cmd["btlejack command"]
    cmd --> multi["MultiSnifferInterface"]
    
    multi --> sniff1["Sniffer #1"]
    multi --> sniff2["Sniffer #2"]
    multi --> sniff3["Sniffer #3"]
    
    sniff1 --> ch37["Channel 37"]
    sniff2 --> ch38["Channel 38"]
    sniff3 --> ch39["Channel 39"]
    
    ch37 --> results["Aggregate Results"]
    ch38 --> results
    ch39 --> results
    
    results --> display["Display to User"]
```

Sources: [btlejack/jobs.py:137-357](), [README.rst:15-16](), [README.rst:111-112]()

## PCAP Export and Real-time Analysis

BTLEjack can export captured packets to PCAP files for further analysis in tools like Wireshark:

```
btlejack -f 0xac56bc12 -x nordic -o capture.nordic.pcap
```

It also supports real-time packet analysis through FIFO pipes:

```
btlejack -c any -w /tmp/blepipe
```

For more details about PCAP export and Wireshark integration, see [PCAP Export and Wireshark Integration](#3.5).

Sources: [README.rst:260-315]()

## BLE 5.x Support

BTLEjack supports sniffing BLE 5.x connections with the following limitations:
- Only supports the 1Mbps Uncoded PHY
- Does not support channel map updates

To sniff existing BLE 5.x connections, use the `-5` flag:

```
btlejack -f 0x11223344 -5
```

For more details about BLE 5.x support, see [BLE 5 Support](#7).

Sources: [README.rst:320-388]()

## Table of Connection Sniffing Commands

| Command | Description | Example |
|---------|-------------|---------|
| `-s` | Scan for existing connections | `btlejack -s` |
| `-f <access_address>` | Follow an existing connection | `btlejack -f 0xdda4845e` |
| `-c any` | Sniff for any new connections | `btlejack -c any` |
| `-c <bd_address>` | Sniff for connections involving a specific device | `btlejack -c 03:e1:f0:00:11:22` |
| `-5` | Enable BLE 5.x support (for existing connections) | `btlejack -f 0x11223344 -5` |
| `-o <filename>` | Export captured packets to a PCAP file | `btlejack -f 0xdda4845e -o capture.pcap` |
| `-w <fifo_path>` | Output packets to a FIFO for real-time analysis | `btlejack -f 0xdda4845e -w /tmp/blepipe` |
| `-x <format>` | Specify PCAP export format (`pcap`, `nordic`, or `ll_phdr`) | `btlejack -f 0xdda4845e -x nordic -o capture.pcap` |

Sources: [README.rst:45-53](), [README.rst:70-140](), [README.rst:260-315](), [README.rst:320-388]()

---

# Page: Connection Parameter Recovery

# Connection Parameter Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/jobs.py](btlejack/jobs.py)
- [btlejack/supervisors.py](btlejack/supervisors.py)
- [btlejack/ui.py](btlejack/ui.py)

</details>



This document describes how BTLEjack recovers the core parameters necessary to follow and manipulate existing Bluetooth Low Energy (BLE) connections. For information about initiating connection sniffing, see [BLE Connection Sniffing](#3.1). For details on using recovered parameters for jamming or hijacking, see [BLE Connection Jamming](#3.3) and [BLE Connection Hijacking](#3.4).

## Overview

To monitor, jam, or hijack an existing BLE connection, BTLEjack needs to recover several critical connection parameters:

1. **CRCInit** (CRC initialization value) - Used for validating packet integrity
2. **Channel Map** - Defines which of the 37 data channels are used
3. **Hop Interval** - Time between channel switches (in units of 1.25ms)
4. **Hop Increment** - Determines the pattern of channel hopping
5. **PRNG State** (for BLE 5) - Internal counter for the Channel Selection Algorithm #2

These parameters are not openly broadcast but must be recovered through observation and analysis of the connection's radio traffic.

## Recovery Workflow

The connection parameter recovery process follows a specific sequential workflow:

```mermaid
flowchart TD
    AA[Access Address] --> CRCI["CRCInit Recovery"]
    CRCI --> CHM["Channel Map Recovery"]
    CHM --> HI["Hop Interval Recovery"]
    
    subgraph "BLE 4.x Path"
        HI --> HINC["Hop Increment Recovery"]
        HINC --> Complete["Parameters Complete"]
    end
    
    subgraph "BLE 5.x Path"
        HI --> PRNG["PRNG State Recovery"]
        PRNG --> Complete
    end
    
    Complete --> SNIFF["Passive Sniffing"]
    Complete --> JAM["Jamming"]
    Complete --> HIJACK["Hijacking"]
    
    class AA,CRCI,CHM,HI,HINC,PRNG important;
```

Sources: [supervisors.py:133-398](), [ui.py:449-678]()

## Parameter Recovery Implementation

BTLEjack uses a state machine approach to recover parameters in sequence:

```mermaid
stateDiagram-v2
    [*] --> STATE_RECOVER_CRC: Initial State
    
    STATE_RECOVER_CRC --> STATE_RECOVER_CCHM: CRC recovered (collaborative mode)
    STATE_RECOVER_CRC --> STATE_RECOVER_CHM: CRC recovered (single sniffer)
    
    STATE_RECOVER_CCHM --> STATE_RECOVER_HOPINTER: Channel map combined
    STATE_RECOVER_CHM --> STATE_RECOVER_HOPINTER: Channel map recovered
    
    STATE_RECOVER_HOPINTER --> STATE_RECOVER_HOPINC: BLE 4.x
    STATE_RECOVER_HOPINTER --> STATE_RECOVER_PRNG: BLE 5.x
    
    STATE_RECOVER_HOPINC --> STATE_FOLLOWING: Hop increment recovered
    STATE_RECOVER_PRNG --> STATE_FOLLOWING: PRNG state recovered
    
    STATE_FOLLOWING --> STATE_HIJACKING: Enable hijacking
    STATE_HIJACKING --> STATE_HIJACKED: Hijack successful
    STATE_HIJACKING --> STATE_IDLE: Hijack failed
```

Sources: [supervisors.py:142-149](), [supervisors.py:226-332]()

### Core Recovery Classes

The parameter recovery is managed by two primary classes:

1. **ConnectionRecovery** - Core supervisor that manages the recovery state machine
2. **CLIConnectionRecovery** - UI extension that handles user interaction and feedback

The recovery process utilizes hardware interfaces to interact with one or more connected BBC Micro:Bit devices running the BTLEjack firmware.

Sources: [supervisors.py:134-398](), [ui.py:449-678]()

## CRCInit Recovery

CRCInit is a 24-bit value used to initialize the CRC calculation when verifying packet integrity.

### Recovery Process

1. The recovery starts with a known Access Address (AA) for the target connection
2. BTLEjack sends a command to the hardware interface to begin CRCInit recovery
3. The sniffer listens for packets with the specified AA and attempts to derive the CRCInit value
4. When found, a `CrcNotification` packet is sent from the hardware to BTLEjack

```mermaid
sequenceDiagram
    participant User
    participant CLIConnectionRecovery
    participant SingleSnifferInterface
    participant Link
    participant Firmware
    
    User->>CLIConnectionRecovery: btlejack -f 0xAABBCCDD
    CLIConnectionRecovery->>SingleSnifferInterface: recover_crcinit(access_address)
    SingleSnifferInterface->>Link: write(RecoverCrcInitCommand)
    Link->>Firmware: Send command via serial
    
    Firmware-->>Link: CrcNotification
    Link-->>SingleSnifferInterface: Packet received
    SingleSnifferInterface-->>CLIConnectionRecovery: on_crc(crc_value)
    CLIConnectionRecovery-->>User: "✓ CRCInit: 0x123456"
```

Sources: [jobs.py:70-78](), [supervisors.py:227-249](), [ui.py:519-541]()

## Channel Map Recovery

The channel map is a 37-bit value specifying which of the BLE data channels (0-36) are used by the connection.

### Recovery Process

1. After CRCInit recovery, BTLEjack starts channel map recovery
2. With multiple sniffers, BTLEjack uses a collaborative approach:
   - Available channels (0-36) are divided among the connected sniffers
   - Each sniffer monitors its assigned range of channels
   - Results are combined to form the complete channel map
3. The channel map is represented as a 5-byte bitmap

### Collaborative Channel Map Recovery

```mermaid
flowchart TD
    subgraph "Host System"
        Recovery["ConnectionRecovery Supervisor"]
        Interface["MultiSnifferInterface"]
    end
    
    subgraph "Devices"
        Sniffer1["Sniffer #1\nChannels 0-12"]
        Sniffer2["Sniffer #2\nChannels 13-24"]
        Sniffer3["Sniffer #3\nChannels 25-36"]
    end
    
    Recovery-->Interface
    Interface-->Sniffer1
    Interface-->Sniffer2
    Interface-->Sniffer3
    
    Sniffer1-->"Channel Usage Data"-->Interface
    Sniffer2-->"Channel Usage Data"-->Interface
    Sniffer3-->"Channel Usage Data"-->Interface
    
    Interface-->"Complete Channel Map"-->Recovery
```

Sources: [jobs.py:308-329](), [supervisors.py:250-304](), [ui.py:542-562]()

## Hop Interval and Increment Recovery

These parameters control the channel hopping pattern in the connection:

- **Hop Interval**: Time between channel switches (in 1.25ms units)
- **Hop Increment**: Value used in the algorithm that determines the sequence of channels

### Recovery Process

1. After channel map recovery, BTLEjack initiates hop parameter recovery
2. The sniffer monitors the connection traffic to determine the timing of channel switches
3. By analyzing the pattern of channels used, the hop increment is calculated
4. For BLE 5 connections, the PRNG counter state is recovered instead of hop increment

```mermaid
sequenceDiagram
    participant CR as ConnectionRecovery
    participant SI as SingleSnifferInterface
    participant FW as Firmware
    
    CR->>SI: recover_hop(access_address, crc, chm)
    SI->>FW: RecoverHopCommand
    FW-->>SI: HopIntervalNotification
    SI-->>CR: on_hopinterval(interval)
    
    alt BLE 4.x
        FW-->>SI: HopIncrementNotification
        SI-->>CR: on_hopincrement(increment)
        CR->>CR: STATE_FOLLOWING
    else BLE 5.x
        CR->>SI: recover_prng(access_address, crc, chm, interval)
        SI->>FW: RecoverBle5Prng
        FW-->>SI: Csa2PrngNotification
        SI-->>CR: on_prng_state(state)
        CR->>CR: STATE_FOLLOWING
    end
```

Sources: [supervisors.py:305-374](), [ui.py:571-619](), [jobs.py:94-116]()

## BLE 5 Specific Recovery

BLE 5 introduced a new Channel Selection Algorithm (CSA #2) that uses a different method for determining the hopping sequence.

### PRNG State Recovery

For BLE 5 connections, after recovering the hop interval, BTLEjack needs to recover the internal PRNG counter state:

1. Using the access address, CRCInit, channel map, and hop interval
2. The firmware calculates the internal counter value of the PRNG
3. Once recovered, BTLEjack can predict future channel sequences

```mermaid
flowchart TD
    subgraph "BLE 5 Recovery"
        direction LR
        AA["Access Address"]:::important
        CRC["CRCInit"]:::important
        CHM["Channel Map"]:::important
        HI["Hop Interval"]:::important
        
        AA & CRC & CHM & HI --> PRNG["PRNG Counter\nRecovery"]
        PRNG --> CSS["Complete Channel\nSequence Sync"]
    end
    
    classDef important stroke-width:2px;
```

Sources: [jobs.py:106-116](), [ui.py:579-611](), [supervisors.py:293-296]()

## Technical Implementation

### Connection Recovery Supervisor

The core of parameter recovery is implemented in the `ConnectionRecovery` class, which:
- Manages the state machine for the recovery process
- Processes notification packets from the sniffers
- Provides callbacks for each recovered parameter

The recovery process is exposed to users through the `CLIConnectionRecovery` class which:
- Provides a command-line interface with progress indicators
- Formats and displays recovered parameters
- Offers options for further actions (sniffing, jamming, hijacking)

### Hardware Interface Management

BTLEjack can utilize multiple hardware sniffers in parallel to accelerate the recovery process:

- `SingleSnifferInterface` - Manages a single hardware device
- `MultiSnifferInterface` - Coordinates multiple devices for collaborative recovery

## Usage Example

```
$ btlejack -f 0xdda4845e
BtleJack version 2.0

[i] Detected sniffers:
 > Sniffer #0: fw version 2.0

[i] Synchronizing with connection 0xdda4845e ...
✓ CRCInit: 0x2a035e
✓ Channel Map = 0x1fffffffff
✓ Hop interval = 39
✓ Hop increment = 15
[i] Synchronized, packet capture in progress ...
LL Data: 02 07 03 00 04 00 0a 03 00
```

Sources: [README.rst:94-115]()

## Recovery Performance

The parameter recovery performance is affected by several factors:

| Factor | Impact |
|--------|--------|
| Number of sniffers | More sniffers result in faster channel map recovery |
| Channel usage | Connections using fewer channels are faster to recover |
| Hop interval | Short hop intervals may require longer monitoring |
| Signal strength | Stronger signals result in more reliable recovery |
| BLE version | BLE 5 connections require additional recovery steps |

When using three sniffers (recommended), channel map recovery is significantly accelerated because each sniffer can monitor approximately one-third of the BLE data channels in parallel.

Sources: [README.rst:15-16](), [jobs.py:308-329]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Unable to recover CRCInit | Ensure the connection is active and the access address is correct |
| Incomplete channel map | Increase monitoring time or use more sniffers |
| Incorrect hop parameters | Ensure proper CRCInit and channel map recovery first |
| BLE 5 connection issues | Verify that the connection uses 1Mbps Uncoded PHY (other PHYs not supported) |

Sources: [README.rst:76-127](), [README.rst:319-344]()

---

# Page: BLE Connection Jamming

# BLE Connection Jamming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/supervisors.py](btlejack/supervisors.py)
- [btlejack/ui.py](btlejack/ui.py)

</details>



## Purpose and Scope

This document explains how to use BTLEjack's Bluetooth Low Energy (BLE) connection jamming capabilities. Jamming allows you to intentionally disrupt communication between connected BLE devices by transmitting interference signals on the channels they are communicating over. This functionality is useful for security testing and understanding BLE protocol robustness.

For information about capturing BLE traffic without disruption, see [BLE Connection Sniffing](#3.1). For taking control of a connection after jamming, see [BLE Connection Hijacking](#3.4).

## Overview of BLE Jamming

BLE jamming in BTLEjack works by first synchronizing with an existing connection by recovering its parameters, then transmitting interference on the same channels the target devices are using to communicate. Because BLE uses frequency hopping to communicate across different channels, successful jamming requires precise timing and knowledge of the channel hopping sequence.

```mermaid
flowchart TD
    subgraph "Jamming Process"
        direction TB
        Start["User Command\nbtlejack -f 0xAAAAAAAA -j"] --> RecoverParams["Recover Connection Parameters"]
        RecoverParams --> Sync["Synchronize with Connection"] 
        Sync --> EnableJamming["Enable Jamming Mode"]
        EnableJamming --> Transmit["Transmit Interference on\nTarget Channels"]
    end
    
    subgraph "Connection Parameters"
        AA["Access Address\n(0xAAAAAAAA)"]
        CRC["CRC Init"]
        CHM["Channel Map"]
        HI["Hop Interval"]
        HINC["Hop Increment"]
    end
    
    RecoverParams --> AA & CRC & CHM & HI & HINC
```

Sources: [README.rst:148-153](), [btlejack/supervisors.py:210-217](), [btlejack/ui.py:599-601]()

## Prerequisites for Jamming

Before you can jam a BLE connection, BTLEjack needs to:

1. Identify the connection's access address
2. Recover the CRC initialization value
3. Determine the channel map
4. Calculate the hop interval and hop increment (for BLE 4.x)
5. Recover the PRNG counter state (for BLE 5.x)

These parameters allow BTLEjack to synchronize with the connection's frequency hopping pattern, which is necessary for effective jamming.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLIConnectionRecovery"
    participant CR as "ConnectionRecovery"
    participant Interface as "MultiSnifferInterface"
    participant Hardware as "Micro:Bit Hardware"
    participant Target as "Target BLE Devices"
    
    User->>CLI: btlejack -f 0xAAAAAAAA -j
    CLI->>CR: initialize(_jamming=True)
    CR->>Interface: recover_crcinit(access_address)
    Interface->>Hardware: Send command
    Hardware->>Target: Monitor BLE traffic
    Target-->>Hardware: BLE packets
    Hardware-->>Interface: CRC notification
    Interface-->>CR: on_packet_received(CrcNotification)
    CR-->>CLI: on_crc(crc)
    
    Note over CLI,CR: Same process repeats for CHM, hop interval, and increment
    
    CR->>CLI: on_hopincrement(increment)
    CLI->>CR: jam()
    CR->>Interface: enable_jamming(True)
    Interface->>Hardware: Enable jamming mode
    Hardware->>Target: Transmit interference
    Target--xTarget: Communication disrupted
```

Sources: [btlejack/supervisors.py:133-217](), [btlejack/ui.py:454-601]()

## Using BTLEjack for Jamming

### Jamming an Existing Connection

To jam an existing BLE connection, you first need to identify its access address using the `-s` option, then use the `-f` option to follow that connection and add the `-j` option to enable jamming:

1. Find a connection to target:
```
$ btlejack -s
```

2. Jam the connection using its access address:
```
$ btlejack -f 0xcd91d517 -j
```

The system will:
1. Recover all necessary connection parameters
2. Synchronize with the connection
3. Enable jamming once synchronized

### Jamming BLE 5.x Connections

For BLE 5.x connections, you need to add the `-5` option to indicate you're targeting a BLE 5 connection:

```
$ btlejack -f 0x11223344 -5 -j
```

You can optimize jamming of BLE 5 connections by providing the channel map and hop interval with the `-m` and `-p` flags respectively:

```
$ btlejack -f 0x11223344 -5 -j -m 0x1fffffffff -p 160
```

Sources: [README.rst:148-156](), [README.rst:370-378]()

## Code Architecture for Jamming

The BTLEjack jamming functionality is implemented through several classes that work together:

```mermaid
classDiagram
    class CLI {
        CommandLineInterface
    }
    
    class CLIConnectionRecovery {
        -_jamming: bool
        +on_hopincrement(increment)
        +on_prng_state(state)
    }
    
    class ConnectionRecovery {
        -STATE_FOLLOWING: int
        +jam()
    }
    
    class MultiSnifferInterface {
        +enable_jamming(enabled: bool)
    }
    
    class SingleSnifferInterface {
        +send_packet(data)
    }
    
    class Link {
        +write(data)
    }
    
    CLI --> CLIConnectionRecovery: creates
    CLIConnectionRecovery --|> ConnectionRecovery: extends
    ConnectionRecovery --> MultiSnifferInterface: uses
    MultiSnifferInterface --> SingleSnifferInterface: contains
    SingleSnifferInterface --> Link: uses
```

Sources: [btlejack/supervisors.py:210-217](), [btlejack/ui.py:449-601]()

When jamming is initiated, the following sequence occurs in the code:

1. The `CLIConnectionRecovery` class is instantiated with `_jamming=True` when the `-j` option is provided

2. After all connection parameters are recovered (detected by `on_hopincrement()` for BLE 4.x or `on_prng_state()` for BLE 5.x), it calls the `jam()` method:

```python
# In CLIConnectionRecovery.on_hopincrement() or on_prng_state()
if self._jamming:
    print('[i] Synchronized, jamming in progress ...')
    self.jam()
```

3. The `jam()` method in `ConnectionRecovery` checks if we're in the appropriate state and calls `enable_jamming(True)` on the interface:

```python
# In ConnectionRecovery.jam()
if self.state == self.STATE_FOLLOWING:
    self.interface.enable_jamming(True)
```

4. The interface sends the jamming command to the Micro:Bit hardware, which begins transmitting interference on the appropriate channels.

Sources: [btlejack/supervisors.py:210-217](), [btlejack/ui.py:599-601]()

## Technical Details

### Jamming Implementation

BTLEjack's jamming functionality relies on the following components:

1. **Parameter Recovery**: Before jamming can begin, BTLEjack must fully synchronize with the target connection by recovering all connection parameters. This includes:
   - Access Address (provided by user)
   - CRC Init (recovered or provided)
   - Channel Map (recovered or provided)
   - Hop Interval and Increment (BLE 4.x) or PRNG state (BLE 5.x)

2. **Channel Prediction**: Using the recovered parameters, BTLEjack predicts which channels the connection will use for communication and when.

3. **Interference Transmission**: The Micro:Bit hardware transmits signals on these channels at precisely the right moments to prevent successful communication between the connected devices.

### State Machine for Jamming

The jamming process is controlled by a state machine in the `ConnectionRecovery` class:

```mermaid
stateDiagram-v2
    [*] --> STATE_RECOVER_CRC: Sync with connection
    STATE_RECOVER_CRC --> STATE_RECOVER_CHM: on_crc()
    STATE_RECOVER_CHM --> STATE_RECOVER_HOPINTER: on_chm()
    STATE_RECOVER_HOPINTER --> STATE_RECOVER_HOPINC: on_hopinterval()
    STATE_RECOVER_HOPINC --> STATE_FOLLOWING: on_hopincrement()
    
    STATE_RECOVER_CRC --> STATE_RECOVER_CCHM: Collaborative (multiple interfaces)
    STATE_RECOVER_CCHM --> STATE_RECOVER_HOPINTER: on_chm()
    
    STATE_RECOVER_CHM --> STATE_RECOVER_PRNG: BLE 5.x
    STATE_RECOVER_HOPINTER --> STATE_RECOVER_PRNG: BLE 5.x
    STATE_RECOVER_PRNG --> STATE_FOLLOWING: on_prng_state()
    
    STATE_FOLLOWING --> [*]: jam() enabled
    
    note right of STATE_FOLLOWING
        Jamming can only start
        in FOLLOWING state
    end note
```

Sources: [btlejack/supervisors.py:142-152](), [btlejack/supervisors.py:210-217]()

## Limitations and Considerations

### Technical Limitations

- Jamming requires successful recovery of all connection parameters
- For BLE 5.x, only connections using the 1Mbps uncoded PHY are supported
- Channel map updates in BLE 5.x are not supported
- Signal strength and physical proximity affect jamming effectiveness
- Jamming performance depends on the number and quality of Micro:Bit devices used

### Security and Legal Considerations

- BLE jamming should only be performed on devices you own or have explicit permission to test
- Jamming wireless communications may be illegal in many jurisdictions
- Always use jamming capabilities responsibly and ethically for legitimate security research
- Jamming can cause unexpected behavior in paired devices

## Additional Resources

For more information on related topics:
- [Connection Parameter Recovery](#3.2) - Details on recovering connection parameters
- [BLE Connection Hijacking](#3.4) - How to hijack connections after jamming
- [Hardware Integration](#5) - Information on the hardware used for these attacks

Sources: [README.rst:148-156](), [README.rst:370-378]()

---

# Page: BLE Connection Hijacking

# BLE Connection Hijacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/supervisors.py](btlejack/supervisors.py)
- [btlejack/ui.py](btlejack/ui.py)

</details>



## Purpose and Scope

This page documents the BLE connection hijacking functionality in BTLEjack, which allows an attacker to take over an existing Bluetooth Low Energy connection between two legitimate devices. Once a connection is hijacked, BTLEjack provides an interactive prompt that enables sending commands to the target device and receiving responses.

For information about connection parameter recovery (which is a prerequisite for hijacking), see [Connection Parameter Recovery](#3.2). For information about connection jamming, see [BLE Connection Jamming](#3.3).

## Connection Hijacking Overview

Connection hijacking is an advanced technique that builds upon connection parameter recovery and jamming capabilities. After successfully recovering all necessary connection parameters, BTLEjack can inject itself into an existing connection, assuming the role of the central device (typically the smartphone or computer).

```mermaid
sequenceDiagram
    participant "User" as user
    participant "BTLEjack" as btlejack
    participant "Central Device" as central
    participant "Peripheral Device" as peripheral
    
    Note over central,peripheral: Active BLE Connection
    user->>btlejack: "btlejack -f 0xADDRESS -t"
    btlejack->>btlejack: "Recover connection parameters"
    Note over btlejack: CRCInit, Channel Map, Hop Interval, Hop Increment
    
    btlejack->>central: "Jam connection"
    Note over central: Connection to peripheral disrupted
    
    btlejack->>peripheral: "Send forged packets with correct timing"
    Note over peripheral: Believes BTLEjack is the original central device
    
    peripheral->>btlejack: "Responds to BTLEjack instead of central"
    btlejack->>user: "Connection successfully hijacked"
    
    Note over user,btlejack: Interactive Prompt Activated
    user->>btlejack: "discover"
    btlejack->>peripheral: "Service Discovery Request"
    peripheral->>btlejack: "Service Discovery Response"
    btlejack->>user: "Display discovered services"
```

Sources: [btlejack/supervisors.py:217-224](). [README.rst:158-187]()

## Hijacking Process

The connection hijacking process involves several steps orchestrated by the `ConnectionRecovery` supervisor class:

1. **Parameter Recovery**: Before hijacking, BTLEjack must recover all the connection parameters:
   - Access Address (provided by the user)
   - CRC Initialization value
   - Channel Map
   - Hop Interval
   - Hop Increment (for BLE 4.x) or PRNG State (for BLE 5.x)

2. **Hijack Initiation**: Once all parameters are recovered, the system transitions to the hijacking state.

3. **Connection Takeover**: The sniffer hardware jams the legitimate connection while simultaneously maintaining the connection with the peripheral by sending properly timed packets.

4. **User Control**: Upon successful hijacking, BTLEjack presents an interactive prompt for the user to interact with the peripheral device.

```mermaid
stateDiagram-v2
    [*] --> RECOVER_CRC
    RECOVER_CRC --> RECOVER_CHM: "CRC recovered"
    RECOVER_CHM --> RECOVER_HOPINTER: "Channel Map recovered"
    RECOVER_HOPINTER --> RECOVER_HOPINC: "Hop Interval recovered (BLE 4.x)"
    RECOVER_HOPINTER --> RECOVER_PRNG: "Hop Interval recovered (BLE 5.x)"
    RECOVER_HOPINC --> FOLLOWING: "Hop Increment recovered"
    RECOVER_PRNG --> FOLLOWING: "PRNG state recovered"
    FOLLOWING --> HIJACKING: "hijack() called"
    HIJACKING --> HIJACKED: "HijackStatusNotification(success)"
    HIJACKING --> IDLE: "HijackStatusNotification(failed)"
    HIJACKED --> [*]: "disconnect command or connection lost"
```

Sources: [btlejack/supervisors.py:133-399]()

### Implementation Details

The connection hijacking is implemented across several key components:

1. **`ConnectionRecovery` Class**: Manages the state machine for connection parameter recovery and hijacking.
   - When the user specifies the `-t` option, the `_hijack` flag is set to true
   - After parameter recovery, the `hijack()` method is called which transitions to the `STATE_HIJACKING` state
   - The firmware handles the actual timing-sensitive radio operations

2. **State Transitions**:
   - `STATE_FOLLOWING` → `STATE_HIJACKING`: When hijack is initiated
   - `STATE_HIJACKING` → `STATE_HIJACKED`: When hijacking succeeds
   - `STATE_HIJACKING` → `STATE_IDLE`: When hijacking fails

3. **Hijack Notification**:
   - The firmware sends a `HijackStatusNotification` packet to indicate success or failure
   - Success launches the interactive prompt via the `PromptThread` class

Sources: [btlejack/supervisors.py:209-226](), [btlejack/ui.py:638-644]()

## Interactive Prompt

After successful hijacking, BTLEjack spawns an interactive prompt through the `PromptThread` class, allowing the user to send commands to the hijacked device.

```mermaid
classDiagram
    class PromptThread {
        +supervisor: ConnectionRecovery
        +services: list
        +discovering_services: bool
        +service: int
        +discovering_characs: bool
        +reading: bool
        +writing: bool
        +lock: Lock
        +canceled: bool
        +prompt()
        +dispatch_command(command)
        +do_discover(parameters)
        +do_read(parameters)
        +do_write(parameters)
        +do_write_cmd(parameters)
        +do_ll(parameters)
        +do_disconnect(parameters)
    }
    
    class ConnectionRecovery {
        +send_packet(packet)
        +on_ll_packet(packet)
        +on_hijacking_success()
    }
    
    PromptThread --> ConnectionRecovery: uses
```

Sources: [btlejack/ui.py:25-330]()

### Command Dispatch System

The prompt operates using a simple command dispatch system:

1. The `prompt()` method displays the prompt and collects user input
2. `dispatch_command()` parses the input and calls the appropriate handler method
3. Handler methods (prefixed with `do_`) implement the various commands
4. Responses from the device are processed by the `on_ll_packet()` method

Each command is implemented as a method following the naming pattern `do_commandname` and is automatically called by the dispatch system when the user enters that command.

Sources: [btlejack/ui.py:310-321]()

## Available Commands

The interactive prompt supports several commands for interaction with the hijacked device:

| Command | Description | Parameters | Example |
|---------|-------------|------------|---------|
| `discover` | Enumerates all services and characteristics | None | `discover` |
| `read` | Reads data from a specific value handle | `<handle>` | `read 0x16` |
| `write` | Writes data to a specific handle | `<handle> <format> <data>` | `write 0x29 hex 0102ABCD` |
| `ll` | Sends a raw Link Layer packet | `<hex_payload>` | `ll 020102030405` |
| `disconnect` | Disconnects from the target device | None | `disconnect` |

Sources: [btlejack/ui.py:46-125](), [README.rst:182-258]()

### Service Discovery

The `discover` command is particularly useful as it allows the user to identify available services and characteristics on the target device. The discovery process works as follows:

1. Sends a Read By Group Type Request for primary services
2. For each discovered service, sends Read By Type Requests for characteristics
3. Presents a hierarchical list of services, characteristics, and their properties

The output provides:
- Service UUIDs
- Characteristic UUIDs
- Handles for each characteristic
- Value handles for reading/writing
- Properties (read, write, notify, indicate, etc.)

Sources: [btlejack/ui.py:150-265](), [README.rst:189-223]()

### Reading and Writing Values

After discovering services and characteristics, you can interact with them using the `read` and `write` commands:

1. **Reading Values**:
   ```
   btlejack> read 0x16
   ```
   - This sends an ATT Read Request for handle 0x16
   - The response is displayed in hexadecimal format

2. **Writing Values**:
   ```
   btlejack> write 0x29 hex 0102ABCD
   ```
   - Formats supported: `hex` (hexadecimal), `str` (string), `int` (integer)
   - Sends an ATT Write Request to the specified handle with the provided value

Sources: [btlejack/ui.py:100-136](), [README.rst:229-253]()

### Raw Link Layer Commands

For advanced usage, the `ll` command allows sending raw Link Layer packets directly:

```
btlejack> ll 0302021311
```

This bypasses the GATT layer and sends bytes directly to the Link Layer, useful for:
- Testing non-standard commands
- Debugging or reverse engineering proprietary protocols
- Implementing operations not covered by standard GATT commands

Sources: [btlejack/ui.py:64-76](), [README.rst:254-257]()

## Hijacking Process Diagram

The following diagram illustrates the technical workflow of the connection hijacking feature:

```mermaid
flowchart TD
    Start["User initiates hijacking
    btlejack -f 0xADDRESS -t"] --> RecoverParams["Recover Connection Parameters"]
    RecoverParams --> CRC["Recover CRCInit"]
    CRC --> CHM["Recover Channel Map"]
    CHM --> HOP["Recover Hop Parameters"]
    HOP --> Ready["All parameters recovered"]
    Ready --> InitHijack["Initiate Hijacking
    ConnectionRecovery.hijack()"]
    InitHijack --> EnableHW["Enable hijacking on hardware
    interface.enable_hijacking(True)"]
    EnableHW --> Wait["Wait for hijack status"]
    Wait --> CheckStatus{"HijackStatusNotification
    Success?"}
    CheckStatus -- Yes --> Success["Connection Successfully Hijacked"]
    CheckStatus -- No --> Failure["Hijacking Failed"]
    Success --> Prompt["Create PromptThread
    for interactive control"]
    Prompt --> UserCommands["User sends commands through prompt"]
    UserCommands --> SendPackets["Send packets to device
    supervisor.send_packet()"]
    SendPackets --> ProcessResponse["Process device responses
    on_ll_packet()"]
    ProcessResponse --> UserCommands
    Failure --> Terminate["End hijacking attempt"]
```

Sources: [btlejack/supervisors.py:217-226](), [btlejack/ui.py:638-644](), [README.rst:158-187]()

## Limitations and Considerations

### BLE 5.x Hijacking Limitations

As noted in the README, hijacking BLE 5.x connections has additional challenges:

1. **Timing Constraints**: BLE 5 devices with a latency of 0 may be difficult or impossible to hijack due to strict timing requirements
2. **PHY Support**: Only the 1Mbps uncoded PHY is supported
3. **Channel Map Updates**: Channel map updates in BLE 5 are not yet supported

Sources: [README.rst:381-388]()

### Success Factors

The success of connection hijacking depends on several factors:

1. **Signal Quality**: Better signal strength improves the reliability of parameter recovery
2. **Connection Parameters**: Some connection parameters (especially short connection intervals) make hijacking more challenging
3. **Hardware Performance**: Multiple sniffer devices can improve the speed and reliability of parameter recovery

## Command Reference

Below is a complete reference of prompt commands available after hijacking a connection:

| Command | Format | Description |
|---------|--------|-------------|
| `discover` | `discover` | Enumerates all services and characteristics on the device |
| `read` | `read <handle>` | Reads data from the specified value handle |
| `write` | `write <handle> <type> <data>` | Writes data to the specified handle using the given format |
| `write_cmd` | `write_cmd <handle> <type> <data>` | Sends a Write Command (no response) to the device |
| `mtu` | `mtu <size>` | Requests an MTU exchange to change the maximum transmission unit |
| `ll` | `ll <hex_data>` | Sends a raw Link Layer packet |
| `disconnect` | `disconnect` | Disconnects from the target device |

Sources: [btlejack/ui.py:54-148]()

## Usage Example

Here's an example of the complete hijacking workflow:

1. **Identify connection**:
   ```
   $ btlejack -s
   ```

2. **Hijack connection**:
   ```
   $ btlejack -f 0x9c68fd30 -t -m 0x1fffffffff
   ```

3. **Discover services**:
   ```
   btlejack> discover
   ```

4. **Read data**:
   ```
   btlejack> read 0x16
   ```

5. **Write data**:
   ```
   btlejack> write 0x29 hex 01020304
   ```

6. **Disconnect**:
   ```
   btlejack> disconnect
   ```

Sources: [README.rst:158-187](), [README.rst:229-253]()

## Security Implications

BLE Connection Hijacking is a powerful security analysis technique that demonstrates the vulnerabilities in the BLE protocol. This functionality should be used responsibly and only on devices you own or have permission to test.

The ability to hijack connections showcases why encryption and additional authentication mechanisms are important in BLE implementations, especially for sensitive applications like medical devices, access control systems, or financial services.

---

# Page: PCAP Export and Wireshark Integration

# PCAP Export and Wireshark Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/__init__.py](btlejack/__init__.py)
- [btlejack/pcap.py](btlejack/pcap.py)

</details>



This document describes how to use BTLEjack's packet capture capabilities to export captured Bluetooth Low Energy (BLE) traffic to PCAP files and perform live packet analysis with Wireshark. For information about capturing BLE connections, see [BLE Connection Sniffing](#3.1) and [Connection Parameter Recovery](#3.2).

## Overview

BTLEjack can record sniffed BLE packets in standard PCAP format, making it compatible with Wireshark and other packet analysis tools. This functionality enables:

1. Saving captured BLE packets to PCAP files for offline analysis
2. Streaming packets in real-time to Wireshark via FIFO pipes
3. Supporting different BLE packet formats for compatibility with various analysis tools

```mermaid
flowchart LR
    subgraph "BTLEjack System"
        Supervisor["Supervisor Classes"]
        PcapWriters["PCAP Writers"]
        Supervisor -->|"Captured Packets"| PcapWriters
    end
    
    subgraph "Output Options"
        File["PCAP File"]
        FIFO["Wireshark FIFO"]
    end
    
    PcapWriters -->|"-o option"| File
    PcapWriters -->|"-w option"| FIFO
    FIFO --> Wireshark["Wireshark Live Analysis"]
    File --> WiresharkOffline["Wireshark Offline Analysis"]
```

Sources: [README.rst:260-315](), [btlejack/__init__.py:124-145]()

## Supported PCAP Formats

BTLEjack supports three different PCAP Data Link Types (DLT) formats for BLE packet export:

| Format | DLT Value | Class | Description | Use Case |
|--------|-----------|-------|-------------|----------|
| `pcap` (default) | 251 | `PcapBleWriter` | Standard BLE Link Layer format | General BLE analysis |
| `ll_phdr` | 256 | `PcapBlePHDRWriter` | BLE Link Layer with PHDR | Encrypted connections, compatible with crackle |
| `nordic` | 272 | `PcapNordicTapWriter` | Nordic BLE format | Compatible with Nordic's sniffer tools |

```mermaid
classDiagram
    class PcapBleWriter {
        +DLT = 251
        +write_header()
        +write_packet_header()
        +payload()
        +write_packet()
        +close()
    }
    
    class PcapBlePHDRWriter {
        +DLT = 256
        +payload()
    }
    
    class PcapNordicTapWriter {
        +DLT = 272
        +BTLEJACK_ID = 0xDC
        +payload()
    }
    
    PcapBleWriter <|-- PcapBlePHDRWriter
    PcapBleWriter <|-- PcapNordicTapWriter
```

Sources: [btlejack/pcap.py:16-179]()

## Command Line Options for PCAP Export

BTLEjack provides three main command line options for PCAP export:

| Option | Description | Example |
|--------|-------------|---------|
| `-o, --output` | Specifies the output PCAP file | `-o capture.pcap` |
| `-w, --wireshark-fifo` | Specifies a FIFO pipe for Wireshark | `-w /tmp/blepipe` |
| `-x, --output-format` | Specifies the PCAP format (`pcap`, `ll_phdr`, or `nordic`) | `-x nordic` |

These options can be used in combination with BTLEjack's sniffing commands like `-f` (follow connection) or `-c` (sniff new connections).

```mermaid
flowchart TD
    Start([Command Line]) --> Parser["Command Parser"]
    
    Parser --> OutputOptions{Output Options}
    Parser --> OperationMode{Operation Mode}
    
    OutputOptions -->|"-o filename.pcap"| FileOutput["File Output"]
    OutputOptions -->|"-w /path/to/fifo"| FifoOutput["FIFO Output"]
    OutputOptions -->|"-x format"| FormatSelection["Format Selection"]
    
    FormatSelection -->|"pcap (default)"| PcapFormat["PcapBleWriter\nDLT = 251"]
    FormatSelection -->|"ll_phdr"| PHDRFormat["PcapBlePHDRWriter\nDLT = 256"]
    FormatSelection -->|"nordic"| NordicFormat["PcapNordicTapWriter\nDLT = 272"]
    
    OperationMode -->|"-f access_addr"| FollowConnection["Follow Connection"]
    OperationMode -->|"-c bd_addr"| SniffNewConnection["Sniff New Connection"]
    
    FollowConnection --> OutputProcess["Process Packets"]
    SniffNewConnection --> OutputProcess
    
    OutputProcess --> FileOutput
    OutputProcess --> FifoOutput
```

Sources: [btlejack/__init__.py:281-293](), [README.rst:260-279]()

## Saving to PCAP Files

To save captured BLE packets to a PCAP file, use the `-o` option along with your sniffing command. You can also specify the format with the `-x` option:

```
btlejack -f 0xac56bc12 -o capture.pcap
```

By default, BTLEjack uses the standard PCAP format. To use a different format:

```
btlejack -f 0xac56bc12 -x nordic -o capture.nordic.pcap
```

The file will be created in the specified location and will contain all packets captured during the session.

Sources: [README.rst:260-279]()

## Live Analysis with Wireshark

One of BTLEjack's powerful features is the ability to stream captured packets directly to Wireshark for real-time analysis. This is accomplished by creating a FIFO (named pipe) that Wireshark can read from.

### How Live Analysis Works

```mermaid
sequenceDiagram
    participant User
    participant BTLEjack
    participant FIFO as "Named Pipe (FIFO)"
    participant Wireshark
    
    User->>BTLEjack: Start with "-w /tmp/blepipe"
    activate BTLEjack
    BTLEjack->>FIFO: Create FIFO if not exists
    BTLEjack->>User: "Waiting for wireshark..."
    User->>Wireshark: Start wireshark with FIFO as input
    activate Wireshark
    Wireshark->>FIFO: Open FIFO for reading
    FIFO->>BTLEjack: FIFO open notification
    
    loop For each captured packet
        BTLEjack->>FIFO: Write PCAP header + packet
        FIFO->>Wireshark: Deliver packet
        Wireshark->>User: Display packet
    end
    
    User->>BTLEjack: Stop (CTRL+C)
    BTLEjack->>FIFO: Close FIFO
    deactivate BTLEjack
    Wireshark->>User: "End of file"
    deactivate Wireshark
```

Sources: [btlejack/pcap.py:21-59](), [README.rst:300-315]()

### Setting Up Live Analysis

To set up live analysis with Wireshark, follow these steps:

1. Start BTLEjack with the `-w` option pointing to a FIFO path:

```
btlejack -f 0xac56bc12 -w /tmp/blepipe
```

2. BTLEjack will create the FIFO if it doesn't exist and wait for Wireshark to connect:

```
[i] Waiting for wireshark ...
```

3. In another terminal, start Wireshark with the FIFO as input:

```
wireshark -k -i /tmp/blepipe
```

4. Once Wireshark has opened the FIFO, BTLEjack will begin sending packets and they will appear in Wireshark in real-time.

You can also simultaneously save to a file and stream to Wireshark:

```
btlejack -f 0xac56bc12 -w /tmp/blepipe -o capture.pcap
```

Sources: [README.rst:300-315](), [btlejack/__init__.py:132-145]()

## PCAP Implementation Details

BTLEjack implements PCAP writing through a class hierarchy with a base class (`PcapBleWriter`) and format-specific subclasses (`PcapBlePHDRWriter` and `PcapNordicTapWriter`).

### PcapBleWriter (Base Class)

The base `PcapBleWriter` class handles:
- Creating and writing to output files and FIFOs
- Writing PCAP file headers
- Writing packet headers with timestamps
- Providing the base packet payload structure

### Format-Specific Writers

Each format-specific writer overrides the `payload()` method to generate the appropriate packet format:

1. **PcapBleWriter (DLT 251)**: Basic BLE Link Layer format
2. **PcapBlePHDRWriter (DLT 256)**: Adds a specific header useful for encrypted connections
3. **PcapNordicTapWriter (DLT 272)**: Uses Nordic's BLE packet format

The appropriate writer is selected based on the `-x` option provided in the command line.

Sources: [btlejack/pcap.py:16-179](), [btlejack/__init__.py:281-293]()

## Using the LL_PHDR Format with Crackle

If you're capturing an encrypted BLE connection and wish to attempt decryption, the `ll_phdr` format is particularly useful as it's compatible with the [Crackle](https://github.com/mikeryan/crackle) tool.

To capture in a format compatible with Crackle:

```
btlejack -f 0xac56bc12 -x ll_phdr -o encrypted_capture.pcap
```

Then, you can use Crackle to attempt decryption:

```
crackle -i encrypted_capture.pcap -o decrypted_capture.pcap
```

For certain connections, you may need to specify a specific cracking strategy:

```
crackle -i encrypted_capture.pcap -s 1
```

Sources: [README.rst:278-285]()

## Troubleshooting

### "Waiting for Wireshark" Message Hangs

If BTLEjack displays "Waiting for Wireshark..." and doesn't proceed:
- Ensure Wireshark is properly installed
- Verify you have started Wireshark with the correct FIFO path
- Check if you have sufficient permissions to create/access the FIFO

### File Access/Write Errors

If you encounter "File access/write error occurred, quitting":
- Ensure you have write permissions for the specified output directory
- Check if the specified output file is not locked by another process
- Verify that you have sufficient disk space

### FIFO Errors

If you see "An error occurred while accessing fifo":
- Ensure the FIFO path is valid and accessible
- Check if the FIFO already exists and is not in use by another process
- Try using a different FIFO path

Sources: [btlejack/__init__.py:392-396](), [btlejack/pcap.py:11-14]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/__init__.py](btlejack/__init__.py)

</details>



This document provides a detailed overview of BTLEjack's internal architecture, explaining the core components and their interactions. It focuses on how the software components are organized, how commands flow through the system, and how BLE packets are processed.

For information about hardware integration and specific device setup, see [Hardware Integration](#5). For details on core functionality like sniffing, jamming, and hijacking, see [Core Functionality](#3).

## 1. High-Level Architecture Overview

BTLEjack follows a layered architecture design that separates concerns between user interaction, business logic, hardware abstraction, and raw hardware communication.

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface\n(btlejack/__init__.py)"]
        UI["UI Classes\n(btlejack/ui.py)"]
    end
    
    subgraph "Supervisor Layer"
        AAS["AccessAddressSniffer"]
        CR["ConnectionRecovery"]
        CS["ConnectionSniffer"]
    end
    
    subgraph "Interface Layer"
        AI["AbstractInterface"]
        SSI["SingleSnifferInterface"]
        MSI["MultiSnifferInterface"]
    end
    
    subgraph "Link Layer"
        Link["Serial Link"]
        PR["Packet Registry"]
    end
    
    subgraph "Hardware Layer"
        MB["Micro:Bit Firmware"]
    end
    
    CLI --> UI
    UI --> AAS & CR & CS
    AAS & CR & CS --> AI
    AI --> SSI & MSI
    SSI & MSI --> Link
    Link --> PR
    Link --> MB
```

Sources: [btlejack/__init__.py:48-85](), [README.rst:1-45]()

The architecture consists of the following layers:

1. **User Interface Layer**: Handles user commands through CLI and provides feedback
2. **Supervisor Layer**: Implements the core business logic for different operations
3. **Interface Layer**: Abstracts hardware interaction for single or multiple sniffers
4. **Link Layer**: Manages serial communication with hardware devices
5. **Hardware Layer**: Firmware running on BBC Micro:Bit devices

## 2. Core Components

BTLEjack's functionality is implemented through several key components that work together to provide its features.

```mermaid
classDiagram
    class Supervisor {
        +process_packets()
        +on_packet_received()
        +send_packet()
        +on_ll_packet()
    }
    
    class AccessAddressSniffer {
        +on_access_address()
    }
    
    class ConnectionRecovery {
        +on_crc()
        +on_chm()
        +on_hopinterval()
        +on_hopincrement()
        +jam()
        +hijack()
    }
    
    class ConnectionSniffer {
        +on_connection()
        +sniff()
    }
    
    class AbstractInterface {
        +reset()
        +scan_access_addresses()
        +recover_crcinit()
        +recover_chm()
        +recover_hop()
        +recover_prng()
        +sniff_connection()
    }
    
    class SingleSnifferInterface {
        +get_version()
        +send_packet()
        +read_packet()
    }
    
    class MultiSnifferInterface {
        +connect_device()
        +get_free_interface()
        +enable_jamming()
        +enable_hijacking()
    }
    
    class Link {
        +write()
        +read()
        +wait_packet()
        +reset()
    }
    
    class PacketRegistry {
        +register()
        +decode()
    }
    
    class BtlejackSession {
        +find_connection()
        +save()
        +load()
        +clear()
    }
    
    Supervisor <|-- AccessAddressSniffer
    Supervisor <|-- ConnectionRecovery
    Supervisor <|-- ConnectionSniffer
    AbstractInterface <|-- SingleSnifferInterface
    AbstractInterface <|-- MultiSnifferInterface
    
    ConnectionRecovery --> AbstractInterface : uses
    ConnectionSniffer --> AbstractInterface : uses
    AccessAddressSniffer --> AbstractInterface : uses
    
    SingleSnifferInterface --> Link : uses
    MultiSnifferInterface --> SingleSnifferInterface : contains
    
    ConnectionRecovery --> BtlejackSession : uses
```

Sources: [btlejack/__init__.py:48-85](), [btlejack/__init__.py:268-277]()

### 2.1 Supervisor Classes

Supervisor classes implement the main business logic and operations of BTLEjack:

1. **AccessAddressSniffer**: Scans for active BLE connections by detecting access addresses
2. **ConnectionRecovery**: Follows existing connections, recovers connection parameters, and performs jamming or hijacking
3. **ConnectionSniffer**: Monitors for new connection events and captures connection parameters

Each supervisor maintains its state and responds to packets received from the hardware.

Sources: [btlejack/__init__.py:296-371]()

### 2.2 Interface Classes

Interface classes abstract the hardware interaction:

1. **AbstractInterface**: Defines the common interface for hardware interaction
2. **SingleSnifferInterface**: Manages communication with a single sniffer device
3. **MultiSnifferInterface**: Coordinates multiple sniffer devices for more efficient operation

The interface classes translate high-level commands into low-level instructions for the hardware.

Sources: [btlejack/__init__.py:12-29]()

### 2.3 Link and Packet Handling

1. **Link**: Manages the serial communication with the hardware
2. **PacketRegistry**: Handles packet encoding/decoding between the host and hardware
3. **BtlejackSession**: Maintains a cache of connection parameters for quick reconnection

Sources: [btlejack/__init__.py:268-277](), [btlejack/link.py]()

## 3. Command Flow

The command flow within BTLEjack shows how user commands are processed through the system:

```mermaid
flowchart TD
    Start["User Command\n(btlejack CLI)"] --> Parser["Command Parser\n(__init__.py:48-198)"]
    Parser --> Mode{"Operation Mode\n(__init__.py:199-375)"}
    
    Mode -->|"--scan-connections"| ScanAA["AccessAddressSniffer\n(ui.py:CLIAccessAddressSniffer)"]
    Mode -->|"--follow"| ConnRecovery["ConnectionRecovery\n(ui.py:CLIConnectionRecovery)"]
    Mode -->|"--connreq"| ConnSniff["ConnectionSniffer\n(ui.py:CLIConnectionSniffer)"]
    
    ScanAA --> Scan["scan_access_addresses()\n(Interface)"]
    
    ConnRecovery --> RecoverCRC["recover_crcinit()\n(Interface)"]
    RecoverCRC --> RecoverCHM["recover_chm()\n(Interface)"]
    RecoverCHM --> RecoverHop["recover_hop()\n(Interface)"]
    RecoverHop --> BLE5Check{"BLE 5?"}
    BLE5Check -->|"Yes"| RecoverPRNG["recover_prng()\n(Interface)"]
    BLE5Check -->|"No"| Mode2
    RecoverPRNG --> Mode2{"Next Action"}
    
    Mode2 -->|"--jamming"| Jam["jam()\n(ConnectionRecovery)"]
    Mode2 -->|"--hijack"| Hijack["hijack()\n(ConnectionRecovery)"]
    Mode2 -->|"Default"| Sniff["process_packets()\n(Supervisor)"]
    
    ConnSniff --> Sniff2["sniff_connection()\n(Interface)"]
    
    Sniff & Jam & Hijack --> PcapExport["PCAP Export\n(pcap.py)"]
```

Sources: [btlejack/__init__.py:48-198](), [btlejack/__init__.py:199-375](), [btlejack/__init__.py:385-396]()

### 3.1 Command Parsing

The command parsing process begins in the `main()` function in [btlejack/__init__.py](), which:

1. Parses command-line arguments using ArgumentParser
2. Determines the operation mode based on the provided options
3. Creates the appropriate supervisor instance
4. Sets up PCAP output if requested
5. Starts the packet processing loop

Sources: [btlejack/__init__.py:48-375]()

### 3.2 Operation Modes

BTLEjack supports three main operation modes:

1. **Scanning Access Addresses**: Using the `--scan-connections` option to find active BLE connections
2. **Following Connections**: Using the `--follow` option to track and analyze existing connections
3. **Connection Sniffing**: Using the `--connreq` option to capture new connection establishments

Each mode creates a corresponding CLI supervisor that manages the operation.

Sources: [btlejack/__init__.py:75-94](), [btlejack/__init__.py:296-371]()

### 3.3 Connection Parameter Recovery

When following a connection, BTLEjack recovers the connection parameters in sequence:

1. CRCInit value recovery
2. Channel Map recovery
3. Hop interval and hop increment recovery
4. For BLE 5: PRNG counter recovery (CSA #2)

These parameters allow BTLEjack to synchronize with the connection and capture packets.

Sources: [btlejack/__init__.py:302-346](), [README.rst:95-112]()

### 3.4 Actions on Connections

After synchronization, BTLEjack can perform several actions on the connection:

1. **Passive Sniffing**: Capturing and analyzing packets without interference
2. **Jamming**: Disrupting the connection using the `--jamming` option
3. **Hijacking**: Taking control of the connection using the `--hijack` option, enabling interactive commands

Sources: [btlejack/__init__.py:147-163](), [README.rst:148-188]()

## 4. Data Flow

The data flow diagram illustrates how BLE packets are captured, processed, and exported within BTLEjack:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI\n(btlejack/__init__.py)"
    participant Supervisor as "Supervisor\n(ui.py)"
    participant Interface as "Interface"
    participant Link as "Link"
    participant Hardware as "Micro:Bit"
    participant PCAP as "PCAP Writer\n(pcap.py)"
    
    User->>CLI: Command (e.g., follow)
    CLI->>Supervisor: Create supervisor
    Supervisor->>Interface: Initialize interface
    Interface->>Link: Send commands
    Link->>Hardware: Serial communication
    
    Hardware-->>Link: BLE packets
    Link-->>Interface: Decoded packets
    Interface-->>Supervisor: Parameter notifications
    
    alt Packet Export Enabled
        Supervisor->>PCAP: Write packets
        PCAP-->>User: PCAP file or FIFO
    end
    
    alt Hijacking Mode
        User->>Supervisor: Interactive commands
        Supervisor->>Interface: send_packet()
        Interface->>Link: Send commands
        Link->>Hardware: Forward to BLE device
    end
```

Sources: [btlejack/__init__.py:377-396](), [README.rst:260-315]()

### 4.1 Packet Capture Process

1. Commands from user are parsed by the CLI and dispatched to the appropriate supervisor
2. Supervisor initializes the interface(s) and sends commands
3. Interface translates commands and sends them through the link to the hardware
4. Hardware (Micro:Bit) captures BLE packets from the air
5. Captured packets flow back through the link to the interface
6. Interface notifies the supervisor of received packets
7. Supervisor processes packets and updates its state

Sources: [btlejack/__init__.py:385-396]()

### 4.2 PCAP Export

BTLEjack supports exporting captured packets to PCAP files or FIFOs for analysis with tools like Wireshark:

1. **PCAP File Export**: Writes packets to a file in various formats (DLT_BLUETOOTH_LE_LL_WITH_PHDR, DLT_NORDIC_BLE, DLT_BLUETOOTH_LE_LL)
2. **FIFO Export**: Writes packets to a named pipe for real-time analysis with Wireshark

Sources: [btlejack/__init__.py:280-293](), [README.rst:260-315]()

### 4.3 Interactive Mode

In hijacking mode, BTLEjack provides an interactive prompt for sending commands to the hijacked device:

1. **discover**: Enumerate services and characteristics
2. **write**: Write data to a specific characteristic
3. **read**: Read data from a specific characteristic
4. **ll**: Send raw link-layer packets

Sources: [README.rst:189-258]()

## 5. BLE 5 Support

BTLEjack includes support for Bluetooth Low Energy 5, with some limitations:

```mermaid
graph TD
    BLE5["BLE 5 Support"] --> PHY["Supported PHY:\n1Mbps Uncoded"]
    BLE5 --> CSA2["Channel Selection Algorithm #2"]
    BLE5 --> Limitations["Limitations:\nNo channel map updates"]
    
    CSA2 --> PRNGRecovery["PRNG Counter Recovery"]
    
    PRNGRecovery --> Synchronization["Connection Synchronization"]
    
    Synchronization --> Operations["Operations:\nSniff, Jam\n(Hijack limited)"]
```

Sources: [README.rst:320-388]()

### 5.1 BLE 5 Detection and Handling

BTLEjack automatically detects BLE 5 connections with CSA #2 when capturing new connections. For existing connections, users must specify the `-5` option to indicate a BLE 5 connection.

The connection recovery process for BLE 5 includes an additional step: recovering the PRNG counter value used by CSA #2 for channel selection.

Sources: [btlejack/__init__.py:62-69](), [README.rst:329-366]()

## 6. Session Management

BTLEjack maintains a connection cache to store previously recovered connection parameters:

```mermaid
graph TD
    Session["BtlejackSession\n(session.py)"] --> Cache["Connection Cache"]
    Cache --> Find["find_connection(aa)"]
    Cache --> Save["save()"]
    Cache --> Load["load()"]
    Cache --> Clear["clear()"]
    
    Find --> Parameters["Connection Parameters:\nCRCInit, Channel Map,\nHop Interval, etc."]
    
    CLI["CLI\n(__init__.py)"] --> Session
```

Sources: [btlejack/__init__.py:268-328](), [README.rst:287-299]()

The session management provides:

1. **Connection Caching**: Stores parameters of previous connections for faster reconnection
2. **Parameter Persistence**: Saves parameters to disk for use across sessions
3. **Quick Recovery**: Allows following a connection without rediscovering all parameters

Sources: [btlejack/__init__.py:268-328]()

## Summary

BTLEjack's architecture is designed for flexibility and extensibility, with clear separation of concerns between different layers. The layered approach allows the system to be extended with new features or hardware support without major redesign.

The core workflow revolves around capturing BLE packets, recovering connection parameters, and then performing passive (sniffing) or active (jamming, hijacking) operations. The modular design enables components to be reused across different operation modes while maintaining specialized functionality where needed.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btlejack/interface.py](btlejack/interface.py)
- [btlejack/jobs.py](btlejack/jobs.py)
- [btlejack/link.py](btlejack/link.py)
- [btlejack/supervisors.py](btlejack/supervisors.py)

</details>



## Purpose and Scope

This document provides a detailed technical reference of the core components that form the foundation of BTLEjack's architecture. It focuses on the supervisor classes, interface abstractions, and link layer communications that enable BLE sniffing, jamming, and hijacking operations. For information about the command flow and usage patterns, see [Command Flow](#4.2), and for BLE packet processing details, see [BLE Packet Processing](#4.3).

## Component Architecture Overview

BTLEjack follows a layered architecture design that separates responsibilities across distinct components:

```mermaid
flowchart TD
    subgraph "User Layer"
        CLI["Command Line Interface"]
    end
    
    subgraph "Supervisor Layer"
        S["Supervisor"] --> |"Base class"| AS["AccessAddressSniffer"]
        S --> |"Base class"| CR["ConnectionRecovery"]
        S --> |"Base class"| CS["ConnectionSniffer"]
    end
    
    subgraph "Interface Layer"
        AI["AbstractInterface"] --> |"Base class"| SSI["SingleSnifferInterface"]
        AI --> |"Base class"| MSI["MultiSnifferInterface"]
        MSI --> |"Contains multiple"| SSI
    end
    
    subgraph "Link Layer"
        L["Link"] --> |"Communicates via"| Serial["Serial Connection"]
    end
    
    subgraph "Packet Layer"
        PR["PacketRegistry"]
        P["Packet"]
        PR --> |"Registers"| P
    end
    
    CLI --> |"Uses"| S
    S --> |"Uses"| AI
    SSI --> |"Uses"| L
    L --> |"Processes"| P
```

Sources: [btlejack/supervisors.py:1-24](), [btlejack/jobs.py:1-12](), [btlejack/interface.py:1-5](), [btlejack/link.py:1-14]()

## Supervisor Layer

The Supervisor layer is responsible for managing different BLE operations and orchestrating the underlying components. It contains the business logic for scanning, connection recovery, hijacking, and jamming operations.

### Supervisor Class Hierarchy

```mermaid
classDiagram
    class Supervisor {
        +process_packets()
        +on_packet_received()
        +send_packet()
        +on_ll_packet()
        +on_verbose()
        +on_debug()
    }
    
    class AccessAddressSniffer {
        -aad: dict
        +on_access_address()
        +on_packet_received()
    }
    
    class ConnectionRecovery {
        -STATE_IDLE: int
        -STATE_RECOVER_CRC: int
        -STATE_RECOVER_CHM: int
        -STATE_RECOVER_HOPINTER: int
        -STATE_RECOVER_HOPINC: int
        -STATE_FOLLOWING: int
        -STATE_HIJACKING: int
        -STATE_HIJACKED: int
        -STATE_RECOVER_CCHM: int
        -STATE_RECOVER_PRNG: int
        +on_crc()
        +on_chm()
        +on_hopinterval()
        +on_hopincrement()
        +on_prng_state()
        +jam()
        +hijack()
        +send_packet()
    }
    
    class ConnectionSniffer {
        -STATE_IDLE: int
        -STATE_SYNCING: int
        -STATE_FOLLOWING: int
        -STATE_HIJACKING: int
        -STATE_HIJACKED: int
        +sniff()
        +jam()
        +hijack()
        +on_connection()
        +on_ll_packet()
        +send_packet()
    }
    
    Supervisor <|-- AccessAddressSniffer
    Supervisor <|-- ConnectionRecovery
    Supervisor <|-- ConnectionSniffer
```

Sources: [btlejack/supervisors.py:25-69](), [btlejack/supervisors.py:71-132](), [btlejack/supervisors.py:134-399](), [btlejack/supervisors.py:407-560]()

### Supervisor Base Class

The `Supervisor` class provides common functionality for all supervisor types, including packet processing and event handling. It is responsible for:

1. Processing packets received from the interface layer
2. Dispatching packets to appropriate handlers
3. Sending packets to the interface layer

Key methods:
- `process_packets()`: Reads and processes packets from the interface
- `on_packet_received()`: Dispatches packets to specific handlers
- `send_packet()`: Sends packets to the interface layer

Sources: [btlejack/supervisors.py:25-69]()

### Specialized Supervisors

| Supervisor | Purpose | Key Methods | States |
|------------|---------|-------------|--------|
| `AccessAddressSniffer` | Detects and lists BLE access addresses | `on_access_address()` | N/A |
| `ConnectionRecovery` | Recovers parameters of existing connections | `on_crc()`, `on_chm()`, `on_hopinterval()`, `on_hopincrement()`, `jam()`, `hijack()` | IDLE, RECOVER_CRC, RECOVER_CHM, RECOVER_HOPINTER, RECOVER_HOPINC, FOLLOWING, HIJACKING, HIJACKED, RECOVER_CCHM, RECOVER_PRNG |
| `ConnectionSniffer` | Detects new connections by monitoring advertisements | `sniff()`, `on_connection()`, `jam()`, `hijack()` | IDLE, SYNCING, FOLLOWING, HIJACKING, HIJACKED |

Sources: [btlejack/supervisors.py:71-132](), [btlejack/supervisors.py:134-399](), [btlejack/supervisors.py:407-560]()

## Interface Layer

The Interface layer abstracts the hardware interactions and provides a consistent API for the Supervisor layer to interact with the hardware devices.

### Interface Class Hierarchy

```mermaid
classDiagram
    class AbstractInterface {
        -MODE_DISCONNECTED: int
        -MODE_IDLE: int
        -MODE_SCANNING: int
        -MODE_RECOVER: int
        -MODE_SNIFFING: int
        -MODE_CCHM: int
        -MODE_RECOVER_CRC: int
        -MODE_RECOVER_CHM: int
        -MODE_RECOVER_HOP: int
        -MODE_RECOVER_PRNG: int
        -mode: int
        -link: Link
        +is_idling()
        +is_scanning()
        +is_recovering()
        +is_sniffing()
        +reset()
        +scan_access_addresses()
        +recover_crcinit()
        +recover_chm()
        +recover_hop()
        +recover_prng()
        +sniff_connection()
    }
    
    class SingleSnifferInterface {
        -link: Link
        -version: tuple
        -v5: bool
        +get_version()
        +send_packet()
        +set_timeout()
        +read_packet()
    }
    
    class MultiSnifferInterface {
        -interfaces: list
        -devices: list
        -connected: bool
        -active_link: AbstractInterface
        +connect_device()
        +close()
        +connect()
        +get()
        +get_nb_interfaces()
        +get_free_interface()
        +reset()
        +enable_jamming()
        +enable_hijacking()
        +read_packet()
    }
    
    AbstractInterface <|-- SingleSnifferInterface
    AbstractInterface <|-- MultiSnifferInterface
```

Sources: [btlejack/interface.py:7-130](), [btlejack/jobs.py:13-135](), [btlejack/jobs.py:137-365]()

### Abstract Interface

The `AbstractInterface` class defines the base interface for all hardware interactions. It maintains the state of the interface (idle, scanning, recovering, etc.) and provides methods for transitioning between states.

Key methods:
- State checking methods: `is_idling()`, `is_scanning()`, `is_recovering()`, `is_sniffing()`
- Mode transition methods: `scan_access_addresses()`, `recover_crcinit()`, `recover_chm()`, `recover_hop()`, `sniff_connection()`

Sources: [btlejack/interface.py:7-130]()

### Interface Implementations

#### SingleSnifferInterface

The `SingleSnifferInterface` class manages communication with a single BBC Micro:Bit device. It implements the methods defined in `AbstractInterface` and provides additional functionality for:

- Getting device version
- Sending packets
- Setting timeouts
- Reading packets asynchronously

Sources: [btlejack/jobs.py:13-135]()

#### MultiSnifferInterface

The `MultiSnifferInterface` class coordinates multiple sniffing devices for parallel operations. It adds functionality for:

- Managing multiple `SingleSnifferInterface` instances
- Allocating tasks to available interfaces
- Connecting and disconnecting devices
- Getting a free interface for a task
- Distributing channel map recovery across multiple devices

Sources: [btlejack/jobs.py:137-365]()

## Link Layer

The Link layer handles direct communication with the hardware devices via serial connections.

```mermaid
classDiagram
    class Link {
        -lock: Lock
        -interface: Serial
        -rx_buffer: bytes
        +set_timeout()
        +close()
        +is_open()
        +readable()
        +write()
        +async_read()
        +read()
        +wait_packet()
        +reset()
        +get_version()
        +enable_jamming()
        +enable_hijacking()
    }
    
    class DeviceError {
        -_message: string
    }
```

Sources: [btlejack/link.py:16-29](), [btlejack/link.py:31-214]()

### Link Class

The `Link` class is responsible for:

1. Serial communication with BBC Micro:Bit devices
2. Packet framing and buffering
3. Synchronous and asynchronous reading
4. Command-response handling

Key methods:
- `write()`: Sends a packet to the device
- `async_read()`: Reads a packet asynchronously
- `read()`: Reads a packet synchronously
- `wait_packet()`: Waits for a specific packet type
- `reset()`: Resets the device
- `enable_jamming()` and `enable_hijacking()`: Controls jamming and hijacking functionality

Sources: [btlejack/link.py:31-214]()

## Packet Processing

The Packet layer handles encoding and decoding of the protocol messages exchanged between the host and the BBC Micro:Bit devices.

```mermaid
flowchart TD
    S["Supervisor"] --> |"send_packet()"| I["Interface"]
    I --> |"write()"| L["Link"]
    L --> |"write()"| Serial["Serial Port"]
    Serial --> |"read()"| L
    L --> |"async_read()"| I
    I --> |"read_packet()"| S
    
    P["PacketRegistry"] --> |"decode()"| RawPacket["Raw Packet"]
    RawPacket --> |"fromBytes()"| DecodedPacket["Decoded Packet"]
    
    L --> |"Uses"| P
```

Sources: [btlejack/link.py:95-129](), [btlejack/supervisors.py:34-38]()

The packet processing involves:

1. Converting high-level commands to binary packets using `toBytes()` method
2. Sending the packets over the serial link
3. Reading raw bytes from the serial link
4. Using the `PacketRegistry` to decode the raw bytes into appropriate packet objects

## Component Interactions

### Connection Recovery Flow

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant CR as "ConnectionRecovery"
    participant MSI as "MultiSnifferInterface"
    participant SSI as "SingleSnifferInterface"
    participant Link as "Link"
    participant MicroBit as "BBC Micro:Bit"
    
    CLI->>CR: create(access_address)
    CR->>MSI: create()
    CR->>MSI: recover_crcinit(access_address)
    MSI->>SSI: get_free_interface()
    MSI->>SSI: recover_crcinit(access_address)
    SSI->>Link: write(RecoverCrcInitCommand)
    Link->>MicroBit: send command
    MicroBit-->>Link: CrcNotification
    Link-->>SSI: decoded packet
    SSI-->>MSI: forward packet
    MSI-->>CR: on_packet_received(CrcNotification)
    CR->>CR: on_crc()
    CR->>MSI: recover_chm(access_address, crc)
    
    Note over CR,MicroBit: Similar flow for CHM, Hop Interval, and Hop Increment recovery
    
    CR->>MSI: enable_jamming(true)
    MSI->>SSI: enable_jamming(true)
    SSI->>Link: enable_jamming(true)
    Link->>MicroBit: send command
    
    CR->>MSI: enable_hijacking(true)
    MSI->>SSI: enable_hijacking(true)
    SSI->>Link: enable_hijacking(true)
    Link->>MicroBit: send command
    MicroBit-->>Link: HijackStatusNotification
    Link-->>SSI: decoded packet
    SSI-->>MSI: forward packet
    MSI-->>CR: on_packet_received(HijackStatusNotification)
    CR->>CR: on_hijacking_success()
```

Sources: [btlejack/supervisors.py:134-216](), [btlejack/jobs.py:234-245](), [btlejack/link.py:165-177]()

### Connection Sniffing Flow

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant CS as "ConnectionSniffer"
    participant MSI as "MultiSnifferInterface"
    participant SSI as "SingleSnifferInterface"
    participant Link as "Link"
    participant MicroBit as "BBC Micro:Bit"
    
    CLI->>CS: create(bd_address)
    CS->>MSI: create(3)
    CS->>MSI: sniff_connection(bd_address)
    MSI->>SSI: sniff_connection(bd_address, channel)
    
    loop For each channel (37, 38, 39)
        MSI->>SSI: sniff_connection(bd_address, channel)
        SSI->>Link: write(SniffConnReqCommand)
        Link->>MicroBit: send command
    end
    
    MicroBit-->>Link: ConnectionRequestNotification
    Link-->>SSI: decoded packet
    SSI-->>MSI: forward packet
    MSI-->>CS: on_packet_received(ConnectionRequestNotification)
    CS->>CS: on_connection()
    CS->>CS: state = STATE_FOLLOWING
```

Sources: [btlejack/supervisors.py:407-453](), [btlejack/jobs.py:119-125](), [btlejack/link.py:201-213]()

## Mode State Transitions

The following table summarizes the state transitions for the interface modes and supervisor states:

| Operation | AbstractInterface Mode | Supervisor State | Description |
|-----------|------------------------|------------------|-------------|
| Scan Access Addresses | MODE_SCANNING | N/A | Scanning for BLE access addresses |
| Recover CRCInit | MODE_RECOVER_CRC | STATE_RECOVER_CRC | Recovering the CRC initializer |
| Recover Channel Map | MODE_RECOVER_CHM | STATE_RECOVER_CHM/STATE_RECOVER_CCHM | Recovering the channel map |
| Recover Hop Parameters | MODE_RECOVER_HOP | STATE_RECOVER_HOPINTER/STATE_RECOVER_HOPINC | Recovering hop interval and increment |
| Recover PRNG (BLE 5) | MODE_RECOVER_PRNG | STATE_RECOVER_PRNG | Recovering BLE 5 PRNG state |
| Sniffing | MODE_SNIFFING | STATE_FOLLOWING | Following a connection |
| Jamming | MODE_SNIFFING | STATE_FOLLOWING | Jamming a connection |
| Hijacking | MODE_SNIFFING | STATE_HIJACKING/STATE_HIJACKED | Hijacking a connection |

Sources: [btlejack/interface.py:12-21](), [btlejack/supervisors.py:142-150](), [btlejack/supervisors.py:415-419]()

---

# Page: Command Flow

# Command Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btlejack/__init__.py](btlejack/__init__.py)
- [btlejack/supervisors.py](btlejack/supervisors.py)
- [btlejack/ui.py](btlejack/ui.py)

</details>



This document describes how user commands flow through the BTLEjack system, from initial command-line input to hardware execution and response handling. It explains the sequence of operations that occur when users execute commands like scanning for connections, following existing connections, or hijacking BLE devices.

For information about the core components that process these commands, see [Core Components](#4.1). For details on how BLE packets are processed after capture, see [BLE Packet Processing](#4.3).

## Command Flow Overview

BTLEjack's command flow follows a layered architecture where user commands are parsed, dispatched to appropriate supervisors, and ultimately translated into hardware instructions that control BLE radio operations.

```mermaid
flowchart TD
    subgraph "Command Input"
        CLI["CLI Arguments"]
        Parser["ArgumentParser"]
    end
    
    subgraph "Command Handling"
        SupervisorSelection["Supervisor Selection"]
        SupervisorInit["Supervisor Initialization"]
        ProcessLoop["Packet Processing Loop"]
    end
    
    subgraph "Hardware Communication"
        Interface["Interface"]
        Link["Serial Link"]
        MicroBit["Micro:Bit Firmware"]
    end
    
    CLI --> Parser
    Parser --> SupervisorSelection
    SupervisorSelection --> SupervisorInit
    SupervisorInit --> ProcessLoop
    ProcessLoop --> Interface
    Interface --> Link
    Link --> MicroBit
    MicroBit --> Link
    Link --> ProcessLoop
```

Sources: [btlejack/__init__.py:48-397](), [btlejack/supervisors.py:26-69]()

## Command Line Parsing

The command flow begins with the user providing command-line arguments to the `btlejack` executable. These arguments are parsed by the `main()` function in `__init__.py`, which determines the operation mode and configuration parameters.

### Main Command Line Options

| Option | Short | Description | Related Operation |
|--------|-------|-------------|-------------------|
| `--scan-connections` | `-s` | Scan for active BLE connections | Creates `CLIAccessAddressSniffer` |
| `--follow <addr>` | `-f` | Follow an existing connection with given access address | Creates `CLIConnectionRecovery` |
| `--connreq <addr>` | `-c` | Sniff for new connections with given BD address | Creates `CLIConnectionSniffer` |
| `--jamming` | `-j` | Jam an active connection (with `-f`) | Enables jamming on connection |
| `--hijack` | `-t` | Hijack an active connection (with `-f`) | Enables hijacking on connection |
| `--channel-map <map>` | `-m` | Set channel map (with `-f`) | Configures connection recovery |
| `--hop-interval <hop>` | `-p` | Set hop interval (with `-f`) | Configures connection recovery |
| `--crc <crc>` | `-k` | Set CRCInit value (with `-f`) | Configures connection recovery |

Sources: [btlejack/__init__.py:52-196]()

### Argument Processing

The command-line arguments determine which supervisor class will be instantiated to handle the requested operation:

```mermaid
flowchart TD
    Start["main() function"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> CommandCheck{"Command Type"}
    
    CommandCheck -->|"--scan-connections"| ScanAA["Create CLIAccessAddressSniffer"]
    CommandCheck -->|"--follow"| RecoverConn["Create CLIConnectionRecovery"]
    CommandCheck -->|"--connreq"| SniffConn["Create CLIConnectionSniffer"]
    
    ScanAA --> SetupInterface["Setup Interface"]
    RecoverConn --> SetupInterface
    SniffConn --> SetupInterface
    
    SetupInterface --> ProcessLoop["Start Packet Processing Loop"]
```

Sources: [btlejack/__init__.py:198-370](), [btlejack/__init__.py:377-390]()

## Supervisor Selection and Initialization

Based on the command-line arguments, one of three UI supervisor classes is instantiated:

1. **CLIAccessAddressSniffer**: For scanning active BLE connections
2. **CLIConnectionRecovery**: For following existing connections, possibly with jamming or hijacking
3. **CLIConnectionSniffer**: For detecting and following new connections as they are established

Each supervisor inherits from a base supervisor class (AccessAddressSniffer, ConnectionRecovery, or ConnectionSniffer) and extends it with CLI-specific functionality.

```mermaid
classDiagram
    class Supervisor {
        +process_packets()
        +on_packet_received()
        +send_packet()
    }
    
    class AccessAddressSniffer {
        +on_access_address()
    }
    
    class ConnectionRecovery {
        +on_crc()
        +on_chm()
        +on_hopinterval()
        +on_hopincrement()
        +jam()
        +hijack()
    }
    
    class ConnectionSniffer {
        +on_connection()
        +sniff()
    }
    
    class CLIAccessAddressSniffer {
        +on_verbose()
        +on_debug()
    }
    
    class CLIConnectionRecovery {
        +on_hijacking_success()
        +on_hijacking_failed()
    }
    
    class CLIConnectionSniffer {
        +on_connection()
        +on_connection_lost()
    }
    
    Supervisor <|-- AccessAddressSniffer
    Supervisor <|-- ConnectionRecovery
    Supervisor <|-- ConnectionSniffer
    
    AccessAddressSniffer <|-- CLIAccessAddressSniffer
    ConnectionRecovery <|-- CLIConnectionRecovery
    ConnectionSniffer <|-- CLIConnectionSniffer
```

Sources: [btlejack/supervisors.py:25-560](), [btlejack/ui.py:331-678]()

### Supervisor Initialization

Each supervisor is initialized with parameters derived from command-line arguments:

1. **CLIAccessAddressSniffer**: Initialized with device list and output options
2. **CLIConnectionRecovery**: Initialized with access address, optional channel map, CRC, hop interval, and flags for hijacking or jamming
3. **CLIConnectionSniffer**: Initialized with BD address to monitor for new connections

The supervisors then initialize their respective interfaces (SingleSnifferInterface or MultiSnifferInterface) to communicate with the hardware.

Sources: [btlejack/ui.py:331-344](), [btlejack/ui.py:366-382](), [btlejack/ui.py:454-504]()

## Packet Processing Loop

After supervisor initialization, the main function enters a packet processing loop that continually polls for new packets from the hardware:

```mermaid
sequenceDiagram
    participant Main as "main() function"
    participant Supervisor
    participant Interface
    participant Link
    participant Firmware as "Micro:Bit Firmware"
    
    Main->>Supervisor: process_packets()
    loop Until termination
        Supervisor->>Interface: read_packet()
        Interface->>Link: read()
        Link->>Firmware: Serial communication
        Firmware-->>Link: Packet data
        Link-->>Interface: Raw packet
        Interface-->>Supervisor: Decoded packet
        Supervisor->>Supervisor: on_packet_received()
        Supervisor->>Supervisor: Dispatch to handler
    end
```

Sources: [btlejack/__init__.py:386-390](), [btlejack/supervisors.py:33-38]()

### Packet Handling

When a packet is received, the `on_packet_received()` method in the supervisor determines the packet type and dispatches it to the appropriate handler:

```mermaid
flowchart TD
    Start["on_packet_received()"] --> TypeCheck{"Packet Type"}
    
    TypeCheck -->|"VerbosePacket"| OnVerbose["on_verbose()"]
    TypeCheck -->|"DebugPacket"| OnDebug["on_debug()"]
    TypeCheck -->|"ConnectionLostNotification"| OnLost["on_connection_lost()"]
    
    subgraph "ConnectionRecovery Handler"
        TypeCheck -->|"CrcNotification"| OnCrc["on_crc()"]
        TypeCheck -->|"ChannelMapNotification"| OnChm["on_chm()"]
        TypeCheck -->|"HopIntervalNotification"| OnHopInterval["on_hopinterval()"]
        TypeCheck -->|"HopIncrementNotification"| OnHopIncrement["on_hopincrement()"]
        TypeCheck -->|"HijackStatusNotification"| OnHijackStatus{"status?"}
        
        OnHijackStatus -->|"true"| OnSuccess["on_hijacking_success()"]
        OnHijackStatus -->|"false"| OnFailed["on_hijacking_failed()"]
    end
    
    subgraph "ConnectionSniffer Handler"
        TypeCheck -->|"ConnectionRequestNotification"| OnConnection["on_connection()"]
    end
    
    TypeCheck -->|"BLE LL Data"| OnLLPacket["on_ll_packet()"]
```

Sources: [btlejack/supervisors.py:40-46](), [btlejack/supervisors.py:226-331](), [btlejack/supervisors.py:470-526]()

## Connection Recovery Flow

One of the most complex command flows is the connection recovery process, which recovers parameters of an existing connection:

```mermaid
stateDiagram-v2
    [*] --> RECOVER_CRC
    RECOVER_CRC --> RECOVER_CHM: CRC recovered
    RECOVER_CRC --> RECOVER_CCHM: CRC recovered (multi-sniffer)
    RECOVER_CHM --> RECOVER_HOPINTER: CHM recovered
    RECOVER_CCHM --> RECOVER_HOPINTER: Combined CHM recovered
    RECOVER_HOPINTER --> RECOVER_HOPINC: Hop interval recovered
    RECOVER_HOPINTER --> RECOVER_PRNG: Hop interval recovered (BLE v5)
    RECOVER_HOPINC --> FOLLOWING: Hop increment recovered
    RECOVER_PRNG --> FOLLOWING: PRNG state recovered
    FOLLOWING --> HIJACKING: hijack() called
    HIJACKING --> HIJACKED: Hijacking successful
    HIJACKING --> IDLE: Hijacking failed
```

Sources: [btlejack/supervisors.py:142-150](), [btlejack/supervisors.py:153-205](), [btlejack/supervisors.py:226-331]()

## Hijacking Command Flow

When hijacking a connection, the command flow extends into an interactive prompt:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLIConnectionRecovery"
    participant Thread as "PromptThread"
    participant Interface
    participant Device as "BLE Device"
    
    User->>CLI: btlejack -f <addr> -t
    CLI->>CLI: hijack()
    CLI->>Interface: enable_hijacking(true)
    Interface-->>CLI: HijackStatusNotification(success=true)
    CLI->>CLI: on_hijacking_success()
    CLI->>Thread: Create & start PromptThread
    Thread->>User: Display interactive prompt
    
    loop Interactive Session
        User->>Thread: Enter command
        Thread->>Thread: dispatch_command()
        
        alt discover
            Thread->>Interface: Send GATT discovery request
            Interface->>Device: Forward request
            Device-->>Interface: Response
            Interface-->>Thread: Process response
            Thread->>User: Display services/characteristics
        else read
            Thread->>Interface: Send GATT read request
            Interface->>Device: Forward request
            Device-->>Interface: Attribute value
            Interface-->>Thread: Process response
            Thread->>User: Display value
        else write
            Thread->>Interface: Send GATT write request
            Interface->>Device: Forward request
            Device-->>Interface: Confirmation
            Interface-->>Thread: Process response
        else ll
            Thread->>Interface: Send raw LL packet
            Interface->>Device: Forward packet
        else disconnect
            Thread->>Interface: Send disconnect command
            Interface->>Device: Disconnect
            Thread->>Thread: cancel()
            Thread->>CLI: hijack_done()
        end
    end
```

Sources: [btlejack/ui.py:25-330](), [btlejack/supervisors.py:217-224](), [btlejack/ui.py:638-644]()

## Connection Sniffing Flow

The connection sniffing process involves monitoring advertising channels for connection requests:

```mermaid
flowchart TD
    Start["sniff()"] --> SniffConn["interface.sniff_connection()"]
    SniffConn --> WaitReq["Wait for ConnectionRequestNotification"]
    WaitReq --> OnConnection["on_connection()"]
    OnConnection --> Follow["Start following connection"]
    Follow --> Process["Process LL packets"]
    
    Process --> JamCheck{"Jamming enabled?"}
    Process --> HijackCheck{"Hijacking enabled?"}
    
    JamCheck -->|"Yes"| EnableJam["enable_jamming(true)"]
    HijackCheck -->|"Yes"| EnableHijack["enable_hijacking(true)"]
    
    EnableHijack --> WaitStatus["Wait for HijackStatusNotification"]
    WaitStatus --> StatusCheck{"status?"}
    StatusCheck -->|"true"| Success["on_hijacking_success()"]
    StatusCheck -->|"false"| Failed["on_hijacking_failed()"]
```

Sources: [btlejack/supervisors.py:421-427](), [btlejack/supervisors.py:436-442](), [btlejack/supervisors.py:470-526]()

## Complete Command Flow Example

Here's a complete example of the command flow for following and hijacking an existing connection:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line"
    participant CRSup as "CLIConnectionRecovery"
    participant Interface
    participant MicroBit
    participant BLEDevice
    
    User->>CLI: btlejack -f 0x12345678 -t
    CLI->>CRSup: Create supervisor(0x12345678, hijack=True)
    CRSup->>Interface: recover_crcinit(0x12345678)
    
    Interface->>MicroBit: Recover CRC command
    MicroBit->>BLEDevice: Sniff connection
    BLEDevice-->>MicroBit: BLE packets
    MicroBit-->>Interface: CRC notification
    Interface-->>CRSup: on_crc(0x123456)
    
    CRSup->>Interface: recover_chm(0x12345678, 0x123456)
    Interface->>MicroBit: Recover CHM command
    MicroBit->>BLEDevice: Monitor connection
    MicroBit-->>Interface: CHM notification
    Interface-->>CRSup: on_chm(0x1A2B3C4D5E)
    
    CRSup->>Interface: recover_hop(0x12345678, 0x123456, 0x1A2B3C4D5E)
    Interface->>MicroBit: Recover hop params command
    MicroBit->>BLEDevice: Analyze connection
    MicroBit-->>Interface: Hop interval notification
    Interface-->>CRSup: on_hopinterval(24)
    MicroBit-->>Interface: Hop increment notification
    Interface-->>CRSup: on_hopincrement(5)
    
    CRSup->>Interface: enable_hijacking(true)
    Interface->>MicroBit: Enable hijacking
    MicroBit->>BLEDevice: Intercept connection
    MicroBit-->>Interface: Hijack status notification
    Interface-->>CRSup: HijackStatusNotification(true)
    
    CRSup->>User: Interactive prompt
    User->>CRSup: discover
    CRSup->>Interface: Send GATT discovery
    Interface->>MicroBit: Forward GATT command
    MicroBit->>BLEDevice: Send over BLE
    BLEDevice-->>MicroBit: Service information
    MicroBit-->>Interface: Service data
    Interface-->>CRSup: GATT response
    CRSup->>User: Display services
```

Sources: [btlejack/__init__.py:332-344](), [btlejack/supervisors.py:153-205](), [btlejack/ui.py:454-504](), [btlejack/ui.py:638-644]()

## Error Handling in Command Flow

The command flow includes error handling for various scenarios:

1. **Device Connection Errors**: Handled by catching `DeviceError` when creating supervisors
2. **Connection Loss**: Detected via `ConnectionLostNotification` packets
3. **Hijacking Failure**: Handled by the supervisor's `on_hijacking_failed()` method
4. **User Termination**: CTRL+C is caught and handled to gracefully exit

```mermaid
flowchart TD
    Start["main() function"] --> TryCatch{"try"}
    
    TryCatch -->|"Normal execution"| ProcessLoop["Process packets loop"]
    
    ProcessLoop --> HandleSignal{"Signal handler"}
    HandleSignal -->|"CTRL+C"| Cleanup["Cleanup and exit"]
    
    TryCatch -->|"DeviceError"| DeviceErr["Display error message\nExit program"]
    TryCatch -->|"ForcedTermination"| ForcedExit["Graceful exit"]
    TryCatch -->|"IOError"| IOErr["File access error\nExit program"]
    TryCatch -->|"FifoError"| FifoErr["FIFO access error\nExit program"]
    
    subgraph "Connection Handling"
        ProcessLoop --> ConnectionLost{"ConnectionLostNotification"}
        ConnectionLost -->|"Yes"| OnLost["on_connection_lost()"]
        OnLost --> Reconnect["Attempt reconnect\nor exit"]
    end
```

Sources: [btlejack/__init__.py:377-396](), [btlejack/supervisors.py:235](), [btlejack/ui.py:666-678]()

## Conclusion

The command flow in BTLEjack follows a clear pattern from user input through to hardware execution. Commands are parsed, dispatched to the appropriate supervisor, which then communicates with the hardware through an interface. The response flows back through the same path, with supervisors handling different packet types and dispatching them to specific handlers.

This architecture provides a clean separation of concerns, with the CLI layer handling user interaction, the supervisor layer handling the business logic, and the interface layer handling hardware communication.

---

# Page: BLE Packet Processing

# BLE Packet Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btlejack/dissect/att.py](btlejack/dissect/att.py)
- [btlejack/dissect/l2cap.py](btlejack/dissect/l2cap.py)
- [btlejack/link.py](btlejack/link.py)
- [btlejack/packets.py](btlejack/packets.py)

</details>



This document describes how BTLEjack processes Bluetooth Low Energy (BLE) packets, from reception via the BBC Micro:Bit device to higher-level protocol dissection. The page covers the packet structure, registry system, and flow of packets through the software stack. For information about how these packets are used in sniffing, jamming, and hijacking operations, see [Core Functionality](#3).

## Packet Structure Overview

BTLEjack uses a custom packet format for communication between the host computer and the BBC Micro:Bit device. This format provides a structured way to encode commands, responses, and notifications related to BLE operations.

### BTLEjack Packet Format

```mermaid
classDiagram
    class "BTLEjack Packet" {
        +Magic Byte (0xBC)
        +Operation & Flags
        +Payload Length (2 bytes)
        +Payload (variable)
        +CRC (1 byte)
    }
    
    class "Operation Field" {
        +VERSION: 0x01
        +RESET: 0x02
        +SCAN_AA: 0x03
        +RECOVER: 0x04
        +Other operations...
    }
    
    class "Flags Field" {
        +CMD: 0x01
        +RESP: 0x02
        +NOTIFICATION: 0x04
    }
    
    "BTLEjack Packet" --> "Operation Field" : contains
    "BTLEjack Packet" --> "Flags Field" : contains
```

Sources: [btlejack/packets.py:63-182]()

The packet structure follows a specific format:
- **Magic byte**: Always 0xBC, used to identify the start of a packet
- **Operation & Flags**: Combined into a single byte
  - Lower 4 bits: Operation code (command type)
  - Upper 4 bits: Flags (indicating if packet is a command, response, or notification)
- **Payload Length**: 2-byte little-endian integer
- **Payload**: Variable length data
- **CRC**: 8-bit checksum

## Packet Registry System

BTLEjack implements a packet registry system to map between raw packets and their corresponding Python objects. This registry allows the system to dynamically decode incoming packets based on their operation codes and flags.

```mermaid
flowchart TD
    RawBytes["Raw Bytes"] --> Packet["Packet.fromBytes()"]
    Packet --> PacketRegistry["PacketRegistry.decode()"]
    PacketRegistry --> DecodedPacket["Decoded Specific Packet Class"]
    
    Register["@register_packet decorator"] --> PacketRegistry
    
    subgraph "Various Packet Types"
        VersionResponse["VersionResponse"]
        ResetResponse["ResetResponse"]
        AccessAddressNotification["AccessAddressNotification"]
        BlePacketNotification["BlePacketNotification"]
        Other["Other packet types..."]
    end
    
    DecodedPacket --> VersionResponse
    DecodedPacket --> ResetResponse
    DecodedPacket --> AccessAddressNotification
    DecodedPacket --> BlePacketNotification
    DecodedPacket --> Other
```

Sources: [btlejack/packets.py:10-60](), [btlejack/packets.py:183-859]()

The packet registry consists of:

1. **Packet Class**: Base class for all packets [btlejack/packets.py:63-182]()
2. **PacketRegistry**: Static registry that maps operation and flag combinations to packet classes [btlejack/packets.py:32-60]()
3. **register_packet Decorator**: Used to register packet classes with their operation and flag combinations [btlejack/packets.py:10-30]()

Each specific packet type (like `VersionResponse`, `CrcNotification`, etc.) is registered with the registry via the decorator, which associates the packet's operation code and flags with its class.

Table of key packet types and their uses:

| Packet Type | Operation/Flag | Description |
|-------------|----------------|-------------|
| VersionResponse | 0x01/0x02 | Reports firmware version |
| ResetResponse | 0x02/0x02 | Confirms device reset |
| AccessAddressNotification | 0x00/0x04 | Reports detected access address |
| CrcNotification | 0x01/0x04 | Reports recovered CRC initialization value |
| ChannelMapNotification | 0x02/0x04 | Reports recovered channel map |
| BlePacketNotification | 0x05/0x04 | Contains captured BLE packet data |
| ConnectionRequestNotification | 0x06/0x04 | Reports intercepted connection request |

## Serial Link Communication

The `Link` class provides the interface between the host computer and the BBC Micro:Bit device via a serial connection. It handles the low-level communication details and converts between raw bytes and packet objects.

```mermaid
sequenceDiagram
    participant Host as "Host System"
    participant Link as "Link Class"
    participant Serial as "Serial Interface"
    participant Microbit as "BBC Micro:Bit"
    
    Host->>Link: write(packet)
    Link->>Link: packet.toBytes()
    Link->>Serial: write(raw_bytes)
    Serial->>Microbit: Send via serial
    
    Microbit->>Serial: Send response
    Serial->>Link: read()
    Link->>Link: Process buffer
    Link->>Link: Extract complete packet
    Link->>Host: return Packet object
    
    Host->>Link: wait_packet(PacketClass)
    loop Until matching packet received
        Link->>Serial: read()
        Serial->>Link: raw bytes
        Link->>Link: Packet.fromBytes()
        Link->>Link: PacketRegistry.decode()
        Link->>Link: Check packet type
    end
    Link->>Host: return decoded packet
```

Sources: [btlejack/link.py:31-97](), [btlejack/link.py:98-139](), [btlejack/link.py:140-214]()

The `Link` class provides several key methods:
- **write()**: Converts a packet to bytes and sends it over serial
- **read()** and **async_read()**: Read bytes from serial and convert them to packet objects
- **wait_packet()**: Waits for a specific packet type to be received
- **Various command methods**: Convenience methods for common operations (reset, get_version, etc.)

## BLE Protocol Dissection

BTLEjack includes dissectors for higher-layer BLE protocols, specifically L2CAP (Logical Link Control and Adaptation Protocol) and ATT (Attribute Protocol). These dissectors convert raw BLE packet payloads into structured protocol objects.

```mermaid
classDiagram
    class "L2CAP" {
        +payload: ATT
        +to_bytes()
        +from_bytes(raw)
    }
    
    class "ATT" {
        +method: int
        +command: bool
        +authsig: bytes
        +payload: Attribute
        +to_bytes()
        +from_bytes(raw)
    }
    
    class "Attribute" {
        +opcode: int
        +authsig: bytes
        +command: bool
        +is_command()
        +get_method()
    }
    
    class "ReadRequest" {
        +handle: int
        +to_bytes()
        +from_bytes(raw)
    }
    
    class "WriteRequest" {
        +handle: int
        +value: bytes
        +to_bytes()
        +from_bytes(raw)
    }
    
    class "ReadResponse" {
        +value: bytes
        +to_bytes()
        +from_bytes(raw)
    }
    
    L2CAP --> "ATT" : contains
    "ATT" --> "Attribute" : contains
    "Attribute" <|-- "ReadRequest"
    "Attribute" <|-- "WriteRequest"
    "Attribute" <|-- "ReadResponse"
    "Attribute" <|-- "OtherAttributes..."
```

Sources: [btlejack/dissect/l2cap.py:1-36](), [btlejack/dissect/att.py:1-347]()

The protocol dissection stack consists of:

1. **L2CAP**: Handles L2CAP packet format, extracting length and protocol fields
2. **ATT**: Processes ATT protocol packets, identifying the operation type
3. **Attribute Classes**: Specific implementations for different ATT operations (ReadRequest, WriteRequest, etc.)

The dissectors support both packet dissection (converting raw bytes to protocol objects) and assembly (converting protocol objects to raw bytes), allowing for both analysis of captured packets and creation of packets for injection.

## Complete Packet Flow

The following diagram illustrates the complete flow of packets through the BTLEjack system, from the hardware interface to the higher-level protocol analysis.

```mermaid
flowchart TD
    subgraph "Hardware Layer"
        Microbit["BBC Micro:Bit"]
        SerialPort["Serial Port"]
    end
    
    subgraph "Link Layer"
        Link["Link Class"]
        Link_Read["Link.read()"]
        Link_Write["Link.write()"]
    end
    
    subgraph "Packet Processing"
        PacketEncoding["Packet.toBytes()"]
        PacketDecoding["Packet.fromBytes()"]
        Registry["PacketRegistry"]
    end
    
    subgraph "Packet Types"
        Commands["Command Packets"]
        Responses["Response Packets"]
        Notifications["Notification Packets"]
        BLEPackets["BLE Packet Notifications"]
    end
    
    subgraph "Protocol Dissection"
        L2CAP["L2CAP Dissector"]
        ATT["ATT Dissector"]
    end
    
    subgraph "Business Logic"
        Supervisor["Supervisor Classes"]
        Interface["Interface Classes"]
    end
    
    Microbit <--> SerialPort
    SerialPort --> Link_Read
    Link_Write --> SerialPort
    
    Link_Read --> PacketDecoding
    PacketDecoding --> Registry
    Registry --> Commands
    Registry --> Responses
    Registry --> Notifications
    Registry --> BLEPackets
    
    BLEPackets --> L2CAP
    L2CAP --> ATT
    
    Supervisor --> Link
    Link --> Interface
    
    Commands --> PacketEncoding
    PacketEncoding --> Link_Write
    
    ATT --> Supervisor
    Notifications --> Supervisor
    Responses --> Supervisor
```

Sources: [btlejack/link.py:31-214](), [btlejack/packets.py:10-859](), [btlejack/dissect/l2cap.py:1-36](), [btlejack/dissect/att.py:1-347]()

## Key Implementation Components

### 1. Packet Encoding and Decoding

The base `Packet` class provides methods to convert between Python objects and raw bytes:

```python
# Converting from bytes to Packet object
packet = Packet.fromBytes(raw_data)

# Converting from Packet object to bytes
raw_data = packet.toBytes()
```

The `fromBytes` method checks for the magic byte, verifies the CRC, and extracts the packet components. The `toBytes` method constructs the packet with proper header, payload and CRC.

Sources: [btlejack/packets.py:120-163]()

### 2. Packet Registry

The registry system uses decorators to register packet classes:

```python
@register_packet(Packet.OP_VERSION, Packet.F_RESP)
class VersionResponse(Packet):
    # Class implementation
```

When decoding packets, the registry looks up the appropriate class based on the operation and flags:

```python
decoded_packet = PacketRegistry.decode(raw_packet)
```

Sources: [btlejack/packets.py:32-60]()

### 3. Protocol Dissection

For captured BLE packets, the protocol stack processes them from L2CAP to ATT:

```python
# L2CAP processing
l2cap_packet = L2CAP.from_bytes(raw_ble_data)

# ATT processing (handled by L2CAP if appropriate)
att_packet = l2cap_packet.payload
```

Sources: [btlejack/dissect/l2cap.py:25-35](), [btlejack/dissect/att.py:336-346]()

## Conclusion

BTLEjack's packet processing system provides a structured approach to handling BLE communication, from low-level serial communication with the BBC Micro:Bit device to high-level protocol analysis. The packet registry system allows for extensible packet types, while the protocol dissectors enable deep inspection of BLE traffic.

This architecture enables BTLEjack's core functionality of sniffing, jamming, and hijacking BLE connections by providing a comprehensive view of the BLE packets being transmitted between devices.

---

# Page: Hardware Integration

# Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.rst](README.rst)

</details>



This document provides an overview of how BTLEjack integrates with hardware devices to enable Bluetooth Low Energy (BLE) sniffing, jamming, and hijacking capabilities. It focuses on the architecture and components that facilitate communication between the host system and the hardware. For specific setup instructions, see [BBC Micro:Bit Setup and Configuration](#5.1), and for firmware installation details, see [Firmware Installation and Updates](#5.2).

## Supported Hardware

BTLEjack relies on specialized hardware to interface with BLE radio signals. The system supports the following hardware devices:

1. BBC Micro:Bit - The primary and recommended hardware platform
2. Adafruit Bluefruit LE Sniffer
3. nRF51822 Evaluation Kit

Each device runs a custom firmware that enables it to function as a BLE sniffer, jammer, or hijacker under the control of the BTLEjack host software.

Sources: [README.rst:4-5]()

## Hardware Integration Architecture

BTLEjack employs a layered architecture to manage hardware integration, with clear separation between host software components and hardware interfaces. The hardware layer manages the physical radio operations while the host software coordinates sniffing strategies and data processing.

### Hardware-Host Communication Model

```mermaid
flowchart TD
    subgraph "Host System"
        CLI["Command Line Interface"]
        Supervisor["Supervisor Classes\n(AccessAddressSniffer,\nConnectionRecovery,\nConnectionSniffer)"]
        Interface["Interface Classes\n(SingleSnifferInterface,\nMultiSnifferInterface)"]
        Link["Serial Link"]
        PktRegistry["Packet Registry"]
    end

    subgraph "Hardware Devices"
        Firmware["Custom Firmware"]
        Radio["BLE Radio"]
    end

    CLI --> Supervisor
    Supervisor --> Interface
    Interface --> Link
    Link <--> PktRegistry
    Link <--> Firmware
    Firmware --> Radio
    Radio <--> BLETraffic["BLE Traffic"]

    style CLI stroke-width:2px
    style Supervisor stroke-width:2px
    style Interface stroke-width:2px
    style Link stroke-width:2px
    style Firmware stroke-width:2px
```

The diagram illustrates how BTLEjack's host components communicate with hardware devices. Commands flow from the CLI through Supervisor classes to Interface implementations, which use the Serial Link to send commands to the firmware. The firmware controls the BLE radio to interact with BLE traffic.

Sources: [README.rst:12-15]()

## Interface Abstractions

BTLEjack implements hardware abstraction through interface classes that standardize communication with different hardware devices. This abstraction allows the system to support multiple hardware types while maintaining a consistent API.

### Interface Class Hierarchy

```mermaid
classDiagram
    class AbstractInterface {
        +reset()
        +scan_access_addresses()
        +recover_crcinit()
        +recover_chm()
        +recover_hop()
        +recover_prng()
        +sniff_connection()
    }
    
    class SingleSnifferInterface {
        +get_version()
        +send_packet()
        +read_packet()
    }
    
    class MultiSnifferInterface {
        +connect_device()
        +get_free_interface()
        +enable_jamming()
        +enable_hijacking()
    }
    
    class Link {
        +write()
        +read()
        +wait_packet()
        +reset()
    }
    
    AbstractInterface <|-- SingleSnifferInterface
    AbstractInterface <|-- MultiSnifferInterface
    SingleSnifferInterface --> Link : uses
    MultiSnifferInterface --> SingleSnifferInterface : contains
```

The `AbstractInterface` provides a common API that all hardware interfaces must implement. `SingleSnifferInterface` manages a single hardware device, while `MultiSnifferInterface` coordinates multiple devices for enhanced sniffing capabilities.

Sources: [README.rst:15-16]()

## Hardware Device Management

BTLEjack can manage one or multiple hardware devices, depending on the operation requirements. Using multiple devices significantly improves capture capabilities, especially when sniffing for new connections.

### Device Detection and Configuration

BTLEjack automatically detects connected compatible devices, but also allows manual specification of devices through the `-d` option:

```
btlejack -d /dev/ttyACM0 -d /dev/ttyACM2 -s
```

This flexibility enables support for custom hardware configurations and non-standard hardware devices.

Sources: [README.rst:55-67]()

## Multi-Device Parallel Operations

When using multiple BBC Micro:Bit devices, BTLEjack distributes operations across devices to accelerate connection parameter recovery and increase the probability of capturing connection requests.

```mermaid
sequenceDiagram
    participant "Host System" as Host
    participant "Device 1 (Channel 37)" as Dev1
    participant "Device 2 (Channel 38)" as Dev2
    participant "Device 3 (Channel 39)" as Dev3
    participant "BLE Devices" as BLE

    Host->>Dev1: Configure for channel 37
    Host->>Dev2: Configure for channel 38
    Host->>Dev3: Configure for channel 39
    
    par Parallel monitoring
        Dev1->>BLE: Monitor channel 37
        Dev2->>BLE: Monitor channel 38
        Dev3->>BLE: Monitor channel 39
    end
    
    BLE-->>Dev2: Connection request detected
    Dev2-->>Host: Report connection parameters
    Host->>Dev1: Reconfigure for connection following
    Host->>Dev2: Reconfigure for connection following
    Host->>Dev3: Reconfigure for connection following
    
    par Parallel parameter recovery
        Dev1->>BLE: Recover CRCInit
        Dev2->>BLE: Recover channel map
        Dev3->>BLE: Recover hop parameters
    end
    
    Dev1-->>Host: Report CRCInit
    Dev2-->>Host: Report channel map
    Dev3-->>Host: Report hop parameters
    
    Host->>Host: Synchronize with connection
```

The diagram illustrates how BTLEjack coordinates multiple devices across different BLE advertising channels (37, 38, and 39) to capture connection requests and recover connection parameters in parallel.

Sources: [README.rst:15-16](), [README.rst:112-113]()

## Hardware Capabilities and Limitations

Different hardware devices have different capabilities and limitations when working with BTLEjack:

| Hardware | BLE 4.x Support | BLE 5.x Support | Advantages | Limitations |
|----------|----------------|-----------------|------------|-------------|
| BBC Micro:Bit | Full | 1Mbps Uncoded PHY | Easy to set up, Low cost | Limited to 1Mbps PHY for BLE 5.x |
| Adafruit Bluefruit LE | Full | 1Mbps Uncoded PHY | Dedicated sniffer hardware | Requires external SWD programmer |
| nRF51822 Eval Kit | Full | 1Mbps Uncoded PHY | Development flexibility | Requires external SWD programmer |

The current hardware implementations cannot support the two new PHYs introduced in BLE 5, limiting BTLEjack to working with the 1Mbps uncoded PHY when dealing with BLE 5 connections.

Sources: [README.rst:7](), [README.rst:321-328]()

## Hardware-Specific Operations

Certain operations in BTLEjack require specific hardware configurations or have hardware-dependent behavior:

### BLE 5.x Operations

For BLE 5.x connections, hardware limitations restrict operations to the 1Mbps uncoded PHY. The `-5` flag must be specified to indicate that a BLE 5 connection is being targeted:

```
btlejack -f 0x11223344 -5
```

The hardware then attempts to recover connection parameters using a different approach specific to BLE 5's Channel Selection Algorithm #2 (CSA #2).

Sources: [README.rst:321-328](), [README.rst:337-344]()

### Multi-Device Benefits for Connection Sniffing

Using three BBC Micro:Bit devices simultaneously provides significant advantages for monitoring all advertising channels simultaneously:

```mermaid
graph TD
    subgraph "BTLEjack Host"
        MS["MultiSnifferInterface"]
    end
    
    subgraph "Hardware Devices"
        MB1["Micro:Bit #1\n(Channel 37)"]
        MB2["Micro:Bit #2\n(Channel 38)"]
        MB3["Micro:Bit #3\n(Channel 39)"]
    end
    
    subgraph "BLE Environment"
        ADV37["Advertising\nChannel 37"]
        ADV38["Advertising\nChannel 38"]
        ADV39["Advertising\nChannel 39"]
        CONN["Connection\nEvents"]
    end
    
    MS --> MB1
    MS --> MB2
    MS --> MB3
    
    MB1 --> ADV37
    MB2 --> ADV38
    MB3 --> ADV39
    
    ADV37 --> CONN
    ADV38 --> CONN
    ADV39 --> CONN
```

This configuration maximizes the chance of capturing connection requests, as these can occur on any of the three advertising channels.

Sources: [README.rst:15-16]()

## Integration with Wireshark

BTLEjack enables live analysis of captured packets through hardware by supporting FIFO pipes to Wireshark:

```
btlejack -c any -w /tmp/blepipe
```

This integration allows real-time monitoring of BLE traffic captured by the hardware devices.

Sources: [README.rst:300-315]()

## Troubleshooting Hardware Integration

When using BTLEjack on systems like Raspberry Pi, certain configurations can interfere with hardware device detection:

```
# These configurations need to be removed if using virtual ethernet over USB
# Remove from boot/config.txt:
dtoverlay=dwc2
# Remove from boot/cmdline.txt:
modules-load=dwc2,g_ether
```

Such configurations can interfere with the USB connections to the sniffer devices.

Sources: [README.rst:317-319]()

---

# Page: BBC Micro:Bit Setup and Configuration

# BBC Micro:Bit Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/jobs.py](btlejack/jobs.py)
- [btlejack/link.py](btlejack/link.py)

</details>



This document covers the process of setting up and configuring BBC Micro:Bit devices for use with BTLEjack. It outlines hardware requirements, physical connections, device detection, and verification steps to ensure your devices are properly configured to perform BLE sniffing, jamming, and hijacking operations.

For information about updating firmware on already configured devices, see [Firmware Installation and Updates](#5.2).

## Hardware Requirements

For optimal BTLEjack functionality, you'll need:

- One to three BBC Micro:Bit devices (three devices recommended for best performance)
- USB cables for each Micro:Bit
- A computer running a UNIX-based system (including Raspberry Pi)
- Optional: USB hub if connecting multiple devices

The power consumption of a Micro:Bit is low enough that you can use a single USB port and a passive hub for powering all three recommended units.

## Physical Connection Setup

### Connection Diagram

```mermaid
graph TD
    Host["Host Computer"] --- Hub["USB Hub"]
    Hub --- MB1["Micro:Bit #1"]
    Hub --- MB2["Micro:Bit #2"]
    Hub --- MB3["Micro:Bit #3"]
    
    MB1 --- CH37["BLE Channel 37 (2402 MHz)"]
    MB2 --- CH38["BLE Channel 38 (2426 MHz)"]
    MB3 --- CH39["BLE Channel 39 (2480 MHz)"]
    
    CH37 --- BLETarget["Target BLE Devices"]
    CH38 --- BLETarget
    CH39 --- BLETarget
```

Sources: [README.rst:13-15]()

To connect your Micro:Bit devices:

1. Connect each Micro:Bit to your computer using USB cables
2. If using multiple devices, use a USB hub to connect all devices
3. When properly connected, each Micro:Bit should appear as a mass storage device with "MICROBIT" in the mount point

## Firmware Installation

To install the BTLEjack firmware on your Micro:Bit devices:

1. Install the BTLEjack Python package:
   ```
   sudo pip3 install btlejack
   ```

2. Connect your Micro:Bit device(s) to your computer via USB

3. Mount the device(s) (they should appear as mass storage devices)

4. Run the firmware installation command:
   ```
   btlejack -i
   ```

This will program all connected Micro:Bit devices with the appropriate firmware for use with BTLEjack. It's recommended to perform this firmware installation procedure each time you update BTLEjack to ensure firmware compatibility.

### Firmware Installation Flow

```mermaid
sequenceDiagram
    participant User
    participant BTLEjack
    participant Filesystem
    participant MicroBit
    
    User->>BTLEjack: Execute "btlejack -i"
    BTLEjack->>Filesystem: Search for mounted devices
    Filesystem->>BTLEjack: Return paths containing "MICROBIT"
    BTLEjack->>MicroBit: Copy firmware to each device
    MicroBit->>MicroBit: Install firmware
    MicroBit->>BTLEjack: Reset with new firmware
    BTLEjack->>User: Confirm successful installation
```

Sources: [README.rst:27-34]()

## Device Detection and Initialization

BTLEjack identifies Micro:Bit devices by their USB Vendor ID (0x0D28) and Product ID (0x0204). When initializing, the software scans available serial ports for devices matching these identifiers.

### Device Detection Process

```mermaid
graph TD
    Start["Initialize BTLEjack"] --> MultiSniffer["Create MultiSnifferInterface"]
    MultiSniffer --> ScanPorts["Scan Serial Ports"]
    ScanPorts --> CheckID{"Check VID:PID=0x0D28:0x0204"}
    CheckID -->|"Match Found"| AddDevice["Add Device to List"]
    CheckID -->|"No Match"| NextPort["Check Next Port"]
    NextPort --> CheckID
    AddDevice --> MorePorts{"More Ports?"}
    MorePorts -->|"Yes"| NextPort
    MorePorts -->|"No"| CreateInterfaces["Create SingleSnifferInterface for each Device"]
    CreateInterfaces --> Connect["Connect to Devices"]
    Connect --> Reset["Reset Devices"]
```

Sources: [btlejack/jobs.py:145-170](), [btlejack/link.py:36-54]()

The device detection logic is primarily implemented in the `MultiSnifferInterface` class, which automatically detects connected Micro:Bit devices:

```python
# Enumerate available interfaces
self.devices = []
if devices is None:
    for port in comports():
        if type(port) is tuple:
            if "VID:PID=0d28:0204" in port[-1]:
                self.devices.append(port[0])
        elif port.vid == 0x0D28 and port.pid == 0x0204:
            self.devices.append(port.device)
```

If no devices are found, the system will raise a `DeviceError` with the message "No compatible device found".

## Device Initialization Protocol

When a Micro:Bit device is connected, BTLEjack performs the following initialization sequence:

```mermaid
sequenceDiagram
    participant Host as "Host System"
    participant Link as "Link Class"
    participant Microbit as "Micro:Bit Device"
    
    Host->>Link: Create Link object
    Link->>Microbit: Open serial port (115200 baud)
    Link->>Microbit: Send ResetCommand
    Microbit->>Link: Reply with ResetResponse
    Link->>Microbit: Send VersionCommand
    Microbit->>Link: Reply with VersionResponse(major, minor)
    Link->>Host: Return firmware version
```

Sources: [btlejack/link.py:149-163]()

## BTLEjack Interface Architecture

The interface architecture in BTLEjack consists of several layers that handle device communication:

```mermaid
classDiagram
    class MultiSnifferInterface {
        +interfaces: list
        +devices: list
        +connect_device(index, baudrate)
        +get_free_interface()
        +sniff_connection(bd_address)
        +recover_chm(access_address, crcinit)
    }
    
    class SingleSnifferInterface {
        +link: Link
        +version: tuple
        +get_version()
        +reset()
        +send_packet(packet)
    }
    
    class Link {
        +interface: Serial
        +rx_buffer: bytes
        +reset()
        +get_version()
        +write(packet)
        +read()
    }
    
    class AbstractInterface {
        +MODE_IDLE
        +MODE_RECOVER_CRC
        +MODE_RECOVER_CHM
        +MODE_RECOVER_HOP
        +is_idling()
    }
    
    AbstractInterface <|-- SingleSnifferInterface
    AbstractInterface <|-- MultiSnifferInterface
    SingleSnifferInterface --> Link : uses
    MultiSnifferInterface --> SingleSnifferInterface : manages
```

Sources: [btlejack/jobs.py:13-33](), [btlejack/jobs.py:137-358](), [btlejack/link.py:31-196]()

## Verifying the Setup

To verify that your Micro:Bit devices are properly set up and recognized by BTLEjack:

1. Keep the devices connected after firmware installation
2. Run the command `btlejack -s` to scan for BLE connections
3. BTLEjack should detect your devices and report them as available sniffers

Example output:
```
BtleJack version 2.0

[i] Detected sniffers:
 > Sniffer #0: fw version 2.0
 > Sniffer #1: fw version 2.0
 > Sniffer #2: fw version 2.0

[i] Enumerating existing connections ...
```

If BTLEjack shows the detected sniffers with their firmware versions, your setup is successful.

Sources: [README.rst:73-84]()

## Multi-Device Functionality

When using multiple Micro:Bit devices, BTLEjack assigns different roles to each device based on the operation being performed.

### Connection Sniffing Allocation

For connection sniffing, each device is assigned to monitor one of the three BLE advertising channels (37, 38, and 39):

```mermaid
graph TD
    MSI["MultiSnifferInterface.sniff_connection()"] --> Reset["Reset devices"]
    Reset --> CH37["Device #1: Monitor Channel 37"]
    Reset --> CH38["Device #2: Monitor Channel 38"]
    Reset --> CH39["Device #3: Monitor Channel 39"]
    CH37 --> Detect["Detect connection requests"]
    CH38 --> Detect
    CH39 --> Detect
    Detect --> Params["Recover connection parameters"]
```

Sources: [btlejack/jobs.py:247-260]()

The relevant code that distributes channel monitoring across multiple devices:

```python
def sniff_connection(self, bd_address):
    """
    Sniff a specific bd address on multiple channels.
    """
    self.active_link = None
    channels = [37, 38, 39]

    # initialize jobs
    for i,link in enumerate(self.interfaces[:len(channels)]):
        link.reset()
        link.set_timeout(0)
        link.sniff_connection(bd_address, channels[i])
    super().sniff_connection()
```

### Channel Map Recovery Parallelization

For recovering the BLE channel map, BTLEjack divides the 37 BLE data channels among the available devices:

```mermaid
graph TD
    start["MultiSnifferInterface.recover_chm()"] --> reset["Reset devices"]
    reset --> calc["Calculate channel ranges"]
    calc --> dev1["Device #1: Channels 0-12"]
    calc --> dev2["Device #2: Channels 13-24"]
    calc --> dev3["Device #3: Channels 25-36"]
    dev1 --> collect["Collect results from all devices"]
    dev2 --> collect
    dev3 --> collect
    collect --> chm["Complete channel map"]
```

Sources: [btlejack/jobs.py:308-329]()

The channel division is calculated dynamically based on the number of available devices:

```python
# create mapping ranges
n = int(37 / nb_devices)
ranges = []
start = 0
for i in range(nb_devices):
    if i < (nb_devices-1):
        ranges.append((start, start+n))
        start += n
    else:
        ranges.append((start, 37))
```

## Using Alternative Hardware

While BBC Micro:Bit devices are recommended, BTLEjack also supports:

- Adafruit's Bluefruit LE sniffer
- nRF51822 Eval Kit (such as the BLE400 by Waveshare)

For these devices, you need to:

1. Use an external SWD programmer to flash the firmware
2. Download the appropriate firmware from the BTLEjack firmware repository
3. Use the `-d` option to specify the device path when running BTLEjack:
   ```
   btlejack -d /dev/ttyACM0 -d /dev/ttyACM1 -s
   ```

Sources: [README.rst:36-38](), [README.rst:55-67]()

## Troubleshooting

### Common Issues

| Issue | Possible Solutions |
|-------|-------------------|
| **Device not detected** | • Verify USB cable connection<br>• Check if the device appears as a mass storage device<br>• Ensure "MICROBIT" is in the mount point<br>• Try a different USB port |
| **Firmware installation fails** | • Ensure the device is properly mounted<br>• Check write permissions to the mount point<br>• Reconnect the device and try again |
| **"No compatible device found" error** | • Verify VID:PID matches 0x0D28:0x0204<br>• Check if devices are properly connected<br>• Try with a different USB cable |
| **Device stops responding** | • Reset by running `btlejack -i` again<br>• Disconnect and reconnect the device<br>• Check for USB power issues |

### Raspberry Pi USB Conflicts

If using a Raspberry Pi with USB ethernet enabled, you may need to disable the virtual ethernet over USB as it can interfere with the sniffers' USB connections:

1. Remove `dtoverlay=dwc2` from `/boot/config.txt`
2. Remove `modules-load=dwc2,g_ether` from `/boot/cmdline.txt`
3. Reboot the Raspberry Pi

Sources: [README.rst:316-318]()

## Performance Considerations

For optimal performance with BTLEjack:

1. **Use multiple devices**: Three Micro:Bit devices provide the best coverage by monitoring all three BLE advertising channels simultaneously
2. **Position devices properly**: Keep devices a few inches apart to minimize interference
3. **Update firmware regularly**: Run `btlejack -i` after updating BTLEjack to ensure firmware compatibility
4. **Use direct connections**: If experiencing connectivity problems, try connecting devices directly to your computer rather than through a USB hub

Using multiple Micro:Bit devices significantly improves BTLEjack's capabilities by distributing workloads and monitoring multiple channels simultaneously, which is crucial for reliable BLE connection sniffing and parameter recovery.

Sources: [README.rst:15-15](), [README.rst:112-112]()

---

# Page: Firmware Installation and Updates

# Firmware Installation and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btlejack/__init__.py](btlejack/__init__.py)

</details>



## Purpose and Scope

This document covers the process of installing and updating the custom firmware on BBC Micro:Bit devices for use with BTLEjack. The firmware enables the Micro:Bit to function as a BLE sniffer interface, allowing it to capture, analyze, and manipulate BLE traffic. For information about initial BBC Micro:Bit setup and configuration, see [BBC Micro:Bit Setup and Configuration](#5.1).

## Firmware Overview

BTLEjack requires compatible hardware running special firmware to interface with BLE devices. The system includes built-in firmware files that are designed for different Micro:Bit interface versions.

```mermaid
flowchart TD
    subgraph "Firmware Versions"
        FW1["btlejack-fw-v1.hex"]
        FW2["btlejack-fw-v2.hex"]
    end
    
    subgraph "Micro:Bit Interface Versions"
        V1["Interface Version: 234/241/249/253"]
        V2["Interface Version: 255/256/257/258"]
    end
    
    FW1 -->|"compatible with"| V1
    FW2 -->|"compatible with"| V2
    
    subgraph "Installation Process"
        CLI["BTLEjack CLI\n--install option"]
        DETECT["Detect Mounted\nMicro:Bit Devices"]
        READ["Read Interface Version\nfrom DETAILS.TXT"]
        SELECT["Select Compatible\nFirmware"]
        COPY["Copy Firmware\nto Device"]
    end
    
    CLI --> DETECT
    DETECT --> READ
    READ --> SELECT
    SELECT --> COPY
```

Sources: [btlejack/__init__.py:204-266]()

## Firmware Installation Process

### Automatic Installation

BTLEjack provides a built-in mechanism to install the appropriate firmware on connected Micro:Bit devices. This is the recommended method as it automatically selects the correct firmware version based on your device.

1. Connect your Micro:Bit device(s) to your computer via USB
2. Ensure the devices are mounted as mass storage devices
3. Run the BTLEjack installation command:

```
btlejack -i
```

The system will:
1. Scan for mounted Micro:Bit devices
2. Read each device's interface version from its DETAILS.TXT file
3. Select the appropriate firmware file
4. Flash the firmware to the device

Sources: [btlejack/__init__.py:182-187](), [btlejack/__init__.py:204-266]()

### Supported Micro:Bit Versions

BTLEjack includes firmware files for specific Micro:Bit interface versions:

| Firmware File | Compatible Interface Versions |
|---------------|-------------------------------|
| btlejack-fw-v1.hex | 234, 241, 249, 253 |
| btlejack-fw-v2.hex | 255, 256, 257, 258 |

Sources: [btlejack/__init__.py:212-221]()

## Firmware Installation Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "BTLEjack CLI"
    participant OS as "Operating System"
    participant MicroBit as "Micro:Bit Device"
    
    User->>CLI: "btlejack -i"
    Note over CLI: Parse arguments and detect install flag
    CLI->>OS: Check mounted volumes
    OS-->>CLI: Return list of mounted volumes
    
    loop For each potential Micro:Bit volume
        CLI->>MicroBit: Read DETAILS.TXT
        MicroBit-->>CLI: Return interface version
        
        Note over CLI: Select appropriate firmware
        
        CLI->>MicroBit: Write firmware to fw.hex
        Note over MicroBit: Device automatically flashes firmware
    end
    
    CLI-->>User: Display success/failure message
```

Sources: [btlejack/__init__.py:224-262]()

## Technical Implementation Details

The firmware installation process is implemented in the main CLI code. When the `-i` or `--install` option is provided, BTLEjack:

1. Locates the embedded firmware files in the package's `data` directory
2. Maps Micro:Bit interface versions to the appropriate firmware file
3. On POSIX systems:
   - Scans mounted volumes using the `mount` command
   - Identifies Micro:Bit devices using regex pattern matching
   - Reads the interface version from DETAILS.TXT
   - Copies the appropriate firmware file to the device as `fw.hex`

The system maintains compatibility with multiple Micro:Bit firmware versions, ensuring broad hardware support.

Sources: [btlejack/__init__.py:204-266]()

## Operating System Compatibility

Currently, the automatic firmware installation functionality is only available on POSIX-compliant operating systems (Linux, macOS, etc.). Windows users need to manually flash the firmware.

```mermaid
flowchart TD
    START["Start Installation"]
    OS{"OS Type?"}
    POSIX["POSIX System\n(Linux, macOS)"]
    WIN["Windows"]
    AUTO["Automatic Installation\nvia btlejack -i"]
    MANUAL["Manual Installation Required"]
    END["End Process"]
    
    START --> OS
    OS -->|"POSIX"| POSIX
    OS -->|"Non-POSIX"| WIN
    POSIX --> AUTO
    WIN --> MANUAL
    AUTO --> END
    MANUAL --> END
```

Sources: [btlejack/__init__.py:223-265]()

## When to Update Firmware

Firmware updates may be necessary when:

1. You encounter the "Sniffer Upgrade Required" error message
2. New BTLEjack versions are released with enhanced firmware capabilities
3. Bug fixes are implemented in the firmware

When the system detects an outdated firmware version during connection recovery or connection sniffing operations, it will display a message recommending firmware upgrade:

```
[i] Quitting, please upgrade your sniffer firmware (-i option if you are using a Micro:Bit)
```

Sources: [btlejack/__init__.py:345-346](), [btlejack/__init__.py:366-367]()

## Troubleshooting

### Common Issues

1. **No devices detected**: Ensure your Micro:Bit is properly connected and mounted as a mass storage device.
2. **Cannot access DETAILS.TXT**: Verify the device is properly mounted and has the expected file structure.
3. **Unsupported firmware version**: Contact the project maintainers if your Micro:Bit version is not in the supported list.
4. **Windows installation**: The automatic installer does not support Windows. You'll need to manually copy the appropriate firmware file.

### Verifying Successful Installation

After installation, the Micro:Bit should be recognized by BTLEjack when running commands. To verify:

1. Disconnect and reconnect your Micro:Bit
2. Run a simple BTLEjack command such as `btlejack --scan-connections`
3. If the command executes without device errors, your firmware is correctly installed

If you encounter a "Please connect a compatible Micro:Bit" error, the firmware installation may have failed.

Sources: [btlejack/__init__.py:299-301](), [btlejack/__init__.py:348-350](), [btlejack/__init__.py:368-370]()

## Related Components

The firmware installation process connects to multiple components in the BTLEjack architecture:

```mermaid
flowchart TD
    FW["Firmware Installation\n(-i option)"]
    CLI["Command Line Interface"]
    SNIFF["Sniffer Interfaces"]
    LINK["Serial Link"]
    HW["Micro:Bit Hardware"]
    
    CLI -->|"initiates"| FW
    FW -->|"enables"| HW
    HW -->|"connects to"| LINK
    LINK -->|"interfaces with"| SNIFF
    SNIFF -->|"used by"| CLI
    
    subgraph "Error Handling"
        ERR1["SnifferUpgradeRequired"]
        ERR2["DeviceError"]
    end
    
    SNIFF -->|"may throw"| ERR1
    LINK -->|"may throw"| ERR2
    ERR1 -->|"triggers"| FW
```

Sources: [btlejack/__init__.py:24-27](), [btlejack/__init__.py:345-346](), [btlejack/__init__.py:366-367]()

## Conclusion

The firmware installation process is a critical step in setting up BTLEjack. It enables the Micro:Bit device to function as a BLE sniffer, allowing for the core features of BTLEjack such as connection sniffing, jamming, and hijacking. The built-in installation mechanism simplifies this process for users on POSIX systems by automatically detecting device versions and installing the appropriate firmware.

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.rst](README.rst)
- [btlejack/version.py](btlejack/version.py)

</details>



This page provides solutions to common issues encountered when using BTLEjack. For information about installation and setup, see [Installation and Setup](#2). For specific functionality problems related to sniffing, jamming, or hijacking, see [Core Functionality](#3).

## Common Installation Issues

### Python-related Issues

| Issue | Solution |
|-------|----------|
| Permission errors during installation | Use `sudo` with pip: `sudo pip3 install btlejack` |
| Dependency conflicts | Create a virtual environment or use `pip3 install --user btlejack` |
| Python version incompatibility | Ensure you're using Python 3.x; BTLEjack does not support Python 2.x |

### Firmware Installation Issues

| Issue | Solution |
|-------|----------|
| Micro:Bit device not detected | Ensure the mount point contains "MICROBIT" in its name |
| Firmware installation fails | Check if the Micro:Bit is write-protected or try a different USB cable |
| Multiple devices not updating | Install firmware one device at a time with `btlejack -i` |

Sources: [README.rst:19-39]()

## Hardware Detection Issues

### Micro:Bit Not Being Detected

If your Micro:Bit devices are not being detected by BTLEjack:

1. Check serial connections with `ls /dev/tty*` (Linux/Mac) or Device Manager (Windows)
2. Ensure you have the correct permissions to access serial ports
3. Try unplugging and reconnecting the device
4. On some systems, adding your user to the `dialout` group may be necessary: `sudo usermod -a -G dialout $USER`

### Manual Device Specification

If automatic detection fails, specify devices manually using the `-d` option:

```
btlejack -d /dev/ttyACM0 -d /dev/ttyACM1 -s
```

### Raspberry Pi Specific Issues

If using BTLEjack on a Raspberry Pi that has virtual ethernet over USB enabled (RNDIS), you need to disable this feature as it interferes with the sniffers' USB connections:

1. Remove `dtoverlay=dwc2` from `/boot/config.txt`
2. Remove `modules-load=dwc2,g_ether` from `/boot/cmdline.txt`
3. Reboot: `sudo reboot`

Sources: [README.rst:316-318]()

## Connection Workflow Issues

```mermaid
flowchart TD
    Start["Start BTLEjack"] --> Problem{Problem Type}
    
    Problem -->|"No Connection Found"| ScanIssue["Connection Scanning Issues"]
    Problem -->|"Parameter Recovery Fails"| RecoveryIssue["Parameter Recovery Issues"]
    Problem -->|"Hijacking Fails"| HijackIssue["Hijacking Issues"]
    Problem -->|"Device Communication Fails"| CommIssue["Communication Issues"]
    
    ScanIssue --> CheckHW["Check Hardware Setup"]
    CheckHW --> NumDevices{"Enough devices?"}
    NumDevices -->|"No"| AddDevices["Add more Micro:Bits\n(3 recommended)"]
    NumDevices -->|"Yes"| SignalCheck["Check signal strength\n(should be > -70 dBm)"]
    
    RecoveryIssue --> TimeoutIssue["Adjust timeout with -n option"]
    RecoveryIssue --> CacheIssue["Flush connection cache with -z"]
    
    HijackIssue --> TimingIssue["May be timing-sensitive\n(especially with BLE 5)"]
    HijackIssue --> ManualParams["Try providing known parameters\n(-m for channel map, -p for hop interval)"]
    
    CommIssue --> VersionCheck["Check firmware/client version compatibility"]
    CommIssue --> ReInstall["Reinstall firmware with btlejack -i"]
```

Sources: [README.rst:13-15](), [README.rst:287-299](), [README.rst:371-388]()

## Sniffing Issues

### Connection Not Found

If BTLEjack cannot find any connections:

1. **Hardware setup**: Ensure you have enough Micro:Bits connected (three is recommended)
2. **Signal strength**: Make sure the BLE devices are within range (signal strength should be better than -70 dBm)
3. **Physical obstacles**: Remove physical barriers between your sniffing setup and target devices

### Parameter Recovery Failures

If BTLEjack finds a connection but fails to recover parameters:

1. **Timeout adjustment**: Use the `-n` option to control channel map recovery timeout
2. **Connection cache issues**: Try flushing the connection cache with `btlejack -z`
3. **Manual parameters**: If you know some parameters (like channel map), provide them with `-m` option

Sources: [README.rst:70-112](), [CHANGELOG.md:8-10]()

## Component Interaction Issues

```mermaid
sequenceDiagram
    participant "User" as U
    participant "BTLEjack CLI" as CLI
    participant "Interface" as I
    participant "Micro:Bit" as MB
    participant "Target BLE Device" as TD
    
    Note over U,TD: Common Failure Points
    
    U->>CLI: btlejack command
    
    CLI->>I: Initialize interface
    Note right of I: Failure Point 1: Interface initialization error
    
    I->>MB: Connect to hardware
    Note right of MB: Failure Point 2: Hardware connection error
    
    MB->>TD: Scan/Sniff BLE traffic
    Note right of TD: Failure Point 3: Radio communication error
    
    TD-->>MB: BLE packets
    Note right of MB: Failure Point 4: Packet capture error
    
    MB-->>I: Decode and forward
    Note right of I: Failure Point 5: Packet processing error
    
    I-->>CLI: Display/Process results
    Note right of CLI: Failure Point 6: Output formatting error
    
    CLI-->>U: Results
```

Sources: [README.rst:19-39]()

## Version Compatibility Issues

If you encounter unexpected behavior or errors, version incompatibility between the client software and firmware might be the cause.

### Check Current Versions

```
$ btlejack -i
```

This command not only installs firmware but also reports the current version information.

### Client-Firmware Compatibility

BTLEjack requires that both client and firmware versions match. If there's a mismatch, you'll see a warning during execution.

The current version is stored in [btlejack/version.py:16-17]():
```
VERSION = '2.1'
RELEASE = '2'
```

### Updating BTLEjack

To update BTLEjack and its firmware:

1. Update the Python package: `sudo pip3 install -U btlejack`
2. Reinstall firmware on all devices: `btlejack -i`

Sources: [btlejack/version.py:1-17]()

## Connection Cache Issues

BTLEjack stores connection parameters in a cache to improve performance, but this can sometimes cause problems.

### When to Flush the Cache

Flush the connection cache if:
- You're trying to connect to a previously seen access address but with different parameters
- You're experiencing unexpected behavior when following a connection
- You want to start with a clean state for troubleshooting

### How to Flush the Cache

```
$ btlejack -z
```

Sources: [README.rst:287-299]()

## BLE 5 Specific Issues

### PHY Limitations

BTLEjack only supports the 1Mbps Uncoded PHY for BLE 5 connections. If you're trying to sniff connections using other PHYs (2M or Coded), it will not work.

### Channel Selection Algorithm 2 (CSA #2) Limitations

The current implementation does not support channel map updates for CSA #2.

### Sniffing BLE 5 Connections

If you're having trouble sniffing a BLE 5 connection:

1. Make sure to use the `-5` flag to indicate it's a BLE 5 connection
2. Try both CSA #1 and CSA #2 approaches (there's no automatic detection for existing connections)
3. Be patient during PRNG counter recovery

### Hijacking BLE 5 Connections

Hijacking BLE 5 connections may fail due to timing constraints, especially with devices that use zero latency. This is a known limitation.

Sources: [README.rst:320-388]()

## PCAP Export and Wireshark Issues

### Live Packet Analysis

If you're having issues with real-time Wireshark analysis:

1. Create a FIFO pipe: `mkfifo /tmp/blepipe`
2. Start BTLEjack with the FIFO: `btlejack -c any -w /tmp/blepipe`
3. Open Wireshark and select the FIFO as the capture source

### PCAP Format Compatibility

If your PCAP files can't be opened or analyzed properly:

1. Try different DLT formats with the `-x` option:
   - `ll_phdr` (recommended for encrypted connections)
   - `nordic` (compatible with Nordic's sniffer)
   - `pcap` (default)

### Crackle Integration for Encrypted Connections

For issues with encrypted connection analysis:
1. Export using the `ll_phdr` format: `btlejack -f 0xac56bc12 -x ll_phdr -o capture.pcap`
2. Try different cracking strategies with crackle: `crackle -i capture.pcap -s 1`

Sources: [README.rst:260-285](), [README.rst:300-315]()

## Debugging Process for BTLEjack

```mermaid
graph TD
    Start["Start Debugging"] --> FirmwareCheck["Check Firmware/Client Version"]
    FirmwareCheck --> HWCheck["Verify Hardware Setup"]
    HWCheck --> ConnectionTest["Test Basic Connection"]
    ConnectionTest --> Problem{Problem Type}
    
    Problem -->|"Sniffing Issues"| SniffDebug["Debug Sniffing"]
    Problem -->|"Jamming Issues"| JamDebug["Debug Jamming"]
    Problem -->|"Hijacking Issues"| HijackDebug["Debug Hijacking"]
    
    SniffDebug --> CheckDevices["Ensure Multiple Devices (3 recommended)"]
    SniffDebug --> CheckSignal["Check Signal Strength"]
    SniffDebug --> FlushCache["Flush Connection Cache"]
    
    JamDebug --> VerifySync["Verify Connection Synchronization"]
    JamDebug --> CheckParams["Check Connection Parameters"]
    
    HijackDebug --> TimingCheck["Check for Timing Constraints"]
    HijackDebug --> BLE5Check["Check if BLE 5 (limitations apply)"]
    
    CheckDevices & CheckSignal & FlushCache & VerifySync & CheckParams & TimingCheck & BLE5Check --> Advanced{Advanced Issue?}
    
    Advanced -->|"Yes"| DiagMode["Enable Diagnostic Output"]
    Advanced -->|"No"| SolutionFound["Apply Solution"]
    
    DiagMode --> FileIssue["File GitHub Issue with Diagnostics"]
```

Sources: [README.rst:13-15](), [README.rst:287-299](), [README.rst:371-388]()

---

# Page: BLE 5 Support

# BLE 5 Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [btlejack/__init__.py](btlejack/__init__.py)
- [btlejack/supervisors.py](btlejack/supervisors.py)

</details>



## Overview

BTLEjack 2.0 and later versions include support for Bluetooth Low Energy (BLE) 5.x. This support focuses specifically on the Channel Selection Algorithm #2 (CSA #2) introduced in BLE 5. Due to hardware limitations, BTLEjack's BLE 5 support has specific constraints you should be aware of when performing security analysis on BLE 5 devices.

This page covers BTLEjack's BLE 5 capabilities, limitations, and usage instructions. For information about core sniffing functionality, see [Core Functionality](#3).

## BLE 5 Support Capabilities & Limitations

BTLEjack's BLE 5 support is currently limited to:

- **Supported**: 1Mbps Uncoded PHY (legacy PHY rate)
- **Supported**: Channel Selection Algorithm #2 (CSA #2)
- **Not Supported**: 2Mbps PHY
- **Not Supported**: Coded PHY (long range)
- **Not Supported**: Channel map updates during active connections

These limitations exist because BTLEjack relies on nRF51822-based hardware (like BBC Micro:Bit), which doesn't support the newer PHYs introduced in BLE 5.

```mermaid
flowchart LR
    subgraph "BTLEjack BLE 5 Support"
        direction TB
        Supported["Supported Features"]
        NotSupported["Unsupported Features"]
        
        Supported --> CSA2["Channel Selection Algorithm #2"]
        Supported --> Legacy["1Mbps Uncoded PHY"]
        Supported --> Sniff["Sniffing BLE 5 Connections"]
        Supported --> Jam["Jamming BLE 5 Connections"]
        
        NotSupported --> PHY2M["2Mbps PHY"]
        NotSupported --> CodedPHY["Coded PHY (Long Range)"]
        NotSupported --> CHMUpdates["Channel Map Updates"]
        NotSupported --> Hijack["Hijacking BLE 5 Connections*"]

        style Hijack stroke-dasharray: 5 5
    end
```

*Hijacking BLE 5 connections is technically implemented but may not work reliably with many devices due to timing constraints.

Sources: [README.rst:320-328]()

## BLE 5 Connection Parameter Recovery

When targeting BLE 5 connections, BTLEjack must recover additional connection parameters compared to BLE 4. In particular, the CSA #2 algorithm requires the recovery of a PRNG (Pseudo-Random Number Generator) counter state.

```mermaid
flowchart TD
    Start["Start Connection Recovery"] --> AccessAddress["Access Address"]
    AccessAddress --> CRCInit["Recover CRCInit"]
    CRCInit --> CHM["Recover Channel Map"]
    CHM --> HopInterval["Recover Hop Interval"]
    
    subgraph "BLE 4.x Flow"
        HopInterval --> HopIncrement["Recover Hop Increment"]
        HopIncrement --> DoneV4["Connected - Following BLE 4.x Connection"]
    end
    
    subgraph "BLE 5.x Flow"
        HopInterval --> PRNGCounter["Recover CSA #2 PRNG Counter"]
        PRNGCounter --> DoneV5["Connected - Following BLE 5.x Connection"]
    end
    
    CHM -- "If BLE 5 && Hop Interval known" --> PRNGCounter
    CHM -- "If BLE 4" --> HopInterval
```

Sources: [supervisors.py:152-198](), [supervisors.py:290-296]()

## Channel Selection Algorithm Differences

BLE 5 introduced Channel Selection Algorithm #2 (CSA #2), which differs significantly from the CSA #1 used in BLE 4. CSA #2 provides better coexistence with other wireless technologies by creating more randomized channel hopping patterns.

```mermaid
flowchart LR
    subgraph "CSA #1 (BLE 4.x)"
        direction TB
        CSA1Input["Inputs"] --> |"Uses"| CSA1Params["Channel Map\nHop Interval\nHop Increment"]
        CSA1Params --> CSA1Calc["Simple Mathematical Formula"]
        CSA1Calc --> CSA1Out["Next Channel"]
    end
    
    subgraph "CSA #2 (BLE 5.x)"
        direction TB
        CSA2Input["Inputs"] --> |"Uses"| CSA2Params["Channel Map\nEvent Counter\nAccess Address"]
        CSA2Params --> CSA2Calc["PRNG-based Algorithm"]
        CSA2Calc --> CSA2Out["Next Channel"]
    end
```

Sources: [README.rst:320-328](), [supervisors.py:292-296]()

## Using BTLEjack with BLE 5 Devices

### Sniffing New BLE 5 Connections

For new connections, BTLEjack automatically detects the channel selection algorithm used. You don't need to specify BLE 5 mode explicitly:

```bash
btlejack -c any
```

BTLEjack will detect whether the connection uses CSA #1 (BLE 4.x) or CSA #2 (BLE 5.x) and follow it accordingly.

Sources: [README.rst:329-333]()

### Sniffing Existing BLE 5 Connections

To sniff an existing BLE 5 connection, you must use the `-5` flag to indicate you're targeting a BLE 5 connection:

```bash
btlejack -f 0x11223344 -5
```

The recovery process will follow this order:
1. CRCInit recovery
2. Channel map recovery
3. Hop interval recovery 
4. CSA2 PRNG counter recovery

Example output:
```
[i] Synchronizing with connection 0x11223344 ...
✓ CRCInit: 0x40d64f
✓ Channel Map = 0x1fffffffff
✓ Hop interval = 160
✓ CSA2 PRNG counter = 5137
[i] Synchronized, packet capture in progress ...
```

Sources: [README.rst:334-368](), [supervisors.py:196-198](), [supervisors.py:292-296]()

### Optimizing BLE 5 Connection Recovery

If you already know some connection parameters, you can provide them to speed up the recovery process:

```bash
btlejack -f 0x11223344 -5 -m 0x1fffffffff -p 160
```

Where:
- `-f 0x11223344` specifies the access address
- `-5` enables BLE 5 mode
- `-m 0x1fffffffff` provides the channel map
- `-p 160` provides the hop interval

When you provide both channel map and hop interval, BTLEjack will skip directly to CSA2 PRNG counter recovery.

Sources: [README.rst:376-379](), [supervisors.py:196-198]()

### Jamming BLE 5 Connections

To jam a BLE 5 connection, use the `-j` flag along with the `-5` flag:

```bash
btlejack -f 0x11223344 -5 -j
```

For faster jamming, provide known connection parameters:

```bash
btlejack -f 0x11223344 -5 -m 0x1fffffffff -p 160 -j
```

Both channel map (`-m`) and hop interval (`-p`) must be provided together for this optimization to work.

Sources: [README.rst:370-379]()

### Hijacking BLE 5 Connections

Hijacking BLE 5 connections is implemented but may not work reliably due to timing constraints. Many BLE 5 devices use a connection latency of 0, which makes this attack challenging:

```bash
btlejack -f 0x11223344 -5 -t
```

You can attempt to optimize with known parameters:

```bash
btlejack -f 0x11223344 -5 -m 0x1fffffffff -p 160 -t
```

Note that hijacking success will vary depending on the target BLE 5 device's timing characteristics.

Sources: [README.rst:381-388]()

## BLE 5 Implementation Details

The BLE 5 support in BTLEjack is implemented across several key components:

```mermaid
classDiagram
    class ConnectionRecovery {
        +v5: bool
        +STATE_RECOVER_PRNG: int
        +recover_prng()
        +on_prng_state()
    }
    
    class CommandLineInterface {
        +--ble5 flag
    }
    
    class MultiSnifferInterface {
        +recover_prng()
    }
    
    class Csa2PrngNotification {
        +prng_state: int
    }
    
    CommandLineInterface --> ConnectionRecovery: creates with v5=True
    ConnectionRecovery --> MultiSnifferInterface: triggers CSA2 recovery
    MultiSnifferInterface --> Csa2PrngNotification: reports PRNG state
    Csa2PrngNotification --> ConnectionRecovery: processes
```

The core handling of BLE 5 specific logic is in the `ConnectionRecovery` class, which has additional states and methods to deal with CSA #2 PRNG recovery. The command-line interface passes the `v5` flag (set by `-5` option) to the supervisor, which alters the recovery flow.

Sources: [__init__.py:62-69](), [__init__.py:332-343](), [supervisors.py:152-198](), [supervisors.py:292-296](), [supervisors.py:370-374]()

## Technical Implementation Details

The BLE 5 support is implemented with special handling in the connection parameter recovery state machine. When the `-5` flag is passed:

1. The `v5` flag is set to `True` in the `ConnectionRecovery` constructor
2. After CRCInit recovery, if channel map and hop interval are provided, it jumps to PRNG recovery 
3. Otherwise, it goes through the normal channel map and hop interval recovery
4. Instead of recovering hop increment (as in BLE 4), it recovers the CSA2 PRNG counter
5. The firmware on the sniffing devices handles the actual CSA #2 algorithm implementation

The key difference in state flow:

| Parameter Recovery Step | BLE 4.x | BLE 5.x |
|-------------------------|---------|---------|
| Access Address | Required | Required |
| CRCInit | Required | Required |
| Channel Map | Required | Required |
| Hop Interval | Required | Required |
| Hop Increment | Required | Not used |
| CSA2 PRNG Counter | Not used | Required |

Sources: [supervisors.py:152-198](), [supervisors.py:292-296](), [supervisors.py:351-356]()

## Practical Considerations

- BLE 5 connections may use different PHYs during a single connection (PHY switching). BTLEjack can only track connections that use the 1Mbps Uncoded PHY.
- When a BLE 5 connection switches to 2Mbps or Coded PHY, BTLEjack will lose the connection.
- Since BTLEjack doesn't support channel map updates for CSA #2, if a BLE 5 connection updates its channel map, BTLEjack will lose synchronization.
- Hijacking attempts on BLE 5 connections may fail more often than with BLE 4.x connections due to stricter timing requirements in many BLE 5 devices.

Sources: [README.rst:320-388]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btlejack/interface.py](btlejack/interface.py)
- [btlejack/jobs.py](btlejack/jobs.py)
- [btlejack/link.py](btlejack/link.py)
- [btlejack/supervisors.py](btlejack/supervisors.py)
- [btlejack/ui.py](btlejack/ui.py)

</details>



This page provides a comprehensive reference for BTLEjack's programming interface. It documents the core classes, methods, and their parameters for developers who want to use BTLEjack programmatically or extend its functionality. For information about command-line usage, see [Core Functionality](#3).

## API Architecture

BTLEjack's API is organized in a layered architecture to separate concerns between interface management, connection supervision, and user interactions.

```mermaid
flowchart TD
    subgraph "User Layer"
        CLI["CLI Classes (ui.py)"]
        PromptThread["PromptThread"]
    end
    
    subgraph "Supervision Layer"
        Supervisors["Supervisor (Base Class)"]
        AccessSniffer["AccessAddressSniffer"]
        ConnRecovery["ConnectionRecovery"]
        ConnSniffer["ConnectionSniffer"]
    end
    
    subgraph "Interface Layer"
        AbstractInterface["AbstractInterface"]
        SingleInterface["SingleSnifferInterface"]
        MultiInterface["MultiSnifferInterface"]
    end
    
    subgraph "Link Layer"
        Link["Link"]
    end
    
    subgraph "Hardware"
        MicroBit["BBC Micro:Bit"]
    end
    
    CLI --> Supervisors
    PromptThread --> Supervisors
    
    Supervisors --> AbstractInterface
    AbstractInterface --> Link
    Link --> MicroBit
    
    SingleInterface -.-> AbstractInterface
    MultiInterface -.-> AbstractInterface
    AccessSniffer -.-> Supervisors
    ConnRecovery -.-> Supervisors
    ConnSniffer -.-> Supervisors
```

Sources: [btlejack/supervisors.py:1-42](), [btlejack/jobs.py:1-19](), [btlejack/interface.py:1-10](), [btlejack/link.py:1-14]()

## Supervisor Classes

Supervisors are the central components of BTLEjack that coordinate BLE operations. They implement state machines to manage sniffing, jamming, and hijacking operations.

### Base Supervisor Class

The `Supervisor` class is the base class for all supervisors in BTLEjack. It handles packet processing and dispatching.

```mermaid
classDiagram
    class Supervisor {
        +process_packets()
        +on_packet_received(packet)
        +send_packet(packet)
        +on_ll_packet(packet)
        +on_verbose(packet)
        +on_debug(packet)
    }
    
    class AccessAddressSniffer {
        +__init__(devices, baudrate)
        +on_access_address(address, rssi, nb_packets)
    }
    
    class ConnectionRecovery {
        +__init__(access_address, channel_map, hop_interval, crc, devices, ...)
        +jam()
        +hijack()
        +on_crc(crc)
        +on_chm(chm)
        +on_hopinterval(interval)
        +on_hopincrement(increment)
        +on_prng_state(state)
        +on_hijacking_success()
        +on_hijacking_failed()
        +on_connection_lost()
    }
    
    class ConnectionSniffer {
        +__init__(bd_address, devices)
        +sniff()
        +jam()
        +hijack()
        +on_connection(inita, adva, crc_init, interval, increment, channel_map)
        +on_hijacking_success()
        +on_hijacking_failed()
        +on_connection_lost()
    }
    
    Supervisor <|-- AccessAddressSniffer
    Supervisor <|-- ConnectionRecovery
    Supervisor <|-- ConnectionSniffer
```

Sources: [btlejack/supervisors.py:25-68](), [btlejack/supervisors.py:71-131](), [btlejack/supervisors.py:134-404](), [btlejack/supervisors.py:407-559]()

#### Supervisor Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `process_packets()` | Processes packets from the interface | None |
| `on_packet_received(packet)` | Handles received packets | `packet`: The packet to process |
| `send_packet(packet)` | Sends a packet to the interface | `packet`: The packet to send |
| `on_ll_packet(packet)` | Called when a BLE Link Layer packet is captured | `packet`: The captured packet |
| `on_verbose(packet)` | Handles verbose messages from the sniffer | `packet`: The verbose packet |
| `on_debug(packet)` | Handles debug messages from the sniffer | `packet`: The debug packet |

Sources: [btlejack/supervisors.py:33-68]()

### AccessAddressSniffer

`AccessAddressSniffer` is used to detect BLE access addresses, signal levels, and packet counts.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(devices=None, baudrate=115200)` | Initializes the sniffer | `devices`: Optional list of device paths<br>`baudrate`: Serial baudrate |
| `on_access_address(address, rssi, nb_packets)` | Called when an access address is detected | `address`: The access address detected<br>`rssi`: Signal strength<br>`nb_packets`: Number of packets received |

Sources: [btlejack/supervisors.py:71-131]()

### ConnectionRecovery

`ConnectionRecovery` is used to recover parameters from existing connections and potentially hijack them.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(access_address, channel_map=None, hop_interval=None, crc=None, devices=None, baudrate=115200, timeout=0, v5=False)` | Initializes connection recovery | `access_address`: Target access address<br>`channel_map`: Optional known channel map<br>`hop_interval`: Optional known hop interval<br>`crc`: Optional known CRC<br>`devices`: Optional list of device paths<br>`baudrate`: Serial baudrate<br>`timeout`: Operation timeout<br>`v5`: Use BLE 5 protocol |
| `jam()` | Enables jamming on the connection | None |
| `hijack()` | Attempts to hijack the connection | None |
| `on_crc(crc)` | Called when CRC is recovered | `crc`: The recovered CRC |
| `on_chm(chm)` | Called when channel map is recovered | `chm`: The recovered channel map |
| `on_hopinterval(interval)` | Called when hop interval is recovered | `interval`: The recovered hop interval |
| `on_hopincrement(increment)` | Called when hop increment is recovered | `increment`: The recovered hop increment |
| `on_prng_state(state)` | Called when CSA2 PRNG state is recovered | `state`: The recovered PRNG state |
| `on_hijacking_success()` | Called when hijacking succeeds | None |
| `on_hijacking_failed()` | Called when hijacking fails | None |
| `on_connection_lost()` | Called when connection is lost | None |

Sources: [btlejack/supervisors.py:134-404]()

### ConnectionSniffer

`ConnectionSniffer` is used to detect and follow new BLE connections.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(bd_address='ff:ff:ff:ff:ff:ff', devices=None)` | Initializes connection sniffing | `bd_address`: Target Bluetooth address<br>`devices`: Optional list of device paths |
| `sniff()` | Start sniffing for new connections | None |
| `jam()` | Enables jamming on the connection | None |
| `hijack()` | Attempts to hijack the connection | None |
| `on_connection(inita, adva, crc_init, interval, increment, channel_map, timeout)` | Called when a connection is detected | `inita`: Initiator address<br>`adva`: Advertiser address<br>`crc_init`: CRC value<br>`interval`: Hop interval<br>`increment`: Hop increment<br>`channel_map`: Channel map<br>`timeout`: Connection timeout |
| `on_hijacking_success()` | Called when hijacking succeeds | None |
| `on_hijacking_failed()` | Called when hijacking fails | None |
| `on_connection_lost()` | Called when connection is lost | None |

Sources: [btlejack/supervisors.py:407-559]()

## Interface Classes

Interface classes manage communication with Micro:Bit devices, handling single devices or multiple devices in parallel.

```mermaid
classDiagram
    class AbstractInterface {
        +MODE_IDLE
        +MODE_SCANNING
        +MODE_RECOVER
        +MODE_SNIFFING
        +is_idling()
        +reset()
        +get_version()
        +scan_access_addresses()
        +recover_crcinit()
        +recover_chm()
        +recover_hop()
        +recover_prng()
        +sniff_connection()
        +read_packet()
    }
    
    class SingleSnifferInterface {
        +__init__(device, baudrate, v5)
        +get_version()
        +send_packet(packet)
        +set_timeout(timeout)
        +recover_crcinit(access_address)
        +recover_chm(access_address, crcinit, start, stop, timeout)
        +recover_hop(access_address, crcinit, chm)
        +recover_prng(access_address, crcinit, chm, hop_interval)
        +sniff_connection(bd_address, channel)
        +read_packet()
    }
    
    class MultiSnifferInterface {
        +__init__(max_number_sniffers, baudrate, devices, v5)
        +get_version()
        +connect_device(index, baudrate)
        +close()
        +connect(number, baudrate)
        +get(index)
        +get_nb_interfaces()
        +get_free_interface()
        +reset()
        +enable_jamming(enabled)
        +enable_hijacking(enabled)
        +read_packet()
        +send_packet(packet)
    }
    
    AbstractInterface <|-- SingleSnifferInterface
    AbstractInterface <|-- MultiSnifferInterface
```

Sources: [btlejack/interface.py:1-130](), [btlejack/jobs.py:13-135](), [btlejack/jobs.py:137-365]()

### AbstractInterface

`AbstractInterface` is the base class for all interfaces and defines the common API.

| Method | Description | Parameters |
|--------|-------------|------------|
| `is_idling()` | Checks if interface is idle | None |
| `is_scanning()` | Checks if interface is scanning | None |
| `is_recovering()` | Checks if interface is recovering | None |
| `is_sniffing()` | Checks if interface is sniffing | None |
| `reset()` | Resets the interface | None |
| `get_version()` | Gets firmware version | None |
| `enable_jamming(enabled)` | Enables/disables jamming | `enabled`: Boolean flag |
| `enable_hijacking(enabled)` | Enables/disables hijacking | `enabled`: Boolean flag |
| `scan_access_addresses()` | Starts scanning for access addresses | None |
| `recover_crcinit()` | Starts CRC recovery | None |
| `recover_chm()` | Starts channel map recovery | None |
| `recover_hop()` | Starts hop parameters recovery | None |
| `recover_prng()` | Starts PRNG state recovery | None |
| `sniff_connection()` | Starts connection sniffing | None |
| `read_packet()` | Reads a packet from the interface | None |

Sources: [btlejack/interface.py:7-130]()

### SingleSnifferInterface

`SingleSnifferInterface` manages a single Micro:Bit device.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(device=None, baudrate=115200, v5=False)` | Initializes the interface | `device`: Serial device path<br>`baudrate`: Serial baudrate<br>`v5`: Use BLE 5 protocol |
| `get_version()` | Gets firmware version | None |
| `send_packet(packet)` | Sends a packet | `packet`: The packet to send |
| `set_timeout(timeout)` | Sets read timeout | `timeout`: Timeout in seconds |
| `scan_access_addresses()` | Starts scanning for access addresses | None |
| `recover_crcinit(access_address)` | Starts CRC recovery | `access_address`: Target access address |
| `recover_chm(access_address, crcinit, start, stop, timeout)` | Starts channel map recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`start`, `stop`: Channel range<br>`timeout`: Operation timeout |
| `recover_hop(access_address, crcinit, chm)` | Starts hop parameters recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`chm`: Channel map |
| `recover_prng(access_address, crcinit, chm, hop_interval)` | Starts PRNG state recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`chm`: Channel map<br>`hop_interval`: Hop interval |
| `sniff_connection(bd_address, channel)` | Starts connection sniffing | `bd_address`: Target Bluetooth address<br>`channel`: BLE channel to sniff |
| `read_packet()` | Reads a packet from the interface | None |

Sources: [btlejack/jobs.py:13-135]()

### MultiSnifferInterface

`MultiSnifferInterface` manages multiple Micro:Bit devices for parallel operations.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(max_number_sniffers=1, baudrate=115200, devices=None, v5=False)` | Initializes the interface | `max_number_sniffers`: Maximum number of sniffers<br>`baudrate`: Serial baudrate<br>`devices`: Optional list of device paths<br>`v5`: Use BLE 5 protocol |
| `get_version()` | Gets firmware versions | None |
| `connect_device(index, baudrate)` | Connects to a device | `index`: Device index<br>`baudrate`: Serial baudrate |
| `close()` | Closes all connections | None |
| `connect(number, baudrate)` | Connects to multiple devices | `number`: Number of devices<br>`baudrate`: Serial baudrate |
| `get(index)` | Gets a specific interface | `index`: Device index |
| `get_nb_interfaces()` | Gets number of interfaces | None |
| `get_free_interface()` | Gets first free interface | None |
| `reset()` | Resets all interfaces | None |
| `enable_jamming(enabled)` | Enables/disables jamming | `enabled`: Boolean flag |
| `enable_hijacking(enabled)` | Enables/disables hijacking | `enabled`: Boolean flag |
| `sniff_connection(bd_address)` | Starts connection sniffing | `bd_address`: Target Bluetooth address |
| `scan_access_addresses()` | Starts scanning for access addresses | None |
| `recover_crcinit(access_address)` | Starts CRC recovery | `access_address`: Target access address |
| `recover_chm(access_address, crcinit, timeout=0, v5=False)` | Starts channel map recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`timeout`: Operation timeout<br>`v5`: Use BLE 5 protocol |
| `recover_hop(access_address, crcinit, chm)` | Starts hop parameters recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`chm`: Channel map |
| `recover_prng(access_address, crcinit, chm, hop_interval)` | Starts PRNG state recovery | `access_address`: Target access address<br>`crcinit`: CRC value<br>`chm`: Channel map<br>`hop_interval`: Hop interval |
| `read_packet()` | Reads packets from interfaces | None |
| `send_packet(packet)` | Sends a packet on active link | `packet`: The packet to send |

Sources: [btlejack/jobs.py:137-365]()

## Link Layer

The `Link` class handles low-level serial communication with Micro:Bit devices.

```mermaid
classDiagram
    class Link {
        +__init__(interface, baudrate)
        +set_timeout(timeout)
        +close()
        +is_open()
        +readable()
        +write(packet)
        +async_read()
        +read()
        +wait_packet(clazz)
        +reset()
        +get_version()
        +enable_jamming(enabled)
        +enable_hijacking(enabled)
        +scan_access_addresses()
        +recover_connection(access_address, channel_map, hop_interval)
        +sniff_connection(bd_address, channel)
    }
```

Sources: [btlejack/link.py:31-213]()

### Link Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(interface=None, baudrate=115200)` | Initializes the link | `interface`: Serial device path<br>`baudrate`: Serial baudrate |
| `set_timeout(timeout)` | Sets read timeout | `timeout`: Timeout in seconds |
| `close()` | Closes the serial connection | None |
| `is_open()` | Checks if connection is open | None |
| `readable()` | Checks if data is available | None |
| `write(packet)` | Writes a packet | `packet`: The packet to write |
| `async_read()` | Reads a packet (non-blocking) | None |
| `read()` | Reads a packet (blocking) | None |
| `wait_packet(clazz)` | Waits for a specific packet type | `clazz`: Packet class to wait for |
| `reset()` | Resets the sniffer | None |
| `get_version()` | Gets firmware version | None |
| `enable_jamming(enabled)` | Enables/disables jamming | `enabled`: Boolean flag |
| `enable_hijacking(enabled)` | Enables/disables hijacking | `enabled`: Boolean flag |
| `scan_access_addresses()` | Starts scanning for access addresses | None |
| `recover_connection(access_address, channel_map, hop_interval)` | Recovers connection parameters | `access_address`: Target access address<br>`channel_map`: Optional channel map<br>`hop_interval`: Optional hop interval |
| `sniff_connection(bd_address, channel)` | Starts connection sniffing | `bd_address`: Target Bluetooth address<br>`channel`: BLE channel to sniff |

Sources: [btlejack/link.py:36-213]()

## UI Components

BTLEjack provides CLI wrappers for supervisors and an interactive prompt for hijacked connections.

```mermaid
classDiagram
    class PromptThread {
        +__init__(supervisor)
        +prompt()
        +dispatch_command(command)
        +do_disconnect(parameters)
        +do_ll(parameters)
        +do_write_cmd(parameters)
        +do_write(parameters)
        +do_read(parameters)
        +do_mtu(parameters)
        +do_discover(parameters)
        +on_ll_packet(packet)
        +cancel()
        +run()
    }
    
    class CLIAccessAddressSniffer {
        +__init__(devices, output, verbose)
        +on_ll_packet(packet)
        +on_verbose(packet)
        +on_debug(packet)
    }
    
    class CLIConnectionSniffer {
        +__init__(bd_address, devices, output, verbose, timeout)
        +on_connection(inita, adva, crc_init, interval, increment, channel_map, timeout)
        +on_ll_packet(packet)
        +on_verbose(packet)
        +on_connection_lost()
    }
    
    class CLIConnectionRecovery {
        +__init__(access_address, channel_map, crc, hop_interval, devices, baudrate, hijack, jamming, output, debug, verbose, timeout, v5)
        +on_crc(crc)
        +on_chm(chm)
        +on_hopinterval(interval)
        +on_hopincrement(increment)
        +on_prng_state(state)
        +on_ll_packet(packet)
        +on_hijacking_success()
        +on_hijacking_failed()
        +hijack_done()
        +on_connection_lost()
    }
```

Sources: [btlejack/ui.py:25-330](), [btlejack/ui.py:331-365](), [btlejack/ui.py:366-446](), [btlejack/ui.py:449-678]()

### PromptThread

`PromptThread` provides an interactive prompt for hijacked connections.

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(supervisor)` | Initializes the prompt | `supervisor`: The supervisor instance |
| `prompt()` | Displays the prompt and reads input | None |
| `dispatch_command(command)` | Dispatches a command | `command`: The command string |
| `do_disconnect(parameters)` | Disconnects from target | `parameters`: Command parameters |
| `do_ll(parameters)` | Sends raw LL packets | `parameters`: Command parameters |
| `do_write_cmd(parameters)` | Sends a write command | `parameters`: Command parameters |
| `do_write(parameters)` | Sends a write request | `parameters`: Command parameters |
| `do_read(parameters)` | Sends a read request | `parameters`: Command parameters |
| `do_mtu(parameters)` | Sends an MTU exchange request | `parameters`: Command parameters |
| `do_discover(parameters)` | Discovers GATT services | `parameters`: Command parameters |
| `on_ll_packet(packet)` | Handles received LL packets | `packet`: The received packet |
| `cancel()` | Cancels the prompt | None |
| `run()` | Runs the prompt loop | None |

Sources: [btlejack/ui.py:25-330]()

### CLI Supervisors

These classes extend the base supervisors with CLI-specific behaviors.

#### CLIAccessAddressSniffer

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(devices=None, output=None, verbose=None)` | Initializes the sniffer | `devices`: Optional list of device paths<br>`output`: Output file path<br>`verbose`: Verbose mode flag |
| `on_ll_packet(packet)` | Handles received LL packets | `packet`: The received packet |
| `on_verbose(packet)` | Handles verbose messages | `packet`: The verbose packet |
| `on_debug(packet)` | Handles debug messages | `packet`: The debug packet |

Sources: [btlejack/ui.py:331-365]()

#### CLIConnectionSniffer

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(bd_address='ff:ff:ff:ff:ff:ff', devices=None, output=None, verbose=False, timeout=0)` | Initializes the sniffer | `bd_address`: Target Bluetooth address<br>`devices`: Optional list of device paths<br>`output`: Output file path<br>`verbose`: Verbose mode flag<br>`timeout`: Operation timeout |
| `on_connection(inita, adva, crc_init, interval, increment, channel_map, timeout)` | Handles detected connections | `inita`: Initiator address<br>`adva`: Advertiser address<br>`crc_init`: CRC value<br>`interval`: Hop interval<br>`increment`: Hop increment<br>`channel_map`: Channel map<br>`timeout`: Connection timeout |
| `on_ll_packet(packet)` | Handles received LL packets | `packet`: The received packet |
| `on_verbose(packet)` | Handles verbose messages | `packet`: The verbose packet |
| `on_connection_lost()` | Handles lost connections | None |

Sources: [btlejack/ui.py:366-446]()

#### CLIConnectionRecovery

| Method | Description | Parameters |
|--------|-------------|------------|
| `__init__(access_address, channel_map=None, crc=None, hop_interval=None, devices=None, baudrate=115200, hijack=False, jamming=False, output=None, debug=False, verbose=False, timeout=0, v5=False)` | Initializes recovery | `access_address`: Target access address<br>`channel_map`: Optional channel map<br>`crc`: Optional CRC<br>`hop_interval`: Optional hop interval<br>`devices`: Optional list of device paths<br>`baudrate`: Serial baudrate<br>`hijack`: Hijack flag<br>`jamming`: Jamming flag<br>`output`: Output file path<br>`debug`: Debug mode flag<br>`verbose`: Verbose mode flag<br>`timeout`: Operation timeout<br>`v5`: Use BLE 5 protocol |
| `on_verbose(packet)` | Handles verbose messages | `packet`: The verbose packet |
| `on_debug(packet)` | Handles debug messages | `packet`: The debug packet |
| `on_crc(crc)` | Handles recovered CRC | `crc`: The recovered CRC |
| `on_chm(chm)` | Handles recovered channel map | `chm`: The recovered channel map |
| `on_hopinterval(interval)` | Handles recovered hop interval | `interval`: The recovered hop interval |
| `on_hopincrement(increment)` | Handles recovered hop increment | `increment`: The recovered hop increment |
| `on_prng_state(state)` | Handles recovered PRNG state | `state`: The recovered PRNG state |
| `on_ll_packet(packet)` | Handles received LL packets | `packet`: The received packet |
| `on_hijacking_success()` | Handles successful hijacking | None |
| `on_hijacking_failed()` | Handles failed hijacking | None |
| `hijack_done()` | Handles completed hijacking | None |
| `on_connection_lost()` | Handles lost connections | None |

Sources: [btlejack/ui.py:449-678]()

## API Usage Examples

### Sniffing Access Addresses

```python
from btlejack.supervisors import AccessAddressSniffer

# Create a sniffer
sniffer = AccessAddressSniffer()

# Define a custom handler for detected access addresses
def on_access_address(address, rssi, count):
    print(f"Found: 0x{address:08x} (RSSI: -{rssi} dBm, Count: {count})")

# Override the callback
sniffer.on_access_address = on_access_address

# Process packets in a loop
try:
    while True:
        sniffer.process_packets()
except KeyboardInterrupt:
    pass
```

### Recovering Connection Parameters

```python
from btlejack.supervisors import ConnectionRecovery

# Create a recovery supervisor for a known access address
recovery = ConnectionRecovery(0x12345678)

# Define custom handlers
def on_crc(crc):
    print(f"Recovered CRC: 0x{crc:06x}")

def on_chm(chm):
    print(f"Recovered channel map: 0x{chm:010x}")

def on_hopinterval(interval):
    print(f"Recovered hop interval: {interval}")

def on_hopincrement(increment):
    print(f"Recovered hop increment: {increment}")

# Override callbacks
recovery.on_crc = on_crc
recovery.on_chm = on_chm
recovery.on_hopinterval = on_hopinterval
recovery.on_hopincrement = on_hopincrement

# Process packets in a loop
try:
    while True:
        recovery.process_packets()
except KeyboardInterrupt:
    pass
```

### Hijacking a Connection

```python
from btlejack.supervisors import ConnectionRecovery

# Create a recovery supervisor for a known access address
recovery = ConnectionRecovery(0x12345678)

# Define custom handlers
def on_hijacking_success():
    print("Hijacking successful!")

def on_hijacking_failed():
    print("Hijacking failed!")

def on_ll_packet(packet):
    print(f"Received LL packet: {packet}")

# Override callbacks
recovery.on_hijacking_success = on_hijacking_success
recovery.on_hijacking_failed = on_hijacking_failed
recovery.on_ll_packet = on_ll_packet

# Process packets until parameters are recovered
while recovery.state != ConnectionRecovery.STATE_FOLLOWING:
    recovery.process_packets()

# Hijack the connection
recovery.hijack()

# Continue processing packets to handle the hijacked connection
try:
    while True:
        recovery.process_packets()
except KeyboardInterrupt:
    pass
```

## State Transitions

This diagram shows the state transitions for connection recovery and hijacking:

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> RECOVER_CRC: recover_crcinit()
    RECOVER_CRC --> RECOVER_CHM: on_crc() if no chm provided
    RECOVER_CRC --> RECOVER_CCHM: on_crc() if multi-sniffer
    RECOVER_CRC --> RECOVER_HOPINTER: on_crc() if chm provided
    RECOVER_CCHM --> RECOVER_HOPINTER: on_chm() multiple times
    RECOVER_CHM --> RECOVER_HOPINTER: on_chm()
    RECOVER_HOPINTER --> RECOVER_HOPINC: on_hopinterval() if not BLE 5
    RECOVER_HOPINTER --> RECOVER_PRNG: on_hopinterval() if BLE 5
    RECOVER_HOPINC --> FOLLOWING: on_hopincrement()
    RECOVER_PRNG --> FOLLOWING: on_prng_state()
    FOLLOWING --> HIJACKING: hijack()
    HIJACKING --> HIJACKED: on_hijacking_success()
    HIJACKING --> IDLE: on_hijacking_failed()
```

Sources: [btlejack/supervisors.py:142-152](), [btlejack/supervisors.py:226-331]()