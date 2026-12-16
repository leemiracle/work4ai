<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · extra page XML DA Protocol · fetched 2026-11-16 -->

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

