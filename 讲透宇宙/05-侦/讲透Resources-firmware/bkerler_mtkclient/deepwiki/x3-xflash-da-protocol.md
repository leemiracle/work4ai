<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · extra page XFlash DA Protocol · fetched 2026-11-16 -->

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

