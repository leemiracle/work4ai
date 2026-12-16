# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/examples.md](doc/examples.md)
- [doc/features.md](doc/features.md)
- [doc/firmware.md](doc/firmware.md)
- [doc/rng.md](doc/rng.md)
- [internalblue/fw/fw_0x21a9.py](internalblue/fw/fw_0x21a9.py)
- [internalblue/fw/fw_0x6308.py](internalblue/fw/fw_0x6308.py)
- [setup.py](setup.py)

</details>



InternalBlue is a Bluetooth experimentation framework that enables low-level firmware interaction and packet manipulation on Broadcom Bluetooth controllers. The framework provides researchers and developers with capabilities typically available only through full-stack software-defined radio implementations, including firmware patching, memory access, and link-layer packet injection and monitoring.

This document provides a high-level introduction to InternalBlue's purpose, architecture, and capabilities. For detailed setup instructions, see [Installation](#2.1) and [Platform Setup Guides](#2.2). For in-depth technical documentation of the core framework, see [Core Framework](#3). For security research applications, see [Security Research Examples](#6).

## Purpose and Capabilities

InternalBlue operates by reverse-engineering the firmware interaction mechanisms used by operating systems to patch and communicate with Broadcom Bluetooth controllers. This approach enables runtime modification of firmware behavior without requiring custom hardware or software-defined radio setups.

### Core Framework Capabilities

```mermaid
graph TB
    subgraph "InternalBlue Core Engine"
        CLI["internalblue.cli<br/>Command Line Interface"]
        CORE["internalblue.core<br/>Core Framework"]
        HCI["internalblue.hci<br/>HCI Protocol Handler"]
    end
    
    subgraph "Firmware Interaction"
        MEM["Memory Access<br/>readMem/writeMem"]
        PATCH["Firmware Patching<br/>patchRom/installPatch"]
        LAUNCH["Code Execution<br/>launchRam"]
        DIAG["Diagnostic Access<br/>LMP/LCP monitoring"]
    end
    
    subgraph "Platform Transport"
        ADB["internalblue.adbcore<br/>Android ADB Transport"]
        MACOS["internalblue.macoscore<br/>macOS IOBluetooth"]
        IOS["internalblue.ioscore<br/>iOS PCIe Transport"]
        LINUX["internalblue.hcicore<br/>Linux BlueZ HCI"]
    end
    
    subgraph "Firmware Definitions"
        FW["internalblue.fw.fw<br/>Firmware Manager"]
        FWDEFS["fw_*.py<br/>Chip-specific Definitions"]
    end
    
    CLI --> CORE
    CORE --> HCI
    CORE --> MEM
    CORE --> PATCH
    CORE --> LAUNCH
    CORE --> DIAG
    
    CORE --> ADB
    CORE --> MACOS
    CORE --> IOS
    CORE --> LINUX
    
    CORE --> FW
    FW --> FWDEFS
```

**Sources:** [setup.py:13-18](), [setup.py:24](), [README.md:12-15](), [doc/features.md:7-20]()

The framework provides several categories of functionality:

| Capability Category | Description | Code Entry Points |
|-------------------|-------------|------------------|
| **Memory Operations** | Read/write RAM and ROM memory regions | `readMem()`, `writeMem()` methods in core classes |
| **Firmware Patching** | Runtime code injection and modification | `patchRom()`, `installPatch()` methods |
| **Code Execution** | Execute custom assembly code on the controller | `launchRam()` method |
| **HCI Communication** | Send arbitrary HCI commands and monitor traffic | `sendHciCommand()` in HCI handler |
| **LMP Injection** | Inject Link Manager Protocol messages | LMP injection capabilities in diagnostic mode |
| **Diagnostic Features** | Monitor internal protocol messages | Diagnostic command support |

## System Architecture

### Platform-Specific Implementations

```mermaid
graph LR
    subgraph "Host Platforms"
        ANDROID["Android Devices<br/>(Rooted)"]
        IOS_DEV["iOS Devices<br/>(Jailbroken)"]
        MACOS_DEV["macOS Devices<br/>(Native)"]
        LINUX_DEV["Linux Devices<br/>(BlueZ)"]
    end
    
    subgraph "Transport Mechanisms"
        ADB_TRANSPORT["adbcore.py<br/>Android Debug Bridge"]
        IOS_TRANSPORT["ioscore.py<br/>PCIe/USB Transport"]
        MACOS_TRANSPORT["macoscore.py<br/>IOBluetooth Framework"]
        LINUX_TRANSPORT["hcicore.py<br/>HCI Socket Interface"]
    end
    
    subgraph "Target Hardware"
        BCM4375["BCM4375<br/>Galaxy S10/Note 10"]
        BCM20703["BCM20703<br/>MacBook Pro 2015-2017"]
        BCM4347["BCM4347/BCM4378<br/>iPhone 8-11"]
        BCM4345["BCM4345<br/>Raspberry Pi 3+/4"]
        CYW20735["CYW20735<br/>Evaluation Boards"]
    end
    
    ANDROID --> ADB_TRANSPORT
    IOS_DEV --> IOS_TRANSPORT
    MACOS_DEV --> MACOS_TRANSPORT
    LINUX_DEV --> LINUX_TRANSPORT
    
    ADB_TRANSPORT --> BCM4375
    MACOS_TRANSPORT --> BCM20703
    IOS_TRANSPORT --> BCM4347
    LINUX_TRANSPORT --> BCM4345
    LINUX_TRANSPORT --> CYW20735
```

**Sources:** [README.md:4-6](), [doc/firmware.md:63-73](), [internalblue/fw/fw_0x6308.py:27-30](), [internalblue/fw/fw_0x21a9.py:28-33]()

## Supported Hardware and Platforms

InternalBlue supports a wide range of Broadcom Bluetooth controllers across different device categories:

### Consumer Devices
- **Apple**: iPhones (4s through 12), MacBooks, iPads, iMacs
- **Android**: Samsung Galaxy S series, Google Nexus series, various OEM devices
- **Embedded**: Raspberry Pi 3/3+/4, development boards

### Evaluation Hardware
- **Cypress**: CYW20735, CYW20819, CYW20719 evaluation kits
- **Development boards**: Various Broadcom evaluation platforms

### Firmware Version Support

The framework includes chip-specific firmware definitions in the `internalblue.fw` package, with over 20 supported Broadcom chip variants spanning build dates from 2007 to 2019. Each firmware definition includes:

- Memory section mappings (ROM, RAM, Patchram regions)
- Patchram configuration parameters
- Chip-specific feature availability

**Sources:** [doc/firmware.md:11-73](), [doc/rng.md:10-21](), [internalblue/fw/fw_0x6308.py:35-44]()

## Research Applications and Use Cases

### Security Research

InternalBlue has been used extensively for Bluetooth security research, including:

| Attack/Research | Implementation | Supported Platforms |
|----------------|----------------|-------------------|
| **KNOB Attack** | Key entropy reduction testing | Nexus 5/6P, Raspberry Pi, Galaxy S8 |
| **BIAS Attack** | Authentication bypass prototypes | Multiple platforms via LMP injection |
| **CVE-2018-5383** | Invalid curve attack testing | Nexus 5 |
| **CVE-2018-19860** | LMP to HCI handler escalation | Nexus 5, CYW20735 |
| **MagicPairing** | Apple protocol vulnerability research | iOS and macOS devices |

### Hardware Analysis

- **Random Number Generator Analysis**: Hardware and pseudo-RNG testing across multiple chip variants
- **BLE Performance Statistics**: Connection quality and reception analysis
- **Firmware Behavior Analysis**: Runtime debugging and trace collection

### Development and Research Tools

- **Traffic Monitoring**: Capture all received packets without packet loss
- **Protocol Injection**: Arbitrary packet injection into existing connections
- **Firmware Debugging**: Breakpoints, memory inspection, and code tracing

**Sources:** [README.md:18-29](), [doc/examples.md:4-25](), [doc/examples.md:57-69](), [doc/examples.md:108-119]()

## Framework Integration

InternalBlue integrates with several external tools and frameworks:

- **Frankenstein**: Firmware emulation framework that depends on InternalBlue for state snapshots
- **Polypyus**: Binary analysis tool used for firmware reverse engineering
- **Frida**: Dynamic instrumentation for HCI hooks on iOS and Android
- **Standard Tools**: Compatible with existing Bluetooth development tools and methodologies

The framework is designed to complement rather than replace existing Bluetooth analysis tools, providing unique low-level access capabilities that enable research not possible with traditional approaches.

**Sources:** [README.md:36-53](), [setup.py:20-22]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page covers the installation of the InternalBlue framework, including system requirements, dependencies, and basic configuration. For platform-specific setup instructions and detailed configuration guides, see [Platform Setup Guides](#2.2).

## Purpose and Scope

InternalBlue is a Python-based Bluetooth experimentation framework that requires platform-specific components to interface with Broadcom Bluetooth controllers. This installation guide covers the core framework installation and dependency management. The framework supports multiple platforms with varying requirements, from rooted Android devices to jailbroken iOS devices and standard Linux/macOS systems.

## System Requirements

InternalBlue supports multiple operating systems and device configurations, each with specific requirements:

| Platform | Version Requirements | Special Requirements |
|----------|---------------------|---------------------|
| Android | Version 6-11 | Root access required |
| iOS | Version 12-14 | Jailbreak required |
| macOS | High Sierra - Big Sur | Xcode development tools |
| Linux | Any BlueZ-compatible | Root/sudo access for HCI |
| Windows | Via BTstack | User-space only |

**Hardware Requirements:**
- Broadcom-based Bluetooth controller
- Compatible with BCM4375, BCM20703, CYW20735, and other Broadcom chips
- Devices include iPhones, MacBooks, Samsung Galaxy S series, Google Nexus series, Raspberry Pi, and various IoT devices

Sources: [README.md:4-8](), [README.md:66-70]()

## Installation Flow

```mermaid
graph TD
    START["Start Installation"]
    PYTHON_CHECK["Check Python >=3.6"]
    INSTALL_BASE["Install Base Package<br/>pip install internalblue"]
    PLATFORM_CHECK["Identify Target Platform"]
    
    subgraph "Platform-Specific Setup"
        ANDROID_SETUP["Android Setup<br/>ADB + Root Access"]
        IOS_SETUP["iOS Setup<br/>Jailbreak + internalblued"]
        MACOS_SETUP["macOS Setup<br/>pyobjc + IOBluetooth"]
        LINUX_SETUP["Linux Setup<br/>BlueZ + HCI Access"]
    end
    
    OPTIONAL_DEPS["Install Optional Dependencies<br/>pwntools, pyelftools"]
    VERIFY["Verify Installation<br/>internalblue --help"]
    PLATFORM_CONFIG["Platform-Specific Configuration"]
    READY["Ready for Use"]
    
    START --> PYTHON_CHECK
    PYTHON_CHECK --> INSTALL_BASE
    INSTALL_BASE --> PLATFORM_CHECK
    
    PLATFORM_CHECK --> ANDROID_SETUP
    PLATFORM_CHECK --> IOS_SETUP
    PLATFORM_CHECK --> MACOS_SETUP
    PLATFORM_CHECK --> LINUX_SETUP
    
    ANDROID_SETUP --> OPTIONAL_DEPS
    IOS_SETUP --> OPTIONAL_DEPS
    MACOS_SETUP --> OPTIONAL_DEPS
    LINUX_SETUP --> OPTIONAL_DEPS
    
    OPTIONAL_DEPS --> VERIFY
    VERIFY --> PLATFORM_CONFIG
    PLATFORM_CONFIG --> READY
```

Sources: [setup.py:5-27](), [README.md:64-70]()

## Core Package Installation

### Basic Installation

The InternalBlue framework is distributed as a Python package and can be installed using pip:

```bash
pip install internalblue
```

This installs the core framework with the following package structure:
- `internalblue` - Main framework package
- `internalblue.fw` - Firmware definitions and management
- `internalblue.objects` - Core object definitions
- `internalblue.utils` - Utility functions and helpers

The installation creates a console entry point `internalblue` that maps to `internalblue.cli:internalblue_entry_point`.

Sources: [setup.py:13-25]()

### Development Installation

For development or to install from source:

```bash
git clone https://github.com/seemoo-lab/internalblue.git
cd internalblue
pip install -e .
```

This creates an editable installation that reflects source code changes immediately.

## Dependencies

```mermaid
graph LR
    subgraph "Core Dependencies"
        FUTURE["future<br/>Python 2/3 compatibility"]
        CMD2["cmd2<br/>CLI framework"]
        ADB["pure-python-adb<br/>Android communication"]
    end
    
    subgraph "Optional Dependencies"
        PYOBJC["pyobjc<br/>macOS IOBluetooth access"]
        PWNTOOLS["pwntools>=4.0.1<br/>Binary analysis utilities"]
        PYELFTOOLS["pyelftools<br/>ELF file parsing"]
    end
    
    subgraph "Test Dependencies"
        NOSE["nose<br/>Test runner"]
        PYTEST["pytest<br/>Testing framework"]
        PWNTOOLS_DEV["pwntools>=4.2.0.dev0<br/>Development version"]
    end
    
    subgraph "Package Features"
        MACOSCORE["macoscore extra<br/>enables pyobjc"]
        BINUTILS["binutils extra<br/>enables pwntools + pyelftools"]
    end
    
    MACOSCORE --> PYOBJC
    BINUTILS --> PWNTOOLS
    BINUTILS --> PYELFTOOLS
```

### Required Dependencies

The following packages are installed automatically with the base installation:

- **`future`** - Ensures Python 2/3 compatibility across the codebase
- **`cmd2`** - Provides the command-line interface framework
- **`pure-python-adb`** - Enables communication with Android devices via ADB

### Optional Feature Dependencies

Install optional features using pip extras:

```bash
# For macOS IOBluetooth framework support
pip install internalblue[macoscore]

# For binary analysis utilities
pip install internalblue[binutils]

# Install all optional dependencies
pip install internalblue[macoscore,binutils]
```

Sources: [setup.py:20-22]()

## Platform Prerequisites

### General Requirements

All platforms require:
- **Python 3.6 or higher** - Core runtime requirement
- **Broadcom Bluetooth controller** - Hardware compatibility requirement
- **Administrative privileges** - Varies by platform (root, sudo, or jailbreak)

### Platform-Specific Prerequisites

```mermaid
graph TB
    subgraph "Android Requirements"
        ANDROID_ROOT["Root Access<br/>su or Magisk"]
        ANDROID_ADB["ADB Debugging<br/>Developer Options"]
        ANDROID_DEVICE["Compatible Device<br/>Nexus, Galaxy S series"]
    end
    
    subgraph "iOS Requirements"
        IOS_JAILBREAK["Jailbreak<br/>checkra1n, unc0ver, etc"]
        IOS_SSH["SSH Access<br/>OpenSSH package"]
        IOS_DEVICE["Compatible Device<br/>iPhone 6-13, SE series"]
    end
    
    subgraph "macOS Requirements"
        MACOS_XCODE["Xcode Tools<br/>Command Line Tools"]
        MACOS_PYOBJC["pyobjc Package<br/>IOBluetooth framework access"]
        MACOS_DEVICE["Internal Bluetooth<br/>MacBook, iMac, Mac mini"]
    end
    
    subgraph "Linux Requirements"
        LINUX_BLUEZ["BlueZ Stack<br/>Default Bluetooth stack"]
        LINUX_SUDO["Sudo Access<br/>HCI device permissions"]
        LINUX_DEVICE["HCI Device<br/>Built-in or USB dongle"]
    end
```

### Special Considerations

**Spectra Security Restrictions:**
Due to Spectra security mitigations, write and read RAM commands are disabled after driver initialization on newer firmware versions. Platform-specific workarounds are documented in the respective setup guides.

**Compatibility Notes:**
- WSL (Windows Subsystem for Linux) is **not supported** for BlueZ integration
- User-space BTstack support is available for Windows, macOS, and Linux as an alternative

Sources: [README.md:55-57](), [README.md:69-70]()

## Installation Verification

### Basic Verification

After installation, verify the framework is properly installed:

```bash
# Check installation and available commands
internalblue --help

# Verify Python package installation
python -c "import internalblue; print(internalblue.__file__)"
```

### Platform Connectivity Test

Test platform-specific connectivity:

```bash
# List available devices (platform-dependent)
internalblue

# In the InternalBlue CLI, check device detection
> connect
> info
```

### Dependency Verification

Verify optional dependencies are available:

```bash
# Check for macOS support
python -c "import objc; print('pyobjc available')"

# Check for binary analysis tools
python -c "import pwn; print('pwntools available')"
```

Sources: [setup.py:24]()

## Next Steps

After successful installation:

1. **Platform Configuration** - Follow platform-specific setup guides in [Platform Setup Guides](#2.2)
2. **Device Connection** - Establish connection to target Bluetooth controller
3. **Firmware Identification** - Verify firmware version and chip compatibility  
4. **Framework Testing** - Run basic commands to ensure proper operation

For detailed platform setup instructions, including device-specific configurations and troubleshooting, refer to the platform-specific guides for [Android](#8.3), [iOS](#8.1), [macOS](#8.2), or [Linux](#8.4) development.

Sources: [README.md:64-73]()

---

# Page: Platform Setup Guides

# Platform Setup Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd](android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd)
- [android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip](android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip)
- [doc/android.md](doc/android.md)
- [doc/ios.md](doc/ios.md)
- [doc/keychange.md](doc/keychange.md)
- [doc/linux_bluez.md](doc/linux_bluez.md)
- [doc/macos.md](doc/macos.md)
- [doc/publications.md](doc/publications.md)
- [doc/setup.md](doc/setup.md)
- [examples/keychange/android_keychange.js](examples/keychange/android_keychange.js)
- [examples/keychange/ios_keychange.js](examples/keychange/ios_keychange.js)
- [internalblue/fw/fw_0x3032.py](internalblue/fw/fw_0x3032.py)
- [internalblue/fw/fw_0x3040.py](internalblue/fw/fw_0x3040.py)
- [ios-pcie/firmware/BCM4387C2_19.3.384.3994_PCIE_Hazelnut_CLPC_OS_USI_20211011_rw.bin](ios-pcie/firmware/BCM4387C2_19.3.384.3994_PCIE_Hazelnut_CLPC_OS_USI_20211011_rw.bin)
- [ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin](ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin)
- [ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin](ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin)
- [ios/firmware/BlueTool_iPhone7+8_iOS14.3](ios/firmware/BlueTool_iPhone7+8_iOS14.3)
- [ios/firmware/BlueTool_iPhone7+8_iOS14.7](ios/firmware/BlueTool_iPhone7+8_iOS14.7)
- [ios/firmware/BlueTool_iPhone8_iOS13.6](ios/firmware/BlueTool_iPhone8_iOS13.6)
- [linux/bias_linux-4.14.111.diff](linux/bias_linux-4.14.111.diff)

</details>



This document provides platform-specific setup instructions for InternalBlue across different operating systems. It covers the essential configuration steps, dependencies, and platform-specific requirements needed to establish communication with Bluetooth controllers on each supported platform.

For general installation instructions and basic InternalBlue setup, see [Installation](#2.1). For comprehensive platform-specific development guides, see [iOS Development](#8.1), [macOS Development](#8.2), [Android Development](#8.3), and [Linux and BlueZ](#8.4).

## Platform Overview

InternalBlue supports four primary platforms, each with distinct connection methods and requirements:

```mermaid
graph TB
    subgraph "Platform Architectures"
        IOS["iOS Platform"]
        MACOS["macOS Platform"] 
        ANDROID["Android Platform"]
        LINUX["Linux Platform"]
    end
    
    subgraph "Connection Methods"
        DAEMON["internalblued daemon"]
        IOBT["IOBluetooth Framework"]
        ADB["Android Debug Bridge"]
        HCI["BlueZ HCI Sockets"]
    end
    
    subgraph "Target Hardware"
        UART["UART Devices<br/>iPhone 6/7/8/SE"]
        PCIE["PCIe Devices<br/>iPhone 11/12/13"]
        INTERNAL["Internal Bluetooth<br/>MacBook"]
        EVALUATION["Evaluation Boards<br/>CYW20735/20819"]
    end
    
    IOS --> DAEMON
    MACOS --> IOBT
    ANDROID --> ADB
    LINUX --> HCI
    
    DAEMON --> UART
    DAEMON --> PCIE
    IOBT --> INTERNAL
    ADB --> EVALUATION
    HCI --> EVALUATION
```

**Sources:** [doc/setup.md:13-56](), [doc/ios.md:1-44](), [doc/macos.md:1-112](), [doc/android.md:1-45](), [doc/linux_bluez.md:1-100]()

## iOS Platform Setup

### Requirements and Device Compatibility

iOS setup requires a jailbroken device and the `internalblued` daemon. Device compatibility depends on the Bluetooth chip connection type:

| Device Type | Connection | Supported Models | Daemon Package |
|-------------|------------|------------------|----------------|
| UART | Serial Interface | iPhone 6, 7, 8, SE, XR | `com.ttdennis.internalblued_0.0.1_iphoneos-arm.deb` |
| PCIe | PCIe Interface | iPhone 11, 12, 13, SE2 | `com.ttdennis.internalblued_0.0.1-54+debug_iphoneos-arm.deb` |

### Installation Process

```mermaid
flowchart TD
    START["Start iOS Setup"]
    JAILBREAK["Verify Jailbreak Status"]
    IDENTIFY["Identify Device Type<br/>UART vs PCIe"]
    DOWNLOAD["Download Appropriate<br/>internalblued Package"]
    INSTALL["Install via dpkg"]
    DEPS["Install jtool2 Dependency"]
    CONFIG["Configure Daemon Settings"]
    TEST["Test Connection"]
    
    START --> JAILBREAK
    JAILBREAK --> IDENTIFY
    IDENTIFY --> DOWNLOAD
    DOWNLOAD --> INSTALL
    INSTALL --> DEPS
    DEPS --> CONFIG
    CONFIG --> TEST
```

**Basic Installation Steps:**
1. Transfer the appropriate `.deb` file to your iOS device
2. Install using `dpkg -i your-deb-file.deb`
3. Install `jtool2` dependency from kiiimo repo or newosxbook.com
4. The daemon runs automatically as LaunchDaemon on port 1234

### WriteRAM Restrictions and Bypasses

iOS 13.3+ blocks WriteRAM commands as part of Spectra mitigation. Different bypass methods apply:

**UART Devices (checkm8):**
- Requires modified `BlueTool` binary with patched WriteRAM command check
- Replace command ID `0x4C` with `0x42` in firmware
- Available modified BlueTool binaries: [ios/firmware/BlueTool_iPhone7+8_iOS14.3](), [ios/firmware/BlueTool_iPhone7+8_iOS14.7]()

**PCIe Devices (unc0ver):**
- Use modified firmware with WriteRAM bypass
- iPhone 12+13: [ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin]()
- iPhone 11+SE2: [ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin]()

**Sources:** [doc/ios.md:47-123](), [ios/firmware/BlueTool_iPhone8_iOS13.6:1-1](), [ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin:1-1]()

## macOS Platform Setup

### Framework Dependencies

macOS setup centers around the `IOBluetoothExtended.framework` which provides access to private IOBluetooth APIs:

```mermaid
graph LR
    subgraph "macOS Dependencies"
        HOMEBREW["Homebrew Package Manager"]
        PYTHON["Python 3"]
        CMAKE["CMake"]
        XCODE["Xcode Development Tools"]
    end
    
    subgraph "Framework Options"
        PRECOMPILED["Precompiled Framework<br/>macOS High Sierra"]
        COMPILED["Self-Compiled Framework<br/>macOS Mojave+"]
    end
    
    subgraph "InternalBlue Components"
        MACOSCORE["macoscore.py"]
        FRAMEWORK["IOBluetoothExtended.framework"]
        BINUTILS["ARM Binutils (Optional)"]
    end
    
    HOMEBREW --> PYTHON
    HOMEBREW --> CMAKE
    PYTHON --> MACOSCORE
    XCODE --> COMPILED
    PRECOMPILED --> FRAMEWORK
    COMPILED --> FRAMEWORK
    FRAMEWORK --> MACOSCORE
```

### Installation Workflow

**System Dependencies:**
```bash
# Install homebrew and dependencies
brew install python3 cmake git

# Optional: ARM binutils for assembly/disassembly
brew install wget
wget https://raw.githubusercontent.com/Gallopsled/pwntools-binutils/master/macos/binutils-arm.rb
brew install binutils-arm.rb
```

**Framework Setup:**
- **macOS High Sierra and older:** Use precompiled framework from [macos/IOBluetoothExtended.framework.zip]()
- **macOS Mojave and newer:** Compile framework using Xcode 10.2.1+

**InternalBlue Installation:**
```bash
# Without binutils support
pip install -e .[macoscore]

# With binutils support  
pip install -e .[macoscore,binutils]
```

### Platform Limitations

| macOS Version | WriteRAM Support | Best Chip Support |
|---------------|------------------|-------------------|
| High Sierra - Catalina | Yes | BCM20703A2 |
| Big Sur | Blocked | BCM20703A2 |

**Sources:** [doc/macos.md:6-96](), [macos/IOBluetoothExtended.framework.zip:1-1]()

## Android Platform Setup

### Bluetooth Stack Patching

Android setup involves patching the `bluetooth.default.so` library to enable debugging features and Broadcom H4 message support:

```mermaid
graph TD
    subgraph "Android Setup Methods"
        PREBUILT["Use Prebuilt Library"]
        COMPILE["Compile Custom Library"]
        SERIAL["Serial Forwarding Fallback"]
    end
    
    subgraph "Requirements"
        ROOT["Root Access"]
        ADB["ADB Connection"]
        BUSYBOX["BusyBox (for serial)"]
    end
    
    subgraph "Bluetooth Stack Modifications"
        DEBUG["BT_NET_DEBUG=TRUE"]
        H4["Broadcom H4 Support"]
        SNOOP["HCI Snoop Logging"]
    end
    
    ROOT --> PREBUILT
    ROOT --> COMPILE
    ROOT --> SERIAL
    ADB --> PREBUILT
    BUSYBOX --> SERIAL
    
    PREBUILT --> DEBUG
    COMPILE --> DEBUG
    COMPILE --> H4
    DEBUG --> SNOOP
    H4 --> SNOOP
```

### Prebuilt Library Support

Available prebuilt libraries with H4 diagnostic support:

| Android Version | Device Support | H4 Diagnostics | Library Path |
|----------------|----------------|----------------|--------------|
| Android 6.0.1 | Nexus 5, 6P | Yes | [android/6_0_1]() |
| Android 7.1.2 | Nexus 6P | Yes | [android/7_1_2]() |
| LineageOS 14.1 | Galaxy S6/S6 Edge | Yes | [lineageos14_1_zerofltexx]() |

### Installation Process

**Method 1: Prebuilt Library**
```bash
adb push bluetooth.default.so /sdcard/bluetooth.default.so
adb shell 'su -c "mount -o remount,rw /system"'
adb shell 'su -c "cp /sdcard/bluetooth.default.so /system/lib/hw/bluetooth.default.so"'
adb shell 'su -c "chmod 644 /system/lib/hw/bluetooth.default.so"'
```

**Method 2: Serial Forwarding (Android 8+)**
For newer Android versions without prebuilt libraries:
```bash
# Setup serial forwarding processes
tail -f -n +0 /data/log/bt/btsnoop_hci.log | nc -l -p 8872
nc -l -p 8873 >/sdcard/internalblue_input.bin  
tail -f /sdcard/internalblue_input.bin >>/dev/ttySAC1
```

### Firmware Bypasses

Modern Samsung devices block RAM access commands. Bypass methods:

**Samsung Galaxy S10/S20 Series:**
- Replace `.hcd` files with older versions: [samsung_s10e_2019-06-04_vendor_firmware.zip]()
- Custom patch for Note 20: [samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd]()

**Sources:** [doc/android.md:20-84](), [android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd:1-1]()

## Linux Platform Setup

### BlueZ Integration

Linux setup uses BlueZ HCI sockets for direct Bluetooth controller access:

```mermaid
graph LR
    subgraph "Linux Components"
        BLUEZ["BlueZ Bluetooth Stack"]
        HCI["HCI Sockets"]
        KERNEL["Linux Kernel"]
    end
    
    subgraph "Evaluation Hardware"
        CYW20735["CYW20735 Board<br/>3Mbps Baud"]
        CYW20819["CYW20819 Board<br/>115200 Baud"]
        RPI["Raspberry Pi 3/4<br/>Internal Bluetooth"]
    end
    
    subgraph "Setup Commands"
        BTATTACH["btattach"]
        HCICONFIG["hciconfig"] 
        BTMON["btmon"]
    end
    
    BLUEZ --> HCI
    HCI --> KERNEL
    BTATTACH --> CYW20735
    BTATTACH --> CYW20819
    HCICONFIG --> RPI
    BTMON --> BLUEZ
```

### Device-Specific Setup

**CYW20819 Evaluation Board:**
```bash
btattach -P bcm --speed 115200 -B /dev/ttyUSB0
echo 1 > /sys/kernel/debug/bluetooth/hci0/vendor_diag
```

**CYW20735 Evaluation Board:**
```bash
btattach -B /dev/ttyUSB0 -S 3000000
# Alternative if first command fails:
stty -F /dev/ttyUSB0 3000000
btattach -B /dev/ttyUSB0
```

**Raspberry Pi 3/4:**
```bash
hciconfig hci1 up
echo 1 > /sys/kernel/debug/bluetooth/hci0/vendor_diag
```

### Diagnostic Features

Enable vendor diagnostics for LMP and LCP logging:
```bash
echo 1 > /sys/kernel/debug/bluetooth/hci0/vendor_diag
btmon  # Monitor diagnostic traffic
```

For unsupported devices, kernel patching may be required using patches like [linux/bias_linux-4.14.111.diff]().

**Sources:** [doc/linux_bluez.md:5-100](), [linux/bias_linux-4.14.111.diff:1-1]()

## Common Setup Verification

### Connection Testing

Verify platform setup with basic InternalBlue commands:

```bash
# Start InternalBlue CLI
python3 -m internalblue.cli

# Basic verification commands
info
connect
sendlmp 01 -d 02
```

### Troubleshooting

| Issue | Platform | Solution |
|-------|----------|----------|
| "Too many open files" | macOS | `ulimit -n 1000` |
| WriteRAM blocked | iOS 13.3+ | Use modified BlueTool/firmware |
| HCI timeout | Linux | Check baud rate settings |
| Connection refused | Android | Verify root access and library |

**Sources:** [doc/macos.md:103-104](), [doc/setup.md:169-179]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/__init__.py](internalblue/__init__.py)
- [internalblue/adbcore.py](internalblue/adbcore.py)
- [internalblue/cli.py](internalblue/cli.py)
- [internalblue/core.py](internalblue/core.py)
- [internalblue/fw/__init__.py](internalblue/fw/__init__.py)
- [internalblue/fw/fw_0x220e.py](internalblue/fw/fw_0x220e.py)
- [internalblue/fw/fw_0x4109.py](internalblue/fw/fw_0x4109.py)
- [internalblue/fw/fw_0x411a.py](internalblue/fw/fw_0x411a.py)
- [internalblue/fw/fw_0x4196.py](internalblue/fw/fw_0x4196.py)
- [internalblue/fw/fw_0x420e_iphone.py](internalblue/fw/fw_0x420e_iphone.py)
- [internalblue/fw/fw_0x422a.py](internalblue/fw/fw_0x422a.py)
- [internalblue/fw/fw_0x6103.py](internalblue/fw/fw_0x6103.py)
- [internalblue/fw/fw_0x6109.py](internalblue/fw/fw_0x6109.py)
- [internalblue/fw/fw_0x617e.py](internalblue/fw/fw_0x617e.py)
- [internalblue/fw/fw_default.py](internalblue/fw/fw_default.py)
- [internalblue/hci.py](internalblue/hci.py)
- [internalblue/utils/__init__.py](internalblue/utils/__init__.py)

</details>



The Core Framework provides the foundational architecture and abstract interface for InternalBlue's Bluetooth experimentation and security research capabilities. This document covers the central `InternalBlue` class, its threading model, communication system, and integration points with firmware management and platform-specific implementations.

For platform-specific core implementations, see [Platform Cores](#3.2). For detailed HCI packet handling and communication protocols, see [HCI Communication](#3.3).

## Architecture Overview

The Core Framework is built around an abstract base class that defines the common interface and behavior for all InternalBlue implementations, regardless of the target platform or connection method.

### Core Framework Components

```mermaid
graph TB
    subgraph "Core Framework (core.py)"
        CORE["InternalBlue\n(Abstract Base Class)"]
        RECV["recvThread\n(_recvThreadFunc)"]
        SEND["sendThread\n(_sendThreadFunc)"]
        SENDQ["sendQueue\n(Queue[Task])"]
        CALLBACKS["registeredHciCallbacks\n(List[Callable])"]
        RECVQS["registeredHciRecvQueues\n(List[Tuple[Queue, FilterFunction]])"]
    end
    
    subgraph "Platform Implementations"
        ADB["ADBCore"]
        MACOS["macOSCore"] 
        IOS["iOSCore"]
        HCI["HCICore"]
    end
    
    subgraph "Communication Layer"
        SNOOP["s_snoop\n(HCI Snoop Socket)"]
        INJECT["s_inject\n(HCI Inject Socket)"]
    end
    
    subgraph "Firmware System"
        FW["fw\n(FirmwareDefinition)"]
        FWMGR["Firmware\n(fw.py)"]
    end
    
    subgraph "User Interface"
        CLI["InternalBlueCLI\n(cli.py)"]
    end
    
    CORE --> ADB
    CORE --> MACOS
    CORE --> IOS
    CORE --> HCI
    
    RECV --> CALLBACKS
    RECV --> RECVQS
    SEND --> SENDQ
    
    ADB --> SNOOP
    ADB --> INJECT
    
    CORE --> FW
    FW --> FWMGR
    
    CLI --> CORE
```

Sources: [internalblue/core.py:88-212](), [internalblue/cli.py:124-258](), [internalblue/adbcore.py:25-48]()

### Threading Architecture

```mermaid
graph LR
    subgraph "Main Thread"
        MAIN["Main Application\n(CLI/Scripts)"]
        CORE["InternalBlue Core"]
    end
    
    subgraph "Send Thread"
        SENDTH["_sendThreadFunc"]
        SENDQ["sendQueue\nQueue[Task]"]
    end
    
    subgraph "Receive Thread" 
        RECVTH["_recvThreadFunc"]
        PARSER["HCI Packet Parser"]
    end
    
    subgraph "Communication"
        SINJECT["s_inject Socket"]
        SSNOOP["s_snoop Socket"]
    end
    
    MAIN --> CORE
    CORE --> SENDQ
    SENDTH --> SENDQ
    SENDTH --> SINJECT
    
    SSNOOP --> RECVTH
    RECVTH --> PARSER
    PARSER --> CORE
    
    SENDTH -.->|"Response Handling"| RECVTH
```

Sources: [internalblue/core.py:160-166](), [internalblue/core.py:283-411](), [internalblue/core.py:278-281]()

## InternalBlue Base Class

The `InternalBlue` class serves as the abstract foundation for all platform-specific implementations, defining the core interface and common functionality.

### Class Structure and Initialization

| Component | Type | Purpose |
|-----------|------|---------|
| `fw` | `FirmwareDefinition` | Chip-specific firmware configuration |
| `sendQueue` | `Queue[Task]` | Command/packet transmission queue |
| `recvThread` | `Thread` | HCI packet reception thread |
| `sendThread` | `Thread` | HCI packet transmission thread | 
| `registeredHciCallbacks` | `List[Callable]` | Event callback functions |
| `registeredHciRecvQueues` | `List[Tuple[Queue, FilterFunction]]` | Filtered packet queues |
| `s_inject` | `socket.socket` | HCI command injection socket |
| `s_snoop` | `socket.socket` | HCI packet snoop socket |

Sources: [internalblue/core.py:107-212]()

### Key Methods and Interfaces

```mermaid
graph TB
    subgraph "Connection Management"
        CONNECT["connect()"]
        SHUTDOWN["shutdown()"]
        LOCALCONN["local_connect()\n(Abstract)"]
    end
    
    subgraph "Communication Interface"
        SENDHCI["sendHciCommand()"]
        REGHCI["registerHciCallback()"]
        REGQUEUE["registerHciRecvQueue()"]
    end
    
    subgraph "Memory Operations"
        READMEM["readMem()"]
        WRITEMEM["writeMem()"]
        READMEMALIGN["readMemAligned()"]
    end
    
    subgraph "Firmware Interface" 
        INITFW["initialize_fimware()"]
        PATCHROM["patchRom()"]
        LAUNCHRAM["launchRam()"]
    end
    
    subgraph "Debugging Tools"
        ADDTP["addTracepoint()"]
        DELETETP["deleteTracepoint()"]
        ENABLEDIAG["enableBroadcomDiagnosticLogging()"]
    end
    
    CONNECT --> LOCALCONN
    CONNECT --> INITFW
    
    SENDHCI --> SENDQUEUE["sendQueue"]
    REGHCI --> CALLBACKS["registeredHciCallbacks"]
    REGQUEUE --> RECVQUEUES["registeredHciRecvQueues"]
```

Sources: [internalblue/core.py:665-705](), [internalblue/core.py:852-876](), [internalblue/core.py:786-850]()

## Threading and Communication Model

### Send Thread Operation

The send thread processes outgoing HCI commands and handles response correlation through a task-based system.

```mermaid
sequenceDiagram
    participant User
    participant Core as "InternalBlue Core"
    participant SendQ as "sendQueue"
    participant SendTh as "_sendThreadFunc"
    participant Socket as "s_inject"
    participant RecvTh as "_recvThreadFunc"
    
    User->>Core: sendHciCommand(opcode, data)
    Core->>SendQ: put(Task(h4type, data, queue, filter))
    SendTh->>SendQ: get(Task)
    SendTh->>Socket: send(packet)
    
    alt Response Expected
        SendTh->>Core: registerHciRecvQueue(response_queue, filter)
        RecvTh->>Core: packet received
        Core->>SendTh: put(response) via response_queue
        SendTh->>User: return response
    end
```

Sources: [internalblue/core.py:283-411](), [internalblue/core.py:852-909]()

### Receive Thread and Callback System

The receive thread processes incoming HCI packets and distributes them to registered callbacks and queues based on filter functions.

| Component | Purpose | Filter Capability |
|-----------|---------|-------------------|
| `registeredHciCallbacks` | Direct function callbacks | No filtering |
| `registeredHciRecvQueues` | Queue-based delivery | Optional `FilterFunction` |
| Response correlation | Command-response matching | Opcode-based filtering |

Sources: [internalblue/core.py:178-191](), [internalblue/core.py:817-850]()

## Firmware Integration

The Core Framework integrates with the firmware management system to provide chip-specific functionality and memory layouts.

### Firmware Initialization Flow

```mermaid
graph TD
    CONNECT["connect()"] --> INITFW["initialize_fimware()"]
    INITFW --> READVER["sendHciCommand(Read_Local_Version_Information)"]
    READVER --> CHECKVENDOR["Check Vendor ID\n(0x000F=Broadcom, 0x0131=Cypress)"]
    CHECKVENDOR --> GETSUBVER["Extract LMP Subversion"]
    GETSUBVER --> LOADFW["Firmware(subversion, iOS).firmware"]
    LOADFW --> ENABLEDIAG["enableBroadcomDiagnosticLogging()"]
    ENABLEDIAG --> READY["Framework Ready"]
```

Sources: [internalblue/core.py:711-751]()

### Memory Operations Interface

The framework provides standardized memory access methods that are implemented by platform-specific cores:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `readMem(address, length)` | Standard memory read | Platform-specific via VSC commands |
| `writeMem(address, data)` | Standard memory write | Platform-specific via VSC commands |
| `readMemAligned(address, length)` | 4-byte aligned reads | Assembly snippet injection |
| `patchRom(address, data)` | Runtime code patching | Patchram system |

Sources: [internalblue/core.py:1055-1200](), [internalblue/core.py:1310-1400]()

## Tracepoint and Debugging System

The Core Framework includes an advanced tracepoint system for runtime debugging and analysis.

### Tracepoint Architecture

```mermaid
graph TB
    subgraph "Tracepoint Management"
        ADDTP["addTracepoint(address)"]
        TPLIST["tracepoints\n[(address, hook_address)]"]
        TPASM["Tracepoint ASM\n(TRACEPOINT_HOOK_ASM)"]
    end
    
    subgraph "Runtime Execution"
        ORIGINAL["Original Code Address"]
        HOOK["Hook Code\n(Stage 1)"]
        BODY["Tracepoint Body\n(Stage 2)"]
    end
    
    subgraph "Data Collection"
        REGISTERS["Register Capture"]
        RAMDUMP["RAM Dump"]
        HCIEVENT["HCI Event Transmission"]
    end
    
    ADDTP --> TPLIST
    ADDTP --> TPASM
    TPASM --> HOOK
    ORIGINAL -.->|"Branch Patch"| HOOK
    HOOK --> BODY
    BODY --> REGISTERS
    BODY --> RAMDUMP
    BODY --> HCIEVENT
```

Sources: [internalblue/core.py:501-623](), [internalblue/core.py:413-500]()

## Platform Integration Points

The Core Framework defines abstract methods that platform-specific implementations must provide:

### Abstract Methods

| Method | Purpose | Platform Examples |
|--------|---------|-------------------|
| `device_list()` | Enumerate available devices | ADB devices, HCI interfaces, iOS devices |
| `local_connect()` | Establish platform connection | ADB port forwarding, HCI sockets, iOS usbmux |
| `_recvThreadFunc()` | Platform-specific packet reception | Btsnoop parsing, HCI socket reads |

Sources: [internalblue/core.py:661-663](), [internalblue/core.py:707-709](), [internalblue/core.py:278-281]()

### Connection State Management

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: connect()
    Connecting --> Connected: local_connect() && initialize_fimware()
    Connecting --> Disconnected: Connection Failed
    Connected --> Disconnected: shutdown()
    Connected --> Connected: Normal Operation
    
    state Connected {
        [*] --> ThreadsStarted
        ThreadsStarted --> FirmwareInitialized
        FirmwareInitialized --> Ready
    }
```

Sources: [internalblue/core.py:665-705](), [internalblue/core.py:753-784]()

The Core Framework provides a robust, extensible foundation that abstracts platform differences while maintaining the full power of the underlying Bluetooth stack for security research and experimentation.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/adbcore.py](internalblue/adbcore.py)
- [internalblue/cli.py](internalblue/cli.py)
- [internalblue/core.py](internalblue/core.py)
- [internalblue/hci.py](internalblue/hci.py)
- [internalblue/utils/__init__.py](internalblue/utils/__init__.py)

</details>



This document provides a technical overview of the InternalBlue framework's core architecture, including its threading model, platform abstraction layer, and communication subsystems. InternalBlue is a Bluetooth experimentation and security research framework that enables low-level interaction with Broadcom Bluetooth firmware across multiple platforms.

For information about specific platform implementations and setup procedures, see [Platform Cores](#3.2). For details about HCI communication protocols and command-line interface, see [HCI Communication](#3.3).

## Core Framework Design

The InternalBlue architecture follows a layered design with platform-specific implementations inheriting from a common abstract base class. The framework uses a multi-threaded producer-consumer pattern for handling bidirectional HCI communication.

### Class Hierarchy and Relationships

```mermaid
classDiagram
    class InternalBlue {
        <<abstract>>
        +logger
        +fw: FirmwareDefinition
        +s_inject: socket
        +s_snoop: socket
        +sendQueue: Queue
        +registeredHciCallbacks: List
        +registeredHciRecvQueues: List
        +connect() bool
        +shutdown() None
        +sendHciCommand() bytes
        +_recvThreadFunc()* None
        +_sendThreadFunc() None
    }
    
    class ADBCore {
        +serial: bool
        +hciport: int
        +client: AdbClient
        +device_list() List
        +local_connect() bool
        +_setupSockets() bool
        +_setupSerialSu() bool
    }
    
    class HCICore {
        +interface: str
        +device_list() List
        +local_connect() bool
    }
    
    class macOSCore {
        +device_list() List
        +local_connect() bool
    }
    
    class iOSCore {
        +device_list() List
        +local_connect() bool
    }
    
    class InternalBlueCLI {
        +internalblue: InternalBlue
        +memory_image: bytes
        +do_hexdump()
        +do_writemem()
        +do_monitor()
    }
    
    InternalBlue <|-- ADBCore
    InternalBlue <|-- HCICore
    InternalBlue <|-- macOSCore
    InternalBlue <|-- iOSCore
    InternalBlue <-- InternalBlueCLI : uses
```

Sources: [internalblue/core.py:88](), [internalblue/adbcore.py:25](), [internalblue/cli.py:124]()

### Threading Architecture and Communication Flow

The framework implements a dual-threaded communication model where send and receive operations are handled by separate threads communicating through queues and callbacks.

```mermaid
graph TB
    subgraph "Main Thread"
        CLI["InternalBlueCLI"]
        API["Python API"]
    end
    
    subgraph "Core Framework"
        SEND_QUEUE["sendQueue<br/>Queue[Task]"]
        RECV_CALLBACKS["registeredHciCallbacks<br/>List[Callable]"]
        RECV_QUEUES["registeredHciRecvQueues<br/>List[Tuple[Queue, FilterFunction]]"]
    end
    
    subgraph "Send Thread"
        SEND_FUNC["_sendThreadFunc()"]
        S_INJECT["s_inject<br/>Socket"]
    end
    
    subgraph "Receive Thread"  
        RECV_FUNC["_recvThreadFunc()"]
        S_SNOOP["s_snoop<br/>Socket"]
    end
    
    subgraph "Target Device"
        HCI_INJECT["HCI Inject Port<br/>8873"]
        HCI_SNOOP["HCI Snoop Port<br/>8872"]
    end
    
    CLI --> SEND_QUEUE
    API --> SEND_QUEUE
    
    SEND_QUEUE --> SEND_FUNC
    SEND_FUNC --> S_INJECT
    S_INJECT --> HCI_INJECT
    
    HCI_SNOOP --> S_SNOOP
    S_SNOOP --> RECV_FUNC
    RECV_FUNC --> RECV_CALLBACKS
    RECV_FUNC --> RECV_QUEUES
    
    RECV_CALLBACKS --> CLI
    RECV_QUEUES --> API
```

Sources: [internalblue/core.py:158-192](), [internalblue/core.py:283-411](), [internalblue/adbcore.py:162-274]()

## Platform Abstraction Layer

InternalBlue abstracts platform-specific Bluetooth communication through concrete implementations of the abstract `InternalBlue` class. Each platform core handles connection establishment and low-level transport specifics.

### Platform Transport Methods

```mermaid
graph LR
    subgraph "Platform Cores"
        ADB["ADBCore<br/>Android via ADB"]
        HCI["HCICore<br/>Linux BlueZ"]
        MACOS["macOSCore<br/>IOBluetooth Framework"]
        IOS["iOSCore<br/>USB Multiplexing"]
    end
    
    subgraph "Transport Methods"
        ADB_TRANSPORT["ADB Port Forwarding<br/>tcp:8872/8873"]
        HCI_TRANSPORT["HCI Sockets<br/>AF_BLUETOOTH"]
        MACOS_TRANSPORT["IOBluetooth APIs<br/>Private Framework"]
        IOS_TRANSPORT["usbmuxd<br/>PCIe Interface"]
    end
    
    subgraph "Target Devices"
        ANDROID["Android Devices<br/>Root Required"]
        LINUX["Linux Systems<br/>Embedded Boards"]
        MAC["MacBook<br/>Internal BT"]
        IPHONE["iPhone/iPad<br/>Jailbreak Required"]
    end
    
    ADB --> ADB_TRANSPORT
    HCI --> HCI_TRANSPORT  
    MACOS --> MACOS_TRANSPORT
    IOS --> IOS_TRANSPORT
    
    ADB_TRANSPORT --> ANDROID
    HCI_TRANSPORT --> LINUX
    MACOS_TRANSPORT --> MAC
    IOS_TRANSPORT --> IPHONE
```

Sources: [internalblue/adbcore.py:94-123](), [internalblue/cli.py:296-320]()

## HCI Communication System

The framework handles Host Controller Interface (HCI) communication through a comprehensive packet parsing and command system. All HCI operations are routed through a centralized command interface with response handling.

### HCI Packet Types and Processing

```mermaid
graph TB
    subgraph "HCI Packet Types"
        HCI_CMD["HCI_CMD<br/>0x01"]
        ACL_DATA["ACL_DATA<br/>0x02"]
        SCO_DATA["SCO_DATA<br/>0x03"]
        HCI_EVT["HCI_EVT<br/>0x04"]
        BCM_DIAG["BCM_DIAG<br/>0x07"]
    end
    
    subgraph "Packet Classes"
        HCI_CMD_CLASS["HCI_Cmd<br/>opcode, length, data"]
        HCI_ACL_CLASS["HCI_Acl<br/>handle, bp, bc, data"]
        HCI_SCO_CLASS["HCI_Sco<br/>handle, ps, data"]
        HCI_EVENT_CLASS["HCI_Event<br/>event_code, data"]
        HCI_DIAG_CLASS["HCI_Diag<br/>opcode, data"]
    end
    
    subgraph "Processing Functions"
        PARSE_FUNC["parse_hci_packet()"]
        FROM_DATA["from_data()"]
        GET_RAW["getRaw()"]
    end
    
    HCI_CMD --> HCI_CMD_CLASS
    ACL_DATA --> HCI_ACL_CLASS
    SCO_DATA --> HCI_SCO_CLASS
    HCI_EVT --> HCI_EVENT_CLASS
    BCM_DIAG --> HCI_DIAG_CLASS
    
    PARSE_FUNC --> FROM_DATA
    FROM_DATA --> GET_RAW
```

Sources: [internalblue/hci.py:580-615](), [internalblue/hci.py:617-645](), [internalblue/hci.py:951-952]()

### Command and Response Handling

The framework implements a sophisticated command-response matching system using filter functions and queues to correlate HCI commands with their corresponding events.

```mermaid
sequenceDiagram
    participant CLI as "CLI/API"
    participant Core as "InternalBlue Core"
    participant SendThread as "Send Thread"
    participant RecvThread as "Recv Thread"
    participant Device as "BT Device"
    
    CLI->>Core: sendHciCommand(opcode, data)
    Core->>Core: Create Task(h4type, payload, queue, filter)
    Core->>SendThread: Put Task in sendQueue
    
    Core->>RecvThread: Register response queue with filter
    
    SendThread->>Device: Send HCI Command
    Device->>RecvThread: HCI Event Response
    
    RecvThread->>RecvThread: Apply filter function
    RecvThread->>Core: Put response in queue
    Core->>CLI: Return response data
```

Sources: [internalblue/core.py:852-909](), [internalblue/core.py:373-409]()

## Firmware and Device Management

InternalBlue includes a comprehensive firmware management system that automatically detects Broadcom chip types and loads appropriate firmware definitions for memory layouts, tracing capabilities, and vendor-specific commands.

### Firmware Detection and Loading

```mermaid
graph LR
    subgraph "Initialization"
        VERSION_CMD["Read_Local_Version_Information"]
        VENDOR_CHECK["Vendor ID Check<br/>0x000F (Broadcom)<br/>0x0131 (Cypress)"]
        SUBVERSION["LMP Subversion<br/>Chip Identification"]
    end
    
    subgraph "Firmware System"
        FW_LOADER["Firmware()<br/>fw/fw.py"]
        FW_DEFS["Firmware Definitions<br/>fw_*.py files"]
        FW_INSTANCE["fw: FirmwareDefinition"]
    end
    
    subgraph "Chip Support"
        BCM4375["BCM4375<br/>Samsung Devices"]
        BCM20703["BCM20703<br/>Apple Devices"]
        CYW20735["CYW20735<br/>Eval Boards"]
        OTHER["Other Broadcom<br/>Variants"]
    end
    
    VERSION_CMD --> VENDOR_CHECK
    VENDOR_CHECK --> SUBVERSION
    SUBVERSION --> FW_LOADER
    
    FW_LOADER --> FW_DEFS
    FW_DEFS --> FW_INSTANCE
    
    FW_INSTANCE --> BCM4375
    FW_INSTANCE --> BCM20703
    FW_INSTANCE --> CYW20735
    FW_INSTANCE --> OTHER
```

Sources: [internalblue/core.py:711-751](), [internalblue/core.py:44-46]()

## Memory and Debugging System

The framework provides extensive memory access and debugging capabilities, including memory reading/writing, firmware patching, and tracepoint management for runtime analysis.

### Memory Management Operations

| Operation | Method | Description |
|-----------|--------|-------------|
| Memory Read | `readMem()` | Read arbitrary memory regions |
| Memory Write | `writeMem()` | Write data to memory addresses |
| ROM Patching | `patchRom()` | Runtime firmware patching |
| Tracepoints | `addTracepoint()` | Execution monitoring |
| Stack Dumps | `StackDumpReceiver` | Crash analysis |

Sources: [internalblue/core.py:502-623](), [internalblue/hci.py:955-1231]()

## Queue and Callback Management

InternalBlue implements a flexible event handling system using both callback functions and queues for different use cases. This allows multiple consumers to process HCI events simultaneously.

### Event Distribution System

```mermaid
graph TB
    subgraph "Incoming HCI Events"
        RECV_THREAD["_recvThreadFunc()"]
        HCI_RECORD["HCI Record<br/>(packet, length, flags, timestamp)"]
    end
    
    subgraph "Distribution Mechanisms"
        CALLBACKS["registeredHciCallbacks<br/>Immediate Processing"]
        QUEUES["registeredHciRecvQueues<br/>Buffered Processing"]
    end
    
    subgraph "Consumers"
        STACK_DUMP["StackDumpReceiver"]
        CLI_MONITOR["CLI Monitor"]
        TRACE_HANDLER["Tracepoint Handler"]
        USER_CALLBACKS["User Callbacks"]
        RESPONSE_QUEUES["Command Response Queues"]
    end
    
    RECV_THREAD --> HCI_RECORD
    HCI_RECORD --> CALLBACKS
    HCI_RECORD --> QUEUES
    
    CALLBACKS --> STACK_DUMP
    CALLBACKS --> TRACE_HANDLER
    CALLBACKS --> USER_CALLBACKS
    
    QUEUES --> CLI_MONITOR
    QUEUES --> RESPONSE_QUEUES
```

Sources: [internalblue/core.py:177-191](), [internalblue/core.py:786-850]()

---

# Page: Platform Cores

# Platform Cores

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/hcicore.py](internalblue/hcicore.py)
- [internalblue/ioscore.py](internalblue/ioscore.py)
- [internalblue/macoscore.py](internalblue/macoscore.py)
- [internalblue/objects/connection_information.py](internalblue/objects/connection_information.py)
- [internalblue/usbmux.py](internalblue/usbmux.py)

</details>



The Platform Cores provide platform-specific implementations of the InternalBlue framework for different operating systems and connection methods. Each platform core inherits from the base `InternalBlue` class and implements the necessary transport layer abstractions to communicate with Bluetooth controllers on specific platforms.

For information about the overall framework architecture, see [Architecture Overview](#3.1). For details about HCI communication protocols, see [HCI Communication](#3.3).

## Core Architecture

The platform cores implement a common interface while providing platform-specific connection and communication mechanisms. Each core handles device discovery, connection establishment, and HCI packet transmission/reception according to the capabilities and requirements of its target platform.

```mermaid
classDiagram
    class InternalBlue {
        +device_list()
        +local_connect()
        +shutdown()
        +registerHciRecvQueue()
        +sendHciCommand()
        #_setupSockets()
        #_teardownSockets()
        #_recvThreadFunc()
    }
    
    class macOSCore {
        -iobe: IOBE
        -s_snoop: socket
        -s_inject: socket
        -hciport: int
        +device_list()
        +local_connect()
        #_setupSockets()
        #_recvThreadFunc()
        #_sendThreadFunc()
    }
    
    class iOSCore {
        -mux: USBMux
        -buffer: bytes
        -muxconnecterror: bool
        +device_list()
        +local_connect()
        +sendH4()
        #_setupSockets()
        #_getLatestH4Blob()
    }
    
    class HCICore {
        -user_channel: bool
        -btsnooplog_file_lock: Lock
        +device_list()
        +local_connect()
        +getHciDeviceList()
        +bringHciDeviceUp()
        #_setupSockets()
        #_setupSocketsUserChannel()
    }
    
    InternalBlue <|-- macOSCore
    InternalBlue <|-- iOSCore
    InternalBlue <|-- HCICore
```

**Platform Core Class Hierarchy**

Sources: [internalblue/macoscore.py:25-55](), [internalblue/ioscore.py:18-40](), [internalblue/hcicore.py:57-78]()

## Platform-Specific Implementations

### macOSCore

The `macOSCore` class provides support for macOS systems using the IOBluetoothExtended framework. It establishes UDP socket communication between the Python framework and a native macOS framework component.

```mermaid
flowchart TD
    Start["macOSCore.__init__()"] --> DeviceList["device_list()"]
    DeviceList --> Connect["local_connect()"]
    Connect --> SetupSockets["_setupSockets()"]
    
    SetupSockets --> RandomPort["Generate random port (60000-65535)"]
    RandomPort --> CreateSnoop["Create s_snoop UDP socket"]
    CreateSnoop --> CreateInject["Create s_inject UDP socket"]
    CreateInject --> InitIOBE["Initialize IOBE framework"]
    
    InitIOBE --> RecvThread["Start _recvThreadFunc()"]
    InitIOBE --> SendThread["Start _sendThreadFunc()"]
    
    RecvThread --> ReceiveUDP["Receive from s_snoop"]
    ReceiveUDP --> ParseHCI["Parse HCI packet"]
    ParseHCI --> QueueRecord["Queue to registeredHciRecvQueues"]
    
    SendThread --> GetTask["Get task from sendQueue"]
    GetTask --> PrependH4["Prepend H4 type + length"]
    PrependH4 --> SendUDP["Send to s_inject"]
```

**macOSCore Connection Flow**

Key characteristics:
- Uses random UDP ports for communication (`self.hciport`)
- Integrates with IOBluetoothExtended framework via Objective-C bridge
- Implements separate receive and send threads
- Supports Wireshark integration via loopback interface

Sources: [internalblue/macoscore.py:74-113](), [internalblue/macoscore.py:162-226]()

### iOSCore

The `iOSCore` class connects to iOS devices through USB multiplexing (usbmuxd) and the internalblued daemon running on the iOS device.

```mermaid
flowchart TD
    Start["iOSCore.__init__()"] --> InitMux["Initialize USBMux"]
    InitMux --> DeviceList["device_list()"]
    DeviceList --> ProcessDevices["Process connected devices (8 iterations)"]
    
    ProcessDevices --> Connect["local_connect()"]
    Connect --> SetupSockets["_setupSockets()"]
    
    SetupSockets --> ConnectMux["mux.connect(device, 1234)"]
    ConnectMux --> SetTimeout["Set socket timeout (0.5s)"]
    SetTimeout --> SharedSocket["s_snoop = s_inject"]
    
    SharedSocket --> RecvThread["Start _recvThreadFunc()"]
    RecvThread --> ReceiveData["Receive raw data"]
    ReceiveData --> BufferData["Buffer in self.buffer"]
    BufferData --> ParseH4["_getLatestH4Blob()"]
    ParseH4 --> ExtractPacket["Extract complete H4 packet"]
    ExtractPacket --> ParseHCI["Parse HCI packet"]
```

**iOSCore Connection Flow**

Key characteristics:
- Uses USB multiplexing protocol for device communication
- Requires internalblued daemon on iOS device
- Implements H4 packet buffering and parsing
- Single socket for both send and receive operations

Sources: [internalblue/ioscore.py:102-142](), [internalblue/ioscore.py:144-192]()

### HCICore

The `HCICore` class provides direct access to Linux HCI devices through BlueZ, supporting both standard HCI sockets and HCI User Channel mode.

```mermaid
flowchart TD
    Start["HCICore.__init__()"] --> DeviceList["device_list()"]
    DeviceList --> GetDevices["getHciDeviceList()"]
    GetDevices --> IoCtl["ioctl(HCIGETDEVLIST/HCIGETDEVINFO)"]
    
    IoCtl --> Connect["local_connect()"]
    Connect --> CheckUserChannel{"user_channel?"}
    
    CheckUserChannel -->|true| SetupUserChannel["_setupSocketsUserChannel()"]
    CheckUserChannel -->|false| SetupStandard["_setupSockets()"]
    
    SetupStandard --> CheckDeviceUp["Check device UP status"]
    CheckDeviceUp --> BringUp["bringHciDeviceUp() if needed"]
    BringUp --> CreateSocket["Create AF_BLUETOOTH socket"]
    CreateSocket --> SetOptions["Set HCI socket options"]
    SetOptions --> BindSocket["Bind to HCI device"]
    
    SetupUserChannel --> CreateRawSocket["Create raw socket with ctypes"]
    CreateRawSocket --> BindUserChannel["Bind to HCI_USER_CHANNEL"]
    
    BindSocket --> RecvThread["Start _recvThreadFunc()"]
    BindUserChannel --> RecvThread
    RecvThread --> ReceiveHCI["Receive HCI packets"]
    ReceiveHCI --> WriteBtsnoop["Write to btsnoop log"]
```

**HCICore Connection Flow**

Key characteristics:
- Direct access to Linux HCI devices via BlueZ
- Supports both standard HCI sockets and User Channel mode
- Implements btsnoop logging functionality
- Can bring HCI devices up/down with root privileges

Sources: [internalblue/hcicore.py:182-230](), [internalblue/hcicore.py:355-410](), [internalblue/hcicore.py:412-451]()

## Common Interface Methods

All platform cores implement a standardized interface inherited from the base `InternalBlue` class:

| Method | Purpose | Platform-Specific Behavior |
|--------|---------|---------------------------|
| `device_list()` | Enumerate available devices | macOS: Single "mac" device<br/>iOS: USB-connected devices<br/>Linux: HCI devices via ioctl |
| `local_connect()` | Establish connection | Platform-specific socket setup |
| `_setupSockets()` | Initialize communication | UDP (macOS), USB mux (iOS), HCI socket (Linux) |
| `_recvThreadFunc()` | Handle incoming packets | All parse HCI packets, different transport layers |
| `_teardownSockets()` | Cleanup resources | Close platform-specific sockets |

### Device Discovery

Each platform implements device discovery differently:

```mermaid
flowchart LR
    subgraph "macOSCore"
        MacDevice["Single 'mac' device<br/>Built-in Bluetooth"]
    end
    
    subgraph "iOSCore" 
        USBMux["USBMux.devices"] --> ProcessLoop["Process 8 iterations"]
        ProcessLoop --> iOSDevices["iOS devices via USB"]
    end
    
    subgraph "HCICore"
        Ioctl["ioctl(HCIGETDEVLIST)"] --> DevInfo["ioctl(HCIGETDEVINFO)"]
        DevInfo --> HCIDevices["HCI devices (hci0, hci1, ...)"]
    end
```

**Platform-Specific Device Discovery**

Sources: [internalblue/macoscore.py:57-72](), [internalblue/ioscore.py:42-78](), [internalblue/hcicore.py:79-156]()

## Transport Layer Abstractions

Each platform core abstracts the underlying transport mechanism:

### Socket Management

- **macOSCore**: UDP sockets (`s_snoop`, `s_inject`) with IOBluetoothExtended bridge
- **iOSCore**: Single TCP socket via USB multiplexing 
- **HCICore**: Raw Bluetooth sockets (AF_BLUETOOTH) with optional User Channel

### Data Flow Patterns

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Core as "Platform Core"
    participant Transport as "Transport Layer"
    participant Device as "Bluetooth Device"
    
    App->>Core: sendHciCommand()
    Core->>Core: Queue in sendQueue
    Core->>Transport: Platform-specific send
    Transport->>Device: HCI packet
    
    Device->>Transport: HCI response
    Transport->>Core: _recvThreadFunc()
    Core->>Core: Parse & queue
    Core->>App: Callback/queue delivery
```

**Generic HCI Communication Flow**

The threading model is consistent across platforms, with dedicated receive threads and optional send threads handling the platform-specific transport details.

Sources: [internalblue/macoscore.py:115-160](), [internalblue/ioscore.py:194-250](), [internalblue/hcicore.py:252-341]()

---

# Page: HCI Communication

# HCI Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/adbcore.py](internalblue/adbcore.py)
- [internalblue/cli.py](internalblue/cli.py)
- [internalblue/core.py](internalblue/core.py)
- [internalblue/hci.py](internalblue/hci.py)
- [internalblue/utils/__init__.py](internalblue/utils/__init__.py)

</details>



This document covers the Host Controller Interface (HCI) communication layer in InternalBlue, including packet handling, command/response mechanisms, and the threading architecture that enables real-time interaction with Bluetooth controllers. For information about platform-specific transport layers, see [Platform Cores](#3.2). For CLI command implementations that use HCI communication, see [Command Line Interface](#3.3).

## HCI Packet Structure and Types

InternalBlue implements the complete HCI packet structure as defined in the Bluetooth specification, with additional support for Broadcom vendor-specific extensions.

### Packet Type Hierarchy

```mermaid
graph TD
    HCI["HCI Base Class"] --> HCI_Cmd["HCI_Cmd<br/>Commands to Controller"]
    HCI --> HCI_Event["HCI_Event<br/>Events from Controller"] 
    HCI --> HCI_Acl["HCI_Acl<br/>ACL Data Packets"]
    HCI --> HCI_Sco["HCI_Sco<br/>SCO Data Packets"]
    HCI --> HCI_Diag["HCI_Diag<br/>Broadcom Diagnostics"]
    
    HCI_Cmd --> VSC["Vendor Specific Commands<br/>0xFC00-0xFE00"]
    HCI_Cmd --> Standard["Standard HCI Commands<br/>0x0400-0x2000"]
    
    HCI_Event --> VSE["Vendor Specific Events<br/>0xFF"]
    HCI_Event --> StandardEvents["Standard Events<br/>0x01-0x57"]
```

**UART Transport Types**
- `HCI_CMD` (0x01): Commands sent to controller
- `ACL_DATA` (0x02): Asynchronous Connection-Less data
- `SCO_DATA` (0x03): Synchronous Connection-Oriented data  
- `HCI_EVT` (0x04): Events received from controller
- `BCM_DIAG` (0x07): Broadcom diagnostic messages

Sources: [internalblue/hci.py:580-599]()

### Command Structure

The `HCI_COMND` enum defines over 500 HCI commands including standard Bluetooth commands and Broadcom vendor-specific commands (VSCs):

| Command Range | Purpose | Examples |
|---------------|---------|----------|
| 0x0401-0x045F | Link Control | `Create_Connection`, `Disconnect` |
| 0x0801-0x081F | Link Policy | `Hold_Mode`, `Sniff_Mode` |
| 0x0C01-0x0C81 | Controller & Baseband | `Reset`, `Set_Event_Mask` |
| 0x1001-0x100B | Informational | `Read_Local_Version_Information` |
| 0x2001-0x2021 | LE Controller | `LE_Set_Advertising_Parameters` |
| 0xFC00-0xFE00 | Vendor Specific | `VSC_Write_RAM`, `VSC_Read_RAM` |

Sources: [internalblue/hci.py:41-577]()

## Core Communication Architecture

### Threading Model

InternalBlue uses a dual-thread architecture for HCI communication to ensure non-blocking operation:

```mermaid
graph LR
    subgraph "User Space"
        CLI["CLI Commands"]
        API["Python API"]
        Scripts["User Scripts"]
    end
    
    subgraph "InternalBlue Core"
        SendQueue["sendQueue<br/>queue2k.Queue"]
        CallbackRegistry["registeredHciCallbacks<br/>List[Callable]"]
        RecvQueues["registeredHciRecvQueues<br/>List[Tuple[Queue, Filter]]"]
    end
    
    subgraph "Communication Threads"
        SendThread["_sendThreadFunc()<br/>Send Thread"]
        RecvThread["_recvThreadFunc()<br/>Receive Thread"]
    end
    
    subgraph "Transport Layer"
        SocketInject["s_inject<br/>Command Socket"]
        SocketSnoop["s_snoop<br/>Event Socket"]
    end
    
    CLI --> SendQueue
    API --> SendQueue
    Scripts --> SendQueue
    
    SendQueue --> SendThread
    SendThread --> SocketInject
    
    SocketSnoop --> RecvThread
    RecvThread --> CallbackRegistry
    RecvThread --> RecvQueues
    
    CallbackRegistry --> Scripts
    RecvQueues --> API
```

**Send Thread Responsibilities:**
- Polls `sendQueue` for outgoing commands
- Handles command-response correlation
- Manages timeouts and error handling
- Supports platform-specific packet formatting

**Receive Thread Responsibilities:**  
- Continuous monitoring of incoming HCI events
- Packet parsing and validation
- Distribution to registered callbacks and queues
- Stack dump detection and handling

Sources: [internalblue/core.py:283-411](), [internalblue/core.py:160-191]()

### Command Transmission Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Core as "InternalBlue Core"
    participant SendQ as "sendQueue"
    participant SendT as "Send Thread"
    participant Socket as "HCI Socket"
    participant RecvT as "Recv Thread"
    
    User->>Core: sendHciCommand(opcode, data)
    Core->>Core: Create filter function
    Core->>SendQ: Put task (h4type, payload, responseQueue, filter)
    SendT->>SendQ: Get task (blocking)
    SendT->>Core: registerHciRecvQueue(responseQueue, filter)
    SendT->>Socket: Send command packet
    Socket-->>RecvT: Receive response event
    RecvT->>RecvT: Parse HCI packet
    RecvT->>RecvT: Check filter function
    RecvT->>SendT: Put response in responseQueue
    SendT->>Core: unregisterHciRecvQueue(responseQueue)
    SendT->>User: Return response data
```

Sources: [internalblue/core.py:852-909](), [internalblue/core.py:283-411]()

## Platform-Specific Transport Handling

Different platforms require different packet formatting and transport mechanisms:

### ADBCore Transport

```mermaid
graph TB
    subgraph "Android Device"
        BtModule["bluetooth.default.so<br/>Modified Module"]
        BtSnoop["btsnoop Port 8872"]
        BtInject["HCI Inject Port 8873"]
    end
    
    subgraph "Host Machine"
        ADB["ADB Port Forwarding"]
        ADBCore["ADBCore"]
        Socket1["s_snoop Socket"]
        Socket2["s_inject Socket"]
    end
    
    BtSnoop --> ADB
    BtInject --> ADB
    ADB --> Socket1
    ADB --> Socket2
    Socket1 --> ADBCore
    Socket2 --> ADBCore
    
    ADBCore --> BtsnoopHeader["Btsnoop Header<br/>RFC 1761 Format"]
    ADBCore --> SerialMode["Serial Mode<br/>Rooted Devices"]
```

**ADB Packet Format:**
- Commands: `length (2 bytes) + h4type (1 byte) + payload`
- Serial mode: `h4type (1 byte) + payload` directly to UART

Sources: [internalblue/adbcore.py:276-323](), [internalblue/core.py:320-340]()

### HCICore Transport

**Direct HCI socket access on Linux:**
- Uses BlueZ HCI sockets
- Direct kernel interface
- Requires root permissions for some commands

### Platform Detection in Send Thread

The send thread adapts packet formatting based on the active core class:

```python
if self.__class__.__name__ == "ADBCore":
    # ADB transport requires length prefix
    if not self.serial:
        data = p16(len(data)) + data
    out = p8(h4type) + data
elif self.__class__.__name__ == "HCICore":
    # Direct HCI socket format
    out = p8(h4type) + data  
elif self.__class__.__name__ == "BTstackCore":
    # BTstack network header
    header = struct.pack("<HHH", packet_type, channel, length)
    out = header + data
```

Sources: [internalblue/core.py:315-372]()

## Callback and Queue Management

### HCI Callback System

InternalBlue provides two mechanisms for receiving HCI events:

**Callback Functions:**
```python
def registerHciCallback(self, callback):
    # Callback signature: callback(record) -> None
    # record = (hci_packet, orig_len, inc_len, flags, drops, timestamp)
    self.registeredHciCallbacks.append(callback)
```

**Receive Queues with Filters:**
```python
def registerHciRecvQueue(self, queue, filter_function=None):
    # Filter signature: filter_function(record) -> bool
    self.registeredHciRecvQueues.append((queue, filter_function))
```

### Built-in Callback Handlers

The framework automatically registers several internal callbacks:

- `connectionStatusCallback`: Monitors connection events
- `coexStatusCallback`: Handles coexistence status  
- `readMemoryPoolStatisticsCallback`: Memory pool monitoring
- `_tracepointHciCallbackFunction`: Tracepoint debugging
- `stackDumpReceiver.recvPacket`: Crash detection and dump handling

Sources: [internalblue/core.py:786-850](), [internalblue/core.py:205-208]()

## Command Line Interface Integration

### HCI Monitor Integration

The CLI provides Wireshark integration for real-time HCI monitoring:

```mermaid
graph LR
    subgraph "InternalBlue"
        HCIEvents["HCI Events"]
        MonitorCallback["adbhciCallback"]
    end
    
    subgraph "Wireshark Integration"
        PCAP["PCAP Format"]
        Wireshark["Wireshark Process"]
    end
    
    HCIEvents --> MonitorCallback
    MonitorCallback --> PCAP
    PCAP --> Wireshark
    
    MonitorCallback --> PCAPHeader["PCAP Global Header<br/>Magic: 2712847316<br/>Link Type: 0xC9"]
    MonitorCallback --> PacketHeader["Per-Packet Header<br/>Timestamp + Length"]
```

**Monitor Commands:**
- `monitor start`: Launch Wireshark with live HCI feed
- `monitor stop`: Stop monitoring without closing Wireshark  
- `monitor kill`: Terminate Wireshark process

Sources: [internalblue/cli.py:590-764]()

### Diagnostic Commands

The CLI exposes HCI communication through various commands:

| Command | HCI Operation | Purpose |
|---------|---------------|---------|
| `sendhcicmd` | Custom HCI command | Send arbitrary HCI commands |
| `readmem` / `hexdump` | `VSC_Read_RAM` | Memory reading |
| `writemem` | `VSC_Write_RAM` | Memory writing |
| `launchram` | `VSC_Launch_RAM` | Code execution |
| `info` | Multiple info commands | System information gathering |

### Broadcom Diagnostic Channel

InternalBlue supports the Broadcom diagnostic channel (H4 type 0x07) for low-level debugging:

**Diagnostic Message Types:**
- `0x00`: LMP Sent
- `0x01`: LMP Received  
- `0x80`: LE LLC Sent
- `0x81`: LE LLC Received

The diagnostic channel enables monitoring of Link Manager Protocol (LMP) messages and Low Energy Link Layer Control (LE LLC) packets.

Sources: [internalblue/hci.py:695-726]()

## Error Handling and Recovery

### Socket Error Recovery

The send thread implements automatic socket recovery:

```python
try:
    self.s_inject.send(out)
except socket.error as e:
    self.logger.warning("Sending failed, reestablishing connection")
    self._teardownSockets()
    self._setupSockets()
```

### Timeout Management

HCI commands use configurable timeouts (default 8 seconds for ADB transport) with automatic cleanup of response queues on timeout.

### Stack Dump Detection

The `StackDumpReceiver` class automatically detects controller crashes and saves memory dumps for analysis. It supports multiple dump formats for different devices (Nexus 5/6P, Samsung S10, evaluation boards).

Sources: [internalblue/core.py:380-394](), [internalblue/hci.py:955-1232]()

---

# Page: Firmware Management

# Firmware Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/__init__.py](internalblue/__init__.py)
- [internalblue/fw/__init__.py](internalblue/fw/__init__.py)
- [internalblue/fw/fw.py](internalblue/fw/fw.py)
- [internalblue/fw/fw_0x1111.py](internalblue/fw/fw_0x1111.py)
- [internalblue/fw/fw_0x2056.py](internalblue/fw/fw_0x2056.py)
- [internalblue/fw/fw_0x2209.py](internalblue/fw/fw_0x2209.py)
- [internalblue/fw/fw_0x220c.py](internalblue/fw/fw_0x220c.py)
- [internalblue/fw/fw_0x220e.py](internalblue/fw/fw_0x220e.py)
- [internalblue/fw/fw_0x4109.py](internalblue/fw/fw_0x4109.py)
- [internalblue/fw/fw_0x411a.py](internalblue/fw/fw_0x411a.py)
- [internalblue/fw/fw_0x4196.py](internalblue/fw/fw_0x4196.py)
- [internalblue/fw/fw_0x4208.py](internalblue/fw/fw_0x4208.py)
- [internalblue/fw/fw_0x420e.py](internalblue/fw/fw_0x420e.py)
- [internalblue/fw/fw_0x420e_iphone.py](internalblue/fw/fw_0x420e_iphone.py)
- [internalblue/fw/fw_0x422a.py](internalblue/fw/fw_0x422a.py)
- [internalblue/fw/fw_0x6103.py](internalblue/fw/fw_0x6103.py)
- [internalblue/fw/fw_0x6109.py](internalblue/fw/fw_0x6109.py)
- [internalblue/fw/fw_0x6119.py](internalblue/fw/fw_0x6119.py)
- [internalblue/fw/fw_0x617e.py](internalblue/fw/fw_0x617e.py)
- [internalblue/fw/fw_default.py](internalblue/fw/fw_default.py)

</details>



The InternalBlue firmware management system provides chip-specific configurations and memory layouts for different Broadcom Bluetooth controllers. This system automatically detects the target hardware based on LMP (Link Manager Protocol) subversion identifiers and loads appropriate firmware definitions containing memory maps, patchram configurations, and chip-specific assembly code snippets.

For information about platform-specific transport layers that communicate with these firmware configurations, see [Platform Cores](#3.2). For details on supported hardware variants, see [Supported Hardware](#4.2).

## Core Architecture

The firmware management system consists of three main components: the `Firmware` loader class, the `FirmwareDefinition` base class, and chip-specific implementations.

```mermaid
graph TB
    subgraph "Firmware Management Core"
        FW["Firmware Class<br/>fw.py:105-169"]
        FWDEF["FirmwareDefinition<br/>fw.py:52-103"]
        MEMSEC["MemorySection<br/>fw.py:37-50"]
    end
    
    subgraph "Chip-Specific Definitions"
        BCM4335["BCM4335C0<br/>fw_0x6109.py"]
        BCM4375["BCM4375B1<br/>fw_0x1111.py"]
        CYW20735["CYW20735B1<br/>fw_0x4208.py"]
        CYW20739["CYW20739B1<br/>fw_0x420e.py"]
        DEFAULT["DefaultFirmware<br/>fw_default.py"]
    end
    
    subgraph "Configuration Data"
        SECTIONS["Memory Sections<br/>ROM/RAM Layout"]
        PATCHRAM["Patchram Configuration<br/>Target/Value Tables"]
        ASSEMBLY["Assembly Snippets<br/>Tracepoints/Hooks"]
        ADDRESSES["Device Addresses<br/>BD_ADDR/Device Name"]
    end
    
    FW --> FWDEF
    FWDEF --> MEMSEC
    
    FW --> BCM4335
    FW --> BCM4375
    FW --> CYW20735
    FW --> CYW20739
    FW --> DEFAULT
    
    BCM4335 --> SECTIONS
    BCM4335 --> PATCHRAM
    BCM4335 --> ASSEMBLY
    BCM4335 --> ADDRESSES
    
    CYW20735 --> SECTIONS
    CYW20735 --> PATCHRAM
    CYW20735 --> ASSEMBLY
    CYW20735 --> ADDRESSES
```

**Sources:** [internalblue/fw/fw.py:1-169](), [internalblue/fw/fw_0x6109.py:1-406](), [internalblue/fw/fw_0x4208.py:1-245]()

## Firmware Loading Process

The `Firmware` class automatically detects and loads chip-specific configurations based on the LMP subversion identifier. The loading process follows a hierarchical fallback mechanism.

```mermaid
graph TD
    START["Firmware.__init__()"]
    VERSION_CHECK{"LMP Version<br/>Provided?"}
    PLATFORM_CHECK{"iOS Platform<br/>& Version 0x420E?"}
    IMPORT_SPECIFIC["Import fw_0x{version}.py"]
    IMPORT_IPHONE["Import fw_0x420e_iphone.py"]
    IMPORT_SUCCESS{"Import<br/>Successful?"}
    IMPORT_DEFAULT["Import fw_default.py"]
    EXTRACT_DEF["_module_to_firmware_definition()"]
    LOG_INFO["Log Firmware Name"]
    
    START --> VERSION_CHECK
    VERSION_CHECK -->|"Yes"| PLATFORM_CHECK
    VERSION_CHECK -->|"No"| IMPORT_DEFAULT
    
    PLATFORM_CHECK -->|"Yes"| IMPORT_IPHONE
    PLATFORM_CHECK -->|"No"| IMPORT_SPECIFIC
    
    IMPORT_SPECIFIC --> IMPORT_SUCCESS
    IMPORT_IPHONE --> IMPORT_SUCCESS
    
    IMPORT_SUCCESS -->|"Yes"| EXTRACT_DEF
    IMPORT_SUCCESS -->|"No"| IMPORT_DEFAULT
    
    IMPORT_DEFAULT --> EXTRACT_DEF
    EXTRACT_DEF --> LOG_INFO
```

**Sources:** [internalblue/fw/fw.py:108-151](), [internalblue/fw/fw.py:152-169]()

## Memory Section Management

Each firmware definition contains detailed memory layout information through `MemorySection` objects that specify address ranges and memory types.

| Memory Section Properties | Description | Example Values |
|---------------------------|-------------|----------------|
| `start_addr` | Starting memory address | `0x00000000`, `0x00200000` |
| `end_addr` | Ending memory address | `0x0013FFFF`, `0x00288000` |
| `is_rom` | Read-only memory flag | `True` for ROM sections |
| `is_ram` | Random access memory flag | `True` for RAM sections |

```mermaid
graph LR
    subgraph "BCM4375B1 Memory Layout"
        ROM["ROM Section<br/>0x00000000-0x0013FFFF<br/>is_rom=True"]
        PATCHES["Patch Section<br/>0x00160000-0x0017FFFF<br/>is_ram=True"]
        RAM["Main RAM<br/>0x00200000-0x00288000<br/>is_ram=True"]
        EXTENDED["Extended RAM<br/>0x00300000-0x0037FFFF<br/>is_ram=True"]
    end
    
    ROM --> PATCHES
    PATCHES --> RAM
    RAM --> EXTENDED
```

**Sources:** [internalblue/fw/fw.py:37-50](), [internalblue/fw/fw_0x1111.py:40-46](), [internalblue/fw/fw_0x4208.py:44-86]()

## Patchram Configuration

The firmware system manages patchram (patch RAM) settings that allow runtime modification of firmware behavior through memory patches.

| Patchram Parameter | Purpose | Typical Values |
|-------------------|---------|----------------|
| `PATCHRAM_TARGET_TABLE_ADDRESS` | Address of patch target table | `0x310000` |
| `PATCHRAM_ENABLED_BITMAP_ADDRESS` | Bitmap of enabled patches | `0x310404` |
| `PATCHRAM_VALUE_TABLE_ADDRESS` | Patch code storage location | `0x160000`, `0x270000` |
| `PATCHRAM_NUMBER_OF_SLOTS` | Available patch slots | `128`, `192`, `256` |
| `PATCHRAM_ALIGNED` | Memory alignment requirement | `True`/`False` |

```mermaid
graph TB
    subgraph "Patchram Architecture"
        TARGET_TABLE["Target Table<br/>PATCHRAM_TARGET_TABLE_ADDRESS<br/>Points to original code"]
        ENABLE_BITMAP["Enable Bitmap<br/>PATCHRAM_ENABLED_BITMAP_ADDRESS<br/>Controls active patches"]
        VALUE_TABLE["Value Table<br/>PATCHRAM_VALUE_TABLE_ADDRESS<br/>Contains patch code"]
    end
    
    subgraph "Patch Slot Management"
        SLOT1["Slot 0"]
        SLOT2["Slot 1"]
        SLOTN["Slot N"]
    end
    
    TARGET_TABLE --> SLOT1
    TARGET_TABLE --> SLOT2
    TARGET_TABLE --> SLOTN
    
    ENABLE_BITMAP --> SLOT1
    ENABLE_BITMAP --> SLOT2
    ENABLE_BITMAP --> SLOTN
    
    VALUE_TABLE --> SLOT1
    VALUE_TABLE --> SLOT2
    VALUE_TABLE --> SLOTN
```

**Sources:** [internalblue/fw/fw_0x6109.py:89-96](), [internalblue/fw/fw_0x4208.py:88-94](), [internalblue/fw/fw_0x420e.py:72-77]()

## Assembly Code Integration

Firmware definitions include chip-specific assembly code snippets for advanced functionality like tracepoints, LMP packet injection, and memory operations.

### Tracepoint Implementation

```mermaid
graph TD
    TRACEPOINT_HOOK["TRACEPOINT_HOOK_ASM<br/>Save registers & call body"]
    TRACEPOINT_BODY["TRACEPOINT_BODY_ASM_SNIPPET<br/>Capture state & send HCI"]
    HOOK_LOCATION["TRACEPOINT_HOOKS_LOCATION<br/>Memory address for hooks"]
    BODY_LOCATION["TRACEPOINT_BODY_ASM_LOCATION<br/>Memory address for body"]
    
    TRACEPOINT_HOOK --> TRACEPOINT_BODY
    HOOK_LOCATION --> TRACEPOINT_HOOK
    BODY_LOCATION --> TRACEPOINT_BODY
    
    subgraph "Assembly Operations"
        SAVE_REGS["push {r0-r12, lr}"]
        CALL_BODY["bl TRACEPOINT_BODY_ASM_LOCATION"]
        RESTORE_REGS["pop {r0-r12, lr}"]
        BRANCH_BACK["b original_address"]
    end
    
    TRACEPOINT_HOOK --> SAVE_REGS
    SAVE_REGS --> CALL_BODY
    CALL_BODY --> RESTORE_REGS
    RESTORE_REGS --> BRANCH_BACK
```

**Sources:** [internalblue/fw/fw_0x6109.py:266-405](), [internalblue/fw/fw_0x420e.py:87-157](), [internalblue/fw/fw_0x4208.py:173-244]()

## Chip Identification System

The firmware loader uses LMP subversion identifiers to select appropriate firmware definitions. The version encoding follows Broadcom's standard format.

| LMP Version | Chip Model | Platform Examples |
|-------------|------------|-------------------|
| `0x1111` | BCM4375B1 | Samsung S10/S20 |
| `0x2209` | BCM43430A1 | Raspberry Pi 3 |
| `0x4208` | CYW20735B1 | Evaluation boards |
| `0x420E` | CYW20739B1/BCM4347B1 | Eval boards/iPhones |
| `0x6109` | BCM4335C0 | Nexus 5, Galaxy Note 3 |
| `0x6119` | BCM4345C0 | Raspberry Pi 3+ |

The version decoding logic extracts major, minor, and patch levels:

```mermaid
graph LR
    VERSION["LMP Version<br/>0x1111 Example"]
    MAJOR["Major: version >> 13<br/>0x1111 >> 13 = 0"]
    MINOR["Minor: (version & 0xF00) >> 8<br/>(0x1111 & 0xF00) >> 8 = 1"]
    PATCH["Patch: version & 0xFF<br/>0x1111 & 0xFF = 17"]
    
    VERSION --> MAJOR
    VERSION --> MINOR
    VERSION --> PATCH
```

**Sources:** [internalblue/fw/fw.py:122-125](), [internalblue/fw/fw_0x1111.py:28-31](), [internalblue/fw/fw_0x6109.py:32-35]()

## Device Configuration Parameters

Each firmware definition provides device-specific parameters for Bluetooth operations and debugging.

### Core Device Parameters

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `DEVICE_NAME` | Device name address in memory | `0x2178B4`, `0x207F2A` |
| `BD_ADDR` | Bluetooth device address location | `0x210C2C`, `0x2026E2` |
| `FW_NAME` | Human-readable firmware identifier | `"BCM4335C0"`, `"CYW20735B1"` |

### Advanced Configuration

```mermaid
graph TB
    subgraph "Connection Management"
        CONN_LIST["CONNECTION_LIST_ADDRESS<br/>Active connection table"]
        CONN_MAX["CONNECTION_MAX<br/>Maximum connections"]
        CONN_STRUCT["CONNECTION_STRUCT_LENGTH<br/>Connection data size"]
    end
    
    subgraph "Memory Management" 
        BLOC_HEAD["BLOC_HEAD<br/>Dynamic memory pools"]
        QUEUE_HEAD["QUEUE_HEAD<br/>Message queue system"]
        QUEUE_NAMES["QUEUE_NAMES<br/>Queue identifiers"]
    end
    
    subgraph "HCI Integration"
        LAUNCH_RAM["LAUNCH_RAM<br/>Code execution address"]
        HCI_COMPLETE["HCI_EVENT_COMPLETE<br/>Event handler address"]
        ENHANCED_ADV["ENHANCED_ADV_REPORT_ADDRESS<br/>Advertisement reporting"]
    end
```

**Sources:** [internalblue/fw/fw_0x6109.py:84-87](), [internalblue/fw/fw_0x6109.py:61-82](), [internalblue/fw/fw_0x4208.py:97-106]()

---

# Page: Firmware Definitions

# Firmware Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/fw/fw.py](internalblue/fw/fw.py)
- [internalblue/fw/fw_0x1111.py](internalblue/fw/fw_0x1111.py)
- [internalblue/fw/fw_0x2056.py](internalblue/fw/fw_0x2056.py)
- [internalblue/fw/fw_0x2209.py](internalblue/fw/fw_0x2209.py)
- [internalblue/fw/fw_0x220c.py](internalblue/fw/fw_0x220c.py)
- [internalblue/fw/fw_0x4208.py](internalblue/fw/fw_0x4208.py)
- [internalblue/fw/fw_0x420e.py](internalblue/fw/fw_0x420e.py)
- [internalblue/fw/fw_0x6119.py](internalblue/fw/fw_0x6119.py)

</details>



This page documents the firmware definition system in InternalBlue, which provides chip-specific configuration data and assembly code snippets for different Broadcom and Cypress Bluetooth controllers. The firmware definition system enables InternalBlue to adapt its behavior to the specific memory layout, patchram configuration, and function addresses of different chip versions.

For information about supported hardware specifications, see [Supported Hardware](#4.2). For details about the core framework architecture, see [Architecture Overview](#3.1).

## Overview

The firmware definition system in InternalBlue provides a modular way to support different Bluetooth chip versions by encapsulating chip-specific information in dedicated Python modules. Each supported chip has its own firmware definition file that specifies memory layouts, function addresses, assembly code snippets, and other chip-specific parameters required for low-level Bluetooth operations.

The system automatically selects the appropriate firmware definition based on the LMP (Link Manager Protocol) subversion identifier reported by the target device, falling back to a default configuration for unsupported chips.

## Architecture

### Firmware Definition Loading Process

```mermaid
flowchart TD
    A["Device Connection"] --> B["LMP Subversion Query"]
    B --> C{"LMP Version Available?"}
    C -->|Yes| D["Convert to Hex String"]
    C -->|No| H["Use Default Firmware"]
    D --> E["Dynamic Import fw_<version>.py"]
    E --> F{"Import Successful?"}
    F -->|Yes| G["Extract FirmwareDefinition Class"]
    F -->|No| H
    G --> I["Initialize Firmware Object"]
    H --> I
    I --> J["Ready for Operations"]
    
    K["iOS Device Special Case"] --> L["Check version == 0x420E"]
    L --> M["Import fw_0x420e_iphone.py"]
    M --> G
```

**Sources:** [internalblue/fw/fw.py:108-151]()

### Core Classes and Relationships

```mermaid
classDiagram
    class MemorySection {
        +Address start_addr
        +Address end_addr
        +bool is_rom
        +bool is_ram
        +size() int
    }
    
    class FirmwareDefinition {
        +Address DEVICE_NAME
        +Address BD_ADDR
        +List~MemorySection~ SECTIONS
        +str TRACEPOINT_BODY_ASM_SNIPPET
        +int TRACEPOINT_HOOKS_LOCATION
        +int CONNECTION_STRUCT_LENGTH
        +str FW_NAME
        +Address PATCHRAM_VALUE_TABLE_ADDRESS
        +Address PATCHRAM_TARGET_TABLE_ADDRESS
        +Address LAUNCH_RAM
        +str SENDLMP_ASM_CODE
        +str FUZZLMP_ASM_CODE
    }
    
    class Firmware {
        +FirmwareDefinition firmware
        +int version
        +__init__(version, iOS)
        +_module_to_firmware_definition(fw) FirmwareDefinition
    }
    
    class BCM4375B1 {
        +str FW_NAME
        +Address DEVICE_NAME
        +Address BD_ADDR
    }
    
    class CYW20735B1 {
        +str FW_NAME
        +Address PATCHRAM_TARGET_TABLE_ADDRESS
        +str FUZZLMP_ASM_CODE
    }
    
    class CYW20739B1 {
        +str FW_NAME
        +str TRACEPOINT_HOOK_ASM
        +Address ENHANCED_ADV_REPORT_ADDRESS
    }
    
    FirmwareDefinition <|-- BCM4375B1
    FirmwareDefinition <|-- CYW20735B1
    FirmwareDefinition <|-- CYW20739B1
    Firmware *-- FirmwareDefinition
    FirmwareDefinition *-- MemorySection
```

**Sources:** [internalblue/fw/fw.py:37-104](), [internalblue/fw/fw_0x1111.py:28-31](), [internalblue/fw/fw_0x4208.py:28-31](), [internalblue/fw/fw_0x420e.py:28-31]()

## Core Components

### MemorySection Class

The `MemorySection` class defines memory regions within the Bluetooth controller's address space. Each section specifies whether it contains ROM or RAM and provides bounds checking for memory operations.

| Property | Type | Description |
|----------|------|-------------|
| `start_addr` | `Address` | Starting address of the memory section |
| `end_addr` | `Address` | Ending address of the memory section |
| `is_rom` | `bool` | Whether the section contains read-only memory |
| `is_ram` | `bool` | Whether the section contains read-write memory |

**Sources:** [internalblue/fw/fw.py:37-50]()

### FirmwareDefinition Base Class

The `FirmwareDefinition` class serves as the base class for all chip-specific firmware definitions. It defines the interface that concrete firmware implementations must provide:

#### Essential Properties

- `FW_NAME`: Human-readable firmware name
- `DEVICE_NAME`: Address of device name string in firmware
- `BD_ADDR`: Address of Bluetooth device address
- `SECTIONS`: List of memory sections available on the chip

#### Patchram Configuration

- `PATCHRAM_VALUE_TABLE_ADDRESS`: Where patch code is stored
- `PATCHRAM_TARGET_TABLE_ADDRESS`: Where patch targets are defined
- `PATCHRAM_ENABLED_BITMAP_ADDRESS`: Bitmap controlling active patches
- `PATCHRAM_NUMBER_OF_SLOTS`: Maximum number of patches supported
- `PATCHRAM_ALIGNED`: Whether patches must be aligned

#### Assembly Code Snippets

- `TRACEPOINT_BODY_ASM_SNIPPET`: Code for runtime tracing functionality
- `SENDLMP_ASM_CODE`: Assembly for sending LMP packets
- `FUZZLMP_ASM_CODE`: Assembly for LMP fuzzing operations

**Sources:** [internalblue/fw/fw.py:52-104]()

### Firmware Loader

The `Firmware` class handles the dynamic loading and initialization of chip-specific firmware definitions:

```python
# Initialization process
firmware = Firmware(version=0x1111, iOS=False)
```

The loader follows this sequence:
1. Convert LMP version to hexadecimal string
2. Attempt dynamic import of `fw_<version>.py` module
3. Extract `FirmwareDefinition` subclass from module
4. Fall back to default firmware if import fails
5. Handle special cases (e.g., iOS devices with duplicate version numbers)

**Sources:** [internalblue/fw/fw.py:105-169]()

## Supported Chip Examples

### Samsung Galaxy Devices (BCM4375B1)

The BCM4375B1 firmware definition supports Samsung Galaxy S10/S20 series devices:

```python
class BCM4375B1(FirmwareDefinition):
    FW_NAME = "BCM4375B1"
    DEVICE_NAME = 0x207F2A
    BD_ADDR = 0x2026E2
    PATCHRAM_NUMBER_OF_SLOTS = 256
```

**Sources:** [internalblue/fw/fw_0x1111.py:28-53]()

### Cypress Evaluation Boards (CYW20735B1)

The CYW20735B1 definition targets Cypress development boards:

```python
class CYW20735B1(FirmwareDefinition):
    FW_NAME = "CYW20735B1" 
    PATCHRAM_TARGET_TABLE_ADDRESS = Address(0x310000)
    PATCHRAM_NUMBER_OF_SLOTS = 192
    LAUNCH_RAM = 0x1425BC
```

Includes complex assembly code for LMP fuzzing operations with automatic parameter injection.

**Sources:** [internalblue/fw/fw_0x4208.py:28-95]()

### Raspberry Pi Devices (BCM43430A1)

The BCM43430A1 definition supports Raspberry Pi 3 internal Bluetooth:

```python
class BCM43430A1(FirmwareDefinition):
    FW_NAME = "BCM43430A1"
    DEVICE_NAME = 0x20401C
    CONNECTION_MAX = 11
    SENDLCP_CODE_BASE_ADDRESS = 0x21A000
```

**Sources:** [internalblue/fw/fw_0x2209.py:33-64]()

## Memory Section Configuration

Each firmware definition specifies memory sections using the `MemorySection` class. Common patterns include:

### Typical Memory Layout

| Address Range | Type | Purpose |
|---------------|------|---------|
| `0x00000000-0x001FFFFF` | ROM | Internal firmware ROM |
| `0x00200000-0x0024FFFF` | RAM | General-purpose RAM |
| `0x00270000-0x0027FFFF` | RAM | Patchram storage area |
| `0x00310000-0x00321FFF` | Hardware | Register access regions |

### Example Configuration

```python
SECTIONS = [
    MemorySection(0x00000000, 0x001FFFFF, True, False),   # ROM
    MemorySection(0x00200000, 0x0024FFFF, False, True),   # RAM  
    MemorySection(0x00270000, 0x0027FFFF, False, True),   # Patchram
    MemorySection(0x00310000, 0x00321FFF, False, True),   # Hardware
]
```

**Sources:** [internalblue/fw/fw_0x4208.py:44-86](), [internalblue/fw/fw_0x420e.py:61-69]()

## LMP Version Mapping

The firmware system maps LMP subversion identifiers to specific firmware files:

### Version Mapping Table

| LMP Version | Firmware File | Target Hardware |
|-------------|---------------|-----------------|
| `0x1111` | `fw_0x1111.py` | Samsung Galaxy S10/S20 (BCM4375B1) |
| `0x4208` | `fw_0x4208.py` | Cypress CYW20735B1 eval boards |
| `0x420E` | `fw_0x420e.py` | Cypress CYW20739B1 eval boards |
| `0x420E` (iOS) | `fw_0x420e_iphone.py` | iPhone devices |
| `0x2209` | `fw_0x2209.py` | Raspberry Pi 3 (BCM43430A1) |
| `0x6119` | `fw_0x6119.py` | Raspberry Pi 3+ (BCM4345C0) |

### Special Case Handling

The firmware loader includes special logic for iOS devices that share version numbers with evaluation boards:

```python
if iOS and version == 0x420E:
    # Load iPhone-specific firmware instead of eval board firmware
    module_name = __name__ + "_" + hex(version) + "_iphone"
```

**Sources:** [internalblue/fw/fw.py:129-135]()

## Adding New Firmware Support

To add support for a new Bluetooth chip:

1. **Identify the LMP version** using InternalBlue's device information commands
2. **Create new firmware file** named `fw_<version>.py` in the `internalblue/fw/` directory  
3. **Define firmware class** inheriting from `FirmwareDefinition`
4. **Specify required properties** including memory sections, addresses, and assembly snippets
5. **Test memory access** and verify patchram functionality

### Minimal Firmware Definition Template

```python
from .fw import MemorySection, FirmwareDefinition
from .. import Address

class NewChip(FirmwareDefinition):
    FW_NAME = "Chip Model Name"
    SECTIONS = [
        MemorySection(0x00000000, 0x001FFFFF, True, False),  # ROM
        MemorySection(0x00200000, 0x0024FFFF, False, True),  # RAM
    ]
    PATCHRAM_TARGET_TABLE_ADDRESS = Address(0x310000)
    PATCHRAM_VALUE_TABLE_ADDRESS = Address(0x270000) 
    PATCHRAM_NUMBER_OF_SLOTS = 256
```

**Sources:** [internalblue/fw/fw.py:152-169]()

---

# Page: Supported Hardware

# Supported Hardware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/examples.md](doc/examples.md)
- [doc/features.md](doc/features.md)
- [doc/firmware.md](doc/firmware.md)
- [doc/rng.md](doc/rng.md)
- [internalblue/__init__.py](internalblue/__init__.py)
- [internalblue/fw/__init__.py](internalblue/fw/__init__.py)
- [internalblue/fw/fw_0x21a9.py](internalblue/fw/fw_0x21a9.py)
- [internalblue/fw/fw_0x220e.py](internalblue/fw/fw_0x220e.py)
- [internalblue/fw/fw_0x4109.py](internalblue/fw/fw_0x4109.py)
- [internalblue/fw/fw_0x411a.py](internalblue/fw/fw_0x411a.py)
- [internalblue/fw/fw_0x4196.py](internalblue/fw/fw_0x4196.py)
- [internalblue/fw/fw_0x420e_iphone.py](internalblue/fw/fw_0x420e_iphone.py)
- [internalblue/fw/fw_0x422a.py](internalblue/fw/fw_0x422a.py)
- [internalblue/fw/fw_0x6103.py](internalblue/fw/fw_0x6103.py)
- [internalblue/fw/fw_0x6109.py](internalblue/fw/fw_0x6109.py)
- [internalblue/fw/fw_0x617e.py](internalblue/fw/fw_0x617e.py)
- [internalblue/fw/fw_0x6308.py](internalblue/fw/fw_0x6308.py)
- [internalblue/fw/fw_default.py](internalblue/fw/fw_default.py)

</details>



This page documents the Bluetooth hardware supported by InternalBlue, including specific chip models, their capabilities, and known limitations. The framework primarily targets Broadcom/Cypress Bluetooth controllers across various platforms including smartphones, laptops, development boards, and USB dongles.

For information about adding support for new firmware versions, see [Firmware Definitions](#4.1). For platform-specific setup instructions, see [Platform-Specific Guides](#8).

## Hardware Support Overview

InternalBlue provides different levels of functionality depending on the Bluetooth controller capabilities. The framework supports three distinct capability tiers:

```mermaid
graph TB
    subgraph "Capability Levels"
        BASIC["Any Bluetooth Chip<br/>• Send HCI commands<br/>• Monitor HCI traffic<br/>• Establish connections"]
        BROADCOM["Any Broadcom Chip<br/>• Read/write RAM and ROM<br/>• Assembly code injection<br/>• LMP message injection<br/>• Diagnostic features<br/>• AFH channel map access"]
        ADVANCED["Selected Broadcom Chips<br/>• Patchram ROM modification<br/>• Core dump interpretation<br/>• Firmware tracepoints<br/>• LMP/LCP fuzzing<br/>• Symbol table access"]
    end
    
    subgraph "Hardware Categories"
        PHONES["Smartphones<br/>iPhone, Android"]
        LAPTOPS["Laptops<br/>MacBook, PC"]
        BOARDS["Development Boards<br/>Raspberry Pi, Eval Kits"]
        DONGLES["USB Dongles<br/>Desktop/Server use"]
    end
    
    BASIC --> BROADCOM
    BROADCOM --> ADVANCED
    
    ADVANCED --> PHONES
    ADVANCED --> LAPTOPS
    ADVANCED --> BOARDS
    BROADCOM --> DONGLES
```

Sources: [doc/features.md:7-35](), [internalblue/fw/fw_0x6109.py:32-36](), [internalblue/fw/fw_default.py:29-31]()

## Broadcom Chip Families

InternalBlue supports multiple generations of Broadcom Bluetooth controllers, each with distinct capabilities and memory layouts:

```mermaid
graph LR
    subgraph "Legacy Chips (2007-2012)"
        BCM2046["BCM2046A2<br/>iMac 2009"]
        BCM2070["BCM2070B0<br/>MacBook 2011"]
        BCM20702["BCM20702A1<br/>USB Dongles"]
        BCM4329["BCM4329B1<br/>iPhone 4"]
    end
    
    subgraph "Modern Chips (2012-2016)"
        BCM4335["BCM4335C0<br/>Nexus 5, Galaxy Note 3"]
        BCM4345["BCM4345B0<br/>iPhone 6"]
        BCM4358["BCM4358A3<br/>Galaxy S6, Nexus 6P"]
        BCM4355["BCM4355C0<br/>iPhone 7"]
    end
    
    subgraph "Current Chips (2016+)"
        BCM4347["BCM4347B1<br/>iPhone 8/X/XR"]
        BCM4375["BCM4375B1<br/>Galaxy S10/Note 10"]
        BCM4378["BCM4378B1<br/>iPhone 11"]
        BCM4387["BCM4387C2<br/>iPhone 12"]
    end
    
    subgraph "Evaluation Boards"
        CYW20719["CYW20719B1"]
        CYW20735["CYW20735B1"]
        CYW20819["CYW20819A1"]
    end
```

Sources: [doc/firmware.md:11-73](), [internalblue/fw/fw_0x6109.py:34-35](), [internalblue/fw/fw_0x420e_iphone.py:29-30]()

## Supported Device Matrix

The following table shows comprehensive hardware support with firmware identifiers and capabilities:

| Chip Model | LMP Subversion | Devices | Key Capabilities | Limitations |
|------------|----------------|---------|------------------|-------------|
| BCM4335C0 | 0x6109 | Nexus 5, Galaxy Note 3, Xperia Z3 | Full debugging, tracepoints, LMP fuzzing | Diagnostic lag by one message |
| BCM4355C0 | 0x6103 | iPhone 7 | Memory access, patchram | Launch_RAM crash window (~6s) |
| BCM4345B0 | 0x4109 | iPhone 6 | Memory access, assembly injection | Patchram alignment required |
| BCM4358A3 | 0x240f | Galaxy S6, Nexus 6P | Core dumps, memory access | Launch_RAM crash window |
| BCM4347B0 | 0x411a | Galaxy S8 | Memory access, no HRNG | Missing hardware RNG |
| BCM4347B1 | 0x420e | iPhone 8/X/XR | Advanced security features | Write_RAM disabled (iOS 13.4.1+) |
| BCM20702A1 | 0x220e | USB dongles, HP laptops | Basic Broadcom features | Limited memory access |
| BCM20703A1 | 0x21a1-0x21a9 | MacBook Pro 2015 | Patchram support | Alignment issues |
| CYW20735B1 | 0x4208 | Evaluation boards | Full symbol table, debugging | Threading issues with Launch_RAM |
| CYW20819A1 | 0x220c | Evaluation boards | Complete development support | Baud rate fix required |

Sources: [doc/firmware.md:11-73](), [doc/firmware.md:95-105](), [internalblue/fw/fw_0x6109.py:34-35](), [internalblue/fw/fw_0x411a.py:29-30]()

## Memory Architecture by Chip Family

Different chip generations have distinct memory layouts that affect InternalBlue's capabilities:

```mermaid
graph TB
    subgraph "BCM4335C0 Memory Layout"
        ROM1["ROM: 0x0-0x90000"]
        PRAM1["Patchram: 0xD0000-0xD8000"]
        RAM1["RAM: 0x200000-0x228000"]
        HW1["Hardware Regs: 0x310000+"]
    end
    
    subgraph "BCM4347B1 Memory Layout"
        ROM2["ROM: 0x0-0x103FFF"]
        PRAM2["Patchram: 0x130000-0x14FFFF"]
        RAM2["RAM: 0x200000-0x24FFFF"]
        HW2["Hardware Regs: 0x300000+"]
    end
    
    subgraph "CYW20735B1 Memory Layout"
        ROM3["ROM: Standard layout"]
        PRAM3["Patchram: Full access"]
        RAM3["RAM: Development friendly"]
        SYM3["Symbol Table: Available"]
    end
```

Sources: [internalblue/fw/fw_0x6109.py:43-58](), [internalblue/fw/fw_0x420e_iphone.py:34-49](), [doc/features.md:27]()

## Patchram Support Configuration

The patchram system enables runtime firmware modification with chip-specific configurations:

| Chip Family | Target Table | Enabled Bitmap | Value Table | Slots | Alignment |
|-------------|--------------|----------------|-------------|-------|-----------|
| BCM4335C0 | 0x310000 | 0x310204 | 0xD0000 | 128 | Required |
| BCM4355C0 | 0x310000 | 0x310204 | 0xD0000 | 192 | None |
| BCM4347B1 | 0x310000 | 0x310404 | 0x130000 | 256 | None |
| BCM4387C2 | 0x360000 | 0x360404 | 0x1A0000 | 256 | None |
| CYW20735B1 | Standard | Standard | Standard | Variable | None |

Sources: [internalblue/fw/fw_0x6109.py:90-96](), [internalblue/fw/fw_0x6103.py:49-53](), [internalblue/fw/fw_0x420e_iphone.py:53-57]()

## Platform-Specific Hardware Requirements

Different platforms have varying hardware access requirements and capabilities:

```mermaid
graph TB
    subgraph "Android Devices"
        NEXUS["Nexus 5/6P<br/>BCM4335C0/BCM4358A3"]
        GALAXY["Galaxy S8/S10<br/>BCM4347B0/BCM4375B1"]
        ROOT["Root Access Required"]
        ADB_CONN["ADB Connection"]
    end
    
    subgraph "Apple Devices"
        IPHONE["iPhone 6-12<br/>BCM4345B0-BCM4387C2"]
        MACBOOK["MacBook Pro<br/>BCM20703A1/BCM4364B0"]
        JAILBREAK["Jailbreak Required (iOS)"]
        IOKIT["IOBluetooth Framework"]
    end
    
    subgraph "Development Boards"
        RPI["Raspberry Pi 3/4<br/>BCM43430A1/BCM4345C0"]
        EVAL["Cypress Eval Boards<br/>CYW20735/20819"]
        SUDO_ACC["Sudo Access"]
        HCI_DIRECT["Direct HCI Access"]
    end
    
    NEXUS --> ROOT
    GALAXY --> ROOT
    ROOT --> ADB_CONN
    
    IPHONE --> JAILBREAK
    MACBOOK --> IOKIT
    
    RPI --> SUDO_ACC
    EVAL --> SUDO_ACC
    SUDO_ACC --> HCI_DIRECT
```

Sources: [doc/features.md:23-34](), [doc/examples.md:41-51](), [doc/firmware.md:86-89]()

## Security Feature Evolution

Recent hardware implements progressively stronger security measures that limit InternalBlue functionality:

| Security Generation | Chips | Write_RAM | Security Features | InternalBlue Impact |
|-------------------|-------|-----------|------------------|-------------------|
| Legacy | BCM4335C0, BCM4358A3 | Full access | Minimal protection | Complete functionality |
| Transitional | BCM4355C0, BCM4347B0 | Restricted timing | Launch_RAM windows | Requires careful timing |
| Modern | BCM4347B1, BCM4375B1 | OS-controlled | Download mode only | Limited to initialization |
| Latest | BCM4378B1, BCM4387C2 | Heavily restricted | Enhanced protection | Research capabilities reduced |

Sources: [doc/firmware.md:84-89](), [doc/firmware.md:95-105]()

## Known Hardware Issues

Several firmware versions have documented issues that affect InternalBlue operation:

### BCM4335C0 (Nexus 5) Issues
- **Diagnostic Lag**: Diagnostic messages delayed by one command cycle
- **Platform Dependency**: Issue occurs with LineageOS 14.1 patch but not on Nexus 6P with same patch

### BCM4358A3/BCM4355C0 Launch_RAM Issues  
- **Crash Window**: Firmware crashes if HCI command received within ~6 seconds of `Launch_RAM`
- **Mitigation**: Close Bluetooth UI, prevent system scanning during patching
- **Affected Devices**: Nexus 6P, Galaxy S6, iPhone 7

### CYW20735B1 Threading Issues
- **Problem**: `Launch_RAM` works but threading breaks with HCI event generation  
- **Workaround**: Use HCI command `0xfc19` with hook at `0xB0316`
- **Fix**: Apply baud rate patch: `patchRom(0x3d32e, "\x70\x47\x70\x47")`

Sources: [doc/firmware.md:95-105]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/socket_hooks.py](internalblue/socket_hooks.py)
- [tests/all_traces_test.py](tests/all_traces_test.py)
- [tests/traces/__init__.py](tests/traces/__init__.py)
- [tests/traces/testwrapper.py](tests/traces/testwrapper.py)

</details>



This document covers the advanced functionality of InternalBlue beyond basic Bluetooth communication and firmware management. The features described here are primarily used for development, debugging, security research, and automated testing. For basic framework usage, see [Core Framework](#3). For security research examples that utilize these features, see [Security Research Examples](#6).

The advanced features include a comprehensive socket hook system for traffic interception and replay, an automated testing framework based on recorded traces, and various debugging utilities for development and research workflows.

## Socket Hook Architecture

InternalBlue provides a sophisticated socket hooking system that allows interception, modification, and replay of Bluetooth HCI traffic. This system is built around a hierarchy of hook classes that can monitor or replace socket operations.

### Hook Class Hierarchy

```mermaid
graph TB
    subgraph "Base Hook Classes"
        SocketRecvHook["SocketRecvHook<br/>Base receive hook"]
        SocketInjectHook["SocketInjectHook<br/>Base injection hook"] 
        SocketDuplexHook["SocketDuplexHook<br/>Bidirectional hook"]
    end
    
    subgraph "Concrete Implementations"
        TraceToFileHook["TraceToFileHook<br/>Logs traffic to file"]
        PrintTrace["PrintTrace<br/>Console output"]
        ReplaySocket["ReplaySocket<br/>Replay from trace"]
    end
    
    subgraph "Core Integration"
        hook_function["hook() function<br/>Wraps core methods"]
        InternalBlue_core["InternalBlue core<br/>_setupSockets()"]
    end
    
    SocketRecvHook --> SocketDuplexHook
    SocketInjectHook --> SocketDuplexHook
    SocketDuplexHook --> TraceToFileHook
    SocketDuplexHook --> PrintTrace  
    SocketDuplexHook --> ReplaySocket
    
    hook_function --> InternalBlue_core
    hook_function --> SocketDuplexHook
```

The hook system operates by replacing the normal socket objects (`s_snoop` and `s_inject`) in InternalBlue cores with hook objects that implement the same interface but add interception capabilities.

**Sources:** [internalblue/socket_hooks.py:13-117]()

### Hook Operation Modes

The socket hooks operate in two primary modes controlled by the `replace` flag:

| Mode | Behavior | Use Case |
|------|----------|----------|
| **Monitor** (`replace=False`) | Calls original socket methods and hooks the results | Traffic logging, debugging |
| **Replace** (`replace=True`) | Completely replaces socket behavior | Traffic replay, simulation |

In monitor mode, hooks call methods like `recv_hook()` and `send_hook()` after the actual socket operations. In replace mode, they call `recv_replace()` and `send_replace()` instead of the original socket methods.

**Sources:** [internalblue/socket_hooks.py:25-31](), [internalblue/socket_hooks.py:60-75]()

### Traffic Logging and Replay

The `TraceToFileHook` class provides comprehensive traffic logging capabilities:

```mermaid
graph LR
    subgraph "Traffic Flow"
        RX_Traffic["Received HCI packets"]
        TX_Traffic["Transmitted HCI packets"]
        Exceptions["Socket exceptions"]
    end
    
    subgraph "TraceToFileHook Processing"
        recv_hook["recv_hook()<br/>Logs RX packets"]
        send_hook["send_hook()<br/>Logs TX packets"] 
        exception_hook["send_exception()<br/>Logs errors"]
    end
    
    subgraph "Output"
        LogFile["Trace file<br/>/tmp/bt_hci.log"]
        Console["Console output"]
    end
    
    RX_Traffic --> recv_hook
    TX_Traffic --> send_hook
    Exceptions --> exception_hook
    
    recv_hook --> LogFile
    send_hook --> LogFile
    exception_hook --> LogFile
    
    recv_hook --> Console
    send_hook --> Console
    exception_hook --> Console
```

The trace format uses simple text encoding with prefixes:
- `RX <hex_data>` for received packets
- `TX <hex_data>` for transmitted packets  
- `EX '<exception>'` for socket exceptions

**Sources:** [internalblue/socket_hooks.py:127-169]()

### Integration with InternalBlue Core

The `hook()` function provides seamless integration by wrapping key methods in InternalBlue core classes:

```mermaid
graph TB
    subgraph "Original Core Methods"
        setupSockets["_setupSockets()<br/>Creates HCI sockets"]
        teardownSockets["_teardownSockets()<br/>Closes sockets"]
        device_list["device_list()<br/>Lists available devices"]
    end
    
    subgraph "Wrapped Methods"
        wrapped_setup["wrapped_socket_setup()<br/>Adds hook integration"]
        wrapped_teardown["wrapped_teardown_sockets()<br/>Handles hook cleanup"]
        wrapped_device_list["wrapped_device_list()<br/>Returns replay device"]
    end
    
    subgraph "Hook Objects"
        socket_hook["Socket hook instance<br/>Replaces s_snoop/s_inject"]
    end
    
    setupSockets --> wrapped_setup
    teardownSockets --> wrapped_teardown
    device_list --> wrapped_device_list
    
    wrapped_setup --> socket_hook
    wrapped_teardown --> socket_hook
```

The integration handles both normal operation and replay mode, where `self.replay` determines whether to use actual sockets or replay from traces.

**Sources:** [internalblue/socket_hooks.py:269-309]()

## Testing Framework

InternalBlue includes an automated testing framework that uses recorded HCI traces to validate functionality across different platforms and scenarios.

### Trace-Based Test Generation

The testing system automatically generates test cases from trace files stored in the `tests/traces/` directory structure:

```mermaid
graph TB
    subgraph "Trace Directory Structure"
        tracedir["tests/traces/"]
        hcicore_dir["hcicore/<br/>Linux HCI traces"]
        macoscore_dir["macoscore/<br/>macOS traces"] 
        adbcore_dir["adbcore/<br/>Android ADB traces"]
    end
    
    subgraph "Test Generation"
        generate_test_suite["generate_test_suite_from_traces()<br/>Scans trace directories"]
        generate_test_from_file["generate_test_from_file()<br/>Creates test function"]
        get_trace_path_cmd_tuple["get_trace_path_cmd_tuple()<br/>Extracts commands"]
    end
    
    subgraph "Test Execution"
        trace_test["trace_test()<br/>Runs CLI commands"]
        InternalBlueCLI["InternalBlueCLI<br/>Command execution"]
        ReplaySocket["ReplaySocket<br/>Replays HCI traffic"]
    end
    
    tracedir --> generate_test_suite
    hcicore_dir --> generate_test_from_file
    macoscore_dir --> generate_test_from_file
    adbcore_dir --> generate_test_from_file
    
    generate_test_from_file --> get_trace_path_cmd_tuple
    generate_test_suite --> trace_test
    trace_test --> InternalBlueCLI
    trace_test --> ReplaySocket
```

Each trace file can include a command line starting with `#` that specifies which CLI commands to execute during the test.

**Sources:** [tests/traces/__init__.py:10-38](), [tests/traces/testwrapper.py:38-47]()

### Test Execution Workflow

The test framework maps platform cores to replay devices and executes CLI commands against recorded traces:

| Core Type | Replay Device | Purpose |
|-----------|---------------|---------|
| `hcicore` | `hci_replay` | Linux BlueZ HCI testing |
| `macoscore` | `macos_replay` | macOS IOBluetooth testing |
| `adbcore` | `adb_replay` | Android ADB testing |

The `trace_test()` function orchestrates test execution by:

1. Parsing command line arguments and setting replay mode
2. Creating an `InternalBlueCLI` instance with the appropriate replay device
3. Executing the command sequence from the trace file
4. Automatically appending `quit` if not present

**Sources:** [tests/traces/testwrapper.py:32-57]()

### Replay Validation

The `ReplaySocket` class provides strict validation during trace replay:

```mermaid
graph LR
    subgraph "Replay Process"
        log_file["Trace log file<br/>Recorded traffic"]
        send_replace["send_replace()<br/>Validates TX packets"]
        recv_replace["recv_replace()<br/>Returns RX packets"]
    end
    
    subgraph "Validation"
        assert_tx["Assert TX matches<br/>expected data"]
        assert_complete["Assert replay<br/>complete"]
        exception_replay["Replay socket<br/>exceptions"]
    end
    
    log_file --> send_replace
    log_file --> recv_replace
    
    send_replace --> assert_tx
    recv_replace --> assert_complete
    send_replace --> exception_replay
```

The replay system ensures that:
- Transmitted packets exactly match the recorded sequence
- Received packets are returned in the correct order
- Socket exceptions are replayed at the appropriate times
- The entire trace is consumed during test execution

**Sources:** [internalblue/socket_hooks.py:191-264]()

## Debugging and Development Tools

The advanced features provide several debugging capabilities for development and research workflows.

### Traffic Monitoring

The `PrintTrace` hook provides real-time console output of HCI traffic for debugging:

```mermaid
graph LR
    subgraph "Traffic Events"
        send_event["Send operations"]
        recv_event["Receive operations"]
        exception_event["Socket exceptions"]
    end
    
    subgraph "PrintTrace Hook"
        send_hook["send_hook()<br/>Prints hex data"]
        recv_hook["recv_hook()<br/>Prints hex data"]
        exception_hook["send_exception()<br/>Prints error"]
    end
    
    subgraph "Console Output"
        sent_output["Sent: <hex>"]
        recv_output["Recv: <hex>"]
        exception_output["Exception: <error>"]
    end
    
    send_event --> send_hook --> sent_output
    recv_event --> recv_hook --> recv_output
    exception_event --> exception_hook --> exception_output
```

This provides immediate feedback during interactive sessions or script development.

**Sources:** [internalblue/socket_hooks.py:174-189]()

### Development Integration

The hook system integrates with InternalBlue's development workflow by:

- **Transparent Integration**: Hooks can be applied to any InternalBlue core without modifying the core implementation
- **Replay Testing**: Developers can record traces from real devices and replay them for testing
- **Exception Handling**: The hook system properly propagates exceptions and marks test failures via `core.test_failed`
- **Resource Management**: Hooks properly clean up resources including file handles and socket connections

The `hook()` function serves as the primary integration point, allowing developers to apply different hook types to core instances for various development and testing scenarios.

**Sources:** [internalblue/socket_hooks.py:269-309]()

---

# Page: Socket Hooks and Interception

# Socket Hooks and Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/socket_hooks.py](internalblue/socket_hooks.py)
- [tests/traces/__init__.py](tests/traces/__init__.py)
- [tests/traces/testwrapper.py](tests/traces/testwrapper.py)

</details>



This document covers the socket hook system in InternalBlue, which provides traffic interception, recording, and replay capabilities for Bluetooth communication. The socket hooks enable researchers to capture HCI traffic for analysis, create reproducible test scenarios, and debug Bluetooth interactions.

For information about the core framework architecture that these hooks integrate with, see [Core Framework](#3). For details about the testing infrastructure that uses these hooks, see [Testing Framework](#5.2).

## Overview

The socket hook system intercepts network traffic between the InternalBlue framework and Bluetooth controllers. It provides a flexible architecture for monitoring, recording, and replaying HCI (Host Controller Interface) communications across different platform cores.

**Socket Hook Architecture**

```mermaid
graph TB
    subgraph "Core Framework"
        CORE["InternalBlue Core"]
        SETUP["_setupSockets()"]
        TEARDOWN["_teardownSockets()"]
    end
    
    subgraph "Socket Hook System"
        HOOK_FUNC["hook() function"]
        BASE["HookBase"]
        RECV["SocketRecvHook"]
        INJECT["SocketInjectHook"] 
        DUPLEX["SocketDuplexHook"]
    end
    
    subgraph "Hook Implementations"
        TRACE["TraceToFileHook"]
        PRINT["PrintTrace"]
        REPLAY["ReplaySocket"]
    end
    
    subgraph "Socket Operations"
        SNOOP["s_snoop socket"]
        INJECT_SOCK["s_inject socket"]
        RECV_OP["recv/recvfrom"]
        SEND_OP["send/sendto"]
    end
    
    CORE --> SETUP
    CORE --> TEARDOWN
    HOOK_FUNC --> SETUP
    HOOK_FUNC --> TEARDOWN
    
    BASE --> RECV
    BASE --> INJECT
    RECV --> DUPLEX
    INJECT --> DUPLEX
    
    DUPLEX --> TRACE
    DUPLEX --> PRINT
    DUPLEX --> REPLAY
    
    TRACE --> SNOOP
    TRACE --> INJECT_SOCK
    PRINT --> RECV_OP
    PRINT --> SEND_OP
    REPLAY --> RECV_OP
    REPLAY --> SEND_OP
```

Sources: [internalblue/socket_hooks.py:1-309]()

## Hook Base Classes

The socket hook system is built around several base classes that provide different interception capabilities:

### SocketRecvHook

The `SocketRecvHook` class intercepts incoming data from Bluetooth controllers. It wraps the socket's `recv()` and `recvfrom()` methods to monitor received HCI packets.

| Method | Purpose | Implementation Required |
|--------|---------|------------------------|
| `recv_hook()` | Process intercepted received data | Yes |
| `recvfrom_hook()` | Process intercepted UDP-style received data | Yes |
| `recv_replace()` | Replace socket receive operation | Optional |
| `recvfrom_replace()` | Replace socket UDP receive operation | Optional |

### SocketInjectHook

The `SocketInjectHook` class intercepts outgoing data to Bluetooth controllers. It wraps the socket's `send()` and `sendto()` methods to monitor transmitted HCI packets.

| Method | Purpose | Implementation Required |
|--------|---------|------------------------|
| `send_hook()` | Process intercepted sent data | Yes |
| `sendto_hook()` | Process intercepted UDP-style sent data | Yes |
| `send_replace()` | Replace socket send operation | Optional |
| `send_exception()` | Handle send operation exceptions | Yes |

### SocketDuplexHook

The `SocketDuplexHook` class combines both receive and inject capabilities, inheriting from both `SocketRecvHook` and `SocketInjectHook`. This enables bidirectional traffic interception.

Sources: [internalblue/socket_hooks.py:13-117]()

## Hook Operation Modes

Socket hooks operate in two distinct modes controlled by the `replace` attribute:

**Hook Operation Flow**

```mermaid
graph TD
    subgraph "Normal Mode (replace=False)"
        START_N["Socket Operation"]
        ORIGINAL_N["Execute Original Socket Call"]
        HOOK_N["Call Hook Method"]
        RETURN_N["Return Result"]
    end
    
    subgraph "Replace Mode (replace=True)"
        START_R["Socket Operation"]
        REPLACE_R["Execute Replace Method"]
        HOOK_R["Call Hook Method"]
        RETURN_R["Return Replaced Result"]
    end
    
    subgraph "Error Handling"
        EXCEPTION["Exception Occurred"]
        HANDLE["send_exception()"]
        TEST_FAIL["core.test_failed = e"]
    end
    
    START_N --> ORIGINAL_N
    ORIGINAL_N --> HOOK_N
    HOOK_N --> RETURN_N
    
    START_R --> REPLACE_R
    REPLACE_R --> HOOK_R
    HOOK_R --> RETURN_R
    
    ORIGINAL_N --> EXCEPTION
    REPLACE_R --> EXCEPTION
    EXCEPTION --> HANDLE
    HANDLE --> TEST_FAIL
```

### Normal Mode

In normal mode (`replace=False`), hooks intercept and monitor traffic while allowing normal socket operations to proceed. This mode is used for logging and debugging active connections.

### Replace Mode 

In replace mode (`replace=True`), hooks completely replace socket operations with custom implementations. This mode is primarily used for replay functionality where recorded traffic is substituted for live network communication.

Sources: [internalblue/socket_hooks.py:25-31](), [internalblue/socket_hooks.py:60-75]()

## Concrete Hook Implementations

### TraceToFileHook

The `TraceToFileHook` records all HCI traffic to a log file for later analysis or replay. It creates human-readable logs with hexadecimal packet dumps.

**Log Format:**
- `RX <hex_data>` - Received packets
- `TX <hex_data>` - Transmitted packets  
- `EX '<exception>'` - Exception occurrences
- `Socket closed` - Connection termination

```python
# Example log output:
# TX 01030c00
# RX 040e0401030c00
# EX 'Connection reset by peer'
```

### PrintTrace

The `PrintTrace` hook provides real-time console output of HCI traffic. It displays transmitted and received packets in hexadecimal format for immediate debugging.

### ReplaySocket

The `ReplaySocket` hook enables deterministic replay of previously recorded HCI sessions. It operates in replace mode, reading from trace files instead of live sockets.

**Replay Process:**

```mermaid
sequenceDiagram
    participant TEST as "Test Framework"
    participant REPLAY as "ReplaySocket"
    participant LOG as "Trace File"
    participant CORE as "InternalBlue Core"
    
    TEST->>REPLAY: Initialize with trace file
    REPLAY->>LOG: Read trace log
    CORE->>REPLAY: send(data)
    REPLAY->>LOG: Verify TX matches expected
    REPLAY->>LOG: Get next RX entry
    CORE->>REPLAY: recv()
    REPLAY->>CORE: Return recorded RX data
    Note over REPLAY: Replay continues until log exhausted
    REPLAY->>TEST: Assert completion
```

Sources: [internalblue/socket_hooks.py:127-264]()

## Framework Integration

The socket hook system integrates with the InternalBlue core through the `hook()` function, which wraps core socket methods with hook functionality.

### Hook Installation

The `hook()` function modifies three core methods:

| Original Method | Wrapper Purpose |
|----------------|-----------------|
| `_setupSockets()` | Install hook into socket objects |
| `_teardownSockets()` | Clean up hook resources |
| `device_list()` | Provide replay device identification |

**Hook Installation Process**

```mermaid
graph LR
    subgraph "Hook Registration"
        HOOK_CALL["hook(core, socket_hook, **kwargs)"]
        WRAP_SETUP["wrap_socket_setup()"]
        WRAP_TEARDOWN["wrap_teardown_sockets()"]
        WRAP_DEVICE["wrap_device_list()"]
    end
    
    subgraph "Core Method Replacement"
        SETUP_ORIG["core._setupSockets"]
        TEARDOWN_ORIG["core._teardownSockets"]
        DEVICE_ORIG["core.device_list"]
    end
    
    subgraph "Socket Hook Objects"
        HOOK_INSTANCE["socket_hook instance"]
        S_INJECT["self.s_inject = hook"]
        S_SNOOP["self.s_snoop = hook"]
    end
    
    HOOK_CALL --> WRAP_SETUP
    HOOK_CALL --> WRAP_TEARDOWN
    HOOK_CALL --> WRAP_DEVICE
    
    WRAP_SETUP --> SETUP_ORIG
    WRAP_TEARDOWN --> TEARDOWN_ORIG
    WRAP_DEVICE --> DEVICE_ORIG
    
    WRAP_SETUP --> HOOK_INSTANCE
    HOOK_INSTANCE --> S_INJECT
    HOOK_INSTANCE --> S_SNOOP
```

### Replay Mode Support

When operating in replay mode (`self.replay=True`), the framework bypasses normal socket operations and uses recorded data exclusively. This enables deterministic testing scenarios.

Sources: [internalblue/socket_hooks.py:269-309]()

## Testing Integration

The socket hook system integrates with InternalBlue's testing framework to enable automated trace-based testing.

### Trace File Structure

Test traces are organized by core type and contain command sequences:

```
tests/traces/
├── hcicore/
│   ├── test1.trace
│   └── test2.trace
├── macoscore/
│   └── test3.trace
└── adbcore/
    └── test4.trace
```

Each trace file begins with a command line prefixed by `#`:

```
#connect; wireshark; quit
TX 01030c00
RX 040e0401030c00
```

### Test Execution

The testing framework uses these components:

| Component | Purpose | Core Mapping |
|-----------|---------|--------------|
| `trace_test()` | Execute single trace test | Uses `core_to_device` mapping |
| `get_trace_path_cmd_tuple()` | Parse trace file header | Extracts command sequence |
| `generate_test_suite_from_traces()` | Auto-generate test suite | Creates tests for all traces |

**Test Execution Flow**

```mermaid
graph TD
    subgraph "Test Discovery"
        SCAN["Scan tests/traces/ directory"]
        PARSE["Parse .trace files"]
        EXTRACT["Extract command from header"]
    end
    
    subgraph "Test Execution"
        CREATE_CLI["Create InternalBlueCLI"]
        SET_REPLAY["Set replay=tracepath"]
        RUN_CMDS["Execute command sequence"]
        VERIFY["Verify trace completion"]
    end
    
    subgraph "Core Mapping"
        HCICORE["hcicore → hci_replay"]
        MACOSCORE["macoscore → macos_replay"]
        ADBCORE["adbcore → adb_replay"]
    end
    
    SCAN --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> CREATE_CLI
    CREATE_CLI --> SET_REPLAY
    SET_REPLAY --> RUN_CMDS
    RUN_CMDS --> VERIFY
    
    CREATE_CLI --> HCICORE
    CREATE_CLI --> MACOSCORE
    CREATE_CLI --> ADBCORE
```

Sources: [tests/traces/testwrapper.py:1-71](), [tests/traces/__init__.py:1-56]()

## Usage Patterns

### Recording Sessions

To record HCI traffic for later analysis:

```python
# Install TraceToFileHook
hook(core_class, TraceToFileHook, filename="/tmp/bt_session.log")
```

### Real-time Monitoring

To monitor traffic during development:

```python
# Install PrintTrace hook
hook(core_class, PrintTrace)
```

### Replay Testing

To create deterministic tests:

```python
# Install ReplaySocket hook
hook(core_class, ReplaySocket, filename="/path/to/recorded.trace")
```

Sources: [internalblue/socket_hooks.py:127-264]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internalblue/socket_hooks.py](internalblue/socket_hooks.py)
- [tests/all_traces_test.py](tests/all_traces_test.py)
- [tests/traces/__init__.py](tests/traces/__init__.py)
- [tests/traces/testwrapper.py](tests/traces/testwrapper.py)

</details>



The InternalBlue testing framework provides automated testing capabilities through traffic recording and replay functionality. It enables developers to capture real Bluetooth HCI traffic, store it as trace files, and replay it deterministically for regression testing and validation. The framework integrates with standard Python unittest infrastructure and supports testing across all supported InternalBlue platforms.

For information about socket interception and traffic analysis, see [Socket Hooks and Interception](#5.1).

## Overview

The testing framework consists of three main components: socket hooks for traffic capture and replay, trace file management, and automated test generation. The system allows developers to record live Bluetooth interactions and convert them into repeatable unit tests.

```mermaid
graph TB
    subgraph "Test Recording Phase"
        LIVE["Live Bluetooth Traffic"]
        HOOKS["Socket Hooks"]
        TRACE["Trace Files (.trace)"]
    end
    
    subgraph "Test Execution Phase"
        LOADER["Test Loader"]
        RUNNER["Test Runner"]
        REPLAY["Replay Engine"]
    end
    
    subgraph "Core Integration"
        CORE["InternalBlue Core"]
        SOCKETS["Socket Management"]
        PLATFORMS["Platform Cores"]
    end
    
    LIVE --> HOOKS
    HOOKS --> TRACE
    TRACE --> LOADER
    LOADER --> RUNNER
    RUNNER --> REPLAY
    
    HOOKS --> CORE
    REPLAY --> CORE
    CORE --> SOCKETS
    SOCKETS --> PLATFORMS
    
    style TRACE fill:#f9f9f9
    style REPLAY fill:#f9f9f9
```

**Sources:** [internalblue/socket_hooks.py:1-309](), [tests/traces/__init__.py:1-56](), [tests/traces/testwrapper.py:1-71]()

## Socket Hook Architecture

The socket hook system provides the foundation for traffic recording and replay through a hierarchy of hook classes that intercept socket operations.

### Hook Class Hierarchy

```mermaid
classDiagram
    class SocketRecvHook {
        +snoop_socket
        +replace: bool
        +recv_hook(data)
        +recv_replace(length)
        +recv(length)
        +recvfrom_hook(data, addr)
        +recvfrom(length)
    }
    
    class SocketInjectHook {
        +inject_socket
        +replace: bool
        +core: InternalBlue
        +send_hook(data)
        +send_replace(data)
        +send(data)
        +sendto(data, socket)
        +send_exception(e)
    }
    
    class SocketDuplexHook {
        +snoop_socket
        +inject_socket
        +core: InternalBlue
    }
    
    class TraceToFileHook {
        +file
        +log: List
        +filename: str
        +recv_hook(data)
        +send_hook(data)
        +close()
    }
    
    class ReplaySocket {
        +log: List
        +index: int
        +debug: bool
        +send_replace(data)
        +recv_replace(length)
        +recvfrom_replace(length)
    }
    
    class PrintTrace {
        +send_hook(data)
        +recv_hook(data)
        +send_exception(e)
    }
    
    SocketRecvHook <|-- SocketDuplexHook
    SocketInjectHook <|-- SocketDuplexHook
    SocketDuplexHook <|-- TraceToFileHook
    SocketDuplexHook <|-- ReplaySocket
    SocketDuplexHook <|-- PrintTrace
```

**Sources:** [internalblue/socket_hooks.py:13-47](), [internalblue/socket_hooks.py:49-106](), [internalblue/socket_hooks.py:108-116]()

### Hook Integration

The `hook()` function wraps InternalBlue core methods to integrate socket hooks seamlessly into the connection management system:

| Core Method | Hook Integration | Purpose |
|-------------|------------------|---------|
| `_setupSockets` | Wraps socket creation | Installs hook instances |
| `_teardownSockets` | Wraps socket cleanup | Manages hook lifecycle |
| `device_list` | Wraps device enumeration | Provides replay device |

**Sources:** [internalblue/socket_hooks.py:269-309]()

## Trace File Management

### Trace File Format

Trace files use a simple text format with directional prefixes and hexadecimal data:

```
# command line arguments for replay
TX 01030c00
RX 040e0c00010300000000000000000000
TX 010c2008000000000000000000000000
RX 040e04000c2000
```

The first line starting with `#` contains command-line arguments to execute during replay. Subsequent lines use `TX` for transmitted data and `RX` for received data, followed by hexadecimal packet contents.

**Sources:** [tests/traces/testwrapper.py:38-46](), [internalblue/socket_hooks.py:224-258]()

### TraceToFileHook Implementation

The `TraceToFileHook` class records live traffic to trace files:

```mermaid
graph LR
    subgraph "Recording Process"
        RECV["recv_hook()"]
        SEND["send_hook()"]
        LOG["log: List"]
        FILE["Trace File"]
    end
    
    subgraph "Data Flow"
        RX_DATA["Received Data"]
        TX_DATA["Transmitted Data"]
        HEX_RX["RX hexdata"]
        HEX_TX["TX hexdata"]
    end
    
    RX_DATA --> RECV
    TX_DATA --> SEND
    RECV --> HEX_RX
    SEND --> HEX_TX
    HEX_RX --> LOG
    HEX_TX --> LOG
    LOG --> FILE
```

**Sources:** [internalblue/socket_hooks.py:127-169]()

## Test Generation and Execution

### Automatic Test Suite Generation

The test framework automatically generates test suites from trace files in the `tests/traces/` directory structure:

```
tests/traces/
├── __init__.py
├── testwrapper.py
├── hcicore/
│   ├── example1.trace
│   └── example2.trace
├── macoscore/
│   ├── macos_test.trace
│   └── another_test.trace
└── adbcore/
    └── android_test.trace
```

### Test Generation Process

```mermaid
graph TB
    subgraph "Test Discovery"
        SCAN["Scan trace directories"]
        FILTER["Filter .trace files"]
        EXTRACT["Extract commands from #header"]
    end
    
    subgraph "Test Creation"
        GENERATE["generate_test_from_file()"]
        WRAPPER["Create test wrapper"]
        SUITE["Add to TestSuite"]
    end
    
    subgraph "Test Execution"
        RUNNER["unittest.TextTestRunner"]
        CLI["InternalBlueCLI"]
        REPLAY["ReplaySocket"]
    end
    
    SCAN --> FILTER
    FILTER --> EXTRACT
    EXTRACT --> GENERATE
    GENERATE --> WRAPPER
    WRAPPER --> SUITE
    SUITE --> RUNNER
    RUNNER --> CLI
    CLI --> REPLAY
```

**Sources:** [tests/traces/__init__.py:10-36](), [tests/traces/__init__.py:39-48]()

### Platform-Specific Test Execution

The framework maps trace directory names to platform-specific replay devices:

| Core Type | Replay Device | Directory |
|-----------|---------------|-----------|
| `hcicore` | `hci_replay` | `tests/traces/hcicore/` |
| `macoscore` | `macos_replay` | `tests/traces/macoscore/` |
| `adbcore` | `adb_replay` | `tests/traces/adbcore/` |

**Sources:** [tests/traces/testwrapper.py:32-36]()

## ReplaySocket Implementation

The `ReplaySocket` class provides deterministic replay functionality by replacing actual socket operations with recorded data:

### Replay Validation

```mermaid
graph TB
    subgraph "Send Operation Validation"
        SEND["send() called"]
        LOG_LOOKUP["Look up next log entry"]
        ASSERT_TX["Assert direction == TX"]
        COMPARE["Compare data with log"]
        ADVANCE["Advance log index"]
    end
    
    subgraph "Receive Operation Simulation"
        RECV["recv() called"]
        CHECK_RX["Check if next entry is RX"]
        RETURN_DATA["Return recorded data"]
        TIMEOUT["Raise socket.timeout()"]
    end
    
    subgraph "Error Handling"
        EXCEPTION["Exception in log"]
        RAISE_ERROR["Raise recorded error"]
    end
    
    SEND --> LOG_LOOKUP
    LOG_LOOKUP --> ASSERT_TX
    ASSERT_TX --> COMPARE
    COMPARE --> ADVANCE
    
    RECV --> CHECK_RX
    CHECK_RX --> RETURN_DATA
    CHECK_RX --> TIMEOUT
    
    ADVANCE --> EXCEPTION
    EXCEPTION --> RAISE_ERROR
```

**Sources:** [internalblue/socket_hooks.py:191-264]()

### Test Failure Detection

The framework integrates with InternalBlue's error handling through the `core.test_failed` attribute, which captures exceptions during replay:

**Sources:** [internalblue/socket_hooks.py:67-74](), [internalblue/socket_hooks.py:83-90]()

## Usage Examples

### Recording a Test Session

To record traffic for later replay, use the `TraceToFileHook`:

1. Initialize InternalBlue with trace recording
2. Execute desired commands
3. Traffic is automatically logged to the specified file

### Running Existing Tests

The test framework integrates with standard Python unittest discovery:

```bash
python -m pytest tests/traces/
python -m unittest tests.traces
```

### Creating New Test Cases

1. Record live session using `TraceToFileHook`
2. Add command header to trace file: `# command1; command2; quit`
3. Place trace file in appropriate platform directory
4. Tests are automatically discovered and executed

**Sources:** [tests/traces/testwrapper.py:49-58](), [tests/traces/__init__.py:39-48]()

---

# Page: Security Research Examples

# Security Research Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/eval_cyw20735/KNOB_PoC.py](examples/eval_cyw20735/KNOB_PoC.py)
- [examples/nexus5/KNOB_PoC.py](examples/nexus5/KNOB_PoC.py)
- [examples/nexus6p/KNOB_PoC.py](examples/nexus6p/KNOB_PoC.py)
- [examples/nexus6p/rand.py](examples/nexus6p/rand.py)
- [examples/nexus6p/randp.py](examples/nexus6p/randp.py)
- [examples/rpi3/KNOB_PoC.py](examples/rpi3/KNOB_PoC.py)
- [examples/rpi3p_rpi4/KNOB_PoC.py](examples/rpi3p_rpi4/KNOB_PoC.py)

</details>



This page documents security research examples and proof-of-concept implementations included with InternalBlue. These examples demonstrate the framework's capabilities for Bluetooth security research, vulnerability analysis, and hardware testing. The examples cover various attack techniques, platform-specific implementations, and analysis tools for Broadcom Bluetooth chips.

For information about the underlying framework architecture, see [Core Framework](#3). For platform-specific setup requirements, see [Platform-Specific Guides](#8).

## KNOB Attack Demonstrations

The Key Negotiation of Bluetooth (KNOB) attack examples demonstrate how InternalBlue can be used to implement and test Bluetooth encryption key negotiation vulnerabilities. These proof-of-concept implementations force vulnerable devices to negotiate with minimal key entropy.

### Attack Implementation Architecture

```mermaid
graph TB
    subgraph "KNOB Attack Components"
        PATCH["Firmware Patches"]
        MONITOR["HCI Monitoring"]
        CLI["CLI Integration"]
        CALLBACK["HCI Callbacks"]
    end
    
    subgraph "Target Functions"
        ENCRYPT_REQ["lm_SendLmpEncryptKeySizeReq"]
        GLOBAL_VAR["Global Key Entropy Variable"]
        HCI_CMD["HCI_Read_Encryption_Key_Size"]
    end
    
    subgraph "Platform Cores"
        ADB["ADBCore (Android)"]
        HCI["HCICore (Linux/Pi)"]
    end
    
    PATCH --> ENCRYPT_REQ
    PATCH --> GLOBAL_VAR
    MONITOR --> HCI_CMD
    CALLBACK --> MONITOR
    CLI --> CALLBACK
    
    ADB --> PATCH
    HCI --> PATCH
```

Sources: [examples/nexus5/KNOB_PoC.py:1-98](), [examples/rpi3p_rpi4/KNOB_PoC.py:1-92]()

### Platform-Specific Implementations

Each KNOB proof-of-concept is tailored to specific hardware platforms with different memory addresses and patching requirements:

| Platform | Core Class | Key Function Address | Global Variable Address | Special Considerations |
|----------|------------|---------------------|------------------------|----------------------|
| Nexus 5 | `ADBCore` | `0x5AED0` | `0x203797` | Android-specific |
| Nexus 6P | `ADBCore` | N/A (crashes) | `0x204147` | Function patch disabled |
| Raspberry Pi 3 | `HCICore` | `0x689F0` | `0x204127` | Linux BlueZ integration |
| Raspberry Pi 3+/4 | `HCICore` | `0x3B3D4` | `0x204A5F` | Updated memory layout |
| CYW20735 Eval | `HCICore` | `0x7402A` | `0x280F13` | Evaluation board |

Sources: [examples/nexus5/KNOB_PoC.py:43-47](), [examples/nexus6p/KNOB_PoC.py:46](), [examples/rpi3/KNOB_PoC.py:38-42](), [examples/rpi3p_rpi4/KNOB_PoC.py:38-42](), [examples/eval_cyw20735/KNOB_PoC.py:38-42]()

### KNOB Attack Implementation Flow

```mermaid
sequenceDiagram
    participant SCRIPT as "KNOB_PoC.py"
    participant CORE as "InternalBlue Core"
    participant FW as "Bluetooth Firmware"
    participant CLI as "InternalBlue CLI"
    
    SCRIPT->>CORE: Initialize platform core
    SCRIPT->>CORE: patchRom(function_addr, asm_patch)
    SCRIPT->>CORE: writeMem(global_var_addr, 0x01)
    SCRIPT->>CORE: registerHciCallback(hciKnobCallback)
    
    Note over SCRIPT,FW: Attack is now active
    
    CLI->>CORE: knob --hnd 0x0c
    CORE->>FW: HCI_Read_Encryption_Key_Size
    FW->>CORE: HCI Event Response
    CORE->>CLI: Display key size result
```

Sources: [examples/nexus5/KNOB_PoC.py:31-48](), [examples/rpi3p_rpi4/KNOB_PoC.py:27-42]()

### HCI Monitoring and Callback System

The KNOB examples implement sophisticated HCI monitoring through callback functions that parse encryption key size responses:

```mermaid
graph LR
    subgraph "HCI Event Processing"
        EVENT["HCI Event 0x0e"]
        PARSE["Parse Command Complete"]
        CHECK["Check Command 0x1408"]
        RESULT["Extract Key Size"]
    end
    
    subgraph "Callback Function Components"
        FILTER["hciKnobCallback"]
        VALIDATE["Event Type Validation"]
        EXTRACT["Data Extraction"]
        LOG["Result Logging"]
    end
    
    EVENT --> FILTER
    FILTER --> VALIDATE
    VALIDATE --> PARSE
    PARSE --> CHECK
    CHECK --> EXTRACT
    EXTRACT --> RESULT
    RESULT --> LOG
```

Sources: [examples/nexus5/KNOB_PoC.py:72-89](), [examples/rpi3p_rpi4/KNOB_PoC.py:66-83]()

The callback implementation in `hciKnobCallback` function monitors for HCI Command Complete events (`0x0e`) containing responses to `HCI_Read_Encryption_Key_Size` commands (`0x1408`) and extracts the negotiated key size from the response data.

## Random Number Generator Analysis

InternalBlue includes sophisticated tools for analyzing the random number generation capabilities of Bluetooth hardware. These examples demonstrate both hardware RNG and pseudo-random register analysis.

### Hardware RNG Analysis Architecture

```mermaid
graph TB
    subgraph "RNG Analysis Components"
        ASM["Assembly Snippets"]
        MEM["Memory Management"] 
        HCI["HCI Event System"]
        DATA["Data Collection"]
    end
    
    subgraph "Hardware Interfaces"
        RNG_REG["RNG Status Register (0x314008)"]
        REQ_REG["RNG Request Register (0x314004)"]
        VAL_REG["RNG Value Register (0x31400c)"]
        PSEUDO["Pseudo-Random Registers"]
    end
    
    subgraph "Analysis Pipeline"
        PATCH["Firmware Patching"]
        COLLECT["Data Collection Loop"]
        VALIDATE["Data Validation"]
        EXPORT["File Export"]
    end
    
    ASM --> RNG_REG
    ASM --> REQ_REG  
    ASM --> VAL_REG
    ASM --> PSEUDO
    
    PATCH --> ASM
    COLLECT --> MEM
    VALIDATE --> DATA
    EXPORT --> DATA
```

Sources: [examples/nexus6p/rand.py:41-127](), [examples/nexus6p/randp.py:35-113]()

### RNG Collection Implementation

The hardware RNG analysis uses inline assembly to directly access Broadcom's random number generation hardware:

```mermaid
flowchart TD
    START["Assembly Snippet Launch"]
    WAIT["Wait for RNG Ready (0x200fffff)"]
    REQUEST["Request New Entropy (0x314004=1)"]
    READ["Read RNG Value (0x31400c)"]
    STORE["Store to Memory Buffer"]
    MARK["Add Validation Byte (0x42)"]
    LOOP["Loop for Specified Rounds"]
    NOTIFY["Send HCI 'RAND' Event"]
    
    START --> WAIT
    WAIT --> REQUEST
    REQUEST --> READ
    READ --> STORE
    STORE --> MARK
    MARK --> LOOP
    LOOP --> WAIT
    LOOP --> NOTIFY
```

Sources: [examples/nexus6p/rand.py:69-98](), [examples/nexus6p/rand.py:102-124]()

### Memory Layout and Configuration

The RNG analysis tools use specific memory regions and configuration constants:

| Component | Address/Value | Purpose | File Reference |
|-----------|---------------|---------|----------------|
| `ASM_LOCATION_RNG` | `0x21F000` | Assembly code location | [rand.py:41]() |
| `MEM_RNG` | `ASM_LOCATION_RNG + 0xf0` | Data storage buffer | [rand.py:42]() |
| `MEM_ROUNDS` | `0x1000` | Collection iterations | [rand.py:43]() |
| `FUN_RNG` | `0x55FD6` | Original RNG function | [rand.py:44]() |
| Validation byte | `0x42` | Data integrity marker | [rand.py:91]() |

Sources: [examples/nexus6p/rand.py:41-44](), [examples/nexus6p/randp.py:35-39]()

### Pseudo-Random Register Analysis

The framework includes tools for analyzing various pseudo-random registers available in Broadcom chips:

```mermaid
graph LR
    subgraph "Pseudo-Random Sources"
        NBTC["dc_nbtc_clk_adr (0x318088)"]
        TIMER["timer1value_adr (0x32A004)"]
        FHOUT["dc_fhout_adr (0x3186A0)"]
        AGC["agcStatus_adr (0x31FC34)"]
        ANGLE["rxInitAngle_adr (0x31FFA0)"]
        FREQ["spurFreqErr1_adr (0x31F8A4)"]
        PSK["rxPskPhErr5_adr (0x31FD48)"]
    end
    
    subgraph "Analysis Process"
        SELECT["Register Selection"]
        SAMPLE["Continuous Sampling"]  
        VALIDATE["Data Validation"]
        EXPORT["Binary Export"]
    end
    
    NBTC --> SELECT
    TIMER --> SELECT
    FHOUT --> SELECT
    AGC --> SELECT
    ANGLE --> SELECT
    FREQ --> SELECT
    PSK --> SELECT
    
    SELECT --> SAMPLE
    SAMPLE --> VALIDATE
    VALIDATE --> EXPORT
```

Sources: [examples/nexus6p/randp.py:39-47]()

### Data Collection and Validation Pipeline

The RNG analysis implements a robust data collection pipeline with integrity validation:

```mermaid
sequenceDiagram
    participant SCRIPT as "RNG Script"
    participant CORE as "InternalBlue Core"  
    participant ASM as "Assembly Code"
    participant HW as "RNG Hardware"
    
    SCRIPT->>CORE: writeMem(ASM_LOCATION_RNG, code)
    SCRIPT->>CORE: patchRom(FUN_RNG, "bx lr")
    SCRIPT->>CORE: registerHciCallback(rngStatusCallback)
    
    loop Collection Rounds
        SCRIPT->>CORE: launchRam(ASM_LOCATION_RNG)
        ASM->>HW: Read RNG registers
        ASM->>CORE: Send 'RAND' HCI event
        CORE->>SCRIPT: Trigger callback
        SCRIPT->>CORE: readMem(MEM_RNG, data_size)
        SCRIPT->>SCRIPT: Validate 0x42 markers
    end
    
    SCRIPT->>SCRIPT: Export to binary file
```

Sources: [examples/nexus6p/rand.py:172-233](), [examples/nexus6p/randp.py:152-213]()

The validation system inserts `0x42` bytes every fifth position to detect memory corruption from other processes, ensuring data integrity during collection periods.

## Common Implementation Patterns

### Platform Detection and Core Selection

All security research examples follow a consistent pattern for platform detection and core initialization:

```mermaid
graph TD
    IMPORT["Import Platform Cores"]
    DETECT["Detect Available Devices"]
    SELECT["Select First Device"]
    CONNECT["Establish Connection"]
    VALIDATE["Validate Connection"]
    
    IMPORT --> DETECT
    DETECT --> SELECT
    SELECT --> CONNECT
    CONNECT --> VALIDATE
    
    subgraph "Core Types"
        ADB["ADBCore (Android)"]
        HCI["HCICore (Linux/Embedded)"]
    end
    
    IMPORT --> ADB
    IMPORT --> HCI
```

Sources: [examples/nexus5/KNOB_PoC.py:31-37](), [examples/rpi3p_rpi4/KNOB_PoC.py:27-33]()

### Assembly Integration and Memory Management

The examples demonstrate sophisticated assembly code integration using the `pwnlib.asm` module and InternalBlue's memory management capabilities:

| Operation | Method | Usage Pattern |
|-----------|--------|---------------|
| Code Assembly | `asm(code, vma=address)` | Compile ARM assembly |
| ROM Patching | `patchRom(address, patch)` | Modify firmware functions |
| Memory Writing | `writeMem(address, data)` | Write to RAM |
| Memory Reading | `readMem(address, length)` | Read from memory |
| RAM Execution | `launchRam(address)` | Execute custom code |

Sources: [examples/rpi3p_rpi4/KNOB_PoC.py:38-39](), [examples/nexus6p/rand.py:142-159]()

### HCI Event Handling and CLI Integration

The security research examples showcase advanced HCI event handling and CLI integration patterns:

```mermaid
graph TB
    subgraph "Event Handling"
        REGISTER["registerHciCallback()"]
        CALLBACK["Custom Callback Function"]
        PARSE["Event Parsing Logic"]
        RESPONSE["Response Processing"]
    end
    
    subgraph "CLI Integration"
        CMDSET["CommandSet Class"]
        PARSER["Argument Parser"]
        COMMAND["CLI Command Method"]
        NAMESPACE["CLI Namespace"]
    end
    
    REGISTER --> CALLBACK
    CALLBACK --> PARSE
    PARSE --> RESPONSE
    
    CMDSET --> PARSER
    PARSER --> COMMAND
    COMMAND --> NAMESPACE
    
    RESPONSE --> COMMAND
```

Sources: [examples/nexus5/KNOB_PoC.py:61-69](), [examples/rpi3p_rpi4/KNOB_PoC.py:55-63](), [examples/nexus5/KNOB_PoC.py:92-97]()

These examples provide comprehensive templates for implementing security research tools using InternalBlue's capabilities, demonstrating both attack implementation and hardware analysis techniques across multiple Broadcom Bluetooth platforms.

---

# Page: KNOB Attack Demonstrations

# KNOB Attack Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/eval_cyw20735/KNOB_PoC.py](examples/eval_cyw20735/KNOB_PoC.py)
- [examples/nexus5/KNOB_PoC.py](examples/nexus5/KNOB_PoC.py)
- [examples/nexus6p/KNOB_PoC.py](examples/nexus6p/KNOB_PoC.py)
- [examples/nexus6p/rand.py](examples/nexus6p/rand.py)
- [examples/nexus6p/randp.py](examples/nexus6p/randp.py)
- [examples/rpi3/KNOB_PoC.py](examples/rpi3/KNOB_PoC.py)
- [examples/rpi3p_rpi4/KNOB_PoC.py](examples/rpi3p_rpi4/KNOB_PoC.py)
- [examples/s8/BLE_Reception_PoC.py](examples/s8/BLE_Reception_PoC.py)
- [examples/s8/KNOB_PoC.py](examples/s8/KNOB_PoC.py)
- [examples/s8/randp.py](examples/s8/randp.py)

</details>



This page documents InternalBlue's implementation of KNOB (Key Negotiation of Bluetooth) attack proof-of-concepts across multiple platforms. The KNOB attack exploits the Bluetooth BR/EDR key negotiation process to force the use of weak encryption keys, making encrypted connections vulnerable to brute-force attacks.

For information about other security research examples, see [CVE Exploits and Vulnerability Research](#6.2). For general vulnerability research capabilities, see [Security Research Examples](#6).

## Attack Overview

The KNOB attack targets the Bluetooth Classic (BR/EDR) encryption key negotiation process. During connection establishment, Bluetooth devices negotiate the entropy (length) of the encryption key through LMP (Link Manager Protocol) messages. The attack forces both devices to accept a minimum key entropy of 1 byte, making the resulting 1-byte encryption key trivial to brute-force.

```mermaid
flowchart TD
    A["Device A"] --> B["LMP_encryption_key_size_req"]
    B --> C["Negotiate Key Entropy"]
    C --> D["Device B"]
    D --> E["LMP_encryption_key_size_rsp"]
    E --> F["Agreed Key Entropy"]
    
    G["KNOB Attack"] --> H["Patch lm_SendLmpEncryptKeySizeReq"]
    H --> I["Force entropy = 1 byte"]
    I --> J["Vulnerable Connection"]
    
    style G fill:#ffebee
    style I fill:#ffebee
    style J fill:#ffebee
```

**Sources:** [examples/rpi3p_rpi4/KNOB_PoC.py:17-25](), [examples/nexus5/KNOB_PoC.py:20-28]()

## Platform Support

InternalBlue provides KNOB attack implementations for multiple platforms, each targeting specific Broadcom Bluetooth chipsets and firmware versions.

| Platform | Core Type | Target Devices | Patch Address | Global Variable |
|----------|-----------|----------------|---------------|-----------------|
| Raspberry Pi 3/4 | `HCICore` | BCM43455 | 0x3B3D4 | 0x204A5F |
| Raspberry Pi 3 | `HCICore` | BCM43430 | 0x689F0 | 0x204127 |
| Nexus 5 | `ADBCore` | BCM4335 | 0x5AED0 | 0x203797 |
| Nexus 6P | `ADBCore` | BCM4358 | (disabled) | 0x204147 |
| Samsung Galaxy S8 | `ADBCore` | BCM4361 | 0x530F6 | 0x255E8F |
| CYW20735 Eval Board | `HCICore` | CYW20735 | 0x7402A | 0x280F13 |

**Sources:** [examples/rpi3p_rpi4/KNOB_PoC.py:38-42](), [examples/nexus5/KNOB_PoC.py:43-47](), [examples/s8/KNOB_PoC.py:39-43]()

## Technical Implementation

### Core Components

The KNOB attack implementation consists of several key components that work together to modify the Bluetooth firmware's key negotiation behavior.

```mermaid
classDiagram
    class InternalBlueCore {
        +connect()
        +patchRom(address, patch)
        +writeMem(address, data)
        +registerHciCallback()
        +sendHciCommand()
    }
    
    class KnobCommands {
        +knob_parser: ArgumentParser
        +work(args)
    }
    
    class hciKnobCallback {
        +process_hci_event()
        +check_encryption_key_size()
    }
    
    InternalBlueCore --> KnobCommands : "CLI integration"
    InternalBlueCore --> hciKnobCallback : "HCI monitoring"
    
    note for InternalBlueCore "Platform-specific:\nADBCore (Android)\nHCICore (Linux)"
```

**Sources:** [examples/rpi3p_rpi4/KNOB_PoC.py:27-33](), [examples/nexus5/KNOB_PoC.py:31-37]()

### Firmware Modification Strategy

The attack implements two complementary modifications to the Bluetooth firmware:

1. **Function Patching**: Modifies `lm_SendLmpEncryptKeySizeReq` to force `r2` register to `0x1`
2. **Global Variable Override**: Sets the global key entropy setting to 1 byte

```mermaid
flowchart LR
    A["Original Function"] --> B["lm_SendLmpEncryptKeySizeReq"]
    B --> C["Normal Key Negotiation"]
    
    D["Patched Function"] --> E["mov r2, #0x1"]
    E --> F["Force 1-byte entropy"]
    
    G["Global Variable"] --> H["Memory Write"]
    H --> I["Backup enforcement"]
    
    style D fill:#ffebee
    style E fill:#ffebee
    style F fill:#ffebee
```

**Sources:** [examples/rpi3p_rpi4/KNOB_PoC.py:38-42](), [examples/s8/KNOB_PoC.py:39-43]()

### Platform-Specific Implementations

#### Android Devices (ADBCore)

Android implementations use `ADBCore` for communication and require specific considerations for monitoring LMP traffic.

```python
# Platform initialization pattern
internalblue = ADBCore(serial=True)  # or False for non-custom bluetooth.default.so
internalblue.interface = internalblue.device_list()[0][1]
```

**Sources:** [examples/nexus5/KNOB_PoC.py:31-32](), [examples/s8/KNOB_PoC.py:28-29]()

#### Linux Devices (HCICore)

Linux implementations use `HCICore` with BlueZ integration for direct HCI socket communication.

```python
# Platform initialization pattern  
internalblue = HCICore()
internalblue.interface = internalblue.device_list()[0][1]
```

**Sources:** [examples/rpi3p_rpi4/KNOB_PoC.py:27-28](), [examples/eval_cyw20735/KNOB_PoC.py:27-28]()

## Debugging and Monitoring

### HCI Callback System

The attack includes comprehensive debugging capabilities through HCI event monitoring. The `hciKnobCallback` function intercepts HCI events to verify attack success.

```mermaid
sequenceDiagram
    participant CLI as "CLI Command"
    participant HCI as "HCI Layer"
    participant FW as "Firmware"
    participant CB as "hciKnobCallback"
    
    CLI->>HCI: sendHciCommand(Encryption_Key_Size)
    HCI->>FW: HCI_Read_Encryption_Key_Size
    FW->>CB: HCI_Event (0x0e)
    CB->>CB: Check opcode 0x1408
    CB->>CLI: Log key size result
```

**Sources:** [examples/rpi3p_rpi4/KNOB_PoC.py:66-83](), [examples/nexus5/KNOB_PoC.py:72-89]()

### CLI Integration

The `KnobCommands` class extends the InternalBlue CLI with attack-specific debugging commands.

**Key Functions:**
- `knob_parser`: Argument parser for connection handle specification
- `work()` method: Executes key size queries for debugging
- Handle-based debugging: Allows testing specific connection handles

**Sources:** [examples/rpi3p_rpi4/KNOB_PoC.py:55-63](), [examples/s8/KNOB_PoC.py:56-64]()

### Error Handling

The callback system provides detailed error reporting for troubleshooting:

- **Error Code 0x12**: No encrypted connection or invalid handle
- **Success Cases**: Reports actual negotiated key size
- **Connection Guidance**: Provides troubleshooting steps

**Sources:** [examples/rpi3p_rpi4/KNOB_PoC.py:76-81](), [examples/nexus5/KNOB_PoC.py:82-87]()

## Platform-Specific Considerations

### Nexus 6P Special Case

The Nexus 6P implementation includes a notable deviation where the function patch is disabled due to stability issues.

```python
# Function patch commented out due to crashes
# patch = asm("mov r2, #0x1", vma=0x4BC6E)
# internalblue.patchRom(0x4BC6E, patch)
# Only global variable modification is used
```

**Sources:** [examples/nexus6p/KNOB_PoC.py:41-43]()

### Android Monitoring Requirements

Android devices require additional setup for comprehensive LMP monitoring:

- Modified `bluetooth.default.so` for diagnostic LMP mode
- Serial connection configuration based on modification status
- Platform-specific guidance for traffic analysis

**Sources:** [examples/nexus5/KNOB_PoC.py:50-58](), [examples/s8/KNOB_PoC.py:45-53]()

## Usage Workflow

```mermaid
flowchart TD
    A["Initialize Platform Core"] --> B["Connect to Device"]
    B --> C["Install Function Patch"]
    C --> D["Set Global Variable"]
    D --> E["Register HCI Callback"]
    E --> F["Enter CLI Mode"]
    F --> G["Execute KNOB Command"]
    G --> H["Monitor Connection"]
    
    I["Target Device"] --> J["Attempt Connection"]
    J --> K["Vulnerable if Successful"]
    
    style C fill:#ffebee
    style D fill:#ffebee
    style K fill:#ffebee
```

**Sources:** [examples/rpi3p_rpi4/KNOB_PoC.py:35-52](), [examples/nexus5/KNOB_PoC.py:40-58]()

---

# Page: CVE Exploits and Vulnerability Research

# CVE Exploits and Vulnerability Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/eval_cyw20735/BLE_Reception_PoC.py](examples/eval_cyw20735/BLE_Reception_PoC.py)
- [examples/eval_cyw20735/CVE_2018_19860_Crash_on_Connect.py](examples/eval_cyw20735/CVE_2018_19860_Crash_on_Connect.py)
- [examples/eval_cyw20735/rand.py](examples/eval_cyw20735/rand.py)
- [examples/nexus5/BLE_Reception_PoC.py](examples/nexus5/BLE_Reception_PoC.py)
- [examples/nexus5/CVE_2018_19860_Crash_on_Connect.py](examples/nexus5/CVE_2018_19860_Crash_on_Connect.py)
- [examples/nexus5/CVE_2018_5383_Invalid_Curve_Attack_PoC.py](examples/nexus5/CVE_2018_5383_Invalid_Curve_Attack_PoC.py)
- [examples/nexus5/LMP_MAC_Address_Filter.py](examples/nexus5/LMP_MAC_Address_Filter.py)
- [examples/nexus5/NiNo_PoC.py](examples/nexus5/NiNo_PoC.py)
- [examples/nexus5/rand.py](examples/nexus5/rand.py)
- [examples/nexus5/randp.py](examples/nexus5/randp.py)

</details>



This document covers InternalBlue's capabilities for implementing and demonstrating known Bluetooth vulnerabilities and conducting security research. The examples provided serve as proof-of-concepts for specific CVEs and demonstrate various attack techniques against Bluetooth implementations.

For KNOB (Key Negotiation of Bluetooth) attack demonstrations, see [KNOB Attack Demonstrations](#6.1). For Apple-specific protocol research including MagicPairing exploits, see [MagicPairing and Apple Protocol Research](#6.3). For hardware analysis tools used in vulnerability research, see [Random Number Generator Analysis](#7.1) and [BLE Reception and Traffic Analysis](#7.2).

## CVE-2018-5383: Invalid Curve Attack

CVE-2018-5383 is a critical vulnerability in Bluetooth BR/EDR and LE secure pairing that allows an attacker to overwrite the y-coordinate of an elliptic curve point during key exchange. InternalBlue provides a complete proof-of-concept implementation for this vulnerability.

### Attack Implementation Architecture

```mermaid
graph TB
    subgraph "CVE-2018-5383 Implementation Flow"
        HookInstall["Hook Installation"]
        PkRecvHook["pk_recv_hook<br/>Address: 0x2FED8"]
        PkSendHook["pk_send_hook<br/>Address: 0x030098"]
        GenPrivKey["gen_priv_key<br/>Address: 0x48eba"]
    end
    
    subgraph "Attack Components"
        YCoordOverwrite["Y-Coordinate Overwrite<br/>Set to Zero"]
        EvenPrivKey["Even Private Key<br/>Generation"]
        PairingForce["Force New Keypair<br/>HCI_Write_Simple_Pairing_Mode"]
    end
    
    subgraph "Memory Layout"
        HooksLoc["HOOKS_LOCATION<br/>0xd7800"]
        PkCoord["Public Key Coordinates<br/>0x205614 + 24 bytes"]
        ConnStruct["Connection Structure<br/>Offset 170"]
    end
    
    HookInstall --> PkRecvHook
    HookInstall --> PkSendHook  
    HookInstall --> GenPrivKey
    
    PkRecvHook --> YCoordOverwrite
    PkSendHook --> YCoordOverwrite
    GenPrivKey --> EvenPrivKey
    
    YCoordOverwrite --> PairingForce
    EvenPrivKey --> PairingForce
    
    PkRecvHook --> HooksLoc
    PkSendHook --> HooksLoc
    GenPrivKey --> HooksLoc
    
    YCoordOverwrite --> PkCoord
    YCoordOverwrite --> ConnStruct
```

The attack operates by installing three main hooks in the Bluetooth firmware:

**Public Key Reception Hook (`pk_recv_hook`)**: Intercepts received public key coordinates and overwrites the y-coordinate with zero, targeting the elliptic curve point validation process.

**Public Key Transmission Hook (`pk_send_hook`)**: Modifies outgoing public key coordinates before transmission, ensuring the victim receives an invalid curve point.

**Private Key Generation Hook (`gen_priv_key`)**: Forces generation of even private keys only, which combined with the invalid curve attack creates a predictable shared secret.

Sources: [examples/nexus5/CVE_2018_5383_Invalid_Curve_Attack_PoC.py:1-121]()

### Assembly Implementation Details

The core vulnerability exploitation is implemented in ARM assembly code that directly manipulates memory addresses within the Bluetooth controller firmware:

| Component | Address | Function |
|-----------|---------|----------|
| PK_RECV_HOOK_ADDRESS | 0x2FED8 | Intercepts incoming public keys |
| PK_SEND_HOOK_ADDRESS | 0x030098 | Modifies outgoing public keys |
| GEN_PRIV_KEY_ADDRESS | 0x48eba | Hooks private key generation |
| HOOKS_LOCATION | 0xd7800 | Assembly code storage location |

The attack requires firmware-specific addresses and is demonstrated on the BCM4335C0 chip found in Nexus 5 devices. The implementation uses `internalblue.patchRom()` to install branch instructions that redirect execution to the custom assembly hooks.

Sources: [examples/nexus5/CVE_2018_5383_Invalid_Curve_Attack_PoC.py:16-105]()

## CVE-2018-19860: LMP Vendor Command Vulnerability

CVE-2018-19860 demonstrates a crash vulnerability triggered by sending malformed Link Manager Protocol (LMP) vendor-specific commands during connection establishment. InternalBlue provides implementations for both CYW20735 evaluation boards and Nexus 5 devices.

### LMP Vendor Command Attack Flow

```mermaid
graph TB
    subgraph "CVE-2018-19860 Attack Architecture"
        ConnReq["Connection Request<br/>lm_SendLmpHostConnectionReq"]
        VscIterate["vsc_iterate Loop<br/>LMP_VSC_CMD_START to END"]
        SendLmp["send_lmp Function<br/>DHM_LMPTx / send_LMP_packet"]
        TableLookup["LMP Table Lookup<br/>lm_BPCS_GetLmpInfoTypeFilter"]
    end
    
    subgraph "Attack Parameters"
        StartCmd["LMP_VSC_CMD_START<br/>0x0f (configurable)"]
        EndCmd["LMP_VSC_CMD_END<br/>0x09/0x06 (configurable)"]
        VendorId["Vendor ID Change<br/>Cypress → Broadcom"]
        BufferAlloc["Buffer Allocation<br/>lm_allocLmpBlock / malloc_0x20"]
    end
    
    subgraph "Target Vulnerability"
        TableCorrupt["Invalid Table Lookup<br/>Undefined LMP Commands"]
        CrashTrigger["Target Device Crash<br/>Upon Connection"]
        CompatCheck["Compatibility Bypass<br/>Vendor ID Spoofing"]
    end
    
    ConnReq --> VscIterate
    VscIterate --> SendLmp
    SendLmp --> TableLookup
    
    StartCmd --> VscIterate
    EndCmd --> VscIterate
    VendorId --> CompatCheck
    BufferAlloc --> SendLmp
    
    TableLookup --> TableCorrupt
    TableCorrupt --> CrashTrigger
    VendorId --> CompatCheck
```

### Platform-Specific Implementations

The vulnerability demonstration includes two platform-specific implementations with different memory addresses and function calls:

**CYW20735 Evaluation Board Implementation**:
- `HOOK_VSC_EXISTS`: 0xABDF6 (`lm_SendLmpHostConnectionReq`)
- `ASM_LOCATION_VSC_EXISTS`: 0x00218300
- Buffer allocation: `lm_allocLmpBlock` (0x8691E)
- LMP transmission: `DHM_LMPTx` (0x3453E)

**Nexus 5 Implementation**:  
- `HOOK_VSC_EXISTS`: 0x586E6 (`send_LMP_host_connection_req_586E6`)
- `ASM_LOCATION_VSC_EXISTS`: 0x00211900
- Buffer allocation: `malloc_0x20_bloc_buffer_memzero` (0x3F17E)
- LMP transmission: `send_LMP_packet` (0xf81a)

Sources: [examples/eval_cyw20735/CVE_2018_19860_Crash_on_Connect.py:31-83](), [examples/nexus5/CVE_2018_19860_Crash_on_Connect.py:30-80]()

### Vendor ID Spoofing

Both implementations include vendor ID spoofing to bypass compatibility checks. The CYW20735 implementation changes the vendor ID from Cypress to Broadcom at address 0x2020f0, allowing the attack to work against older devices that only accept LMP BPCS (Bluetooth Packet Classification Service) from Broadcom vendors.

Sources: [examples/eval_cyw20735/CVE_2018_19860_Crash_on_Connect.py:125-128]()

## Additional Security Research Examples

### NiNo (No Input No Output) Attack

The NiNo attack demonstrates a man-in-the-middle vulnerability where an attacker falsely advertises that a device has no input/output capabilities, forcing Bluetooth pairing into "Just Works" mode which is susceptible to MITM attacks.

```mermaid
graph LR
    subgraph "NiNo Attack Implementation"
        IoCapResp["IO Capability Response<br/>sp_sm_io_cap_req_reply"]
        HookAddr["HOOK_IO_CAP_RESP<br/>Address: 0x303D4"]
        AsmLoc["ASM_LOCATION_IO_CAP_RESP<br/>0x00211800"]
    end
    
    subgraph "Capability Manipulation"
        IoCapVar["io_caps__auth_req_20387D<br/>Memory Address: 0x20387D"]
        NoInput["IO Capability Override<br/>0x03: NoInputNoOutput"]
        AuthReq["Authentication Requirement<br/>0x00: No MITM Protection"]
    end
    
    subgraph "Pairing Modes"
        JustWorks["Just Works Mode<br/>Automatic Accept"]
        SecurePair["Secure Simple Pairing<br/>Without User Verification"]
        MitmVuln["MITM Vulnerability<br/>No Authentication"]
    end
    
    IoCapResp --> HookAddr
    HookAddr --> AsmLoc
    AsmLoc --> IoCapVar
    
    IoCapVar --> NoInput
    NoInput --> AuthReq
    
    AuthReq --> JustWorks
    JustWorks --> SecurePair
    SecurePair --> MitmVuln
```

The attack modifies the I/O capability advertisement by hooking the simple pairing state machine and overwriting the capability value to 0x03 (NoInputNoOutput), forcing vulnerable devices to accept pairing without proper user verification.

Sources: [examples/nexus5/NiNo_PoC.py:42-65]()

### LMP MAC Address Filtering

This security research tool implements MAC address filtering at the LMP (Link Manager Protocol) level, allowing researchers to create whitelists of trusted devices and automatically reject connections from unauthorized addresses.

```mermaid
graph TB
    subgraph "LMP MAC Address Filter"
        LmpDispatcher["LMP Dispatcher<br/>Function: 0x3f3f4"]
        FilterHook["lmp_dispatcher_filter<br/>ASM_LOCATION: 0x00211900"]
        ConnStruct["Connection Structure<br/>get_ptr_to_connection_struct_from_index_42C04"]
    end
    
    subgraph "Whitelist Processing"
        WhitelistData["Whitelist Storage<br/>Embedded MAC Addresses"]
        MacComparison["MAC Address Comparison<br/>BD_ADDR: connection[0x28:0x2E]"]
        ValidationLoop["whitelist_loop<br/>6-byte MAC validation"]
    end
    
    subgraph "Access Control"
        MacValid["mac_valid<br/>Return to Original Logic"]
        MacInvalid["all_macs_invalid<br/>Send LMP_not_accepted"]
        ConnectionReject["Connection Rejection<br/>Prevent Parsing"]
    end
    
    LmpDispatcher --> FilterHook
    FilterHook --> ConnStruct
    ConnStruct --> WhitelistData
    
    WhitelistData --> MacComparison
    MacComparison --> ValidationLoop
    ValidationLoop --> MacValid
    ValidationLoop --> MacInvalid
    
    MacValid --> LmpDispatcher
    MacInvalid --> ConnectionReject
```

The filter operates by intercepting LMP packet processing before the main dispatcher and comparing the connection's BD_ADDR (Bluetooth Device Address) against a predefined whitelist embedded in the assembly code.

Sources: [examples/nexus5/LMP_MAC_Address_Filter.py:16-92]()

### BLE Reception Analysis

InternalBlue provides tools for analyzing BLE (Bluetooth Low Energy) connection events and reception statistics, useful for vulnerability research and protocol analysis. The implementation hooks the `_connTaskRxDone` function to capture connection state information.

| Platform | Hook Address | Function | Data Captured |
|----------|--------------|----------|---------------|
| Nexus 5 | 0x224DEA | `_connTaskRxDone` | RSSI, Channel Map, Event Counter |
| CYW20735 | Multiple | Generated Patches | LE Connection Statistics |

The BLE reception analysis captures detailed connection state including NESN/SN (Next Expected Sequence Number/Sequence Number) fields, channel maps, and RSSI values for each connection event, providing insights into link quality and potential attack vectors.

Sources: [examples/nexus5/BLE_Reception_PoC.py:27-81](), [examples/eval_cyw20735/BLE_Reception_PoC.py:28-38]()

---

# Page: MagicPairing and Apple Protocol Research

# MagicPairing and Apple Protocol Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/magicpairing/BTConnection.py](examples/magicpairing/BTConnection.py)
- [examples/magicpairing/InternalBlueL2CAP.py](examples/magicpairing/InternalBlueL2CAP.py)
- [examples/magicpairing/README.md](examples/magicpairing/README.md)
- [examples/magicpairing/mp_pocs.py](examples/magicpairing/mp_pocs.py)

</details>



This page documents InternalBlue's capabilities for researching Apple's proprietary MagicPairing protocol and associated security vulnerabilities. The MagicPairing research framework provides proof-of-concept implementations for various discovered vulnerabilities in Apple's Bluetooth pairing mechanism.

For general Bluetooth security research capabilities, see [Security Research Examples](#6). For platform-specific Apple device setup, see [iOS Development](#8.1) and [macOS Development](#8.2).

## Research Overview

The MagicPairing research is based on academic work investigating Apple's proprietary Bluetooth pairing protocol, which enables seamless device pairing across the Apple ecosystem. The research identified multiple critical vulnerabilities affecting iOS and macOS devices, ranging from denial-of-service attacks to remote crashes.

### MagicPairing Research Framework Architecture

```mermaid
graph TB
    subgraph "MagicPairing PoC Framework"
        POCS["mp_pocs.py<br/>Main PoC Runner"]
        VULNS["VULNS Array<br/>Vulnerability Definitions"]
    end
    
    subgraph "Bluetooth Communication Layer"
        L2CAP["L2CAPManager<br/>Channel Management"]
        BTCONN["BluetoothConnection<br/>Connection Handling"]
        SIGNAL["L2CAPSignalChannel<br/>Signaling Protocol"]
    end
    
    subgraph "InternalBlue Core"
        IOSCORE["iOSCore<br/>iOS Transport"]
        MACOSCORE["macOSCore<br/>macOS Transport"]
        HCI["HCI Commands<br/>Low-level Control"]
    end
    
    subgraph "Target Devices"
        IPHONE["iPhone Devices<br/>iOS Targets"]
        MACBOOK["MacBook Devices<br/>macOS Targets"]
        AIRPODS["AirPods<br/>Peripheral Targets"]
    end
    
    POCS --> VULNS
    POCS --> L2CAP
    L2CAP --> BTCONN
    L2CAP --> SIGNAL
    BTCONN --> IOSCORE
    BTCONN --> MACOSCORE
    IOSCORE --> HCI
    MACOSCORE --> HCI
    
    L2CAP --> IPHONE
    L2CAP --> MACBOOK
    L2CAP --> AIRPODS
```

Sources: [examples/magicpairing/mp_pocs.py:1-171](), [examples/magicpairing/InternalBlueL2CAP.py:1-73](), [examples/magicpairing/BTConnection.py:1-245]()

## Vulnerability Categories

The research framework implements multiple categories of vulnerabilities targeting different aspects of Apple's MagicPairing protocol and L2CAP implementation.

### Vulnerability Classification

| Category | Vulnerability ID | Target Platform | Attack Vector | Impact |
|----------|------------------|-----------------|---------------|---------|
| MagicPairing | MP1, MP3 | iOS, macOS | RatchetAESSIV | Remote Crash |
| MagicPairing | MP2, MP4 | iOS, macOS | Hint Processing | Remote Crash |
| MagicPairing | MP5 | iOS | RatchetAESSIV | Remote Crash |
| MagicPairing | MP6 | iOS | Assertion Failure | Remote Crash |
| MagicPairing | MP7 | macOS | Ratcheting Loop | Denial of Service |
| MagicPairing | MP8 | iOS/macOS | Lockout | Persistent DoS |
| L2CAP | L2CAP1 | AirPods | L2CAP Processing | Remote Crash |
| L2CAP | L2CAP2 | iOS/macOS | NULL Pointer | Remote Crash |

Sources: [examples/magicpairing/mp_pocs.py:12-96]()

### Vulnerability Implementation Details

```mermaid
graph LR
    subgraph "RatchetAESSIV_Attacks"
        MP1["MP1: iOS RatchetAESSIV<br/>Code: 0xa8"]
        MP3["MP3: macOS RatchetAESSIV<br/>Code: 0x0"]
        MP5["MP5: iOS RatchetAESSIV<br/>Code: 0x10d"]
    end
    
    subgraph "Hint_Processing_Attacks"
        MP2["MP2: iOS Hint Crash<br/>Code: 0x1"]
        MP4["MP4: macOS Hint Crash<br/>Code: 0x0"]
    end
    
    subgraph "L2CAP_Attacks"
        L2CAP1["L2CAP1: AirPods Crash<br/>Empty Payload"]
        L2CAP2["L2CAP2: NULL Pointer<br/>Classic/BLE Variants"]
    end
    
    subgraph "DoS_Attacks"
        MP6["MP6: Assertion Failure<br/>iOS Specific"]
        MP7["MP7: Ratcheting Loop<br/>macOS DoS"]
    end
    
    subgraph "Attack_Vectors"
        CID30["CID 0x30<br/>MagicPairing Channel"]
        CID02["CID 0x02<br/>L2CAP Signaling"]
        MTU["MTU Manipulation<br/>Ping Trick"]
    end
    
    MP1 --> CID30
    MP3 --> CID30
    MP5 --> CID30
    MP2 --> CID30
    MP4 --> CID30
    MP6 --> CID30
    MP7 --> CID30
    
    L2CAP1 --> CID30
    L2CAP2 --> CID02
    
    CID30 --> MTU
```

Sources: [examples/magicpairing/mp_pocs.py:12-96]()

## Implementation Architecture

### Bluetooth Connection Management

The `BluetoothConnection` class provides comprehensive Bluetooth connection handling for both Classic Bluetooth and Bluetooth Low Energy (BLE) connections.

**Key Components:**

- **Connection Types**: Supports `CONNECTION_TYPE_CLASSIC` (0) and `CONNECTION_TYPE_BLE` (1)
- **Authentication**: Implements pairing, authentication, and encryption workflows
- **HCI Event Handling**: Processes connection events, authentication, and encryption state changes
- **Reconnection Logic**: Automatic reconnection with configurable retry limits

```mermaid
flowchart TD
    subgraph "BluetoothConnection_Workflow"
        INIT["__init__<br/>Initialize Connection"]
        CONNECT["connect()<br/>Establish Connection"]
        TYPE_CHECK{"connection_type<br/>Classic or BLE?"}
        CLASSIC_CONN["connectToRemoteDevice<br/>Classic Connection"]
        BLE_CONN["connectToRemoteLEDevice<br/>BLE Connection"]
        WAIT_HANDLE["Wait for handle<br/>Connection Complete"]
        AUTH["Authentication<br/>If Required"]
        ENCRYPT["Encryption<br/>If Required"]
    end
    
    subgraph "HCI_Event_Handlers"
        CONN_COMPLETE["Connection Complete<br/>Event 3"]
        DISCONN_COMPLETE["Disconnection Complete<br/>Event 5"]
        AUTH_COMPLETE["Authentication Complete<br/>Event 6"]
        ENCRYPT_CHANGE["Encryption Change<br/>Event 8"]
        LE_EVENTS["LE Events<br/>Event 0x3e"]
    end
    
    INIT --> CONNECT
    CONNECT --> TYPE_CHECK
    TYPE_CHECK -->|"Classic"| CLASSIC_CONN
    TYPE_CHECK -->|"BLE"| BLE_CONN
    CLASSIC_CONN --> WAIT_HANDLE
    BLE_CONN --> WAIT_HANDLE
    WAIT_HANDLE --> AUTH
    AUTH --> ENCRYPT
    
    CONN_COMPLETE --> WAIT_HANDLE
    AUTH_COMPLETE --> ENCRYPT
    ENCRYPT_CHANGE --> ENCRYPT
```

Sources: [examples/magicpairing/BTConnection.py:20-245]()

### L2CAP Protocol Implementation

The `L2CAPManager` class handles Layer 2 Control and Adaptation Protocol communication, enabling data transmission over specific Channel IDs (CIDs).

**Key Features:**

- **Channel Management**: Registers handlers for specific CIDs
- **Data Transmission**: `sendData()` method with MTU considerations
- **Reception Handling**: Processes incoming L2CAP packets and routes to appropriate handlers
- **MTU Manipulation**: Uses MagicPairing Ping trick to increase MTU size

Sources: [examples/magicpairing/InternalBlueL2CAP.py:13-73]()

## Proof-of-Concept Execution

### PoC Runner Implementation

The `mp_pocs.py` script provides an interactive framework for executing vulnerability proof-of-concepts against target devices.

**Execution Flow:**

1. **Device Selection**: Choose target InternalBlue device interface
2. **Vulnerability Selection**: Interactive menu for choosing specific PoC
3. **Address Configuration**: Optional Bluetooth address modification for certain PoCs
4. **Target Connection**: Establish connection to target device
5. **MTU Manipulation**: Increase L2CAP MTU if required by PoC
6. **Payload Transmission**: Send vulnerability-specific payload

```mermaid
sequenceDiagram
    participant USER as "User"
    participant POCS as "mp_pocs.py"
    participant CORE as "iOSCore"
    participant L2CAP as "L2CAPManager"
    participant TARGET as "Target Device"
    
    USER->>POCS: "Run PoC Script"
    POCS->>CORE: "device_list()"
    CORE->>POCS: "Available Devices"
    POCS->>USER: "Device Selection Menu"
    USER->>POCS: "Select Device"
    
    POCS->>USER: "Vulnerability Selection Menu"
    USER->>POCS: "Select Vulnerability"
    
    alt Address Change Required
        POCS->>USER: "Provide New Address"
        USER->>POCS: "New Bluetooth Address"
        POCS->>CORE: "sendHciCommand(0xfc01, addr)"
    end
    
    POCS->>USER: "Target Address"
    USER->>POCS: "Target Bluetooth Address"
    
    POCS->>L2CAP: "BluetoothConnection()"
    L2CAP->>TARGET: "connect()"
    TARGET->>L2CAP: "Connection Established"
    
    alt MTU Increase Required
        L2CAP->>TARGET: "MagicPairing Ping (F00000)"
        TARGET->>L2CAP: "MTU Increased"
    end
    
    L2CAP->>TARGET: "Vulnerability Payload"
    TARGET->>L2CAP: "Crash/DoS/Response"
```

Sources: [examples/magicpairing/mp_pocs.py:108-171]()

### Usage Instructions

**Prerequisites:**
- InternalBlue-compatible iOS or macOS device
- Target Apple device for testing
- Appropriate platform core configured

**Basic Usage:**
```bash
python3 mp_pocs.py
```

**Interactive Options:**
1. Device selection from available InternalBlue interfaces
2. Vulnerability selection from 11 available PoCs
3. Optional Bluetooth address modification
4. Target device address specification

**Supported Platforms:**
- **iOS Core**: Default configuration for iOS devices
- **macOS Core**: Change `iOSCore()` to `macOSCore()` for macOS testing
- **Target Compatibility**: iOS devices, macOS devices, AirPods

Sources: [examples/magicpairing/README.md:1-9](), [examples/magicpairing/mp_pocs.py:109-117]()

## Academic Research Background

This implementation is based on the WiSec paper "MagicPairing: Apple's Take on Securing Bluetooth Peripherals" which investigated security vulnerabilities in Apple's proprietary MagicPairing protocol. The research identified critical flaws in Apple's implementation that enable remote attacks against Apple devices through Bluetooth communication.

**Research Contributions:**
- Identification of 8 MagicPairing-specific vulnerabilities (MP1-MP8)
- Discovery of 2 L2CAP implementation flaws (L2CAP1-L2CAP2)
- Development of practical proof-of-concept exploits
- Analysis of Apple's Bluetooth security architecture

Sources: [examples/magicpairing/README.md:3-4]()

---

# Page: Hardware Analysis Tools

# Hardware Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/eval_cyw20719/rand.py](examples/eval_cyw20719/rand.py)
- [examples/eval_cyw20719/randp.py](examples/eval_cyw20719/randp.py)
- [examples/eval_cyw20819/rand.py](examples/eval_cyw20819/rand.py)
- [examples/eval_cyw20819/randp.py](examples/eval_cyw20819/randp.py)
- [examples/iphone6/rand.py](examples/iphone6/rand.py)
- [examples/iphone6/randp.py](examples/iphone6/randp.py)
- [examples/iphone7/rand.py](examples/iphone7/rand.py)
- [examples/rpi3p_rpi4/BLE_Reception_PoC.py](examples/rpi3p_rpi4/BLE_Reception_PoC.py)
- [examples/rpi3p_rpi4/rand.py](examples/rpi3p_rpi4/rand.py)
- [examples/rpi3p_rpi4/randp.py](examples/rpi3p_rpi4/randp.py)

</details>



This document covers InternalBlue's hardware analysis capabilities for examining the behavior and characteristics of Bluetooth controller hardware. These tools enable deep inspection of random number generators, reception statistics, and other hardware-level behaviors by injecting custom assembly code into firmware and capturing data through various mechanisms.

For vulnerability research using these hardware analysis capabilities, see [Security Research Examples](#6). For platform-specific setup requirements, see [Platform-Specific Guides](#8).

## Overview

InternalBlue provides hardware analysis tools that operate by injecting custom assembly code directly into Bluetooth firmware memory and hooking critical functions. These tools enable researchers to analyze hardware behavior that would otherwise be inaccessible, including:

- **Random Number Generator Analysis**: Testing both hardware RNG and pseudo-random number generators across different Bluetooth chips
- **BLE Reception Analysis**: Capturing detailed statistics about Bluetooth Low Energy connection events and signal characteristics
- **Hardware Register Monitoring**: Direct access to chip-specific registers for timing, signal processing, and control information

The tools work by leveraging InternalBlue's core capabilities for memory manipulation, firmware patching, and HCI communication to create specialized monitoring and data collection systems.

## Technical Architecture

### Hardware Analysis Workflow

```mermaid
graph TD
    User["User Script"] --> IB["InternalBlue Core"]
    IB --> Patch["Firmware Patching"]
    IB --> Memory["Memory Management"]
    IB --> HCI["HCI Communication"]
    
    Patch --> Hook["Function Hooking"]
    Patch --> ASM["Assembly Injection"]
    Memory --> Read["Memory Read/Write"]
    Memory --> RAM["RAM Allocation"]
    
    Hook --> RNG_HOOK["RNG Function Hooks"]
    Hook --> BLE_HOOK["BLE Reception Hooks"]
    ASM --> RNG_CODE["RNG Analysis Code"]
    ASM --> BLE_CODE["BLE Analysis Code"]
    
    RNG_CODE --> HW_RNG["Hardware RNG Access"]
    RNG_CODE --> PSEUDO_RNG["Pseudo RNG Access"]
    BLE_CODE --> CONN_STATS["Connection Statistics"]
    BLE_CODE --> RSSI["RSSI Information"]
    
    HW_RNG --> HCI_EVENT["HCI Event Notification"]
    PSEUDO_RNG --> HCI_EVENT
    CONN_STATS --> HCI_EVENT
    RSSI --> HCI_EVENT
    
    HCI_EVENT --> Callback["Python Callback"]
    Callback --> Analysis["Data Analysis"]
    Analysis --> Output["Binary Output Files"]
```

Sources: [examples/eval_cyw20719/rand.py:1-250](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:1-88]()

### Core Implementation Components

```mermaid
graph LR
    subgraph "Platform Cores"
        HCI_CORE["HCICore"]
        IOS_CORE["iOSCore"]
    end
    
    subgraph "Analysis Tools"
        RNG_TOOLS["RNG Analysis Tools"]
        BLE_TOOLS["BLE Reception Tools"]
    end
    
    subgraph "Hardware Access"
        MEM_ACCESS["Memory Access"]
        REG_ACCESS["Register Access"]
        PATCH_ROM["ROM Patching"]
        LAUNCH_RAM["RAM Execution"]
    end
    
    subgraph "Data Collection"
        HCI_CALLBACK["HCI Callbacks"]
        VENDOR_EVENT["Vendor Events"]
        DATA_STORAGE["Binary Data Files"]
    end
    
    HCI_CORE --> RNG_TOOLS
    IOS_CORE --> RNG_TOOLS
    HCI_CORE --> BLE_TOOLS
    
    RNG_TOOLS --> MEM_ACCESS
    RNG_TOOLS --> REG_ACCESS
    RNG_TOOLS --> PATCH_ROM
    RNG_TOOLS --> LAUNCH_RAM
    
    BLE_TOOLS --> MEM_ACCESS
    BLE_TOOLS --> PATCH_ROM
    
    MEM_ACCESS --> HCI_CALLBACK
    REG_ACCESS --> HCI_CALLBACK
    HCI_CALLBACK --> VENDOR_EVENT
    VENDOR_EVENT --> DATA_STORAGE
```

Sources: [examples/eval_cyw20719/rand.py:131-137](), [examples/iphone6/rand.py:123-129](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:10-15]()

## Implementation Details

### Assembly Code Injection

Hardware analysis tools inject custom ARM assembly code into firmware memory to perform low-level data collection. The typical workflow involves:

1. **Memory Allocation**: Finding suitable RAM regions for code injection
2. **Function Hooking**: Patching original functions or handlers
3. **Data Collection**: Implementing custom assembly routines
4. **Event Notification**: Signaling completion via HCI events

#### Memory Layout Strategy

| Platform | Code Location | Data Storage | Memory Size | Notes |
|----------|---------------|--------------|-------------|-------|
| CYW20719 | `0x222400` | `ASM_LOCATION_RNG + 0xf0` | `0x3400` bytes | Free memory region |
| CYW20819 | `0x219000` | `ASM_LOCATION_RNG + 0xf0` | Variable | Requires function disabling |
| iPhone 6 | `0x212800` | `ASM_LOCATION_RNG + 0xf0` | `0xd00` bytes | Limited available space |
| iPhone 7 | `0x229000` | `ASM_LOCATION_RNG + 0xf0` | `0x3000` bytes | Larger memory region |
| Raspberry Pi | `0x21f000` | `ASM_LOCATION_RNG + 0xf0` | Ample space | Most flexible platform |

Sources: [examples/eval_cyw20719/rand.py:39-44](), [examples/eval_cyw20819/rand.py:40-47](), [examples/iphone6/rand.py:36-44]()

### HCI Event-Based Communication

The tools use vendor-specific HCI events to communicate between firmware and host:

```mermaid
graph TD
    ASM_CODE["Assembly Code"] --> ALLOCATE["bthci_event_AllocateEventAndFillHeader"]
    ALLOCATE --> BUFFER["HCI Event Buffer"]
    BUFFER --> MARKER["Add Completion Marker"]
    MARKER --> SEND["bthci_event_AttemptToEnqueueEventToTransport"]
    SEND --> HCI_LAYER["HCI Layer"]
    HCI_LAYER --> CALLBACK["Python Callback"]
    CALLBACK --> STATUS["Global Status Update"]
    STATUS --> MEMORY_READ["Memory Read Operation"]
    MEMORY_READ --> DATA_FILE["Binary Data File"]
```

Sources: [examples/eval_cyw20719/rand.py:104-126](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:29-57]()

### Data Integrity Mechanisms

To ensure data integrity during collection, the tools implement several protective measures:

- **Corruption Detection**: Every 5th byte is set to `0x42` as a corruption marker
- **Memory Validation**: Immediate verification of collected data
- **Round Repetition**: Automatic retry when corruption is detected
- **Process Isolation**: Disabling interfering firmware functions

Sources: [examples/eval_cyw20719/rand.py:91-94](), [examples/eval_cyw20819/randp.py:217-227]()

## Platform-Specific Implementations

### Broadcom CYW20719/CYW20819 Evaluation Boards

These platforms require special handling for the `Launch_RAM` functionality:

```mermaid
graph TD
    LAUNCH_ISSUE["Launch_RAM Broken"] --> HCI_HANDLER["Custom HCI Handler"]
    HCI_HANDLER --> PATCH_TABLE["Patch Handler Table"]
    PATCH_TABLE --> CUSTOM_ENTRY["Custom Entry Point"]
    CUSTOM_ENTRY --> ASM_CODE["Assembly Code Execution"]
    ASM_CODE --> COMPLETE_EVENT["Command Complete Event"]
    COMPLETE_EVENT --> RNG_EXECUTION["RNG Data Collection"]
```

The fix involves overwriting unused HCI handler table entries:
- **CYW20719**: Handler table at `0x1AB218` points to custom code
- **CYW20819**: Handler table at `0xF2884` points to custom code

Sources: [examples/eval_cyw20719/rand.py:158-164](), [examples/eval_cyw20819/rand.py:156-161]()

### iOS Devices (iPhone 6/7)

iOS implementations face unique challenges due to memory constraints and system integration:

- **Memory Limitations**: Careful selection of available RAM regions
- **Wi-Fi Interference**: Manual Wi-Fi disable required for iPhone 6
- **Modified Launch Sequence**: iPhone 7 requires different patch approach

The iPhone 7 uses a direct branch patch instead of handler table modification:

Sources: [examples/iphone7/rand.py:153-158](), [examples/iphone6/rand.py:32]()

### Raspberry Pi 3/4

Raspberry Pi platforms offer the most flexibility with ample memory and fewer constraints:

- **Large Memory Regions**: `0x21f000` with significant available space
- **Wi-Fi Coordination**: Automatic Wi-Fi disable via `rfkill`
- **Simplified Event Handling**: Direct event generation without complex workarounds

Sources: [examples/rpi3p_rpi4/rand.py:144-148](), [examples/rpi3p_rpi4/randp.py:144-148]()

# Hardware Analysis Tools

This document covers InternalBlue's hardware analysis capabilities for examining the behavior and characteristics of Bluetooth controller hardware. These tools enable deep inspection of random number generators, reception statistics, and other hardware-level behaviors by injecting custom assembly code into firmware and capturing data through various mechanisms.

For vulnerability research using these hardware analysis capabilities, see [Security Research Examples](#6). For platform-specific setup requirements, see [Platform-Specific Guides](#8).

## Overview

InternalBlue provides hardware analysis tools that operate by injecting custom assembly code directly into Bluetooth firmware memory and hooking critical functions. These tools enable researchers to analyze hardware behavior that would otherwise be inaccessible, including:

- **Random Number Generator Analysis**: Testing both hardware RNG and pseudo-random number generators across different Bluetooth chips
- **BLE Reception Analysis**: Capturing detailed statistics about Bluetooth Low Energy connection events and signal characteristics
- **Hardware Register Monitoring**: Direct access to chip-specific registers for timing, signal processing, and control information

The tools work by leveraging InternalBlue's core capabilities for memory manipulation, firmware patching, and HCI communication to create specialized monitoring and data collection systems.

## Technical Architecture

### Hardware Analysis Workflow

```mermaid
graph TD
    User["User Script"] --> IB["InternalBlue Core"]
    IB --> Patch["Firmware Patching"]
    IB --> Memory["Memory Management"]
    IB --> HCI["HCI Communication"]
    
    Patch --> Hook["Function Hooking"]
    Patch --> ASM["Assembly Injection"]
    Memory --> Read["Memory Read/Write"]
    Memory --> RAM["RAM Allocation"]
    
    Hook --> RNG_HOOK["RNG Function Hooks"]
    Hook --> BLE_HOOK["BLE Reception Hooks"]
    ASM --> RNG_CODE["RNG Analysis Code"]
    ASM --> BLE_CODE["BLE Analysis Code"]
    
    RNG_CODE --> HW_RNG["Hardware RNG Access"]
    RNG_CODE --> PSEUDO_RNG["Pseudo RNG Access"]
    BLE_CODE --> CONN_STATS["Connection Statistics"]
    BLE_CODE --> RSSI["RSSI Information"]
    
    HW_RNG --> HCI_EVENT["HCI Event Notification"]
    PSEUDO_RNG --> HCI_EVENT
    CONN_STATS --> HCI_EVENT
    RSSI --> HCI_EVENT
    
    HCI_EVENT --> Callback["Python Callback"]
    Callback --> Analysis["Data Analysis"]
    Analysis --> Output["Binary Output Files"]
```

Sources: [examples/eval_cyw20719/rand.py:1-250](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:1-88]()

### Core Implementation Components

```mermaid
graph LR
    subgraph "Platform Cores"
        HCI_CORE["HCICore"]
        IOS_CORE["iOSCore"]
    end
    
    subgraph "Analysis Tools"
        RNG_TOOLS["RNG Analysis Tools"]
        BLE_TOOLS["BLE Reception Tools"]
    end
    
    subgraph "Hardware Access"
        MEM_ACCESS["Memory Access"]
        REG_ACCESS["Register Access"]
        PATCH_ROM["ROM Patching"]
        LAUNCH_RAM["RAM Execution"]
    end
    
    subgraph "Data Collection"
        HCI_CALLBACK["HCI Callbacks"]
        VENDOR_EVENT["Vendor Events"]
        DATA_STORAGE["Binary Data Files"]
    end
    
    HCI_CORE --> RNG_TOOLS
    IOS_CORE --> RNG_TOOLS
    HCI_CORE --> BLE_TOOLS
    
    RNG_TOOLS --> MEM_ACCESS
    RNG_TOOLS --> REG_ACCESS
    RNG_TOOLS --> PATCH_ROM
    RNG_TOOLS --> LAUNCH_RAM
    
    BLE_TOOLS --> MEM_ACCESS
    BLE_TOOLS --> PATCH_ROM
    
    MEM_ACCESS --> HCI_CALLBACK
    REG_ACCESS --> HCI_CALLBACK
    HCI_CALLBACK --> VENDOR_EVENT
    VENDOR_EVENT --> DATA_STORAGE
```

Sources: [examples/eval_cyw20719/rand.py:131-137](), [examples/iphone6/rand.py:123-129](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:10-15]()

## Implementation Details

### Assembly Code Injection

Hardware analysis tools inject custom ARM assembly code into firmware memory to perform low-level data collection. The typical workflow involves:

1. **Memory Allocation**: Finding suitable RAM regions for code injection
2. **Function Hooking**: Patching original functions or handlers
3. **Data Collection**: Implementing custom assembly routines
4. **Event Notification**: Signaling completion via HCI events

#### Memory Layout Strategy

| Platform | Code Location | Data Storage | Memory Size | Notes |
|----------|---------------|--------------|-------------|-------|
| CYW20719 | `0x222400` | `ASM_LOCATION_RNG + 0xf0` | `0x3400` bytes | Free memory region |
| CYW20819 | `0x219000` | `ASM_LOCATION_RNG + 0xf0` | Variable | Requires function disabling |
| iPhone 6 | `0x212800` | `ASM_LOCATION_RNG + 0xf0` | `0xd00` bytes | Limited available space |
| iPhone 7 | `0x229000` | `ASM_LOCATION_RNG + 0xf0` | `0x3000` bytes | Larger memory region |
| Raspberry Pi | `0x21f000` | `ASM_LOCATION_RNG + 0xf0` | Ample space | Most flexible platform |

Sources: [examples/eval_cyw20719/rand.py:39-44](), [examples/eval_cyw20819/rand.py:40-47](), [examples/iphone6/rand.py:36-44]()

### HCI Event-Based Communication

The tools use vendor-specific HCI events to communicate between firmware and host:

```mermaid
graph TD
    ASM_CODE["Assembly Code"] --> ALLOCATE["bthci_event_AllocateEventAndFillHeader"]
    ALLOCATE --> BUFFER["HCI Event Buffer"]
    BUFFER --> MARKER["Add Completion Marker"]
    MARKER --> SEND["bthci_event_AttemptToEnqueueEventToTransport"]
    SEND --> HCI_LAYER["HCI Layer"]
    HCI_LAYER --> CALLBACK["Python Callback"]
    CALLBACK --> STATUS["Global Status Update"]
    STATUS --> MEMORY_READ["Memory Read Operation"]
    MEMORY_READ --> DATA_FILE["Binary Data File"]
```

Sources: [examples/eval_cyw20719/rand.py:104-126](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:29-57]()

### Data Integrity Mechanisms

To ensure data integrity during collection, the tools implement several protective measures:

- **Corruption Detection**: Every 5th byte is set to `0x42` as a corruption marker
- **Memory Validation**: Immediate verification of collected data
- **Round Repetition**: Automatic retry when corruption is detected
- **Process Isolation**: Disabling interfering firmware functions

Sources: [examples/eval_cyw20719/rand.py:91-94](), [examples/eval_cyw20819/randp.py:217-227]()

## Platform-Specific Implementations

### Broadcom CYW20719/CYW20819 Evaluation Boards

These platforms require special handling for the `Launch_RAM` functionality:

```mermaid
graph TD
    LAUNCH_ISSUE["Launch_RAM Broken"] --> HCI_HANDLER["Custom HCI Handler"]
    HCI_HANDLER --> PATCH_TABLE["Patch Handler Table"]
    PATCH_TABLE --> CUSTOM_ENTRY["Custom Entry Point"]
    CUSTOM_ENTRY --> ASM_CODE["Assembly Code Execution"]
    ASM_CODE --> COMPLETE_EVENT["Command Complete Event"]
    COMPLETE_EVENT --> RNG_EXECUTION["RNG Data Collection"]
```

The fix involves overwriting unused HCI handler table entries:
- **CYW20719**: Handler table at `0x1AB218` points to custom code
- **CYW20819**: Handler table at `0xF2884` points to custom code

Sources: [examples/eval_cyw20719/rand.py:158-164](), [examples/eval_cyw20819/rand.py:156-161]()

### iOS Devices (iPhone 6/7)

iOS implementations face unique challenges due to memory constraints and system integration:

- **Memory Limitations**: Careful selection of available RAM regions
- **Wi-Fi Interference**: Manual Wi-Fi disable required for iPhone 6
- **Modified Launch Sequence**: iPhone 7 requires different patch approach

The iPhone 7 uses a direct branch patch instead of handler table modification at address `0x607AC`.

Sources: [examples/iphone7/rand.py:153-158](), [examples/iphone6/rand.py:32]()

### Raspberry Pi 3/4

Raspberry Pi platforms offer the most flexibility with ample memory and fewer constraints:

- **Large Memory Regions**: `0x21f000` with significant available space
- **Wi-Fi Coordination**: Automatic Wi-Fi disable via `rfkill`
- **Simplified Event Handling**: Direct event generation without complex workarounds

Sources: [examples/rpi3p_rpi4/rand.py:144-148](), [examples/rpi3p_rpi4/randp.py:144-148]()

---

# Page: Random Number Generator Analysis

# Random Number Generator Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/eval_cyw20719/rand.py](examples/eval_cyw20719/rand.py)
- [examples/eval_cyw20719/randp.py](examples/eval_cyw20719/randp.py)
- [examples/eval_cyw20819/rand.py](examples/eval_cyw20819/rand.py)
- [examples/eval_cyw20819/randp.py](examples/eval_cyw20819/randp.py)
- [examples/iphone6/rand.py](examples/iphone6/rand.py)
- [examples/iphone6/randp.py](examples/iphone6/randp.py)
- [examples/iphone7/rand.py](examples/iphone7/rand.py)
- [examples/nexus6p/KNOB_PoC.py](examples/nexus6p/KNOB_PoC.py)
- [examples/nexus6p/rand.py](examples/nexus6p/rand.py)
- [examples/nexus6p/randp.py](examples/nexus6p/randp.py)

</details>



InternalBlue provides comprehensive tools for analyzing both hardware and pseudo-random number generators in Broadcom Bluetooth controllers. These tools enable security researchers to evaluate the quality and characteristics of random number generation implementations across different Bluetooth chip generations and platforms.

For security research applications using RNG analysis, see [KNOB Attack Demonstrations](#6.1) and [CVE Exploits and Vulnerability Research](#6.2).

## Overview

The RNG analysis framework consists of two main analysis categories:

- **Hardware RNG Analysis**: Direct testing of true hardware random number generators using dedicated RNG hardware registers
- **Pseudo-RNG Analysis**: Testing of pseudo-random sources derived from system timing registers, radio frequency outputs, and other chip subsystems

## Analysis Methodology

### Hardware RNG Collection Process

The hardware RNG analysis follows a standardized approach across all supported platforms:

```mermaid
graph TD
    A["launchRam()"] --> B["Assembly Code Injection"]
    B --> C["Disable Original RNG Function"]
    C --> D["RNG Hardware Access Loop"]
    D --> E["Wait for RNG Ready Status"]
    E --> F["Request New Entropy"]
    F --> G["Read Random Value"]
    G --> H["Add Corruption Marker"]
    H --> I{"More Rounds?"}
    I -->|Yes| D
    I -->|No| J["Send HCI Notification"]
    J --> K["readMem() Data Collection"]
    K --> L["Data Validation"]
    L --> M["Binary File Output"]
```

Sources: [examples/nexus6p/rand.py:69-98](), [examples/eval_cyw20719/rand.py:70-99](), [examples/iphone6/rand.py:65-94]()

### Register-Based RNG Access

Different Bluetooth chip families use distinct hardware register layouts for RNG access:

| Chip Family | Status Register | Control Register | Data Register | Ready Value |
|-------------|----------------|------------------|---------------|-------------|
| BCM4358 (Nexus 6P) | 0x314008 | 0x314004 | 0x31400c | 0x200fffff |
| BCM4355C0 (iPhone 6) | 0x314008 | 0x314004 | 0x31400c | 0x200fffff |
| CYW20719/CYW20819 | 0x352604 | 0x352600 | 0x352608 | 0x200fffff |
| BCM4377B3 (iPhone 7) | 0x352604 | 0x352600 | 0x352608 | 0x200fffff |

Sources: [examples/nexus6p/rand.py:72-86](), [examples/eval_cyw20719/rand.py:73-87](), [examples/iphone7/rand.py:72-86]()

## Pseudo-Random Number Generator Analysis

### System Register Sources

The pseudo-RNG analysis tests various system registers that may provide entropy sources:

```mermaid
graph LR
    subgraph "Clock Sources"
        A["dc_nbtc_clk_adr<br/>0x318088"]
        B["timer1value_adr<br/>0x32A004"]
    end
    
    subgraph "Radio Frequency Sources"
        C["dc_fhout_adr<br/>0x3186A0"]
        D["rxInitAngle_adr<br/>0x31FFA0"]
        E["spurFreqErr1_adr<br/>0x31F8A4"]
    end
    
    subgraph "Signal Processing Sources"
        F["agcStatus_adr<br/>0x410434"]
        G["rxPskPhErr5_adr<br/>0x410548"]
    end
    
    subgraph "Memory Management"
        H["mm_top<br/>0x200880"]
    end
    
    A --> I["Pseudo-RNG Data Collection"]
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
```

Sources: [examples/nexus6p/randp.py:39-47](), [examples/eval_cyw20719/randp.py:46-54](), [examples/eval_cyw20819/randp.py:50-55]()

### Platform-Specific Register Mappings

Different platforms expose different sets of pseudo-random registers:

| Register Name | Nexus 6P | iPhone 6 | CYW20719 | CYW20819 |
|---------------|----------|----------|----------|----------|
| dc_nbtc_clk_adr | 0x318088 | - | 0x318088 | 0x318088 |
| timer1value_adr | 0x32A004 | - | 0x32A004 | 0x32A004 |
| dc_fhout_adr | 0x3186A0 | - | 0x3186A0 | 0x3186A0 |
| agcStatus_adr | 0x31FC34 | - | 0x410434 | 0x410434 |
| mm_top | 0x200528 | 0x200880 | - | - |

Sources: [examples/nexus6p/randp.py:39-47](), [examples/iphone6/randp.py:45-53](), [examples/eval_cyw20719/randp.py:46-54]()

## Implementation Architecture

### Core Assembly Components

The RNG analysis uses injected ARM assembly code with standardized function structure:

```mermaid
graph TD
    A["ASM_SNIPPET_RNG"] --> B["dump_rng Function"]
    A --> C["notify_hci Function"]
    B --> D["Hardware Register Access"]
    B --> E["Data Storage with Markers"]
    C --> F["HCI Event Generation"]
    C --> G["Event Transport"]
    
    H["Python Controller"] --> I["Memory Injection"]
    H --> J["Launch RAM Execution"]
    H --> K["HCI Callback Registration"]
    K --> L["Data Collection Trigger"]
    L --> M["Memory Reading"]
    M --> N["Data Validation"]
```

Sources: [examples/nexus6p/rand.py:46-127](), [examples/eval_cyw20719/rand.py:46-129]()

### Data Integrity Protection

All implementations use a corruption detection mechanism:

- Every 5th byte in collected data is set to `0x42` as a marker
- Corruption detection identifies concurrent memory access
- Failed rounds are repeated automatically
- Final data processing removes marker bytes using `np.delete()`

Sources: [examples/nexus6p/rand.py:90-93](), [examples/eval_cyw20719/rand.py:91-94](), [examples/nexus6p/rand.py:214-220]()

### Platform-Specific Adaptations

#### Launch RAM Fixes

Different platforms require specific workarounds for broken `launchRam()` implementations:

| Platform | Fix Method | Target Address | Implementation |
|----------|------------|----------------|----------------|
| Nexus 6P | Function Branch | 0x59042 | `b ASM_LOCATION_RNG` |
| CYW20719 | Handler Table | 0x1AB218 | Function pointer replacement |
| CYW20819 | Handler Table | 0xF2884 | Function pointer replacement |
| iPhone 7 | Function Branch | 0x607AC | `b ASM_LOCATION_RNG` |

Sources: [examples/nexus6p/rand.py:148-152](), [examples/eval_cyw20719/rand.py:158-164](), [examples/eval_cyw20819/randp.py:156-161](), [examples/iphone7/rand.py:153-158]()

#### Original RNG Function Disabling

All platforms disable the original RNG function to ensure exclusive access:

```assembly
bx lr; bx lr  // 4-byte patch to return immediately
```

Function addresses vary by platform:
- Nexus 6P: `0x55FD6`
- iPhone 6: `0x916BA` 
- CYW20719: `0x48AC8`
- CYW20819: `0xB2562`

Sources: [examples/nexus6p/rand.py:154-158](), [examples/iphone6/rand.py:133-137](), [examples/eval_cyw20719/rand.py:152-156]()

## Data Collection and Output

### Collection Parameters

Typical collection parameters across platforms:

| Platform | Memory Rounds | Storage Location | Assembly Location |
|----------|---------------|------------------|-------------------|
| Nexus 6P | 0x1000 | 0x21F0F0 | 0x21F000 |
| iPhone 6 | 0x790 | 0x2128F0 | 0x212800 |
| iPhone 7 | 0x900 | 0x2290F0 | 0x229000 |
| CYW20719 | 0xc00 | 0x2224F0 | 0x222400 |
| CYW20819 | 0x500 | 0x2190F0 | 0x219000 |

Sources: [examples/nexus6p/rand.py:41-43](), [examples/iphone6/rand.py:41-44](), [examples/eval_cyw20719/rand.py:40-42]()

### Output Format

All tools generate timestamped binary files with platform-specific naming:
- `6p_randomdata-{rounds}rounds-{timestamp}.bin`
- `i6_randomdata-{rounds}-{timestamp}.bin` 
- `cyw20719-randomdata-{rounds}-0xc00-{timestamp}.bin`

The collected data excludes marker bytes and represents pure random/pseudo-random values.

Sources: [examples/nexus6p/rand.py:223-225](), [examples/iphone6/rand.py:216-218](), [examples/eval_cyw20719/rand.py:240-242]()

---

# Page: BLE Reception and Traffic Analysis

# BLE Reception and Traffic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rpi3p_rpi4/BLE_Reception_PoC.py](examples/rpi3p_rpi4/BLE_Reception_PoC.py)
- [examples/rpi3p_rpi4/rand.py](examples/rpi3p_rpi4/rand.py)
- [examples/rpi3p_rpi4/randp.py](examples/rpi3p_rpi4/randp.py)
- [examples/s8/BLE_Reception_PoC.py](examples/s8/BLE_Reception_PoC.py)
- [examples/s8/KNOB_PoC.py](examples/s8/KNOB_PoC.py)
- [examples/s8/randp.py](examples/s8/randp.py)

</details>



This document covers InternalBlue's capabilities for analyzing Bluetooth Low Energy (BLE) reception statistics and traffic patterns. The framework provides tools to monitor connection events, measure signal strength, analyze channel utilization, and extract detailed communication metrics from BLE connections.

For information about random number generator analysis, see [Random Number Generator Analysis](#7.1). For broader security research examples, see [Security Research Examples](#6).

## Purpose and Scope

The BLE reception and traffic analysis functionality enables researchers to:

- Monitor BLE connection events in real-time
- Extract reception statistics including RSSI measurements
- Analyze channel mapping and frequency hopping patterns
- Track packet sequence numbers and error conditions
- Visualize signal quality and connection stability

This capability is implemented through firmware hooks that intercept the `_connTaskRxDone` function, allowing access to internal connection state data that is normally not exposed through standard HCI interfaces.

## Architecture Overview

The BLE reception analysis system operates by installing assembly hooks into the Bluetooth firmware's connection task completion routine. When a BLE packet is received and processed, the hook extracts relevant statistics and forwards them to the host system via custom HCI events.

```mermaid
graph TB
    subgraph "BLE Stack"
        A["_connTaskRxDone"] --> B["Assembly Hook"]
        B --> C["Extract LE Connection Data"]
        C --> D["Generate HCI Event"]
    end
    
    subgraph "InternalBlue Core"
        E["HCI Callback"] --> F["lereceiveStatusCallback"]
        F --> G["Parse Statistics"]
        G --> H["Display/Log Results"]
    end
    
    subgraph "Data Extracted"
        I["RSSI Values"]
        J["Channel Information"]
        K["Event Counters"]
        L["NESN/SN Sequences"]
        M["Channel Maps"]
    end
    
    D --> E
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: [examples/s8/BLE_Reception_PoC.py:23-82](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:17-66]()

## Core Implementation Components

### Hook Installation System

The BLE reception analysis relies on patching the firmware's `_connTaskRxDone` function, which is called when a BLE connection event completes. The implementation varies by platform but follows a consistent pattern:

| Component | Samsung S8 | Raspberry Pi 3/4 | Purpose |
|-----------|------------|------------------|---------|
| Hook Address | `RX_DONE_HOOK_ADDRESS` | `Address(0x56622)` | Target function to patch |
| Hook Location | `0x210500` | `0x210500` | Memory location for assembly code |
| Event Allocator | `0xE628` | `0x2770` | Function to create HCI events |
| Memory Copy | `0x857B4` | `0x775C8` | Function to copy connection data |
| Event Sender | `0xE418` | `0x268E` | Function to send HCI event |

The assembly hook performs these operations:
1. Preserve original function state
2. Allocate vendor-specific HCI event buffer
3. Copy LE connection structure data (239 bytes)
4. Inject RSSI information
5. Send custom "RXDN" event to host
6. Restore execution flow

Sources: [examples/s8/BLE_Reception_PoC.py:29-82](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:17-66]()

### Data Extraction Structure

The hook extracts data from the internal LE connection structure, copying 238-239 bytes of connection state information:

```mermaid
graph LR
    subgraph "LE Connection Structure"
        A["connTaskCallback"] --> B["Connection State"]
        B --> C["Channel Map"]
        C --> D["Event Counters"]
        D --> E["NESN/SN Info"]
        E --> F["RSSI Data"]
    end
    
    subgraph "HCI Event Format"
        G["Event Header"] --> H["RXDN Identifier"]
        H --> I["Connection Data Copy"]
        I --> J["RSSI Override"]
    end
    
    A --> G
    F --> J
```

Sources: [examples/s8/BLE_Reception_PoC.py:55-67](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:42-53]()

## Platform-Specific Implementations

### Samsung Galaxy S8 Implementation

The S8 implementation in [examples/s8/BLE_Reception_PoC.py]() uses the `ADBCore` transport and includes platform-specific memory addresses:

- **Hook Address**: Configurable based on firmware version (May 2019, August 2019, September 2019 variants)
- **RSSI Location**: `le_conn[0x1ca]` within connection structure
- **NESN/SN Position**: `data[0xa0]` in extracted data

The implementation includes error detection by comparing NESN/SN sequence changes and provides color-coded RSSI visualization.

Sources: [examples/s8/BLE_Reception_PoC.py:1-180]()

### Raspberry Pi 3/4 Implementation

The Raspberry Pi implementation in [examples/rpi3p_rpi4/BLE_Reception_PoC.py]() uses `HCICore` and has different memory layout:

- **Hook Address**: Fixed at `0x56622`
- **RSSI Location**: `le_conn[0x10a]` within connection structure
- **Simplified Output**: Basic hook installation without full statistics display

Sources: [examples/rpi3p_rpi4/BLE_Reception_PoC.py:1-88]()

## Reception Statistics Analysis

### Callback Processing System

The `lereceiveStatusCallback` function processes incoming "RXDN" events and extracts multiple metrics:

```mermaid
graph TD
    subgraph "HCI Event Processing"
        A["Receive HCI Event"] --> B["Check for RXDN Identifier"]
        B --> C["Extract Connection Data"]
    end
    
    subgraph "Data Analysis"
        C --> D["Parse NESN/SN Sequence"]
        C --> E["Extract Channel Information"]
        C --> F["Get Event Counter"]
        C --> G["Read RSSI Value"]
    end
    
    subgraph "Error Detection"
        D --> H["Compare with Previous NESN/SN"]
        H --> I["Detect Sequence Errors"]
    end
    
    subgraph "Visualization"
        G --> J["Color-code by RSSI"]
        E --> K["Display Channel Activity"]
        F --> L["Show Event Progression"]
    end
```

### Key Metrics Extracted

The analysis extracts several important BLE connection metrics:

| Metric | Data Source | Purpose |
|--------|-------------|---------|
| `packet_curr_nesn_sn` | `data[0xa0]` (S8) | Sequence number tracking |
| `packet_channel_map` | `data[0x54:0x7b]` | Active channel information |
| `packet_channel` | `data[0x83]` | Current channel index |
| `packet_event_ctr` | `data[0x8e:0x90]` | Connection event counter |
| `packet_rssi` | `data[0]` (overwritten) | Signal strength |

### RSSI Visualization

The system provides real-time RSSI visualization with color coding:

- **Green** (`\033[92m`): Strong signal (RSSI ≥ 0xc8)
- **Yellow** (`\033[93m`): Medium signal (0xc0 ≤ RSSI < 0xc8)  
- **Red** (`\033[91m`): Weak signal (RSSI < 0xc0)

Sources: [examples/s8/BLE_Reception_PoC.py:107-169]()

## Usage Examples

### Basic Setup for Samsung S8

```python
internalblue = ADBCore(serial=True)
internalblue.interface = device_list[0][1]

# Install assembly hooks
code = asm(ASM_HOOKS, vma=HOOKS_LOCATION)
internalblue.writeMem(HOOKS_LOCATION, code)

# Patch _connTaskRxDone function
patch = asm("b 0x%x" % HOOKS_LOCATION, vma=RX_DONE_HOOK_ADDRESS)
internalblue.writeMem(RX_DONE_HOOK_ADDRESS, patch)

# Register callback for statistics
internalblue.registerHciCallback(lereceiveStatusCallback)
```

### Basic Setup for Raspberry Pi

```python
internalblue = HCICore()
internalblue.interface = device_list[0][1]

# Similar hook installation with platform-specific addresses
internalblue.writeMem(HOOKS_LOCATION, code)
internalblue.patchRom(RX_DONE_HOOK_ADDRESS, patch)
```

The system automatically begins capturing and displaying BLE reception statistics once the hooks are installed and a BLE connection is established.

Sources: [examples/s8/BLE_Reception_PoC.py:84-101](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:68-84]()

---

# Page: Platform-Specific Guides

# Platform-Specific Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd](android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd)
- [android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip](android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip)
- [doc/android.md](doc/android.md)
- [doc/ios.md](doc/ios.md)
- [doc/keychange.md](doc/keychange.md)
- [doc/linux_bluez.md](doc/linux_bluez.md)
- [doc/macos.md](doc/macos.md)
- [doc/publications.md](doc/publications.md)
- [doc/setup.md](doc/setup.md)
- [examples/keychange/android_keychange.js](examples/keychange/android_keychange.js)
- [examples/keychange/ios_keychange.js](examples/keychange/ios_keychange.js)
- [internalblue/fw/fw_0x3032.py](internalblue/fw/fw_0x3032.py)
- [internalblue/fw/fw_0x3040.py](internalblue/fw/fw_0x3040.py)
- [ios-pcie/firmware/BCM4387C2_19.3.384.3994_PCIE_Hazelnut_CLPC_OS_USI_20211011_rw.bin](ios-pcie/firmware/BCM4387C2_19.3.384.3994_PCIE_Hazelnut_CLPC_OS_USI_20211011_rw.bin)
- [ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin](ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin)
- [ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin](ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin)
- [ios/firmware/BlueTool_iPhone7+8_iOS14.3](ios/firmware/BlueTool_iPhone7+8_iOS14.3)
- [ios/firmware/BlueTool_iPhone7+8_iOS14.7](ios/firmware/BlueTool_iPhone7+8_iOS14.7)
- [ios/firmware/BlueTool_iPhone8_iOS13.6](ios/firmware/BlueTool_iPhone8_iOS13.6)
- [linux/bias_linux-4.14.111.diff](linux/bias_linux-4.14.111.diff)

</details>



This document provides detailed setup and usage guides for InternalBlue across all supported platforms. Each platform has unique requirements, transport mechanisms, and configuration procedures that must be followed for successful operation.

For general installation instructions, see [Installation](#2.1). For basic platform setup overview, see [Platform Setup Guides](#2.2). For architecture details of platform cores, see [Platform Cores](#3.2).

## Platform Architecture Overview

InternalBlue supports four major platforms through dedicated core implementations, each handling platform-specific transport layers and communication protocols.

```mermaid
graph TB
    subgraph "Platform Core Implementations"
        ADB["adbcore.py<br/>Android Debug Bridge"]
        MACOS["macoscore.py<br/>IOBluetooth Framework"]
        IOS["ioscore.py<br/>internalblued Daemon"]
        LINUX["hcicore.py<br/>BlueZ HCI Sockets"]
    end
    
    subgraph "Transport Mechanisms"
        ADB_TRANS["ADB TCP/USB<br/>bluetooth.default.so"]
        IOB_TRANS["IOBluetooth APIs<br/>Private Framework"]
        USB_MUX["usbmuxd<br/>TCP Socket Proxy"]
        HCI_SOCK["HCI Sockets<br/>Direct BlueZ Access"]
    end
    
    subgraph "Target Hardware"
        ANDROID_HW["Android Devices<br/>BCM4339, BCM4375"]
        APPLE_HW["Apple Devices<br/>BCM20703, BCM4387"]
        LINUX_HW["Linux Systems<br/>Pi3/4, Eval Boards"]
    end
    
    subgraph "Special Requirements"
        ROOT_REQ["Root Access<br/>Modified Bluetooth Stack"]
        JAIL_REQ["Jailbreak Required<br/>System Daemon Access"]
        SUDO_REQ["Privileged Access<br/>HCI Device Control"]
        XCODE_REQ["Xcode Required<br/>Framework Compilation"]
    end
    
    ADB --> ADB_TRANS
    MACOS --> IOB_TRANS
    IOS --> USB_MUX
    LINUX --> HCI_SOCK
    
    ADB_TRANS --> ANDROID_HW
    IOB_TRANS --> APPLE_HW
    USB_MUX --> APPLE_HW
    HCI_SOCK --> LINUX_HW
    
    ANDROID_HW --> ROOT_REQ
    APPLE_HW --> JAIL_REQ
    APPLE_HW --> XCODE_REQ
    LINUX_HW --> SUDO_REQ
```

Sources: [internalblue/adbcore.py](), [internalblue/macoscore.py](), [internalblue/ioscore.py](), [internalblue/hcicore.py](), [doc/setup.md:13-41]()

## Platform-Specific Core Classes

Each platform implements the InternalBlue core interface through specialized classes that handle transport-layer communication and platform-specific operations.

```mermaid
graph TB
    subgraph "Core Class Hierarchy"
        IBLUE["InternalBlue<br/>Base Class"]
        
        ADBCORE["AdbInternalBlue<br/>Android ADB Transport"]
        MACCORE["macOSInternalBlue<br/>IOBluetooth Framework"]
        IOSCORE["iOSInternalBlue<br/>USB Multiplexing"]
        HCICORE["HCIInternalBlue<br/>BlueZ HCI Sockets"]
    end
    
    subgraph "Key Methods per Platform"
        ADB_METHODS["device_list()<br/>setupSerial()<br/>_setupSerialSu()"]
        MAC_METHODS["_setupSocket()<br/>IOBluetoothExtended"]
        IOS_METHODS["_setupSocket()<br/>internalblued daemon"]
        HCI_METHODS["_setupSocket()<br/>vendor_diag enable"]
    end
    
    subgraph "Platform Detection"
        ADB_DETECT["adb devices<br/>USB Debug Bridge"]
        MAC_DETECT["IOBluetooth.framework<br/>System Framework"]
        IOS_DETECT["usbmuxd<br/>libimobiledevice"]
        HCI_DETECT["/dev/rfcomm<br/>/sys/kernel/debug"]
    end
    
    IBLUE --> ADBCORE
    IBLUE --> MACCORE
    IBLUE --> IOSCORE
    IBLUE --> HCICORE
    
    ADBCORE --> ADB_METHODS
    MACCORE --> MAC_METHODS
    IOSCORE --> IOS_METHODS
    HCICORE --> HCI_METHODS
    
    ADBCORE --> ADB_DETECT
    MACCORE --> MAC_DETECT
    IOSCORE --> IOS_DETECT
    HCICORE --> HCI_DETECT
```

Sources: [internalblue/core.py](), [internalblue/adbcore.py](), [internalblue/macoscore.py](), [internalblue/ioscore.py](), [internalblue/hcicore.py]()

## iOS Development Environment

iOS development requires the most complex setup due to jailbreak requirements and device-specific considerations for UART vs PCIe hardware interfaces.

### Device Categories and Requirements

| Device Type | Example Models | Transport | Daemon Package |
|-------------|----------------|-----------|----------------|
| UART Devices | iPhone 6, 7, 8, SE | Serial UART | `internalblued_iphoneos-arm.deb` |
| PCIe Devices | iPhone 11, 12, 13, SE2 | PCIe Interface | `internalblued_0.0.1-54+debug_iphoneos-arm.deb` |

```mermaid
graph LR
    subgraph "iOS Device Categories"
        UART_DEV["UART Devices<br/>iPhone 6/7/8/SE"]
        PCIE_DEV["PCIe Devices<br/>iPhone 11/12/13/SE2"]
    end
    
    subgraph "Daemon Packages"
        UART_PKG["ios/packages/<br/>internalblued_iphoneos-arm.deb"]
        PCIE_PKG["ios-pcie/packages/<br/>internalblued_0.0.1-54+debug.deb"]
    end
    
    subgraph "Firmware Modifications"
        UART_FW["BlueTool Patches<br/>WriteRAM Bypass"]
        PCIE_FW["Hazelnut/Moana Firmware<br/>fpibro.py Checksums"]
    end
    
    subgraph "Installation Tools"
        JTOOL["jtool2<br/>Binary Analysis"]
        DPKG["dpkg -i<br/>Package Installation"]
        USBMUX["usbmuxd<br/>TCP Port Forwarding"]
    end
    
    UART_DEV --> UART_PKG
    PCIE_DEV --> PCIE_PKG
    
    UART_PKG --> UART_FW
    PCIE_PKG --> PCIE_FW
    
    UART_PKG --> JTOOL
    PCIE_PKG --> JTOOL
    JTOOL --> DPKG
    DPKG --> USBMUX
```

Sources: [doc/ios.md:1-44](), [ios/packages/](), [ios-pcie/packages/](), [ios/firmware/](), [ios-pcie/firmware/]()

### iOS WriteRAM Bypass Methods

Different iPhone generations require different approaches to bypass WriteRAM restrictions introduced in iOS security mitigations.

```mermaid
graph TB
    subgraph "Bypass Methods by Device"
        CHECKM8["checkm8 Devices<br/>iPhone 6/7/8/SE<br/>UART Interface"]
        UNC0VER["unc0ver Devices<br/>iPhone 11/12/13/SE2<br/>PCIe Interface"]
    end
    
    subgraph "UART Bypass Process"
        UART_MODIFY["Modify BlueTool<br/>Replace 0x4C with 0x42"]
        UART_REPLACE["Copy to /usr/sbin/<br/>BlueTool + BlueTool.sbin"]
        UART_RESTART["killall bluetoothd<br/>internalblued BlueTool"]
    end
    
    subgraph "PCIe Bypass Process"
        PCIE_COPY["Copy firmware to /tmp/<br/>fpibro.py checksum fix"]
        PCIE_LOAD["BlueTool load command<br/>bcm -w /tmp/firmware.bin"]
        PCIE_VERIFY["Verify no errors<br/>No 'bcm returned -1'"]
    end
    
    subgraph "Firmware Files"
        HAZELNUT["Hazelnut_iPhone12+13_iOS15.2.bin<br/>iPhone 12/13 Compatible"]
        MOANA["Moana_iPhone11+SE2_iOS15.bin<br/>iPhone 11/SE2 Compatible"]
        BLUETOOL_13["BlueTool_iPhone8_iOS13.6<br/>Pre-A12 Devices"]
        BLUETOOL_14["BlueTool_iPhone7+8_iOS14.3<br/>iPhone 7/8 Compatible"]
    end
    
    CHECKM8 --> UART_MODIFY
    UNC0VER --> PCIE_COPY
    
    UART_MODIFY --> UART_REPLACE
    UART_REPLACE --> UART_RESTART
    
    PCIE_COPY --> PCIE_LOAD
    PCIE_LOAD --> PCIE_VERIFY
    
    UNC0VER --> HAZELNUT
    UNC0VER --> MOANA
    CHECKM8 --> BLUETOOL_13
    CHECKM8 --> BLUETOOL_14
```

Sources: [doc/ios.md:47-123](), [ios/firmware/BlueTool_iPhone8_iOS13.6](), [ios/firmware/BlueTool_iPhone7+8_iOS14.3](), [ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin](), [ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin]()

## macOS Development Environment

macOS setup requires framework compilation and proper SDK configuration for IOBluetooth private API access.

```mermaid
graph TB
    subgraph "macOS Requirements"
        HOMEBREW["Homebrew Package Manager<br/>python3, cmake, git"]
        XCODE["Xcode 10.2.1+<br/>macOS Mojave and newer"]
        SWIFT_RT["Swift 5 Runtime Support<br/>High Sierra compatibility"]
    end
    
    subgraph "Framework Options"
        PRECOMPILED["IOBluetoothExtended.framework.zip<br/>High Sierra and older"]
        SELF_BUILD["Compile from source<br/>IOBluetoothExtended.xcodeproj"]
    end
    
    subgraph "Installation Paths"
        FRAMEWORK_PATH["macos/IOBluetoothExtended/<br/>Framework location"]
        CORE_PATH["macoscore.py<br/>Framework loading"]
    end
    
    subgraph "Compatibility Matrix"
        HIGH_SIERRA["macOS High Sierra<br/>Precompiled framework only"]
        CATALINA["macOS Catalina<br/>Best support + WriteRAM"]
        BIG_SUR["macOS Big Sur<br/>WriteRAM blocked"]
    end
    
    HOMEBREW --> XCODE
    XCODE --> SELF_BUILD
    SWIFT_RT --> PRECOMPILED
    
    PRECOMPILED --> FRAMEWORK_PATH
    SELF_BUILD --> FRAMEWORK_PATH
    FRAMEWORK_PATH --> CORE_PATH
    
    HIGH_SIERRA --> PRECOMPILED
    CATALINA --> SELF_BUILD
    BIG_SUR --> SELF_BUILD
```

Sources: [doc/macos.md:1-112](), [macos/IOBluetoothExtended.framework.zip](), [macos/IOBluetoothExtended/IOBluetoothExtended.xcodeproj/]()

## Android Development Environment

Android setup involves either using pre-built bluetooth.default.so libraries or compiling custom versions with debugging features enabled.

### Android Bluetooth Stack Modifications

```mermaid
graph TB
    subgraph "Android Versions"
        ANDROID_5["Android 5.1.1<br/>HCI sniffing only"]
        ANDROID_6["Android 6.0.1<br/>Full H4 diagnostics"]
        ANDROID_7["Android 7.1.2<br/>Full H4 diagnostics"]
        ANDROID_8["Android 8.1.0<br/>No H4 support"]
        ANDROID_9["Android 9/10<br/>Serial forwarding"]
    end
    
    subgraph "Build Configurations"
        AOSP_BUILD["AOSP Build<br/>bdroid_CFLAGS='-DBT_NET_DEBUG=TRUE'"]
        LINEAGE_BUILD["LineageOS Build<br/>bluetooth_CFLAGS='-DBT_NET_DEBUG=TRUE'"]
        PREBUILT["Prebuilt Libraries<br/>bluetooth.default.so"]
    end
    
    subgraph "Installation Process"
        ADB_PUSH["adb push bluetooth.default.so<br/>/sdcard/"]
        REMOUNT["mount -o remount,rw /system<br/>Root access required"]
        INSTALL["cp to /system/lib/hw/<br/>chmod 644, chown root:root"]
        HCI_SNOOP["Enable HCI snoop log<br/>Developer settings"]
    end
    
    subgraph "Fallback Methods"
        SERIAL_FWD["Serial Forwarding<br/>_setupSerialSu()"]
        NETCAT["nc -l -p 8872/8873<br/>btsnoop_hci.log tail"]
        BUSYBOX["busybox app<br/>netcat implementation"]
    end
    
    ANDROID_6 --> AOSP_BUILD
    ANDROID_7 --> LINEAGE_BUILD
    ANDROID_8 --> PREBUILT
    ANDROID_9 --> SERIAL_FWD
    
    AOSP_BUILD --> ADB_PUSH
    LINEAGE_BUILD --> ADB_PUSH
    PREBUILT --> ADB_PUSH
    
    ADB_PUSH --> REMOUNT
    REMOUNT --> INSTALL
    INSTALL --> HCI_SNOOP
    
    SERIAL_FWD --> NETCAT
    NETCAT --> BUSYBOX
```

Sources: [doc/android.md:1-282](), [android/android6_0_1/](), [android/android7_1_2/](), [android/android8_1_0/]()

### Samsung Device Firmware Bypasses

Samsung devices require specific firmware modifications to restore read/write RAM capabilities.

```mermaid
graph TB
    subgraph "Samsung Device Support"
        S8_SERIES["Galaxy S8/S8+/Note 8<br/>bcm4361B0_semco.hcd"]
        S10_SERIES["Galaxy S10/S10e/S10+<br/>bcm4375B1_semco.hcd"]
        S20_SERIES["Galaxy S20/Note 20<br/>bcm4375B1_semco.hcd"]
    end
    
    subgraph "Firmware Modifications"
        S8_FW["samsung_s8_2020-06_vendor_firmware<br/>RNG patched, RW-RAM unpatched"]
        S10_FW["samsung_s10e_2019-06-04_vendor_firmware<br/>Pre-restriction patches"]
        NOTE20_FW["samsung_s10e_note20-5g_2021-01-21<br/>bcm4375B1_semco.hcd"]
    end
    
    subgraph "Installation Process"
        REMOUNT_VENDOR["mount -o remount,rw /vendor<br/>Vendor partition access"]
        REPLACE_HCD["Replace .hcd files<br/>/vendor/firmware/"]
        VERIFY_WRITEASM["writeasm 0x17A210 b.w 0x5E980<br/>Re-enable blocked commands"]
    end
    
    subgraph "HCI Command Changes"
        OLD_WRITE["VSC_Write_RAM = 0xFC4C<br/>Original command"]
        NEW_WRITE["VSC_Write_RAM = 0xC6F<br/>Modified handler"]
        ENABLE_ALL["Re-enable all blocked commands<br/>writeasm command"]
    end
    
    S8_SERIES --> S8_FW
    S10_SERIES --> S10_FW
    S20_SERIES --> NOTE20_FW
    
    S8_FW --> REMOUNT_VENDOR
    S10_FW --> REMOUNT_VENDOR
    NOTE20_FW --> REMOUNT_VENDOR
    
    REMOUNT_VENDOR --> REPLACE_HCD
    REPLACE_HCD --> VERIFY_WRITEASM
    
    NOTE20_FW --> OLD_WRITE
    OLD_WRITE --> NEW_WRITE
    NEW_WRITE --> ENABLE_ALL
```

Sources: [doc/android.md:48-83](), [android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip](), [android/samsung_s10e_2019-06-04_vendor_firmware.zip](), [android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd]()

## Linux and BlueZ Environment

Linux setup provides the most straightforward installation but requires privileged access for most operations.

### BlueZ Integration and Device Setup

```mermaid
graph TB
    subgraph "Supported Hardware"
        RPI["Raspberry Pi 3/3+/4<br/>BCM43438/BCM4345C0"]
        EVAL_20819["CYW20819A Eval Board<br/>115200 baud, Broadcom driver"]
        EVAL_20735["CYW20735B1 Eval Board<br/>3000000 baud rate"]
        EXT_DONGLES["External USB Dongles<br/>Various Broadcom chips"]
    end
    
    subgraph "Device Attachment"
        BTATTACH_819["btattach -P bcm --speed 115200<br/>-B /dev/ttyUSB0"]
        BTATTACH_735["btattach -B /dev/ttyUSB0<br/>-S 3000000"]
        STTY_CONFIG["stty -F /dev/ttyUSB0 3000000<br/>Manual baud rate"]
    end
    
    subgraph "HCI Configuration"
        HCI_UP["hciconfig hci1 up<br/>Enable HCI interface"]
        HCI_LIST["hcitool dev<br/>List available devices"]
        HCI_SCAN["hcitool scan/lescan<br/>Device discovery"]
    end
    
    subgraph "Diagnostics Enable"
        VENDOR_DIAG["echo 1 > /sys/kernel/debug/<br/>bluetooth/hci0/vendor_diag"]
        BTMON["btmon<br/>Monitor diagnostic traffic"]
        WIRESHARK["Wireshark bluetooth-monitor<br/>Packet analysis"]
    end
    
    subgraph "Firmware Issues"
        SPECTRA_BUG["Spectra Bug Fixes<br/>Patchram read timeout"]
        FW_DOWNGRADE["Firmware Downgrade<br/>BCM4345C0.hcd replacement"]
        RPI_DISTRO["RPi-Distro/bluez-firmware<br/>GitHub repository"]
    end
    
    EVAL_20819 --> BTATTACH_819
    EVAL_20735 --> BTATTACH_735
    EVAL_20735 --> STTY_CONFIG
    
    BTATTACH_819 --> HCI_UP
    BTATTACH_735 --> HCI_UP
    STTY_CONFIG --> HCI_UP
    
    HCI_UP --> HCI_LIST
    HCI_LIST --> HCI_SCAN
    
    HCI_UP --> VENDOR_DIAG
    VENDOR_DIAG --> BTMON
    BTMON --> WIRESHARK
    
    RPI --> SPECTRA_BUG
    SPECTRA_BUG --> FW_DOWNGRADE
    FW_DOWNGRADE --> RPI_DISTRO
```

Sources: [doc/linux_bluez.md:1-118](), [linux/bias_linux-4.14.111.diff]()

## Cross-Platform Considerations

### Firmware Definition System

InternalBlue uses a firmware definition system to handle chip-specific configurations across all platforms.

```mermaid
graph LR
    subgraph "Firmware Definition Files"
        FW_0x3040["fw_0x3040.py<br/>BCM4375B1 definitions"]
        FW_GENERIC["fw.py<br/>Base firmware class"]
        FW_OTHER["fw_*.py<br/>Chip-specific configs"]
    end
    
    subgraph "Chip Detection"
        VERSION_CMD["HCI Read Local Version<br/>Controller identification"]
        CHIP_MAP["Chip ID to fw_*.py<br/>Automatic selection"]
        FALLBACK["Generic firmware<br/>Minimal functionality"]
    end
    
    subgraph "Platform Usage"
        ANDROID_CHIPS["BCM4339, BCM4375<br/>Samsung, Nexus devices"]
        IOS_CHIPS["BCM20703, BCM4387<br/>iPhone generations"]
        MACOS_CHIPS["BCM20703A2<br/>MacBook internal"]
        LINUX_CHIPS["BCM43438, CYW20735<br/>Pi3/4, eval boards"]
    end
    
    VERSION_CMD --> CHIP_MAP
    CHIP_MAP --> FW_0x3040
    CHIP_MAP --> FW_OTHER
    CHIP_MAP --> FALLBACK
    
    FW_0x3040 --> ANDROID_CHIPS
    FW_OTHER --> IOS_CHIPS
    FW_OTHER --> MACOS_CHIPS
    FW_OTHER --> LINUX_CHIPS
```

Sources: [internalblue/fw/fw_0x3040.py](), [internalblue/fw/fw.py](), [examples/keychange/ios_keychange.js:19-36]()

### Security Research Examples

All platforms support the same core security research capabilities, with platform-specific implementation details handled by the respective core classes.

| Research Area | iOS Support | macOS Support | Android Support | Linux Support |
|---------------|-------------|---------------|-----------------|---------------|
| KNOB Attack | ✓ | ✓ | ✓ | ✓ |
| MagicPairing | ✓ | ✓ | ✗ | ✗ |
| RNG Analysis | ✓ | ✓ | ✓ | ✓ |
| Key Change Detection | ✓ | ✓ | ✓ | ✓ |
| LMP Injection | ✓ | ✓ | ✓ | ✓ |
| Memory Read/Write | Platform-dependent | Platform-dependent | Platform-dependent | Platform-dependent |

Sources: [examples/knob/](), [examples/magicpairing/](), [examples/rng/](), [examples/keychange/ios_keychange.js](), [doc/keychange.md]()

This guide provides the foundation for platform-specific InternalBlue development. Each platform section contains detailed setup instructions, troubleshooting guides, and platform-specific considerations for successful operation.

---

# Page: iOS Development

# iOS Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/ios.md](doc/ios.md)
- [ios-pcie/changes.txt](ios-pcie/changes.txt)
- [ios-pcie/firmware/BCM4387C2_19.3.384.3994_PCIE_Hazelnut_CLPC_OS_USI_20211011_rw.bin](ios-pcie/firmware/BCM4387C2_19.3.384.3994_PCIE_Hazelnut_CLPC_OS_USI_20211011_rw.bin)
- [ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin](ios-pcie/firmware/Hazelnut_iPhone12+13_iOS15.2.bin)
- [ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin](ios-pcie/firmware/Moana_iPhone11+SE2_iOS15.bin)
- [ios-pcie/ios-proxy.m](ios-pcie/ios-proxy.m)
- [ios-pcie/layout/DEBIAN/postinst](ios-pcie/layout/DEBIAN/postinst)
- [ios-pcie/main.m](ios-pcie/main.m)
- [ios-pcie/packages/com.ttdennis.internalblued_0.0.1-70+debug_iphoneos-arm.deb](ios-pcie/packages/com.ttdennis.internalblued_0.0.1-70+debug_iphoneos-arm.deb)
- [ios/firmware/BlueTool_iPhone7+8_iOS14.3](ios/firmware/BlueTool_iPhone7+8_iOS14.3)
- [ios/firmware/BlueTool_iPhone7+8_iOS14.7](ios/firmware/BlueTool_iPhone7+8_iOS14.7)
- [ios/firmware/BlueTool_iPhone8_iOS13.6](ios/firmware/BlueTool_iPhone8_iOS13.6)

</details>



This page documents iOS development within the InternalBlue framework, focusing on the implementation of Bluetooth experimentation capabilities on jailbroken iOS devices. It covers the `internalblued` daemon architecture, transport layer implementations, device support, and development workflow for iPhone-based Bluetooth research.

For information about other platform implementations, see [macOS Development](#8.2), [Android Development](#8.3), and [Linux and BlueZ](#8.4).

## Architecture Overview

The iOS implementation of InternalBlue centers around the `internalblued` daemon, which acts as a proxy between the iOS Bluetooth stack and external InternalBlue clients. The daemon redirects iOS Bluetooth socket access and exposes it as a TCP socket for sending HCI commands to the Bluetooth controller.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "InternalBlue Client"
        CLIENT["InternalBlue Core<br/>ioscore.py"]
    end
    
    subgraph "iOS Device (Jailbroken)"
        DAEMON["internalblued Daemon<br/>main.m"]
        PROXY["iOS Proxy<br/>ios-proxy.m"]
        XPC["XPC Protocol<br/>xpc_protocol.h"]
        LAUNCHD["LaunchDaemon<br/>com.ttdennis.internalblued.plist"]
    end
    
    subgraph "iOS System"
        BLUETOOTHD["bluetoothd"]
        ACT["AppleConvergedTransport<br/>/usr/lib/AppleConvergedTransport.dylib"]
        KERNEL["Bluetooth Kernel"]
    end
    
    subgraph "Hardware"
        UART_CHIP["UART Controller<br/>iPhone 6-8, SE"]
        PCIE_CHIP["PCIe Controller<br/>iPhone 11-13, SE2"]
    end
    
    CLIENT -->|"TCP Socket<br/>Port 1234"| DAEMON
    DAEMON --> PROXY
    DAEMON --> XPC
    LAUNCHD --> DAEMON
    PROXY --> ACT
    ACT --> KERNEL
    KERNEL --> UART_CHIP
    KERNEL --> PCIE_CHIP
    
    style DAEMON fill:#e1f5fe
    style PROXY fill:#f3e5f5
    style ACT fill:#fff3e0
```

Sources: [ios-pcie/main.m:1-182](), [ios-pcie/ios-proxy.m:1-307](), [doc/ios.md:1-155]()

### Transport Layer Implementation

```mermaid
graph LR
    subgraph "Transport Functions"
        INIT["load_AppleConvergedTransport()<br/>ios-proxy.m:38"]
        BTI["connect_bti_transport()<br/>ios-proxy.m:54"]
        HCI["connect_hci_transport()<br/>ios-proxy.m:69"]
        ACL["connect_acl_transport()<br/>ios-proxy.m:88"]
        SCO["connect_sco_transport()<br/>ios-proxy.m:104"]
    end
    
    subgraph "Connection Structure"
        CONN["my_connection_t<br/>bti_transport<br/>hci_transport<br/>acl_transport<br/>sco_transport"]
    end
    
    subgraph "AppleConvergedTransport API"
        ACTINIT["AppleConvergedTransportInitParameters"]
        ACTCREATE["AppleConvergedTransportCreate"]
        ACTWRITE["AppleConvergedTransportWrite"]
        ACTREAD["AppleConvergedTransportRead"]
        ACTFREE["AppleConvergedTransportFree"]
    end
    
    INIT --> ACTINIT
    BTI --> ACTCREATE
    HCI --> ACTCREATE
    ACL --> ACTCREATE
    SCO --> ACTCREATE
    
    BTI --> CONN
    HCI --> CONN
    ACL --> CONN
    SCO --> CONN
    
    CONN --> ACTWRITE
    CONN --> ACTREAD
    CONN --> ACTFREE
```

Sources: [ios-pcie/ios-proxy.m:29-119](), [ios-pcie/ios-proxy.h:1-50]()

## Transport Methods

InternalBlue for iOS supports two distinct transport methods based on the underlying iPhone hardware architecture.

### UART Transport

UART transport is used for older iPhone models that communicate with Bluetooth controllers via UART interface.

**Supported Devices:**
- iPhone 6, 7, 8
- iPhone SE (1st generation)
- iPhone XR (untested)

**Implementation Location:** `ios/` directory

**Key Characteristics:**
- Uses traditional UART communication
- Requires modified `BlueTool` for WriteRAM bypass
- Subject to Spectra mitigation starting iOS 13.3

### PCIe Transport

PCIe transport is used for newer iPhone models with PCIe-connected Bluetooth controllers.

**Supported Devices:**
- iPhone 11, 12, 13
- iPhone SE (2nd generation)
- iPhone Xs (untested)

**Implementation Location:** `ios-pcie/` directory

**Key Features:**
- Uses `AppleConvergedTransport.dylib` for PCIe communication
- Supports multiple transport channels (BTI, HCI, ACL, SCO)
- Requires firmware with WriteRAM bypass built-in

Sources: [doc/ios.md:11-24](), [ios-pcie/ios-proxy.m:54-119]()

## Device Compatibility Matrix

| Device | iOS Version | Transport | Firmware Required | Status |
|--------|-------------|-----------|-------------------|---------|
| iPhone 6-8, SE | 13.6+ | UART | Modified BlueTool | Supported |
| iPhone 11, SE2 | 14.x-15.x | PCIe | Moana_iPhone11+SE2_iOS15.bin | Supported |
| iPhone 12-13 | 14.x-15.x | PCIe | Hazelnut_iPhone12+13_iOS15.2.bin | Supported |
| iPhone Xs | Various | PCIe | Standard PCIe firmware | Untested |
| iPhone XR | Various | UART | Modified BlueTool | Untested |

Sources: [doc/ios.md:11-24](), [doc/ios.md:64-81]()

## Installation and Setup

### Package Installation

InternalBlue provides pre-compiled `.deb` packages for both transport methods:

1. **UART devices:** `ios/packages/com.ttdennis.internalblued_0.0.1_iphoneos-arm.deb`
2. **PCIe devices:** `ios-pcie/packages/com.ttdennis.internalblued_0.0.1-54+debug_iphoneos-arm.deb`

**Installation Steps:**
```bash
# Transfer .deb file to iOS device
# Install via dpkg
dpkg -i your-deb-file.deb
```

**Dependencies:**
- `jtool2` (available from kiiimo repo via Cydia)
- Jailbroken iOS device
- `usbmuxd` for USB communication

### Daemon Configuration

The `internalblued` daemon runs as a LaunchDaemon and listens on TCP port 1234 by default.

**Key Configuration Functions:**

```mermaid
graph TB
    subgraph "Daemon Lifecycle"
        MAIN["main()<br/>main.m:132"]
        GET_PORT["get_proxy_port()<br/>main.m:14"]
        PREF_CHECK["proxy_pref_on()<br/>main.m:33"]
        START["start_proxy()<br/>main.m:96"]
        STOP["stop_proxy()<br/>main.m:105"]
    end
    
    subgraph "XPC Service"
        XPC_HANDLER["_ib_xpc_recv_handler()<br/>main.m:114"]
        XPC_CONNECTION["xpc_connection_create_mach_service"]
    end
    
    subgraph "Proxy Thread"
        PROXY_FN["proxy_fn()<br/>main.m:52"]
        SERVER["create_server()<br/>ios-proxy.m:258"]
        WAIT_CONN["wait_for_connection()<br/>ios-proxy.m:292"]
        BT_PCIE["connect_bt_pcie()<br/>ios-proxy.m:121"]
        PROXY_LOOP["proxy_bt_pcie()<br/>ios-proxy.m:150"]
    end
    
    MAIN --> GET_PORT
    MAIN --> PREF_CHECK
    MAIN --> START
    MAIN --> XPC_CONNECTION
    START --> PROXY_FN
    PROXY_FN --> SERVER
    PROXY_FN --> WAIT_CONN
    PROXY_FN --> BT_PCIE
    PROXY_FN --> PROXY_LOOP
    XPC_CONNECTION --> XPC_HANDLER
    XPC_HANDLER --> START
    XPC_HANDLER --> STOP
```

Sources: [ios-pcie/main.m:14-182](), [ios-pcie/ios-proxy.m:121-307]()

## Security Considerations

### WriteRAM Restrictions

Starting with iOS 13.3, Apple implemented Spectra mitigation that blocks WriteRAM commands to prevent escalation from `bluetoothd` to Wi-Fi chip control.

**UART Devices (checkm8 jailbreak):**
- Requires modified `BlueTool` with WriteRAM patch
- Patch changes command ID from `0x4c` to `0x42`
- **Risk:** Device may be bricked if not using tethered jailbreak

**Available Modified BlueTool Versions:**
- iOS 13.6 iPhone 8: `ios/firmware/BlueTool_iPhone8_iOS13.6`
- iOS 14.3 iPhone 7+8: `ios/firmware/BlueTool_iPhone7+8_iOS14.3`  
- iOS 14.7 iPhone 7+8: `ios/firmware/BlueTool_iPhone7+8_iOS14.7`

**PCIe Devices (unc0ver jailbreak):**
- Uses pre-patched firmware with WriteRAM bypass
- Firmware loaded to `/tmp` and activated via `BlueTool`
- Safer approach using `fpibro.py` for checksum fixing

### Firmware Bypass Implementation

For PCIe devices, WriteRAM bypass is implemented in the firmware itself rather than system modification:

- **iPhone 11+SE2:** `Moana_iPhone11+SE2_iOS15.bin`
- **iPhone 12+13:** `Hazelnut_iPhone12+13_iOS15.2.bin`

Sources: [doc/ios.md:47-124](), [ios-pcie/firmware/]()

## Development Workflow

### Building from Source

InternalBlue iOS components can be built using the Theos build system:

**Prerequisites:**
1. Install [Theos](https://github.com/theos/theos)
2. Install iOS SDK with PrivateFramework headers
3. Configure build environment

**Build Process:**
```bash
# In ios/ or ios-pcie/ directory
make package
# Output: packages/com.ttdennis.internalblued_*.deb
```

### Proxy Communication Flow

```mermaid
sequenceDiagram
    participant Client as "InternalBlue Client"
    participant Daemon as "internalblued"
    participant Proxy as "ios-proxy.m"
    participant ACT as "AppleConvergedTransport"
    participant BT as "Bluetooth HW"
    
    Client->>Daemon: TCP connect (port 1234)
    Daemon->>Proxy: proxy_bt_pcie()
    Proxy->>ACT: AppleConvergedTransportCreate()
    ACT-->>Proxy: Transport handles
    
    loop Communication
        Client->>Daemon: HCI Command (H4 format)
        Daemon->>Proxy: Route by H4 type
        alt H4 type 1,4 (HCI)
            Proxy->>ACT: AppleConvergedTransportWrite(hci_transport)
        else H4 type 2 (ACL)
            Proxy->>ACT: AppleConvergedTransportWrite(acl_transport)
        else H4 type 7 (BTI)
            Proxy->>ACT: AppleConvergedTransportWrite(bti_transport)
        end
        ACT->>BT: Hardware command
        BT-->>ACT: Hardware response
        ACT-->>Proxy: AppleConvergedTransportRead()
        Proxy-->>Client: Response with H4 header
    end
```

Sources: [ios-pcie/ios-proxy.m:150-256](), [ios-pcie/main.m:52-94]()

### Testing and Debugging

**Prerequisites for Testing:**
- Jailbroken iOS device
- Bluetooth disabled in Settings app
- `usbmux` installed for port forwarding
- Appropriate firmware for device type

**Connection Testing:**
```python
# Example InternalBlue connection
import internalblue
ib = internalblue.ioscore.iOSCore()
ib.connect()
```

**Debugging Tools:**
- Console logs via `NSLog` statements
- XPC service debugging through Console app
- Bluetooth state monitoring in Settings app

Sources: [doc/ios.md:37-45](), [ios-pcie/main.m:114-130]()

---

# Page: macOS Development

# macOS Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd](android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd)
- [android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip](android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip)
- [doc/android.md](doc/android.md)
- [doc/macos.md](doc/macos.md)
- [internalblue/fw/fw_0x3032.py](internalblue/fw/fw_0x3032.py)
- [internalblue/fw/fw_0x3040.py](internalblue/fw/fw_0x3040.py)

</details>



This document provides a comprehensive guide for setting up and using InternalBlue on macOS systems. It covers installation procedures, IOBluetooth framework configuration, macOS-specific implementation details, and platform-specific considerations for Bluetooth security research on Apple devices.

For information about iOS development and mobile Apple devices, see [iOS Development](#8.1). For cross-platform core architecture details, see [Platform Cores](#3.2).

## Prerequisites and System Requirements

InternalBlue on macOS requires specific software dependencies and hardware compatibility for optimal functionality.

### Software Dependencies

```mermaid
graph TD
    HOST["macOS Host System"] --> BREW["Homebrew Package Manager"]
    BREW --> PYTHON["Python 3"]
    BREW --> CMAKE["CMake Build System"]
    BREW --> GIT["Git (Optional)"]
    
    PYTHON --> VENV["Virtual Environment"]
    VENV --> DEPS["InternalBlue Dependencies"]
    
    DEPS --> BASIC["Basic Installation<br/>macoscore extras"]
    DEPS --> FULL["Full Installation<br/>binutils support"]
    
    FULL --> BINUTILS["ARM Binutils<br/>Assembly/Disassembly"]
```

**Software Dependencies Overview**

| Component | Purpose | Installation Method |
|-----------|---------|-------------------|
| `homebrew` | Package manager | Manual installation from brew.sh |
| `python3` | Runtime environment | `brew install python3` |
| `cmake` | Build system | `brew install cmake` |
| `git` | Source control (optional) | `brew install git` |
| `binutils-arm` | ARM assembly/disassembly | Custom brew formula |

Sources: [doc/macos.md:1-6]()

### Hardware Compatibility

```mermaid
graph LR
    MACOS["macOS Versions"] --> HS["High Sierra<br/>Precompiled Framework"]
    MACOS --> MOJAVE["Mojave+<br/>Xcode Compilation"]
    MACOS --> CATALINA["Catalina<br/>Optimal Support"]
    MACOS --> BIGSUR["Big Sur<br/>Limited writemem"]
    
    CHIPS["Broadcom Chips"] --> BCM20703["BCM20703A2<br/>Best Support"]
    CHIPS --> BCM4364["BCM4364B3<br/>MacBook Pro 2019-2020"]
    CHIPS --> OTHER["Other Broadcom<br/>Basic Support"]
    
    CATALINA --> BCM20703
    CATALINA --> SYMBOLS["Polypyus Symbols<br/>Available"]
    CATALINA --> WRITEMEM["writemem Command<br/>Functional"]
```

**macOS Version Compatibility Matrix**

| macOS Version | Framework Support | Bluetooth Stack Access | writemem Support |
|---------------|------------------|------------------------|------------------|
| High Sierra | Precompiled only | Full | Yes |
| Mojave+ | Xcode compilation | Full | Yes |
| Catalina | Full support | Full | Yes |
| Big Sur | Full support | Full | **Blocked** |

Sources: [doc/macos.md:8-16](), [doc/macos.md:107-111]()

## Installation Process

The installation process involves obtaining source code, setting up a Python virtual environment, and installing platform-specific dependencies.

### Source Code Acquisition

```bash
# Method 1: Git clone
git clone https://github.com/seemoo-lab/internalblue
cd internalblue

# Method 2: Direct download
curl -LJO https://github.com/seemoo-lab/internalblue/archive/master.zip
unzip internalblue-master.zip
cd internalblue-master
```

### Virtual Environment Setup

```mermaid
graph TD
    SYSTEM["System Python 3"] --> VENV_INSTALL["pip3 install virtualenv"]
    VENV_INSTALL --> CREATE["virtualenv -p python3 venv"]
    CREATE --> ACTIVATE["source venv/bin/activate"]
    
    ACTIVATE --> CHOICE{"Assembly Support<br/>Required?"}
    CHOICE -->|No| BASIC["pip install -e .[macoscore]"]
    CHOICE -->|Yes| BINUTILS_SETUP["Install ARM Binutils"]
    
    BINUTILS_SETUP --> BINUTILS_INSTALL["brew install binutils-arm.rb"]
    BINUTILS_INSTALL --> FULL["pip install -e .[macoscore,binutils]"]
```

**Dependency Installation Options**

| Installation Type | Command | Features |
|------------------|---------|----------|
| Basic | `pip install -e .[macoscore]` | Core functionality only |
| Full | `pip install -e .[macoscore,binutils]` | ARM assembly/disassembly support |

Sources: [doc/macos.md:34-62]()

## IOBluetooth Framework Configuration

The IOBluetooth framework provides the interface between InternalBlue and macOS Bluetooth stack through private APIs.

### Framework Architecture

```mermaid
graph TB
    INTERNALBLUE["InternalBlue Core"] --> MACOSCORE["macoscore.py"]
    MACOSCORE --> FRAMEWORK["IOBluetoothExtended.framework"]
    
    FRAMEWORK --> PRIVATE_API["Private IOBluetooth APIs"]
    PRIVATE_API --> BLUETOOTH_STACK["macOS Bluetooth Stack"]
    BLUETOOTH_STACK --> HCI["HCI Interface"]
    HCI --> HARDWARE["Broadcom Bluetooth Controller"]
    
    subgraph "Framework Options"
        PRECOMPILED["Precompiled Framework<br/>High Sierra and older"]
        COMPILED["Self-Compiled<br/>Mojave and newer"]
    end
    
    FRAMEWORK --> PRECOMPILED
    FRAMEWORK --> COMPILED
```

### Precompiled Framework Setup

For macOS High Sierra and older systems, a precompiled framework is required due to Swift runtime dependencies.

```bash
# Extract precompiled framework
unzip macos/IOBluetoothExtended.framework.zip -d macos

# Install Swift 5 Runtime Support (if needed)
# Required to resolve: Library not loaded: @rpath/libswiftCore.dylib
```

**Framework Path Configuration**

The framework path may need adjustment in `macoscore.py` depending on installation location.

Sources: [doc/macos.md:66-78]()

### Self-Compilation Setup

For macOS Mojave and newer with Xcode 10.2.1+, the framework can be compiled from source.

```mermaid
graph LR
    XCODE["Xcode 10.2.1+"] --> PROJECT["IOBluetoothExtended.xcodeproj"]
    PROJECT --> BUILD["⌘ + B Build Command"]
    BUILD --> FRAMEWORK["Compiled Framework"]
    
    FRAMEWORK --> MACOSCORE["macoscore.py Integration"]
```

```bash
# Open Xcode project
open internalblue/macos/IOBluetoothExtended/IOBluetoothExtended.xcodeproj/

# Build with Command+B in Xcode
```

Sources: [doc/macos.md:80-89]()

## macOS Core Implementation

The macOS-specific implementation is handled through the `macoscore.py` module, which extends the base InternalBlue core with platform-specific functionality.

### Core Architecture

```mermaid
graph TD
    CORE["internalblue.core"] --> MACOSCORE["macoscore.py"]
    
    MACOSCORE --> FRAMEWORK_LOADER["IOBluetooth Framework Loader"]
    MACOSCORE --> HCI_HANDLER["HCI Command Handler"]
    MACOSCORE --> MEMORY_ACCESS["Memory Read/Write Operations"]
    
    FRAMEWORK_LOADER --> IOBT_EXTENDED["IOBluetoothExtended.framework"]
    HCI_HANDLER --> VENDOR_COMMANDS["Broadcom Vendor Commands"]
    MEMORY_ACCESS --> PATCH_SYSTEM["Firmware Patching"]
    
    subgraph "Platform Features"
        SOCKET_ACCESS["Direct Socket Access"]
        PACKET_LOGGER["PacketLogger Integration"]
        ULIMIT_HANDLING["File Descriptor Management"]
    end
    
    MACOSCORE --> SOCKET_ACCESS
    MACOSCORE --> PACKET_LOGGER
    MACOSCORE --> ULIMIT_HANDLING
```

### Startup and Execution

```bash
# Standard startup
python3 -m internalblue.cli

# Alternative shortcut
internalblue
```

The `macoscore.py` implementation provides:
- Direct access to macOS Bluetooth stack through IOBluetooth framework
- Vendor-specific command support for Broadcom chips
- Memory read/write operations for firmware analysis
- Integration with macOS development tools

Sources: [doc/macos.md:90-97]()

## Firmware Support

InternalBlue supports multiple Broadcom firmware variants commonly found in Apple devices.

### Supported Firmware Definitions

```mermaid
graph TD
    FIRMWARE["Firmware Support"] --> BCM4364B3_NEW["BCM4364B3<br/>fw_0x3040.py"]
    FIRMWARE --> BCM4364B3_OLD["BCM4364B3<br/>fw_0x3032.py"]
    
    BCM4364B3_NEW --> MBP_2020["MacBook Pro 2019-2020<br/>macOS 11.1"]
    BCM4364B3_OLD --> MBP_2019["MacBook Pro 2019-2020<br/>macOS 10.15.4-5"]
    
    subgraph "Memory Layout"
        ROM["ROM: 0x00000000-0x0009FFFF"]
        PATCHES["Patches: 0x00100000-0x0011FFFF"]
        RAM["RAM: 0x00200000-0x0025FFFF"]
        EXTRA["Extra: 0x00300000-0x00307FFF"]
    end
    
    BCM4364B3_NEW --> ROM
    BCM4364B3_NEW --> PATCHES
    BCM4364B3_NEW --> RAM
    BCM4364B3_NEW --> EXTRA
```

**Firmware Configuration Comparison**

| Firmware | Target Device | macOS Version | Patchram Slots | Memory Sections |
|----------|---------------|---------------|----------------|-----------------|
| `fw_0x3040.py` | MacBook Pro 2019-2020 | 11.1 | 128 (78 used) | 4 sections |
| `fw_0x3032.py` | MacBook Pro 2019-2020 | 10.15.4-5 | 128 (50 used) | 1 section |

### Patchram Configuration

Both firmware definitions support patchram functionality:

```python
# Common patchram settings
PATCHRAM_TARGET_TABLE_ADDRESS = 0x310000
PATCHRAM_ENABLED_BITMAP_ADDRESS = 0x310204  
PATCHRAM_VALUE_TABLE_ADDRESS = 0x100000
PATCHRAM_NUMBER_OF_SLOTS = 128
PATCHRAM_ALIGNED = False
```

Sources: [internalblue/fw/fw_0x3040.py:28-48](), [internalblue/fw/fw_0x3032.py:28-48]()

## Debugging and Development Tools

macOS provides several debugging tools and utilities for Bluetooth development and troubleshooting.

### Debugging Tools Integration

```mermaid
graph LR
    XCODE["Xcode Additional Tools"] --> PACKET_LOGGER["PacketLogger"]
    PACKET_LOGGER --> HCI_CAPTURE["HCI Packet Capture"]
    HCI_CAPTURE --> ANALYSIS["Traffic Analysis"]
    
    INTERNALBLUE["InternalBlue"] --> MEMORY_DUMP["Memory Dumping"]
    MEMORY_DUMP --> FILE_LIMITS["File Descriptor Limits"]
    FILE_LIMITS --> ULIMIT["ulimit -n 1000"]
```

### PacketLogger Usage

PacketLogger, included in Xcode Additional Tools, provides comprehensive Bluetooth packet monitoring:

- Real-time HCI packet capture
- Protocol-level traffic analysis  
- Integration with InternalBlue operations
- Debugging support for firmware interactions

### File Descriptor Management

Heavy I/O operations like ROM dumping may encounter system limits:

```bash
# Increase file descriptor limit
ulimit -n 1000
```

Common error: `Failure: creating socket: Too many open files`

Sources: [doc/macos.md:99-105]()

## Platform Limitations and Considerations

### macOS Big Sur Restrictions

macOS Big Sur introduced specific limitations affecting InternalBlue functionality:

```mermaid
graph TD
    BIGSUR["macOS Big Sur"] --> BLOCKED["writemem Command Blocked"]
    BIGSUR --> PWNTOOLS["pwntools Compatibility Issues"]
    
    BLOCKED --> WORKAROUND["Use Alternative Memory Access"]
    PWNTOOLS --> DOWNGRADE["Downgrade to pwntools 4.0.1"]
    
    subgraph "Affected Operations"
        MEMORY_WRITE["Memory Write Operations"]
        FIRMWARE_PATCH["Runtime Firmware Patching"]
        EXPLOIT_DEV["Exploit Development"]
    end
    
    BLOCKED --> MEMORY_WRITE
    BLOCKED --> FIRMWARE_PATCH  
    BLOCKED --> EXPLOIT_DEV
```

**Big Sur Compatibility Issues**

| Feature | Status | Workaround |
|---------|--------|------------|
| `writemem` command | Blocked | Use alternative memory access methods |
| pwntools latest | Incompatible | Downgrade to version 4.0.1 |
| Memory patching | Limited | Use read-only analysis |

### User Privileges

InternalBlue operates as a regular user without requiring administrator access, making it suitable for development environments with restricted privileges.

Sources: [doc/macos.md:107-111](), [doc/macos.md:1-4]()

---

# Page: Android Development

# Android Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd](android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd)
- [android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip](android/samsung_s8_2020-06_vendor_firmware_rng-patched_rw-ram-unpatched.zip)
- [doc/android.md](doc/android.md)
- [doc/macos.md](doc/macos.md)
- [internalblue/fw/fw_0x3032.py](internalblue/fw/fw_0x3032.py)
- [internalblue/fw/fw_0x3040.py](internalblue/fw/fw_0x3040.py)

</details>



This page covers Android-specific development with InternalBlue, including platform setup, ADB transport configuration, Bluetooth stack modifications, and device compatibility. This documentation focuses on using InternalBlue to perform Bluetooth security research on Android devices through the Android Debug Bridge (ADB) interface.

For general platform setup across all operating systems, see [Platform Setup Guides](#2.2). For iOS-specific development, see [iOS Development](#8.1). For Linux/BlueZ development, see [Linux and BlueZ](#8.4).

## Android Platform Architecture

InternalBlue's Android support operates through a multi-layered architecture that bridges the framework with Android's Bluetooth stack via ADB transport.

### Android Transport Layer

```mermaid
graph TB
    subgraph "Host System"
        CLI["InternalBlue CLI<br/>cli.py"]
        CORE["InternalBlue Core<br/>core.py"]
        ADB_CORE["Android ADB Core<br/>adbcore.py"]
    end
    
    subgraph "ADB Transport"
        ADB_BRIDGE["ADB Debug Bridge"]
        SOCKET_FWD["Socket Forwarding"]
        SERIAL_FWD["Serial Forwarding"]
    end
    
    subgraph "Android Device"
        BT_STACK["Bluetooth Stack<br/>bluetooth.default.so"]
        DEBUG_IFACE["Debug Interface<br/>Network Ports"]
        BTSNOOP["BT Snoop Log<br/>/data/log/bt/btsnoop_hci.log"]
        SERIAL_DEV["Serial Device<br/>/dev/ttySAC1"]
    end
    
    subgraph "Broadcom Firmware"
        BCM_FW["BCM4375/BCM4361<br/>Firmware"]
        HCD_PATCHES["HCD Patch Files<br/>/vendor/firmware/*.hcd"]
    end
    
    CLI --> CORE
    CORE --> ADB_CORE
    ADB_CORE --> ADB_BRIDGE
    ADB_BRIDGE --> SOCKET_FWD
    ADB_BRIDGE --> SERIAL_FWD
    
    SOCKET_FWD --> DEBUG_IFACE
    SERIAL_FWD --> BTSNOOP
    SERIAL_FWD --> SERIAL_DEV
    
    BT_STACK --> DEBUG_IFACE
    BT_STACK --> BTSNOOP
    BT_STACK --> BCM_FW
    
    HCD_PATCHES --> BCM_FW
```

Sources: [doc/android.md:1-67](), [internalblue/adbcore.py]()

### ADB Core Implementation

The `adbcore.py` module implements Android-specific transport by extending the base InternalBlue core with ADB communication capabilities. It provides two primary connection methods: socket-based debugging interfaces and serial forwarding as a fallback.

```mermaid
graph LR
    subgraph "ADB Core Methods"
        SETUP_SOCK["_setupSocket()<br/>Port 8872/8873"]
        SETUP_SERIAL["_setupSerialSu()<br/>Netcat + Tail"]
        CONNECT["connect()<br/>Connection Logic"]
    end
    
    subgraph "Debug Interfaces"
        HCI_SOCK["HCI Socket<br/>Port 8872"]
        CMD_SOCK["Command Socket<br/>Port 8873"]
        SNOOP_LOG["BT Snoop Log<br/>btsnoop_hci.log"]
        INPUT_BIN["Input Binary<br/>internalblue_input.bin"]
    end
    
    subgraph "Transport Fallback"
        NETCAT["Netcat (nc)<br/>busybox app"]
        TAIL_CMD["tail -f commands"]
        ROOT_REQ["Root Access<br/>Required"]
    end
    
    CONNECT --> SETUP_SOCK
    SETUP_SOCK --> HCI_SOCK
    SETUP_SOCK --> CMD_SOCK
    
    CONNECT --> SETUP_SERIAL
    SETUP_SERIAL --> NETCAT
    SETUP_SERIAL --> TAIL_CMD
    SETUP_SERIAL --> ROOT_REQ
    
    NETCAT --> SNOOP_LOG
    NETCAT --> INPUT_BIN
```

Sources: [doc/android.md:26-46](), [internalblue/adbcore.py]()

## Bluetooth Stack Modifications

Android's default Bluetooth stack requires modification to enable debugging features and support Broadcom vendor-specific H4 messages essential for InternalBlue functionality.

### Stack Patching Requirements

The Android Bluetooth stack (`bluetooth.default.so`) must be built with specific preprocessor defines to enable debugging capabilities:

| Android Version | Build Flag | H4 Support | Notes |
|----------------|------------|------------|-------|
| Android 5.1.1 | Manual config | No | HCI sniffing only |
| Android 6.0.1 | `BT_NET_DEBUG=TRUE` | Yes | Recommended for Nexus 5 |
| Android 7.1.2 | `bluetooth_CFLAGS='-DBT_NET_DEBUG=TRUE'` | Yes | Nexus 6P support |
| Android 8.1.0+ | `CFLAGS='-DBT_NET_DEBUG=TRUE'` | Limited | HCI injection requires patches |

Sources: [doc/android.md:86-99]()

### Broadcom H4 Message Support

```mermaid
graph TB
    subgraph "Standard HCI Stack"
        STD_HCI["Standard HCI<br/>Commands Only"]
        HCI_LAYER["HCI Layer<br/>Android Interface"]
    end
    
    subgraph "Patched Stack"
        BROAD_H4["Broadcom H4<br/>Diagnostics"]
        LMP_MON["LMP Monitoring"]
        LCP_MON["LCP Monitoring"]
        VENDOR_CMD["Vendor Commands"]
    end
    
    subgraph "Applied Patches"
        RECV_DIAG["android_receive_diagnostics.diff"]
        INJECT_PATCH["enable_hci_inject.diff"]
        NET_DEBUG["BT_NET_DEBUG=TRUE"]
    end
    
    STD_HCI --> BROAD_H4
    HCI_LAYER --> LMP_MON
    HCI_LAYER --> LCP_MON
    
    RECV_DIAG --> BROAD_H4
    INJECT_PATCH --> VENDOR_CMD
    NET_DEBUG --> LMP_MON
    NET_DEBUG --> LCP_MON
```

Sources: [doc/android.md:8-17](), [doc/android.md:100-104]()

## Serial Forwarding Mechanism

For Android 8+ devices where network debug interfaces were removed, InternalBlue implements serial forwarding using shell scripting and netcat.

### Serial Forwarding Implementation

```mermaid
graph LR
    subgraph "Host Commands"
        TAIL_OUT["tail -f -n +0<br/>/data/log/bt/btsnoop_hci.log"]
        NC_OUT["nc -l -p 8872"]
        NC_IN["nc -l -p 8873"]
        TAIL_IN["tail -f<br/>/sdcard/internalblue_input.bin"]
    end
    
    subgraph "Device Files"
        BTSNOOP["/data/log/bt/<br/>btsnoop_hci.log"]
        INPUT_FILE["/sdcard/<br/>internalblue_input.bin"]
        TTY_DEV["/dev/ttySAC1<br/>Serial Device"]
    end
    
    subgraph "Process Chain"
        PIPE1["Pipe 1:<br/>HCI Output"]
        PIPE2["Pipe 2:<br/>Command Input"]
    end
    
    TAIL_OUT --> BTSNOOP
    TAIL_OUT --> PIPE1
    PIPE1 --> NC_OUT
    
    NC_IN --> INPUT_FILE
    TAIL_IN --> INPUT_FILE
    TAIL_IN --> TTY_DEV
```

The serial forwarding setup executes these commands on the Android device:
```bash
tail -f -n +0 /data/log/bt/btsnoop_hci.log | nc -l -p 8872
nc -l -p 8873 >/sdcard/internalblue_input.bin  
tail -f /sdcard/internalblue_input.bin >>/dev/ttySAC1
```

Sources: [doc/android.md:32-42]()

## Hardware Support and Firmware Management

### Supported Android Devices

InternalBlue supports various Android devices with Broadcom Bluetooth chipsets:

| Device Family | Chipset | Firmware Files | Status |
|---------------|---------|----------------|--------|
| Samsung Galaxy S8/S8+ | BCM4361 | `bcm4361B0_semco.hcd` | Supported |
| Samsung Galaxy S10/S10e/S20 | BCM4375 | `bcm4375B1_semco.hcd` | Supported |
| Samsung Galaxy Note 20 | BCM4375 | Custom HCD files | Supported |
| Nexus 5 | BCM4339 | Various | Supported |
| Nexus 6P | BCM4358 | Various | Supported |

Sources: [doc/android.md:48-70]()

### Firmware Definition Structure

```mermaid
graph TB
    subgraph "Firmware Classes"
        FW_BASE["FirmwareDefinition<br/>Base Class"]
        BCM4364["BCM4364B3<br/>MacBook Pro"]
        BCM_OTHER["Other BCM Variants<br/>Device-Specific"]
    end
    
    subgraph "Memory Sections"
        ROM_SEC["ROM Section<br/>0x00000000-0x0009FFFF"]
        PATCH_SEC["Patch Section<br/>0x00100000-0x0011FFFF"]
        RAM_SEC["RAM Section<br/>0x00200000-0x0025FFFF"]
    end
    
    subgraph "Patchram Config"
        TARGET_TBL["PATCHRAM_TARGET_TABLE_ADDRESS<br/>0x310000"]
        BITMAP_ADDR["PATCHRAM_ENABLED_BITMAP_ADDRESS<br/>0x310204"]
        VALUE_TBL["PATCHRAM_VALUE_TABLE_ADDRESS<br/>0x100000"]
        SLOT_COUNT["PATCHRAM_NUMBER_OF_SLOTS<br/>128"]
    end
    
    FW_BASE --> BCM4364
    FW_BASE --> BCM_OTHER
    
    BCM4364 --> ROM_SEC
    BCM4364 --> PATCH_SEC
    BCM4364 --> RAM_SEC
    
    BCM4364 --> TARGET_TBL
    BCM4364 --> BITMAP_ADDR
    BCM4364 --> VALUE_TBL
    BCM4364 --> SLOT_COUNT
```

Sources: [internalblue/fw/fw_0x3040.py:28-49](), [internalblue/fw/fw_0x3032.py:28-49]()

## Firmware Bypass Techniques

### Samsung Device RAM Access Fix

Recent Samsung devices block RAM read/write commands through HCD patches. InternalBlue provides bypass techniques:

```mermaid
graph LR
    subgraph "Blocked Commands"
        READ_RAM_BLOCK["Read_RAM<br/>Blocked by HCD"]
        WRITE_RAM_BLOCK["Write_RAM<br/>Blocked by HCD"]
        LAUNCH_RAM_BLOCK["Launch_RAM<br/>Blocked by HCD"]
    end
    
    subgraph "Bypass Method"
        OLD_HCD["Older HCD Files<br/>Pre-blocking"]
        CUSTOM_HCD["Custom HCD<br/>Unpatched"]
        REMOUNT["Remount /vendor<br/>RW Mode"]
    end
    
    subgraph "Specific Fixes"
        S10_FIX["S10e 2019-06-04<br/>vendor_firmware.zip"]
        S8_FIX["S8 2020-06<br/>RNG patched, RW unpatched"]
        NOTE20_FIX["Note 20 5G<br/>bcm4375B1_semco.hcd"]
    end
    
    READ_RAM_BLOCK --> OLD_HCD
    WRITE_RAM_BLOCK --> CUSTOM_HCD
    LAUNCH_RAM_BLOCK --> REMOUNT
    
    OLD_HCD --> S10_FIX
    CUSTOM_HCD --> S8_FIX
    REMOUNT --> NOTE20_FIX
```

For Samsung Galaxy Note 20 5G and compatible devices, the bypass requires:
1. Using the custom HCD file: `samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd`
2. Setting `VSC_Write_RAM = 0xFC6F` in `hci.py`
3. Re-enabling blocked commands: `writeasm 0x17A210 b.w 0x5E980`

Sources: [doc/android.md:48-84](), [android/samsung_s10e_note20-5g_2021-01-21_bcm4375B1_semco.hcd]()

## Development Workflow

### Build Process for Custom Bluetooth Stack

The Android Bluetooth stack build process involves:

1. **AOSP Setup**: Download and configure Android Open Source Project
2. **Patch Application**: Apply Broadcom H4 diagnostics patches
3. **Build Configuration**: Set appropriate compiler flags
4. **Library Installation**: Deploy to Android device via ADB

```mermaid
graph TB
    subgraph "Build Environment"
        AOSP_REPO["AOSP Repository<br/>android-6.0.1_r81"]
        BUILD_TOOLS["Build Tools<br/>Java 7, GCC multilib"]
        REPO_TOOL["Repo Tool<br/>Source Management"]
    end
    
    subgraph "Build Process"
        LUNCH_CMD["lunch aosp_hammerhead-userdebug"]
        PATCH_APPLY["git apply android_receive_diagnostics.diff"]
        BUILD_CMD["bdroid_CFLAGS='-DBT_NET_DEBUG=TRUE' mma -j4"]
    end
    
    subgraph "Installation"
        ADB_PUSH["adb push bluetooth.default.so"]
        REMOUNT["adb shell su -c 'mount -o remount,rw /system'"]
        INSTALL["Copy to /system/lib/hw/"]
        PERMS["chmod 644, chown root:root"]
    end
    
    AOSP_REPO --> LUNCH_CMD
    BUILD_TOOLS --> PATCH_APPLY
    REPO_TOOL --> BUILD_CMD
    
    LUNCH_CMD --> ADB_PUSH
    PATCH_APPLY --> REMOUNT
    BUILD_CMD --> INSTALL
    INSTALL --> PERMS
```

Sources: [doc/android.md:131-196](), [doc/android.md:106-130]()

---

# Page: Linux and BlueZ

# Linux and BlueZ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/keychange.md](doc/keychange.md)
- [doc/linux_bluez.md](doc/linux_bluez.md)
- [doc/publications.md](doc/publications.md)
- [doc/setup.md](doc/setup.md)
- [examples/keychange/android_keychange.js](examples/keychange/android_keychange.js)
- [examples/keychange/ios_keychange.js](examples/keychange/ios_keychange.js)
- [linux/bias_linux-4.14.111.diff](linux/bias_linux-4.14.111.diff)

</details>



This document covers the setup and usage of InternalBlue on Linux systems with BlueZ, focusing on HCI device configuration, evaluation board setup, and integration with the Linux Bluetooth stack. For Android-specific setup, see [Android Development](#8.3). For general installation instructions, see [Installation](#2.1).

## Overview

InternalBlue on Linux leverages the BlueZ Bluetooth stack to communicate with Broadcom/Cypress evaluation boards and embedded devices. The framework provides direct HCI socket access for low-level Bluetooth operations, firmware patching, and security research on supported hardware platforms including Raspberry Pi devices and development boards.

## Linux BlueZ Architecture

The following diagram illustrates how InternalBlue integrates with the Linux BlueZ stack:

```mermaid
graph TB
    subgraph "InternalBlue Framework"
        CLI["CLI Interface<br/>cli.py"]
        HCICORE["Linux HCI Core<br/>hcicore.py"]
        CORE["InternalBlue Core<br/>core.py"]
    end
    
    subgraph "Linux BlueZ Stack"
        BLUEZ["BlueZ Daemon<br/>bluetoothd"]
        HCI_SOCK["HCI Sockets<br/>/dev/hci*"]
        MGMT["Management Interface<br/>mgmt-api"]
        VENDOR_DIAG["Vendor Diagnostics<br/>/sys/kernel/debug/bluetooth/hci*/vendor_diag"]
    end
    
    subgraph "Hardware Layer"
        BTATTACH["btattach<br/>H4 Protocol"]
        UART["UART Interface<br/>/dev/ttyUSB*"]
        EVAL_BOARDS["Evaluation Boards<br/>CYW20735, CYW20819"]
        RPI["Raspberry Pi<br/>BCM4345C0"]
    end
    
    subgraph "Monitoring Tools"
        BTMON["btmon<br/>BlueZ Monitor"]
        WIRESHARK["Wireshark<br/>bluetooth-monitor"]
    end
    
    CLI --> HCICORE
    HCICORE --> CORE
    HCICORE --> HCI_SOCK
    
    HCI_SOCK --> BLUEZ
    BLUEZ --> MGMT
    VENDOR_DIAG --> BTMON
    VENDOR_DIAG --> WIRESHARK
    
    BTATTACH --> UART
    UART --> EVAL_BOARDS
    HCI_SOCK --> RPI
    
    BLUEZ --> BTATTACH
```

Sources: [doc/linux_bluez.md:1-118]()

## Evaluation Board Setup

### CYW20819 Setup

The CYW20819 evaluation board requires specific baud rate configuration and Broadcom driver setup:

| Parameter | Value | Command |
|-----------|-------|---------|
| Initial Baud Rate | 115200 | `btattach -P bcm --speed 115200 -B /dev/ttyUSB0` |
| Driver | Broadcom | `-P bcm` flag |
| Diagnostics | Enabled | `echo 1 > /sys/kernel/debug/bluetooth/hci0/vendor_diag` |

### CYW20735 Setup

The CYW20735 requires a higher baud rate configuration:

| Parameter | Value | Command |
|-----------|-------|---------|
| Baud Rate | 3 Mbit/s | `btattach -B /dev/ttyUSB0 -S 3000000` |
| Alternative Setup | stty + btattach | `stty -F /dev/ttyUSB0 3000000` then `btattach -B /dev/ttyUSB0` |

### HCI Device Verification

After successful setup, verify the device configuration:

```bash
# Check HCI device list
hciconfig

# Verify device is recognized (MAC address should not be all zeros)
hcitool dev
```

Sources: [doc/linux_bluez.md:8-41]()

## BlueZ Integration

### Device Management

```mermaid
graph LR
    subgraph "HCI Device Operations"
        HCI_UP["hciconfig hci1 up"]
        HCI_LIST["hcitool dev"]
        HCI_SCAN["hcitool scan/lescan"]
    end
    
    subgraph "BlueZ Control"
        BLUETOOTHCTL["bluetoothctl"]
        POWER_ON["power on"]
        AGENT_ON["agent on"]
        SCAN_ON["scan on"]
    end
    
    subgraph "Connection Management"
        PAIR["pair aa:bb:cc:dd:ee:ff"]
        CONNECT["connect aa:bb:cc:dd:ee:ff"]
        ADVERTISE["advertise on"]
        PAIRABLE["pairable on"]
    end
    
    HCI_UP --> BLUETOOTHCTL
    BLUETOOTHCTL --> POWER_ON
    POWER_ON --> AGENT_ON
    AGENT_ON --> SCAN_ON
    SCAN_ON --> PAIR
    PAIR --> CONNECT
```

### Basic Operations

For multiple HCI devices, the evaluation board typically appears as `hci1`:

```bash
# Bring up the HCI interface
hciconfig hci1 up

# Start BlueZ control interface
bluetoothctl
> power on
> agent on
> default-agent
> scan on
```

Sources: [doc/linux_bluez.md:32-71]()

## Diagnostic Capabilities

### Vendor Diagnostics

BlueZ provides built-in diagnostic capabilities for Broadcom chips through the vendor diagnostics interface:

```mermaid
graph TB
    subgraph "Diagnostic Flow"
        VENDOR_DIAG["Vendor Diagnostics<br/>/sys/kernel/debug/bluetooth/hci*/vendor_diag"]
        BTMON["btmon<br/>BlueZ Monitor"]
        WIRESHARK["Wireshark<br/>bluetooth-monitor"]
        LMP_LCP["LMP/LCP Traffic<br/>Decoded Output"]
    end
    
    subgraph "Kernel Support"
        INTEL_BCM["Intel/Broadcom Support<br/>Built-in"]
        CYPRESS_MISSING["Cypress Support<br/>Missing by Default"]
        KERNEL_PATCH["Kernel Patch<br/>BIAS PoC Approach"]
    end
    
    VENDOR_DIAG --> BTMON
    VENDOR_DIAG --> WIRESHARK
    BTMON --> LMP_LCP
    WIRESHARK --> LMP_LCP
    
    INTEL_BCM --> VENDOR_DIAG
    CYPRESS_MISSING --> KERNEL_PATCH
    KERNEL_PATCH --> VENDOR_DIAG
```

### Enabling Diagnostics

```bash
# Enable vendor diagnostics (requires root)
echo 1 > /sys/kernel/debug/bluetooth/hci0/vendor_diag

# Monitor diagnostic traffic
btmon

# Alternative: Wireshark monitoring
# Open 'bluetooth-monitor' device in Wireshark
```

### Kernel Modifications

For unsupported devices (e.g., Cypress evaluation boards), kernel patches may be required. The BIAS proof-of-concept provides an example approach.

Sources: [doc/linux_bluez.md:73-99](), [linux/bias_linux-4.14.111.diff:1-169]()

## Troubleshooting

### Firmware Downgrade for Raspberry Pi

Some Raspberry Pi devices with Spectra bug fixes may have limited Patchram access. The following table shows the symptoms and solution:

| Issue | Symptom | Solution |
|-------|---------|----------|
| Patchram Access | `info patchram` timeout | Firmware downgrade |
| HCI Error | Status: Invalid HCI Command Parameters (0x12) | Use older firmware |
| RAM Reading | Partial functionality | Downgrade BCM4345C0.hcd |

### Firmware Downgrade Process

```bash
cd /usr/lib/firmware/brcm/
cp BCM4345C0.hcd BCM4345C0_orig.hcd
wget https://github.com/RPi-Distro/bluez-firmware/blob/96eefffcccc725425fd83be5e0704a5c32b79e54/broadcom/BCM4345C0.hcd?raw=true
mv 'BCM4345C0.hcd?raw=true' BCM4345C0.hcd
```

### Common Setup Issues

| Problem | Cause | Solution |
|---------|--------|----------|
| All-zero MAC address | Incorrect baud rate | Retry btattach with correct parameters |
| Device not recognized | USB connection issues | Unplug/replug evaluation board |
| Permission denied | Insufficient privileges | Run commands with sudo/root |

Sources: [doc/linux_bluez.md:102-118]()

## Integration with InternalBlue

### Command Line Usage

InternalBlue automatically detects Linux HCI devices when launched:

```bash
# Start InternalBlue CLI
python -m internalblue.cli

# Or use installed shortcut
internalblue
```

### Privileged Operations

Most InternalBlue features on Linux require root privileges for HCI socket access:

| Operation Type | Privilege Required | Examples |
|----------------|-------------------|----------|
| Version requests | Unprivileged | Basic device info |
| Connection establishment | Privileged | Pairing, LMP injection |
| Memory operations | Privileged | Firmware patching |
| Diagnostic access | Privileged | Vendor diagnostics |

Sources: [doc/setup.md:20-24](), [doc/setup.md:154-179]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [doc/examples.md](doc/examples.md)
- [doc/features.md](doc/features.md)
- [doc/firmware.md](doc/firmware.md)
- [doc/rng.md](doc/rng.md)
- [internalblue/fw/fw_0x21a9.py](internalblue/fw/fw_0x21a9.py)
- [internalblue/fw/fw_0x6308.py](internalblue/fw/fw_0x6308.py)

</details>



This document provides guidance for developers who want to contribute to or extend the InternalBlue framework. It covers the development environment setup, codebase structure, contribution workflow, and key architectural patterns needed to effectively work with the project.

For installation instructions and basic setup, see [Installation](#2.1). For platform-specific development guides, see [Platform-Specific Guides](#8). For information about adding support for new hardware or features, see [Adding New Features](#9.2).

## Development Workflow Overview

The InternalBlue project follows a research-oriented development model where security researchers and firmware analysts contribute proof-of-concepts, hardware support, and new exploitation techniques.

### Development Process Flow

```mermaid
graph TD
    A["Fork Repository"] --> B["Setup Dev Environment"]
    B --> C["Choose Contribution Type"]
    C --> D["New Hardware Support"]
    C --> E["Security Research PoC"]
    C --> F["Core Framework Enhancement"]
    
    D --> G["Create Firmware Definition"]
    E --> H["Implement Example Script"]
    F --> I["Modify Core Classes"]
    
    G --> J["Test on Target Hardware"]
    H --> K["Validate Attack/Analysis"]
    I --> L["Run Test Suite"]
    
    J --> M["Document Findings"]
    K --> M
    L --> M
    
    M --> N["Submit Pull Request"]
    N --> O["Code Review"]
    O --> P["Merge"]
```

Sources: [.gitignore:1-29](), [doc/examples.md:1-119](), [doc/firmware.md:1-116]()

## Codebase Architecture for Developers

Understanding the InternalBlue codebase structure is essential for effective contributions. The framework is organized around platform cores, firmware definitions, and research examples.

### Core Framework Structure

```mermaid
graph TB
    subgraph "Core Framework"
        CORE["internalblue/core.py<br/>InternalBlue base class"]
        HCI["internalblue/hci.py<br/>HCI packet handling"]
        CLI["internalblue/cli.py<br/>Command line interface"]
    end
    
    subgraph "Platform Implementations"
        ADB["internalblue/adbcore.py<br/>AdbInternalBlue class"]
        MACOS["internalblue/macoscore.py<br/>macOSInternalBlue class"]
        IOS["internalblue/ioscore.py<br/>iOSInternalBlue class"]
        LINUX["internalblue/hcicore.py<br/>HCIInternalBlue class"]
    end
    
    subgraph "Firmware Management"
        FW_BASE["internalblue/fw/fw.py<br/>FirmwareDefinition class"]
        FW_SPECIFIC["internalblue/fw/fw_*.py<br/>Chip-specific definitions"]
    end
    
    subgraph "Research Examples"
        EXAMPLES["examples/platform/<br/>PoC implementations"]
        MAGICPAIR["examples/magicpairing/<br/>Apple protocol exploits"]
    end
    
    subgraph "Development Tools"
        TESTS["tests/<br/>Test framework"]
        UTILS["internalblue/utils/<br/>Utility functions"]
        HOOKS["internalblue/socket_hooks.py<br/>Traffic interception"]
    end
    
    CORE --> ADB
    CORE --> MACOS
    CORE --> IOS
    CORE --> LINUX
    
    FW_BASE --> FW_SPECIFIC
    ADB --> FW_SPECIFIC
    MACOS --> FW_SPECIFIC
    
    EXAMPLES --> ADB
    EXAMPLES --> LINUX
    MAGICPAIR --> MACOS
    MAGICPAIR --> IOS
```

Sources: [doc/features.md:1-35](), [doc/examples.md:4-25](), [internalblue/fw/fw_0x6308.py:24](), [internalblue/fw/fw_0x21a9.py:24]()

## Key Development Areas

### Firmware Definition Development

The most common contribution type involves adding support for new Bluetooth chips by creating firmware definition files. Each supported chip requires a Python class inheriting from `FirmwareDefinition`.

#### Firmware Definition Structure

```mermaid
graph LR
    subgraph "Firmware Definition Components"
        CLASS["FirmwareDefinition<br/>Base class"]
        SECTIONS["MemorySection[]<br/>Memory layout"]
        PATCHRAM["Patchram Config<br/>Runtime patching"]
        SYMBOLS["Symbol Table<br/>Function addresses"]
    end
    
    subgraph "Implementation Examples"
        BCM4387["BCM4387C2<br/>fw_0x6308.py"]
        BCM20703["BCM20703A1<br/>fw_0x21a9.py"]
    end
    
    CLASS --> SECTIONS
    CLASS --> PATCHRAM
    CLASS --> SYMBOLS
    
    BCM4387 --> CLASS
    BCM20703 --> CLASS
```

Key components for firmware definitions:

| Component | Purpose | Example |
|-----------|---------|---------|
| `FW_NAME` | Chip identifier | `"BCM4387C2"` |
| `SECTIONS` | Memory layout | ROM/RAM boundaries |
| `PATCHRAM_*` | Runtime patching | Address tables, slot counts |
| Symbol definitions | Function addresses | Optional for advanced features |

Sources: [internalblue/fw/fw_0x6308.py:27-56](), [internalblue/fw/fw_0x21a9.py:28-44]()

### Research Example Development

Security research contributions typically involve proof-of-concept implementations that demonstrate vulnerabilities or analysis techniques.

#### Research Example Categories

```mermaid
graph TD
    subgraph "Vulnerability Research"
        KNOB["KNOB Attack<br/>CVE-2019-9506"]
        CVE2018["Invalid Curve<br/>CVE-2018-5383"]
        CVE2018_2["LMP Handler<br/>CVE-2018-19860"]
        MAGICPAIR["MagicPairing<br/>Apple Protocol Bugs"]
    end
    
    subgraph "Hardware Analysis"
        RNG["RNG Analysis<br/>CVE-2020-6616"]
        BLE_STATS["BLE Reception<br/>Statistics & Monitoring"]
        MAC_FILTER["MAC Address<br/>Filtering"]
    end
    
    subgraph "Platform Support"
        NEXUS5["examples/nexus5/"]
        RPI3["examples/rpi3/"]
        IPHONE["examples/iphone*/"]
        EVAL["examples/eval_*/"]
    end
    
    KNOB --> NEXUS5
    KNOB --> RPI3
    CVE2018 --> NEXUS5
    RNG --> NEXUS5
    RNG --> RPI3
    RNG --> IPHONE
    RNG --> EVAL
    BLE_STATS --> NEXUS5
    MAGICPAIR --> IPHONE
```

Sources: [doc/examples.md:57-91](), [doc/examples.md:28-51](), [doc/examples.md:4-25](), [doc/rng.md:10-21]()

## Development Environment Setup

### Required Development Tools

The InternalBlue development environment requires platform-specific tools depending on your contribution focus:

| Platform | Required Tools | Purpose |
|----------|---------------|---------|
| macOS | Xcode, IOBluetooth framework | Objective-C compilation |
| Android | ADB, root access | Device communication |
| iOS | Jailbreak, usbmuxd | Device access |
| Linux | BlueZ, sudo access | HCI socket access |

### Git Configuration

The project uses specific ignore patterns for development artifacts:

```
# Python artifacts
*.pyc
*.egg-info

# Platform-specific
xcuserdata/
*.xcworkspace
macos/IOBluetoothExtended.framework/

# InternalBlue artifacts
_internalblue.hist
_internalblue.log
btsnoop.log
```

Sources: [.gitignore:1-29]()

## Testing and Validation Framework

### Hardware Testing Requirements

InternalBlue development requires testing on actual Bluetooth hardware. The framework supports extensive hardware coverage:

#### Supported Hardware Matrix

```mermaid
graph LR
    subgraph "Consumer Devices"
        NEXUS["Nexus 5/6P<br/>BCM4335C0/BCM4358A3"]
        SAMSUNG["Galaxy S8/S10<br/>BCM4347B0/BCM4375B1"]
        IPHONE["iPhone 6-12<br/>Various BCM chips"]
        MACBOOK["MacBook Pro<br/>BCM20703A*/BCM4364*"]
    end
    
    subgraph "Development Boards"
        RPI["Raspberry Pi 3/4<br/>BCM43430A1/BCM4345C0"]
        CYW20735["CYW20735B1<br/>Evaluation Kit"]
        CYW20819["CYW20819A1<br/>Evaluation Kit"]
    end
    
    subgraph "Testing Categories"
        BASIC["Basic HCI<br/>All platforms"]
        MEMORY["Memory Access<br/>Broadcom only"]
        ADVANCED["Advanced Features<br/>Selected chips"]
    end
    
    NEXUS --> MEMORY
    SAMSUNG --> MEMORY
    RPI --> MEMORY
    CYW20735 --> ADVANCED
    CYW20819 --> ADVANCED
    
    IPHONE --> BASIC
    MACBOOK --> BASIC
```

Sources: [doc/firmware.md:11-73](), [doc/features.md:7-34](), [doc/rng.md:10-38]()

### Known Issues and Limitations

Development must account for firmware-specific limitations:

| Firmware | Issue | Workaround |
|----------|-------|------------|
| BCM4335C0 | Diagnostic lag | Sequential command handling |
| BCM4358A3 | `Launch_RAM` timing | Avoid concurrent HCI commands |
| CYW20735B1 | Threading issues | Use specific hook addresses |
| Recent firmwares | `Write_RAM` disabled | Security countermeasure |

Sources: [doc/firmware.md:92-105]()

## Contribution Guidelines

### Code Organization Patterns

When contributing to InternalBlue, follow these architectural patterns:

1. **Platform cores** inherit from base `InternalBlue` class
2. **Firmware definitions** extend `FirmwareDefinition` with chip-specific memory layouts
3. **Research examples** use platform-specific directories with standardized naming
4. **Utility functions** go in `internalblue/utils/` for shared functionality

### Documentation Requirements

All contributions should include:

- Firmware version compatibility information
- Hardware testing results
- Known limitations and workarounds
- Example usage scripts

Sources: [doc/firmware.md:1-116](), [doc/examples.md:1-119]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)

</details>



This page covers setting up a development environment for contributing to the InternalBlue framework, including code organization, development dependencies, and platform-specific compilation requirements. For information about setting up InternalBlue as an end user, see [Installation](#2.1). For platform-specific usage guides, see [Platform-Specific Guides](#8).

## Development vs. User Setup

While end users can install InternalBlue through package managers or from pre-built distributions, developers need a more comprehensive setup that includes:

- Source code access with full repository history
- Development dependencies for building platform-specific components
- Testing frameworks and validation tools
- Platform-specific SDKs and compilation toolchains

The development environment supports multiple target platforms simultaneously, allowing contributors to test changes across different operating systems and Bluetooth implementations.

## Codebase Structure and Organization

### High-Level Code Organization

```mermaid
graph TB
    subgraph "Core Framework Files"
        core_py["internalblue.py<br/>Main Framework Entry"]
        cli_py["cli.py<br/>Command Line Interface"]
        hci_py["hci.py<br/>HCI Packet Handling"]
    end
    
    subgraph "Platform Cores"
        adbcore["adbcore.py<br/>Android ADB Transport"]
        macoscore["macoscore.py<br/>macOS IOBluetooth"]
        ioscore["ioscore.py<br/>iOS PCIe Transport"]
        hcicore["hcicore.py<br/>Linux BlueZ HCI"]
    end
    
    subgraph "Firmware Management"
        fw_py["fw/fw.py<br/>Firmware Loader"]
        fw_defs["fw/fw_*.py<br/>Chip Definitions"]
    end
    
    subgraph "Research Examples"
        examples["examples/<br/>PoCs and Exploits"]
        projects["projects/<br/>Research Projects"]
    end
    
    subgraph "Platform-Specific Code"
        macos_dir["macos/<br/>Xcode Projects"]
        ios_dir["ios/<br/>iOS Daemon"]
        android_frida["android-bluetooth-stack/<br/>Frida Scripts"]
    end
    
    subgraph "Development Infrastructure"
        tests["tests/<br/>Test Framework"]
        utils["utils/<br/>Utility Functions"]
        socket_hooks["socket_hooks/<br/>Traffic Interception"]
    end
    
    core_py --> cli_py
    core_py --> hci_py
    core_py --> adbcore
    core_py --> macoscore
    core_py --> ioscore
    core_py --> hcicore
    
    fw_py --> fw_defs
    core_py --> fw_py
    
    examples --> core_py
    projects --> core_py
    
    macos_dir --> macoscore
    ios_dir --> ioscore
    android_frida --> adbcore
```

Sources: Referenced from architecture diagrams and typical InternalBlue repository structure

### Development File Types and Dependencies

```mermaid
graph LR
    subgraph "Python Components"
        py_core["Core Python Modules<br/>*.py files"]
        py_tests["Test Scripts<br/>tests/*.py"]
        py_examples["Example Scripts<br/>examples/*.py"]
    end
    
    subgraph "Native Components"
        xcode_proj["Xcode Projects<br/>*.xcodeproj"]
        ios_daemon["iOS Daemon<br/>C/Objective-C"]
        frida_js["Frida Scripts<br/>*.js files"]
    end
    
    subgraph "Configuration Files"
        gitignore[".gitignore<br/>Development Exclusions"]
        setup_py["setup.py<br/>Package Configuration"]
        requirements["requirements.txt<br/>Python Dependencies"]
    end
    
    subgraph "Documentation"
        readme["README.md<br/>Quick Start Guide"]
        docs["docs/<br/>Detailed Documentation"]
    end
    
    py_core --> py_tests
    py_core --> py_examples
    xcode_proj --> ios_daemon
    ios_daemon --> py_core
    frida_js --> py_core
    
    gitignore --> py_core
    setup_py --> py_core
    requirements --> py_core
```

Sources: [.gitignore:1-29]()

## Development Dependencies and Tools

### Python Environment Setup

The development environment requires Python 3.x with several development-specific dependencies beyond the runtime requirements:

| Component | Purpose | Development Requirement |
|-----------|---------|-------------------------|
| Virtual Environment | Isolated development space | `venv` or `venv3` directories |
| Python Bytecode | Compiled modules | Excluded via `*.pyc` in gitignore |
| Development Tools | Code editing and debugging | vim, PyCharm, other IDEs |
| Version Control | Source management | Git with history tracking |

### Editor and IDE Configuration

The codebase supports multiple development environments as evidenced by gitignore exclusions:

- **Vim**: Swap files (`*.swp`) and backup files (`*~`) are excluded
- **PyCharm**: IDE configuration (`*.idea`) and package info (`*.egg-info`) are excluded
- **Xcode**: User data (`xcuserdata`, `*.xcworkspace`) excluded for macOS development
- **ctags**: Code indexing support with `tags` file exclusion

### Platform-Specific Build Requirements

```mermaid
graph TD
    subgraph "macOS Development"
        xcode["Xcode<br/>IDE and Toolchain"]
        iob_framework["IOBluetoothExtended.framework<br/>Private API Access"]
        macos_sdk["macOS SDK<br/>System Framework Headers"]
    end
    
    subgraph "iOS Development"
        ios_toolchain["iOS Toolchain<br/>Cross-compilation"]
        pciet_driver["PCIe Transport Driver<br/>Kernel Extension"]
        codesign["Code Signing<br/>Developer Certificate"]
    end
    
    subgraph "Android Development"
        adb_tools["ADB Tools<br/>Android Debug Bridge"]
        frida_server["Frida Server<br/>Dynamic Instrumentation"]
        root_access["Root Access<br/>System Modifications"]
    end
    
    subgraph "Linux Development"
        bluez_dev["BlueZ Development Headers<br/>libbluetooth-dev"]
        hci_tools["HCI Tools<br/>hciconfig, hcitool"]
        kernel_headers["Kernel Headers<br/>For HCI access"]
    end
    
    xcode --> iob_framework
    xcode --> macos_sdk
    ios_toolchain --> pciet_driver
    ios_toolchain --> codesign
    adb_tools --> frida_server
    frida_server --> root_access
    bluez_dev --> hci_tools
    hci_tools --> kernel_headers
```

Sources: [.gitignore:17-20]() for Xcode exclusions, architecture diagrams for platform components

## Version Control and Development Workflow

### Git Configuration

The repository maintains development cleanliness through comprehensive gitignore rules:

- **Runtime Files**: InternalBlue-specific logs (`_internalblue.hist`, `_internalblue.log`, `btsnoop.log`)
- **Build Artifacts**: Compiled Python bytecode, framework builds
- **Development Tools**: Editor configurations, virtual environments, IDE metadata

### Development Branch Strategy

Development typically follows these patterns:

1. **Feature Development**: Create feature branches for new platform support or research tools
2. **Platform Testing**: Validate changes across multiple target platforms
3. **Example Integration**: Ensure new capabilities work with existing research examples
4. **Documentation Updates**: Update relevant wiki sections and inline documentation

## Testing and Validation Environment

### Test Framework Structure

The development environment includes comprehensive testing capabilities:

| Test Category | Purpose | Location |
|---------------|---------|----------|
| Unit Tests | Core functionality validation | `tests/` directory |
| Platform Tests | Platform-specific transport validation | Platform-specific subdirectories |
| Integration Tests | End-to-end workflow validation | Example-based testing |
| Hardware Tests | Real device validation | Target device testing |

### Validation Workflow

```mermaid
graph LR
    subgraph "Code Changes"
        dev_code["Developer Code<br/>New Features/Fixes"]
        commit_prep["Commit Preparation<br/>Code Review"]
    end
    
    subgraph "Automated Testing"
        unit_tests["Unit Tests<br/>Core Function Validation"]
        platform_tests["Platform Tests<br/>Transport Layer Validation"]
        integration_tests["Integration Tests<br/>End-to-End Workflows"]
    end
    
    subgraph "Manual Validation"
        hardware_test["Hardware Testing<br/>Real Device Validation"]
        example_test["Example Validation<br/>Research Tool Testing"]
        docs_update["Documentation Update<br/>Wiki and Comments"]
    end
    
    dev_code --> commit_prep
    commit_prep --> unit_tests
    unit_tests --> platform_tests
    platform_tests --> integration_tests
    integration_tests --> hardware_test
    hardware_test --> example_test
    example_test --> docs_update
```

Sources: Architecture diagrams showing testing infrastructure, [.gitignore:12-15]() for runtime file exclusions

## Contributing Guidelines

### Code Quality Standards

Development contributions should maintain consistency with the existing codebase:

- **Python Style**: Follow established patterns in core modules
- **Error Handling**: Implement robust error handling for platform-specific operations
- **Documentation**: Include inline documentation and update relevant wiki pages
- **Testing**: Provide test coverage for new functionality

### Platform-Specific Considerations

When adding new platform support or extending existing platforms:

1. **Transport Layer**: Implement appropriate transport interface following existing patterns
2. **Firmware Support**: Add chip-specific definitions in `fw/` directory
3. **Platform Core**: Create or extend platform-specific core implementation
4. **Example Integration**: Ensure research examples work with new platform support

Sources: [.gitignore:1-29]() for development environment configuration, architecture diagrams for codebase organization

---

# Page: Adding New Features

# Adding New Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/examples.md](doc/examples.md)
- [doc/features.md](doc/features.md)
- [doc/firmware.md](doc/firmware.md)
- [doc/rng.md](doc/rng.md)
- [internalblue/fw/fw.py](internalblue/fw/fw.py)
- [internalblue/fw/fw_0x1111.py](internalblue/fw/fw_0x1111.py)
- [internalblue/fw/fw_0x2056.py](internalblue/fw/fw_0x2056.py)
- [internalblue/fw/fw_0x21a9.py](internalblue/fw/fw_0x21a9.py)
- [internalblue/fw/fw_0x2209.py](internalblue/fw/fw_0x2209.py)
- [internalblue/fw/fw_0x220c.py](internalblue/fw/fw_0x220c.py)
- [internalblue/fw/fw_0x4208.py](internalblue/fw/fw_0x4208.py)
- [internalblue/fw/fw_0x420e.py](internalblue/fw/fw_0x420e.py)
- [internalblue/fw/fw_0x6119.py](internalblue/fw/fw_0x6119.py)
- [internalblue/fw/fw_0x6308.py](internalblue/fw/fw_0x6308.py)

</details>



This document provides guidance for developers who want to extend InternalBlue with new capabilities. This covers adding support for new Bluetooth firmware, implementing platform-specific transport layers, and extending the core framework functionality. For information about setting up a development environment, see [Development Environment](#9.1).

## Extension Points Overview

InternalBlue provides several well-defined extension points that allow developers to add new functionality without modifying core framework code:

```mermaid
graph TB
    subgraph "Core Framework"
        CORE["InternalBlue Core<br/>core.py"]
        HCI["HCI Communication<br/>hci.py"]
        UTILS["Utilities<br/>utils/"]
    end
    
    subgraph "Extension Points"
        FW_DEF["Firmware Definitions<br/>fw/fw_*.py"]
        PLATFORM["Platform Cores<br/>*core.py"]
        HOOKS["Socket Hooks<br/>socket_hooks.py"]
        TESTING["Test Framework<br/>tests/"]
    end
    
    subgraph "Target Integration"
        CHIPS["New Bluetooth Chips"]
        PLATFORMS["New OS Platforms"]
        FEATURES["New Research Tools"]
        EXPLOITS["New Exploits/PoCs"]
    end
    
    CORE --> FW_DEF
    CORE --> PLATFORM
    CORE --> HOOKS
    CORE --> TESTING
    
    FW_DEF --> CHIPS
    PLATFORM --> PLATFORMS
    HOOKS --> FEATURES
    TESTING --> EXPLOITS
```

Sources: [internalblue/fw/fw.py:1-169](), [internalblue/core.py](), [doc/features.md:1-35]()

## Adding Firmware Support for New Chips

### Firmware Definition System Architecture

The firmware definition system in InternalBlue uses a modular approach where each supported Bluetooth chip has its own firmware definition file:

```mermaid
graph LR
    subgraph "Firmware Loading Process"
        LMP_VER["LMP Subversion<br/>e.g., 0x420e"]
        FW_LOADER["Firmware Loader<br/>fw.py:Firmware.__init__"]
        IMPORT["Dynamic Import<br/>fw_0x420e.py"]
        FW_CLASS["FirmwareDefinition<br/>CYW20739B1"]
    end
    
    subgraph "Firmware Definition Structure"
        MEMORY["MemorySection[]<br/>SECTIONS"]
        PATCHRAM["Patchram Config<br/>PATCHRAM_*"]
        ASM_CODE["Assembly Snippets<br/>*_ASM_CODE"]
        ADDRESSES["Key Addresses<br/>DEVICE_NAME, BD_ADDR"]
    end
    
    LMP_VER --> FW_LOADER
    FW_LOADER --> IMPORT
    IMPORT --> FW_CLASS
    FW_CLASS --> MEMORY
    FW_CLASS --> PATCHRAM
    FW_CLASS --> ASM_CODE
    FW_CLASS --> ADDRESSES
```

Sources: [internalblue/fw/fw.py:108-151](), [internalblue/fw/fw_0x420e.py:28-158]()

### Creating a New Firmware Definition

To add support for a new Bluetooth chip, create a new firmware definition file following this pattern:

1. **Determine the LMP Subversion**: Use the `info` command in InternalBlue to identify the chip's LMP subversion number.

2. **Create the firmware file**: Name it `fw_0x[subversion].py` in the `internalblue/fw/` directory.

3. **Define the FirmwareDefinition class**:

The class must inherit from `FirmwareDefinition` and define the required attributes:

| Attribute | Description | Example |
|-----------|-------------|---------|
| `FW_NAME` | Human-readable firmware name | `"CYW20739B1"` |
| `SECTIONS` | Memory layout as `MemorySection` objects | ROM, RAM, hardware registers |
| `PATCHRAM_*` | Patchram configuration addresses | Target table, enabled bitmap, value table |
| `DEVICE_NAME` | Address of device name in memory | `0x280CD0` |
| `BD_ADDR` | Address of Bluetooth device address | `0x280CA4` |

Sources: [internalblue/fw/fw.py:52-103](), [internalblue/fw/fw_0x420e.py:44-84]()

### Memory Section Configuration

Define memory sections using the `MemorySection` class to specify readable/writable regions:

```mermaid
graph TB
    subgraph "Memory Layout Definition"
        ROM["ROM Sections<br/>is_rom=True, is_ram=False"]
        RAM["RAM Sections<br/>is_rom=False, is_ram=True"]
        HW_REGS["Hardware Registers<br/>is_rom=False, is_ram=False"]
    end
    
    subgraph "Memory Section Properties"
        START["start_addr"]
        END["end_addr"] 
        ROM_FLAG["is_rom"]
        RAM_FLAG["is_ram"]
    end
    
    ROM --> START
    RAM --> START
    HW_REGS --> START
    ROM --> END
    RAM --> END
    HW_REGS --> END
    ROM --> ROM_FLAG
    RAM --> RAM_FLAG
    HW_REGS --> ROM_FLAG
    ROM --> RAM_FLAG
    RAM --> RAM_FLAG
    HW_REGS --> RAM_FLAG
```

Sources: [internalblue/fw/fw.py:37-50](), [internalblue/fw/fw_0x420e.py:61-69](), [internalblue/fw/fw_0x4208.py:44-86]()

### Assembly Code Integration

For chips that support advanced features like tracepoints or LMP injection, define assembly code snippets:

| Code Type | Purpose | Key Attributes |
|-----------|---------|----------------|
| `TRACEPOINT_*` | Runtime debugging and tracing | `TRACEPOINT_BODY_ASM_SNIPPET`, `TRACEPOINT_HOOK_ASM` |
| `SENDLMP_*` | LMP message injection | `SENDLMP_ASM_CODE`, `SENDLMP_CODE_BASE_ADDRESS` |
| `FUZZLMP_*` | LMP fuzzing capabilities | `FUZZLMP_ASM_CODE`, `FUZZLMP_HOOK_ADDRESS` |

Sources: [internalblue/fw/fw_0x420e.py:88-157](), [internalblue/fw/fw_0x4208.py:108-244]()

## Adding Platform Support

### Platform Core Architecture

Platform-specific functionality is implemented through core classes that inherit from the base `InternalBlue` class:

```mermaid
graph TB
    subgraph "Platform Implementation Structure"
        BASE_CORE["InternalBlue Base<br/>core.py"]
        ADB_CORE["AdbCore<br/>adbcore.py"]
        MACOS_CORE["macOSCore<br/>macoscore.py"]
        IOS_CORE["iOSCore<br/>ioscore.py"]
        HCI_CORE["HciCore<br/>hcicore.py"]
    end
    
    subgraph "Platform-Specific Features"
        TRANSPORT["Transport Layer<br/>HCI Communication"]
        DEVICE_MGMT["Device Management<br/>Connection/Discovery"]
        OS_INTEGRATION["OS Integration<br/>Permissions/Services"]
    end
    
    BASE_CORE --> ADB_CORE
    BASE_CORE --> MACOS_CORE
    BASE_CORE --> IOS_CORE
    BASE_CORE --> HCI_CORE
    
    ADB_CORE --> TRANSPORT
    MACOS_CORE --> TRANSPORT
    IOS_CORE --> TRANSPORT
    HCI_CORE --> TRANSPORT
    
    ADB_CORE --> DEVICE_MGMT
    MACOS_CORE --> DEVICE_MGMT
    IOS_CORE --> DEVICE_MGMT
    HCI_CORE --> DEVICE_MGMT
    
    ADB_CORE --> OS_INTEGRATION
    MACOS_CORE --> OS_INTEGRATION
    IOS_CORE --> OS_INTEGRATION
    HCI_CORE --> OS_INTEGRATION
```

Sources: [internalblue/core.py](), [internalblue/adbcore.py](), [internalblue/macoscore.py](), [internalblue/ioscore.py](), [internalblue/hcicore.py]()

### Implementation Requirements

When creating a new platform core, implement these essential methods:

| Method Category | Required Methods | Purpose |
|----------------|------------------|---------|
| **Connection Management** | `connect()`, `disconnect()` | Establish/terminate HCI communication |
| **HCI Communication** | `sendHciCommand()`, `recvHciEvent()` | Send commands and receive responses |
| **Device Discovery** | `device_list()`, `pickDevice()` | Enumerate and select target devices |
| **Firmware Interface** | `readMem()`, `writeMem()`, `patchRom()` | Memory access and patching |

Sources: [internalblue/adbcore.py](), [internalblue/hcicore.py]()

## Extending Core Functionality

### Hook System Integration

The framework provides extension points for intercepting and modifying HCI traffic:

```mermaid
graph LR
    subgraph "Hook Integration Points"
        HCI_RX["HCI Receive<br/>recvHciEvent()"]
        HCI_TX["HCI Transmit<br/>sendHciCommand()"]
        EVENT_FILTER["Event Filtering<br/>registerHciCallback()"]
        SOCKET_HOOKS["Socket Hooks<br/>socket_hooks.py"]
    end
    
    subgraph "Extension Opportunities"
        TRAFFIC_LOG["Traffic Logging"]
        PACKET_MOD["Packet Modification"]
        PROTOCOL_ANALYSIS["Protocol Analysis"]
        ATTACK_IMPL["Attack Implementation"]
    end
    
    HCI_RX --> EVENT_FILTER
    HCI_TX --> EVENT_FILTER
    EVENT_FILTER --> SOCKET_HOOKS
    
    SOCKET_HOOKS --> TRAFFIC_LOG
    SOCKET_HOOKS --> PACKET_MOD
    EVENT_FILTER --> PROTOCOL_ANALYSIS
    EVENT_FILTER --> ATTACK_IMPL
```

Sources: [internalblue/socket_hooks.py](), [internalblue/hci.py]()

### Research Tool Development

For security research and vulnerability testing, extend the framework by:

1. **Creating Example Scripts**: Place new proof-of-concepts in the `examples/` directory organized by target platform
2. **Implementing HCI Callbacks**: Use `registerHciCallback()` to process specific event types
3. **Memory Analysis Tools**: Leverage `readMem()` and `writeMem()` for firmware inspection
4. **Assembly Injection**: Use patchram capabilities for runtime code modification

Sources: [examples/](), [doc/examples.md:1-119]()

## Development Workflow

### Testing and Validation

Before submitting new firmware definitions or platform support:

1. **Verify Memory Layout**: Test memory section definitions with `hexdump` commands
2. **Validate Patchram**: Ensure patch installation and removal works correctly
3. **Test Assembly Code**: Verify assembly snippets compile and execute properly
4. **Check Platform Integration**: Test connection, discovery, and HCI communication

### Firmware Version Handling

For chips with multiple firmware versions, handle special cases in the firmware loader:

```mermaid
graph TD
    LMP_VERSION["LMP Subversion<br/>e.g., 0x420e"]
    IOS_CHECK{"iOS Platform?"}
    LOAD_IPHONE["Load fw_0x420e_iphone.py"]
    LOAD_STANDARD["Load fw_0x420e.py"]
    FALLBACK["Load fw_default.py"]
    
    LMP_VERSION --> IOS_CHECK
    IOS_CHECK -->|Yes| LOAD_IPHONE
    IOS_CHECK -->|No| LOAD_STANDARD
    LOAD_IPHONE -->|Import Error| FALLBACK
    LOAD_STANDARD -->|Import Error| FALLBACK
```

Sources: [internalblue/fw/fw.py:128-143](), [internalblue/fw/fw_0x420e_iphone.py]()