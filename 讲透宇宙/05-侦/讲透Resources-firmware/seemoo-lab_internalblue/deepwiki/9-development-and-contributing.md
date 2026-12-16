<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/internalblue · page 9 Development and Contributing · fetched 2026-11-16 -->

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

