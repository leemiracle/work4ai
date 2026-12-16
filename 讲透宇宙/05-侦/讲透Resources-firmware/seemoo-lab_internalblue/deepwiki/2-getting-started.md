<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/internalblue · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/keychange.md](doc/keychange.md)
- [doc/linux_bluez.md](doc/linux_bluez.md)
- [doc/publications.md](doc/publications.md)
- [doc/setup.md](doc/setup.md)
- [examples/keychange/android_keychange.js](examples/keychange/android_keychange.js)
- [examples/keychange/ios_keychange.js](examples/keychange/ios_keychange.js)
- [linux/bias_linux-4.14.111.diff](linux/bias_linux-4.14.111.diff)
- [setup.py](setup.py)

</details>



This page provides an introduction to the InternalBlue framework and guides you through the basic workflow for setting up and using the system. It covers the framework's core concepts, architecture overview, and initial usage patterns.

For detailed installation instructions, see [Installation](#2.1). For platform-specific configuration details, see [Platform Setup Guides](#2.2). For advanced features like socket hooks and testing, see [Advanced Features](#5). For security research examples and vulnerability demonstrations, see [Security Research Examples](#6).

## What is InternalBlue

InternalBlue is a Bluetooth experimentation framework designed for security research and low-level analysis of Broadcom Bluetooth controllers. The framework enables firmware patching, packet injection, memory access, and monitoring capabilities that are typically only available with full software-defined radio implementations.

The system works by reverse-engineering the operating system interfaces to Broadcom Bluetooth firmware and implementing a Python-based framework that can patch firmware at runtime. This enables researchers to inject Link Manager Protocol (LMP) messages, monitor all Bluetooth traffic without packet loss, and perform security analysis on encrypted connections.

Sources: [README.md:1-35](), [setup.py:6-8]()

## Framework Architecture Overview

The InternalBlue framework consists of several key components that work together to provide Bluetooth experimentation capabilities:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["internalblue.cli<br/>Command Line Interface"]
        PYTHON_API["Python API<br/>Programmatic Access"]
    end
    
    subgraph "Core Framework"
        CORE["internalblue.core<br/>InternalBlue"]
        HCI_HANDLER["internalblue.hci<br/>HCI Packet Handler"]
        UTILS["internalblue.utils<br/>Utility Functions"]
    end
    
    subgraph "Platform Transport Cores"
        ADB_CORE["internalblue.adbcore<br/>AdbCore"]
        MACOS_CORE["internalblue.macoscore<br/>macOSCore"]
        IOS_CORE["internalblue.ioscore<br/>iOSCore"]
        HCI_CORE["internalblue.hcicore<br/>HciCore"]
    end
    
    subgraph "Firmware Management"
        FW_LOADER["internalblue.fw.fw<br/>FirmwareLoader"]
        FW_DEFINITIONS["fw_*.py files<br/>Chip Definitions"]
    end
    
    CLI --> CORE
    PYTHON_API --> CORE
    CORE --> HCI_HANDLER
    CORE --> UTILS
    CORE --> ADB_CORE
    CORE --> MACOS_CORE
    CORE --> IOS_CORE
    CORE --> HCI_CORE
    CORE --> FW_LOADER
    FW_LOADER --> FW_DEFINITIONS
```

The framework uses a modular design where the `InternalBlue` core class provides the main functionality, while platform-specific core classes handle the transport layer communication with different operating systems.

Sources: [setup.py:13-18](), [doc/setup.md:45-46]()

## Basic Workflow

### 1. Framework Initialization

The framework can be started either through the command-line interface or programmatically:

```mermaid
graph LR
    START["System Start"] --> CLI_ENTRY["internalblue CLI entry point"]
    START --> PYTHON_IMPORT["Python import internalblue"]
    
    CLI_ENTRY --> AUTO_DETECT["Platform Auto-detection"]
    PYTHON_IMPORT --> MANUAL_CORE["Manual Core Selection"]
    
    AUTO_DETECT --> CORE_INIT["Core Initialization"]
    MANUAL_CORE --> CORE_INIT
    
    CORE_INIT --> TRANSPORT["Transport Layer Setup"]
    TRANSPORT --> HCI_READY["HCI Communication Ready"]
```

The framework automatically detects the platform and initializes the appropriate transport layer (ADB for Android, IOBluetooth for macOS, BlueZ sockets for Linux, or USB multiplexing for iOS).

Sources: [setup.py:24](), [doc/setup.md:157-164]()

### 2. Connection and Communication Flow

Once initialized, the framework establishes communication with the Bluetooth controller:

```mermaid
graph TB
    subgraph "Host Operating System"
        USER_CMD["User Commands<br/>(CLI or Python API)"]
    end
    
    subgraph "InternalBlue Framework"
        CORE_PROCESSING["Core Command Processing"]
        HCI_PACKET["HCI Packet Assembly"]
        TRANSPORT_LAYER["Platform Transport Layer"]
    end
    
    subgraph "Target Device"
        BT_CONTROLLER["Bluetooth Controller<br/>(Broadcom Chipset)"]
        FIRMWARE["Firmware Runtime"]
    end
    
    USER_CMD --> CORE_PROCESSING
    CORE_PROCESSING --> HCI_PACKET
    HCI_PACKET --> TRANSPORT_LAYER
    TRANSPORT_LAYER --> BT_CONTROLLER
    BT_CONTROLLER --> FIRMWARE
    
    FIRMWARE --> BT_CONTROLLER
    BT_CONTROLLER --> TRANSPORT_LAYER
    TRANSPORT_LAYER --> HCI_PACKET
    HCI_PACKET --> CORE_PROCESSING
    CORE_PROCESSING --> USER_CMD
```

The communication flow involves translating high-level user commands into HCI packets, sending them through the platform-specific transport layer, and processing responses from the Bluetooth controller.

Sources: [doc/setup.md:169-175]()

## Platform Support Matrix

InternalBlue supports multiple platforms with different requirements and capabilities:

| Platform | Transport Method | Requirements | Primary Use Cases |
|----------|------------------|--------------|-------------------|
| Android | ADB Connection | Rooted device, USB debugging | Security research, production device testing |
| iOS | USB Multiplexing | Jailbroken device, `internalblued` daemon | Apple ecosystem research, MagicPairing analysis |
| macOS | IOBluetooth Framework | Xcode, Homebrew | Development, built-in Bluetooth analysis |
| Linux | BlueZ HCI Sockets | Root privileges, BlueZ stack | Evaluation boards, Raspberry Pi development |

Sources: [doc/setup.md:13-41](), [README.md:66-70]()

## Common Usage Patterns

### Basic Command Sequence

A typical InternalBlue session follows this pattern:

1. **Framework startup**: `internalblue` or `python -m internalblue.cli`
2. **Connection establishment**: Automatic platform detection and connection
3. **Monitoring setup**: `wireshark start` to capture traffic
4. **Device interaction**: `connect ff:ff:13:37:ab:cd` to establish Bluetooth connection
5. **Protocol injection**: `sendlmp 01 -d 02` to inject LMP messages

Sources: [doc/setup.md:169-175]()

### Memory Access and Firmware Analysis

The framework provides direct memory access capabilities for firmware analysis:

```mermaid
graph LR
    subgraph "Memory Operations"
        READ_CMD["readmem command"]
        WRITE_CMD["writemem command"]
        HEXDUMP["hexdump command"]
    end
    
    subgraph "Firmware Regions"
        ROM["ROM Region<br/>(Read-only)"]
        RAM["RAM Region<br/>(Read/Write)"]
        PATCHRAM["Patchram Region<br/>(Patches)"]
    end
    
    READ_CMD --> ROM
    READ_CMD --> RAM
    READ_CMD --> PATCHRAM
    WRITE_CMD --> RAM
    WRITE_CMD --> PATCHRAM
    HEXDUMP --> ROM
    HEXDUMP --> RAM
    HEXDUMP --> PATCHRAM
```

Note that some newer firmware versions implement Spectra protections that limit memory access after driver initialization, requiring platform-specific workarounds.

Sources: [README.md:55-57](), [doc/linux_bluez.md:105-117]()

## Next Steps

After understanding the basic concepts:

1. **Install the framework**: Follow the detailed instructions in [Installation](#2.1)
2. **Configure your platform**: See [Platform Setup Guides](#2.2) for OS-specific setup
3. **Explore firmware capabilities**: Review [Firmware Management](#4) for chip-specific features
4. **Try security research examples**: Check [Security Research Examples](#6) for practical demonstrations

The framework includes extensive examples and proof-of-concepts for various security research scenarios, including KNOB attacks, CVE exploits, and Apple MagicPairing analysis.

Sources: [README.md:61-73](), [doc/setup.md:43-56]()

---

