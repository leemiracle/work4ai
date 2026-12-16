<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · extra page Legacy DA Protocol · fetched 2026-11-16 -->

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

