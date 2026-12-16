# Page: Overview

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

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-INSTALL.md](README-INSTALL.md)
- [README-INSTALL.zh-CN.md](README-INSTALL.zh-CN.md)
- [README-USAGE.md](README-USAGE.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [Setup/Linux/52-mtk.rules](Setup/Linux/52-mtk.rules)

</details>



This guide provides practical steps to begin using `mtkclient` immediately after installation. It covers device connection procedures, essential commands, and common workflows for MediaTek device interaction.

## Prerequisites Verification

Before proceeding, ensure your installation is complete based on your operating system.

| Requirement | Linux | Windows | macOS |
|------------|-------|---------|-------|
| Python 3.10+ | ✓ [README-INSTALL.md:5-44]() | ✓ | ✓ [README-INSTALL.md:122-129]() |
| Device Access | udev rules [Setup/Linux/52-mtk.rules:1-5]() | UsbDk + MTK Driver [README.md:11-11]() | macFUSE [README-INSTALL.md:107-112]() |
| USB Library | `libusb-1.0-0` [README-INSTALL.zh-CN.md:9-9]() | UsbDk | `libusb` [README-INSTALL.md:128-128]() |

Test your installation by running:
```bash
python mtk.py
```
If the tool displays help information, your environment is functional [README-USAGE.md:1-2]().

**Sources:** [README.md:11-12](), [README-INSTALL.md:1-129](), [Setup/Linux/52-mtk.rules:1-5](), [README-INSTALL.zh-CN.md:9-9]()

---

## Device Boot Modes and Connection

MTKClient interacts with MediaTek devices in different boot stages. Understanding these modes is essential for successful operation.

### Boot Mode Overview

```mermaid
stateDiagram-v2
    [*] --> PoweredOff: "Device off"
    PoweredOff --> BROM: "Vol+ or Vol- + Power\n(Bootrom exploit mode)"
    PoweredOff --> Preloader: "Connect USB only\n(No buttons)"
    PoweredOff --> Android: "Normal boot"
    
    BROM --> Operations: "mtk.py --preloader [file]"
    Preloader --> Operations: "mtk.py (auto-detect)"
    Android --> Preloader: "adb reboot edl"
    
    Operations --> DA: "Download Agent (DA) loaded"
    DA --> FlashOps: "Read/Write/Erase"
    
    note right of BROM
        Standard mode for exploits
        Hold buttons during connect [README.md:14-16]
    end note
    
    note right of Preloader
        Required for V6 chipsets
        Uses --loader [README.md:18-21]
    end note
```

### Connection Procedures by Chipset

**Standard Chipsets:**
1. Power off device completely [README.md:14-14]().
2. Press and hold **Volume Up + Power** or **Volume Down + Power** [README.md:15-15]().
3. Connect the USB cable. Once detected, release the buttons [README.md:16-16]().

**V6 Protocol Chipsets (MT6781, MT6789, MT6855, MT6886, MT6895, MT6983, MT8985):**
1. These use a new protocol where Bootrom is patched [README.md:18-19]().
2. Use **Preloader mode**: Power off and connect USB without holding any buttons [README.md:21-21]().
3. If Preloader is deactivated, run `adb reboot edl` from Android [README.md:22-22]().
4. You **must** use the `--loader` option with a binary from `Loaders/V6/` [README.md:20-20]().

**Sources:** [README.md:14-23](), [README-USAGE.md:9-37]()

---

## Device Detection and Protocol Initialization

The following diagram illustrates how `mtk.py` bridges user commands to the underlying hardware configuration and USB layer.

```mermaid
flowchart TB
    Start["mtk.py entry"] --> Parse["Parse CLI Arguments"]
    Parse --> USBInit["UsbClass Init\n(config/usb_ids.py)"]
    USBInit --> Detect["Device Detection\n(VID/PID lookup)"]
    
    Detect --> Found{Device Found?}
    Found -- No --> Exit["Exit"]
    Found -- Yes --> Config["Load brom_config.py\n(Chipset Parameters)"]
    
    Config --> Mode{Mode?}
    Mode -- "BROM" --> Exploit["Apply Exploit\n(kamakiri/heapbait/linecode)"]
    Mode -- "Preloader" --> DAInit["Initialize DA Protocol"]
    
    Exploit --> DAInit
    DAInit --> Exec["Execute Command\n(Read/Write/Unlock)"]

    subgraph "Code Entity Space"
        USBInit["UsbClass Init\n(config/usb_ids.py)"]
        Config["brom_config.py\n(config/brom_config.py)"]
        Exploit["Exploits\n(kamakiri/heapbait)"]
    end
```

**Sources:** [README.md:25-27](), [README.md:52-57](), [README-USAGE.md:9-42]()

---

## Essential Commands Reference

### Flash Read Operations
| Command | Syntax | Description |
|---------|--------|-------------|
| `r` | `python mtk.py r [partition] [filename]` | Read a specific partition [README-USAGE.md:184-184]() |
| `rf` | `python mtk.py rf [filename]` | Read full flash dump [README-USAGE.md:203-203]() |
| `rl` | `python mtk.py rl [directory]` | Dump all partitions to a folder [README-USAGE.md:221-221]() |
| `ro` | `python mtk.py ro [offset] [len] [file]` | Read flash from specific offset [README-USAGE.md:215-215]() |
| `printgpt` | `python mtk.py printgpt` | Show GPT partition table [README-USAGE.md:227-227]() |

### Flash Write & Erase Operations
| Command | Syntax | Description |
|---------|--------|-------------|
| `w` | `python mtk.py w [partition] [filename]` | Write to a partition [README-USAGE.md:243-243]() |
| `wf` | `python mtk.py wf [filename]` | Write full flash (DA mode only) [README-USAGE.md:249-249]() |
| `e` | `python mtk.py e [partition]` | Erase a partition [README-USAGE.md:268-268]() |
| `es` | `python mtk.py es [partition] [sectors]` | Erase specific sectors [README-USAGE.md:273-273]() |

**Sources:** [README-USAGE.md:179-275]()

---

## Common Workflow: Unlock Bootloader

Unlocking the bootloader on modern MediaTek devices (Android 9+) involves a specific sequence to ensure the device remains bootable.

```mermaid
sequenceDiagram
    participant U as User
    participant C as mtkclient (mtk.py)
    participant D as Device (Flash)

    U->>C: mtk.py e metadata,userdata,md_udc
    C->>D: Erase user data partitions
    Note over C,D: Prevents encryption issues [README-USAGE.md:153-156]
    
    U->>C: mtk.py da seccfg unlock
    C->>D: Write "unlock" to seccfg partition
    Note over C,D: Modifies security config [README-USAGE.md:160-160]
    
    U->>C: mtk.py da vbmeta 3
    C->>D: Disable verity/verification
    Note over C,D: Prevents boot loops [README-USAGE.md:120-123]

    U->>C: mtk.py reset
    C->>D: Reboot device
```

**Execution Steps:**
1. **Wipe Data:** `python mtk.py e metadata,userdata,md_udc` [README-USAGE.md:155-155]().
2. **Unlock Security:** `python mtk.py da seccfg unlock` [README-USAGE.md:160-160]().
3. **Disable Verity:** `python mtk.py da vbmeta 3` [README-USAGE.md:122-122]().
4. **Reboot:** `python mtk.py reset` [README-USAGE.md:169-169]().

**Sources:** [README-USAGE.md:109-176]()

---

## Common Workflow: Rooting (Magisk)

1. **Dump Boot:** `python mtk.py r boot,vbmeta boot.img,vbmeta.img` [README-USAGE.md:63-63]().
2. **Patch:** Use the Magisk app on the phone to patch `boot.img` [README-USAGE.md:88-88]().
3. **Unlock:** Perform the "Unlock Bootloader" steps above [README-USAGE.md:94-94]().
4. **Flash Patched:**
   ```bash
   python mtk.py da vbmeta 3
   python mtk.py w boot boot.patched
   ```
   [README-USAGE.md:98-99]()

**Sources:** [README-USAGE.md:59-107]()

---

## Advanced Operations

### Exploitation (SLA/DAA Bypass)
To bypass Secure Boot (SBC) or Authentication (SLA/DAA) for use with other tools like SP Flash Tool:
```bash
python mtk.py payload
```
[README-USAGE.md:312-312]()

### Stage2 Memory Access
For low-level memory operations:
- **Peek (Read) Memory:** `python mtk.py da peek [addr] [len]` [README-USAGE.md:280-280]().
- **Poke (Write) Memory:** `python mtk.py da poke [addr] [data]` [README-USAGE.md:285-285]().

### Automation
You can run multiple commands via a script file or the `multi` command:
```bash
python mtk.py script examples/run.example
python mtk.py multi "cmd1;cmd2"
```
[README-USAGE.md:51-55]()

### RPMB Operations
Read the Replay Protected Memory Block (currently XFlash only):
```bash
python mtk.py da rpmb r
```
[README-USAGE.md:290-290]()

**Sources:** [README-USAGE.md:49-57](), [README-USAGE.md:276-312]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk.py](mtk.py)
- [mtkclient/Library/mtk_main.py](mtkclient/Library/mtk_main.py)

</details>



The MTKClient Command Line Interface (CLI) is the primary interface for interacting with MediaTek devices. The CLI is implemented in [mtk.py:1-347]() and provides access to all MTKClient capabilities including flash operations, security modifications, exploit execution, and device diagnostics.

## Overview

The CLI is built using Python's `argparse` module and implements a subcommand architecture where each major operation is a separate command with its own arguments. All commands are processed through the `Main` class in [mtkclient/Library/mtk_main.py:179-202]().

