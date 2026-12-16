<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nvidia-retimer · extra page Error Handling and Extended Error Reporting · fetched 2026-11-24 -->

# Error Handling and Extended Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerFwOverI2C.c](concurrent-update/updateRetimerFwOverI2C.c)
- [concurrent-update/updateRetimerFwOverI2C.h](concurrent-update/updateRetimerFwOverI2C.h)

</details>



## Purpose and Scope
This page details the error handling architecture, NACK and checksum error classification, extended error register parsing, retry logic, and write-protection (WP) verification mechanisms utilized during the concurrent firmware update path over I2C in `nvidia-retimer`. 

---

## 1. Error Classification and Code Ranges
The subsystem categorizes failure conditions into distinct numeric ranges within `updateRetimerFwOverI2C.h`. These error codes distinguish between input argument errors, I2C/FPGA communication failures, write/read NACKs, CRC/checksum discrepancies, and composite image parsing errors [concurrent-update/updateRetimerFwOverI2C.h:108-171]().

### Error Code Ranges Table

| Range / Value | Category / Description | Representative Enum / Constant |
| :--- | :--- | :--- |
| `100` – `127` | General / Input / Communication Errors | `ERROR_INPUT_ARGUMENTS`, `ERROR_OPEN_FIRMWARE`, `ERROR_IOCTL_I2C_RDWR_FAILURE`, `ERROR_FPGA_NOT_READY` [concurrent-update/updateRetimerFwOverI2C.h:109-126]() |
| `0x200` – `0x208` | Write NACK Errors (Per-Retimer & All) | `ERROR_UPG_NACK_RETIMER0` to `ERROR_UPG_NACK_RETIMER_ALL` [concurrent-update/updateRetimerFwOverI2C.h:128-137]() |
| `0x209` | Write-Protection Asserted Before Update | `ERROR_UPG_WP_ASSERTED_BEFORE_UPDATE` [concurrent-update/updateRetimerFwOverI2C.h:138]() |
| `0x300` – `0x307` | Read NACK Errors (Per-Retimer) | `ERROR_READ_NACK_RETIMER0` to `ERROR_READ_NACK_RETIMER7` [concurrent-update/updateRetimerFwOverI2C.h:140-148]() |
| `0x400` – `0x408` | Checksum / CRC Verification Errors | `ERROR_UPG_CRC_RETIMER0` to `ERROR_UPG_CRC_RETIMER_ALL` [concurrent-update/updateRetimerFwOverI2C.h:149-158]() |
| `0x500` – `0x508` | Composite Image Parsing-Specific Errors | `ERROR_COMPOSITE_IMAGE_HEADER_CORRUPT`, `ERROR_COMPOSITE_UNSUPPORTED_VERSION` [concurrent-update/updateRetimerFwOverI2C.h:160-168]() |
| `0xFF` | Unknown Error | `ERROR_UNKNOWN` [concurrent-update/updateRetimerFwOverI2C.h:170]() |

The codebase maintains an error code-to-string translation table (`table`) that maps underlying hardware error codes to descriptive diagnostic strings [concurrent-update/updateRetimerFwOverI2C.c:50-58]().

Sources: [concurrent-update/updateRetimerFwOverI2C.h:108-171](), [concurrent-update/updateRetimerFwOverI2C.c:50-58]()

---

## 2. Extended Error Register Parsing and FPGA Secondary RegTBL
When I2C transactions or retimer EEPROM updates fail, the FPGA captures extended diagnostic details in its secondary register table (`FPGA_SECONDARY_REGTBL`) [concurrent-update/updateRetimerFwOverI2C.h:91-92](). 

### Data Structures for Extended Errors
The structures `RetimerAddrErrorCode`, `extendedErrorCode`, and `ErrorCodeMapTable` define how error states are parsed from the hardware registers [concurrent-update/updateRetimerFwOverI2C.h:201-220]():

```c
typedef struct {
	uint8_t RET_EEPROM_I2C_ERROR_ADDR;
	uint8_t RET_EEPROM_I2C_ERROR_CODE;
} RetimerAddrErrorCode;

typedef struct {
	RetimerAddrErrorCode AddrErrorCode[8];
	uint8_t globalWp;
	uint8_t retimerEEPROMmuxSel;
} extendedErrorCode;
```

Specific error definitions include controller timeouts and downstream NACK codes mapped in `table`:
* `0x00`: `"NO_ERR"` [concurrent-update/updateRetimerFwOverI2C.c:51]()
* `0x05`: `"ERR_I2C_CONTROLLER_FSM_TIMEOUT "` [concurrent-update/updateRetimerFwOverI2C.c:52]()
* `0x06`: `"ERR_I2C_DOWNSTREAM_TIMEOUT "` [concurrent-update/updateRetimerFwOverI2C.c:53]()
* `0x07`: `"ERR_I2C_NACK_FROM_DEV_ADDR "` [concurrent-update/updateRetimerFwOverI2C.c:54]()
* `0x08`: `"ERR_I2C_NACK_FROM_DEV_CMD_DATA"` [concurrent-update/updateRetimerFwOverI2C.c:55]()
* `0x15`: `"ERR_PCIE_TIMEOUT_STOPPED_RT_EEPROM_UPDATE "` [concurrent-update/updateRetimerFwOverI2C.c:57]()

