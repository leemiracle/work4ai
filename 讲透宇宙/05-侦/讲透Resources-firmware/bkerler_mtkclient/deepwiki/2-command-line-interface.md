<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · page 2 Command Line Interface · fetched 2026-11-16 -->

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

