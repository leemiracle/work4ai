<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nvidia-retimer · extra page Register Map, Enums and Data Structures · fetched 2026-11-22 -->

# Register Map, Enums and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerFwOverI2C.h](concurrent-update/updateRetimerFwOverI2C.h)

</details>



## Purpose and Scope

This section details the low-level register definitions, memory offsets, byte masks, command enumerations, error codes, and core data structures defined in `concurrent-update/updateRetimerFwOverI2C.h`. These definitions form the structural foundation for communicating with the FPGA, managing write-protection states, parsing composite images, and handling I2C transaction-based error reporting during the retimer firmware update lifecycle [concurrent-update/updateRetimerFwOverI2C.h:1-227]().

Sources:
- `concurrent-update/updateRetimerFwOverI2C.h:1-227`

---

## FPGA Register Offsets and Byte Masks

The FPGA exposes specific control and status registers mapped to designated memory offsets. Operations interacting with the FPGA image size, checksums, and update/read status utilize these fixed addresses and bitmasks.

### Key Register Offsets
- `FPGA_IMG_SIZE_REG` (`0x040000`): Register used to write or verify the firmware image size [concurrent-update/updateRetimerFwOverI2C.h:55]().
- `FPGA_CHKSUM_REG` (`0x040004`): Register used for passing firmware checksum data [concurrent-update/updateRetimerFwOverI2C.h:56]().
- `FPGA_UPDATE_STATUS_REG` (`0x040008`): Register reflecting the current state of the firmware update execution path [concurrent-update/updateRetimerFwOverI2C.h:57]().
- `FPGA_READ_STATUS_REG` (`0x04000C`): Register tracking the status of firmware readback operations [concurrent-update/updateRetimerFwOverI2C.h:58]().

### Byte Extraction and Nibble Masks
To isolate specific bytes and nibbles from multi-byte values during packet construction and register parsing, the header defines standard masks:
- `BYTE0` (`0x000000FF`) through `BYTE3` (`0xFF000000`) [concurrent-update/updateRetimerFwOverI2C.h:61-64]().
- `NIBBLE` (`0xF`) for 4-bit field extractions [concurrent-update/updateRetimerFwOverI2C.h:67]().

### RegTBL and CPLD Macros
Write protection and multiplexer selection rely on primary and secondary register tables (`RegTBL`) accessible via I2C:
- `FPGA_PRIMARY_REGTBL` (`0x31`) and `FPGA_PRI_REGTBL_RETIMER_WP_OFFSET` (`0x45`) govern per-retimer write protection [concurrent-update/updateRetimerFwOverI2C.h:84-86]().
- `FPGA_SECONDARY_REGTBL` (`0x31`) and `FPGA_SEC_REGTBL_FWCONTROLLER_OFFSET` (`0x4B`) manage extended error reporting [concurrent-update/updateRetimerFwOverI2C.h:90-92]().
- `GLOBAL_WP_L_MASK` (`0x10`) and `RET_MUX_SEL_MASK` (`0x0F`) extract global write-protection states and channel multiplexer selections [concurrent-update/updateRetimerFwOverI2C.h:96-97]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FPGAImageSizeRegister"]
        B["PrimaryRegisterTableWP"]
        C["SecondaryRegisterTableErrors"]
    end
    subgraph "CodeEntitySpace"
        D["FPGA_IMG_SIZE_REG:0x040000"]
        E["FPGA_PRIMARY_REGTBL:0x31"]
        F["FPGA_SECONDARY_REGTBL:0x31"]
    end
    A --> D
    B --> E
    C --> F
```

Sources:
- `concurrent-update/updateRetimerFwOverI2C.h:55-97`

---

## Command Enums and Retimer Bitmaps

Firmware operations are directed via the `RetimerFWCommand` enumeration, while target retimer selections are represented using bitmasks defined in `RETIMER_MASK`.

### `RetimerFWCommand`
This enumeration defines whether an operation triggers a firmware update or a firmware read-back path [concurrent-update/updateRetimerFwOverI2C.h:185-192]().
- `RETIMER_FW_UPDATE` (`0x0`): Selects the update command mode [concurrent-update/updateRetimerFwOverI2C.h:190]().
- `RETIMER_FW_READ` (`0x1`): Selects the read-back command mode [concurrent-update/updateRetimerFwOverI2C.h:191]().

### `RETIMER_MASK`
Bitmasks representing individual or bulk target retimer slots (retimer indices 0 through 7) [concurrent-update/updateRetimerFwOverI2C.h:173-183]().
- `RETIMER0` (`0x01`) through `RETIMER7` (`0x80`) [concurrent-update/updateRetimerFwOverI2C.h:174-181]().
- `RETIMERALL` (`0xFF`) targets all available retimer slots simultaneously [concurrent-update/updateRetimerFwOverI2C.h:182]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RetimerFWCommandEnum"]
        B["RetimerBitmaskSelector"]
    end
    subgraph "CodeEntitySpace"
        C["RetimerFWCommand:RETIMER_FW_UPDATE/RETIMER_FW_READ"]
        D["RETIMER_MASK:RETIMER0-RETIMERALL"]
    end
    A --> C
    B --> D
```

