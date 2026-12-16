<!-- source: DeepWiki mcp.deepwiki.com · repo bkerler/mtkclient · extra page DA Extensions and Custom Commands · fetched 2026-11-16 -->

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