Command categories:
- **Flash and Partition Operations** - Reading, writing, erasing partitions and full flash (see [Flash and Partition Operations](#2.1))
- **Security and Bootloader Operations** - Bootloader unlock/lock, RPMB, key generation (see [Security and Bootloader Operations](#2.2))
- **Device Modes and Basic Operations** - Connection, reset, mode switching (see [Device Modes and Basic Operations](#2.3))
- **Exploitation and Payload Execution** - BROM exploits, payload injection (see [Exploitation and Payload Execution](#2.4))
- **Scripting and Automation** - Multi-command execution (see [Scripting and Automation](#2.5))

Sources: [mtk.py:1-49](), [mtkclient/Library/mtk_main.py:179-202]()

## Basic Syntax

```bash
python mtk.py <command> [arguments] [options]
```

Or if installed via pip:

```bash
mtk <command> [arguments] [options]
```

### Viewing Available Commands

```bash
python mtk.py --help                    # List all commands
python mtk.py <command> --help          # Show help for specific command
python mtk.py devices                   # List supported devices
```

Sources: [mtk.py:130-347](), [mtk.py:48]()

## Argument Parser Architecture

The CLI uses a hierarchical argument parser structure with a base parser containing common options and subparsers for individual commands. The `ArgHandler` class in [mtkclient/Library/mtk_main.py:24-176]() is responsible for mapping these CLI arguments into the internal `MtkConfig` object.

**CLI Argument Parser Structure**

```mermaid
graph TB
    subgraph "Base Parser (create_base_parser)"
        ConnGroup["Connection Group<br/>add_connection_group()"]
        AuthGroup["Authentication Group<br/>add_auth_group()"]
        DebugGroup["Debug Group<br/>add_debug_group()"]
        ExploitGroup["Exploit Group<br/>add_exploit_group()"]
        GPTGroup["GPT Group<br/>add_gpt_group()"]
    end
    
    subgraph "Main Parser"
        MainParser["ArgumentParser<br/>main()"]
        Subparsers["subparsers.add_subparsers()"]
    end
    
    subgraph "Command Parsers"
        FlashCmds["Flash Commands<br/>r, rl, rf, w, wl, wf, e, etc."]
        SecurityCmds["Security Commands<br/>da seccfg, da vbmeta"]
        ExploitCmds["Exploit Commands<br/>payload, dumpbrom, stage"]
        UtilCmds["Utility Commands<br/>reset, meta, printgpt"]
        DACmds["DA Subcommands<br/>peek, poke, rpmb, efuse"]
    end
    
    ConnGroup --> MainParser
    AuthGroup --> MainParser
    DebugGroup --> MainParser
    ExploitGroup --> MainParser
    GPTGroup --> MainParser
    
    MainParser --> Subparsers
    
    Subparsers --> FlashCmds
    Subparsers --> SecurityCmds
    Subparsers --> ExploitCmds
    Subparsers --> UtilCmds
    Subparsers --> DACmds
    
    FlashCmds --> Execution["Main.run()"]
    SecurityCmds --> Execution
    ExploitCmds --> Execution
    UtilCmds --> Execution
    DACmds --> Execution
```

Sources: [mtk.py:54-117](), [mtk.py:130-325]()

**Command Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant mtk.py
    participant argparse
    participant Main
    participant ArgHandler
    participant DaHandler
    participant Device
    
    User->>mtk.py: "python mtk.py r boot boot.img"
    mtk.py->>argparse: "parse_args()"
    argparse->>mtk.py: "args object"
    mtk.py->>Main: "Main(args)"
    Main->>ArgHandler: "ArgHandler(args, config)"
    ArgHandler->>ArgHandler: "Map args to MtkConfig"
    mtk.py->>Main: "run(parser)"
    Main->>Main: "Route to cmd_readflash()"
    Main->>DaHandler: "configure_da()"
    DaHandler->>Device: "Upload DA, init"
    Main->>DaHandler: "readflash(partition, filename)"
    DaHandler->>Device: "Read flash data"
    Device->>DaHandler: "Flash data"
    DaHandler->>Main: "Success/Failure"
    Main->>mtk.py: "Return code"
    mtk.py->>User: "Exit with status"
```

Sources: [mtk.py:328-343](), [mtkclient/Library/mtk_main.py:24-176](), [mtkclient/Library/mtk_main.py:179-202]()

## Command Categories

The CLI commands are organized into functional categories. Each category has a dedicated wiki page with detailed documentation.

| Category | Commands | Wiki Page |
|----------|----------|-----------|
| **Flash & Partition** | `r`, `rl`, `rf`, `rs`, `ro`, `w`, `wl`, `wf`, `wo`, `e`, `es`, `ess`, `printgpt`, `gpt`, `fs`, `footer` | [Flash and Partition Operations](#2.1) |
| **Security & Bootloader** | `da seccfg`, `da vbmeta`, `da generatekeys`, `da efuse`, `da rpmb`, `da imei`, `da nvitem`, `da patchmodem` | [Security and Bootloader Operations](#2.2) |
| **Device Modes & Basic** | `reset`, `meta`, `meta2`, `logs`, `gettargetconfig`, `devices` | [Device Modes and Basic Operations](#2.3) |
| **Exploits & Payloads** | `payload`, `dumpbrom`, `dumpsram`, `dumppreloader`, `crash`, `brute`, `stage`, `plstage`, `peek` | [Exploitation and Payload Execution](#2.4) |
| **Scripting** | `script`, `multi` | [Scripting and Automation](#2.5) |

### Command List with Descriptions

The complete list of commands is defined in [mtk.py:14-49]() in the `CMDS_HELP` dictionary:

| Command | Description | Defined At |
|---------|-------------|------------|
| `printgpt` | Print GPT Table information | [mtk.py:15]() |
| `gpt` | Save GPT table to directory | [mtk.py:16]() |
| `r` | Read flash to filename | [mtk.py:17]() |
| `rl` | Read all partitions to directory | [mtk.py:18]() |
| `rf` | Read whole flash to file | [mtk.py:19]() |
| `rs` | Read sectors starting at start_sector | [mtk.py:20]() |
| `ro` | Read flash starting at offset | [mtk.py:21]() |
| `fs` | Mount device as FUSE filesystem | [mtk.py:22]() |
| `w` | Write partition from filename | [mtk.py:23]() |
| `wf` | Write flash from filename | [mtk.py:24]() |
| `wl` | Write partitions from directory | [mtk.py:25]() |
| `wo` | Write flash starting at offset | [mtk.py:26]() |
| `e` | Erase partition | [mtk.py:27]() |
| `es` | Erase partition with sector count | [mtk.py:28]() |
| `ess` | Erase sector with sector count | [mtk.py:29]() |
| `footer` | Read crypto footer from flash | [mtk.py:30]() |
| `reset` | Send MTK reset command | [mtk.py:31]() |
| `meta` | Switch to meta mode | [mtk.py:32]() |
| `meta2` | Switch to meta mode (wdt) | [mtk.py:33]() |
| `dumpbrom` | Try to dump the bootrom | [mtk.py:34]() |
| `dumpsram` | Try to dump the SRAM | [mtk.py:35]() |
| `dumppreloader` | Try to dump the preloader | [mtk.py:36]() |
| `payload` | Run specific kamakiri/da payload | [mtk.py:37]() |
| `crash` | Try to crash the preloader | [mtk.py:38]() |
| `brute` | Bruteforce kamakiri var1 | [mtk.py:39]() |
| `gettargetconfig` | Get target config (sbc, daa, etc.) | [mtk.py:40]() |
| `logs` | Get target logs | [mtk.py:41]() |
| `peek` | Read memory in patched preloader mode | [mtk.py:42]() |
| `stage` | Run stage2 payload via bootrom | [mtk.py:43]() |
| `plstage` | Run stage2 payload via preloader | [mtk.py:44]() |
| `da` | Run DA xflash/legacy commands | [mtk.py:45]() |
| `script` | Run multiple commands from file | [mtk.py:46]() |
| `multi` | Run multiple commands (semicolon-separated) | [mtk.py:47]() |
| `devices` | List supported devices | [mtk.py:48]() |

Sources: [mtk.py:14-49]()

## Common Options and Argument Groups

The base parser defines several argument groups that are inherited by most commands. These are defined in [mtk.py:54-103]() and added to the base parser in [mtk.py:107-117]().

### Connection & Interface Options

Defined in `add_connection_group()` at [mtk.py:54-69]():

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--vid` | str | Auto-detect | USB Vendor ID for device [mtkclient/Library/mtk_main.py:36-39]() |
| `--pid` | str | Auto-detect | USB Product ID for device [mtkclient/Library/mtk_main.py:40-44]() |
| `--serialport` | str | None | Use serial port (can be `DETECT`) [mtk.py:58-59]() |
| `--noreconnect` | flag | False | Don't reconnect after operations [mtkclient/Library/mtk_main.py:52-57]() |
| `--stock` | flag | False | Use stock DA (no patching) [mtkclient/Library/mtk_main.py:45-50]() |
| `--uartloglevel` | str | 2 | UART log level (0=Trace, 2=Normal) [mtkclient/Library/mtk_main.py:58-63]() |
| `--logchannel` | str | "UART" | Set log channel ("UART","USB", "BOTH") [mtkclient/Library/mtk_main.py:64-69]() |
| `--write_preloader_to_file` | flag | False | Dump preloader to file during init [mtkclient/Library/mtk_main.py:128-132]() |
| `--generatekeys` | flag | False | Derive hardware keys during init [mtkclient/Library/mtk_main.py:133-137]() |
| `--iot` | flag | False | Special mode for IoT MT6261/2301 [mtk.py:67-68]() |
| `--socid` | flag | False | Read SoC ID during init [mtkclient/Library/mtk_main.py:143-147]() |

Sources: [mtk.py:54-69](), [mtkclient/Library/mtk_main.py:24-176]()

### Exploit Options

Defined in `add_exploit_group()` at [mtk.py:80-94]():

| Option | Type | Description |
|--------|------|-------------|
| `--loader` | str | Use specific DA loader, disable autodetection [mtkclient/Library/mtk_main.py:81-85]() |
| `--preloader` | str | Set preloader filename for DRAM config [mtkclient/Library/mtk_main.py:121-127]() |
| `--ptype` | str | Payload type: amonet, kamakiri, kamakiri2, carbonara [mtkclient/Library/mtk_main.py:138-142]() |
| `--var1` | str | Set kamakiri-specific var1 value [mtkclient/Library/mtk_main.py:115-120]() |
| `--uart_addr` | str | Set payload uart_addr value [mtkclient/Library/mtk_main.py:109-114]() |
| `--da_addr` | str | Set specific DA payload address [mtkclient/Library/mtk_main.py:86-91]() |
| `--brom_addr` | str | Set specific BROM payload address [mtkclient/Library/mtk_main.py:92-97]() |
| `--wdt` | str | Set specific watchdog address [mtkclient/Library/mtk_main.py:98-103]() |
| `--skipwdt` | flag | Skip watchdog init [mtkclient/Library/mtk_main.py:104-108]() |
| `--crash` | flag | Enforce crash if device is in PL mode [mtkclient/Library/mtk_main.py:148-152]() |
| `--appid` | str | Use app ID (hexstring) [mtkclient/Library/mtk_main.py:76-80]() |

Sources: [mtk.py:80-94](), [mtkclient/Library/mtk_main.py:24-176]()

### GPT & Partition Options

Defined in `add_gpt_group()` at [mtk.py:95-103]():

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--sectorsize` | str | `0x200` | Set default sector size [mtk.py:98]() |
| `--gpt-num-part-entries` | str | `0` | Set GPT entry count [mtkclient/Library/mtk_main.py:154-159]() |
| `--gpt-part-entry-size` | str | `0` | Set GPT entry size [mtkclient/Library/mtk_main.py:161-166]() |
| `--gpt-part-entry-start-lba` | str | `0` | Set GPT entry start LBA sector [mtkclient/Library/mtk_main.py:168-173]() |
| `--parttype` | str | - | Partition type (user/boot1/rpmb/lu0 etc.) [mtk.py:102]() |
| `--skip` | str | - | Skip partitions (comma separated names) [mtk.py:103]() |

The `gpt_settings` are encapsulated in the `GptSettings` class [mtkclient/Library/mtk_main.py:175-176]().

Sources: [mtk.py:95-103](), [mtkclient/Library/mtk_main.py:154-176]()

## Command Routing and Execution

Commands are routed from the CLI to implementation methods in the `Main` class. The `Main` class initializes the environment and routes commands based on the `args.cmd` value.

**Main Class Architecture**

```mermaid
classDiagram
    class Main {
        +MtkConfig config
        +Mtk mtk
        +run(parser) int
        +cmd_stage(mtk, filename, stage2addr, stage2file, verifystage2) bool
        +cmd_readflash() bool
        +cmd_writeflash() bool
        +cmd_erase() bool
        +cmd_printgpt() bool
        +cmd_da() bool
        +cmd_meta() bool
        +cmd_reset() bool
    }
    
    class Mtk {
        +Preloader preloader
        +Port port
        +DaHandler dahandler
        +setup() bool
        +crasher() bool
    }
    
    class DaHandler {
        +DALegacy dalegacy
        +DAXFlash daxflash
        +DAXML daxml
        +configure_da() bool
        +handle_da_cmds() bool
    }
    
    class MtkConfig {
        +hwcode int
        +chipconfig Chipconfig
        +var1 int
        +loader str
    }
    
    Main --> Mtk: "creates and uses"
    Main --> MtkConfig: "configures"
    Mtk --> DaHandler: "manages"
    Mtk --> MtkConfig: "uses"
```

Sources: [mtkclient/Library/mtk_main.py:179-202]()

## DA Subcommands

The `da` command provides access to Download Agent-specific operations. It has its own subcommand structure defined in [mtk.py:246-315]().

| Subcommand | Description | Wiki Reference |
|------------|-------------|----------------|
| `peek` | Read memory via DA | [DA Extensions and Custom Commands](#4.4.4) |
| `poke` | Write memory via DA | [DA Extensions and Custom Commands](#4.4.4) |
| `efuse` | Read eFuses | [Hardware Cryptography](#4.5) |
| `generatekeys` | Generate and display hardware keys | [Hardware Cryptography](#4.5) |
| `keyserver` | Enable key server mode | [Security and Bootloader Operations](#2.2) |
| `meta` | Switch to meta mode | [Device Modes and Basic Operations](#2.3) |
| `vbmeta` | Patch vbmeta partition | [Security and Bootloader Operations](#2.2) |
| `nvitem` | NVRAM encryption/decryption | [Security and Bootloader Operations](#2.2) |
| `patchmodem` | Patch modem for IMEI changes | [Security and Bootloader Operations](#2.2) |
| `imei` | IMEI read/write | [Security and Bootloader Operations](#2.2) |
| `rpmb` | RPMB operations (read/write/erase/auth) | [Security and Bootloader Operations](#2.2) |
| `seccfg` | Unlock/lock bootloader via seccfg | [Security and Bootloader Operations](#2.2) |

Sources: [mtk.py:246-315]()

## Error Handling and Logging

Error handling and logging are configured in [mtk.py:334-343]() and [mtkclient/Library/mtk_main.py:26-27]().

```python
logging.basicConfig(
    level=logging.DEBUG if args.debugmode else logging.INFO,
    format="%(levelname)s: %(message)s"
)
if args.debugmode:
    if not os.path.exists("logs"):
        os.makedirs("logs")
```

When `--debugmode` is enabled, logging level is set to DEBUG and a `logs/` directory is created. Detailed log setup is handled by the `logsetup` utility in [mtkclient/Library/mtk_main.py:15]().

Sources: [mtk.py:334-343](), [mtkclient/Library/mtk_main.py:26-27]()

---

# Page: Flash and Partition Operations

# Flash and Partition Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk.py](mtk.py)
- [mtkclient/Library/DA/mtk_da_handler.py](mtkclient/Library/DA/mtk_da_handler.py)
- [mtkclient/Library/realtime.py](mtkclient/Library/realtime.py)
- [mtkclient/Library/thread_handling.py](mtkclient/Library/thread_handling.py)

</details>



This page documents the command-line interface for reading, writing, and erasing flash memory and partitions on MediaTek devices. These operations form the core functionality of `mtkclient` for backup, restoration, and modification of device storage.

**Scope**: This page covers partition and flash operations accessed via `mtk.py` commands. For security-related operations like bootloader unlocking and RPMB management, see [Security and Bootloader Operations](2.2). For device connection modes and initialization, see [Device Modes and Basic Operations](2.3).

---

## Command Overview

The flash and partition operations are organized into several categories based on their interaction with the device storage.

| Category | Commands | Purpose |
|----------|----------|---------|
| **Read** | `r`, `rl`, `rf`, `rs`, `ro`, `printgpt`, `gpt` | Extract data from flash memory to local files |
| **Write** | `w`, `wl`, `wf`, `wo` | Write local data to flash memory |
| **Erase** | `e`, `es`, `ess` | Erase partitions or specific sector ranges |
| **Advanced** | `fs`, `footer` | Mount as FUSE filesystem or read encryption metadata |

**Sources**: [mtk.py:14-49]()

---

## Command Flow Architecture

The following diagram illustrates how a CLI command propagates from the user interface through the library layers down to the hardware-specific protocol implementations.

### CLI to Protocol Mapping
```mermaid
graph TD
    CLI["mtk.py CLI Parser"]
    Main["Main Class<br/>(mtk_main.py)"]
    DaHandler["DaHandler<br/>(mtk_da_handler.py)"]
    MTKFileHandler["MTKFileHandler<br/>(realtime.py)"]
    
    subgraph "DA Protocol Layer"
        DALegacy["DALegacy"]
        DAXFlash["DAXFlash"]
        DAXML["DAXML"]
    end
    
    subgraph "Core Flash Operations"
        ReadFlash["readflash()"]
        WriteFlash["writeflash()"]
        FormatFlash["formatflash()"]
    end
    
    CLI -->|"parse args"| Main
    Main -->|"manage DA"| DaHandler
    Main -->|"high-level I/O"| MTKFileHandler
    
    DaHandler -->|"configure_da()"| DALegacy
    DaHandler -->|"configure_da()"| DAXFlash
    DaHandler -->|"configure_da()"| DAXML
    
    MTKFileHandler -->|"readblock()"| ReadFlash
    
    ReadFlash -->|"Physical Storage"| HW["EMMC / UFS / NAND"]
```

**Sources**: [mtk.py:131-154](), [mtkclient/Library/DA/mtk_da_handler.py:45-136](), [mtkclient/Library/realtime.py:52-115]()

---

## Partition Resolution and GPT

Before any partition operation, the system must resolve partition names to physical addresses. `mtkclient` parses the GUID Partition Table (GPT) or Partition Management Table (PMT) to build a map of the device.

### GPT Operations

| Command | Description |
|---------|-------------|
| `printgpt` | Displays the partition table structure (Name, Start, Size, Type) to the console. |
| `gpt` | Saves the primary and backup GPT headers to a specified directory. |

**GPT Configuration Arguments**:
- `--sectorsize`: Set default sector size (default: `0x200`) [[mtk.py:98]()]
- `--gpt-num-part-entries`: Override number of partition entries [[mtk.py:99]()]
- `--gpt-part-entry-size`: Override partition entry size [[mtk.py:100]()]
- `--gpt-part-entry-start-lba`: Override start LBA for entries [[mtk.py:101]()]

**Sources**: [mtk.py:15-16](), [mtk.py:96-102]()

---

## Reading Operations

### Read Partition (`r`)
Reads specific partitions to files. Supports offsets and lengths for partial reads.

**Syntax**:
```bash
python mtk.py r <partitionname> <filename> [--offset OFFSET] [--length LENGTH] [--parttype TYPE]
```
- `partitionname`: Comma-separated list of partitions [[mtk.py:157]()].
- `filename`: Comma-separated list of output files [[mtk.py:158]()].
- `--parttype`: Target specific hardware partitions like `user`, `boot1`, `boot2`, or `rpmb` [[mtk.py:102]()].

### Read All Partitions (`rl`)
Automates the backup of every partition found in the GPT/PMT.
```bash
python mtk.py rl <directory> [--skip PARTITIONS]
```
- `--skip`: Comma-separated list of partition names to ignore (e.g., `userdata,system`) [[mtk.py:103]()].

### Read Full Flash (`rf`)
Performs a raw dump of the entire storage medium.
```bash
python mtk.py rf <filename> [--iot]
```
- `--iot`: Special mode for MT6261/2301 devices [[mtk.py:67-68]()]. If enabled, `DaHandler` may invoke `dump_internal_flash` [[mtkclient/Library/DA/mtk_da_handler.py:117-121]()].

**Sources**: [mtk.py:156-178](), [mtkclient/Library/DA/mtk_da_handler.py:117-121]()

---

## Writing Operations

### Write Partition (`w`)
Writes image files to specific partitions.
```bash
python mtk.py w <partitionname> <filename> [--gpt_file FILE]
```
- `--gpt_file`: Allows providing a local GPT file to resolve addresses instead of reading from the device [[mtk.py:165]()].

### Write All Partitions (`wl`)
Writes all files in a directory to their matching partitions on the device.
```bash
python mtk.py wl <directory>
```

### Optimized Writing
The `writedata` function in `mtkclient/Library/thread_handling.py` provides an optimized writer using buffered I/O (8MB buffer) to improve throughput when writing to the local disk during read operations [[mtkclient/Library/thread_handling.py:2-13]()].

**Sources**: [mtk.py:162-170](), [mtkclient/Library/thread_handling.py:2-13]()

---

## Erase Operations

Erasing is handled by the `formatflash` implementation in the active Download Agent protocol.

| Command | Arguments | Description |
|---------|-----------|-------------|
| `e` | `partitionname` | Erases the entire specified partition(s). |
| `es` | `partitionname`, `sectors` | Erases a specific number of sectors starting at the beginning of a partition. |
| `ess` | `start_sector`, `sectors` | Erases a raw sector range regardless of partition boundaries. |

**Sources**: [mtk.py:27-29](), [mtk.py:193-195]()

---

## Implementation Detail: MTKFileHandler

The `MTKFileHandler` class in `mtkclient/Library/realtime.py` provides a file-like abstraction over the raw device flash. This allows the tool to "seek" and "read" from the device as if it were a local file.

### Data Flow for `readdata`
```mermaid
sequenceDiagram
    participant User as MTKFileHandler
    participant Buf as Internal Buffer (BytesIO)
    participant DA as DaLoader (DAXFlash/Legacy)
    participant HW as Device Flash
    
    User->>User: calculate sector from curoffset
    User->>Buf: check if sector in buffer
    alt Sector not in buffer
        User->>DA: readflash(addr, length)
        DA->>HW: Protocol Read Command
        HW-->>DA: Raw Data
        DA-->>User: Bytes
        User->>Buf: Update Buffer (write)
    end
    User->>Buf: seek(offset)
    Buf-->>User: Return length bytes
```

**Key Functions**:
- `select_partition(name)`: Updates `preoffset` and `filesize` based on GPT data [[mtkclient/Library/realtime.py:85-103]()].
- `readblock(sector, sectors)`: Direct bridge to the `daloader.readflash` method [[mtkclient/Library/realtime.py:110-114]()].
- `readdata(length)`: Handles buffering and alignment to the device `pagesize` [[mtkclient/Library/realtime.py:116-132]()].

**Sources**: [mtkclient/Library/realtime.py:52-138]()

---

## Advanced Operations

### FUSE Filesystem (`fs`)
The `fs` command mounts the device partitions as a virtual filesystem. This uses the `MtkDaFS` class [[mtkclient/Library/DA/mtk_da_handler.py:15]()] and requires the `fuse` python library [[mtkclient/Library/DA/mtk_da_handler.py:18]()].

### Preloader RAM Dump
`DaHandler` includes a specialized method `dump_preloader_ram` which can extract the preloader directly from device memory (0x200000) by searching for the `MTK_BLOADER_INFO` magic string [[mtkclient/Library/DA/mtk_da_handler.py:94-102]()].

### Connection Persistence
The `connect` method in `DaHandler` manages the transition between Preloader and DA modes. If a `.state` file exists in the hardware parameter path, it attempts to re-initialize the DA loader (`reinit`) to resume operations without a full reconnection [[mtkclient/Library/DA/mtk_da_handler.py:127-130]()].

**Sources**: [mtkclient/Library/DA/mtk_da_handler.py:68-109](), [mtkclient/Library/DA/mtk_da_handler.py:111-134]()

---

## Performance and Reliability

- **Sector Size**: Operations are generally aligned to the `pagesize` defined in the device configuration [[mtkclient/Library/realtime.py:75]()].
- **Connection Persistence**: The `--noreconnect` flag [[mtk.py:60]()] prevents the tool from attempting to reset the USB interface between command stages.
- **Verification**: Write operations typically involve checksum validation performed by the Download Agent (DA) during the transfer.

**Sources**: [mtk.py:60](), [mtkclient/Library/realtime.py:75]()

---

# Page: Security and Bootloader Operations

# Security and Bootloader Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk.py](mtk.py)
- [mtkclient/Library/DA/mtk_da_handler.py](mtkclient/Library/DA/mtk_da_handler.py)
- [mtkclient/Library/Hardware/seccfg.py](mtkclient/Library/Hardware/seccfg.py)
- [mtkclient/Library/pltools.py](mtkclient/Library/pltools.py)
- [mtkclient/Library/realtime.py](mtkclient/Library/realtime.py)
- [mtkclient/Library/thread_handling.py](mtkclient/Library/thread_handling.py)
- [run.example](run.example)

</details>



## Purpose and Scope

This page documents the security and bootloader-related operations available through the `da` subcommand of the `mtk.py` command-line interface. These operations enable advanced device configuration including bootloader unlocking via `seccfg`, RPMB (Replay Protected Memory Block) access, cryptographic key generation using hardware engines (SEJ/DXCC), and NVRAM manipulation for IMEI operations.

These operations typically require the Download Agent (DA) to be loaded and, in many cases, require custom DA patches to enable extended functionality like arbitrary memory access or custom RPMB commands.

**Sources:** [mtk.py:45](), [mtk.py:246-315]()

---

## Command Structure

All security and bootloader operations are invoked through the `da` subcommand with a secondary subcommand specifying the operation:

```bash
python mtk.py da <subcommand> [arguments]
```

### Available DA Subcommands

| Subcommand | Purpose | Implementation Class |
|------------|---------|----------------------|
| `seccfg` | Unlock or lock bootloader | `SecCfgV4` |
| `rpmb` | RPMB read/write/auth operations | `XmlFlashExt` |
| `generatekeys` | Generate device-specific HW keys | `HwCrypto` / `Main` |
| `efuse` | Read eFuse values | `XmlFlashExt` |
| `imei` | IMEI manipulation | `XmlFlashExt` |
| `nvitem` | NVRAM item decryption/encryption | `XmlFlashExt` |
| `peek` / `poke` | Read/Write memory or registers | `XmlFlashExt` |
| `vbmeta` | Patch vbmeta partition flags | `XmlFlashExt` |

**Sources:** [mtk.py:14-49](), [mtk.py:246-315]()

---

## SecCfg Operations: Bootloader Unlock/Lock

### Overview

The `seccfg` subcommand modifies the security configuration partition to change the device lock state. `mtkclient` supports multiple versions of the `seccfg` structure (V2, V3, V4) and handles the necessary cryptographic signing/hashing required for the device to accept the modified partition.

### Implementation Details

The `SecCfgV4` class handles the parsing and creation of the security configuration. It uses the `sej_cryptmode` to determine how the hash should be protected.

```mermaid
sequenceDiagram
    participant User as "User (CLI)"
    participant Main as "mtk_main.py"
    participant XFE as "XmlFlashExt"
    participant SC as "SecCfgV4"
    participant SEJ as "Sej (hwcrypto_sej.py)"

    User->>Main: "da seccfg unlock"
    Main->>XFE: "seccfg('unlock')"
    XFE->>XFE: "Read 'seccfg' partition"
    XFE->>SC: "parse(data)"
    SC->>SEJ: "sej_sec_cfg_hw(hash, decrypt)"
    SEJ-->>SC: "Validated Hash"
    SC-->>XFE: "Version Detected (V2/V3/V4)"
    XFE->>SC: "create('unlock')"
    SC->>SC: "Set lock_state = 3"
    SC->>SEJ: "sej_sec_cfg_sw/hw(new_hash, encrypt)"
    SEJ-->>SC: "Encrypted Hash"
    SC-->>XFE: "New Partition Data"
    XFE->>XFE: "Write 'seccfg' partition"
```

**Sources:** [mtkclient/Library/Hardware/seccfg.py:12-15](), [mtkclient/Library/Hardware/seccfg.py:137-160](), [mtkclient/Library/Hardware/hwcrypto_sej.py:54-59]()

### SecCfg State Flags
The `create` method modifies specific offsets to change the bootloader state:
- **Unlock**: `lock_state` = 3, `critical_lock_state` = 1. [mtkclient/Library/Hardware/seccfg.py:142-144]()
- **Lock**: `lock_state` = 1, `critical_lock_state` = 0. [mtkclient/Library/Hardware/seccfg.py:145-147]()

**Sources:** [mtkclient/Library/Hardware/seccfg.py:142-147]()

---

## RPMB Operations

### Overview

RPMB (Replay Protected Memory Block) operations allow reading and writing to the secure storage area of the eMMC/UFS. This requires a derived RPMB key, which `mtkclient` generates using the device's MEID and the SEJ (Security Engine for JTAG) or DXCC hardware engines.

### Key Derivation and Authentication

The RPMB key is derived from hardware identifiers. The `PLTools` class initializes `HwCrypto` to handle these derivations [mtkclient/Library/pltools.py:47]().

```mermaid
graph LR
    subgraph "Hardware Inputs"
        MEID["MEID (eFuse 0x8EC)"]
        OTP["OTP (32 bytes)"]
        HWCODE["hwcode"]
    end

    subgraph "Code Entities"
        PLT["PLTools (mtkclient/Library/pltools.py)"]
        HWC["HwCrypto (mtkclient/Library/Hardware/hwcrypto.py)"]
        SEJ["Sej Class (mtkclient/Library/Hardware/hwcrypto_sej.py)"]
    end

    MEID --> PLT
    OTP --> PLT
    PLT --> HWC
    HWC --> SEJ
    SEJ --> |"sej_sec_cfg_hw"| Key["RPMB Auth Key"]
```

**Sources:** [mtkclient/Library/pltools.py:33-47](), [mtkclient/Library/Hardware/hwcrypto_sej.py:188-196](), [mtkclient/Library/realtime.py:79-80]()

### Custom RPMB Commands
RPMB access often uses custom DA extensions:
- `read_rpmb`: Read RPMB data using `mtk.daloader.read_rpmb`. [mtkclient/Library/realtime.py:79-80]()
- `generate_keys`: Triggers key derivation via `mtk.daloader.keys()`. [mtkclient/Library/realtime.py:82-83]()

**Sources:** [mtkclient/Library/realtime.py:79-83]()

---

## Hardware Cryptography (SEJ / HACC)

### The SEJ Class

The `Sej` class in `hwcrypto_sej.py` interfaces with the "Security Engine for JTAG" (also known as HACC). It manages registers to perform hardware-accelerated AES operations.

### Register Mapping
The `HaccReg` class abstracts register access using the `sej_base` address from the device configuration.

| Register Name | Offset | Purpose |
|---------------|--------|---------|
| `HACC_AKEY0-7`| 0x0020 | Hardware Key Registers |
| `HACC_ASRC0-3`| 0x0010 | Source Data Registers |
| `HACC_AOUT0-3`| 0x0050 | Output Data Registers |
| `HACC_CON`    | 0x0000 | Control (Enc/Dec, AES mode) |

**Sources:** [mtkclient/Library/Hardware/hwcrypto_sej.py:61-99](), [mtkclient/Library/Hardware/hwcrypto_sej.py:102-126]()

### Implementation of `sej_sec_cfg_hw`
This function is critical for bootloader unlocking. It performs a hardware-wrapped AES operation where the key is never exposed to the CPU.

**Sources:** [mtkclient/Library/Hardware/hwcrypto_sej.py:17-25](), [mtkclient/Library/Hardware/hwcrypto_sej.py:390-410]()

---

## IMEI and NVRAM Operations

### NVRAM Item Encryption
`mtkclient` can decrypt NVRAM items (like those containing IMEIs) using either software keys or the hardware SEJ engine. The `SecCfgV4` class handles the detection of the encryption attribute (SW vs HW) [mtkclient/Library/Hardware/seccfg.py:67-118]().

### Key Generation (`generatekeys`)
The `--generatekeys` argument triggers the derivation of hardware keys which are then stored for future use. This is handled by `RealTimeHandler` and `MTKFileHandler` extensions.

**Sources:** [mtk.py:66](), [mtkclient/Library/realtime.py:82-83](), [mtkclient/Library/Hardware/seccfg.py:82-104]()

---

## Memory and Register Operations (Peek/Poke)

The `da` subcommand provides `peek` and `poke` for direct hardware interaction via the loaded Download Agent.

| Command | Function | Data Flow |
|---------|----------|-----------|
| `peek` | Read Memory | `DA` -> `USB` -> `mtkclient` |
| `poke` | Write Memory | `mtkclient` -> `USB` -> `DA` |

These operations are often used to read eFuses manually or to modify hardware registers in real-time.

**Sources:** [mtk.py:42](), [mtkclient/Library/DA/mtk_da_handler.py:70-82]()

---

## Security Exploit Integration

Security operations often require an initial exploit to bypass Bootrom (BROM) protection (SBC/DAA). The `PLTools` class manages the lifecycle of these exploits (Kamakiri, Amonet, Carbonara) before security commands can be issued.

```mermaid
graph TD
    subgraph "Exploit Selection"
        PTYPE["mtk_config.ptype"]
        K1["Kamakiri (mtkclient/Library/Exploit/kamakiri.py)"]
        K2["Kamakiri2 (mtkclient/Library/Exploit/kamakiri2.py)"]
        AM["Amonet (mtkclient/Library/Exploit/amonet.py)"]
    end

    subgraph "PLTools Lifecycle"
        INIT["PLTools.__init__ (mtkclient/Library/pltools.py)"]
        RUN["runpayload()"]
        CRASH["crash()"]
    end

    PTYPE --> INIT
    INIT --> K1
    INIT --> K2
    INIT --> AM
    RUN --> |"Inject DA"| SecurityOps["Security Subcommands Available"]
```

**Sources:** [mtkclient/Library/pltools.py:49-59](), [mtkclient/Library/pltools.py:70-84](), [mtk.py:85-90]()

---

# Page: Device Modes and Basic Operations

# Device Modes and Basic Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk.py](mtk.py)
- [mtk_iot_api.py](mtk_iot_api.py)
- [mtkclient/Library/Connection/usblib.py](mtkclient/Library/Connection/usblib.py)
- [mtkclient/Library/Port.py](mtkclient/Library/Port.py)
- [mtkclient/Library/mtk_preloader.py](mtkclient/Library/mtk_preloader.py)

</details>



This page describes the different operational modes that MTK devices can enter (BROM, Preloader, Meta), how the client detects and connects to these modes, and basic device operations such as reset, logging, and configuration retrieval.

---

## Device Operational Modes

MTK devices support three primary operational modes that determine which command sets are available and how the device can be accessed.

### BROM Mode (Boot ROM Mode)

BROM mode is the most fundamental operating mode where the device executes code directly from the masked Boot ROM chip. This mode is entered when:

- The device cannot find a valid bootloader/preloader.
- The device is forced into download mode via hardware pins.
- An exploit crashes the preloader back to BROM.

In BROM mode, the device:
- Has no DRAM initialized (on some chips).
- Provides basic memory read/write commands.
- Allows uploading and executing Download Agent (DA) code.
- Enforces hardware security features (SBC, SLA, DAA if enabled).
- Responds to BROM-specific command set.

**Detection**: The `get_blver()` command returns the same value as the command byte (`0xFE`), indicating BROM mode [mtkclient/Library/mtk_preloader.py:661-670](). The `config.is_brom` flag is set to `True`.

**Key Commands Available in BROM Mode**:

| Command | Value | Purpose |
|---------|-------|---------|
| `GET_HW_CODE` | `0xFD` | Read hardware code to identify chip [mtkclient/Library/mtk_preloader.py:119]() |
| `GET_HW_SW_VER` | `0xFC` | Read hardware/software version [mtkclient/Library/mtk_preloader.py:118]() |
| `GET_ME_ID` | `0xE1` | Read device MEID [mtkclient/Library/mtk_preloader.py:107]() |
| `GET_SOC_ID` | `0xE7` | Read SoC ID [mtkclient/Library/mtk_preloader.py:113]() |
| `GET_TARGET_CONFIG` | `0xD8` | Read security configuration (SBC/SLA/DAA) [mtkclient/Library/mtk_preloader.py:97]() |
| `READ16`/`READ32` | `0xD0`/`0xD1` | Read memory (16-bit/32-bit) [mtkclient/Library/mtk_preloader.py:89-90]() |
| `WRITE16`/`WRITE32` | `0xD2`/`0xD4` | Write memory (16-bit/32-bit) [mtkclient/Library/mtk_preloader.py:91-93]() |
| `SEND_DA` | `0xD7` | Upload Download Agent code [mtkclient/Library/mtk_preloader.py:96]() |
| `JUMP_DA`/`JUMP_DA64` | `0xD5`/`0xDE` | Execute uploaded DA code [mtkclient/Library/mtk_preloader.py:94-103]() |
| `SLA` | `0xE3` | SLA authentication challenge/response [mtkclient/Library/mtk_preloader.py:109]() |

Sources: [mtkclient/Library/mtk_preloader.py:52-121](), [mtkclient/Library/mtk_preloader.py:661-670]()

### Preloader Mode

Preloader mode occurs when the device has successfully loaded the preloader (first-stage bootloader) but has not yet jumped to the main bootloader. The preloader:

- Initializes DRAM.
- Provides a more advanced command set than BROM.
- May have additional security checks.
- Can jump to Download Agent or main bootloader.

Preloader mode supports the same command set as BROM mode plus additional commands for partition operations (e.g., `SEND_PARTITION_DATA` `0x70`) [mtkclient/Library/mtk_preloader.py:54-55]().

**Detection**: The `get_blver()` command returns a value different from `0xFE`, indicating the device is not in pure BROM mode [mtkclient/Library/mtk_preloader.py:661-670]().

Sources: [mtkclient/Library/mtk_preloader.py:661-670]()

### Meta Mode

Meta mode is a special factory/diagnostic mode that provides access to hardware testing functions. There are multiple meta modes:

| Meta Mode | Description |
|-----------|-------------|
| `OFF` | Exit meta mode |
| `USB` | Meta mode via USB |
| `UART` | Meta mode via UART |
| `FASTBOOT` | Boot to fastboot mode |

Meta mode can be entered via the `reset` command with meta mode flags or the `meta` CLI command [mtk.py:31-32]().

Sources: [mtk.py:31-32](), [mtkclient/Library/mtk_main.py:10]()

---

## Device Mode State Diagram

```mermaid
stateDiagram-v2
    [*] --> "PowerOff"
    
    "PowerOff" --> "BROM_Mode": "Power on with download pins shorted"
    "PowerOff" --> "BROM_Mode": "Boot failure (no preloader)"
    "PowerOff" --> "Preloader_Mode": "Normal boot with valid preloader"
    
    "BROM_Mode" --> "Preloader_Mode": "Load preloader from flash"
    
    "Preloader_Mode" --> "BROM_Mode": "Crash exploit (kamakiri, etc.)"
    
    "BROM_Mode" --> "DA_Mode": "SEND_DA (0xD7) + JUMP_DA (0xD5)"
    "Preloader_Mode" --> "DA_Mode": "SEND_DA (0xD7) + JUMP_DA (0xD5)"
    
    "BROM_Mode" --> "Meta_Mode": "reset() with metamode param"
    "Preloader_Mode" --> "Meta_Mode": "reset() with metamode param"
    
    "Meta_Mode" --> "Fastboot": "metamode=FASTBOOT"
    "Meta_Mode" --> "USB_Meta": "metamode=USB"
    "Meta_Mode" --> "UART_Meta": "metamode=UART"
    
    "DA_Mode" --> [*]: "Device operations complete"
    "Meta_Mode" --> [*]: "Exit meta mode"
    
    note right of "BROM_Mode"
        "is_brom = True"
        "Cmd: GET_HW_CODE (0xFD)"
        "Cmd: GET_BL_VER (0xFE)"
    end note
    
    note right of "Preloader_Mode"
        "is_brom = False"
        "Cmd: JUMP_TO_PARTITION (0x71)"
        "Cmd: SEND_PARTITION_DATA (0x70)"
    end note
```

Sources: [mtkclient/Library/mtk_preloader.py:142-342](), [mtkclient/Library/mtk_preloader.py:661-670]()

---

## Device Detection and Initialization

The device detection and initialization process determines the chip type, security configuration, and operational mode. This is implemented in the `Preloader.init()` method [mtkclient/Library/mtk_preloader.py:142]().

### Initialization Flow

```mermaid
flowchart TD
    Start["Preloader.init() called"]
    
    Start --> WaitConnect["Wait for PreLoader VCOM\nport.handshake() or\nport.serial_handshake()"]
    
    WaitConnect --> HandshakeOK{"Handshake\nsuccessful?"}
    HandshakeOK -->|No| Retry["Retry up to 1000 times"]
    Retry --> WaitConnect
    HandshakeOK -->|Yes| SendGetHWCode
    
    SendGetHWCode["Send GET_HW_CODE (0xFD)\necho(Cmd.GET_HW_CODE)"]
    SendGetHWCode --> ReadHWCode{"Read response\nrdword()"}
    
    ReadHWCode -->|"Valid response"| RegularMode["Regular Mode:\nhwcode = (val >> 16) & 0xFFFF\nhwver = val & 0xFFFF"]
    ReadHWCode -->|"None/IoT"| IoTMode["IoT Mode:\nhwcode from 0x80000008\nhwver from 0x80000000\nconfig.iot = True"]
    
    RegularMode --> InitHWCode
    IoTMode --> InitHWCode
    
    InitHWCode["config.init_hwcode(hwcode)\nLookup chip in hwconfig"]
    
    InitHWCode --> DisableWDT{"skipwdt?"}
    DisableWDT -->|No| CallWDT["setreg_disablewatchdogtimer()"]
    DisableWDT -->|Yes| GetTargetConfig
    CallWDT --> GetTargetConfig
    
    GetTargetConfig["get_target_config()\nRead SBC/SLA/DAA flags"]
    
    GetTargetConfig --> GetBLVer["get_blver()\nDetect BROM vs Preloader"]
    
    GetBLVer --> GetMEID["get_meid()\nRead device MEID"]
    
    GetMEID --> InitComplete["Initialization Complete"]
```

Sources: [mtkclient/Library/mtk_preloader.py:142-342]()

### Hardware Code Detection

The hardware code (`hwcode`) is a 16-bit value that uniquely identifies the MTK chip model.

**Regular Mode Detection**:
1. Send `GET_HW_CODE` (`0xFD`).
2. Read 32-bit response via `rdword()` [mtkclient/Library/mtk_preloader.py:179]().
3. `hwcode = (val >> 16) & 0xFFFF` [mtkclient/Library/mtk_preloader.py:188]().
4. `hwver = val & 0xFFFF` [mtkclient/Library/mtk_preloader.py:189]().

**IoT Mode Detection** (MT6261/MT2503):
1. If `GET_HW_CODE` returns `None` or `config.iot` is set [mtkclient/Library/mtk_preloader.py:180]().
2. Read `hwver` from `0x80000000` using `read_a2()` [mtkclient/Library/mtk_preloader.py:181]().
3. Read `hwcode` from `0x80000008` using `read_a2()` [mtkclient/Library/mtk_preloader.py:182]().

Sources: [mtkclient/Library/mtk_preloader.py:174-190]()

### Watchdog Timer Handling

The watchdog timer must be disabled to prevent reboots during long operations. The `setreg_disablewatchdogtimer()` method handles this [mtkclient/Library/mtk_preloader.py:529]().

| Chip Family | Watchdog Address | Value |
|-------------|------------------|-------|
| MT6575/77 | `config.chipconfig.watchdog` | `0x22000000` (16-bit) [mtkclient/Library/mtk_preloader.py:560]() |
| MT6592 | `config.chipconfig.watchdog + 0x500` | `0x22000000` (32-bit) [mtkclient/Library/mtk_preloader.py:545]() |
| IoT (MT2503) | `0xA0030000` | `0x2200` (16-bit) [mtkclient/Library/mtk_preloader.py:540]() |

Sources: [mtkclient/Library/mtk_preloader.py:529-652]()

---

## Target Configuration

Retrieved via `GET_TARGET_CONFIG` (`0xD8`) [mtkclient/Library/mtk_preloader.py:672]().

### Configuration Flags

The `get_target_config()` method returns a dictionary of security states:
- `sbc`: Secure Boot Control [mtkclient/Library/mtk_preloader.py:692]().
- `sla`: Security Lifecycle Assurance [mtkclient/Library/mtk_preloader.py:693]().
- `daa`: Download Agent Authentication [mtkclient/Library/mtk_preloader.py:694]().
- `cert`: Root certificate required [mtkclient/Library/mtk_preloader.py:697]().

Sources: [mtkclient/Library/mtk_preloader.py:672-703]()

---

## Basic Device Operations

### Reset Operations

#### Reset to BROM Mode
The `reset_to_brom()` method configures the device to enter BROM mode on the next reboot by writing magic values to registers [mtkclient/Library/mtk_preloader.py:454]().
- `USBDL_MAGIC = 0x444C0000` [mtkclient/Library/mtk_preloader.py:22]().
- `USBDL_BIT_EN = 0x00000001` [mtkclient/Library/mtk_preloader.py:18]().

Sources: [mtkclient/Library/mtk_preloader.py:454-479]()

### Device Logs

Logs are retrieved using specific commands:
- **Legacy BROM Log**: Command `BROM_DEBUGLOG` (`0xDD`) [mtkclient/Library/mtk_preloader.py:857]().
- **New BROM Log**: Command `GET_BROM_LOG_NEW` (`0xDF`) [mtkclient/Library/mtk_preloader.py:866]().

Sources: [mtkclient/Library/mtk_preloader.py:857-875]()

---

## Connection and Handshake

The `Port` class manages the physical connection via `UsbClass` or `SerialClass` [mtkclient/Library/Port.py:31-34]().

### Handshake Protocol
The handshake pattern `b"\xa0\x0a\x50\x05"` is sent to the device [mtkclient/Library/Port.py:136](). The device echoes the bitwise NOT of each byte (e.g., `0xA0` -> `0x5F`) [mtkclient/Library/Port.py:153-154]().

```mermaid
sequenceDiagram
    participant PC as "PC (mtkclient)"
    participant DEV as "MTK Device"
    
    PC->>DEV: "Write 0xA0"
    DEV->>PC: "Read 0x5F"
    PC->>DEV: "Write 0x0A"
    DEV->>PC: "Read 0xF5"
    PC->>DEV: "Write 0x50"
    DEV->>PC: "Read 0xAF"
    PC->>DEV: "Write 0x05"
    DEV->>PC: "Read 0xFA"
    Note over PC,DEV: "Handshake Successful"
```

Sources: [mtkclient/Library/Port.py:128-173]()

---

## Code Entity Reference Map

This diagram associates system names with code entities for easy navigation.

```mermaid
graph TB
    subgraph "Communication"
        USB["UsbClass (mtkclient/Library/Connection/usblib.py)"]
        Ser["SerialClass (mtkclient/Library/Connection/seriallib.py)"]
        P["Port class (mtkclient/Library/Port.py)"]
    end
    
    subgraph "Logic"
        PL["Preloader class (mtkclient/Library/mtk_preloader.py)"]
        Main["Main class (mtkclient/Library/mtk_main.py)"]
    end
    
    subgraph "Functions"
        P_HS["Port.run_handshake()"]
        PL_Init["Preloader.init()"]
        PL_GTC["Preloader.get_target_config()"]
        PL_RTB["Preloader.reset_to_brom()"]
    end
    
    Main --> PL
    PL --> P
    P --> USB
    P --> Ser
    
    PL_Init -- "Handshake" --> P_HS
    PL_Init -- "Security" --> PL_GTC
    PL_RTB -- "Reboot" --> P
```

Sources: [mtkclient/Library/Port.py:15-42](), [mtkclient/Library/mtk_preloader.py:39-123](), [mtkclient/Library/Connection/usblib.py:97-131]()

---

# Page: Exploitation and Payload Execution

# Exploitation and Payload Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk.py](mtk.py)
- [mtkclient/Library/Exploit/heapbait.py](mtkclient/Library/Exploit/heapbait.py)
- [mtkclient/Library/exploit_handler.py](mtkclient/Library/exploit_handler.py)
- [mtkclient/payloads/heapbait_arm.bin](mtkclient/payloads/heapbait_arm.bin)
- [mtkclient/payloads/heapbait_arm64.bin](mtkclient/payloads/heapbait_arm64.bin)

</details>



This page documents the exploitation capabilities and payload execution features of `mtkclient`. These operations enable bypassing security protections (SBC, SLA, DAA), dumping protected memory regions (BROM, SRAM, preloader), and executing custom payloads on MediaTek devices.

**Scope**: This page covers command-line exploitation operations available through `mtk.py`. For information about the underlying exploit framework architecture and security bypass mechanisms, see [Security and Exploit Framework](#4.6).

## Overview

MTKClient provides several exploitation techniques to interact with secured MediaTek devices. The primary interface for these operations is defined in the `Exploitation` base class [mtkclient/Library/exploit_handler.py:13-49](), which provides the foundation for specific exploit implementations like `Heapbait` [mtkclient/Library/Exploit/heapbait.py:98-122]().

| Exploit Type | Target Mode | Primary Use Case | Command |
|-------------|-------------|------------------|---------|
| **Kamakiri** | BROM | USB control handler vulnerability | `payload`, `dumpbrom`, `stage` |
| **Amonet** | BROM | GCPU crypto engine vulnerability | `payload --ptype=amonet` |
| **Carbonara** | DA/Preloader | DA binary patching | `payload --ptype=carbonara` |
| **Heapbait** | DA/XFlash | Heap-based DA exploitation | `payload --ptype=heapbait` |

Sources: [mtk.py:34-48](), [mtk.py:81-95](), [mtkclient/Library/exploit_handler.py:13-49]()

## Exploit Workflow and Data Flow

The `Exploitation` class manages the interaction between the device's security configuration and the payload delivery mechanism. It uses `HwCrypto` to handle hardware-specific cryptographic requirements during exploitation [mtkclient/Library/exploit_handler.py:28-44]().

### Code Entity Relationship Diagram

This diagram maps the natural language exploitation steps to the specific code entities and functions responsible for the execution.

```mermaid
graph TD
    subgraph "CLI Entry (mtk.py)"
        CMD_PAYLOAD["'payload' command"]
        CMD_BRUTE["'brute' command"]
        CMD_STAGE["'stage' command"]
    end

    subgraph "Exploit Logic (exploit_handler.py)"
        Exploitation["class Exploitation"]
        FIX_PAYLOAD["fix_payload()"]
        DA_PAYLOAD["da_payload()"]
        RUN_PAYLOAD["runpayload()"]
    end

    subgraph "Hardware Integration"
        HwCrypto["class HwCrypto"]
        ChipConfig["mtk.config.chipconfig"]
    end

    CMD_PAYLOAD --> DA_PAYLOAD
    CMD_STAGE --> DA_PAYLOAD
    DA_PAYLOAD --> FIX_PAYLOAD
    FIX_PAYLOAD --> ChipConfig
    DA_PAYLOAD --> HwCrypto
    RUN_PAYLOAD --> DA_PAYLOAD
```

Sources: [mtk.py:34-48](), [mtkclient/Library/exploit_handler.py:13-142]()

## Memory Dumping Operations

### BROM and SRAM Dumping
The `dumpbrom` and `dumpsram` commands attempt to extract protected memory regions. These functions are declared in the `Exploitation` interface [mtkclient/Library/exploit_handler.py:120-121]() and implemented by specific exploit modules.

**Command Syntax**:
```bash
python mtk.py dumpbrom [--ptype=EXPLOIT_TYPE] [--filename=OUTPUT_FILE]
python mtk.py dumpsram [--filename=OUTPUT_FILE]
```

Sources: [mtk.py:34-35](), [mtkclient/Library/exploit_handler.py:120-121]()

### Preloader Dump
The `dumppreloader` command extracts the preloader binary. The `Exploitation` class defines the `dump_preloader` method to handle this [mtkclient/Library/exploit_handler.py:117-118]().

Sources: [mtk.py:36](), [mtkclient/Library/exploit_handler.py:117-118]()

## Custom Payload Execution

### Generic Payload Command
The `payload` command executes custom binaries to bypass security or boot into specific modes. The `da_payload` function [mtkclient/Library/exploit_handler.py:76-109]() determines if the payload should be sent via an exploit (if security is enabled) or via an insecure DA upload.

**Security Detection Logic**:
`da_payload` checks for `sla`, `daa`, or `sbc` flags in the `target_config` [mtkclient/Library/exploit_handler.py:77-79](). If security is present, it invokes the `exploit()` method [mtkclient/Library/exploit_handler.py:90]().

### Payload Preparation
Before execution, payloads are processed by `fix_payload()` [mtkclient/Library/exploit_handler.py:50-62](). This function:
1. Patches the watchdog address if the default `0x10007000` is found [mtkclient/Library/exploit_handler.py:54-55]().
2. Patches the UART address if the default `0x11002000` is found [mtkclient/Library/exploit_handler.py:56-57]().
3. Appends a signature padding (0x100 bytes) if `da=True` [mtkclient/Library/exploit_handler.py:60-61]().

Sources: [mtkclient/Library/exploit_handler.py:50-109]()

## Advanced Exploitation: Heapbait and Hakujoudai

The `Heapbait` exploit targets the 2nd-stage Download Agent (DA2) memory management [mtkclient/Library/Exploit/heapbait.py:98-110](). It utilizes a payload named `hakujoudai` (heapb8 payload) [mtkclient/payloads/heapbait_arm.bin:105]().

### Heapbait Implementation Flow

The `Heapbait` class performs automated binary analysis on the loaded DA2 to find exploitation primitives.

```mermaid
sequenceDiagram
    participant HB as "Heapbait Class"
    participant AT as "ArchTools (Arm/Aarch64)"
    participant DA2 as "DA2 Binary Buffer"

    HB->>AT: find_string_xref("\n***Enter 2nd-DA.***\n")
    AT->>DA2: Scan for log string
    HB->>AT: get_previous_bl_from_off()
    Note over HB,AT: Locate heap_init() call
    HB->>HB: parse_heap_init()
    HB->>AT: resolve_register_value()
    Note over HB: Extract heap_base and heap_size
    HB->>HB: find_dpc_address()
    Note over HB: Locate DPC Protocol handler
```

Sources: [mtkclient/Library/Exploit/heapbait.py:123-189](), [mtkclient/Library/Exploit/heapbait.py:102-104]()

### Heap Parameters
Exploitation requires precise memory offsets, managed via `HeapParams` [mtkclient/Library/Exploit/heapbait.py:12-18]():
- `heap_base`: The start of the DA heap.
- `heap_size`: The total size of the heap.
- `dpc_addr`: The address of the DPC (Data Protocol Control) call handler.
- `is_arm64`: Architecture flag used to select `heapbait_arm64.bin` [mtkclient/payloads/heapbait_arm64.bin:1-16]() or `heapbait_arm.bin` [mtkclient/payloads/heapbait_arm.bin:1-107]() based on the DA2 entry point [mtkclient/Library/Exploit/heapbait.py:105-116]().

Sources: [mtkclient/Library/Exploit/heapbait.py:12-18](), [mtkclient/Library/Exploit/heapbait.py:113-116](), [mtkclient/Library/Exploit/heapbait.py:105-109]()

## Stage2 Payload Operations

Stage2 operations allow running complex code after the initial exploit has gained execution.

### BROM Stage2 (`stage`)
The `stage` command runs a stage2 payload via BROM mode using the `kamakiri` exploit [mtk.py:43]().

### Preloader Stage2 (`plstage`)
The `plstage` command runs a stage2 payload via preloader mode using standard `send_da` protocols [mtk.py:44]().

Sources: [mtk.py:43-44]()

## Crash and Reset Operations

The `crash()` function [mtkclient/Library/exploit_handler.py:146-173]() provides multiple modes to force a device into an exploitable state:
- **Mode 0**: Sends a malformed DA header via `send_da(0, 0x100, 0x100, b'\x00' * 0x100)` [mtkclient/Library/exploit_handler.py:150]().
- **Mode 1**: Performs an invalid 32-bit read via `read32(0, 0x100)` [mtkclient/Library/exploit_handler.py:152]().
- **Mode 2**: Jumps to a null/invalid address [mtkclient/Library/exploit_handler.py:153-156]().
- **Mode 3**: Triggers a hardware reset to BROM via `reset_to_brom(en=True)` [mtkclient/Library/exploit_handler.py:158]().

Sources: [mtk.py:38](), [mtkclient/Library/exploit_handler.py:146-173]()

## Command Reference Table

| CLI Flag | Description | Code Reference |
| :--- | :--- | :--- |
| `--ptype` | Exploit type (amonet, kamakiri, carbonara) | [mtk.py:85]() |
| `--var1` | Kamakiri specific variant value | [mtk.py:86]() |
| `--uart_addr` | Override UART base address | [mtk.py:87]() |
| `--da_addr` | Override DA payload load address | [mtk.py:88]() |
| `--brom_addr` | Override BROM payload load address | [mtk.py:89]() |
| `--mode` | Crash mode (0=dasend1, 1=dasend2, 2=daread) | [mtk.py:90]() |

Sources: [mtk.py:81-91]()

---

# Page: Scripting and Automation

# Scripting and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk.py](mtk.py)
- [mtkclient/Library/mtk_main.py](mtkclient/Library/mtk_main.py)

</details>



This document covers the scripting and automation capabilities in `mtkclient`, enabling users to execute multiple commands in sequence without manual intervention. This includes script file execution, inline multi-command execution, and architectural details of the command dispatch system.

## Overview

MTKClient provides two primary mechanisms for automation:

1.  **Script File Execution**: Running a sequence of commands from a text file using the `script` command [[mtk.py:46]]().
2.  **Multi-Command Execution**: Running multiple commands inline using the `multi` command with a semicolon-separated list [[mtk.py:47]]().

These mechanisms allow for the automation of complex workflows such as device rooting, full flash backups, and security configuration changes without repeated manual entry of the `mtk.py` prefix.

**Sources:** [mtk.py:46-47](), [mtk.py:14-49]()

## Command Execution Methods

### Script File Execution
The `script` command reads a text file where each line contains a command (excluding the `python mtk.py` part).

```shell
python mtk.py script examples/run.example
```
**Sources:** [mtk.py:46](), [mtk.py:202-203]()

### Multi-Command Inline Execution
The `multi` command allows chaining commands in a single string, separated by semicolons.

```shell
python mtk.py multi "printgpt;r boot boot.img;reset"
```
**Sources:** [mtk.py:47](), [mtk.py:204-205]()

## Command Flow Architecture

The `mtk.py` entry point initializes an `argparse` parser that maps user input to the `Main` class in `mtkclient.Library.mtk_main`.

**Diagram: Script and Multi-Command Processing Flow**

```mermaid
graph TB
    User["User Invocation"]
    
    subgraph "mtk.py Entry Point"
        Parser["argparse.ArgumentParser"]
        Subparsers["subparsers (script, multi, r, w, etc.)"]
    end

    subgraph "mtkclient.Library.mtk_main.Main"
        MainInit["Main(args)"]
        RunCmd["run_command(cmd, args)"]
    end
    
    subgraph "Command Dispatch"
        ScriptHandler["'script' logic: Read file lines"]
        MultiHandler["'multi' logic: Split by ';'"]
        DirectHandler["Direct Command Handler"]
    end
    
    User --> Parser
    Parser --> Subparsers
    Subparsers --> MainInit
    
    MainInit --> RunCmd
    
    RunCmd -- "cmd == 'script'" --> ScriptHandler
    RunCmd -- "cmd == 'multi'" --> MultiHandler
    RunCmd -- "other" --> DirectHandler
    
    ScriptHandler -- "per line" --> RunCmd
    MultiHandler -- "per segment" --> RunCmd
    
    DirectHandler --> DA_Ops["DA Operations"]
    DirectHandler --> Flash_Ops["Flash/GPT Operations"]
    DirectHandler --> Payload_Ops["Exploit/Payload Operations"]
```
**Sources:** [mtk.py:10](), [mtk.py:131-153](), [mtkclient/Library/mtk_main.py:180-185]()

### Implementation Detail
The `Main` class (imported from `mtkclient.Library.mtk_main`) is responsible for the actual execution. When `script` or `multi` is invoked, the internal logic iterates through the provided commands and recursively calls the command processor for each entry. The `ArgHandler` class is used to populate the `MtkConfig` from the arguments provided [[mtkclient/Library/mtk_main.py:24-27]]().

## Script File Structure

Script files follow a simple line-based format. Each line represents a command as it would appear in the `subparsers` definition of `mtk.py`.

### Command Syntax Mapping

**Diagram: Natural Language to Code Entity Mapping**

| CLI Command String | `mtk.py` Subparser Name | Internal Help Description |
| :--- | :--- | :--- |
| `printgpt` | `printgpt` | "Print GPT Table information" [[mtk.py:15]]() |
| `r boot boot.img` | `r` | "Read flash to filename" [[mtk.py:17]]() |
| `da seccfg unlock` | `da` | "Run da xflash/legacy special commands" [[mtk.py:45]]() |
| `reset` | `reset` | "Send mtk reset command" [[mtk.py:31]]() |

**Sources:** [mtk.py:14-49](), [mtk.py:140-153]()

## Common Automation Patterns

### Bootloader Unlock and Wipe
A common automation sequence involves erasing user data and unlocking the security configuration.

**Multi-command example:**
```shell
python mtk.py multi "e metadata,userdata,md_udc;da seccfg unlock;reset"
```
**Sources:** [mtk.py:27](), [mtk.py:45](), [mtk.py:31]()

### Rooting Workflow
The documentation outlines a multi-step rooting process that can be partially automated via scripts:

1.  **Backup**: `r boot,vbmeta boot.img,vbmeta.img` [[mtk.py:157-158]]()
2.  **Reset**: `reset` [[mtk.py:31]]()
3.  **Unlock & Patch**:
    *   `da vbmeta 3` (Disable verity/verification) [[mtk.py:45]]()
    *   `w boot boot.patched` [[mtk.py:163-164]]()
    *   `reset` [[mtk.py:31]]()

**Sources:** [mtk.py:155-165](), [mtk.py:45]()

## Command Execution Context

Automation commands inherit the global connection settings defined in the `Connection & Interface` argument group of `mtk.py`.

**Diagram: Execution Context and Dependencies**

```mermaid
graph TD
    subgraph "Global Arguments (mtk.py)"
        G1["--vid / --pid"]
        G2["--serialport"]
        G3["--loader / --preloader"]
        G4["--stock"]
    end

    subgraph "Automation Handlers"
        Script["script command"]
        Multi["multi command"]
    end

    subgraph "Device Communication Layer"
        Handshake["BROM/Preloader Handshake"]
        DA_Load["DA Loading (if not --stock)"]
    end

    G1 & G2 & G3 & G4 --> Script & Multi
    Script & Multi --> Handshake
    Handshake --> DA_Load
```
**Sources:** [mtk.py:54-70](), [mtk.py:81-95](), [mtkclient/Library/mtk_main.py:24-50]()

### Mode Persistence
When running multiple commands via `multi` or `script`, the tool attempts to maintain the connection to the device. However, certain commands like `reset` [[mtk.py:31]]() will terminate the session as the hardware reboots. The `ArgHandler` manages whether to reconnect between operations based on the `--noreconnect` flag [[mtkclient/Library/mtk_main.py:52-57]]().

## Performance and Best Practices

1.  **Batching Partitions**: Instead of multiple `r` commands, use comma-separated names to read multiple partitions in one session: `r boot,recovery,system boot.img,rec.img,sys.img` [[mtk.py:157-158]]().
2.  **Using `--stock`**: For devices with signed loaders where exploits are not needed, use the `--stock` flag to skip exploit attempts [[mtk.py:61]]().
3.  **Logging**: When automating, use `--logchannel="USB"` or `--loglevel` to capture detailed execution logs for troubleshooting [[mtk.py:63-64]](). This is initialized in the `ArgHandler` [[mtkclient/Library/mtk_main.py:64-69]]().

**Sources:** [mtk.py:54-70](), [mtkclient/Library/mtk_main.py:24-69]()

---

# Page: Graphical User Interface

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk_gui.py](mtk_gui.py)
- [mtkclient/gui/collapsible_splitter.py](mtkclient/gui/collapsible_splitter.py)
- [mtkclient/gui/connect_info.py](mtkclient/gui/connect_info.py)
- [mtkclient/gui/main_gui.py](mtkclient/gui/main_gui.py)
- [mtkclient/gui/main_gui.ui](mtkclient/gui/main_gui.ui)
- [mtkclient/gui/readFlashPartitions.py](mtkclient/gui/readFlashPartitions.py)
- [mtkclient/gui/themes.py](mtkclient/gui/themes.py)
- [mtkclient/gui/toolkit.py](mtkclient/gui/toolkit.py)
- [mtkclient/gui/toolsMenu.py](mtkclient/gui/toolsMenu.py)

</details>



## Purpose and Scope

The MTKClient Graphical User Interface (GUI) provides a user-friendly alternative to the command-line interface for performing flash operations, partition management, bootloader unlocking, and key generation on MediaTek devices. Built with PySide6/Qt6, the GUI application handles device connection, real-time progress tracking, and logging through an event-driven architecture.

This page documents the complete GUI application implemented in [mtk_gui.py:1-211](). For command-line operations, see page 2. For underlying DA protocol details, see page 4.4.

**Sources:** [mtk_gui.py:1-211]()

---

## Application Architecture

The GUI application consists of four major components that work together through Qt's signal/slot mechanism to provide a responsive, thread-safe interface:

```mermaid
graph TB
    subgraph "Application Layer"
        Main["main()<br/>[mtk_gui.py:1-41]"]
        App["QApplication<br/>PySide6 Event Loop"]
    end
    
    subgraph "UI Layer"
        MainWindow["MainWindow<br/>[mtk_gui.py:234-635]"]
        UiMainWindow["Ui_MainWindow<br/>[mtkclient/gui/main_gui.py:29-850]"]
        Dialogs["SerialPortDialog<br/>[mtk_gui.py:51-147]"]
    end
    
    subgraph "Backend Layer"
        DevHandler["DeviceHandler<br/>[mtk_gui.py:148-171]"]
        DaHandler["DaHandler<br/>[mtkclient/Library/DA/mtk_da_handler.py:4]"]
        MtkClass["Mtk<br/>[mtkclient/Library/mtk_class.py:17]"]
    end
    
    subgraph "Operation Windows"
        ReadFlash["ReadFlashWindow<br/>[mtkclient/gui/readFlashPartitions.py:10]"]
        WriteFlash["WriteFlashWindow<br/>[mtkclient/gui/writeFlashPartitions.py:1]"]
        EraseFlash["EraseFlashWindow<br/>[mtkclient/gui/eraseFlashPartitions.py:1]"]
        ToolsMenu["generateKeysMenu<br/>UnlockMenu<br/>[mtkclient/gui/toolsMenu.py:12-51]"]
    end
    
    subgraph "Threading"
        AsyncThread["asyncThread<br/>[mtkclient/gui/toolkit.py:103-122]"]
        GetDevInfo["getDevInfo()<br/>[mtk_gui.py:173-211]"]
    end
    
    Main --> App
    Main --> MainWindow
    Main --> DevHandler
    Main --> AsyncThread
    
    App --> MainWindow
    
    MainWindow --> UiMainWindow
    MainWindow --> Dialogs
    MainWindow --> ReadFlash
    MainWindow --> WriteFlash
    MainWindow --> EraseFlash
    MainWindow --> ToolsMenu
    
    DevHandler --> DaHandler
    DaHandler --> MtkClass
    
    AsyncThread --> GetDevInfo
    GetDevInfo --> DevHandler
    
    ReadFlash -.Signals.-> MainWindow
    WriteFlash -.Signals.-> MainWindow
    EraseFlash -.Signals.-> MainWindow
    ToolsMenu -.Signals.-> MainWindow
    
    DevHandler -.Signals.-> MainWindow
    AsyncThread -.Signals.-> MainWindow
```

**Sources:** [mtk_gui.py:1-211](), [mtkclient/gui/toolkit.py:103-122](), [mtkclient/gui/toolsMenu.py:12-108]()

---

## MainWindow Class

The `MainWindow` class ([mtk_gui.py:234-635]()) extends `QMainWindow` and serves as the primary container for the GUI application. It manages the UI state, coordinates between operation windows, and handles device connection status.

### Initialization and Structure

```mermaid
graph TB
    subgraph "MainWindow Components"
        UI["self.ui: Ui_MainWindow<br/>[mtkclient/gui/main_gui.py:29]"]
        FDialog["self.fdialog: FDialog<br/>[mtkclient/gui/toolkit.py:124]"]
        TimeEst["self.timeEst: TimeEstim<br/>[mtkclient/gui/toolkit.py:12]"]
        TimeEstTotal["self.timeEstTotal: TimeEstim<br/>[mtkclient/gui/toolkit.py:12]"]
        Status["self.Status: dict<br/>Progress tracking state"]
    end
    
    subgraph "Operation Windows"
        ReadFlashWin["self.readflash: ReadFlashWindow"]
        WriteFlashWin["self.writeflash: WriteFlashWindow"]
        EraseFlashWin["self.eraseflash: EraseFlashWindow"]
        GenKeys["self.genkeys: generateKeysMenu"]
        Unlock["self.unlock: UnlockMenu"]
    end
    
    subgraph "Backend Connection"
        DevHandler["self.devhandler: DeviceHandler"]
        Thread["self.thread: asyncThread"]
    end
    
    UI --> ReadFlashWin
    UI --> WriteFlashWin
    UI --> EraseFlashWin
    UI --> GenKeys
    UI --> Unlock
    
    DevHandler -.Signal.-> UI
    Thread -.Signal.-> UI
    
    Status --> TimeEst
    Status --> TimeEstTotal
```

| Component | Type | Definition | Purpose |
|-----------|------|----------------|---------|
| `ui` | `Ui_MainWindow` | [mtkclient/gui/main_gui.py:29]() | Qt Designer UI definition |
| `fdialog` | `FDialog` | [mtkclient/gui/toolkit.py:124]() | File open/save dialogs |
| `Status` | `dict` | [mtkclient/gui/readFlashPartitions.py:19]() | Shared progress state |
| `timeEst` | `TimeEstim` | [mtkclient/gui/toolkit.py:12]() | Partition-level ETA |
| `timeEstTotal` | `TimeEstim` | [mtkclient/gui/toolkit.py:12]() | Total operation ETA |
| `readflash` | `ReadFlashWindow` | [mtkclient/gui/readFlashPartitions.py:10]() | Read operations handler |
| `genkeys` | `generateKeysMenu` | [mtkclient/gui/toolsMenu.py:51]() | Key generation handler |
| `unlock` | `UnlockMenu` | [mtkclient/gui/toolsMenu.py:12]() | Unlock/lock handler |

**Sources:** [mtk_gui.py:234-266](), [mtkclient/gui/toolkit.py:12-171](), [mtkclient/gui/toolsMenu.py:12-108]()

---

## DeviceHandler Class

The `DeviceHandler` class ([mtk_gui.py:148-171]()) serves as a bridge between the GUI and the MTKClient core library. It wraps the `DaHandler` and `Mtk` classes with GUI-specific signal emission.

### Signal Interface

```mermaid
graph LR
    DevHandler["DeviceHandler<br/>[mtk_gui.py:148]"]
    
    subgraph "Qt Signals"
        LogSig["sendToLogSignal(str)<br/>[mtk_gui.py:149]"]
        StatusSig["update_status_text(str)<br/>[mtk_gui.py:150]"]
        ProgSig["sendToProgressSignal(object)<br/>[mtk_gui.py:151]"]
    end
    
    subgraph "Backend"
        DaHandler["self.da_handler: DaHandler"]
        MtkConfig["MtkConfig<br/>gui=sendToLogSignal<br/>guiprogress=sendToProgressSignal"]
    end
    
    DevHandler --> LogSig
    DevHandler --> StatusSig
    DevHandler --> ProgSig
    
    DevHandler --> DaHandler
    MtkConfig -.Injected.-> DaHandler
```

### Initialization Parameters

The `DeviceHandler.__init__()` method ([mtk_gui.py:154-171]()) configures the MTK client for GUI operation:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `gui` | `self.sendToLogSignal` | Redirect logs to GUI log window |
| `guiprogress` | `self.sendToProgressSignal` | Progress callbacks for bars |
| `update_status_text` | `self.update_status_text` | Text status updates |
| `reconnect` | `True` | Auto-reconnect on disconnect |
| `gpt_settings` | `GptSettings` | Initialize GPT parameters [mtk_gui.py:158-159]() |

**Sources:** [mtk_gui.py:148-171]()

---

## Device Connection Flow

Device connection and initialization is handled asynchronously through the `getDevInfo()` function ([mtk_gui.py:173-211]()) running in a background thread.

```mermaid
sequenceDiagram
    participant Thread as asyncThread
    participant GetDev as getDevInfo()
    participant Mtk as mtk_class
    participant DaH as da_handler
    
    Thread->>GetDev: Execute run() [toolkit.py:117]
    
    GetDev->>Mtk: port.cdc.connect() [mtk_gui.py:181]
    
    alt CDC Connection Success
        Mtk-->>GetDev: Connected via CDC
    else CDC Failed
        Mtk-->>GetDev: CDC failed
        GetDev->>Mtk: preloader.init() [mtk_gui.py:182]
    end
    
    GetDev->>DaH: connect() [mtk_gui.py:202]
    
    opt DA Connected
        GetDev->>DaH: configure_da() [mtk_gui.py:204]
    end
```

### Connection States

The connection process tracks several critical markers:
- **cdcInit**: Set to `True` if CDC connection is successful [mtk_gui.py:185]().
- **daInit**: Set to `True` if the Download Agent is successfully loaded and configured [mtk_gui.py:205]().
- **bootMode**: Set to "DA mode" once initialized [mtk_gui.py:206]().

**Sources:** [mtk_gui.py:173-211]()

---

## ReadFlashWindow Class

The `ReadFlashWindow` ([mtkclient/gui/readFlashPartitions.py:10-200]()) handles data extraction from the device.

### Operation Logic

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `selectAll()` | Toggles all partition checkboxes | [readFlashPartitions.py:27-33]() |
| `dumpPartition()` | Starts async thread for partition dump | [readFlashPartitions.py:35-49]() |
| `dumpPartitionAsync()` | Executes the `handle_da_cmds` with "r" | [readFlashPartitions.py:50-101]() |
| `dumpFlash()` | Prepares full flash/RPMB/Boot dump | [readFlashPartitions.py:102-135]() |

### Progress Tracking Implementation

The progress is calculated in `dumpPartitionAsync` ([mtkclient/gui/readFlashPartitions.py:63-67]()):
1. Calculates `totalsize` by summing checked partition sizes.
2. Updates `self.parent.Status["totalsize"]`.
3. Iterates through partitions, calling `da_handler.handle_da_cmds(mtkClass, "r", variables)` [mtkclient/gui/readFlashPartitions.py:84]().

**Sources:** [mtkclient/gui/readFlashPartitions.py:10-145]()

---

## Security Features (toolsMenu)

Security and key operations are handled by two primary classes in `mtkclient/gui/toolsMenu.py`.

### UnlockMenu

Handles bootloader unlocking and locking by modifying the `seccfg` partition.

- **`unlock(unlockflag)`**: Disables UI buttons and starts `UnlockAsync` thread [mtkclient/gui/toolsMenu.py:32-40]().
- **`UnlockAsync()`**: Calls `mtkClass.daloader.seccfg(parameters[0])` [mtkclient/gui/toolsMenu.py:46]().
- **`updateLock()`**: Slot that updates the UI with the result (e.g., "Success") [mtkclient/gui/toolsMenu.py:25-30]().

### generateKeysMenu

Extracts hardware-specific keys and saves them to a local JSON file.

- **`generateKeys()`**: Opens a directory dialog via `FDialog.opendir` [mtkclient/gui/toolsMenu.py:84]().
- **`generateKeysAsync()`**: Calls `mtkClass.daloader.keys()` [mtkclient/gui/toolsMenu.py:101]().
- **`updateKeys()`**: Populates `self.ui.keytable` with the resulting key-value pairs [mtkclient/gui/toolsMenu.py:65-80]().

**Sources:** [mtkclient/gui/toolsMenu.py:12-108]()

---

## UI Toolkit and Utilities

The `mtkclient/gui/toolkit.py` file provides shared components for the GUI.

### asyncThread

A `QThread` subclass used to run blocking MTK operations without freezing the UI [mtkclient/gui/toolkit.py:103-122]().
- **Signals**: `sendToLogSignal`, `sendUpdateSignal`, `sendToProgressSignal`, `update_status_text`.
- **`run()`**: Executes the passed `function` with `parameters` [mtkclient/gui/toolkit.py:115-117]().

### TimeEstim

Calculates Estimated Time of Arrival (ETA) for flash operations [mtkclient/gui/toolkit.py:12-51]().
- **`calcProcessTime()`**: Static method calculating elapsed and remaining seconds [mtkclient/gui/toolkit.py:13-22]().
- **`update()`**: Returns a formatted string like `02dm:05ds` [mtkclient/gui/toolkit.py:30-51]().

### FDialog

Wraps `QFileDialog` for consistent file/directory selection [mtkclient/gui/toolkit.py:124-171]().
- **`save()`**: Selects output `.bin` file [mtkclient/gui/toolkit.py:132-143]().
- **`open()`**: Selects input `.bin` file [mtkclient/gui/toolkit.py:145-157]().
- **`opendir()`**: Selects existing directory, with special handling for Linux/FreeBSD native dialogs [mtkclient/gui/toolkit.py:159-171]().

**Sources:** [mtkclient/gui/toolkit.py:1-171]()

---

## Visual Themes

The GUI supports two themes defined in `mtkclient/gui/themes.py`.

| Theme | Implementation | Description |
|-------|----------------|-------------|
| **LIGHT_THEME** | [themes.py:5-25]() | Custom blue buttons over Qt's native light style. |
| **DARK_THEME** | [themes.py:27-213]() | Full QSS override with dark gray backgrounds (#2b2b2b) and blue highlights (#4a86c8). |

The `DARK_THEME` specifically targets:
- `QMainWindow`, `QDialog`, `QWidget` [themes.py:29]()
- `QProgressBar` and its `chunk` [themes.py:127-138]()
- `QTableWidget` and `QHeaderView` [themes.py:183-195]()

**Sources:** [mtkclient/gui/themes.py:1-213]()

---

# Page: System Architecture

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

# Page: Communication Layer

# Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtkclient/Library/Connection/devicehandler.py](mtkclient/Library/Connection/devicehandler.py)
- [mtkclient/Library/Connection/usblib.py](mtkclient/Library/Connection/usblib.py)
- [mtkclient/Library/Port.py](mtkclient/Library/Port.py)

</details>



## Purpose and Scope

The Communication Layer provides low-level transport abstraction for communicating with MediaTek devices over USB and serial connections. This layer handles device detection, endpoint management, handshake protocols, and raw data transfer operations. It sits between the high-level DA protocols (see [4.4]()) and the physical hardware connection.

For device-specific USB setup and driver requirements, see [5](). For boot-level communication during BROM mode, see [4.2]().

---

## Architecture Overview

The communication layer uses a three-tier architecture: transport implementation (USB/Serial), port abstraction, and protocol-level interfaces.

**Communication Layer Architecture**

```mermaid
graph TB
    subgraph "Protocol Layer"
        Preloader["Preloader<br/>(brom.py)"]
        DALegacy["DALegacy"]
        DAXFlash["DAXFlash"]
        DAXML["DAXML"]
    end
    
    subgraph "Port Abstraction"
        Port["Port Class<br/>(Port.py)"]
        PortAPI["API Methods:<br/>handshake()<br/>mtk_cmd()<br/>echo()<br/>usbread()<br/>usbwrite()"]
    end
    
    subgraph "Transport Implementation"
        UsbClass["UsbClass<br/>(usblib.py)"]
        SerialClass["SerialClass<br/>(seriallib.py)"]
    end
    
    subgraph "Backend Layer"
        LibUSB1["libusb-1.0"]
        LibUSB0["libusb-0 (fallback)"]
        PySerial["pyserial"]
    end
    
    subgraph "Hardware"
        USBDev["USB Device<br/>EP_IN/EP_OUT"]
        SerialDev["Serial/UART Device"]
    end
    
    Preloader --> Port
    DALegacy --> Port
    DAXFlash --> Port
    DAXML --> Port
    
    Port --> PortAPI
    PortAPI --> UsbClass
    PortAPI --> SerialClass
    
    UsbClass --> LibUSB1
    UsbClass --> LibUSB0
    SerialClass --> PySerial
    
    LibUSB1 --> USBDev
    LibUSB0 --> USBDev
    PySerial --> SerialDev
```

**Sources:** [mtkclient/Library/Port.py:15-243](), [mtkclient/Library/Connection/usblib.py:97-605](), [mtkclient/Library/Connection/devicehandler.py:13-157]()

---

## USB Communication (UsbClass)

### Backend Initialization

The `UsbClass` initializes USB communication using libusb backends with automatic platform detection and fallback support. It attempts to load platform-specific DLLs on Windows from a local `Windows` directory.

**Backend Selection Logic**

```mermaid
graph TD
    Init["UsbClass.__init__()"]
    CheckPlatform{"Platform?"}
    
    Init --> CheckPlatform
    
    CheckPlatform -->|"Linux/BSD/Darwin"| LibUSB1_Unix["libusb-1.0.so"]
    CheckPlatform -->|"Windows 64-bit"| LibUSB1_Win64["libusb-1.0.dll"]
    CheckPlatform -->|"Windows 32-bit"| LibUSB1_Win32["libusb32-1.0.dll"]
    
    LibUSB1_Unix --> TryInit["Try backend.lib.libusb_set_option()"]
    LibUSB1_Win64 --> TryInit
    LibUSB1_Win32 --> TryInit
    
    TryInit -->|Success| Ready["Backend ready"]
    TryInit -->|Exception| FallbackNull["backend = None"]
```

**Sources:** [mtkclient/Library/Connection/usblib.py:99-145]()

The platform-specific backend loading occurs at [mtkclient/Library/Connection/usblib.py:132-138](). On Windows, `UsbClass.load_windows_dll()` adds the local `Windows` folder to the DLL search path [mtkclient/Library/Connection/usblib.py:99-113]().

### Device Connection and Endpoint Discovery

Device connection involves USB device enumeration, interface claiming, and endpoint discovery. The `UsbClass.connect()` method filters for MediaTek-related vendor IDs.

**Device Connection Flow**

```mermaid
sequenceDiagram
    participant Client
    participant UsbClass
    participant usb.core
    participant Device
    
    Client->>UsbClass: connect(ep_in=-1, ep_out=-1)
    UsbClass->>usb.core: find(find_all=True)
    usb.core-->>UsbClass: device list
    
    UsbClass->>UsbClass: Filter devices by vendor ID<br/>[0x0E8D, 0x1004, 0x22d9, 0x0FCE, 0x05C6]
    
    UsbClass->>Device: get_active_configuration()
    alt Configuration not set
        UsbClass->>Device: set_configuration()
    end
    
    UsbClass->>Device: detach_kernel_driver(interface)
    UsbClass->>usb.core: claim_interface(device, interface)
    
    UsbClass->>UsbClass: find_descriptor(ENDPOINT_OUT)
    UsbClass->>UsbClass: find_descriptor(ENDPOINT_IN)
    
    UsbClass->>UsbClass: self.connected = True
    UsbClass-->>Client: return True
```

**Sources:** [mtkclient/Library/Connection/usblib.py:298-415]()

### Read and Write Operations

The `UsbClass` provides optimized read/write operations. When `fast` mode is enabled, it uses a pre-allocated 1MB buffer.

**Key Read/Write Methods**

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `usbwrite(data, pktsize)` | Write data to `EP_OUT` | Handles packet size chunking [mtkclient/Library/Connection/usblib.py:417-460]() |
| `usbread(resplen, timeout)` | Read data from `EP_IN` | Fast mode uses `self.buffer` [mtkclient/Library/Connection/usblib.py:462-531]() |
| `usbxmlread(maxtimeout)` | Read XML-formatted response | Reads until null terminator or max timeout [mtkclient/Library/Connection/usblib.py:533-571]() |
| `usbreadwrite(data, resplen)` | Combined write+read | Atomic operation [mtkclient/Library/Connection/usblib.py:599-603]() |

**Sources:** [mtkclient/Library/Connection/usblib.py:119](), [mtkclient/Library/Connection/usblib.py:417-603]()

### CDC Communication Device Class Commands

The `CdcCmds` class defines USB CDC class-specific requests for serial emulation.

**CDC Control Commands**

| Command | Value | Purpose |
|---------|-------|---------|
| `SET_LINE_CODING` | 0x20 | Configure baudrate, parity, databits, stopbits |
| `SET_CONTROL_LINE_STATE` | 0x22 | Set RTS/DTR control lines |
| `SEND_BREAK` | 0x23 | Send break signal (wValue is break time) |

**Sources:** [mtkclient/Library/Connection/usblib.py:48-95]()

#### Line Coding and Control State

The `set_line_coding()` method configures UART parameters over USB CDC [mtkclient/Library/Connection/usblib.py:199-260](). Hardware flow control (RTS/DTR) is manipulated via `setcontrollinestate()` [mtkclient/Library/Connection/usblib.py:272-293]().

---

## Port Abstraction Layer

The `Port` class provides a unified interface that works with both `UsbClass` and `SerialClass`. It delegates low-level operations to the underlying transport [mtkclient/Library/Port.py:35-42]().

### Handshake Protocol

The handshake protocol establishes initial communication with MTK devices using a 4-byte challenge-response sequence: `0xA0 0x0A 0x50 0x05`. The device responds with the bitwise NOT of each byte: `0x5F 0xF5 0xAF 0xFA`.

**Handshake Implementation (run_handshake)**

```mermaid
sequenceDiagram
    participant Port
    participant UsbClass
    participant Device
    
    Port->>UsbClass: set_line_coding(921600)
    Port->>UsbClass: setcontrollinestate(rts=True)
    
    loop For each byte in [0xA0, 0x0A, 0x50, 0x05]
        Port->>Device: Send Byte
        Device-->>Port: Return ~Byte & 0xFF
        Note over Port: Verify Echo
    end
    
    Note over Port: Handshake Successful
```

**Sources:** [mtkclient/Library/Port.py:128-173]()

### Serial Handshake

For UART/Serial connections, `run_serial_handshake()` implements a similar loop but with a much shorter timeout (20ms) because the bootloader is only active for a very short window [mtkclient/Library/Port.py:72-85]().

---

## Data Flow Example

**Preloader Command Execution Data Flow**

```mermaid
sequenceDiagram
    participant Preloader as "Preloader Logic"
    participant Port as "Port.mtk_cmd()"
    participant Usb as "UsbClass.usbwrite() / usbread()"
    participant Dev as "MTK Device"
    
    Preloader->>Port: mtk_cmd(value=b'\xXX', bytestoread=4)
    Port->>Usb: usbwrite(b'\xXX')
    Usb->>Dev: USB Bulk Out
    Note over Port: Wait 50ms
    Port->>Usb: usbread(len(b'\xXX'))
    Dev-->>Usb: Echo b'\xXX'
    Usb-->>Port: Echo received
    Note over Port: Verify Echo
    Port->>Usb: usbread(4)
    Dev-->>Usb: Data Bytes
    Usb-->>Port: Data
    Port-->>Preloader: Return Data
```

**Sources:** [mtkclient/Library/Port.py:210-229](), [mtkclient/Library/Connection/usblib.py:417-531]()

---

## Key Classes and Methods Summary

| Class | File | Primary Responsibility |
|-------|------|----------------------|
| `DeviceClass` | [mtkclient/Library/Connection/devicehandler.py:13-157]() | Abstract base class defining the communication interface (read, write, rdword, rword, etc.) |
| `UsbClass` | [mtkclient/Library/Connection/usblib.py:97-605]() | PyUSB-based implementation of `DeviceClass`. Handles libusb backends and CDC commands. |
| `Port` | [mtkclient/Library/Port.py:15-243]() | High-level wrapper that manages the connection lifecycle and handshake protocols. |

**Core Methods in `DeviceClass`:**
- `rdword(count, little)`: Reads 32-bit words from the device [mtkclient/Library/Connection/devicehandler.py:104-115]().
- `rword(count, little)`: Reads 16-bit words from the device [mtkclient/Library/Connection/devicehandler.py:116-122]().
- `verify_data(data, pre)`: Debug helper to log hex/XML traffic [mtkclient/Library/Connection/devicehandler.py:127-157]().

**Core Methods in `Port`:**
- `run_handshake()`: Performs the BROM/Preloader sync sequence [mtkclient/Library/Port.py:128-173]().
- `mtk_cmd(value, bytestoread)`: Sends a command and reads the response with echo verification [mtkclient/Library/Port.py:210-229]().
- `echo(data)`: Simple write-then-read verification [mtkclient/Library/Port.py:231-242]().

**Sources:** [mtkclient/Library/Port.py:15-243](), [mtkclient/Library/Connection/usblib.py:97-605](), [mtkclient/Library/Connection/devicehandler.py:13-157]()

---

# Page: Boot and Initialization

# Boot and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk_iot_api.py](mtk_iot_api.py)
- [mtkclient/Library/Hardware/seccfg.py](mtkclient/Library/Hardware/seccfg.py)
- [mtkclient/Library/mtk_preloader.py](mtkclient/Library/mtk_preloader.py)
- [mtkclient/Library/pltools.py](mtkclient/Library/pltools.py)
- [run.example](run.example)

</details>



This page documents the boot and initialization process for connecting to MediaTek devices in BROM (Boot ROM) mode. The initialization phase establishes communication with the device, identifies the hardware, retrieves device identifiers, and prepares the system for Download Agent (DA) operations.

## Overview

The boot and initialization process is implemented primarily in the `Preloader` class and consists of:

1.  **Connection establishment** - USB/serial handshake protocol.
2.  **Hardware identification** - Reading hardware code and version.
3.  **Configuration lookup** - Mapping hardware code to chip-specific parameters in `hwconfig`.
4.  **Watchdog disabling** - Preventing device reset during operations.
5.  **Device information retrieval** - Reading `ME_ID`, `SOC_ID`, and bootloader version.
6.  **Authentication** - Handling DAA (Download Agent Authentication) and SLA (Security Lifecycle Assurance) challenges.
7.  **Exploit/Payload Execution** - Optional crashing of the Preloader or running stage1 payloads to bypass security.

**Sources:** [mtkclient/Library/mtk_preloader.py:39-343](), [mtkclient/Library/pltools.py:19-68]()

---

## Boot Sequence Flow

The following diagram illustrates the standard initialization flow from the application layer down to the hardware registers.

### Initialization Sequence
```mermaid
sequenceDiagram
    participant User as "User/Application (mtk.py)"
    participant Pre as "Preloader (mtk_preloader.py)"
    participant Port as "Port Layer (Port.py)"
    participant Dev as "MTK Device (BROM)"
    participant Config as "Hardware Config (brom_config.py)"

    User->>Pre: "init(display=True)"
    
    Note over Pre,Port: "Connection Phase"
    Pre->>Port: "handshake() / serial_handshake()"
    Port->>Dev: "USB handshake sequence"
    Dev-->>Port: "Connection established"
    
    Note over Pre,Dev: "Hardware Identification"
    Pre->>Dev: "GET_HW_CODE (0xFD)"
    Dev-->>Pre: "val (hwcode + hwver)"
    
    Pre->>Config: "init_hwcode(hwcode)"
    Config-->>Pre: "Chipconfig object"
    
    Note over Pre,Dev: "Watchdog Disable"
    Pre->>Dev: "WRITE32(watchdog_addr, 0x22000000)"
    Dev-->>Pre: "ACK (0x5A)"
    
    Note over Pre,Dev: "Security & ID Retrieval"
    Pre->>Dev: "GET_TARGET_CONFIG (0xD8)"
    Dev-->>Pre: "SBC/SLA/DAA flags"
    
    Pre->>Dev: "GET_ME_ID (0xE1)"
    Dev-->>Pre: "MEID bytes"
    
    alt "Authentication Required"
        Pre->>Dev: "SEND_AUTH (0xE2) / SLA (0xE3)"
        Dev-->>Pre: "Challenge"
        Pre->>Dev: "Response"
    end
    
    Pre-->>User: "Initialization complete"
```

**Sources:** [mtkclient/Library/mtk_preloader.py:142-342](), [mtkclient/Library/mtk_preloader.py:174-190]()

---

## Preloader Class Architecture

The `Preloader` class is the central entity for BROM-level communication. It abstracts raw USB commands into functional methods.

### Class Relationship Diagram
```mermaid
classDiagram
    class Preloader {
        +mtk Mtk
        +config MtkConfig
        +init(display, directory) bool
        +read32(addr, dwords) list
        +write32(addr, dwords) bool
        +send_da(address, size, sig_len, data) bool
        +jump_da(addr) bool
        +handle_sla(func, isbrom) bool
        +get_target_config() dict
    }
    
    class PLTools {
        +mtk Mtk
        +exploit Exploit
        +hwcrypto HwCrypto
        +runpayload(filename) bool
        +crasher(mtk, enforcecrash) Mtk
    }

    class Cmd {
        <<enumeration>>
        GET_HW_CODE: 0xFD
        GET_ME_ID: 0xE1
        GET_SOC_ID: 0xE7
        READ32: 0xD1
        WRITE32: 0xD4
        SEND_DA: 0xD7
        JUMP_DA: 0xD5
        SLA: 0xE3
    }

    Preloader ..> Cmd : "uses"
    PLTools o-- Preloader : "interacts with"
    PLTools ..> Kamakiri : "instantiates"
```

**Sources:** [mtkclient/Library/mtk_preloader.py:39-122](), [mtkclient/Library/pltools.py:19-68]()

---

## Hardware Identification and IoT Mode

MediaTek devices are categorized into "Regular" and "IoT" modes based on how they report their hardware code.

### Detection Logic
The `Preloader.init()` method first attempts to read the hardware code using `GET_HW_CODE` (`0xFD`) [mtkclient/Library/mtk_preloader.py:174-174]().

1.  **Regular Mode**: The device returns a 32-bit value where the upper 16 bits are the `hwcode` and the lower 16 bits are the `hwver` [mtkclient/Library/mtk_preloader.py:188-190]().
2.  **IoT Mode**: If `GET_HW_CODE` returns `None` or the device is explicitly flagged as IoT, the system uses `CMD_READ16_A2` (`0xA2`) to read hardware registers directly from memory addresses (e.g., `0x80000000` for `hwver`) [mtkclient/Library/mtk_preloader.py:180-186]().

### IoT Initialization (MT6261 Example)
IoT devices like the MT6261 require complex register writes to disable multiple watchdogs and remap memory:
*   **System Watchdog**: `write16(RGU_BASE, 0x2200)` [mtkclient/Library/mtk_preloader.py:273-273]().
*   **Battery Watchdog**: `write16(PMU_BASE + 0xa24, 2)` [mtkclient/Library/mtk_preloader.py:280-280]().
*   **EMI Remapping**: `write32(EMI_REMAP, read32(EMI_REMAP) | MR_FB0RB1)` [mtkclient/Library/mtk_preloader.py:339-339]().

**Sources:** [mtkclient/Library/mtk_preloader.py:174-190](), [mtkclient/Library/mtk_preloader.py:268-339]()

---

## Watchdog and Security Configuration

### Disabling the Watchdog
To prevent the device from rebooting during long operations (like flashing), the `setreg_disablewatchdogtimer()` method is called. It selects a strategy based on the `hwcode`. For most modern chips, it writes `0x22000000` to the watchdog address defined in the `Chipconfig` [mtkclient/Library/mtk_preloader.py:529-652]().

### Security Flags (Target Config)
The `GET_TARGET_CONFIG` (`0xD8`) command retrieves a bitmask representing the device's security state:
*   **SBC (0x1)**: Secure Boot Control.
*   **SLA (0x2)**: Security Lifecycle Assurance.
*   **DAA (0x4)**: Download Agent Authentication.

**Sources:** [mtkclient/Library/mtk_preloader.py:672-703]()

---

## Authentication Handling

### DAA (Download Agent Authentication)
If DAA is enabled, the tool must send an authentication file (provided via `--auth`) using the `SEND_AUTH` (`0xE2`) command before the BROM will accept a Download Agent [mtkclient/Library/mtk_preloader.py:787-817]().

### SLA (Security Lifecycle Assurance)
SLA involves a challenge-response protocol. The device sends a challenge, which the host signs using a private key and returns via the `SLA` (`0xE3`) command [mtkclient/Library/mtk_preloader.py:819-855]().

---

## Exploit and Payload Execution

The `PLTools` class manages the transition from BROM mode to a patched state or custom payload execution.

### Crashing and Exploitation
If a device is stuck in a state where BROM commands are restricted, the `crasher()` method attempts to force the device back into a usable BROM state by triggering various crash modes [mtkclient/Library/pltools.py:125-139]().

### Payload Loading
The `runpayload()` method is used to upload and execute stage1 payloads (e.g., `kamakiri`, `amonet`).
1.  Loads the payload from the `Payloads` directory [mtkclient/Library/pltools.py:72-75]().
2.  Uses the selected exploit (e.g., `Kamakiri`) to execute the code [mtkclient/Library/pltools.py:80-80]().
3.  Sets `mtk.daloader.patch = True` upon success, indicating the BROM environment is now modified [mtkclient/Library/pltools.py:83-83]().

**Sources:** [mtkclient/Library/pltools.py:70-112](), [mtkclient/Library/pltools.py:125-139]()

---

## Secure Configuration (seccfg)

During initialization or unlocking, the tool may interact with the `seccfg` partition to change the bootloader lock state.

### SecCfgV4 Structure
The `SecCfgV4` class handles the parsing and creation of the security configuration block. It uses hardware-backed cryptography (SEJ/HACC) to verify and sign the configuration.
*   **Magic**: `0x4D4D4D4D` [mtkclient/Library/Hardware/seccfg.py:19-19]().
*   **Lock State**: `3` for Unlock, `1` for Lock [mtkclient/Library/Hardware/seccfg.py:143-146]().
*   **Integrity**: Uses SHA256 hashes signed via `sej_sec_cfg_hw` or similar hardware-specific methods [mtkclient/Library/Hardware/seccfg.py:106-117]().

**Sources:** [mtkclient/Library/Hardware/seccfg.py:12-118](), [mtkclient/Library/Hardware/seccfg.py:137-165]()

---

# Page: Hardware Configuration Database

# Hardware Configuration Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtkclient/Library/Hardware/hwcrypto_sej.py](mtkclient/Library/Hardware/hwcrypto_sej.py)
- [mtkclient/config/brom_config.py](mtkclient/config/brom_config.py)
- [mtkclient/config/mtk_config.py](mtkclient/config/mtk_config.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document describes the hardware configuration database in `mtkclient`, which provides chip-specific parameters for over 100 different MediaTek chipsets. The database maps hardware codes to memory addresses, security settings, DA protocol modes, and exploit parameters required for device communication and operations.

For information about how these configurations are used during device initialization, see [Boot and Initialization](4.2). For details on DA protocol selection and usage, see [Download Agent Protocols](4.4).

---

## Purpose and Structure

The hardware configuration database serves as the central repository of chip-specific knowledge. When a device connects, the system reads its hardware code (`hwcode`) and looks up the corresponding configuration to determine:

- Which DA protocol to use (Legacy, XFlash, or XML) via `DAmodes`.
- Memory addresses for hardware peripherals (watchdog, UART, crypto engines).
- Payload loading addresses for BROM and DA stages.
- Security bypass parameters for exploits (blacklists, function pointers).
- eFuse register locations for reading device keys.

The database is primarily implemented in `mtkclient/config/brom_config.py` and consists of the `hwconfig` dictionary for chip lookups, the `Chipconfig` class for parameter storage, and the `Efuse` class for hardware key access.

**Sources:** [mtkclient/config/brom_config.py:1-2467](), [mtkclient/config/mtk_config.py:194-201]()

---

## Configuration Lookup System

The following diagram illustrates the flow from physical device connection to the retrieval of specific code entities used by the `MtkConfig` class.

### Logic Flow: Hardware Detection to Code Entity

```mermaid
graph TD
    Device["Device Connection"]
    Read["MtkConfig.get_hwcode()"]
    Lookup["hwconfig[hwcode]"]
    ChipCfg["Chipconfig Instance"]
    
    Init["MtkConfig.init_hwcode()"]
    SelectDA["Select DA Protocol"]
    LoadAddr["Get Memory Addresses"]
    ExploitParams["Get Exploit Parameters"]
    EfuseMap["Get eFuse Mapping"]
    
    Device --> Read
    Read --> Lookup
    Lookup --> ChipCfg
    
    ChipCfg --> Init
    Init --> SelectDA
    Init --> LoadAddr
    Init --> ExploitParams
    Init --> EfuseMap
    
    SelectDA --> Legacy["DAmodes.LEGACY (3)"]
    SelectDA --> XFlash["DAmodes.XFLASH (5)"]
    SelectDA --> XML["DAmodes.XML (6)"]
    
    LoadAddr --> WD["Chipconfig.watchdog"]
    LoadAddr --> UART["Chipconfig.uart"]
    LoadAddr --> Payload["brom_payload_addr<br/>da_payload_addr"]
    LoadAddr --> Crypto["sej_base<br/>dxcc_base<br/>gcpu_base"]
    
    ExploitParams --> BL["Chipconfig.blacklist"]
    ExploitParams --> Ptrs["send_ptr<br/>ctrl_buffer<br/>cmd_handler"]
    
    EfuseMap --> EfuseClass["Efuse(base, hwcode)"]
    EfuseMap --> Hacc["HaccReg(setup)"]
```

**How Configuration Lookup Works**

When a device connects, `MtkConfig.get_hwcode()` attempts to read the hardware code (a 16-bit or 32-bit integer) from the device via a `peek` operation at address `0x800000` [mtkclient/config/mtk_config.py:96-101](). The system then calls `MtkConfig.init_hwcode()`, which looks up this value in the `hwconfig` dictionary to retrieve the corresponding `Chipconfig` object [mtkclient/config/mtk_config.py:194-201](). If the chip is found, parameters are loaded; otherwise, a default `Chipconfig` is instantiated [mtkclient/config/mtk_config.py:196-199]().

**Sources:** [mtkclient/config/mtk_config.py:96-101](), [mtkclient/config/mtk_config.py:194-201](), [mtkclient/config/brom_config.py:473-2467]()

---

## DAmodes Class

The `DAmodes` class defines constants for the three generations of Download Agent protocols. The `damode` field in each `Chipconfig` specifies which protocol implementation to instantiate.

| DA Mode | Value | Usage | Chip Examples |
|---------|-------|-------|---------------|
| `LEGACY` | 3 | Older chips with simple binary protocol | MT6572, MT6580, MT8127 |
| `XFLASH` | 5 | Mid-range chips with packet-based protocol | MT6765, MT6771, MT6877 |
| `XML` | 6 | Latest chips with XML-based protocol | MT6983, MT6989, MT6993 |

**Sources:** [mtkclient/config/brom_config.py:1-4]()

---

## Chipconfig Class

The `Chipconfig` class stores all chip-specific parameters. Each instance contains memory addresses, security settings, and exploit parameters.

### Memory Address Parameters

These specify hardware peripheral locations and payload loading addresses. Default values are applied in `MtkConfig.default_values()` if not explicitly defined in the dictionary [mtkclient/config/mtk_config.py:160-193]():

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `watchdog` | Watchdog timer base address | `0x10007000` |
| `uart` | UART controller base address | `0x11002000` |
| `brom_payload_addr` | BROM exploit payload address | `0x100A00` |
| `da_payload_addr` | DA binary load address | `0x200000` |
| `ap_dma_mem` | AP DMA memory address | `0x110001A0` |

### Cryptographic Engine Addresses

Hardware crypto engines used for key derivation and secure operations. These are mapped to `sej_base`, `dxcc_base`, and `gcpu_base`. The `Sej` class in `hwcrypto_sej.py` uses `sej_base` to initialize the `HaccReg` object [mtkclient/Library/Hardware/hwcrypto_sej.py:191-196]().

| Parameter | Purpose | Code Entity |
|-----------|---------|--------------|
| `sej_base` | SEJ/HACC crypto engine | `Sej.sej_base` |
| `dxcc_base` | DXCC crypto engine | `Chipconfig.dxcc_base` |
| `gcpu_base` | GCPU graphics crypto engine | `Chipconfig.gcpu_base` |

**Sources:** [mtkclient/Library/Hardware/hwcrypto_sej.py:191-196](), [mtkclient/config/brom_config.py:343-411](), [mtkclient/config/mtk_config.py:160-193]()

---

## The hwconfig Dictionary

The `hwconfig` dictionary maps hardware codes to `Chipconfig` instances. It contains definitions for over 100 chips.

### Dictionary Structure Example

```python
hwconfig = {
    0x6580: Chipconfig(
        watchdog=0x10007000,
        uart=0x11005000,
        damode=DAmodes.LEGACY,
        dacode=0x6580,
        name="MT6580",
        # ...
    ),
    0x1208: Chipconfig(
        name="MT6789/MT8781V",
        description="Helio G99",
        damode=DAmodes.XML,
        # ...
    )
}
```

**Sources:** [mtkclient/config/brom_config.py:473-2467]()

---

## Efuse Class and Hardware Registers

The `Efuse` class provides mappings of eFuse register addresses. eFuse addresses vary significantly between chip families and are used to read device-specific hardware keys.

### Efuse Address Mapping Logic

```mermaid
graph TD
    Init["Efuse.__init__(base, hwcode)"]
    Check["Check hwcode"]
    
    Init --> Check
    
    Check --> MT6570["hwcode in [0x6570, 0x6580, 0x321, 0x335]"]
    Check --> MT1209["hwcode == 0x1209"]
    Check --> MT6833["hwcode in [0x989, 0x996, 0x816]"]
    
    MT6570 --> Array1["self.efuses = [base + 0x20, ... base + 0x314]"]
    MT1209 --> Array2["self.efuses = [base + 0x020, ... 0x8000000]"]
    MT6833 --> Array3["self.internal_fuses = [...]<br/>self.external_fuses = [...]"]
```

### HACC/SEJ Register Mapping

The `HaccReg` class in `mtkclient/Library/Hardware/hwcrypto_sej.py` maps register names to offsets relative to `sej_base` using `__setattr__` and `__getattribute__` overrides [mtkclient/Library/Hardware/hwcrypto_sej.py:108-125]().

| Register Name | Offset | Purpose |
|---------------|--------|---------|
| `HACC_CON` | `0x0000` | Control Register |
| `HACC_AKEY0` | `0x0020` | AES Key Register 0 |
| `HACC_SW_OTP0`| `0x0060` | Software OTP Register 0 |
| `HACC_SECINIT0`| `0x0080` | Security Initialization |

**Sources:** [mtkclient/config/brom_config.py:7-340](), [mtkclient/Library/Hardware/hwcrypto_sej.py:61-125]()

---

## Chipset Categories

### Flagship and Modern Chips (XML DA)

Latest generation using XML protocol with 64-bit support.

| Hardware Code | Name | Description | 64-bit |
|---------------|------|-------------|--------|
| `0x907` | MT6983 | Dimensity 9000/9000+ | Yes |
| `0x1236` | MT6989W | Dimensity 9300 Plus | Yes |
| `0x1296` | MT6985 | Dimensity 9200/9200+ | Yes |
| `0x1471` | MT6993 | Dimensity 9500 | Yes |

### Mid-Range and Dimensity (XFLASH DA)

| Hardware Code | Name | Description |
|---------------|------|-------------|
| `0x766` | MT6765 | Helio P35/G35 |
| `0x788` | MT6771 | Helio P60/P70/G80 |
| `0x989` | MT6833 | Dimensity 700 5G |
| `0x959` | MT6877 | Dimensity 900/1080 |

**Sources:** [mtkclient/config/brom_config.py:473-2467]()

---

## Configuration Usage Flow

The `MtkConfig` class acts as the orchestrator for these configurations.

```mermaid
sequenceDiagram
    participant M as MtkConfig
    participant HC as hwconfig
    participant CC as Chipconfig
    participant EF as Efuse
    
    M->>M: get_hwcode()
    M->>HC: init_hwcode(hwcode)
    HC-->>M: set self.chipconfig
    M->>M: default_values(hwcode)
    Note over M: Fill missing addresses<br/>(watchdog, uart, payloads)
    
    M->>EF: Efuse(chipconfig.efuse_addr, hwcode)
    EF-->>M: set self.otp
    
    Note over M: System ready for<br/>DA protocol selection
```

**Sources:** [mtkclient/config/mtk_config.py:160-201](), [mtkclient/config/mtk_config.py:119-130]()

---

## Summary

The hardware configuration database is the foundation of `mtkclient`'s multi-chip support:

- **`hwconfig` dictionary** maps hardware codes to chip configurations [mtkclient/config/brom_config.py:473-2467]().
- **`Chipconfig` class** stores over 100 fields including memory addresses and exploit data [mtkclient/config/brom_config.py:343-411]().
- **`DAmodes` enum** defines protocol generations (Legacy, XFlash, XML) [mtkclient/config/brom_config.py:1-4]().
- **`Efuse` class** provides chip-specific eFuse register mappings for secure key access [mtkclient/config/brom_config.py:7-340]().
- **`HaccReg`** provides a Pythonic interface to hardware crypto registers based on the `sej_base` address defined in the configuration [mtkclient/Library/Hardware/hwcrypto_sej.py:102-125]().

**Sources:** [mtkclient/config/brom_config.py:1-2467](), [mtkclient/config/mtk_config.py:1-201](), [mtkclient/Library/Hardware/hwcrypto_sej.py:1-125]()

---

# Page: Download Agent Protocols

# Download Agent Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk_api.py](mtk_api.py)
- [mtkclient/Library/DA/legacy/extension/legacy.py](mtkclient/Library/DA/legacy/extension/legacy.py)
- [mtkclient/Library/DA/mtk_da_handler.py](mtkclient/Library/DA/mtk_da_handler.py)
- [mtkclient/Library/DA/mtk_daloader.py](mtkclient/Library/DA/mtk_daloader.py)
- [mtkclient/Library/DA/storage.py](mtkclient/Library/DA/storage.py)
- [mtkclient/Library/DA/xflash/extension/xflash.py](mtkclient/Library/DA/xflash/extension/xflash.py)
- [mtkclient/Library/realtime.py](mtkclient/Library/realtime.py)
- [mtkclient/Library/thread_handling.py](mtkclient/Library/thread_handling.py)

</details>



## Purpose and Scope

This document provides an overview of the three Download Agent (DA) protocol generations used by `mtkclient` to communicate with MediaTek devices after the initial bootloader handshake. Each protocol generation corresponds to different chipset eras and provides progressively more sophisticated flash operations and security features. For detailed information about individual protocol implementations, see the child pages: [Legacy DA Protocol](#4.4.1), [XFlash DA Protocol](#4.4.2), [XML DA Protocol](#4.4.3), and [DA Extensions and Custom Commands](#4.4.4).

---

## What is a Download Agent?

The Download Agent (DA) is a small program uploaded to the device's RAM after the initial BROM/Preloader handshake. It serves as the communication bridge between `mtkclient` and the device hardware, providing:

- Flash memory read/write operations
- Partition management and discovery (GPT or PMT)
- Hardware information retrieval (EMMC/UFS/NAND info)
- Security and authentication operations (SLA/DAA)
- Memory access and register manipulation

The DA is loaded in stages, typically with **DA1** performing initialization (SRAM/DRAM setup) and **DA2** providing the main functionality (Flash/Security). The `DaHandler` class coordinates the high-level connection flow [mtkclient/Library/DA/mtk_da_handler.py:45-62](), while the `DAloader` manages the specific protocol logic and binary patching [mtkclient/Library/DA/mtk_daloader.py:25-48]().

**Sources:** [mtkclient/Library/DA/mtk_da_handler.py:136-168](), [mtkclient/Library/DA/mtk_daloader.py:83-100](), [mtkclient/Library/DA/storage.py:171-216]()

---

## DA Protocol Selection

DA protocol selection is determined by the `damode` field in the chipset's hardware configuration. The `DaHandler` class coordinates the connection, while `DAloader` manages the specific protocol logic.

**DA Protocol Selection Flow**

```mermaid
graph TB
    DeviceDetected["Device Connected"]
    ReadHWCode["Preloader.init() reads hwcode"]
    LookupChipConfig["hwconfig[hwcode] lookup"]
    CheckDAMode["Check chipconfig.damode"]
    
    LegacyMode["DAmodes.LEGACY (3)"]
    XFlashMode["DAmodes.XFLASH (5)"]
    XMLMode["DAmodes.XML (6)"]
    
    InstantiateDA["DAloader(mtk)"]
    SelectProtocol["DAloader selects DALegacy, DAXFlash, or DAXML"]
    
    UploadDA["DAloader.upload()"]
    
    DeviceDetected --> ReadHWCode
    ReadHWCode --> LookupChipConfig
    LookupChipConfig --> CheckDAMode
    
    CheckDAMode --> LegacyMode
    CheckDAMode --> XFlashMode
    CheckDAMode --> XMLMode
    
    LegacyMode --> InstantiateDA
    XFlashMode --> InstantiateDA
    XMLMode --> InstantiateDA
    
    InstantiateDA --> SelectProtocol
    SelectProtocol --> UploadDA
```

**Sources:** [mtkclient/Library/DA/mtk_daloader.py:51-56](), [mtkclient/Library/DA/mtk_da_handler.py:111-134](), [mtkclient/config/brom_config.py:14-14](), [mtkclient/Library/DA/mtk_daloader.py:14-17]()

---

## DA Protocol Generations

`mtkclient` supports three generations of DA protocols, each corresponding to different chipset eras:

| Protocol | DA Mode | Chipset Examples | Communication Style | Key Features |
|----------|---------|------------------|---------------------|--------------|
| **Legacy** | 3 (`DAmodes.LEGACY`) | MT6572, MT6580, MT8163 | Binary commands | Simple byte codes, PMT partition tables, 32-bit addresses |
| **XFlash** | 5 (`DAmodes.XFLASH`) | MT6735 - MT6893 | Packet-based binary | Magic header `0xFEEEEEEF`, checksums, SLA authentication |
| **XML** | 6 (`DAmodes.XML`) | MT6983+ (Dimensity 9000+) | XML-based text | 64-bit support, modern security, structured responses |

### Legacy DA Protocol
Used for older chipsets and IoT devices. It implements a straightforward binary command protocol.
- **Class:** `DALegacy` in `mtkclient/Library/DA/legacy/dalegacy_lib.py` [mtkclient/Library/DA/mtk_daloader.py:14-14]()
- **Partitioning:** Uses PMT (Partition Management Table).
- **Storage:** Supports NAND, NOR, EMMC, and SDC [mtkclient/Library/DA/storage.py:119-123]().

### XFlash DA Protocol
The mid-range standard, introducing packet-based communication with magic headers and enhanced error checking.
- **Class:** `DAXFlash` in `mtkclient/Library/DA/xflash/xflash_lib.py` [mtkclient/Library/DA/mtk_daloader.py:17-17]()
- **Header:** `0xFEEEEEEF` for all packets.
- **Security:** Supports SLA (Security Lifecycle Assurance) and DAA.

### XML DA Protocol
The latest generation for high-end chipsets, using text-based XML commands for flexible capability negotiation.
- **Class:** `DAXML` in `mtkclient/Library/DA/xmlflash/xml_lib.py` [mtkclient/Library/DA/mtk_daloader.py:10-10]()
- **Command Style:** XML tags (e.g., `<command>CMD:READ-FLASH</command>`).
- **Modernity:** Full 64-bit support and advanced security lifecycle management.

**Sources:** [mtkclient/Library/DA/mtk_daloader.py:10-21](), [mtkclient/Library/DA/storage.py:119-127](), [mtkclient/Library/DA/storage.py:171-180]()

---

## DA Initialization and Storage Detection

Once a DA is uploaded and running, it reports the device's storage configuration. The `Storage` and `Legacy_Storage` classes parse this data to determine flash boundaries.

**Natural Language to Code Entity Mapping**

```mermaid
classDiagram
    class DaHandler {
        +connect()
        +configure_da()
        +dump_preloader_ram()
    }
    class DAloader {
        +daconfig: DAconfig
        +da: DALegacy|DAXFlash|DAXML
        +reinit()
        +writestate()
    }
    class Storage {
        +flashtype: str
        +flashsize: int
        +emmc: EmmcInfo
        +ufs: UfsInfo
        +get_storage()
        +set_flash_size()
    }
    class MTKFileHandler {
        +read()
        +seek()
        +select_partition()
        +get_gpt()
    }

    DaHandler --> DAloader : manages
    DAloader --> Storage : initializes
    MTKFileHandler --> DaHandler : uses for I/O
```

**Storage Detection Logic:**
1. The DA probes hardware interfaces (EMMC, UFS, NAND, NOR).
2. Hardware info is returned to the host (e.g., `EmmcInfo` or `UfsInfo`) [mtkclient/Library/DA/storage.py:68-111]().
3. `Storage.set_flash_size()` calculates the maximum available capacity across LUs or partitions [mtkclient/Library/DA/storage.py:202-214]().

**Sources:** [mtkclient/Library/DA/storage.py:202-214](), [mtkclient/Library/DA/mtk_da_handler.py:111-134](), [mtkclient/Library/realtime.py:52-67]()

---

## Security and Authentication

DA protocols implement security mechanisms to prevent unauthorized access to flash memory:

- **SLA (Security Lifecycle Assurance):** Requires a challenge-response signature before the DA allows sensitive operations.
- **DAA (Download Agent Authentication):** Validates the DA binary itself before execution.
- **Patching:** `mtkclient` can patch DA binaries in-memory to bypass these checks or add custom functionality. For example, `LegacyExt.patch_da2` modifies binary instructions to skip address checks [mtkclient/Library/DA/legacy/extension/legacy.py:84-124]().

**Patching Logic:**
The `DAloader` can identify the hash position in a DA binary and update it after applying patches to the code.
- `DAloader.find_da_hash_v6` locates signatures in modern DAs [mtkclient/Library/DA/mtk_daloader.py:102-107]().
- `DAloader.fix_hash` recalculates MD5/SHA1/SHA256 digests to ensure the modified DA is accepted by the BROM [mtkclient/Library/DA/mtk_daloader.py:141-155]().

**Sources:** [mtkclient/Library/DA/mtk_daloader.py:83-100](), [mtkclient/Library/DA/mtk_daloader.py:141-155](), [mtkclient/Library/DA/legacy/extension/legacy.py:84-124]()

---

## Protocol Extensions

All three DA protocols support custom extensions via the `Extension` classes. These allow `mtkclient` to perform operations not natively supported by factory DAs:

- **LegacyExt:** Adds `custom_read` and `custom_write` for register access [mtkclient/Library/DA/legacy/extension/legacy.py:17-24]().
- **XFlashExt:** Implements RPMB operations and SEJ (Secure Engine Junction) hardware crypto access [mtkclient/Library/DA/xflash/extension/xflash.py:21-34]().
- **XmlFlashExt:** Provides modern memory read/write and advanced security bypasses [mtkclient/Library/DA/mtk_daloader.py:21-21]().

For details on these custom commands, see [DA Extensions and Custom Commands](#4.4.4).

**Sources:** [mtkclient/Library/DA/legacy/extension/legacy.py:17-24](), [mtkclient/Library/DA/xflash/extension/xflash.py:21-34](), [mtkclient/Library/DA/mtk_daloader.py:19-21]()

---

# Page: Legacy DA Protocol

# Legacy DA Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk_api.py](mtk_api.py)
- [mtkclient/Library/DA/legacy/dalegacy_lib.py](mtkclient/Library/DA/legacy/dalegacy_lib.py)
- [mtkclient/Library/DA/legacy/extension/legacy.py](mtkclient/Library/DA/legacy/extension/legacy.py)
- [mtkclient/Library/DA/mtk_daloader.py](mtkclient/Library/DA/mtk_daloader.py)
- [mtkclient/Library/DA/storage.py](mtkclient/Library/DA/storage.py)
- [mtkclient/Library/DA/xflash/extension/xflash.py](mtkclient/Library/DA/xflash/extension/xflash.py)
- [mtkclient/payloads/mt6575_payload.bin](mtkclient/payloads/mt6575_payload.bin)

</details>



This document describes the `DALegacy` implementation used for communicating with older MediaTek chipsets (MT6572, MT6580, MT6582, MT8127, MT8163, etc.). The Legacy DA protocol uses binary command-based communication to perform flash operations, partition management, and device initialization.

For newer chipsets using packet-based protocols, see [XFlash DA Protocol](#4.4.2). For the latest XML-based protocol, see [XML DA Protocol](#4.4.3). For information on DA patching and custom commands, see [DA Extensions and Custom Commands](#4.4.4).

## Overview

The Legacy DA protocol (`DAmodes.LEGACY`, mode 3) is the oldest DA communication protocol in the MTKClient system. It is automatically selected for older chipset generations based on the `damode` field in the chip configuration (see [Hardware Configuration Database](#4.3)). 

The protocol supports:
- EMMC, NAND, NOR, and SDC flash storage types [mtkclient/Library/DA/storage.py:119-126]()
- Two-stage DA upload process (DA1 and DA2) [mtkclient/Library/DA/legacy/dalegacy_lib.py:554-668]()
- Special handling for IoT devices (MT6261, MT2523, MT7682, etc.) [mtkclient/Library/DA/legacy/dalegacy_lib.py:669-865]()
- Partition table reading via PMT (Partition Management Table) [mtkclient/Library/DA/legacy/dalegacy_lib.py:103-184]()
- Basic flash read/write/format operations [mtkclient/Library/DA/legacy/dalegacy_lib.py:982-1236]()

Sources: [mtkclient/Library/DA/legacy/dalegacy_lib.py:46-72](), [mtkclient/Library/DA/storage.py:119-126](), [mtkclient/Library/DA/mtk_daloader.py:51-52]()

## Architecture and Components

### DALegacy Class Structure

The `DALegacy` class is the main implementation of the legacy protocol, instantiated by `DAloader` when the chip configuration specifies legacy mode.

Title: DALegacy Class Relationship Diagram
```mermaid
graph TB
    ["DAloader (mtk_daloader.py)"] -- "instantiates" --> ["DALegacy (dalegacy_lib.py)"]
    
    ["DALegacy (dalegacy_lib.py)"] -- "uses" --> ["Cmd (dalegacy_param.py)"]
    ["DALegacy (dalegacy_lib.py)"] -- "uses" --> ["Rsp (dalegacy_param.py)"]
    ["DALegacy (dalegacy_lib.py)"] -- "uses" --> ["PortValues (dalegacy_param.py)"]
    ["DALegacy (dalegacy_lib.py)"] -- "uses" --> ["LegacyExt (extension/legacy.py)"]
    ["DALegacy (dalegacy_lib.py)"] -- "uses" --> ["Partition (partition.py)"]
    
    ["DALegacy (dalegacy_lib.py)"] -- "stores flash info" --> ["Legacy_Storage (storage.py)"]
    ["Legacy_Storage (storage.py)"] -- "contains" --> ["Legacy_NorInfo"]
    ["Legacy_Storage (storage.py)"] -- "contains" --> ["Legacy_NandInfo64"]
    ["Legacy_Storage (storage.py)"] -- "contains" --> ["Legacy_EmmcInfo"]
    ["Legacy_Storage (storage.py)"] -- "contains" --> ["Legacy_SdcInfo"]
    
    ["DALegacy (dalegacy_lib.py)"] -- "stores IoT flash info" --> ["IoTParam"]
    ["IoTParam"] -- "contains" --> ["NorInfoIoT"]
    ["IoTParam"] -- "contains" --> ["NandInfoIoT"]
    ["IoTParam"] -- "contains" --> ["EmmcInfoIoT"]
```

Sources: [mtkclient/Library/DA/legacy/dalegacy_lib.py:46-72](), [mtkclient/Library/DA/storage.py:119-126](), [mtkclient/Library/DA/mtk_daloader.py:14-20]()

### Command Set

The Legacy DA protocol uses single-byte command codes sent via USB/serial. Key commands are defined in the `Cmd` class:

| Command | Code | Description |
|---------|------|-------------|
| `SDMMC_READ_PMT_CMD` | 0xA5 | Read partition management table [mtkclient/Library/DA/legacy/dalegacy_lib.py:130]() |
| `READ_CMD` | 0xD6 | Read flash data [mtkclient/Library/DA/legacy/dalegacy_lib.py:1138]() |
| `SDMMC_WRITE_IMAGE_CMD` | 0x61 | Write image to flash [mtkclient/Library/DA/legacy/dalegacy_lib.py:982]() |
| `NAND_READPAGE_CMD` | 0xDF | Read NAND page with spare [mtkclient/Library/DA/legacy/dalegacy_lib.py:1154]() |
| `SDMMC_SWITCH_PART_CMD` | 0x60 | Switch EMMC partition [mtkclient/Library/DA/legacy/dalegacy_lib.py:961]() |
| `USB_CHECK_STATUS` | 0x72 | Check USB connection speed [mtkclient/Library/DA/legacy/dalegacy_lib.py:942]() |
| `USB_SETUP_PORT` | 0x72 | Configure USB port speed [mtkclient/Library/DA/legacy/dalegacy_lib.py:651]() |
| `FINISH_CMD` | 0xD9 | Finish operations and disconnect [mtkclient/Library/DA/legacy/dalegacy_lib.py:973]() |
| `READ_REG32_CMD` | 0x7A | Read 32-bit register [mtkclient/Library/DA/legacy/dalegacy_lib.py:86]() |
| `WRITE_REG32_CMD` | 0x7B | Write 32-bit register [mtkclient/Library/DA/legacy/dalegacy_lib.py:95]() |
| `GET_FAT_INFO_CMD` | 0xF0 | Get FAT filesystem info [mtkclient/Library/DA/legacy/dalegacy_lib.py:77]() |
| `ENABLE_DRAM` | 0xE8 | Enable DRAM configuration [mtkclient/Library/DA/legacy/dalegacy_lib.py:246]() |

Sources: [mtkclient/Library/DA/legacy/dalegacy_lib.py:51-101](), [mtkclient/Library/DA/legacy/dalegacy_param.py:1-16]()

## DA Upload Process

The Legacy DA upload process differs between standard devices and IoT devices. Both follow a two-stage model but with different initialization sequences.

### Standard Device Upload Sequence

Title: Standard Legacy DA Upload Flow
```mermaid
sequenceDiagram
    participant PL as "Preloader"
    participant DA1 as "DA Stage 1"
    participant Host as "DALegacy.upload_da1()"
    participant DA2 as "DA Stage 2"
    
    Note over Host: Load DA from loader file
    Host->>Host: "Read DA1 region"
    Host->>Host: "Read DA2 region"
    
    alt "Patching enabled"
        Host->>Host: "LegacyExt.patch_da2(da2)"
        Host->>Host: "DAloader.fix_hash(da1, da2_patched)"
    end
    
    Host->>PL: "send_da(da1)"
    PL-->>Host: "ACK"
    
    Host->>PL: "jump_da(da1)"
    PL->>DA1: "Execute DA1"
    
    DA1-->>Host: "0xC0 (sync byte)"
    
    DA1-->>Host: "NAND_INFO / EMMC_INFO"
    Host->>DA1: "ACK"
    
    alt "DRAM config needed (0xBC3)"
        DA1-->>Host: "DRAM info request"
        Host->>Host: "extract_emi(preloader)"
        Host->>DA1: "ENABLE_DRAM (0xE8)"
        Host->>DA1: "EMI config data"
    end
    
    Host->>Host: "brom_send(da2, stage=2)"
    Host->>DA2: "Upload DA2 binary"
    DA2-->>Host: "ACK per packet"
    
    Host->>Host: "read_flash_info()"
    Note over Host,DA2: "DA2 ready for flash operations"
```

Sources: [mtkclient/Library/DA/legacy/dalegacy_lib.py:554-668](), [mtkclient/Library/DA/legacy/extension/legacy.py:84-124](), [mtkclient/Library/DA/mtk_daloader.py:83-155]()

### IoT Device Upload Sequence

IoT devices (MT6261, MT2523, MT7682, MT7686, MT5932) use a specialized upload process in `upload_da_iot`. This includes environment setup and chipset-specific database lookups for memory configuration.

Sources: [mtkclient/Library/DA/legacy/dalegacy_lib.py:669-865](), [mtkclient/Library/DA/legacy/dalegacy_iot_flash_param.py:13-14]()

## Partition Table Reading

The `read_pmt()` function reads the Partition Management Table (PMT) from the device using command `SDMMC_READ_PMT_CMD` (0xA5).

Title: PMT Parsing Logic
```mermaid
graph TD
    ["read_pmt()"] -- "Command 0xA5" --> ["Receive partdata"]
    ["Receive partdata"] -- "Check offset 0x48" --> ["Format Detection"]
    
    ["Format Detection"] -- "0xFF marker" --> ["Extended Format (0x60 bytes)"]
    ["Format Detection"] -- "1-9 value" --> ["64-bit Format (0x58 bytes)"]
    ["Format Detection"] -- "Other" --> ["32-bit Format (0x4C bytes)"]
    
    ["Extended Format (0x60 bytes)"] --> ["Parse: Name, Size, Flags, Offset"]
    ["64-bit Format (0x58 bytes)"] --> ["Parse: Name, Size, Offset, Flags"]
    ["32-bit Format (0x4C bytes)"] --> ["Parse: Name, Size, Offset, Flags"]
```

Sources: [mtkclient/Library/DA/legacy/dalegacy_lib.py:103-184]()

## Flash Operations

### Flash Read Operation

The `readflash()` method handles data retrieval. It supports EMMC partition switching via `SDMMC_SWITCH_PART_CMD` (0x60) before issuing the `READ_CMD` (0xD6). For NAND storage, it can utilize `NAND_READPAGE_CMD` (0xDF) to include spare area data.

Sources: [mtkclient/Library/DA/legacy/dalegacy_lib.py:1131-1236](), [mtkclient/Library/DA/legacy/dalegacy_lib.py:961-970]()

### Flash Write Operation

The `writeflash()` method sends data in chunks (typically 0x100000 bytes). It calculates a 16-bit checksum for each packet using `crc_word()`.

Sources: [mtkclient/Library/DA/legacy/dalegacy_lib.py:982-1041](), [mtkclient/Library/DA/legacy/dalegacy_lib.py:42-43]()

## DA Patching and Extensions

The `LegacyExt` class provides capabilities to patch the DA2 binary in memory before it is uploaded. This is often used to bypass security checks or add custom functionality.

### Patching Mechanisms

1.  **Read Memory Patch**: `patch_da2_readmem` replaces the standard read routine with a custom implementation that allows reading arbitrary memory locations using `CUSTOM_READ` (0x29). [mtkclient/Library/DA/legacy/extension/legacy.py:46-82]()
2.  **Command F0 Patch**: Injects code to handle custom `0xF0` commands for advanced register access. [mtkclient/Library/DA/legacy/extension/legacy.py:93-124]()
3.  **Hash Fixing**: `fix_hash` updates the MD5, SHA1, or SHA256 hash of DA2 within the DA1 binary so the stage 1 loader accepts the modified stage 2. [mtkclient/Library/DA/mtk_daloader.py:141-155](), [mtkclient/Library/DA/legacy/extension/legacy.py:126-137]()

Sources: [mtkclient/Library/DA/legacy/extension/legacy.py:17-124](), [mtkclient/Library/DA/mtk_daloader.py:141-155]()

## Storage Configuration

The `Legacy_Storage` class and related structures manage the hardware parameters for different flash types detected by the Legacy DA.

| Storage Class | File Reference |
| :--- | :--- |
| `Legacy_NorInfo` | [mtkclient/Library/DA/legacy/dalegacy_flash_param.py:16-29]() |
| `Legacy_NandInfo64` | [mtkclient/Library/DA/legacy/dalegacy_flash_param.py:45-63]() |
| `Legacy_EmmcInfo` | [mtkclient/Library/DA/legacy/dalegacy_flash_param.py:84-118]() |
| `Legacy_SdcInfo` | [mtkclient/Library/DA/legacy/dalegacy_flash_param.py:136-149]() |

Sources: [mtkclient/Library/DA/storage.py:119-170](), [mtkclient/Library/DA/legacy/dalegacy_flash_param.py:1-150]()

---

# Page: XFlash DA Protocol

# XFlash DA Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtkclient/Library/DA/xflash/xflash_lib.py](mtkclient/Library/DA/xflash/xflash_lib.py)

</details>



## Purpose and Scope

The XFlash DA Protocol is a packet-based communication protocol used for mid-range MediaTek chipsets. It serves as the middle generation between the Legacy DA Protocol (for older chips) and the XML DA Protocol (for latest chips). XFlash is implemented by the `DAXFlash` class and provides flash read/write operations, device configuration, and security handling for chipsets in the MT6755-MT6893 range, including Helio P/G series and Dimensity 700-1000 devices.

For information about the older protocol generation, see [4.4.1 Legacy DA Protocol](). For the latest protocol generation, see [4.4.3 XML DA Protocol](). For custom commands and DA patching capabilities, see [4.4.4 DA Extensions and Custom Commands]().

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:28-66]()

## Architecture Overview

### DAXFlash Class

The `DAXFlash` class is the primary implementation of the XFlash protocol. It orchestrates all XFlash-specific operations including DA upload, device initialization, flash operations, and security handling.

```mermaid
graph TB
    DAXFlash["DAXFlash<br/>(xflash_lib.py)"]
    
    subgraph "Dependencies"
        Mtk["Mtk<br/>(mtk_class)"]
        DAconfig["DAconfig<br/>(daconfig)"]
        Port["Port Layer<br/>(usbwrite/usbread)"]
        XFlashExt["XFlashExt<br/>(extension/xflash)"]
        Partition["Partition<br/>(partition)"]
    end
    
    subgraph "Protocol Components"
        Cmd["Cmd<br/>(xflash_param)"]
        DataType["DataType<br/>(xflash_param)"]
        ChecksumAlg["ChecksumAlgorithm<br/>(xflash_param)"]
        FtSystemOSE["FtSystemOSE<br/>(xflash_param)"]
    end
    
    subgraph "Storage Info"
        EmmcInfo["EmmcInfo"]
        NandInfo["NandInfo"]
        NorInfo["NorInfo"]
        UfsInfo["UfsInfo"]
        RamInfo["RamInfo"]
    end
    
    DAXFlash --> Mtk
    DAXFlash --> DAconfig
    DAXFlash --> Port
    DAXFlash --> XFlashExt
    DAXFlash --> Partition
    
    DAXFlash --> Cmd
    DAXFlash --> DataType
    DAXFlash --> ChecksumAlg
    DAXFlash --> FtSystemOSE
    
    DAXFlash --> EmmcInfo
    DAXFlash --> NandInfo
    DAXFlash --> NorInfo
    DAXFlash --> UfsInfo
    DAXFlash --> RamInfo
```

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `extensions_address` | int | Memory address for DA extensions (0x4FFF0000) [mtkclient/Library/DA/xflash/xflash_lib.py:33]() |
| `cmd` | Cmd | Command definitions for XFlash protocol [mtkclient/Library/DA/xflash/xflash_lib.py:37]() |
| `data_type` | DataType | Data type constants for packet headers [mtkclient/Library/DA/xflash/xflash_lib.py:40]() |
| `xft` | XFlashExt | DA extension handler for custom operations [mtkclient/Library/DA/xflash/xflash_lib.py:66]() |
| `emmc/nand/nor/ufs` | Storage Info | Detected flash storage information [mtkclient/Library/DA/xflash/xflash_lib.py:46-49]() |
| `chipid` | Chipid | Hardware chip identification [mtkclient/Library/DA/xflash/xflash_lib.py:50]() |
| `daext` | bool | Whether DA extensions are successfully loaded [mtkclient/Library/DA/xflash/xflash_lib.py:43]() |

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:28-80](), [mtkclient/Library/DA/xflash/xflash_param.py:1-50]()

## Protocol Structure

### Packet Format

XFlash uses a structured packet format with magic headers for all communication:

```mermaid
graph LR
    subgraph "XFlash Packet Structure"
        Magic["Magic<br/>0xFEEEEEEF<br/>(4 bytes)"]
        DataType["DataType<br/>(4 bytes)"]
        Length["Length<br/>(4 bytes)"]
        Payload["Payload<br/>(variable)"]
    end
    
    Magic --> DataType
    DataType --> Length
    Length --> Payload
```

**Magic Values:**
- **Send Magic:** `0xFEEEEEEF` - Used in packet headers for data sent to device [mtkclient/Library/DA/xflash/xflash_lib.py:124-125]()
- **Command Magic:** Value from `self.cmd.MAGIC` - Used to prefix commands [mtkclient/Library/DA/xflash/xflash_lib.py:112-113]()

**Data Types:**
- `DT_PROTOCOL_FLOW` - Standard protocol flow packets [mtkclient/Library/DA/xflash/xflash_param.py:44]()
- Additional types defined in `DataType` class [mtkclient/Library/DA/xflash/xflash_param.py:43-48]()

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:102-128](), [mtkclient/Library/DA/xflash/xflash_lib.py:138-158](), [mtkclient/Library/DA/xflash/xflash_param.py:43-48]()

### Core Communication Methods

```mermaid
graph TB
    subgraph "Send Operations"
        xsend["xsend()<br/>Send data with magic header"]
        send_param["send_param()<br/>Send command parameters"]
        send_data["send_data()<br/>Send bulk data"]
        send_devctrl["send_devctrl()<br/>Send device control command"]
    end
    
    subgraph "Receive Operations"
        xread["xread()<br/>Read response with header"]
        status["status()<br/>Read status code"]
        rdword["rdword()<br/>Read 32-bit words"]
    end
    
    subgraph "Special Operations"
        ack["ack()<br/>Acknowledge packet"]
        sync["sync()<br/>Synchronize connection"]
    end
    
    xsend --> |"header + data"| USB["USB Write"]
    send_param --> xsend
    send_data --> USB
    send_devctrl --> xsend
    
    USB2["USB Read"] --> xread
    USB2 --> status
    xread --> rdword
```

**Method Details:**

| Method | Purpose | Packet Structure |
|--------|---------|------------------|
| `xsend(data, datatype)` | Send data with XFlash header | MAGIC + DataType + Length + Data [mtkclient/Library/DA/xflash/xflash_lib.py:102-115]() |
| `xread()` | Read response packet | Reads header, validates magic, returns payload [mtkclient/Library/DA/xflash/xflash_lib.py:117-128]() |
| `status()` | Read operation status | Returns status code (0 = success) [mtkclient/Library/DA/xflash/xflash_lib.py:138-158]() |
| `send_devctrl(cmd, param)` | Send device control command | DEVICE_CTRL → cmd → param → status [mtkclient/Library/DA/xflash/xflash_lib.py:190-206]() |
| `ack()` | Acknowledge received data | Sends PROTOCOL_FLOW packet with 0 payload [mtkclient/Library/DA/xflash/xflash_lib.py:85-101]() |

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:85-158](), [mtkclient/Library/DA/xflash/xflash_lib.py:190-206]()

## Initialization Sequence

### DA Upload Flow

The XFlash initialization follows a multi-stage process:

```mermaid
sequenceDiagram
    participant User
    participant DAXFlash
    participant Preloader
    participant Device
    
    User->>DAXFlash: upload_da()
    DAXFlash->>DAXFlash: Load DA1 from loader file
    
    alt Patching enabled
        DAXFlash->>DAXFlash: patch_da(da1, da2)
        Note over DAXFlash: Patches DA for custom commands
    end
    
    DAXFlash->>Preloader: send_da(da1_addr, da1_size, da1)
    Preloader->>Device: Upload DA1 binary
    
    DAXFlash->>Preloader: jump_da(da1_addr)
    Device->>DAXFlash: Sync byte 0xC0
    
    DAXFlash->>Device: sync() - CMD_SYNC_SIGNAL
    DAXFlash->>Device: setup_env() - CMD_SETUP_ENVIRONMENT
    DAXFlash->>Device: setup_hw_init() - CMD_SETUP_HW_INIT_PARAMS
    
    Device->>DAXFlash: SYNC_SIGNAL confirmation
    
    DAXFlash->>DAXFlash: get_connection_agent()
    
    alt Connection Agent = "brom"
        DAXFlash->>DAXFlash: send_emi(emi_config)
        Note over DAXFlash: DRAM initialization required
    end
    
    DAXFlash->>Device: boot_to(da2_addr, da2)
    Device->>DAXFlash: Boot confirmation
    
    DAXFlash->>Device: get_sla_status()
    
    alt SLA Enabled
        DAXFlash->>DAXFlash: handle_sla(da2)
        DAXFlash->>Device: set_remote_sec_policy(signature)
    end
    
    DAXFlash->>DAXFlash: reinit() - Read device info
    
    alt DA Patching succeeded
        DAXFlash->>Device: boot_to(extensions_addr, daext)
        Device->>DAXFlash: Extensions loaded
    end
```

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:944-992](), [mtkclient/Library/DA/xflash/xflash_lib.py:1089-1189]()

### Stage 1: DA1 Upload

The first stage uploads and executes DA1 (Download Agent stage 1):

**Key Steps:**
1. **Load DA binaries** from loader file [mtkclient/Library/DA/xflash/xflash_lib.py:948-965]()
2. **Optional patching** if `mtk.daloader.patch` is enabled [mtkclient/Library/DA/xflash/xflash_lib.py:966-970]()
3. **Send DA1** via preloader's `send_da()` method [mtkclient/Library/DA/xflash/xflash_lib.py:971]()
4. **Jump to DA1** and wait for sync byte `0xC0` [mtkclient/Library/DA/xflash/xflash_lib.py:973-976]()
5. **Sync with device** using `SYNC_SIGNAL` command [mtkclient/Library/DA/xflash/xflash_lib.py:978]()
6. **Setup environment** with logging and OS parameters [mtkclient/Library/DA/xflash/xflash_lib.py:981]()
7. **Hardware initialization** [mtkclient/Library/DA/xflash/xflash_lib.py:982]()

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:944-992]()

### Stage 2: Environment Setup

After DA1 is running, the environment is configured:

**setup_env() Parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `da_log_level` | From `daconfig.uartloglevel` | UART logging verbosity [mtkclient/Library/DA/xflash/xflash_lib.py:910]() |
| `log_channel` | 1 | Logging channel selection [mtkclient/Library/DA/xflash/xflash_lib.py:911]() |
| `system_os` | `OS_LINUX` (from FtSystemOSE) | Host operating system [mtkclient/Library/DA/xflash/xflash_lib.py:912]() |
| `ufs_provision` | 0x0 | UFS provisioning flags [mtkclient/Library/DA/xflash/xflash_lib.py:913]() |

**setup_hw_init() Parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `config` | 0x0 | No special hardware config [mtkclient/Library/DA/xflash/xflash_lib.py:922]() |

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:906-924]()

### Stage 3: Connection Agent and DRAM

The system determines the current boot stage:

**Connection Agents:**
- `"brom"` - Booted from BootROM, requires DRAM setup [mtkclient/Library/DA/xflash/xflash_lib.py:1099]()
- `"preloader"` - Booted from preloader, DRAM already initialized [mtkclient/Library/DA/xflash/xflash_lib.py:1099]()

**DRAM Initialization (if needed):**
```mermaid
graph LR
    Check["get_connection_agent()"]
    Check -->|"brom"| NeedDRAM["DRAM Setup Required"]
    Check -->|"preloader"| SkipDRAM["DRAM Already Setup"]
    
    NeedDRAM --> CheckEmi{"EMI config<br/>available?"}
    CheckEmi -->|Yes| SendEmi["send_emi(emi)"]
    CheckEmi -->|No| SearchPL["Search for matching<br/>preloader in filesystem"]
    
    SearchPL --> Extract["Extract EMI from<br/>matching preloader"]
    Extract --> SendEmi
    
    SendEmi --> Done["DRAM Initialized"]
    SkipDRAM --> Done
```

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:1099-1143](), [mtkclient/Library/DA/xflash/xflash_lib.py:248-267]()

### Stage 4: DA2 Upload and SLA

Upload stage 2 and handle security:

**DA2 Boot:**
1. Check for **Carbonara exploit** opportunity [mtkclient/Library/DA/xflash/xflash_lib.py:1148-1154]()
2. Boot to DA2 address with `boot_to()` [mtkclient/Library/DA/xflash/xflash_lib.py:1156]()
3. Check **SLA (Security Lifecycle Assurance) status** [mtkclient/Library/DA/xflash/xflash_lib.py:1159]()

**SLA Handling:**

If SLA is enabled, the system attempts various bypass techniques:

```mermaid
graph TD
    SLA["SLA Enabled"]
    
    SLA --> CheckLoader{"Loader type?"}
    
    CheckLoader -->|"lake/tides/moon"| Lake["Try hardcoded<br/>lake signature"]
    CheckLoader -->|"motorola/lamu"| Moto["Try hardcoded<br/>lamu signature"]
    CheckLoader -->|"Other"| RSA["Find RSA key<br/>in DA2 binary"]
    
    Lake --> LakeSig["0x62737010... signature"]
    Moto --> MotoSig["0x65E9F25C... signature"]
    
    RSA --> HasKey{"Key found?"}
    HasKey -->|Yes| GenFW["Generate signature<br/>from dev_fw_info"]
    HasKey -->|No| Dummy["Try dummy auth<br/>0x00 * 0x100"]
    
    LakeSig --> Send["set_remote_sec_policy()"]
    MotoSig --> Send
    GenFW --> Send
    Dummy --> Send
    
    Send --> Check{"Accepted?"}
    Check -->|Yes| Success["SLA Bypassed"]
    Check -->|No| NextTry["Try next method"]
```

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:1032-1087](), [mtkclient/Library/DA/xflash/xflash_lib.py:1159-1165]()

### Stage 5: Device Reinitialization

After successful DA2 boot, device information is gathered:

**reinit() Operations:**

| Operation | Method | Information Retrieved |
|-----------|--------|----------------------|
| RAM Info | `get_ram_info()` | SRAM and DRAM base addresses and sizes [mtkclient/Library/DA/xflash/xflash_lib.py:1003]() |
| eMMC Info | `get_emmc_info()` | Block size, boot/user/GP partitions, CID, firmware version [mtkclient/Library/DA/xflash/xflash_lib.py:1004]() |
| NAND Info | `get_nand_info()` | Page size, block size, spare size, total size, NAND ID [mtkclient/Library/DA/xflash/xflash_lib.py:1005]() |
| NOR Info | `get_nor_info()` | Page size, available size [mtkclient/Library/DA/xflash/xflash_lib.py:1006]() |
| UFS Info | `get_ufs_info()` | Block size, LU sizes, CID, firmware version, serial [mtkclient/Library/DA/xflash/xflash_lib.py:1007]() |
| Chip ID | `get_chip_id()` | HW code, sub-code, version, SW version, chip evolution [mtkclient/Library/DA/xflash/xflash_lib.py:1008]() |
| DA Version | `get_da_version()` | DA version string [mtkclient/Library/DA/xflash/xflash_lib.py:1010]() |
| Random ID | `get_random_id()` | Device random identifier [mtkclient/Library/DA/xflash/xflash_lib.py:1011]() |
| USB Speed | `get_usb_speed()` | Current USB connection speed [mtkclient/Library/DA/xflash/xflash_lib.py:1016]() |

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:994-1027](), [mtkclient/Library/DA/xflash/xflash_lib.py:1166]()

## Device Control Commands

### Command Categories

The XFlash protocol provides extensive device control through `send_devctrl()`:

```mermaid
graph TB
    subgraph "Information Commands"
        GET_CHIP_ID["GET_CHIP_ID<br/>Hardware identification"]
        GET_DA_VERSION["GET_DA_VERSION<br/>DA version string"]
        GET_RAM_INFO["GET_RAM_INFO<br/>SRAM/DRAM layout"]
        GET_EMMC_INFO["GET_EMMC_INFO<br/>eMMC configuration"]
        GET_NAND_INFO["GET_NAND_INFO<br/>NAND configuration"]
        GET_NOR_INFO["GET_NOR_INFO<br/>NOR configuration"]
        GET_UFS_INFO["GET_UFS_INFO<br/>UFS configuration"]
        GET_RANDOM_ID["GET_RANDOM_ID<br/>Device unique ID"]
        GET_HRID["GET_HRID<br/>Human-readable ID"]
    end
    
    subgraph "Configuration Commands"
        SET_RESET_KEY["SET_RESET_KEY<br/>Reset key configuration"]
        SET_META_BOOT_MODE["SET_META_BOOT_MODE<br/>Meta mode settings"]
        SET_CHECKSUM_LEVEL["SET_CHECKSUM_LEVEL<br/>Checksum validation"]
        SET_BATTERY_OPT["SET_BATTERY_OPT<br/>Power options"]
        SWITCH_USB_SPEED["SWITCH_USB_SPEED<br/>USB speed switching"]
    end
    
    subgraph "Security Commands"
        SLA_ENABLED_STATUS["SLA_ENABLED_STATUS<br/>SLA check"]
        SET_REMOTE_SEC_POLICY["SET_REMOTE_SEC_POLICY<br/>Security signature"]
        GET_RPMB_STATUS["GET_RPMB_STATUS<br/>RPMB state"]
    end
    
    subgraph "Storage Commands"
        GET_PARTITION_TBL_CATA["GET_PARTITION_TBL_CATA<br/>GPT vs PMT"]
        GET_PACKET_LENGTH["GET_PACKET_LENGTH<br/>Optimal transfer size"]
        DA_STOR_LIFE_CYCLE_CHECK["DA_STOR_LIFE_CYCLE_CHECK<br/>Storage health"]
    end
```

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:187-206](), [mtkclient/Library/DA/xflash/xflash_lib.py:327-666]()

### Storage Information Retrieval

Each storage type has a dedicated getter method:

**eMMC Information (`get_emmc_info`):**

Response structure (96+ bytes):
```
Offset | Size | Field
-------|------|-------
0x00   | 4    | type (0 = none, 1 = present)
0x04   | 4    | block_size
0x08   | 8    | boot1_size
0x10   | 8    | boot2_size
0x18   | 8    | rpmb_size
0x20   | 8    | gp1_size
0x28   | 8    | gp2_size
0x30   | 8    | gp3_size
0x38   | 8    | gp4_size
0x40   | 8    | user_size
0x48   | 16   | cid (card identification)
0x58   | 8    | fwver (firmware version)
0x60   | var  | unknown/reserved
```

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:437-475]()

**UFS Information (`get_ufs_info`):**

Response structure:
```
Offset | Size | Field
-------|------|-------
0x00   | 4    | type
0x04   | 4    | block_size
0x08   | 8    | lu2_size
0x10   | 8    | lu1_size
0x18   | 8    | lu0_size
0x20   | 16   | cid
0x30+  | 4    | fwver (offset 22 in buffer)
0x3A+  | 12   | serial (offset 30 in buffer)
```

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:532-566]()

**NAND Information (`get_nand_info`):**

Response structure (45+ bytes):
```
Offset | Size | Field
-------|------|-------
0x00   | 4    | type
0x04   | 4    | page_size
0x08   | 4    | block_size
0x0C   | 4    | spare_size
0x10   | 8    | total_size
0x18   | 8    | available_size
0x20   | 1    | nand_bmt_exist
0x21   | 12   | nand_id
```

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:477-505]()

## Flash Operations

### Read Operation Flow

The `readflash()` method implements packet-based flash reading:

```mermaid
sequenceDiagram
    participant App
    participant DAXFlash
    participant Device
    participant File
    
    App->>DAXFlash: readflash(addr, length, filename)
    DAXFlash->>DAXFlash: get_storage(parttype, length)
    DAXFlash->>DAXFlash: get_packet_length()
    
    DAXFlash->>Device: cmd_read_data(addr, size, storage, parttype)
    Note over Device: Prepares read operation
    
    loop For each chunk
        Device->>DAXFlash: Header (12 bytes)<br/>magic + datatype + length
        
        alt Valid magic 0xFEEEEEEF
            Device->>DAXFlash: Data packet (slength bytes)
            DAXFlash->>File: Write chunk to file
            DAXFlash->>Device: ack() - Acknowledge
        else Invalid or status packet
            Note over DAXFlash: slength = 4 indicates status
            DAXFlash->>DAXFlash: Check status flag
        end
    end
    
    Device->>DAXFlash: Final status packet
    DAXFlash->>App: Return success/buffer
```

**Key Implementation Details:**

1. **Storage Resolution:** Converts `parttype` to storage type and validates length [mtkclient/Library/DA/xflash/xflash_lib.py:704-717]()
2. **Optimal Packet Size:** Uses `get_packet_length()` to determine best chunk size [mtkclient/Library/DA/xflash/xflash_lib.py:720-721]()
3. **Read Command:** Sends `READ_DATA` with storage parameters [mtkclient/Library/DA/xflash/xflash_lib.py:725]()
4. **Packet Loop:** Reads header, validates magic `0xFEEEEEEF`, reads data [mtkclient/Library/DA/xflash/xflash_lib.py:727-765]()
5. **Acknowledgment:** Sends ACK after each chunk [mtkclient/Library/DA/xflash/xflash_lib.py:752]()
6. **Threaded Writing:** Uses background thread for file writes to maintain USB throughput [mtkclient/Library/DA/xflash/xflash_lib.py:710-712]()

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:703-803]()

### Write Operation Flow

The `writeflash()` method implements packet-based flash writing:

```mermaid
sequenceDiagram
    participant App
    participant DAXFlash
    participant Device
    participant File
    
    App->>DAXFlash: writeflash(addr, length, filename)
    DAXFlash->>File: Open file and validate size
    DAXFlash->>DAXFlash: Align length to 512 bytes
    DAXFlash->>DAXFlash: get_storage(parttype, length)
    DAXFlash->>DAXFlash: get_packet_length()
    
    DAXFlash->>Device: cmd_write_data(addr, length, storage, parttype)
    Device->>DAXFlash: Status 0x0 (ready)
    
    loop For each packet
        DAXFlash->>File: Read chunk (up to write_packet_size)
        DAXFlash->>DAXFlash: Pad to 512-byte boundary
        DAXFlash->>DAXFlash: Calculate checksum (sum & 0xFFFF)
        DAXFlash->>Device: send_param([0, checksum, data])
        Device->>DAXFlash: Status (0x0 = continue)
    end
    
    Device->>DAXFlash: Final status 0x0
    DAXFlash->>Device: CC_OPTIONAL_DOWNLOAD_ACT
    DAXFlash->>App: Return success
```

**Key Implementation Details:**

1. **File Handling:** Opens file and validates existence [mtkclient/Library/DA/xflash/xflash_lib.py:836-843]()
2. **512-byte Alignment:** Pads data to sector boundaries [mtkclient/Library/DA/xflash/xflash_lib.py:844-846]()
3. **Write Command:** Sends `WRITE_DATA` with storage parameters [mtkclient/Library/DA/xflash/xflash_lib.py:858]()
4. **Checksum Calculation:** Simple sum of all bytes masked to 16 bits [mtkclient/Library/DA/xflash/xflash_lib.py:874]()
5. **Parameter Format:** `[flag=0, checksum, data]` [mtkclient/Library/DA/xflash/xflash_lib.py:875]()
6. **Completion:** Sends optional download action command [mtkclient/Library/DA/xflash/xflash_lib.py:882]()

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:832-898]()

### Command Structure for Read/Write

Both read and write operations use storage-specific parameters:

**cmd_read_data() / cmd_write_data() Parameters:**

| Field | Type | Description |
|-------|------|-------------|
| `storage` | I (4 bytes) | Storage type (1=eMMC, 2=NAND, 3=NOR, 4=UFS) |
| `parttype` | I (4 bytes) | Partition type (boot1=1, boot2=2, user=8, etc.) |
| `addr` | Q (8 bytes) | Start address/offset |
| `size` | Q (8 bytes) | Number of bytes to read/write |
| **NandExtension** | | Additional NAND-specific parameters |
| `cellusage` | I (4 bytes) | Cell usage type |
| `addr_type` | I (4 bytes) | Address type |
| `bin_type` | I (4 bytes) | Binary type |
| `region` | I (4 bytes) | Region identifier |
| `format_level` | I (4 bytes) | Format level |
| `sys_slc_percent` | I (4 bytes) | System SLC percentage |
| `usr_slc_percent` | I (4 bytes) | User SLC percentage |
| `phy_max_size` | I (4 bytes) | Physical max size |

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:667-701](), [mtkclient/Library/DA/xflash/xflash_flash_param.py:1-50]()

### Format Operation

The `formatflash()` method erases flash regions:

**Format Command Flow:**
1. Resolve storage and partition type [mtkclient/Library/DA/xflash/xflash_lib.py:347-350]()
2. Send `FORMAT` command [mtkclient/Library/DA/xflash/xflash_lib.py:354]()
3. Send parameters with NandExtension [mtkclient/Library/DA/xflash/xflash_lib.py:360-363]()
4. Wait for status updates [mtkclient/Library/DA/xflash/xflash_lib.py:366-369]()
   - `0x40040004` (STATUS_CONTINUE) - In progress, sleep for status milliseconds
   - `0x40040005` (STATUS_COMPLETE) - Format complete

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:345-378]()

## Security Features

### SLA (Security Lifecycle Assurance)

SLA provides cryptographic validation of DA signatures:

**SLA Detection and Bypass:**

The `handle_sla()` method attempts multiple bypass strategies:

1. **Hardcoded Signatures:**
   - **Lake/Tides/Moon devices:** Uses hardcoded signature `0x62737010...` [mtkclient/Library/DA/xflash/xflash_lib.py:1039-1048]()
   - **Motorola/Lamu devices:** Uses hardcoded signature `0x65E9F25C...` [mtkclient/Library/DA/xflash/xflash_lib.py:1049-1058]()

2. **Dynamic Signature Generation:**
   - Finds RSA key in DA2 binary by searching for known public key `n` values [mtkclient/Library/DA/xflash/xflash_lib.py:1033-1038]()
   - Retrieves device firmware info via `get_dev_fw_info()` [mtkclient/Library/DA/xflash/xflash_lib.py:1073]()
   - Generates signature using `generate_da_sla_signature()` from firmware data [mtkclient/Library/DA/xflash/xflash_lib.py:1076]()

3. **Fallback Methods:**
   - Motorola-specific RSA keys from `da_sla_keys` [mtkclient/Library/DA/xflash/xflash_lib.py:1060-1071]()
   - Dummy authentication with null signature [mtkclient/Library/DA/xflash/xflash_lib.py:1083-1086]()

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:1032-1087](), [mtkclient/Library/Auth/sla.py]()

### DA Patching

The `patch_da()` method enables custom command injection:

```mermaid
graph LR
    Original["Original DA1/DA2"]
    
    Original --> Check{"Patch enabled?"}
    
    Check -->|Yes| ComputeHash["compute_hash_pos()<br/>Find hash location"]
    Check -->|No| Unpatched["Use original DA2<br/>minus signature"]
    
    ComputeHash --> PatchDA1["xft.patch_da1()<br/>Modify DA1 code"]
    PatchDA1 --> PatchDA2["xft.patch_da2()<br/>Modify DA2 code"]
    PatchDA2 --> FixHash["fix_hash()<br/>Recalculate hash"]
    
    FixHash --> Patched["Patched DA<br/>with custom commands"]
    Unpatched --> Stock["Stock DA"]
```

**Patching Process:**
1. Extract DA signature lengths [mtkclient/Library/DA/xflash/xflash_lib.py:928-930]()
2. Compute hash position in DA [mtkclient/Library/DA/xflash/xflash_lib.py:931-932]()
3. Patch DA1 code via `XFlashExt.patch_da1()` [mtkclient/Library/DA/xflash/xflash_lib.py:934]()
4. Patch DA2 code via `XFlashExt.patch_da2()` [mtkclient/Library/DA/xflash/xflash_lib.py:935]()
5. Recalculate and fix hash [mtkclient/Library/DA/xflash/xflash_lib.py:936]()
6. Trim DA2 to hash length [mtkclient/Library/DA/xflash/xflash_lib.py:938]()

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:926-942]()

### Reset and Meta Mode

**Reset Key Configuration:**

The `set_reset_key()` configures device reset behavior:
- `0x0` - Default (no special reset)
- `0x50` - Reset option one
- `0x68` - Reset option two (default used in initialization) [mtkclient/Library/DA/xflash/xflash_lib.py:203-206]()

**Meta Boot Mode:**

The `set_meta()` configures META mode for factory testing [mtkclient/Library/DA/xflash/xflash_lib.py:208-236]():

| Mode | boot_mode | com_type | com_id | Description |
|------|-----------|----------|--------|-------------|
| "off" | 0x00 | 0x00 | 0x00 | Normal boot |
| "uart" | 0x01 | 0x01 | 0x00 | META via UART |
| "usb" | 0x01 | 0x02 | 0x00 | META via USB |

**com_id Values:**
- `0x00` - Single interface (META + ADB)
- `0x01` - Composite device (META only, ADB disabled)
- `0x02` - No META, ADB enabled
- `0x03` - No META, ADB disabled

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:203-236]()

## Advanced Features

### USB Speed Switching

XFlash can switch USB connection speed for better throughput:

**Speed Detection and Upgrade:**
1. Initial connection detected via `get_usb_speed()` [mtkclient/Library/DA/xflash/xflash_lib.py:1016]()
2. If `"full-speed"` detected and reconnect enabled [mtkclient/Library/DA/xflash/xflash_lib.py:1017]()
3. Call `set_usb_speed()` to request higher speed [mtkclient/Library/DA/xflash/xflash_lib.py:1020]()
4. Close USB connection [mtkclient/Library/DA/xflash/xflash_lib.py:1021]()
5. Wait and reconnect [mtkclient/Library/DA/xflash/xflash_lib.py:1022-1024]()
6. Enable fast mode on port [mtkclient/Library/DA/xflash/xflash_lib.py:1026]()

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:1016-1027](), [mtkclient/Library/DA/xflash/xflash_lib.py:644-665]()

### Shutdown Modes

The `shutdown()` method provides controlled device shutdown [mtkclient/Library/DA/xflash/xflash_lib.py:805-830]():

**ShutDownModes Enum:**
- `NORMAL = 0` - Standard shutdown
- `HOME_SCREEN = 1` - Reboot to home screen
- `FASTBOOT = 2` - Reboot to fastboot mode

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `async_mode` | int | Asynchronous shutdown (0=sync, 1=async) |
| `dl_bit` | int | Download mode bit |
| `bootmode` | ShutDownModes | Target boot mode |
| `enablewdt` | int | Enable watchdog timer (0=disable) |
| `dont_resetrtc` | int | Preserve RTC (0=reset) |
| `leaveusb` | int | Keep USB connected (0=disconnect) |

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:805-830]()

### Partition Table Support

XFlash supports both GPT and PMT partition schemes:

**get_partition_table_category():**
- Returns `"GPT"` (0x64) for GUID Partition Table [mtkclient/Library/DA/xflash/xflash_lib.py:614]()
- Returns `"PMT"` (0x65) for MediaTek Partition Management Table [mtkclient/Library/DA/xflash/xflash_lib.py:616]()
- Returns `0` if unable to determine

The `read_pmt()` method delegates to the `Partition` class for PMT parsing [mtkclient/Library/DA/xflash/xflash_lib.py:160-161]().

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:610-618](), [mtkclient/Library/DA/xflash/xflash_lib.py:160-161]()

### DA Extensions Loading

If DA patching succeeds, XFlash attempts to load extensions:

```mermaid
graph TB
    PatchSuccess["DA Patching Successful"]
    
    PatchSuccess --> GenExt["xft.patch()<br/>Generate extension binary"]
    GenExt --> BootExt["boot_to(extensions_address, daextdata)"]
    
    BootExt --> SendAck["send_devctrl(CUSTOM_ACK)"]
    SendAck --> CheckAck{"Response = 0xA1A2A3A4?"}
    
    CheckAck -->|Yes| Success["Extensions loaded<br/>daext = True"]
    CheckAck -->|No| Fail["Extensions failed<br/>daext = False"]
    
    Success --> SetStorage["custom_set_storage(ufs)"]
    Success --> GenKeys{"generatekeys<br/>enabled?"}
    
    GenKeys -->|Yes| DoGenKeys["xft.generate_keys()"]
```

**Extension Address:** `0x4FFF0000` (configurable via `extensions_address` [mtkclient/Library/DA/xflash/xflash_lib.py:33]())

**Custom ACK Value:** `0xA1A2A3A4` confirms successful extension initialization [mtkclient/Library/DA/xflash/extension/xflash.py]().

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:1167-1185]()

## Error Handling

### Status Codes

XFlash uses 32-bit status codes to indicate operation results:

| Status Code | Meaning |
|-------------|---------|
| `0x00000000` | Success |
| `0x40040004` | STATUS_CONTINUE (operation in progress) |
| `0x40040005` | STATUS_COMPLETE (operation finished) |
| `0xC0010004` | Command not supported |
| `0xC0020053` | Anti-rollback error (terminates process) |
| `0xC0040050` | Parameter error |
| `0xC0070004` | Data send error |

**Error Handler:**

The `ErrorHandler` class (via `self.eh` [mtkclient/Library/DA/xflash/xflash_lib.py:53]()) provides human-readable status messages. All operations check status and log errors via `self.error(self.eh.status(status))`.

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:138-158](), [mtkclient/Library/DA/xflash/xflash_lib.py:176-185](), [mtkclient/Library/error.py]()

### Critical Errors

**Anti-Rollback Detection:**

If status `0xC0020053` is received, the system immediately exits:
```python
if status == 0xc0020053:
    # Anti roll back DA error
    sys.exit(1)
```

This prevents operation on devices with newer firmware that blocks older DA versions.

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:182-184]()

## Summary

The XFlash DA Protocol provides a robust, packet-based interface for mid-range MediaTek chipsets. Key characteristics:

- **Packet Structure:** Magic header `0xFEEEEEEF` + DataType + Length + Payload
- **Multi-Stage Boot:** DA1 → Environment Setup → DA2 → Extensions
- **Storage Support:** eMMC, NAND, NOR, UFS with unified command interface
- **Security:** SLA signature validation with multiple bypass strategies
- **Extensibility:** DA patching enables custom command injection
- **Optimization:** Packet length negotiation and USB speed switching

The protocol bridges between the simpler Legacy DA (for older chips) and the more complex XML DA (for latest chips), providing a balance of functionality and compatibility for mid-range devices.

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:1-1227]()

---

# Page: XML DA Protocol

# XML DA Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtkclient/Library/DA/xmlflash/xml_lib.py](mtkclient/Library/DA/xmlflash/xml_lib.py)
- [mtkclient/Library/DA/xmlflash/xml_param.py](mtkclient/Library/DA/xmlflash/xml_param.py)

</details>



## Purpose and Scope

This document describes the XML-based Download Agent (DA) protocol used by `mtkclient` for the latest generation of MediaTek chipsets (MT6983 and newer, including Dimensity 9000+ series). The XML DA protocol is the third and most modern DA protocol generation, featuring text-based XML commands, 64-bit architecture support, and advanced security mechanisms.

The implementation is primarily contained within the `DAXML` class in [mtkclient/Library/DA/xmlflash/xml_lib.py:84-110]().

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:1-110](), [mtkclient/Library/DA/xmlflash/xml_lib.py:84-110]()

---

## Protocol Overview

### Packet Format

The XML DA protocol uses a custom packet format with a magic header for all communication. Each packet consists of a 12-byte or 16-byte header followed by variable-length data.

```mermaid
graph LR
    subgraph "Packet Structure (xsend/xread)"
        Magic["Magic<br/>0xFEEEEEEF<br/>(4 bytes)"]
        DataType["DataType<br/>(4 bytes)"]
        Length["Length<br/>(4 bytes)"]
        Priority["Priority<br/>(Optional 4 bytes)"]
        Payload["Payload<br/>(variable)"]
    end
    
    Magic --> DataType
    DataType --> Length
    Length --> Priority
    Priority --> Payload
```

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:112-136](), [mtkclient/Library/DA/xmlflash/xml_lib.py:137-156]()

### Data Types

The protocol distinguishes between different data types through the `DataType` field, defined in the `DataType` class:

| Constant | Value | Description |
|-----------|-------|-------------|
| `DT_PROTOCOL_FLOW` | 1 | Protocol control messages (default) [mtkclient/Library/DA/xmlflash/xml_param.py:7]() |
| `DT_MESSAGE` | 2 | DA log messages/UART output [mtkclient/Library/DA/xmlflash/xml_param.py:8]() |
| `DT_NONE` | -1 | No data type specified [mtkclient/Library/DA/xmlflash/xml_param.py:9]() |

**Sources:** [mtkclient/Library/DA/xmlflash/xml_param.py:6-9](), [mtkclient/Library/DA/xmlflash/xml_lib.py:124-135]()

### Communication Primitives

The `DAXML` class provides low-level communication methods:

- **`xsend(data, datatype, is64bit)`**: Sends data with the `0xFEEEEEEF` magic header. It handles integer packing (32-bit or 64-bit) and string null-termination [mtkclient/Library/DA/xmlflash/xml_lib.py:137-156]().
- **`xread()`**: Reads a complete packet, validates the magic `0xFEEEEEEF`, and processes `DT_MESSAGE` packets by appending them to `self.config.uartlog` [mtkclient/Library/DA/xmlflash/xml_lib.py:112-136]().
- **`ack()`**, **`ack_value(length)`**, **`ack_text(text)`**: Specialized response helpers that format strings like `OK`, `OK@0x...`, or `OK@...` [mtkclient/Library/DA/xmlflash/xml_lib.py:158-165]().

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:112-165]()

---

## DAXML Class Architecture

```mermaid
graph TB
    subgraph "DAXML Class Entity Space"
        DAXML["DAXML (xml_lib.py)"]
        XMLCmd["XMLCmd (xml_cmd.py)"]
        XmlFlashExt["XmlFlashExt (extension/v6.py)"]
        Partition["Partition (partition.py)"]
        Carbonara["Carbonara (Exploit/carbonara.py)"]
        Heapbait["Heapbait (Exploit/heapbait.py)"]
    end
    
    subgraph "Internal Components"
        ErrorHandler["ErrorHandler"]
        PathConfig["PathConfig"]
    end
    
    subgraph "Hardware Interface"
        Port["mtk.port"]
        USB["usbwrite / usbread"]
    end
    
    DAXML --> XMLCmd
    DAXML --> XmlFlashExt
    DAXML --> Partition
    DAXML --> Carbonara
    DAXML --> Heapbait
    DAXML --> ErrorHandler
    DAXML --> PathConfig
    
    DAXML --> Port
    Port --> USB
```

### Key Class Members

| Member | Type | Purpose |
|--------|------|---------|
| `cmd` | `XMLCmd` | Generates XML-formatted command strings [mtkclient/Library/DA/xmlflash/xml_lib.py:88]() |
| `xmlft` | `XmlFlashExt` | Extension handler for v6+ custom commands [mtkclient/Library/DA/xmlflash/xml_lib.py:110]() |
| `partition` | `Partition` | High-level partition management [mtkclient/Library/DA/xmlflash/xml_lib.py:104]() |
| `carbonara` | `Carbonara` | DA1/DA2 patching exploit [mtkclient/Library/DA/xmlflash/xml_lib.py:109]() |
| `daext` | `bool` | Flag indicating if DA extensions are active [mtkclient/Library/DA/xmlflash/xml_lib.py:91]() |

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:84-110]()

---

## DA Initialization and Environment

Before performing flash operations, the DA requires environment setup and hardware notification.

### Environment Setup

The `setup_env()` method configures the DA runtime:
- Maps Python logging levels to DA `LogLevel` (TRACE, DEBUG, INFO, WARN, ERROR) [mtkclient/Library/DA/xmlflash/xml_lib.py:168-179]().
- Sets the system OS to `OS_LINUX` [mtkclient/Library/DA/xmlflash/xml_lib.py:180]().
- Sends `cmd_set_runtime_parameter` with version "1.1" and battery auto-detection [mtkclient/Library/DA/xmlflash/xml_lib.py:182-185]().

### Hardware Initialization

`setup_hw_init()` notifies the DA of supported host commands:
- Declares support for `CMD:DOWNLOAD-FILE`, `CMD:FILE-SYS-OPERATION`, `CMD:PROGRESS-REPORT`, and `CMD:UPLOAD-FILE` [mtkclient/Library/DA/xmlflash/xml_lib.py:308-312]().
- Executes `cmd_notify_init_hw()` [mtkclient/Library/DA/xmlflash/xml_lib.py:314]().

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:167-186](), [mtkclient/Library/DA/xmlflash/xml_lib.py:307-315](), [mtkclient/Library/DA/xmlflash/xml_param.py:19-25]()

---

## Command-Response Pattern

### Response Parsing

The protocol uses text-based XML responses wrapped in the binary packet format. `get_response()` handles the extraction of this data [mtkclient/Library/DA/xmlflash/xml_lib.py:202-218]().

```mermaid
graph TD
    subgraph "get_command_result Logic"
        Read["xread()"]
        GetResp["get_response()"]
        Parse{XML Tag?}
        
        START["CMD:START"]
        END["CMD:END"]
        DWN["CMD:DOWNLOAD-FILE"]
        UP["CMD:UPLOAD-FILE"]
        FS["CMD:FILE-SYS-OPERATION"]
        PROG["CMD:PROGRESS-REPORT"]
    end
    
    Read --> GetResp
    GetResp --> Parse
    Parse -->|&lt;command&gt;| START
    Parse -->|&lt;command&gt;| END
    Parse -->|&lt;command&gt;| DWN
    Parse -->|&lt;command&gt;| UP
    Parse -->|&lt;command&gt;| FS
    Parse -->|&lt;command&gt;| PROG
```

### Key Response Objects

When `get_command_result()` parses a response, it returns specific helper objects:

- **`DwnFile`**: Contains checksum, target file info, and packet length for writes [mtkclient/Library/DA/xmlflash/xml_lib.py:71-82]().
- **`UpFile`**: Contains checksum and source info for reads [mtkclient/Library/DA/xmlflash/xml_lib.py:58-69]().
- **`FileSysOp`**: Used for file system queries or size negotiations [mtkclient/Library/DA/xmlflash/xml_lib.py:49-56]().

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:49-82](), [mtkclient/Library/DA/xmlflash/xml_lib.py:353-433]()

---

## SLA Authentication

Security Lifecycle Assurance (SLA) is handled via `check_sla()` and `handle_sla()`.

1. **`check_sla()`**: Queries the system property `DA.SLA`. If the response is not "DISABLED", SLA is required [mtkclient/Library/DA/xmlflash/xml_lib.py:822-835]().
2. **Key Extraction**: The client searches the DA2 binary for known RSA public keys by matching the modulus `n` retrieved from device info [mtkclient/Library/DA/xmlflash/xml_lib.py:642-658]().
3. **Signature Generation**: Uses `generate_da_sla_signature()` to sign the random nonce provided by the device [mtkclient/Library/DA/xmlflash/xml_lib.py:660-664]().
4. **`handle_sla(data)`**: Sends the `cmd_security_set_flash_policy` with the generated signature [mtkclient/Library/DA/xmlflash/xml_lib.py:586-607]().

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:586-607](), [mtkclient/Library/DA/xmlflash/xml_lib.py:642-664](), [mtkclient/Library/DA/xmlflash/xml_lib.py:822-835]()

---

## Flash Operations

### Read Flash (`readflash`)

The reading process involves negotiating a source file via the DA and then streaming data.

1. Calls `cmd_read_flash` with the address, length, and storage type [mtkclient/Library/DA/xmlflash/xml_lib.py:892-911]().
2. The DA responds with a `CMD:UPLOAD-FILE` (an `UpFile` object) [mtkclient/Library/DA/xmlflash/xml_lib.py:913]().
3. `download_raw()` is called to pull the binary data [mtkclient/Library/DA/xmlflash/xml_lib.py:492-543]().
4. Data is read in chunks using `get_response_data()` and acknowledged with `ack()` [mtkclient/Library/DA/xmlflash/xml_lib.py:516-523]().

### Write Flash (`writeflash`)

Writing follows a multi-step handshake:

1. Calls `cmd_write_flash` [mtkclient/Library/DA/xmlflash/xml_lib.py:917-943]().
2. The DA requests file size via `CMD:FILE-SYS-OPERATION`. The client responds with `ack_value(length)` [mtkclient/Library/DA/xmlflash/xml_lib.py:947-949]().
3. The DA sends `CMD:DOWNLOAD-FILE` (`DwnFile` object) [mtkclient/Library/DA/xmlflash/xml_lib.py:951]().
4. `upload()` transmits the data chunks [mtkclient/Library/DA/xmlflash/xml_lib.py:440-490]().

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:440-543](), [mtkclient/Library/DA/xmlflash/xml_lib.py:892-959]()

---

## Hardware Information Retrieval

### `get_hw_info()`

This function populates the `daconfig.storage` configuration by parsing an XML hardware report from the device [mtkclient/Library/DA/xmlflash/xml_lib.py:748-820]().

| Component | Information Parsed |
|-----------|--------------------|
| **General** | RAM size, Battery voltage, Random ID [mtkclient/Library/DA/xmlflash/xml_lib.py:768-771]() |
| **UFS** | LU0-LU3 sizes, Block size, CID [mtkclient/Library/DA/xmlflash/xml_lib.py:774-781]() |
| **EMMC** | Boot1/2, RPMB, User, GP1-4 sizes, CID [mtkclient/Library/DA/xmlflash/xml_lib.py:783-795]() |
| **NAND** | Page size, Spare size, Total size, Sub-type [mtkclient/Library/DA/xmlflash/xml_lib.py:797-807]() |

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:748-820]()

### `get_dev_info()`

Retrieves unique device identifiers:
- **`rnd`**: Random nonce used for SLA [mtkclient/Library/DA/xmlflash/xml_lib.py:741]().
- **`hrid`**: Hardware Root ID [mtkclient/Library/DA/xmlflash/xml_lib.py:742]().
- **`socid`**: System-on-Chip ID [mtkclient/Library/DA/xmlflash/xml_lib.py:743]().

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:726-746]()

---

## DA Patching and Extensions

If `self.mtk.config.generatekeys` is enabled, the DA is patched to allow custom extensions [mtkclient/Library/DA/xmlflash/xml_lib.py:107-108]().

1. **`patch_da()`**: Uses `XmlFlashExt` to modify DA1 and DA2 buffers before upload [mtkclient/Library/DA/xmlflash/xml_lib.py:232-253]().
2. **`upload_da()`**: If patched, it sends a `CUSTOM` command to the DA [mtkclient/Library/DA/xmlflash/xml_lib.py:691-694]().
3. **Extension Payload**: The `xmlft.patch()` method provides the extension code, which is uploaded to the device [mtkclient/Library/DA/xmlflash/xml_lib.py:696-701]().
4. **Handshake**: The client calls `xmlft.ack()` to synchronize with the newly loaded extension [mtkclient/Library/DA/xmlflash/xml_lib.py:711]().

**Sources:** [mtkclient/Library/DA/xmlflash/xml_lib.py:107-110](), [mtkclient/Library/DA/xmlflash/xml_lib.py:232-253](), [mtkclient/Library/DA/xmlflash/xml_lib.py:688-724]()

---

# Page: DA Extensions and Custom Commands

# DA Extensions and Custom Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtkclient/Library/DA/daconfig.py](mtkclient/Library/DA/daconfig.py)
- [mtkclient/Library/DA/xmlflash/extension/v6.py](mtkclient/Library/DA/xmlflash/extension/v6.py)
- [mtkclient/Library/DA/xmlflash/xml_cmd.py](mtkclient/Library/DA/xmlflash/xml_cmd.py)
- [mtkclient/Library/Exploit/exptools/__init__.py](mtkclient/Library/Exploit/exptools/__init__.py)
- [mtkclient/Library/Exploit/exptools/aarch_tools.py](mtkclient/Library/Exploit/exptools/aarch_tools.py)
- [mtkclient/Library/Exploit/exptools/arch.py](mtkclient/Library/Exploit/exptools/arch.py)
- [mtkclient/Library/Exploit/exptools/arm_tools.py](mtkclient/Library/Exploit/exptools/arm_tools.py)
- [mtkclient/Library/Exploit/test/DA_BR.bin](mtkclient/Library/Exploit/test/DA_BR.bin)
- [mtkclient/Library/Exploit/test/MT6886_NOTHING_0.bin](mtkclient/Library/Exploit/test/MT6886_NOTHING_0.bin)
- [mtkclient/Library/gui_utils.py](mtkclient/Library/gui_utils.py)

</details>



The DA Extensions system provides advanced functionality beyond the standard Download Agent protocol by patching DA binaries and injecting custom commands. This enables operations like direct RPMB access, memory read/write, hardware cryptography, and security configuration that are not available through the standard DA protocol.

This document covers the custom command implementation for the XML DA protocol. For the underlying XML protocol structure, see [XML DA Protocol](). For hardware crypto operations, see [Hardware Cryptography](). For security mechanisms, see [Security and Exploit Framework]().

## Overview

The `XmlFlashExt` class extends the XML Download Agent with custom commands by:

1.  **Patching DA binaries** to replace standard commands with custom command handlers.
2.  **Injecting extension code** that provides access to low-level hardware features.
3.  **Implementing high-level operations** like RPMB management, key generation, and security configuration.

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:40-62]()

## DA Patching Architecture

### Patching Mechanism

The extension system works by modifying the DA binary in memory before it runs on the device. The patching process replaces the `CMD:SET-HOST-INFO` command handler with a custom command handler that can execute arbitrary code.

```mermaid
flowchart TD
    Start["DA Binary Load"] --> Detect["Detect Architecture<br/>(ARM32 vs ARM64)"]
    Detect --> FindString["Find 'CMD:SET-HOST-INFO'<br/>String in DA"]
    FindString --> FindXref["Locate String References<br/>Using Aarch64Tools/ArmTools"]
    FindXref --> FindHandler["Find Command Handler<br/>Function"]
    FindHandler --> ReplaceString["Replace String with<br/>'CMD:CUSTOM'"]
    ReplaceString --> InjectCode["Inject Custom Handler<br/>Shellcode"]
    InjectCode --> PatchExt["Patch Extension Binary<br/>with Function Pointers"]
    PatchExt --> Upload["Upload Patched DA<br/>to Device"]
    
    Upload --> LoadExt["Load Extension Binary<br/>da_xml.bin / da_xml_64.bin"]
    LoadExt --> ResolveAddrs["Resolve Hardware Addresses:<br/>register_xml_cmd<br/>mmc_get_card<br/>mmc_rpmb_send_command<br/>ufshcd_queuecommand"]
    ResolveAddrs --> PatchPointers["Patch Extension Pointers<br/>with Resolved Addresses"]
    PatchPointers --> Ready["Custom Commands Ready"]
```

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:63-178](), [mtkclient/Library/DA/xmlflash/extension/v6.py:200-369]()

### Architecture Detection

The patching system automatically detects whether the DA is ARM32 or ARM64 based on the entry point address found in the DA header:

| Entry Point Mask | Architecture | Extension Binary | Tools Class |
| :--- | :--- | :--- | :--- |
| `entry & 0xF0 == 0xC0` | ARM64 | `da_xml_64.bin` | `Aarch64Tools` |
| Other | ARM32 | `da_xml.bin` | `ArmTools` |

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:71-77](), [mtkclient/Library/DA/xmlflash/extension/v6.py:204-208](), [mtkclient/Library/DA/daconfig.py:71-74]()

### Custom Command Injection

For **ARM64** devices, the `patch_custom_command` method finds the `CMD:SET-HOST-INFO` string reference and replaces the function body with a shellcode that jumps to the extension payload at `0x68000000`.

```mermaid
sequenceDiagram
    participant Host as "Host PC (XmlFlashExt)"
    participant Handler as "Custom Handler (Injected Shellcode)"
    participant Recv as "DA Receive Function"
    participant Payload as "Extension Payload (da_xml_64.bin)"
    
    Host->>Handler: Send CMD:CUSTOM command
    Handler->>Recv: Receive 4 bytes (length)
    Recv-->>Handler: Length value
    Handler->>Recv: Receive payload data
    Recv-->>Handler: Payload bytes
    Handler->>Payload: Jump to extension code (0x68000000)
    Payload->>Payload: Execute custom function
    Payload-->>Handler: Return result
    Handler-->>Host: Send response
```

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:78-131](), [mtkclient/Library/Exploit/exptools/aarch_tools.py:71-78]()

For **ARM32** devices, the handler follows a similar pattern but uses `ArmTools` to resolve the instruction offsets for the patch.

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:133-178](), [mtkclient/Library/Exploit/exptools/arm_tools.py:35-50]()

### DA2 Security Bypass Patches

The `patch_da2()` method applies multiple security bypass patches to enable unrestricted operations by modifying the `da2` binary data:

| Patch Target | Purpose |
| :--- | :--- |
| Read/Write Register Protection | Allow direct register access |
| Write Partitions Allowance | Enable writing to protected partitions |
| Hash Binding | Disable signature verification |
| SLA Signature Check | Bypass SLA authentication (Changes `DA.SLA\x00ENABLED` to `DA.SLA\x00DISABLE`) |
| SGPT Verification | Disable GPT signature verification |
| Oppo/Vivo SLA | Bypass vendor-specific authentication |

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:374-519]()

## Custom Command System

### Command Architecture

The system uses a request-response model where the host sends a specific command string (e.g., `CUSTOMMEMR`) followed by parameters.

```mermaid
graph TB
    subgraph "Host Side (Python: XmlFlashExt)"
        XFlashExt["XmlFlashExt Class"]
        XFlash["DAXML Instance"]
        Cmd["XML Command Builder"]
    end
    
    subgraph "Command Execution"
        Send["xsend(xmlcmd)"]
        GetResp["get_response()"]
        Ack["ack()"]
    end
    
    subgraph "Device Side (DA Extension)"
        Router["Custom Command Router"]
        MemR["CUSTOMMEMR<br/>Memory Read"]
        MemW["CUSTOMMEMW<br/>Memory Write"]
        RegR["CUSTOMREGR<br/>Register Read"]
        RegW["CUSTOMREGW<br/>Register Write"]
        RPMBR["CUSTOMRPMBR<br/>RPMB Read"]
        RPMBW["CUSTOMRPMBW<br/>RPMB Write"]
        SEJ["CUSTOMSEJ<br/>SEJ Crypto"]
    end
    
    XFlashExt --> Send
    XFlash --> Cmd
    Cmd --> Send
    Send --> Router
    
    Router --> MemR
    Router --> MemW
    Router --> RegR
    Router --> RegW
    Router --> RPMBR
    Router --> RPMBW
    Router --> SEJ
    
    MemR --> GetResp
    GetResp --> Ack
```

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:180-198](), [mtkclient/Library/DA/xmlflash/extension/v6.py:540-562](), [mtkclient/Library/DA/xmlflash/xml_cmd.py:18-27]()

### Function Resolution

The extension system resolves critical DA functions using pattern matching and cross-references (XREFs) provided by `ArchTools`.

**For ARM64 (`Aarch64Tools`):**
1.  Locates strings like `"Controller enable failed"` to find the UFS controller base.
2.  Decodes `ADRP` and `ADD` instructions to resolve global pointers via `decode_adrp` and `find_matching_add`.
3.  Follows `BL` (Branch with Link) instructions from string references to find registration functions using `get_next_bl_from_off`.

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:228-264](), [mtkclient/Library/Exploit/exptools/aarch_tools.py:49-59](), [mtkclient/Library/Exploit/exptools/aarch_tools.py:97-131]()

**For ARM32 (`ArmTools`):**
1.  Uses `find_binary` to locate function prologues like `PUSH {regs}`.
2.  Resolves `MOVW`/`MOVT` instruction pairs to reconstruct 32-bit addresses via `decode_movw` and `decode_movt`.

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:275-325](), [mtkclient/Library/Exploit/exptools/arm_tools.py:51-59](), [mtkclient/Library/Exploit/exptools/arm_tools.py:89-128]()

## RPMB Operations

RPMB (Replay Protected Memory Block) access is implemented via the `CUSTOMRPMB*` command suite.

### RPMB Command Flow

```mermaid
sequenceDiagram
    participant Host as "Host (XmlFlashExt)"
    participant DA as "Custom DA Handler"
    participant RPMB as "RPMB Hardware"
    
    Note over Host,DA: RPMB Initialization
    Host->>DA: CUSTOMRPMBK (Set Key)
    DA-->>Host: ACK
    Host->>DA: CUSTOMRPMBI (Derive & Program)
    DA-->>Host: Key + Status
    
    Note over Host,RPMB: RPMB Read
    Host->>DA: CUSTOMRPMBR (sector, count)
    DA->>RPMB: Authenticated Read
    RPMB-->>DA: Data Frames
    DA-->>Host: Raw Frame Data
```

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:540-603](), [mtkclient/Library/DA/xmlflash/extension/v6.py:605-657]()

### RPMB Error Codes
The system maps hardware status codes to human-readable errors:
- `1`: General failure
- `2`: Authentication failure
- `3`: Counter failure
- `7`: Authentication key not yet programmed

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:27-36]()

## Memory and Register Access

The extension provides direct access to the device's address space.

| Method | Command | Data Width | Purpose |
| :--- | :--- | :--- | :--- |
| `custom_read` | `CUSTOMMEMR` | Byte-aligned | Bulk memory reading |
| `custom_write` | `CUSTOMMEMW` | Byte-aligned | Bulk memory writing |
| `custom_readregister` | `CUSTOMREGR` | 32-bit (DWord) | Reading hardware registers |
| `custom_writeregister` | `CUSTOMREGW` | 32-bit (DWord) | Writing hardware registers |

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:801-881]()

## Hardware Cryptography (SEJ)

The `CUSTOMSEJ` command allows the host to leverage the MediaTek Security Engine (SEJ) for hardware-backed AES operations.

```mermaid
flowchart LR
    Host["Host Class: XmlFlashExt"] -- "Flags, OTP, Seed, Key" --> DA["Command: CUSTOMSEJ"]
    DA -- "Invoke" --> SEJ["Hardware Engine"]
    SEJ -- "Encrypted/Decrypted Data" --> DA
    DA -- "Status + Data" --> Host
```

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:933-968](), [mtkclient/Library/Hardware/hwcrypto_sej.py:15-15]()

### Key Generation and HRID
The `generate_keys` function performs comprehensive key derivation by reading hardware identifiers:
1.  Reads **MEID** and **SOCID** from fixed offsets.
2.  Reads **HRID** from eFuse indices `0xC` to `0xF` using `Efuse` definitions.
3.  Derives `hrid_md5` and `hrid_sha256`.
4.  Uses `HwCrypto` to derive `rpmbkey`, `fdekey`, and TEE-specific keys (`mtee`, `mtee2`, `mtee3`).

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:1172-1346](), [mtkclient/config/brom_config.py:18-18]()

## Security Configuration (SecCfg)

The `seccfg` method handles bootloader unlocking by:
1.  Locating the `seccfg` partition via GPT.
2.  Detecting the version (`SecCfgV3` vs `SecCfgV4`) based on the header magic (`AND_SECCFG_v` or `MMMM`).
3.  Using `CUSTOMSEJ` to decrypt the configuration, modify the lock state, and re-encrypt.

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:970-1020](), [mtkclient/Library/Hardware/seccfg.py:23-23]()

---

# Page: Hardware Cryptography

# Hardware Cryptography

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtkclient/Library/Hardware/__init__.py](mtkclient/Library/Hardware/__init__.py)
- [mtkclient/Library/Hardware/hwcrypto.py](mtkclient/Library/Hardware/hwcrypto.py)
- [mtkclient/Library/Hardware/hwcrypto_sej.py](mtkclient/Library/Hardware/hwcrypto_sej.py)
- [mtkclient/Library/Hardware/hwcrypto_ssr.py](mtkclient/Library/Hardware/hwcrypto_ssr.py)
- [mtkclient/config/mtk_config.py](mtkclient/config/mtk_config.py)

</details>



## Purpose and Scope

This document covers the hardware cryptographic operations in `mtkclient`, specifically the **SEJ** (Security Engine for JTAG protection), **HACC** (Hardware AES Crypto Core), **DXCC** (ARM TrustZone CryptoCell), and **SSR** (Scalable Security Root) implementations. These engines provide AES encryption/decryption, key derivation, and secure storage operations using device-specific hardware keys stored in eFuses or derived from Hardware Unique Keys (HUK).

Hardware cryptography is primarily used for:
- Generating **RPMB** (Replay Protected Memory Block) authentication keys.
- Encrypting/decrypting secure configuration (**SecCfg**) data for bootloader unlocking.
- Deriving device-specific keys from hardware unique identifiers for **MTEE** (MediaTek Trusted Execution Environment).
- Performing **FDE** (Full Disk Encryption) and **FBE** (File Based Encryption) key operations.
- **META mode** authentication and secure storage access.

**Sources:** [mtkclient/Library/Hardware/hwcrypto.py:38-53](), [mtkclient/Library/Hardware/hwcrypto_sej.py:30-60]()

---

## Architecture Overview

The `HwCrypto` class acts as a central dispatcher for various hardware-specific crypto engines. It initializes and manages instances of specialized engine classes based on the device chipset configuration.

### Crypto Engine Mapping

| Engine Class | File Path | Primary Responsibility |
| :--- | :--- | :--- |
| `Sej` | [mtkclient/Library/Hardware/hwcrypto_sej.py:127]() | Legacy SEJ/HACC operations, RPMB, SecCfg, MTEE keys. |
| `Dxcc` | [mtkclient/Library/Hardware/hwcrypto_dxcc.py:13]() | Modern CryptoCell (DXCC) operations, MiTEE, iTrustee, SHA256. |
| `SSR` | [mtkclient/Library/Hardware/hwcrypto_ssr.py:255]() | Scalable Security Root (SSR) for latest chipsets, HKDF/CMAC derivation. |
| `GCpu` | [mtkclient/Library/Hardware/hwcrypto_gcpu.py:12]() | General Crypto Unit for legacy AES-CBC/ECB and MTEE image decryption. |

### Data Flow and Entity Mapping

The following diagram bridges the high-level crypto requests to the specific code entities and hardware registers they interact with.

```mermaid
graph TB
    subgraph "High-Level Interface [HwCrypto]"
        HWC["HwCrypto Class<br/>mtkclient/Library/Hardware/hwcrypto.py"]
    end
    
    subgraph "Engine Dispatcher [aes_hwcrypt]"
        SEJ_E["Sej Engine<br/>hw_aes128_cbc_encrypt()"]
        DXCC_E["Dxcc Engine<br/>generate_rpmb()"]
        SSR_E["SSR Engine<br/>generate_rpmb()"]
        GCPU_E["GCpu Engine<br/>aes_read_cbc()"]
    end
    
    subgraph "Hardware Abstraction [RegisterMap]"
        HaccReg["HaccReg<br/>mtkclient/Library/Hardware/hwcrypto_sej.py"]
        SSR_Reg["RegisterMap<br/>mtkclient/Library/Hardware/hwcrypto_ssr.py"]
    end

    HWC -->|"btype='sej'"| SEJ_E
    HWC -->|"btype='dxcc'"| DXCC_E
    HWC -->|"btype='ssr'"| SSR_E
    HWC -->|"btype='gcpu'"| GCPU_E
    
    SEJ_E --> HaccReg
    SSR_E --> SSR_Reg
    
    HaccReg -->|"write32/read32"| HW_SEJ["SEJ Base Registers"]
    SSR_Reg -->|"write32/read32"| HW_SSR["SSR Base Registers"]
```

**Sources:** [mtkclient/Library/Hardware/hwcrypto.py:59-139](), [mtkclient/Library/Hardware/hwcrypto_sej.py:102-124](), [mtkclient/Library/Hardware/hwcrypto_ssr.py:15-41]()

---

## SEJ and HACC Implementation

The SEJ engine controls the HACC (Hardware AES Crypto Core). It operates on 128-bit blocks using AES-128, AES-192, or AES-256 with ECB or CBC modes.

### Register Interface
The `HaccReg` class provides a property-style access to memory-mapped registers. It translates attribute access (e.g., `self.reg.HACC_ACON`) into physical memory reads/writes via the `read32` and `write32` functions provided by the DA or BROM environment.

**Key Registers:**
- `HACC_CON`: AES Control Register [mtkclient/Library/Hardware/hwcrypto_sej.py:62]()
- `HACC_ACON`: AES Configuration (Mode, Direction, Key Size) [mtkclient/Library/Hardware/hwcrypto_sej.py:63]()
- `HACC_ASRC0-3`: Source data input [mtkclient/Library/Hardware/hwcrypto_sej.py:66-69]()
- `HACC_AOUT0-3`: Result data output [mtkclient/Library/Hardware/hwcrypto_sej.py:82-85]()
- `HACC_AKEY0-7`: Hardware key registers [mtkclient/Library/Hardware/hwcrypto_sej.py:70-77]()

### Core Encryption Flow
The `Sej` class implements the standard HACC run sequence:
1. **Initialize**: Set mode (ENC/DEC) and IV in `HACC_ACON` and `HACC_ACFG0-3`.
2. **Load Data**: Write 16 bytes of plaintext to `HACC_ASRC0-3`.
3. **Trigger**: Set `HACC_AES_START` in `HACC_ACON2`.
4. **Poll**: Wait for `HACC_AES_RDY` bit in `HACC_ACON2`.
5. **Retrieve**: Read 16 bytes of ciphertext from `HACC_AOUT0-3`.

**Sources:** [mtkclient/Library/Hardware/hwcrypto_sej.py:130-144](), [mtkclient/Library/Hardware/hwcrypto_sej.py:102-124]()

---

## SSR (Scalable Security Root)

Modern MediaTek chipsets (e.g., MT68xx/MT69xx series) utilize the SSR for key derivation and management. It supports HKDF (HMAC-based Extract-and-Expand Key Derivation Function) and CMAC operations.

### Key Derivation Sequence (HKDF)
The `SSR` class implements the hardware-accelerated HKDF flow using specialized registers defined in `kdf_regs`.

```mermaid
sequenceDiagram
    participant Code as "SSR Class"
    participant Reg as "SSR Registers"
    participant HW as "SSR Hardware"

    Code->>Reg: Write IKM (Input Key Material) to SSR_KDF_HKDF_IKM0-15
    Code->>Reg: Write Salt to SSR_KDF_HKDF_SALT0-7
    Code->>Reg: Write Info to SSR_KDF_HKDF_INFO0-11
    Code->>Reg: Set lengths and SSR_KDF_HKDF_CMD_START
    HW->>HW: Perform HKDF expansion
    HW-->>Reg: Set SSR_KDF_HKDF_STS (Done)
    Code->>Reg: Read derived key from SSR_KDF_HKDF_OUT0-15
```

**Sources:** [mtkclient/Library/Hardware/hwcrypto_ssr.py:36-41](), [mtkclient/Library/Hardware/hwcrypto_ssr.py:131-231](), [mtkclient/Library/Hardware/hwcrypto_ssr.py:255-258]()

---

## Key Generation Functions

### RPMB Key Generation
RPMB keys are unique to each device and bound to the hardware. The implementation varies by engine type:

- **SEJ Engine**: Derives the key by encrypting the device MEID (Mobile Equipment ID) with a hardware-bound key using AES-128-CBC and fixed patterns like `g_HACC_CFG_1`. [mtkclient/Library/Hardware/hwcrypto_sej.py:95](), [mtkclient/Library/Hardware/hwcrypto.py:169-172]()
- **DXCC Engine**: Utilizes the CryptoCell hardware to generate the RPMB key directly from internal secure storage via `generate_rpmb()`. [mtkclient/Library/Hardware/hwcrypto.py:119-124]()
- **SSR Engine**: Uses HKDF with a specific `RpmbType.RPMB` label to derive the 32-byte key. [mtkclient/Library/Hardware/hwcrypto_ssr.py:52-62](), [mtkclient/Library/Hardware/hwcrypto.py:134-135]()

### MTEE Key Generation
MTEE (MediaTek Trusted Execution Environment) keys are used to protect the secure OS and its trustlets.
- `mtee()`: Dispatches to `gcpu.mtk_gcpu_decrypt_mtee_img()` to decrypt MTEE images using provided seeds and keys. [mtkclient/Library/Hardware/hwcrypto.py:54-57]()
- `generate_mtee()`: Dispatched via `aes_hwcrypt(mode="mtee")`, using hardware-specific routines in `Sej` or `GCpu` depending on the chipset (e.g., `mtk_gcpu_mtee_6735`). [mtkclient/Library/Hardware/hwcrypto.py:98-113]()

---

## Secure Storage and SecCfg

The `SecCfg` (Security Configuration) partition stores the lock/unlock status of the bootloader. This data is protected by hardware-bound encryption.

### SecCfg Hardware Crypto Flow
The `sej` implementation handles this protection using the `HACC_AES_BK2C` (Bind Key to Chip) flag [mtkclient/Library/Hardware/hwcrypto_sej.py:146]().

```mermaid
graph LR
    Plain["SecCfg Plaintext"]
    XOR["XOR (g_HACC_CFG_1)"]
    HACC["HACC Engine (AES-128-CBC)"]
    BK2C["HUK (eFuse)"]
    Cipher["SecCfg Encrypted"]

    Plain --> XOR
    XOR --> HACC
    BK2C --> HACC
    HACC --> Cipher
```

**Sources:** [mtkclient/Library/Hardware/hwcrypto_sej.py:146-148](), [mtkclient/Library/Hardware/hwcrypto_sej.py:169-172](), [mtkclient/Library/Hardware/hwcrypto.py:65-93]()

---

## Integration and Usage

The hardware crypto functions are typically accessed through the `HwCrypto` class, which is initialized with a `CryptoSetup` object containing memory-mapped base addresses and access functions.

**Key File Summary:**
- `mtkclient/Library/Hardware/hwcrypto.py`: Main entry point and dispatcher. [mtkclient/Library/Hardware/hwcrypto.py:38-53]()
- `mtkclient/Library/Hardware/hwcrypto_sej.py`: SEJ/HACC logic for older and mid-range chips. [mtkclient/Library/Hardware/hwcrypto_sej.py:127-192]()
- `mtkclient/Library/Hardware/hwcrypto_ssr.py`: SSR logic for modern ARMv8/ARMv9 chips. [mtkclient/Library/Hardware/hwcrypto_ssr.py:255-258]()
- `mtkclient/Library/Hardware/hwcrypto_dxcc.py`: ARM CryptoCell support. [mtkclient/Library/Hardware/hwcrypto.py:13]()
- `mtkclient/Library/Hardware/__init__.py`: Provides `RegisterMap` and `HWRegister` abstractions used by SSR and other engines. [mtkclient/Library/Hardware/__init__.py:1-77]()

**Sources:** [mtkclient/Library/Hardware/hwcrypto.py:18-53](), [mtkclient/config/mtk_config.py:160-193]()

---

# Page: Security and Exploit Framework

# Security and Exploit Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtkclient/Library/DA/daconfig.py](mtkclient/Library/DA/daconfig.py)
- [mtkclient/Library/DA/xmlflash/extension/v6.py](mtkclient/Library/DA/xmlflash/extension/v6.py)
- [mtkclient/Library/Exploit/exptools/aarch_tools.py](mtkclient/Library/Exploit/exptools/aarch_tools.py)
- [mtkclient/Library/Exploit/exptools/arch.py](mtkclient/Library/Exploit/exptools/arch.py)
- [mtkclient/Library/Exploit/exptools/arm_tools.py](mtkclient/Library/Exploit/exptools/arm_tools.py)
- [mtkclient/Library/Exploit/heapbait.py](mtkclient/Library/Exploit/heapbait.py)
- [mtkclient/Library/exploit_handler.py](mtkclient/Library/exploit_handler.py)
- [mtkclient/payloads/heapbait_arm.bin](mtkclient/payloads/heapbait_arm.bin)
- [mtkclient/payloads/heapbait_arm64.bin](mtkclient/payloads/heapbait_arm64.bin)

</details>



This document describes the security mechanisms implemented in MediaTek devices and mtkclient's exploit framework for bypassing these protections. It covers security features like SBC, SLA, and DAA, the exploit tools (Kamakiri, Carbonara, Heapbait, Amonet), the DA binary patching system, and the custom command injection mechanism that enables hardware crypto access.

For information about hardware cryptographic operations enabled by these exploits, see [Hardware Cryptography](#4.5). For DA protocol implementations that use these security features, see [Download Agent Protocols](#4.4). For bootloader unlocking operations that require these bypasses, see [Security and Bootloader Operations](#2.2).

## Security Mechanisms Overview

MediaTek devices implement multiple layers of security protection that must be bypassed to perform advanced operations like bootloader unlocking, RPMB access, or cryptographic key generation.

### Target Configuration Flags

The device's security configuration is retrieved during initialization via the `GET_TARGET_CONFIG` command, which returns a bitmask defining enabled protections:

| Flag | Bit | Description | Impact |
|------|-----|-------------|--------|
| `sbc` | 0x1 | Secure Boot Control | Requires signed DA images |
| `sla` | 0x2 | Security Lifecycle Assurance | Requires SLA authentication |
| `daa` | 0x4 | Download Agent Authentication | Requires DA signature verification |
| `cert` | 0x10 | Root Certificate | Requires sending root certificate |
| `memread` | 0x20 | Memory Read Auth | Restricts memory read commands |
| `memwrite` | 0x40 | Memory Write Auth | Restricts memory write commands |
| `cmd_c8` | 0x80 | Cache Control Blocked | Blocks cache manipulation |

**Sources:** [mtkclient/Library/mtk_preloader.py:672-703]()

```mermaid
graph TB
    subgraph "Security Configuration Detection"
        GetConfig["GET_TARGET_CONFIG<br/>Cmd 0xD8"]
        ConfigWord["target_config<br/>32-bit bitmask"]
        
        GetConfig --> ConfigWord
        
        ConfigWord --> SBC["SBC: bit 0x1<br/>Secure Boot Control"]
        ConfigWord --> SLA["SLA: bit 0x2<br/>Lifecycle Assurance"]
        ConfigWord --> DAA["DAA: bit 0x4<br/>DA Authentication"]
        ConfigWord --> CERT["CERT: bit 0x10<br/>Root Cert Required"]
        ConfigWord --> MEMR["MEMREAD: bit 0x20<br/>Read Protection"]
        ConfigWord --> MEMW["MEMWRITE: bit 0x40<br/>Write Protection"]
        ConfigWord --> C8["CMD_C8: bit 0x80<br/>Cache Control Blocked"]
    end
    
    subgraph "Security Enforcement Points"
        SBC --> DAValidation["DA Signature<br/>Validation"]
        SLA --> SLAAuth["SLA Challenge-<br/>Response Auth"]
        DAA --> AuthSend["SEND_AUTH<br/>Command 0xE2"]
        CERT --> CertSend["SEND_CERT<br/>Command 0xE0"]
    end
    
    subgraph "Protected Operations"
        MEMR --> RegRead["Read16/Read32<br/>Commands"]
        MEMW --> RegWrite["Write16/Write32<br/>Commands"]
        C8 --> CacheCtrl["Cache Control<br/>Command 0xC8"]
    end
```

**Sources:** [mtkclient/Library/mtk_preloader.py:672-703](), [mtkclient/config/brom_config.py]()

### Authentication Requirements

When `daa` or `cert` flags are enabled, the system requires authentication before allowing DA upload:

```mermaid
sequenceDiagram
    participant Client as mtkclient
    participant BROM as Device BROM
    participant Preloader as Preloader
    
    Client->>BROM: GET_TARGET_CONFIG (0xD8)
    BROM->>Client: target_config bitmask
    
    alt daa enabled (bit 0x4)
        Client->>BROM: SEND_AUTH (0xE2)
        Client->>BROM: auth_length
        BROM->>Client: status
        Client->>BROM: auth data
        BROM->>Client: checksum + status
    end
    
    alt cert enabled (bit 0x10)
        Client->>BROM: SEND_CERT (0xE0)
        Client->>BROM: cert_length
        BROM->>Client: status
        Client->>BROM: certificate data
        BROM->>Client: status
    end
    
    alt sla enabled (bit 0x2)
        Client->>BROM: SLA (0xE3)
        BROM->>Client: status
        BROM->>Client: challenge_length + challenge
        Client->>Client: generate_brom_sla_challenge()
        Client->>BROM: response_length
        BROM->>Client: rlen + status
        Client->>BROM: signed response
        BROM->>Client: status (0 = success)
    end
    
    Note over Client,BROM: Only after successful auth<br/>can DA upload proceed
```

**Sources:** [mtkclient/Library/mtk_preloader.py:254-267](), [mtkclient/Library/mtk_preloader.py:774-817](), [mtkclient/Library/mtk_preloader.py:819-855]()

## Exploit Framework Architecture

The exploit framework provides tools to bypass security mechanisms at different stages of device initialization:

```mermaid
graph LR
    subgraph "Exploit Tools"
        Kamakiri["Kamakiri<br/>BROM Exploit"]
        Carbonara["Carbonara<br/>DA Patcher"]
        Heapbait["Heapbait<br/>Heap Overflow"]
        Amonet["Amonet<br/>GCPU Exploit"]
    end
    
    subgraph "Attack Surfaces"
        BROMVuln["BROM Vulnerabilities<br/>brom_register_access"]
        DABinary["DA Binary<br/>In-Memory Patching"]
        HeapVuln["Heap Vulnerabilities<br/>Buffer Overflows"]
        GCPUVuln["GCPU Vulnerabilities<br/>Graphics Engine"]
    end
    
    subgraph "Bypass Capabilities"
        MemAccess["Unrestricted<br/>Memory Access"]
        CustomCmds["Custom Command<br/>Injection"]
        CryptoAccess["Hardware Crypto<br/>Engine Access"]
        Unlocking["Bootloader<br/>Unlocking"]
    end
    
    Kamakiri --> BROMVuln
    Carbonara --> DABinary
    Heapbait --> HeapVuln
    Amonet --> GCPUVuln
    
    BROMVuln --> MemAccess
    DABinary --> CustomCmds
    HeapVuln --> MemAccess
    GCPUVuln --> CryptoAccess
    
    MemAccess --> Unlocking
    CustomCmds --> CryptoAccess
    CryptoAccess --> Unlocking
```

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:76-79](), [mtkclient/Library/Exploit/]()

### Kamakiri: BROM Exploit

Kamakiri exploits vulnerabilities in the BootROM's `brom_register_access` command to bypass security checks and gain memory access. The exploit uses the `CMD_DA` (0xDA) command to read/write arbitrary memory locations.

**Sources:** [mtkclient/Library/mtk_preloader.py:881-918](), [mtkclient/Library/Exploit/kamakiri.py]()

### Carbonara: DA Patcher

Carbonara patches the Download Agent binary in memory to bypass security checks. It is instantiated in the DAXFlash class and used when SLA or other protections are active.

**Sources:** [mtkclient/Library/DA/xflash/xflash_lib.py:76-79](), [mtkclient/Library/Exploit/carbonara.py]()

### Amonet: GCPU Exploit

Amonet exploits the GCPU (Graphics CPU) to access cryptographic functions and device keys stored in eFuses.

**Sources:** [mtkclient/Library/Hardware/hwcrypto.py](), [mtkclient/Library/Exploit/amonet.py]()

### Heapbait: Heap Overflow Exploit

`Heapbait` is a modern exploit targeting the heap allocator within the 2nd-stage Download Agent (DA2). It leverages a heap overflow vulnerability to gain arbitrary code execution, which is used to inject the `hakujoudai` payload.

**Key Components and Data Flow:**
1. **Architecture Detection**: The class determines if the DA2 is ARM or ARM64 to select the appropriate payload binary (`heapbait_arm.bin` or `heapbait_arm64.bin`) [mtkclient/Library/Exploit/heapbait.py:105-119]().
2. **Parameter Extraction**: It uses `ArmTools` or `Aarch64Tools` to parse the DA2 binary, resolving the `heap_base`, `heap_size`, and the address of the `DPC` (Data Protocol Call) handler [mtkclient/Library/Exploit/heapbait.py:123-188]().
3. **Payload Injection**: The `hakujoudai` payload is loaded into memory to provide an extended command set, including memory patching and hardware access [mtkclient/payloads/heapbait_arm64.bin:47-49]().

```mermaid
graph TD
    subgraph "Heapbait Logic Space"
        HB_Init["Heapbait.__init__"]
        HB_Extract["extract_heap_params"]
        HB_Payload["heapbait_payload"]
    end

    subgraph "Code Entity Space"
        DA2["self.da2 (DA2 Binary)"]
        AT["Aarch64Tools / ArmTools"]
        Haku["hakujoudai payload"]
    end

    HB_Init --> DA2
    HB_Extract --> AT
    AT -- "resolve_register_value" --> HB_Extract
    HB_Payload -- "Injected into DA2 Heap" --> Haku
    Haku -- "Replaces" --> DPC["DPC Protocol Handler"]
```
**Sources:** [mtkclient/Library/Exploit/heapbait.py:98-188](), [mtkclient/payloads/heapbait_arm64.bin:47-49]()

## DA Binary Patching System

The DA patching system modifies Download Agent binaries to bypass security restrictions and inject custom functionality. This is primarily implemented in the `XmlFlashExt.patch_da2()` method for XML protocol DAs.

### Patch Categories

The patching system applies multiple categories of modifications to the DA binary:

| Patch Category | Purpose | Pattern Match Example |
|----------------|---------|----------------------|
| Memory Access | Enable unrestricted read/write | `\x00\x00\xA0\xE3\x04\x10\xA0\xE1` |
| Partition Access | Allow writing to protected partitions | `\x00\xA0\xE3\x1E\xFF\x2F\xE1` |
| Hash Binding | Bypass signature verification | `\x01\x10\xA0\xE3\x00\x10\x80\xE5` |
| SLA Signature | Skip SLA authentication | `\x32\x00\x00\xE3\x02\x00\x4C\xE3` |
| SGPT Verification | Disable partition table checks | `\x30\x48\x2D\xE9\x08\xB0\x8D\xE2` |
| Custom Commands | Inject custom command handlers | `CMD:SET-HOST-INFO` replacement |

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:374-519]()

### Memory Access Patch

The read/write register patches modify functions that check security flags before allowing register access:

```mermaid
graph LR
    subgraph "Original DA Code (ARM)"
        OrigCheck["MOV R0, #0<br/>MOV R1, R4<br/>MOV R2, #0<br/>BL check_security"]
        OrigResult["Check result<br/>R4 = status"]
    end
    
    subgraph "Patched DA Code"
        PatchCheck["MOV R0, #0<br/>MOV R1, R4<br/>MOV R2, #0x22C<br/>BL check_security"]
        PatchResult["Always returns<br/>R4 = 1 (allowed)"]
    end
    
    OrigCheck --> OrigResult
    PatchCheck --> PatchResult
    
    style PatchCheck fill:#ffffcc
    style PatchResult fill:#ffffcc
```

The patch modifies the security check by changing the second parameter from `#0` to `#0x22C`, which forces the check to return "allowed".

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:381-389]()

### SLA Authentication Bypass

Multiple vendor-specific SLA implementations are detected and patched:

```python
# Generic SLA disable: Replace "ENABLED" with "DISABLE"
idx = da2patched.find(b"DA.SLA\x00ENABLED")
patch = b"DA.SLA\x00DISABLE"

# Infinix/Tecno SLA v3: Patch authentication function entry
pattern = b"\xF0\x4D\x2D\xE9\x18\xB0\x8D\xE2\xF0\xD0\x4D\xE2\x01\x50\xA0\xE1"
patch = b"\x00\x00\xA0\xE3\x1E\xFF\x2F\xE1"  # MOV R0, #0; BX LR (return 0)

# Oppo/OnePlus SLA: Patch authentication function
pattern = b"\x70\x4C\x2D\xE9\x10\xB0\x8D\xE2\x01\x40\xA0\xE1\x00\x50\xA0\xE1"
patch = b"\x00\x00\xA0\xE3\x1E\xFF\x2F\xE1"  # Return success immediately

# Vivo SLA: Similar pattern with different registers
pattern = b"\xF0\x4D\x2D\xE9\x18\xB0\x8D\xE2\x82\xDF\x4D\xE2\x01\x60\xA0\xE1"
```

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:460-495](), [mtkclient/Library/DA/xmlflash/extension/v6.py:497-501]()

### Custom Command Injection

The patching system replaces the `CMD:SET-HOST-INFO` handler with a custom command loader:

```mermaid
graph TB
    subgraph "DA Binary Modification"
        FindCmd["Find 'CMD:SET-HOST-INFO'<br/>string in DA binary"]
        ReplaceStr["Replace with<br/>'CMD:CUSTOM\\x00'"]
        FindHandler["Find command handler<br/>via string xref"]
        PatchHandler["Replace handler code<br/>with custom loader"]
    end
    
    subgraph "Custom Loader Code (ARM64)"
        Receive["STP/STR preserve regs<br/>MOV X19, X0"]
        GetLen["LDR X21, [X19]<br/>Load receive function<br/>ADRP X0, #0x68000000"]
        RecvLen["ADD X0, X0, #0xF000<br/>MOV X1, #4<br/>BLR X21"]
        RecvData["Load data length<br/>Receive payload data<br/>BLR X21"]
        Jump["ADRP X0, #0x68000000<br/>BLR X0<br/>Jump to payload"]
    end
    
    subgraph "Memory Layout"
        Addr68000000["0x68000000<br/>Payload Code"]
        Addr68000F000["0x68000F000<br/>Length Buffer"]
    end
    
    FindCmd --> ReplaceStr
    ReplaceStr --> FindHandler
    FindHandler --> PatchHandler
    PatchHandler --> Receive
    Receive --> GetLen
    GetLen --> RecvLen
    RecvLen --> RecvData
    RecvData --> Jump
    Jump --> Addr68000000
    GetLen --> Addr68000F000
```

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:57-178]()

The injected code receives a length (4 bytes), then receives that many bytes of payload, and finally jumps to the payload at address `0x68000000`. This allows loading custom extensions at runtime.

## Custom Extension System

The custom extension system provides privileged operations by loading patched code into the DA environment. The main extension binary (`da_xml.bin` for 32-bit, `da_xml_64.bin` for 64-bit) contains handlers for custom commands.

### Extension Binary Structure

The extension binary contains placeholder pointers that are patched at runtime with addresses from the original DA:

| Placeholder | Purpose | Typical Value |
|-------------|---------|---------------|
| `0x11111111` | `register_xml_cmd` function | From DA binary |
| `0x22222222` | `mmc_get_card` function | EMMC operations |
| `0x33333333` | `mmc_set_part_config` | Partition switching |
| `0x44444444` | `mmc_rpmb_send_command` | RPMB access |
| `0x55555555` | `ufshcd_queuecommand` | UFS operations |
| `0x66666666` | `ufshcd_get_free_tag` | UFS tag management |
| `0x77777777` | `g_ufs_hba` pointer | UFS controller struct |
| `0x88888888` | `efuse_addr` | eFuse base address |

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:219-273]()

### Function Resolution

The patching system locates required functions in the DA binary using pattern matching and disassembly analysis:

```mermaid
graph TB
    subgraph "Function Discovery"
        FindString["Find error string:<br/>'Controller enable failed'"]
        FindXref["Locate string reference<br/>in code"]
        FindADRP["Parse ADRP instruction<br/>to get g_ufs_hba addr"]
    end
    
    subgraph "Pattern Matching"
        UfsQueue["find_binary():<br/>b'\\xFD\\x7B\\xBC\\xA9...'<br/>ufshcd_queuecommand"]
        UfsTag["find_function_from_string():<br/>'ufshcd_get_free_tag fail'"]
        MmcRpmb["find_function_from_string():<br/>'req/1 fail %d'"]
    end
    
    subgraph "Address Patching"
        ExtBinary["da_xml_64.bin"]
        PatchAddr["Replace placeholders<br/>with real addresses"]
        LoadExt["Load to 0x68000000<br/>via boot_to()"]
    end
    
    FindString --> FindXref
    FindXref --> FindADRP
    UfsQueue --> PatchAddr
    UfsTag --> PatchAddr
    MmcRpmb --> PatchAddr
    FindADRP --> PatchAddr
    
    PatchAddr --> ExtBinary
    ExtBinary --> LoadExt
```

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:228-264]()

### Custom Commands

Once the extension is loaded, it registers custom XML commands that provide privileged access:

| Command | Function | Description |
|---------|----------|-------------|
| `CUSTOMMEMR` | `custom_read()` | Read arbitrary memory addresses |
| `CUSTOMREGR` | `custom_readregister()` | Read hardware registers |
| `CUSTOMREGW` | `custom_writeregister()` | Write hardware registers |
| `CUSTOMRPMBR` | `custom_rpmb_read()` | Read RPMB sectors |
| `CUSTOMRPMBW` | `custom_rpmb_write()` | Write RPMB sectors |
| `CUSTOMRPMBI` | `custom_rpmb_init()` | Initialize RPMB key derivation |
| `CUSTOMRPMBP` | `custom_rpmb_prog()` | Program RPMB key |
| `CUSTOMRPMBK` | Set RPMB key | Supply key for operations |
| `CUSTOMSTORAGE` | `custom_set_storage()` | Switch between EMMC/UFS |
| `CUSTOMSEJ` | SEJ crypto operations | AES encryption via SEJ |
| `CUSTOMDXCC` | DXCC crypto operations | AES encryption via DXCC |

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:801-1297]()

### RPMB Access Flow

The RPMB (Replay Protected Memory Block) access demonstrates how custom commands enable protected operations:

```mermaid
sequenceDiagram
    participant Client as mtkclient
    participant DA as Patched DA2
    participant Ext as Custom Extensions<br/>@0x68000000
    participant HW as EMMC/UFS Hardware
    
    Client->>DA: CMD:CUSTOM
    DA->>DA: Receive length (4 bytes)
    DA->>DA: Receive extension binary
    DA->>Ext: Jump to 0x68000000
    Note over Ext: Extension loaded,<br/>custom commands registered
    
    Client->>DA: CMD:CUSTOMRPMBK
    DA->>Ext: Set RPMB key
    Ext->>Ext: Store key in memory
    
    Client->>DA: CMD:CUSTOMRPMBI
    DA->>Ext: Initialize RPMB
    Ext->>Ext: Derive RPMB key<br/>using stored key
    Ext->>HW: mmc_rpmb_send_command()<br/>or UFS equivalent
    HW->>Ext: Authentication status
    Ext->>DA: Return status + derived key
    DA->>Client: Status (0=success)
    
    Client->>DA: CMD:CUSTOMRPMBR
    DA->>Ext: Read sectors
    loop For each sector
        Ext->>HW: mmc_rpmb_send_command()<br/>READ_REQUEST
        HW->>Ext: 256-byte sector data
        Ext->>DA: Sector data
        DA->>Client: Sector data
    end
```

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:540-603](), [mtkclient/Library/DA/xmlflash/extension/v6.py:605-679](), [mtkclient/Library/DA/xmlflash/extension/v6.py:691-724]()

## Security Lifecycle Assurance (SLA)

SLA is a challenge-response authentication mechanism that validates the DA binary before execution. It uses RSA signatures to prove the DA is authorized.

### SLA Protocol Flow

```mermaid
sequenceDiagram
    participant Client as mtkclient
    participant Device as Device (BROM/DA)
    participant Keys as SLA Key Database
    
    Client->>Device: SLA Command (0xE3)
    Device->>Client: status
    
    alt status == 0 (SLA required)
        Device->>Client: challenge_length
        Device->>Client: challenge (random data)
        
        Client->>Keys: Iterate through known keys
        loop Try each key
            Client->>Client: generate_brom_sla_challenge()<br/>Sign with key.d, key.n
            Client->>Device: response_length
            Device->>Client: rlen + status
            
            alt status < 0xFF
                Client->>Device: signed_response
                Device->>Client: final_status
                
                alt final_status == 0
                    Note over Client,Device: Authentication successful
                else
                    Note over Client: Try next key
                end
            end
        end
    else status == 0x7017
        Note over Client,Device: SLA not required
    end
```

**Sources:** [mtkclient/Library/mtk_preloader.py:819-855]()

### SLA Key Management

The system maintains a database of known SLA keys for different device vendors:

```python
# From mtkclient/Library/Auth/sla_keys.py
class SlaKey:
    def __init__(self, e, n, d):
        self.e = e  # Public exponent (typically 65537)
        self.n = n  # Modulus (1024, 2048, or 3072 bits)
        self.d = d  # Private exponent (for signing)

brom_sla_keys = [
    SlaKey(e=0x10001, n=..., d=...),  # Generic key 1
    SlaKey(e=0x10001, n=..., d=...),  # Generic key 2
    # Additional vendor-specific keys
]
```

The `handle_sla()` function attempts authentication with each key until one succeeds or all fail.

**Sources:** [mtkclient/Library/Auth/sla_keys.py](), [mtkclient/Library/mtk_preloader.py:819-855]()

### DA SLA Signature Generation

For DA-level SLA (used in XFlash protocol), signatures are generated differently:

```python
def generate_da_sla_signature(data, d, n):
    # RSA signing: signature = (data^d) mod n
    from Cryptodome.Util.number import long_to_bytes
    
    data_int = int.from_bytes(data, 'little')
    signature = pow(data_int, d, n)
    return long_to_bytes(signature)
```

**Sources:** [mtkclient/Library/Auth/sla.py](), [mtkclient/Library/DA/xflash/xflash_lib.py:14]()

## Bypass Implementation Examples

### Complete DA2 Patching Workflow

```mermaid
graph TB
    subgraph "Initialization"
        LoadDA2["Load DA2 binary<br/>from loader package"]
        DetectArch["Check entry point<br/>0xC0xxxxxx = ARM64<br/>else = ARM32"]
        LoadExtTemplate["Load da_xml_64.bin<br/>or da_xml.bin"]
    end
    
    subgraph "Pattern Analysis"
        FindFuncs["Find functions:<br/>- register_xml_cmd<br/>- mmc_get_card<br/>- mmc_rpmb_send_command<br/>- ufshcd_queuecommand"]
        FindStrings["Find strings:<br/>- 'Controller enable failed'<br/>- 'mmc_switch_part'<br/>- Error messages"]
        ResolveAddrs["Resolve addresses<br/>using Aarch64Tools<br/>or pattern matching"]
    end
    
    subgraph "Binary Patching"
        PatchMemAccess["Patch memory access<br/>0x00A0E3 -> 0x2C220EE3"]
        PatchSLA["Patch SLA checks<br/>Multiple vendor patterns"]
        PatchPartitions["Patch partition write<br/>allow_write = 1"]
        PatchHashBind["Patch hash binding<br/>0x0110A0E3 -> 0x0010A0E3"]
        InjectCustom["Inject custom command<br/>Replace SET-HOST-INFO"]
    end
    
    subgraph "Extension Preparation"
        PatchExtPointers["Patch extension binary:<br/>0x11111111 -> register_xml_cmd<br/>0x22222222 -> mmc_get_card<br/>etc."]
        CalcChecksum["Calculate checksums<br/>for patched binaries"]
    end
    
    subgraph "Runtime Loading"
        UploadDA2["Upload patched DA2<br/>via send_da()"]
        JumpDA2["Jump to DA2<br/>via jump_da()"]
        LoadExtension["Send CMD:CUSTOM"]
        UploadExtBin["Upload extension<br/>to 0x68000000"]
        JumpExt["Extension registers<br/>custom commands"]
    end
    
    LoadDA2 --> DetectArch
    DetectArch --> LoadExtTemplate
    LoadExtTemplate --> FindFuncs
    FindFuncs --> FindStrings
    FindStrings --> ResolveAddrs
    
    ResolveAddrs --> PatchMemAccess
    PatchMemAccess --> PatchSLA
    PatchSLA --> PatchPartitions
    PatchPartitions --> PatchHashBind
    PatchHashBind --> InjectCustom
    
    InjectCustom --> PatchExtPointers
    PatchExtPointers --> CalcChecksum
    
    CalcChecksum --> UploadDA2
    UploadDA2 --> JumpDA2
    JumpDA2 --> LoadExtension
    LoadExtension --> UploadExtBin
    UploadExtBin --> JumpExt
```

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:200-369](), [mtkclient/Library/DA/xmlflash/extension/v6.py:374-519]()

### Hardware Register Access via Custom Commands

Once extensions are loaded, register access bypasses all security checks:

```python
# Read hardware register
def custom_readregister(addr, dwords=1):
    xmlcmd = self.xflash.cmd.create_cmd("CUSTOMREGR")
    self.xsend(xmlcmd)
    result = self.xflash.get_response()
    if result == "OK":
        self.xsend(data=addr)      # Send address
        self.xsend(data=dwords)     # Send count
        data = self.xflash.get_response(raw=True)
        # ... handle response
        return data

# Write hardware register
def custom_writeregister(addr, dwords):
    xmlcmd = self.xflash.cmd.create_cmd("CUSTOMREGW")
    self.xsend(xmlcmd)
    result = self.xflash.get_response()
    if result == "OK":
        self.xsend(data=addr)      # Send address
        for dword in dwords:
            self.xsend(dword)       # Send each value
        # ... handle response
```

These functions are used to access hardware crypto engines (SEJ, DXCC), eFuses, and other protected peripherals.

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:819-884]()

## Security Implications

The exploit framework enables several critical operations that would otherwise be impossible on secured devices:

1. **eFuse Reading**: Access device-specific keys burned into one-time programmable memory
2. **RPMB Access**: Read/write the Replay Protected Memory Block without authentication
3. **Bootloader Unlocking**: Modify `seccfg` partition to disable verified boot
4. **Key Derivation**: Generate device-specific encryption keys using hardware crypto engines
5. **Partition Modification**: Write to normally protected system partitions
6. **Memory Inspection**: Read arbitrary memory including secure regions

All operations require physical access to the device and USB debugging mode (BROM/preloader). The framework does not enable remote exploitation.

**Sources:** [mtkclient/Library/DA/xmlflash/extension/v6.py:1000-1297](), [mtkclient/Library/Hardware/hwcrypto.py]()

---

# Page: Stage1 Payload Source Code

# Stage1 Payload Source Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/stage1/Makefile](src/stage1/Makefile)
- [src/stage1/build.md](src/stage1/build.md)
- [src/stage1/common/common.c](src/stage1/common/common.c)
- [src/stage1/common/start.S](src/stage1/common/start.S)
- [src/stage1/emulate_payload.py](src/stage1/emulate_payload.py)
- [src/stage1/generic/generic_dump.c](src/stage1/generic/generic_dump.c)
- [src/stage1/generic/generic_loader.c](src/stage1/generic/generic_loader.c)
- [src/stage1/generic/generic_stage1.c](src/stage1/generic/generic_stage1.c)
- [src/stage1/targets/mt6735.h](src/stage1/targets/mt6735.h)

</details>



The **Stage1 Payload** system in `mtkclient` provides the low-level C source code and build infrastructure for binaries executed directly within the MediaTek Boot ROM (BROM) context. These payloads are responsible for disabling security features (SLA, SBC, DAA), initializing hardware components like the UART and Watchdog, and establishing a stable communication channel for subsequent stages.

[src/stage1/common/common.c:1-114]()
[src/stage1/generic/generic_stage1.c:176-254]()

## System Overview

The stage1 environment is highly constrained, running in SRAM with limited access to library functions. The framework consists of a core "patcher" logic that interacts with chipset-specific headers to locate and invoke BROM internal functions.

### Key Components
| Component | Role |
|:---|:---|
| **Generic Framework** | Provides common logic for USB response handling, handshaking, and security register patching in `common.c`. |
| **Target Headers** | Chipset-specific definitions (`targets/*.h`) containing hardcoded offsets for BROM functions and registers. |
| **Build System** | A `Makefile`-based system targeting `arm-none-eabi` to produce position-independent binaries. |
| **Specialized Payloads** | Dedicated utilities like `generic_dump.c` (BROM dumping) and `generic_loader.c` (Stage2 loading). |
| **Emulation Layer** | A Unicorn-based Python environment (`emulate_payload.py`) used to verify payload logic without physical hardware. |

Sources: [src/stage1/Makefile:1-20](), [src/stage1/common/common.c:1-7](), [src/stage1/emulate_payload.py:1-15](), [src/stage1/generic/generic_dump.c:23-52]()

## Build System and Payload Generation

The build system utilizes a cross-compilation toolchain (typically `arm-none-eabi`) to compile C and Assembly source into flat binary payloads stored in the `/payloads` directory.

### Build Process Flow
The `Makefile` defines several target types, primarily focusing on `SOCS` (specific chipsets) and `generic_` payloads.

```mermaid
graph TD
    subgraph "Source Space"
        C["common/common.c"]
        H["targets/mtXXXX.h"]
        S["common/start.S"]
        G["generic/generic_*.c"]
    end

    subgraph "Build Entities"
        CC["arm-none-eabi-gcc"]
        LD["arm-none-eabi-gcc (Linker)"]
        OBJ["objcopy"]
    end

    C --> CC
    H --> CC
    G --> CC
    CC -- "-D DEVICE_HEADER=../targets/mtXXXX.h" --> O["mtXXXX_payload.o"]
    S -- "as" --> ST["start.o"]
    O --> LD
    ST --> LD
    LD -- "-T common/generic.ld" --> ELF["mtXXXX_payload.elf"]
    ELF --> OBJ
    OBJ --> BIN["payloads/mtXXXX_payload.bin"]
```

**Compiler Flags:**
* `-Os`: Optimize for size, critical for SRAM limits [src/stage1/Makefile:19]().
* `-fPIE`: Position Independent Executable, allowing the payload to run regardless of where it is loaded in SRAM [src/stage1/Makefile:19]().
* `-mthumb`: Target the Thumb instruction set [src/stage1/Makefile:19]().
* `-nostdlib`: Ensures no standard library dependencies are linked [src/stage1/Makefile:20]().

Sources: [src/stage1/Makefile:1-57](), [src/stage1/build.md:1-15]()

## Payload Framework Implementation

The payloads generally follow a standardized execution flow: hardware initialization, security bypass, and entering a command loop or handshaking phase.

### Common Payload Logic (`common.c`)
The `main()` function in `common.c` implements the primary security bypass logic by manipulating the `fusebuffer` and `SEC_REG` pointers.

1.  **UART Initialization**: Uses `low_uart_put` and `print` to provide debug feedback [src/stage1/common/common.c:9-30]().
2.  **USB Stabilization**: Calls `send_usb_response` to prevent BROM from timing out during the exploit [src/stage1/common/common.c:58-60]().
3.  **Security Patching**:
    *   **Mode 0**: Patches `SEC_REG` to point to a fake `fusebuffer` where bits for DAA (Data Authentication), SLA (Serial Link Authentication), and SBC (Secure Boot Check) are cleared [src/stage1/common/common.c:66-70]().
    *   **Mode 1**: Handles newer chipsets using secondary security registers (`SEC_REG2`) and specific offsets [src/stage1/common/common.c:71-77]().
4.  **Cache Invalidation**: Clears the Instruction Cache (icache) using `mcr p15` to ensure patched instructions are fetched [src/stage1/common/common.c:89-90]().
5.  **Handshake**: Executes a 4-byte sequence (`0xA0, 0x0A, 0x50, 0x05`) to synchronize with the host `mtkclient` instance [src/stage1/common/common.c:92-109]().

Sources: [src/stage1/common/common.c:34-114](), [src/stage1/targets/mt6735.h:1-19]()

### Generic Stage1 and Utilities
Specialized generic payloads perform tasks without requiring hardcoded per-chipset offsets by scanning BROM memory.

*   **`generic_stage1.c`**: Uses `searchfunc` to find patterns for the Watchdog (`wdt`), `send_usb_response`, and USB transfer functions (`usbdl_put_data`) [src/stage1/generic/generic_stage1.c:115-254]().
*   **`generic_dump.c`**: Scans for the `0x5500AA0` magic number to locate USB download pointers, then dumps the full BROM memory back to the host [src/stage1/generic/generic_dump.c:7-42]().
*   **`generic_loader.c`**: A minimal stub that receives an address and size from the host, downloads a Stage2 payload to that address, and jumps to it [src/stage1/generic/generic_loader.c:6-24]().

Sources: [src/stage1/generic/generic_stage1.c:1-254](), [src/stage1/generic/generic_dump.c:1-52](), [src/stage1/generic/generic_loader.c:1-25]()

## Target Configuration

Each supported chipset requires a header file in `targets/` defining the BROM environment.

**Example: `mt6735.h`**
*   **`SOC_NAME`**: String identifier for the chip [src/stage1/targets/mt6735.h:4]().
*   **`send_usb_response`**: Hardcoded address for the BROM function that sends USB status [src/stage1/targets/mt6735.h:6]().
*   **`usbdl_ptr`**: Pointer to the BROM structure containing USB transfer function pointers [src/stage1/targets/mt6735.h:7]().
*   **`SEC_REG`**: Address of the register controlling security checks (SLA/SBC) [src/stage1/targets/mt6735.h:10]().
*   **`uart_reg0` / `uart_reg1`**: Addresses for UART status and data registers [src/stage1/targets/mt6735.h:15-16]().

Sources: [src/stage1/targets/mt6735.h:1-19]()

## Testing and Emulation

The `emulate_payload.py` script uses the **Unicorn Engine** to simulate the ARM environment of a MediaTek BROM. This allows developers to verify that the C code correctly interacts with peripheral registers (UART, Watchdog) without a physical device.

### Emulation Hooks
The emulator intercepts memory accesses to simulate hardware behavior:
*   **UART Hook**: When the payload writes to UART registers (e.g., `0x11020000` or `0x11002000`), the script captures the character and prints it to the host console [src/stage1/emulate_payload.py:111-146]().
*   **Watchdog Hook**: Intercepts writes to `0x10007000` or `0x10211000` to simulate the WDT being serviced or disabled [src/stage1/emulate_payload.py:99-110]().
*   **Memory Faults**: `hook_mem_invalid` catches out-of-bounds or unmapped access, providing detailed diagnostic info for debugging payload crashes [src/stage1/emulate_payload.py:166-189]().

```mermaid
sequenceDiagram
    participant P as "C Payload (Unicorn)"
    participant E as "emulate_payload.py"
    participant U as "Unicorn Engine"

    Note over P: main() in common.c
    P->>U: "STR R0, [uart_reg1]"
    U->>E: "hook_mem_write(address=0x11002000)"
    E->>E: "buffer.append(R0)"
    Note over E: "If R0 == '\n', print buffer"
    E-->>U: "Continue Execution"
    P->>U: "LDR R1, [uart_reg0]"
    U->>E: "hook_mem_read(address=0x11002014)"
    E-->>U: "Return 0x20 (TX_EMPTY)"
```

Sources: [src/stage1/emulate_payload.py:1-190](), [src/stage1/build.md:16-18]()

---

# Page: Device Setup and Access

# Device Setup and Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-INSTALL.md](README-INSTALL.md)
- [README-INSTALL.zh-CN.md](README-INSTALL.zh-CN.md)
- [Setup/Linux/50-android.rules](Setup/Linux/50-android.rules)
- [Setup/Linux/52-mtk.rules](Setup/Linux/52-mtk.rules)
- [mtkclient/Library/Connection/usblib.py](mtkclient/Library/Connection/usblib.py)
- [mtkclient/Library/Port.py](mtkclient/Library/Port.py)

</details>



This page explains the platform-specific configurations required for **mtkclient** to establish low-level USB communication with MediaTek devices. Accessing devices in BROM, Preloader, or DA modes necessitates specific driver stacks, permission configurations, and occasionally kernel modifications to bypass standard OS USB restrictions.

## USB Communication Architecture

The communication stack is built upon `UsbClass` [mtkclient/Library/Connection/usblib.py:97]() and `SerialClass` [mtkclient/Library/Connection/seriallib.py:12](), which are unified by the `Port` class [mtkclient/Library/Port.py:15](). The system dynamically selects the appropriate backend based on the connection mode (USB or COM port).

### Communication Stack and Entity Mapping

The following diagram maps high-level system requirements to specific code entities and platform libraries.

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["mtk.py CLI"]
        GUI["mtk_gui.py GUI"]
    end
    
    subgraph "Port Abstraction [Library/Port.py]"
        Port["class Port"]
        PortInit["Port.__init__(): selects backend"]
        Handshake["Port.run_handshake(): 0xA0 0x0A 0x50 0x05"]
    end
    
    subgraph "Transport Backends"
        UsbClass["class UsbClass [Connection/usblib.py]"]
        SerialClass["class SerialClass [Connection/seriallib.py]"]
    end
    
    subgraph "USB Backend Selection"
        BackendInit["UsbClass.__init__(): libusb backend setup"]
        Libusb1["usb.backend.libusb1"]
    end
    
    subgraph "Platform Implementation"
        LinuxUSB["Linux: libusb-1.0.so"]
        WinUSB["Windows: libusb-1.0.dll"]
        MacUSB["macOS: libusb (Homebrew)"]
    end
    
    subgraph "System Requirements"
        UdevRules["Linux: 52-mtk.rules / plugdev group"]
        UsbDk["Windows: UsbDk Filter Driver"]
        MacPerm["macOS: macFUSE / libusb"]
    end
    
    CLI --> Port
    GUI --> Port
    Port --> PortInit
    PortInit --> UsbClass
    PortInit --> SerialClass
    
    UsbClass --> BackendInit
    BackendInit --> Libusb1
    
    Libusb1 --> LinuxUSB
    Libusb1 --> WinUSB
    Libusb1 --> MacUSB
    
    LinuxUSB --> UdevRules
    WinUSB --> UsbDk
    MacUSB --> MacPerm
```

**Sources:** [mtkclient/Library/Port.py:15-43](), [mtkclient/Library/Connection/usblib.py:97-145]()

## Linux Configuration

Linux requires explicit permission via `udev` rules to allow non-root users to access the raw USB device nodes.

### Permissions and Groups
Users must be members of the `plugdev` and `dialout` groups to interact with USB and Serial interfaces [README-INSTALL.md:38-39]().

```bash
sudo usermod -aG dialout $USER
sudo usermod -aG plugdev $USER
```

### udev Rules
The `52-mtk.rules` file [Setup/Linux/52-mtk.rules:1-5]() identifies MediaTek devices by Vendor ID (VID) and sets the access mode to `0666` (read/write for all).

| Vendor | IDVendor | Rule Purpose |
| :--- | :--- | :--- |
| MediaTek | `0e8d` | Standard BROM/Preloader access |
| LG | `1004` | Support for MTK-based LG devices |
| OPPO | `22d9` | Support for MTK-based OPPO devices |
| Sony | `0fce` | Support for MTK-based Sony devices |

**Installation:**
```bash
sudo cp mtkclient/Setup/Linux/*.rules /etc/udev/rules.d/
sudo udevadm control -R && sudo udevadm trigger
```
**Sources:** [Setup/Linux/52-mtk.rules:1-5](), [README-INSTALL.md:36-39](), [README-INSTALL.zh-CN.md:46-52]()

### Kernel Conflicts
On Linux, the `qcaux` module may conflict with devices using vendor interface `0xFF`. This module must be blacklisted in `/etc/modprobe.d/blacklist.conf` [README-INSTALL.md:99-101]().

## Windows Configuration

Windows requires a specific driver stack to allow `pyusb` (libusb) to bypass the default Windows HID/Serial drivers.

### DLL Loading
The `UsbClass` automatically handles DLL pathing for Windows [mtkclient/Library/Connection/usblib.py:100-112](). It adds the `Windows` subdirectory to the DLL search path [mtkclient/Library/Connection/usblib.py:106-109]() and selects the appropriate version (64-bit vs 32-bit) [mtkclient/Library/Connection/usblib.py:134-138]().

### Required Drivers
1.  **UsbDk**: A USB Development Kit filter driver that allows `mtkclient` to "steal" the device from other Windows drivers.
2.  **MediaTek VCOM Drivers**: Required for DA mode communication via `SerialClass`.

**Sources:** [mtkclient/Library/Connection/usblib.py:100-112](), [mtkclient/Library/Connection/usblib.py:134-138]()

## macOS Configuration

macOS requires `libusb` and `macfuse` installed via Homebrew [README-INSTALL.md:109-111]().

```bash
brew install macfuse openssl libusb
```

Because macOS restricts low-level USB access, `mtkclient` dependencies like `capstone` must be installed with specific flags [README-INSTALL.md:127]().

**Sources:** [README-INSTALL.md:109-129]()

## Connection Handshake Logic

Once the OS allows access, `mtkclient` performs a handshake to synchronize with the device's Boot ROM (BROM).

### Handshake Sequence Diagram

This diagram illustrates the `run_handshake` [mtkclient/Library/Port.py:128]() logic which is the first interaction with any MTK device.

```mermaid
sequenceDiagram
    participant P as "Port.run_handshake()"
    participant U as "UsbClass (CDC)"
    participant D as "MediaTek Device (BROM)"

    Note over P, D: Start Command: 0xA0 0x0A 0x50 0x05
    
    P->>U: ep_out.write(0xA0)
    U->>D: USB Bulk Write
    D-->>U: USB Bulk Read (Echo)
    U-->>P: ep_in.read(1)
    
    Note over P: Verify: Echo == (~0xA0 & 0xFF)
    
    rect loop [For each byte in 0x0A, 0x50, 0x05]
        P->>U: Write Byte
        U->>D: Send to Device
        D-->>U: Return Bitwise NOT
        U-->>P: Return Echo
    end

    alt Handshake Success
        P->>P: log("Device detected :)")
    else Echo Mismatch
        P->>P: raise ValueError("Echo mismatch")
    end
```

### Handshake Implementation Details
- **Timing**: The handshake uses an explicit timeout of 500ms per byte [mtkclient/Library/Port.py:147-152]().
- **BROM Detection**: Specific PIDs (e.g., `0x0003`, `0xF200`, `0xD1E9`, `0xD1E2`, `0xD1EC`, `0xD1DD`) are identified as BROM mode targets [mtkclient/Library/Port.py:139-140]().
- **Serial Fallback**: If a USB connection is not possible, `serial_handshake` [mtkclient/Library/Port.py:87]() performs the same sequence over a COM port interface using `run_serial_handshake` [mtkclient/Library/Port.py:52-85]().

**Sources:** [mtkclient/Library/Port.py:52-85](), [mtkclient/Library/Port.py:128-173]()

## Legacy Support (Kamakiri)

For older chipsets (e.g., MT6260), the `kamakiri` exploit requires a patched Linux kernel to disable standard USB descriptor checks [README-INSTALL.md:132-134]().

### Kernel Patching
Standard kernels reject the malformed USB packets used by `kamakiri`. Users must apply `disable-usb-checks-5.10.patch` [README-INSTALL.md:146]() and recompile the kernel to allow these raw transactions.

**Sources:** [README-INSTALL.md:132-152](), [README-INSTALL.zh-CN.md:84-104]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-USAGE.md](README-USAGE.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [mtkclient/Library/Connection/usblib.py](mtkclient/Library/Connection/usblib.py)
- [mtkclient/Library/Port.py](mtkclient/Library/Port.py)

</details>



This page provides systematic approaches to diagnose and resolve common issues when using MTKClient. The solutions cover device detection failures, platform-specific driver problems, permission errors, and operation-specific issues.

## Diagnostic Approach

MTKClient includes a debug mode that provides detailed logging for diagnosing issues. When this mode is enabled, the tool captures comprehensive communication traces between the host and the MediaTek device.

```bash
python mtk.py --debugmode [command]
```

This writes logs to `log.txt` [README.md:50-51](). The logging system is initialized in `Port.py` [mtkclient/Library/Port.py:25-26](), where it sets up the `logsetup` utility to handle both console output and file logging [mtkclient/Library/Port.py:44-50](). Internally, the `UsbClass` and `SerialClass` verify data transfers and log hexadecimal representations of RX/TX packets [mtkclient/Library/Connection/usblib.py:149-179]().

**Sources:** [README.md:49-51](), [mtkclient/Library/Port.py:25-50](), [mtkclient/Library/Connection/usblib.py:149-179]()

---

## Device Detection Issues

### Symptom: Device Not Detected

The handshake process is the primary point of failure for device detection. MTKClient attempts to sync with the Bootrom (BROM) or Preloader by sending a specific sequence `0xa0 0x0a 0x50 0x05` and waiting for an inverted echo [mtkclient/Library/Port.py:136-137]().

#### Handshake Logic and Code Entities

```mermaid
flowchart TD
    subgraph "Handshake_Logic (Port.py)"
        Start["handshake()"] --> Connect["cdc.connect()"]
        Connect --> RunHS["run_handshake()"]
        RunHS --> SendCmd["Write 0xa0 0x0a 0x50 0x05"]
        SendCmd --> WaitEcho["Read Inverted Echo"]
        WaitEcho --> Success["Device detected :)"]
    end

    subgraph "Code_Entities"
        PortClass["Port"]
        UsbClass["UsbClass"]
        SerialClass["SerialClass"]
        RunHSFunc["run_handshake()"]
        RunSerialHSFunc["run_serial_handshake()"]
    end

    PortClass -- "uses" --> UsbClass
    PortClass -- "uses" --> SerialClass
    PortClass -- "implements" --> RunHSFunc
    PortClass -- "implements" --> RunSerialHSFunc
```

**Sources:** [mtkclient/Library/Port.py:128-173](), [mtkclient/Library/Port.py:52-85]()

### V6 Protocol Chipsets (MT6781, MT6789, etc.)

**Issue:** Newer chipsets (MT6781, MT6789, MT6855, MT6886, MT6895, MT6983, MT8985) have patched Bootroms and use the V6 protocol [README.md:18-19]().

**Solution:**
1. **Preloader Mode:** Do not press any hardware buttons; just connect the USB cable [README.md:21]().
2. **Loader Option:** Use the `--loader` argument with a binary from the `Loaders/V6` directory [README.md:20]().
3. **ADB Force:** If the preloader is deactivated, use `adb reboot edl` to force the device into a connectable state [README.md:22]().

```bash
python mtk.py --loader Loaders/V6/MTK_AllInOne.bin [command]
```

**Sources:** [README.md:18-22](), [README-USAGE.md:28-31]()

### Legacy Chipsets - Button Combinations

**Issue:** Device fails to enter BROM mode.

**Solution:**
1. Power off the device.
2. Hold **Vol Up + Power** or **Vol Down + Power** [README.md:14-15]().
3. Connect USB and release buttons once detected [README.md:15-16]().

**Sources:** [README.md:14-16]()

---

## Platform-Specific Issues

### Windows Driver Problems

MTKClient on Windows relies on `UsbDk` for low-level USB access and the standard MTK Port drivers for serial communication [README.md:11](). The `UsbClass` attempts to load necessary DLLs from the `Windows` directory [mtkclient/Library/Connection/usblib.py:100-112]().

#### Windows Driver Diagnostic Flow

```mermaid
flowchart TD
    Start["Device_not_found_on_Windows"]
    CheckUsbDk["Check UsbDk installation"]
    CheckDriver["Check MTK Serial Port in Device Manager"]
    CheckVIDPID["Verify VID:0E8D PID:0003"]
    
    UsbDkFail["Install UsbDk (daynix/UsbDk)"]
    DriverFail["Install Stock MTK Port Driver"]
    
    Start --> CheckUsbDk
    CheckUsbDk -- "Not Installed" --> UsbDkFail
    CheckUsbDk -- "Installed" --> CheckDriver
    CheckDriver -- "Error/Missing" --> DriverFail
    CheckDriver -- "OK" --> CheckVIDPID
```

**Sources:** [README.md:11](), [mtkclient/Library/Connection/usblib.py:100-112]()

### Linux Permission and Driver Issues

**Issue:** `Permission denied` or device not appearing despite being connected.

**Solution:**
1. **udev Rules:** Ensure your user has access to the USB device.
2. **Group Membership:** Common groups include `plugdev` and `dialout`.
3. **Modprobe Blacklist:** For certain devices, specific kernel modules might interfere with the USB handshake.

**Sources:** [mtkclient/Library/Port.py:122-123](), [README.md:12]()

---

## Common Error Messages and Code Context

### "Handshake failed after retries"

This error is raised in `Port.run_handshake` [mtkclient/Library/Port.py:172]() when the tool fails to receive the expected echo from the device after the defined number of attempts.

**Causes:**
- **Cable/Port:** Faulty USB cable or port.
- **Timing:** The MediaTek bootloader is often only active for ~0.3 seconds [mtkclient/Library/Port.py:75]().
- **Wrong Mode:** Device is in charging mode instead of BROM/Preloader.

### "Write failed" or "Echo mismatch"

These occur during the `run_handshake` loop [mtkclient/Library/Port.py:149-154]().
- **Echo mismatch:** Indicates the device responded, but not with the expected inverted byte. This often happens if the device is in a different protocol state (e.g., already in DA mode).

### "No device detected. Is it connected?"

This error originates from `UsbClass.get_interface_count` [mtkclient/Library/Connection/usblib.py:196]() when `usb.core.find` returns `None` for the specified VID/PID [mtkclient/Library/Connection/usblib.py:183-186]().

**Sources:** [mtkclient/Library/Port.py:75-173](), [mtkclient/Library/Connection/usblib.py:183-197]()

---

## Debugging Techniques

### Using the Console for Live Feedback

When the tool is in a handshake loop, it provides visual feedback in the console. If you see repeated dots (`.`), the tool is successfully opening the port but failing the serial handshake [mtkclient/Library/Port.py:112-118]().

### Verification of Data

The `UsbClass.verify_data` method [mtkclient/Library/Connection/usblib.py:149-179]() is a key debugging hook. If the log level is set to `DEBUG`, it prints every byte sent (TX) and received (RX). It also attempts to decode XML responses used in the `DAXML` protocol [mtkclient/Library/Connection/usblib.py:160-170]().

### USB Backend Selection

MTKClient automatically selects the appropriate `libusb` backend based on the platform [mtkclient/Library/Connection/usblib.py:132-138](). On Windows, it specifically looks for `libusb-1.0.dll` (64-bit) or `libusb32-1.0.dll` (32-bit) [mtkclient/Library/Connection/usblib.py:136-138](). If the backend fails to load, the `self.backend` will be `None`, leading to detection failures.

**Sources:** [mtkclient/Library/Port.py:112-118](), [mtkclient/Library/Connection/usblib.py:132-179]()

---

## Operation Failures

### Flash Write Failures
- **Symptom:** `mtk.py w` or `wf` fails.
- **Check:** Ensure you are in DA mode. Full flash writes (`wf`) currently only work in DA mode [README-USAGE.md:246-249]().
- **Check:** For IoT devices (MT6261/MT2301), ensure the `--iot` flag is used [README-USAGE.md:206-210]().

### Bootloader Unlock Failures
- **Symptom:** `da seccfg unlock` fails.
- **Check:** Ensure partitions like `userdata`, `metadata`, and `md_udc` are erased first [README-USAGE.md:153-156]().
- **Check:** Verify if the device requires `vbmeta` verification to be disabled (`da vbmeta 3`) [README-USAGE.md:120-123]().

**Sources:** [README-USAGE.md:120-249]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [mtk_api.py](mtk_api.py)
- [mtkclient/Library/DA/legacy/extension/legacy.py](mtkclient/Library/DA/legacy/extension/legacy.py)
- [mtkclient/Library/DA/mtk_daloader.py](mtkclient/Library/DA/mtk_daloader.py)
- [mtkclient/Library/DA/storage.py](mtkclient/Library/DA/storage.py)
- [mtkclient/Library/DA/xflash/extension/xflash.py](mtkclient/Library/DA/xflash/extension/xflash.py)
- [mtkclient/config/brom_config.py](mtkclient/config/brom_config.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides technical details for developers who want to contribute to the `mtkclient` project. It covers the repository structure, build system, licensing, and specialized tools used for MediaTek reverse engineering and protocol implementation.

## Repository Structure and Project Configuration

The project uses a modern Python structure managed by `hatchling` [pyproject.toml:1-3](). It includes several non-Python components such as C-based payloads, pre-compiled binary loaders, and platform-specific drivers.

### Key Development Files

| File/Directory | Purpose |
|----------------|---------|
| `pyproject.toml` | Main project metadata, dependencies, and build configuration [pyproject.toml:5-45]() |
| `uv.lock` | Locked dependency versions for reproducible environments [uv.lock:1-40]() |
| `mtkclient/` | Core Python package containing the logic for BROM, DA, and Flash protocols |
| `mtkclient/Loader/` | Binary Download Agents (DA) and Preloaders used during device initialization [pyproject.toml:48-49]() |
| `mtkclient/payloads/` | Compiled stage1/stage2 exploit payloads [pyproject.toml:50-50]() |
| `mtkclient/Library/DA/` | Protocol implementations for `DALegacy`, `DAXFlash`, and `DAXML` [mtkclient/Library/DA/mtk_daloader.py:10-17]() |
| `Tools/` | Developer utility scripts for parsing and conversion [pyproject.toml:57-58]() |

**Code-to-Entity Mapping: Build and Distribution**

```mermaid
graph TD
    subgraph "Build_System_hatchling"
        PYPROJ["pyproject.toml"]
        HATCH["hatchling.build"]
    end

    subgraph "Core_Components"
        MTK_PY["mtkclient/mtk.py"]
        GUI_PY["mtkclient/mtk_gui.py"]
        STAGE2_PY["mtkclient/stage2.py"]
        API_PY["mtk_api.py"]
    end

    subgraph "Binary_Assets"
        LOADERS["mtkclient/Loader/*.bin"]
        PAYLOADS["mtkclient/payloads/*.bin"]
        DLLS["mtkclient/Windows/*.dll"]
    end

    PYPROJ -- "defines_scripts" --> MTK_PY
    PYPROJ -- "defines_scripts" --> GUI_PY
    PYPROJ -- "includes" --> LOADERS
    PYPROJ -- "includes" --> PAYLOADS
    
    MTK_PY -- "entry_point" --> MTK_MAIN["mtkclient.mtk:main"]
    GUI_PY -- "entry_point" --> GUI_MAIN["mtkclient.mtk_gui:main"]
    API_PY -- "uses" --> DA_HANDLER["mtkclient.Library.DA.mtk_da_handler:DaHandler"]
```

Sources: [pyproject.toml:1-64](), [uv.lock:25-40](), [mtk_api.py:6-9]()

## Developer Tools (`Tools/` directory)

The `Tools/` directory contains specialized utilities for developers working on adding support for new chipsets or analyzing MediaTek binaries. These are integrated into the environment via `project.scripts` [pyproject.toml:37-41]().

### `da_parser.py`
Used to parse Download Agent (DA) binaries to extract metadata, supported chipsets, and internal configurations. It is registered as a command-line script `da_parser` [pyproject.toml:40-40]().

### `brom_to_offs.py`
A utility to convert BROM dumps or addresses into offsets, useful when developing new exploits or analyzing BootROM behavior. Registered as `brom_to_offs` [pyproject.toml:41-41]().

Sources: [pyproject.toml:37-41](), [pyproject.toml:57-58]()

## Protocol and Extension Development

The project allows extending the functionality of Download Agents through binary patching. This is handled by extension classes that modify DA behavior in-memory.

### DA Extension Logic
*   **`LegacyExt`**: Handles patching `DA2` for older chipsets to enable custom memory reading [mtkclient/Library/DA/legacy/extension/legacy.py:46-82](). It looks for specific byte patterns to inject `LCmd.CUSTOM_READ` (0x29) and `LCmd.CUSTOM_WRITE` (0x2A) handlers [mtkclient/Library/DA/legacy/extension/legacy.py:17-21]().
*   **`XFlashExt`**: Implements custom commands for modern chipsets, such as `CUSTOM_RPMB_READ` (0x0F0009) and `CUSTOM_SEJ_HW` (0x0F000B) [mtkclient/Library/DA/xflash/extension/xflash.py:21-33](). It patches the DA to redirect `devctrl` calls to a custom `da_x.bin` payload [mtkclient/Library/DA/xflash/extension/xflash.py:73-81]().

**Code Entity Mapping: DA Extension and Storage**

```mermaid
graph TD
    subgraph "DA_Management"
        DALOADER["mtkclient.Library.DA.mtk_daloader:DAloader"]
        DACONFIG["mtkclient.Library.DA.daconfig:DAconfig"]
    end

    subgraph "Extensions"
        LEXT["mtkclient.Library.DA.legacy.extension.legacy:LegacyExt"]
        XEXT["mtkclient.Library.DA.xflash.extension.xflash:XFlashExt"]
        XMLEXT["mtkclient.Library.DA.xmlflash.extension.v6:XmlFlashExt"]
    end

    subgraph "Storage_Abstraction"
        STORAGE["mtkclient.Library.DA.storage:Storage"]
        DA_STORAGE["mtkclient.Library.DA.storage:DaStorage"]
        EMMC_PART["mtkclient.Library.DA.storage:EmmcPartitionType"]
    end

    DALOADER -- "initializes" --> DACONFIG
    DALOADER -- "uses" --> LEXT
    DALOADER -- "uses" --> XEXT
    DALOADER -- "uses" --> XMLEXT
    STORAGE -- "maps" --> DA_STORAGE
    STORAGE -- "identifies" --> EMMC_PART
```

Sources: [mtkclient/Library/DA/mtk_daloader.py:25-47](), [mtkclient/Library/DA/storage.py:8-42](), [mtkclient/Library/DA/xflash/extension/xflash.py:48-72]()

## Licensing and Maintenance

### License
The project is licensed under the **GNU General Public License v3 (GPLv3)** [LICENSE:1-28](). This is a copyleft license that ensures the software remains free for all users and requires that any modified versions also be released under the same license [LICENSE:10-20]().

### Maintenance
The project is maintained by **Bjoern Kerler** [pyproject.toml:8-10]().
*   **Issues**: Tracked at [https://github.com/bkerler/mtkclient/issues](https://github.com/bkerler/mtkclient/issues) [pyproject.toml:35-35]().
*   **Dependencies**: Managed via `pyproject.toml`, requiring Python >= 3.8 and libraries like `pyusb`, `pycryptodome`, and `pyside6` [pyproject.toml:14-24]().

Sources: [LICENSE:1-62](), [pyproject.toml:5-35]()

## Adding New Chipsets

To add support for a new chipset, developers typically need to update the hardware configuration database and protocol selectors.

1.  **Defining eFuse Layouts**: Adding the chipset's `hwcode` to the `Efuse` class in `mtkclient/config/brom_config.py` and mapping the base addresses for fuses [mtkclient/config/brom_config.py:7-20]().
2.  **Specifying DA Modes**: Determining if the chip uses `LEGACY` (3), `XFLASH` (5), or `XML` (6) protocols [mtkclient/config/brom_config.py:1-4]().
3.  **Hash Verification**: Ensuring the DA loader can verify the integrity of DA2 by calculating MD5, SHA1, or SHA256 hashes at specific offsets [mtkclient/Library/DA/mtk_daloader.py:124-138]().

**Code Entity Mapping: Chipset Configuration**

| Code Entity | File | Role |
|-------------|------|------|
| `DAmodes` | `mtkclient/config/brom_config.py` | Defines protocol generations (LEGACY=3, XFLASH=5, XML=6) [mtkclient/config/brom_config.py:1-4]() |
| `Efuse` | `mtkclient/config/brom_config.py` | Maps hardware-specific eFuse register addresses by `hwcode` [mtkclient/config/brom_config.py:7-12]() |
| `hwcode` | Various | Hexadecimal identifier (e.g., `0x6570`, `0x1209`) used to switch logic [mtkclient/config/brom_config.py:13-21]() |
| `StorageType` | `mtkclient/Library/DA/storage.py` | Enumerates hardware storage types (NOR, NAND, EMMC, UFS) [mtkclient/Library/DA/storage.py:8-14]() |

Sources: [mtkclient/config/brom_config.py:1-100](), [mtkclient/Library/DA/storage.py:8-14](), [mtkclient/Library/DA/mtk_daloader.py:83-99]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mtk.py](mtk.py)
- [mtkclient/Library/DA/xflash/xflash_lib.py](mtkclient/Library/DA/xflash/xflash_lib.py)
- [mtkclient/Library/DA/xmlflash/extension/v6.py](mtkclient/Library/DA/xmlflash/extension/v6.py)
- [mtkclient/Library/Exploit/exptools/aarch_tools.py](mtkclient/Library/Exploit/exptools/aarch_tools.py)
- [mtkclient/Library/Hardware/hwcrypto_sej.py](mtkclient/Library/Hardware/hwcrypto_sej.py)
- [mtkclient/config/brom_config.py](mtkclient/config/brom_config.py)
- [mtkclient/config/mtk_config.py](mtkclient/config/mtk_config.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides definitions and technical context for codebase-specific terms, hardware components, and exploitation jargon used within the `mtkclient` ecosystem.

## Core System Terms

### BROM (Boot ROM)
The read-only memory embedded in the MediaTek SoC containing the primary boot code. It is the first code to execute upon power-on. `mtkclient` communicates with BROM via a serial protocol over USB to perform initial handshakes and execute exploits.
*   **Implementation**: Handshake logic is found in `mtkclient/Library/mtk_preloader.py`.
*   **Sources**: [mtkclient/Library/mtk_preloader.py:155-180]()

### DA (Download Agent)
A secondary bootloader uploaded to the device's SRAM or DRAM by the BROM. The DA handles complex tasks like NAND/eMMC/UFS initialization and partition flashing. `mtkclient` supports several DA protocols: Legacy, XFlash, and XML.
*   **Implementation**: Protocol-specific logic is in `mtkclient/Library/DA/`.
*   **Sources**: [mtkclient/Library/DA/xflash/xflash_lib.py:28-60](), [mtkclient/Library/DA/xmlflash/xml_lib.py:84-111]()

### DAmodes
Enumeration of supported Download Agent protocol types used to determine the communication strategy.
*   `LEGACY` (3): Older chipsets using the PMT-based protocol.
*   `XFLASH` (5): Mid-range chipsets using the XFlash protocol.
*   `XML` (6): Modern chipsets using the XML-based communication protocol.
*   **Sources**: [mtkclient/config/brom_config.py:1-4](), [mtkclient/config/mtk_config.py:183-184]()

### hwcode & Chipconfig
`hwcode` is a 16-bit identifier (e.g., `0x6765`) retrieved from the device during handshake. `mtkclient` uses this code to look up a `Chipconfig` object in the hardware database (`hwconfig`), which defines register base addresses (Watchdog, UART, GCPU, SEJ) and DA capabilities.
*   **Sources**: [mtkclient/Library/mtk_preloader.py:174-194](), [mtkclient/config/mtk_config.py:194-201]()

---

## Security & Cryptography

### SBC (Secure Boot Check)
A hardware security feature where the BROM verifies the digital signature of the next boot stage (DA or Preloader). If SBC is enabled and no exploit is used, only MediaTek-signed binaries can be executed.
*   **Sources**: [mtkclient/mtk.py:40-40]()

### SLA (Service Level Authentication) & DAA (Download Agent Authentication)
Security challenges where the device requires a cryptographic signature from a remote server or local key to allow DA execution or sensitive flash operations.
*   **Implementation**: Handled via `generate_da_sla_signature` in XFlash.
*   **Sources**: [mtkclient/Library/DA/xflash/xflash_lib.py:14-14](), [mtkclient/Library/DA/xmlflash/xml_lib.py:25-25]()

### Hardware Crypto Engines (SEJ, HACC, DXCC)
*   **SEJ (Security Engine for JTAG)**: Handles encryption/decryption of keys and JTAG protection. Defined in `Sej` class.
*   **HACC (Hardware Accelerator for Crypto)**: Hardware block used for AES operations and hardware key derivation via registers like `HACC_AKEY0`.
*   **DXCC**: Modern CryptoCell-based engine found in newer SoCs.
*   **Sources**: [mtkclient/Library/Hardware/hwcrypto_sej.py:30-127](), [mtkclient/Library/Hardware/hwcrypto_sej.py:61-99](), [mtkclient/config/mtk_config.py:173-185]()

### RPMB (Replay Protected Memory Block)
A dedicated partition in eMMC/UFS storage used for secure data (e.g., rollback counters, keys). It requires a shared secret key programmed into the storage controller and the SoC. Errors in this area are handled by the extension libraries.
*   **Sources**: [mtkclient/Library/DA/xmlflash/extension/v6.py:27-36]()

---

## Exploits & Payloads

### Kamakiri, Carbonara, and Amonet
Code names for various BROM-level exploits used to bypass Secure Boot or execute unsigned code.
*   **Kamakiri**: Typically refers to a USB stack heap overflow exploit.
*   **Carbonara**: A specific exploit variant for newer chipsets.
*   **Sources**: [mtkclient/Library/DA/xflash/xflash_lib.py:69-80](), [mtkclient/Library/DA/xmlflash/xml_lib.py:26-28](), [mtkclient/mtk.py:85-86]()

### Heapbait & Hakujoudai
Specific payload/exploit techniques used in the `DAXML` protocol flow to gain execution.
*   **Sources**: [mtkclient/Library/DA/xmlflash/xml_lib.py:27-27]()

### Logic Flow: BROM to DA Extension
The following diagram illustrates the transition from the BROM environment to a patched DA with custom extensions using the `XmlFlashExt` class to hijack commands.

**System Transition Diagram**
```mermaid
graph TD
    subgraph "BROM_Space"
        A["mtk_preloader::Preloader"] --> B["Port::handshake()"]
        B --> C["GET_HW_CODE (0xFD)"]
        C --> D{"SBC/SLA Enabled?"}
    end

    subgraph "Exploit_Space"
        D -- "Yes" --> E["Kamakiri/Carbonara Exploit"]
        E --> F["Payload Execution"]
    end

    subgraph "DA_Space"
        F --> G["DAXFlash / DAXML Load"]
        G --> H["XmlFlashExt::patch_custom_command()"]
        H --> I["Custom CMD:CUSTOM (0x68000000)"]
    end

    D -- "No" --> G
```
*   **Sources**: [mtkclient/Library/mtk_preloader.py:142-179](), [mtkclient/Library/DA/xmlflash/extension/v6.py:63-130]()

---

## Storage & Partitioning

### PMT (Partition Management Table) & GPT (GUID Partition Table)
*   **PMT**: A legacy MediaTek-specific partition table format used in older devices.
*   **GPT**: The standard modern partition table format. `mtkclient` parses these to identify partition offsets via the `Partition` class.
*   **Sources**: [mtkclient/Library/DA/xflash/xflash_lib.py:61-61](), [mtkclient/Library/DA/xflash/xflash_lib.py:160-161](), [mtkclient/config/mtk_config.py:41-41]()

### EMI (External Memory Interface)
Settings required to initialize DRAM. Without correct EMI settings, the DA cannot access system RAM and is restricted to the much smaller SRAM.
*   **Sources**: [mtkclient/Library/DA/xmlflash/xml_lib.py:182-185]()

### seccfg & VBMeta
*   **seccfg**: A partition (or data structure) that stores the bootloader lock state (Locked/Unlocked). Supported versions include `SecCfgV3` and `SecCfgV4`.
*   **VBMeta**: Part of Android Verified Boot (AVB), containing hashes and signatures for other partitions.
*   **Sources**: [mtkclient/Library/DA/xmlflash/extension/v6.py:23-23]()

---

## Technical Mapping

### Code Entity to Concept Mapping
This diagram maps high-level concepts to the specific classes and files that implement them.

**Concept to Code Mapping**
```mermaid
classDiagram
    class BootProcess {
        mtk_preloader.py : Preloader
        mtk_da_handler.py : DaHandler
    }
    class Protocols {
        xflash_lib.py : DAXFlash
        xml_lib.py : DAXML
    }
    class Security {
        hwcrypto_sej.py : Sej
        v6.py : XmlFlashExt
        seccfg.py : SecCfgV3/V4
    }
    class Hardware {
        brom_config.py : Chipconfig
        mtk_config.py : MtkConfig
    }

    BootProcess --> Hardware : Uses hwcode
    Protocols --> Security : Authenticates (SLA)
    Protocols --> Hardware : Reads Chipconfig.damode
    Security --> Hardware : Accesses sej_base
```
*   **Sources**: [mtkclient/Library/mtk_preloader.py:39-122](), [mtkclient/Library/DA/xflash/xflash_lib.py:28-67](), [mtkclient/Library/Hardware/hwcrypto_sej.py:127-190](), [mtkclient/config/brom_config.py:194-200]()

### Miscellaneous Terms
*   **CQDMA**: Central Queue Direct Memory Access, often used for fast memory operations in payloads. [mtkclient/config/mtk_config.py:173-174]()
*   **MTEE (MediaTek Trusted Execution Environment)**: The secure world OS running on the SoC. [mtkclient/Library/Hardware/hwcrypto_sej.py:184-186]()
*   **OTP (One-Time Programmable)**: eFuse-based memory used for storing permanent hardware IDs and security keys. Handled by `get_otp` and `set_otp`. [mtkclient/config/mtk_config.py:119-130]()
*   **BMT (Bad Block Management Table)**: Used in NAND flash to map out physical defects. [mtkclient/config/mtk_config.py:46-48]()
*   **XFlash**: A protocol used by newer MediaTek DAs. The implementation in `DAXFlash` handles the packet magic `0xFEEEEEEF`. [mtkclient/Library/DA/xflash/xflash_lib.py:124-124]()