```mermaid
title "Extended Error Parsing Flow (Natural Language to Code Space)"

graph TD
    A["FPGA_SECONDARY_REGTBL"] -->|"Reads Offset 0x4B"| B["extendedErrorCode"]
    B -->|"Extracts AddrErrorCode[8]"| C["RetimerAddrErrorCode"]
    C -->|"RET_EEPROM_I2C_ERROR_CODE"| D["table (ErrorCodeMapTable)"]
    D -->|"Matches Error ID"| E["Error String / Log"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [concurrent-update/updateRetimerFwOverI2C.h:91-98](), [concurrent-update/updateRetimerFwOverI2C.h:201-220](), [concurrent-update/updateRetimerFwOverI2C.c:50-58]()

---

## 3. Write-Protection (WP) Errors and Checks
Before executing a firmware update, the update pipeline evaluates global and per-retimer write-protection states via the FPGA Primary RegTBL (`FPGA_PRIMARY_REGTBL`) [concurrent-update/updateRetimerFwOverI2C.h:84-86]().

* **Global WP Mask**: Checked via `GLOBAL_WP_L_MASK` (`0x10`) [concurrent-update/updateRetimerFwOverI2C.h:96]().
* **Per-Retimer WP Offset**: Located at `FPGA_PRI_REGTBL_RETIMER_WP_OFFSET` (`0x45`) [concurrent-update/updateRetimerFwOverI2C.h:86]().
* **Assertion Handling**: If write-protection is asserted on a target retimer prior to flashing, the operation is aborted and returns `ERROR_UPG_WP_ASSERTED_BEFORE_UPDATE` (`0x209`) [concurrent-update/updateRetimerFwOverI2C.h:138]().

Sources: [concurrent-update/updateRetimerFwOverI2C.h:84-96](), [concurrent-update/updateRetimerFwOverI2C.h:138]()

---

## 4. Retry Logic and Failure Recovery
To handle transient I2C bus congestion or temporary device unresponsiveness during firmware flashing, update and verification loops implement bounded retry counts and timeouts:

* **Maximum Retry Count**: `MAX_UPDATE_RETRYCOUNT` is set to `2` [concurrent-update/updateRetimerFwOverI2C.h:39]().
* **Timeout Bounds**: `MAX_TIMEOUT_SEC` is configured to `60` seconds per operation phase [concurrent-update/updateRetimerFwOverI2C.h:40]().
* **Error Thresholds**: Operations failing past retry thresholds trigger specific terminal error codes such as `ERROR_PROG_OVER_THREE_TIMES` or `ERROR_CHECKERR_OVER_THREE_TIMES` [concurrent-update/updateRetimerFwOverI2C.h:121-122]().

```mermaid
title "Retry and Verification Pipeline (Code Space Mapping)"

graph TD
    A["retimerBitmap"] -->|"Execute Update"| B{"Write Success?"}
    B -- "NACK / Fail" --> C{"Retry Count < MAX_UPDATE_RETRYCOUNT"}
    C -- "Yes" --> D["Increment Retry / Delay"] --> B
    C -- "No" --> E["Return ERROR_WRITE_NACK / ERROR_UPG_NACK"]
    B -- "Pass" --> F["Verify Checksum / CRC"]
    F -- "CRC Mismatch" --> G["Return ERROR_CHECKSUM / ERROR_UPG_CRC"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [concurrent-update/updateRetimerFwOverI2C.h:39-42](), [concurrent-update/updateRetimerFwOverI2C.h:121-122](), [concurrent-update/updateRetimerFwOverI2C.h:128-158]()

---

## 5. Event Logging and Message Registry
Errors encountered during validation, NACK detection, or checksum verification are reported to OpenBMC's logging daemon (`xyz.openbmc_project.Logging`) via helper wrappers [concurrent-update/updateRetimerFwOverI2C.c:88-128]().

* `prepareMessageRegistry()`: Iterates through target retimer bitmasks (`arrRetimer`) and formats specific messages for transfer failures, target determination, successful updates, and activation states [concurrent-update/updateRetimerFwOverI2C.c:88-111]().
* `genericMessageRegistry()`: Acts as a wrapper on top of `emitLogMessage()` to pass custom arguments for Redfish message IDs such as `ResourceEvent.1.0.ResourceErrorsDetected` [concurrent-update/updateRetimerFwOverI2C.c:115-128]().

Sources: [concurrent-update/updateRetimerFwOverI2C.c:88-128]()

---

