<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [mtk.py](mtk.py)
- [mtkclient/config/brom_config.py](mtkclient/config/brom_config.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides a high-level introduction to mtkclient, its purpose, supported devices, and core capabilities. For detailed information about specific subsystems, see the linked sections throughout this page.

## Purpose and Scope

**mtkclient** is a reverse-engineered client for communicating with MediaTek (MTK) chipsets at the bootrom (BROM) and download agent (DA) levels. It enables low-level device operations including:

- Flash memory reading and writing (partitions or full flash) [mtk.py:17-26]()
- Partition management and GPT operations [mtk.py:15-16]()
- Bootloader unlocking via `seccfg` modification [mtk.py:246-314]()
- Security configuration modification and eFuse reading [mtk.py:40,69]()
- Hardware cryptographic operations and key generation [mtk.py:66]()
- Exploit deployment (kamakiri, amonet, carbonara) for security research [mtk.py:85]()

The tool supports both command-line (`mtk.py`) [mtk.py:131-140]() and graphical (`mtk_gui.py`) interfaces [pyproject.toml:44](). For specific command documentation, see [Command Line Interface](#2). For GUI usage, see [Graphical User Interface](#3).

Sources: [mtk.py:1-12](), [README.md:10-12](), [pyproject.toml:38-44]()

## Supported Devices

mtkclient supports a vast range of MediaTek chipsets, from legacy feature phones to modern V6 protocol devices. Support is defined in the `hwconfig` dictionary, which maps hardware codes to chip-specific `Chipconfig` objects [mtkclient/config/brom_config.py:473-2500]().

### Device Categories

| Category | Example Chipsets | DA Mode | Typical Use Cases |
|----------|------------------|---------|-------------------|
| IoT / Legacy | MT6261, MT6572 | LEGACY (3) | Smartwatches, feature phones [mtkclient/config/brom_config.py:2,80]() |
| Mid-Range | MT6755, MT6789 | XFLASH (5) | Mainstream smartphones [mtkclient/config/brom_config.py:3,18]() |
| Modern / V6 | MT6895, MT6983 | XML (6) | Flagship devices (Requires `--loader`) [mtkclient/config/brom_config.py:4,18-20]() |

To list supported devices from the command line, use the `devices` command [mtk.py:48]().

Sources: [mtkclient/config/brom_config.py:1-4](), [README.md:18-22](), [mtk.py:48]()

## System Architecture

The following diagram shows how the major components of mtkclient interact, using actual class and module names from the codebase:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["mtk.py<br/>(main)"]
        GUI["mtk_gui.py<br/>(main)"]
    end
    
    subgraph "Core Orchestration"
        Main["Main class<br/>mtk_main.py"]
        MtkClass["Mtk class<br/>mtk_class.py"]
        DaHandler["DaHandler<br/>mtk_da_handler.py"]
    end
    
    subgraph "Configuration"
        MtkConfig["MtkConfig<br/>mtk_config.py"]
        BromConfig["hwconfig dictionary<br/>brom_config.py"]
        Chipconfig["Chipconfig class<br/>brom_config.py"]
    end
    
    subgraph "Communication"
        Port["Port class<br/>Port.py"]
        UsbClass["UsbClass<br/>usblib/"]
        Preloader["Preloader class<br/>preloader.py"]
    end
    
    subgraph "DA Protocols"
        DALegacy["DALegacy<br/>legacy/"]
        DAXFlash["DAXFlash<br/>xflash/"]
        DAXML["DAXML<br/>xml/"]
    end
    
    subgraph "Device Hardware"
        Device["MTK Device<br/>(USB/UART)"]
    end
    
    CLI --> Main
    GUI --> Main
    
    Main --> MtkClass
    Main --> DaHandler
    
    MtkClass --> MtkConfig
    MtkClass --> Port
    
    DaHandler --> Preloader
    DaHandler --> DALegacy
    DaHandler --> DAXFlash
    DaHandler --> DAXML
    
    MtkConfig --> BromConfig
    BromConfig --> Chipconfig
    
    Port --> UsbClass
    Preloader --> Port
    
    DALegacy --> Port
    DAXFlash --> Port
    DAXML --> Port
    
    Port --> Device
    
    Chipconfig -.->|"DAmodes selection"| DaHandler
```

**Component Descriptions:**

- **`Main`**: Entry point orchestrator in `mtk_main.py` that parses commands and dispatches to appropriate handlers [mtk.py:10,131]().
- **`DAmodes`**: Enum defining protocol versions: `LEGACY` (3), `XFLASH` (5), and `XML` (6) [mtkclient/config/brom_config.py:1-5]().
- **`hwconfig`**: The central database mapping hardware codes to `Chipconfig` structures [mtkclient/config/brom_config.py:473]().
- **`Efuse`**: Class handling chip-specific eFuse memory layouts [mtkclient/config/brom_config.py:7-12]().

Sources: [mtk.py:1-10](), [mtkclient/config/brom_config.py:1-411](), [pyproject.toml:38-44]()

## Core Capabilities

### Flash Operations

mtkclient provides comprehensive flash memory access through partition-based and sector-based operations:

```mermaid
graph LR
    subgraph "Read Operations"
        R1["r: Read partition"]
        R2["rl: Read all partitions"]
        R3["rf: Read full flash"]
        R4["ro: Read by offset"]
        R5["rs: Read sectors"]
    end
    
    subgraph "Write Operations"
        W1["w: Write partition"]
        W2["wl: Write from directory"]
        W3["wf: Write full flash"]
        W4["wo: Write by offset"]
    end
    
    subgraph "Erase Operations"
        E1["e: Erase partition"]
        E2["es: Erase sectors"]
        E3["ess: Erase sector range"]
    end
    
    subgraph "Flash Hardware"
        Flash["eMMC/UFS Storage"]
    end
    
    R1 --> Flash
    R2 --> Flash
    R3 --> Flash
    R4 --> Flash
    R5 --> Flash
    
    W1 --> Flash
    W2 --> Flash
    W3 --> Flash
    W4 --> Flash
    
    E1 --> Flash
    E2 --> Flash
    E3 --> Flash
```

For detailed command syntax, see [Flash and Partition Operations](#2.1).

Sources: [mtk.py:14-30](), [mtk.py:144-154]()

### Security Operations

The DA subsystem (`da` command) provides advanced security operations:

| Operation | CLI Argument | Description |
|-----------|---------|-------------|
| Bootloader Unlock | `da seccfg unlock` | Modifies security configuration to unlock bootloader [mtk.py:45]() |
| Key Generation | `--generatekeys` | Derives hardware-specific cryptographic keys [mtk.py:66]() |
| SoC ID Reading | `--socid` | Reads the unique System-on-Chip identifier [mtk.py:69]() |
| Target Config | `gettargetconfig` | Retrieves SBC, DAA, and SLA status [mtk.py:40]() |

For complete security documentation, see [Security and Bootloader Operations](#2.2).

Sources: [mtk.py:40-70](), [mtk.py:14-49]()

### Exploit Framework

mtkclient includes multiple exploit implementations to bypass security on locked devices:

```mermaid
graph TB
    subgraph "Exploit Types"
        Kamakiri["Kamakiri<br/>USB Control Exploit"]
        Amonet["Amonet<br/>GCPU Vulnerability"]
        Carbonara["Carbonara<br/>DA Patcher"]
        Heapbait["Heapbait<br/>Heap Overflow"]
    end
    
    subgraph "Payload Execution"
        Payload["payload command"]
        Stage["stage command"]
        PLStage["plstage command"]
    end
    
    subgraph "Security Bypass"
        SBC["SBC Bypass"]
        DAA["DAA Bypass"]
        SLA["SLA Bypass"]
    end
    
    Kamakiri --> SBC
    Amonet --> SBC
    Carbonara --> SLA
    Heapbait --> DAA
    
    Payload --> Kamakiri
    Stage --> Kamakiri
    PLStage --> DAA
```

For exploit usage, see [Exploitation and Payload Execution](#2.4). For security architecture details, see [Security and Exploit Framework](#4.6).

Sources: [mtk.py:37-44](), [mtk.py:81-95](), [README.md:25-27]()

## Communication Modes

mtkclient communicates with devices in three primary modes:

- **BROM Mode**: The lowest level (BootROM). Entered via hardware keys (Vol+ or Vol-) while connecting USB [README.md:14-16](). Used for initial exploits and dumping BootROM [mtk.py:34]().
- **Preloader Mode**: First-stage bootloader. Used for devices where BROM is patched (V6 protocol) or for DRAM configuration [README.md:18-22]().
- **DA Mode**: Download Agent mode. Once a DA is uploaded, it provides high-level flash and security commands [mtk.py:45]().

For mode switching and detection, see [Device Modes and Basic Operations](#2.3).

Sources: [README.md:14-22](), [mtk.py:32-36]()

## Getting Started

For details on setting up your environment and performing your first flash or unlock, see the [Quick Start Guide](#1.1).

Sources: [README.md:32-41](), [pyproject.toml:15-24]()

---

