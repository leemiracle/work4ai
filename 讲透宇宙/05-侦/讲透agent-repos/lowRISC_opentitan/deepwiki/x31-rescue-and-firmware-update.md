<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Rescue and Firmware Update · fetched 2026-11-19 -->

# Rescue and Firmware Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/silicon_creator/lib/boot_svc/boot_svc_empty.c](sw/device/silicon_creator/lib/boot_svc/boot_svc_empty.c)
- [sw/device/silicon_creator/lib/boot_svc/boot_svc_empty.h](sw/device/silicon_creator/lib/boot_svc/boot_svc_empty.h)
- [sw/device/silicon_creator/lib/boot_svc/boot_svc_empty_unittest.cc](sw/device/silicon_creator/lib/boot_svc/boot_svc_empty_unittest.cc)
- [sw/device/silicon_creator/lib/drivers/alert_functest.c](sw/device/silicon_creator/lib/drivers/alert_functest.c)
- [sw/device/silicon_creator/lib/drivers/rstmgr.c](sw/device/silicon_creator/lib/drivers/rstmgr.c)
- [sw/device/silicon_creator/lib/drivers/rstmgr.h](sw/device/silicon_creator/lib/drivers/rstmgr.h)
- [sw/device/silicon_creator/lib/drivers/watchdog_functest.c](sw/device/silicon_creator/lib/drivers/watchdog_functest.c)
- [sw/device/silicon_creator/lib/rescue/BUILD](sw/device/silicon_creator/lib/rescue/BUILD)
- [sw/device/silicon_creator/lib/rescue/dfu.c](sw/device/silicon_creator/lib/rescue/dfu.c)
- [sw/device/silicon_creator/lib/rescue/dfu.h](sw/device/silicon_creator/lib/rescue/dfu.h)
- [sw/device/silicon_creator/lib/rescue/rescue.c](sw/device/silicon_creator/lib/rescue/rescue.c)
- [sw/device/silicon_creator/lib/rescue/rescue.h](sw/device/silicon_creator/lib/rescue/rescue.h)
- [sw/device/silicon_creator/lib/rescue/rescue_spi.c](sw/device/silicon_creator/lib/rescue/rescue_spi.c)
- [sw/device/silicon_creator/lib/rescue/rescue_usb.c](sw/device/silicon_creator/lib/rescue/rescue_usb.c)
- [sw/device/silicon_creator/lib/rescue/rescue_xmodem.c](sw/device/silicon_creator/lib/rescue/rescue_xmodem.c)
- [sw/device/silicon_creator/lib/rescue/sfdp.c](sw/device/silicon_creator/lib/rescue/sfdp.c)
- [sw/device/silicon_creator/lib/rescue/sfdp.h](sw/device/silicon_creator/lib/rescue/sfdp.h)
- [sw/device/silicon_creator/rom/e2e/shutdown_alert/rom_e2e_shutdown_alert_config_test.c](sw/device/silicon_creator/rom/e2e/shutdown_alert/rom_e2e_shutdown_alert_config_test.c)
- [sw/device/silicon_creator/rom_ext/e2e/boot_svc/BUILD](sw/device/silicon_creator/rom_ext/e2e/boot_svc/BUILD)
- [sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_empty_test.c](sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_empty_test.c)
- [sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_min_sec_ver_test.c](sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_min_sec_ver_test.c)
- [sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_next_test.c](sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_next_test.c)
- [sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_primary_test.c](sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_primary_test.c)
- [sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_test_lib.c](sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_test_lib.c)
- [sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_test_lib.h](sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_test_lib.h)
- [sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_wakeup_test.c](sw/device/silicon_creator/rom_ext/e2e/boot_svc/boot_svc_wakeup_test.c)
- [sw/device/silicon_creator/rom_ext/e2e/defs.bzl](sw/device/silicon_creator/rom_ext/e2e/defs.bzl)
- [sw/device/silicon_creator/rom_ext/e2e/handoff/BUILD](sw/device/silicon_creator/rom_ext/e2e/handoff/BUILD)
- [sw/device/silicon_creator/rom_ext/e2e/handoff/fault_start.S](sw/device/silicon_creator/rom_ext/e2e/handoff/fault_start.S)
- [sw/device/silicon_creator/rom_ext/e2e/lockdown/BUILD](sw/device/silicon_creator/rom_ext/e2e/lockdown/BUILD)
- [sw/device/silicon_creator/rom_ext/e2e/rescue/BUILD](sw/device/silicon_creator/rom_ext/e2e/rescue/BUILD)
- [sw/device/silicon_owner/bare_metal/BUILD](sw/device/silicon_owner/bare_metal/BUILD)
- [sw/host/opentitanlib/src/chip/device_id.rs](sw/host/opentitanlib/src/chip/device_id.rs)
- [sw/host/tests/rescue/BUILD](sw/host/tests/rescue/BUILD)
- [sw/host/tests/rescue/dfu_rescue_error_handling.rs](sw/host/tests/rescue/dfu_rescue_error_handling.rs)
- [sw/host/tests/rescue/rescue_test.rs](sw/host/tests/rescue/rescue_test.rs)
- [sw/host/tests/rescue/xmodem_rescue_error_handling.rs](sw/host/tests/rescue/xmodem_rescue_error_handling.rs)