Sources:
- `concurrent-update/updateRetimerFwOverI2C.h:173-193`

---

## Error Classification Definitions

The header establishes a comprehensive numeric error code scheme categorized by failure domain, spanning argument validation, I2C execution failures, NACK events, checksum mismatches, and composite image parsing errors [concurrent-update/updateRetimerFwOverI2C.h:108-171]().

### Error Code Ranges
- **General & I2C Pipeline Errors** (`100` - `127`): Includes `ERROR_INPUT_ARGUMENTS` (`100`), `ERROR_OPEN_FIRMWARE` (`105`), `ERROR_IOCTL_I2C_RDWR_FAILURE` (`110`), and `ERROR_FPGA_NOT_READY` (`125`) [concurrent-update/updateRetimerFwOverI2C.h:109-126]().
- **Write NACK Errors** (`0x200` - `0x209`): Comprises `ERROR_WRITE_NACK` (`0x200`), per-retimer NACKs (`ERROR_UPG_NACK_RETIMER0` through `ERROR_UPG_NACK_RETIMER7`), `ERROR_UPG_NACK_RETIMER_ALL` (`0x208`), and write protection assertion errors (`ERROR_UPG_WP_ASSERTED_BEFORE_UPDATE` (`0x209`)) [concurrent-update/updateRetimerFwOverI2C.h:128-138]().
- **Read NACK Errors** (`0x300` - `0x307`): Ranges from `ERROR_READ_NACK` (`0x300`) to `ERROR_READ_NACK_RETIMER7` (`0x307`) [concurrent-update/updateRetimerFwOverI2C.h:140-148]().
- **Checksum / CRC Errors** (`0x400` - `0x408`): Covers `ERROR_CHECKSUM` (`0x400`), per-retimer CRC validation failures, and global CRC error flags [concurrent-update/updateRetimerFwOverI2C.h:149-158]().
- **Composite Image Parsing Errors** (`0x500` - `0x508`): Includes header corruption flags (`ERROR_COMPOSITE_IMAGE_HEADER_CORRUPT` (`0x500`)), truncation errors (`ERROR_COMPOSITE_IMAGE_TRUNCATED` (`0x501`)), and version/bound verification faults [concurrent-update/updateRetimerFwOverI2C.h:160-168]().
- **Fallback Flag**: `ERROR_UNKNOWN` (`0xff`) [concurrent-update/updateRetimerFwOverI2C.h:170]().

Sources:
- `concurrent-update/updateRetimerFwOverI2C.h:108-171`

---

## Core Data Structures

Data structures defined in the header map hardware register states and maintain lookup tables for human-readable error descriptions [concurrent-update/updateRetimerFwOverI2C.h:201-220]().

### `RetimerAddrErrorCode`
Stores the I2C error address and specific error code reported by individual retimer EEPROM update sub-blocks as defined in the FPGA internal architecture specification [concurrent-update/updateRetimerFwOverI2C.h:201-204]().
- `RET_EEPROM_I2C_ERROR_ADDR`: `uint8_t` holding the failing address offset [concurrent-update/updateRetimerFwOverI2C.h:202]().
- `RET_EEPROM_I2C_ERROR_CODE`: `uint8_t` holding the associated error code [concurrent-update/updateRetimerFwOverI2C.h:203]().

### `extendedErrorCode`
Maps the register table (`RegTBL`) layout for comprehensive retimer firmware update error retrieval [concurrent-update/updateRetimerFwOverI2C.h:211-215]().
- `AddrErrorCode[8]`: Array of `RetimerAddrErrorCode` mapping error states across all 8 potential retimer instances [concurrent-update/updateRetimerFwOverI2C.h:212]().
- `globalWp`: `uint8_t` tracking the global write-protect status [concurrent-update/updateRetimerFwOverI2C.h:213]().
- `retimerEEPROMmuxSel`: `uint8_t` indicating the active EEPROM multiplexer channel [concurrent-update/updateRetimerFwOverI2C.h:214]().

### `ErrorCodeMapTable`
A key-value pairing structure used to map numeric error codes to descriptive message strings [concurrent-update/updateRetimerFwOverI2C.h:217-220]().
- `errorCode`: `uint8_t` representing the error identifier [concurrent-update/updateRetimerFwOverI2C.h:218]().
- `errorString`: `char *` containing the human-readable explanation [concurrent-update/updateRetimerFwOverI2C.h:219]().

Sources:
- `concurrent-update/updateRetimerFwOverI2C.h:201-220`

---

