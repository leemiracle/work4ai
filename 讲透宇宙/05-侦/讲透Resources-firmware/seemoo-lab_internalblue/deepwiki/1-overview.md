<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/internalblue · page 1 Overview · fetched 2026-11-16 -->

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