</details>



## Purpose and Scope

The rescue and firmware update subsystem provides an out-of-band recovery and management mechanism for OpenTitan devices. Operating primarily within the immutable or secondary bootloader contexts (such as `ROM_EXT`), the rescue stack allows host systems to recover bricked devices, update firmware images (`ROM_EXT` and owner payloads across slot partitions), query vital device metadata (such as Device IDs, Boot Logs, and Ownership configurations), and interact with boot services when standard boot flows fail or administrative intervention is required. 

This page details the implementation of the rescue subsystem in `sw/device/silicon_creator/lib/rescue`, the supported transport protocols (Xmodem over UART, USB DFU, and SPI DFU), state machine handling, and the host-side tooling built into `opentitanlib` and `opentitantool`.

---

## 1. Core Rescue Library and State Machine Architecture

The core rescue infrastructure is implemented in `sw/device/silicon_creator/lib/rescue/rescue.c` [sw/device/silicon_creator/lib/rescue/rescue.c:1-487]() and managed through definitions in `sw/device/silicon_creator/lib/rescue/rescue.h` [sw/device/silicon_creator/lib/rescue/rescue.h:1-206](). It abstracts the underlying transport layer while maintaining a unified state machine for command dispatch, flash programming, and status reporting.

### Rescue States and Modes

The rescue engine operates on a state structure (`rescue_state_t`) that tracks active transport parameters, flash offsets, buffer allocations, and timeout deadlines [sw/device/silicon_creator/lib/rescue/rescue.h:75-108]().

```c
typedef struct RescueState {
  rescue_mode_t mode;
  rescue_mode_t default_mode;
  uint32_t next_mode;
  uint64_t inactivity_deadline;
  uint32_t frame;
  uint32_t offset;
  uint16_t staged_len;
  uint32_t nvm_offset;
  uint32_t nvm_begin;
  uint32_t nvm_start;
  uint32_t nvm_limit;
  boot_data_t *bootdata;
  boot_log_t *boot_log;
  const owner_rescue_config_t *config;
  uint8_t data[2048];
} rescue_state_t;
```

Rescue modes are identified by 4-byte FourCC values defined in `rescue_mode_t`:

| FourCC Enum | Value (Hex) | Description |
| :--- | :--- | :--- |
| `kRescueModeBaud` | `0x42415544` | UART baud rate reconfiguration (`BAUD`) |
| `kRescueModeBootLog` | `0x424c4f47` | Retrieve boot log record (`BLOG`) |
| `kRescueModeBootSvcRsp` | `0x42525350` | Boot services response channel (`BRSP`) |
| `kRescueModeBootSvcReq` | `0x42524551` | Boot services request channel (`BREQ`) |
| `kRescueModeKlobber` | `0x4b4c4252` | Erase/overwrite owner pages under debug (`KLBR`) |
| `kRescueModeOwnerBlock` | `0x4f574e52` | Owner block update/management (`OWNR`) |
| `kRescueModeOwnerPage0` | `0x4f504730` | Read owner page 0 (`OPG0`) |
| `kRescueModeOwnerPage1` | `0x4f504731` | Read owner page 1 (`OPG1`) |
| `kRescueModeOpenTitanID` | `0x4f544944` | Retrieve device identification number (`OTID`) |
| `kRescueModeFirmware` | `0x52455351` | Firmware upload to Slot A (`RESQ`) |
| `kRescueModeFirmwareSlotB` | `0x52455342` | Firmware upload to Slot B (`RESB`) |
| `kRescueModeReboot` | `0x5245424f` | Trigger device reboot (`REBO`) |
| `kRescueModeWait` | `0x57414954` | Inactivity wait state (`WAIT`) |
| `kRescueModeNoOp` | `0x4e4f4f50` | No-operation state (`NOOP`) |

### Flash Programming and ROM_EXT Updates

When firmware blocks are received via `nvm_firmware_block()`, the rescue state machine inspects whether the incoming data stream contains a valid `ROM_EXT` manifest (`is_rom_ext()`) and whether updating the `ROM_EXT` partition is permitted (`is_rom_ext_update_allowed()`) [sw/device/silicon_creator/lib/rescue/rescue.c:51-140](). 

If an authorized `ROM_EXT` update targets the inactive slot, the flash write pointer resets to offset `0` of that bank, allowing both the `ROM_EXT` and owner firmware to be programmed in a single atomic transmission. Otherwise, the `ROM_EXT` header is silently consumed or rejected depending on the partition boundaries.

Sources:
- `sw/device/silicon_creator/lib/rescue/rescue.h` [sw/device/silicon_creator/lib/rescue/rescue.h:1-206]()
- `sw/device/silicon_creator/lib/rescue/rescue.c` [sw/device/silicon_creator/lib/rescue/rescue.c:1-487]()

---

## 2. Protocol Implementations

The rescue subsystem supports three primary transport protocols, instantiated as separate link libraries:

```
                  +-----------------------------------+
                  |  rescue_protocol() (Entry Point)  |
                  +-----------------+-----------------+
                                    |
         +--------------------------+--------------------------+
         |                          |                          |
         v                          v                          v
+------------------+      +------------------+      +------------------+
|  Xmodem / UART   |      |     USB DFU      |      |     SPI DFU      |
| rescue_xmodem.c  |      |   rescue_usb.c   |      |   rescue_spi.c   |
+------------------+      +------------------+      +------------------+
```

### Xmodem over UART (`rescue_xmodem.c`)

The UART implementation uses the Xmodem-CRC protocol (`sw/device/silicon_creator/lib/rescue/rescue_xmodem.c` [sw/device/silicon_creator/lib/rescue/rescue_xmodem.c:1-167](), `sw/device/silicon_creator/lib/rescue/xmodem.c`). 
- **Baud Rate Negotiation**: Supports dynamic baud rate switching (`change_speed()`) from standard 115200 bps up to high-speed rates (`kRescueBaud230K`, `kRescueBaud460K`, `kRescueBaud921K`, `kRescueBaud1M33`, `kRescueBaud1M50`) [sw/device/silicon_creator/lib/rescue/rescue_xmodem.c:21-55]().
- **Protocol Loop**: `protocol_inner()` processes incoming Xmodem frames (`xmodem_recv_frame`), handles block ACK/NAK sequences, and maps carriage-return command sequences to mode changes (`state->next_mode`) [sw/device/silicon_creator/lib/rescue/rescue_xmodem.c:84-147]().

### USB DFU (`rescue_usb.c` and `dfu.c`)

