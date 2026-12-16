<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nvidia-retimer · page 2 Concurrent Firmware Update Subsystem · fetched 2026-11-22 -->

# Concurrent Firmware Update Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concurrent-update/updateRetimerFwOverI2C.c](concurrent-update/updateRetimerFwOverI2C.c)
- [concurrent-update/updateRetimerMain.c](concurrent-update/updateRetimerMain.c)

</details>



The Concurrent Firmware Update Subsystem manages firmware deployments across NVIDIA HGX PCIe retimers over an I2C interface utilizing FPGA Dual-Port RAM (DPRAM) paging [concurrent-update/updateRetimerMain.c:74-220](). This subsystem coordinates command execution, target validation, write-protection (WP) verification, error reporting, and event logging across up to eight target retimers [concurrent-update/updateRetimerMain.c:118-120]().

For detailed technical references, refer to the child pages:
- [Update CLI (updateRetimerMain.c)](#2.1)
- [I2C / FPGA Register Layer](#2.2)
- [Composite Firmware Image Format](#2.3)
- [Event Logging and Message Registry](#2.4)

Title: Firmware Update Pipeline Architecture
```mermaid
graph TD
    CLI["updateRetimerMain.c:main"] -->|Mmaps & Validates| IMG["Composite Firmware Image"]
    CLI -->|Parses Header| PARSE["parseCompositeImage"]
    PARSE -->|Generates Ops| DRV["updateRetimerFwOverI2C.c"]
    DRV -->|Sends I2C Commands| FPGA["FPGA DPRAM Register Layer"]
    FPGA -->|Polls Status| RT["PCIe Retimers 0-7"]
    DRV -->|Emits Logs| LOG["prepareMessageRegistry / emitLogMessage"]
```
Sources: [concurrent-update/updateRetimerMain.c:74-220](), [concurrent-update/updateRetimerFwOverI2C.c:88-111]()

---

## 2.1 Update CLI (`updateRetimerMain.c`)

The command-line interface handles invocation parameters, command validation, memory mapping of firmware image binaries, target bitmap intersections, and write-protection filtering [concurrent-update/updateRetimerMain.c:74-121](). It orchestrates the execution flow for both update and read pipelines [concurrent-update/updateRetimerMain.c:161-220]().

For comprehensive documentation on argument parsing, mmap strategies, WP verification, and pipeline execution, see [Update CLI (updateRetimerMain.c)](#2.1).

Sources: [concurrent-update/updateRetimerMain.c:74-220]()

---

## 2.2 I2C / FPGA Register Layer

The I2C and FPGA register driver layer provides low-level abstractions for communicating with the FPGA controller [concurrent-update/updateRetimerFwOverI2C.c:18-35](). It handles DPRAM paging, primary and secondary register table operations, command dispatch via `send_i2c_cmd`, and status polling.

For detailed register maps, command enums, and error handling mechanics, refer to:
- [I2C / FPGA Register Layer](#2.2)
- [Register Map, Enums and Data Structures](#2.2.1)
- [Error Handling and Extended Error Reporting](#2.2.2)

Title: I2C Command Dispatch and FPGA Interaction
```mermaid
graph LR
    OP["update_operation"] -->|Calls| SCMD["send_i2c_cmd"]
    SCMD -->|Writes I2C Bus| FD["/dev/i2c-X"]
    FD -->|DPRAM Paging| FPGA_REG["FPGA Register Tables"]
    FPGA_REG -->|Status Polling| ERR_MAP["ErrorCodeMapTable table"]
    ERR_MAP -->|Classifies Err| LOG_SYS["emitLogMessage"]
```
Sources: [concurrent-update/updateRetimerFwOverI2C.c:32-58]()

### 2.2.1 Register Map, Enums and Data Structures

Data structures such as `RetimerFWCommand`, extended error codes, and `ErrorCodeMapTable` define the communication protocol state machine [concurrent-update/updateRetimerFwOverI2C.c:50-58](). 

For full layout definitions, offsets, masks, and status structures, see [I2C / FPGA Register Layer](#2.2).

Sources: [concurrent-update/updateRetimerFwOverI2C.c:50-58]()

### 2.2.2 Error Handling and Extended Error Reporting

The subsystem classifies NACKs, timeouts, and checksum failures, parsing extended error registers to trigger recovery actions or descriptive log events [concurrent-update/updateRetimerFwOverI2C.c:47-58]().

For detailed error classification tables and retry logic, see [I2C / FPGA Register Layer](#2.2).

Sources: [concurrent-update/updateRetimerFwOverI2C.c:47-58]()

---

## 2.3 Composite Firmware Image Format

Firmware packages use a structured composite image format identified by `CompositeImageHeaderUuid` and individual component headers carrying the `ComponentHeaderMagic` signature (`RTIH`) [concurrent-update/updateRetimerFwOverI2C.c:60-65](). 

For information on CRC validation, apply bitmaps, and fallback mechanisms for bare binary images, see [Composite Firmware Image Format](#2.3).

Sources: [concurrent-update/updateRetimerFwOverI2C.c:60-65]()

---

## 2.4 Event Logging and Message Registry

The subsystem integrates with OpenBMC event logging through wrappers like `prepareMessageRegistry` and `genericMessageRegistry` [concurrent-update/updateRetimerFwOverI2C.c:88-128](). These functions format messages for `xyz.openbmc_project.Logging` using Redfish Update.1.0 message IDs, severities, and resolutions.

For specific message ID mappings, severity levels, and sd-bus integration details, see [Event Logging and Message Registry](#2.4).

Sources: [concurrent-update/updateRetimerFwOverI2C.c:88-128]()

---

