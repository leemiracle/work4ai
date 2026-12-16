<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/internalblue · page 4 Firmware Management · fetched 2026-11-16 -->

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