When compiled with USB DFU support (`sw/device/silicon_creator/lib/rescue/rescue_usb.c` [sw/device/silicon_creator/lib/rescue/rescue_usb.c:1-188]()), the device presents itself as a USB DFU-compatible peripheral using the Google vendor ID (`kUsbVendorGoogle`) and product ID (`kUsbProductRomExt`).
- **Alternate Settings**: The USB configuration descriptor defines multiple alternate settings mapping to specific rescue modes via `mode_by_altsetting` in `sw/device/silicon_creator/lib/rescue/dfu.c` [sw/device/silicon_creator/lib/rescue/dfu.c:33-41]():
  - Alternate 0: `kRescueModeFirmware` (`RESQ`) — DFU DnLoad
  - Alternate 1: `kRescueModeFirmwareSlotB` (`RESB`) — DFU DnLoad
  - Alternate 2: `kRescueModeOpenTitanID` (`OTID`) — DFU UpLoad
  - Alternate 3: `kRescueModeBootLog` (`BLOG`) — DFU UpLoad
  - Alternate 4: `kRescueModeBootSvcRsp` / `BootSvcReq` (`BRSP`/`BREQ`) — UpLoad/DnLoad
  - Alternate 5: `kRescueModeOwnerPage0` / `OwnerBlock` (`OPG0`/`OWNR`) — UpLoad/DnLoad
- **DFU State Machine**: Handled by `dfu_control()` in `dfu.c`, which processes standard DFU requests (`kDfuReqDnLoad`, `kDfuReqUpLoad`, `kDfuReqGetStatus`, `kDfuReqClrStatus`, `kDfuReqAbort`) and transitions through DFU states (`kDfuStateIdle`, `kDfuStateUpLoadIdle`, `kDfuStateError`) [sw/device/silicon_creator/lib/rescue/dfu.c:102-164]().

### SPI DFU (`rescue_spi.c` and `sfdp.c`)

The SPI DFU protocol mirrors the USB DFU state machine over a SPI slave interface (`sw/device/silicon_creator/lib/rescue/rescue_spi.c`), utilizing Serial Flash Discoverable Parameters (`sfdp.c`) to expose memory characteristics and DFU control endpoints to a host controller over SPI.

Sources:
- `sw/device/silicon_creator/lib/rescue/rescue_xmodem.c` [sw/device/silicon_creator/lib/rescue/rescue_xmodem.c:1-167]()
- `sw/device/silicon_creator/lib/rescue/rescue_usb.c` [sw/device/silicon_creator/lib/rescue/rescue_usb.c:1-188]()
- `sw/device/silicon_creator/lib/rescue/dfu.c` [sw/device/silicon_creator/lib/rescue/dfu.c:1-164]()

---

## 3. Architecture to Code Entity Mapping

The following diagram bridges the high-level conceptual rescue architecture to the specific C source files and functions implementing each protocol and data flow.

```mermaid
graph TD
    subgraph "Host Interface"
        HostTool["opentitantool / opentitanlib"]
    end

    subgraph "Device Firmware (silicon_creator/lib/rescue)"
        Entry["rescue_protocol() <br/> sw/device/silicon_creator/lib/rescue/rescue.c"]
        
        XmodemProto["Xmodem Protocol <br/> protocol_inner() <br/> sw/device/silicon_creator/lib/rescue/rescue_xmodem.c"]
        UsbDfuProto["USB DFU Protocol <br/> dfu_protocol_handler() <br/> sw/device/silicon_creator/lib/rescue/rescue_usb.c"]
        SpiDfuProto["SPI DFU Protocol <br/> sw/device/silicon_creator/lib/rescue/rescue_spi.c"]

        CoreState["State & Flash Engine <br/> rescue_state_init() <br/> nvm_firmware_block() <br/> sw/device/silicon_creator/lib/rescue/rescue.c"]
        DfuEngine["DFU State Machine <br/> dfu_control() <br/> sw/device/silicon_creator/lib/rescue/dfu.c"]
    end

    HostTool -->|UART Xmodem| XmodemProto
    HostTool -->|USB DFU / Control| UsbDfuProto
    HostTool -->|SPI DFU / SFDP| SpiDfuProto

    XmodemProto --> Entry
    UsbDfuProto --> Entry
    SpiDfuProto --> Entry

    Entry --> CoreState
    UsbDfuProto --> DfuEngine
    SpiDfuProto --> DfuEngine
    DfuEngine --> CoreState
```
Sources:
- `sw/device/silicon_creator/lib/rescue/rescue.c` [sw/device/silicon_creator/lib/rescue/rescue.c:1-487]()
- `sw/device/silicon_creator/lib/rescue/rescue_xmodem.c` [sw/device/silicon_creator/lib/rescue/rescue_xmodem.c:1-167]()
- `sw/device/silicon_creator/lib/rescue/rescue_usb.c` [sw/device/silicon_creator/lib/rescue/rescue_usb.c:1-188]()
- `sw/device/silicon_creator/lib/rescue/dfu.c` [sw/device/silicon_creator/lib/rescue/dfu.c:1-164]()

