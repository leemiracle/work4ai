<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · page 4 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk_api.py](mtk_api.py)
- [mtkclient/Library/DA/legacy/extension/legacy.py](mtkclient/Library/DA/legacy/extension/legacy.py)
- [mtkclient/Library/DA/mtk_daloader.py](mtkclient/Library/DA/mtk_daloader.py)
- [mtkclient/Library/DA/storage.py](mtkclient/Library/DA/storage.py)
- [mtkclient/Library/DA/xflash/extension/xflash.py](mtkclient/Library/DA/xflash/extension/xflash.py)
- [mtkclient/Library/mtk_class.py](mtkclient/Library/mtk_class.py)
- [mtkclient/config/brom_config.py](mtkclient/config/brom_config.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides a high-level overview of MTKClient's architecture, major components, and how they interact. The system is organized as a layered architecture that separates user interfaces, core protocol logic, communication abstractions, and hardware-specific operations.

For detailed information about specific subsystems, see the child pages:
- Communication layer implementation: [Communication Layer](#4.1)
- Boot and device initialization: [Boot and Initialization](#4.2)
- Chip configuration database: [Hardware Configuration Database](#4.3)
- Download Agent protocols: [Download Agent Protocols](#4.4)
- Hardware cryptography: [Hardware Cryptography](#4.5)
- Security and exploits: [Security and Exploit Framework](#4.6)
- Payload source code: [Stage1 Payload Source Code](#4.7)

## Architectural Overview

MTKClient implements a multi-layered architecture where each layer has distinct responsibilities:

1.  **User Interface Layer**: CLI (`mtk.py`) and GUI (`mtk_gui.py`) entry points.
2.  **Core Orchestration Layer**: `Mtk` class and `DaHandler` coordinate operations.
3.  **Protocol Layer**: Download Agent implementations (`DALegacy`, `DAXFlash`, `DAXML`) and Preloader communication.
4.  **Communication Layer**: `Port` abstraction over USB/Serial backends.
5.  **Hardware Layer**: Target MediaTek device.

### Component Architecture Diagram

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["mtk.py<br/>CLI entry point"]
        GUI["mtk_gui.py<br/>GUI application"]
    end
    
    subgraph "Core Orchestration"
        MtkClass["Mtk class<br/>mtk_class.py"]
        DaHandler["DaHandler<br/>mtk_da_handler.py"]
        DAloader["DAloader class<br/>mtk_daloader.py"]
    end
    
    subgraph "Protocol Implementations"
        Preloader["Preloader class<br/>mtk_preloader.py"]
        DALegacy["DALegacy protocol<br/>dalegacy_lib.py"]
        DAXFlash["DAXFlash protocol<br/>xflash_lib.py"]
        DAXML["DAXML protocol<br/>xml_lib.py"]
    end
    
    subgraph "Communication Abstraction"
        Port["Port class<br/>Port.py"]
        UsbClass["UsbClass<br/>usblib.py"]
    end
    
    subgraph "Hardware Configuration"
        BromConfig["hwconfig dictionary<br/>brom_config.py"]
        Chipconfig["Chipconfig class<br/>brom_config.py"]
        DAmodes["DAmodes constants<br/>brom_config.py"]
    end
    
    CLI --> MtkClass
    GUI --> MtkClass
    MtkClass --> DaHandler
    MtkClass --> DAloader
    
    DaHandler --> Preloader
    DAloader --> DALegacy
    DAloader --> DAXFlash
    DAloader --> DAXML
    
    MtkClass --> Port
    Port --> UsbClass
    
    MtkClass --> BromConfig
    BromConfig --> Chipconfig
    DAloader --> DAmodes
    
    Chipconfig -.->|"chip parameters"| Preloader
    Chipconfig -.->|"chip parameters"| DAloader
```

**Sources:** [mtkclient/Library/mtk_class.py:25-165](), [mtkclient/Library/DA/mtk_daloader.py:25-48](), [mtkclient/mtk_api.py:12-30]()

## Core Components

### User Interface Layer

MTKClient provides two user interfaces that share the same underlying implementation. Both rely on `MtkConfig` to pass parameters to the core.

| Interface | Entry Point | Description |
|-----------|-------------|-------------|
| CLI | `mtk.py` | Command-line interface for automated tasks. |
| GUI | `mtk_gui.py` | PySide6-based graphical interface with progress tracking. |

**Sources:** [pyproject.toml:38-44](), [mtkclient/mtk_api.py:12-21]()

### Orchestration Layer

The orchestration layer coordinates between user commands and protocol implementations:

| Class | Location | Responsibility |
|-------|----------|----------------|
| `Mtk` | `mtk_class.py` | Core state manager, holds instances of `Port`, `Preloader`, and `DAloader` [mtkclient/Library/mtk_class.py:25-165](). |
| `DaHandler` | `mtk_da_handler.py` | High-level logic for connecting and configuring DAs [mtk_api.py:23-29](). |
| `DAloader` | `mtk_daloader.py` | Manages DA binary loading, patching, and protocol version selection [mtkclient/Library/DA/mtk_daloader.py:25-48](). |

### Protocol Layer

The system supports multiple generations of MediaTek protocols. The selection is driven by the `damode` field defined in the `DAmodes` class.

```mermaid
graph LR
    subgraph "DA Protocol Selection"
        hwcode["Device hwcode<br/>detection"]
        chipconfig["Chipconfig<br/>lookup"]
        damode["damode field"]
    end
    
    subgraph "DA Implementations"
        Legacy["DALegacy<br/>DAmodes.LEGACY (3)"]
        XFlash["DAXFlash<br/>DAmodes.XFLASH (5)"]
        XML["DAXML<br/>DAmodes.XML (6)"]
    end
    
    hwcode --> chipconfig
    chipconfig --> damode
    
    damode -->|"3"| Legacy
    damode -->|"5"| XFlash
    damode -->|"6"| XML
```

**Sources:** [mtkclient/config/brom_config.py:1-4](), [mtkclient/Library/DA/mtk_daloader.py:51-56]()

### Communication Layer

The communication layer abstracts the physical connection. The `Mtk` class initializes a `Port` object which manages either a direct USB connection or a serial port.

| Class | Location | Purpose |
|-------|----------|---------|
| `Port` | `Library/Port.py` | Unified API for device communication (handshake, read, write) [mtkclient/Library/mtk_class.py:162-162](). |
| `UsbClass` | `Library/Connection/usblib.py` | Low-level USB bulk/control transfers. |
| `Preloader` | `Library/mtk_preloader.py` | Handles BROM/Preloader-level commands [mtkclient/Library/mtk_class.py:163-163](). |

**Sources:** [mtkclient/Library/mtk_class.py:146-165]()

## Device Initialization Flow

When a device is connected, the `DaHandler` orchestrates the transition from BootROM (BROM) to a functional Download Agent (DA).

### Initialization Sequence Diagram

```mermaid
sequenceDiagram
    participant API as mtk_api.py
    participant Mtk as Mtk Class
    participant PL as Preloader Class
    participant DA as DAloader Class
    participant Dev as MTK Device
    
    API->>Mtk: init()
    Mtk->>Dev: setup()
    
    API->>Mtk: connect()
    Mtk->>Dev: handshake()
    
    Mtk->>PL: get_hw_code()
    Dev-->>PL: 0x6765
    
    Mtk->>DA: upload_da()
    DA->>Dev: SEND_DA
    Dev-->>DA: ACK
    
    Mtk->>DA: configure_da()
    DA->>Dev: DA_INIT
```

**Sources:** [mtkclient/mtk_api.py:12-30](), [mtkclient/Library/mtk_class.py:146-165]()

## Specialized Handlers and Extensions

MTKClient includes specialized handlers for interacting with device storage and applying custom patches.

| Component | File | Description |
|-----------|------|-------------|
| `LegacyExt` | `extension/legacy.py` | Custom command extensions and memory read/write patching for Legacy DAs [mtkclient/Library/DA/legacy/extension/legacy.py:24-45](). |
| `XFlashExt` | `extension/xflash.py` | Advanced extensions for XFlash DAs, including RPMB and SEJ hardware access [mtkclient/Library/DA/xflash/extension/xflash.py:48-72](). |
| `DaStorage` | `storage.py` | Abstraction for EMMC, UFS, NAND, and NOR storage parameters [mtkclient/Library/DA/storage.py:16-30](). |

**Sources:** [mtkclient/Library/DA/legacy/extension/legacy.py:17-45](), [mtkclient/Library/DA/xflash/extension/xflash.py:21-45](), [mtkclient/Library/DA/storage.py:8-13]()

## Key Architectural Patterns

### Pattern 1: Dynamic Binary Patching
The `Mtk` class and DA extension classes contain logic to dynamically patch binaries in memory. This is used to bypass security checks (e.g., "oppo security", "sec_img_auth") in preloaders and DAs.

**Sources:** [mtkclient/Library/mtk_class.py:41-85](), [mtkclient/Library/DA/legacy/extension/legacy.py:84-124]()

### Pattern 2: Protocol-Specific Extensions
Extensions like `XFlashExt` use `find_binary` to locate function pointers in the DA's memory and replace them with custom code (`da_x.bin`) to enable features like hardware crypto access.

**Sources:** [mtkclient/Library/DA/xflash/extension/xflash.py:73-137]()

### Pattern 3: State Persistence
The system maintains a `.state` file in the hardware parameter directory to track the current device status, including detected `hwcode`, `flashmode`, and storage sizes.

**Sources:** [mtkclient/Library/DA/mtk_daloader.py:49-81]()

---

