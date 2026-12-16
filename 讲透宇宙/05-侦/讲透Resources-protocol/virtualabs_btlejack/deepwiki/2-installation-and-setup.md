<!-- source: DeepWiki mcp.deepwiki.com · repo virtualabs/btlejack · page 2 Installation and Setup · fetched 2026-11-16 -->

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