---

## 4. DFU State Machine and Request Flow

The DFU state machine processes control transfers from the host, validating alt-settings and buffer boundaries before executing flash writes or telemetry reads.

```mermaid
graph TD
    Start["USB Setup Packet Received <br/> dfu_control()"] --> CheckReq{"setup->request > kDfuReqAbort?"}
    
    CheckReq -- Yes --> SetError["dfu_state = kDfuStateError <br/> dfu_error = kDfuErrUnknown"]
    CheckReq -- No --> EvalAction["Lookup dfu_state_table[request][state]"]

    EvalAction --> ActType{"Action Type?"}
    
    ActType -->|kDfuActionNone| NextState["Transition to tr->next[0] <br/> ACK Transaction"]
    ActType -->|kDfuActionDataXfer| CheckLen{"setup->length <= 2048?"}
    
    CheckLen -- No --> SetErrAddr["dfu_state = kDfuStateError <br/> dfu_error = kDfuErrAddress"]
    CheckLen -- Yes --> DirCheck{"Transfer Direction?"}
    
    DirCheck -->|DnLoad| FlashWrite["nvm_firmware_block() <br/> Write to Flash NVM"]
    DirCheck -->|UpLoad| BufferRead["Read Staged Data from <br/> ctx->state.data"]

    FlashWrite --> Finish["Return kErrorOk"]
    BufferRead --> Finish
    NextState --> Finish
    SetError --> Finish
    SetErrAddr --> Finish
```
Sources:
- `sw/device/silicon_creator/lib/rescue/dfu.c` [sw/device/silicon_creator/lib/rescue/dfu.c:102-164]()

---

## 5. Host-Side Rescue Tooling (`opentitanlib` / `opentitantool`)

Host interaction with OpenTitan rescue modes is implemented in Rust within the `opentitanlib` crate and exposed via `opentitantool` and host test harnesses (`sw/host/tests/rescue/rescue_test.rs` [sw/host/tests/rescue/rescue_test.rs:1-216](), `sw/host/tests/rescue/dfu_rescue_error_handling.rs` [sw/host/tests/rescue/dfu_rescue_error_handling.rs:1-207]()).

### Key Rust Modules and Structs

- **`RescueParams` & `Rescue` Trait**: Encapsulates transport selection (UART, USB DFU, SPI DFU) and provides unified methods to enter rescue mode (`rescue.enter()`), query device IDs (`rescue.get_device_id()`), fetch boot logs (`rescue.get_boot_log()`), and read raw owner pages (`rescue.get_raw()`) [sw/host/tests/rescue/rescue_test.rs:81-204]().
- **`UsbDfu` & `SpiDfu`**: Concrete implementations of the `Rescue` trait for USB DFU and SPI DFU transports, handling control-endpoint command framing (`write_control`, `read_control`) [sw/host/tests/rescue/dfu_rescue_error_handling.rs:69-124]().
- **Integration in Bazel Tests**: Bazel rules (`opentitan_test`) leverage these host tools to automate firmware recovery, slot updates, and protocol error handling during continuous integration (`sw/device/silicon_creator/rom_ext/e2e/rescue/BUILD` [sw/device/silicon_creator/rom_ext/e2e/rescue/BUILD:109-140]()).

Sources:
- `sw/host/tests/rescue/rescue_test.rs` [sw/host/tests/rescue/rescue_test.rs:1-216]()
- `sw/host/tests/rescue/dfu_rescue_error_handling.rs` [sw/host/tests/rescue/dfu_rescue_error_handling.rs:1-207]()
- `sw/device/silicon_creator/rom_ext/e2e/rescue/BUILD` [sw/device/silicon_creator/rom_ext/e2e/rescue/BUILD:1-185]()

---

