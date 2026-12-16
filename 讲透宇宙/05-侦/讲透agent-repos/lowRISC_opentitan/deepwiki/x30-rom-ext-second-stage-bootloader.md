<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page ROM_EXT Second-Stage Bootloader · fetched 2026-11-19 -->

# ROM_EXT Second-Stage Bootloader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/silicon_creator/lib/error.h](sw/device/silicon_creator/lib/error.h)
- [sw/device/silicon_creator/lib/ownership/BUILD](sw/device/silicon_creator/lib/ownership/BUILD)
- [sw/device/silicon_creator/lib/ownership/datatypes.h](sw/device/silicon_creator/lib/ownership/datatypes.h)
- [sw/device/silicon_creator/lib/ownership/mock_ownership_key.cc](sw/device/silicon_creator/lib/ownership/mock_ownership_key.cc)
- [sw/device/silicon_creator/lib/ownership/mock_ownership_key.h](sw/device/silicon_creator/lib/ownership/mock_ownership_key.h)
- [sw/device/silicon_creator/lib/ownership/owner_block.c](sw/device/silicon_creator/lib/ownership/owner_block.c)
- [sw/device/silicon_creator/lib/ownership/owner_block.h](sw/device/silicon_creator/lib/ownership/owner_block.h)
- [sw/device/silicon_creator/lib/ownership/owner_block_unittest.cc](sw/device/silicon_creator/lib/ownership/owner_block_unittest.cc)
- [sw/device/silicon_creator/lib/ownership/ownership.c](sw/device/silicon_creator/lib/ownership/ownership.c)
- [sw/device/silicon_creator/lib/ownership/ownership.h](sw/device/silicon_creator/lib/ownership/ownership.h)
- [sw/device/silicon_creator/lib/ownership/ownership_activate.c](sw/device/silicon_creator/lib/ownership/ownership_activate.c)
- [sw/device/silicon_creator/lib/ownership/ownership_activate_unittest.cc](sw/device/silicon_creator/lib/ownership/ownership_activate_unittest.cc)
- [sw/device/silicon_creator/lib/ownership/ownership_key.c](sw/device/silicon_creator/lib/ownership/ownership_key.c)
- [sw/device/silicon_creator/lib/ownership/ownership_key.h](sw/device/silicon_creator/lib/ownership/ownership_key.h)
- [sw/device/silicon_creator/lib/ownership/ownership_unittest.cc](sw/device/silicon_creator/lib/ownership/ownership_unittest.cc)
- [sw/device/silicon_creator/lib/ownership/ownership_unlock.c](sw/device/silicon_creator/lib/ownership/ownership_unlock.c)
- [sw/device/silicon_creator/lib/ownership/ownership_unlock_unittest.cc](sw/device/silicon_creator/lib/ownership/ownership_unlock_unittest.cc)
- [sw/device/silicon_creator/lib/ownership/test_owner.c](sw/device/silicon_creator/lib/ownership/test_owner.c)
- [sw/device/silicon_creator/lib/ownership/testdata/basic_owner.json5](sw/device/silicon_creator/lib/ownership/testdata/basic_owner.json5)
- [sw/device/silicon_creator/lib/ownership/testdata/basic_owner_testdata.h](sw/device/silicon_creator/lib/ownership/testdata/basic_owner_testdata.h)
- [sw/device/silicon_creator/rom_ext/BUILD](sw/device/silicon_creator/rom_ext/BUILD)
- [sw/device/silicon_creator/rom_ext/defs.bzl](sw/device/silicon_creator/rom_ext/defs.bzl)
- [sw/device/silicon_creator/rom_ext/e2e/ownership/BUILD](sw/device/silicon_creator/rom_ext/e2e/ownership/BUILD)
- [sw/device/silicon_creator/rom_ext/e2e/ownership/defs.bzl](sw/device/silicon_creator/rom_ext/e2e/ownership/defs.bzl)
- [sw/device/silicon_creator/rom_ext/e2e/verified_boot/BUILD](sw/device/silicon_creator/rom_ext/e2e/verified_boot/BUILD)
- [sw/device/silicon_creator/rom_ext/rom_ext.c](sw/device/silicon_creator/rom_ext/rom_ext.c)
- [sw/device/silicon_creator/rom_ext/rom_ext_boot_services_unittest.cc](sw/device/silicon_creator/rom_ext/rom_ext_boot_services_unittest.cc)
- [sw/device/silicon_creator/rom_ext/sival/BUILD](sw/device/silicon_creator/rom_ext/sival/BUILD)
- [sw/device/silicon_creator/rom_ext/sival/sival_owner.c](sw/device/silicon_creator/rom_ext/sival/sival_owner.c)
- [sw/host/opentitanlib/src/chip/boot_svc.rs](sw/host/opentitanlib/src/chip/boot_svc.rs)
- [sw/host/opentitanlib/src/chip/helper.rs](sw/host/opentitanlib/src/chip/helper.rs)
- [sw/host/opentitanlib/src/crypto/ecdsa.rs](sw/host/opentitanlib/src/crypto/ecdsa.rs)
- [sw/host/opentitanlib/src/crypto/rsa.rs](sw/host/opentitanlib/src/crypto/rsa.rs)
- [sw/host/opentitanlib/src/crypto/spx.rs](sw/host/opentitanlib/src/crypto/spx.rs)
- [sw/host/opentitanlib/src/ownership/application_key.rs](sw/host/opentitanlib/src/ownership/application_key.rs)
- [sw/host/opentitanlib/src/ownership/flash.rs](sw/host/opentitanlib/src/ownership/flash.rs)
- [sw/host/opentitanlib/src/ownership/flash_info.rs](sw/host/opentitanlib/src/ownership/flash_info.rs)
- [sw/host/opentitanlib/src/ownership/misc.rs](sw/host/opentitanlib/src/ownership/misc.rs)
- [sw/host/opentitanlib/src/ownership/mod.rs](sw/host/opentitanlib/src/ownership/mod.rs)
- [sw/host/opentitanlib/src/ownership/owner.rs](sw/host/opentitanlib/src/ownership/owner.rs)
- [sw/host/opentitanlib/src/ownership/rescue.rs](sw/host/opentitanlib/src/ownership/rescue.rs)
- [sw/host/opentitanlib/src/ownership/signature.rs](sw/host/opentitanlib/src/ownership/signature.rs)
- [sw/host/opentitanlib/src/rescue/mod.rs](sw/host/opentitanlib/src/rescue/mod.rs)
- [sw/host/opentitanlib/src/rescue/serial.rs](sw/host/opentitanlib/src/rescue/serial.rs)
- [sw/host/opentitanlib/util/BUILD](sw/host/opentitanlib/util/BUILD)
- [sw/host/opentitanlib/util/src/lib.rs](sw/host/opentitanlib/util/src/lib.rs)
- [sw/host/opentitantool/src/command/ownership.rs](sw/host/opentitantool/src/command/ownership.rs)
- [sw/host/opentitantool/src/command/rescue.rs](sw/host/opentitantool/src/command/rescue.rs)
- [sw/host/tests/ownership/BUILD](sw/host/tests/ownership/BUILD)
- [sw/host/tests/ownership/bl0_secver_persistence_test.rs](sw/host/tests/ownership/bl0_secver_persistence_test.rs)
- [sw/host/tests/ownership/flash_permission_test.rs](sw/host/tests/ownership/flash_permission_test.rs)
- [sw/host/tests/ownership/newversion_test.rs](sw/host/tests/ownership/newversion_test.rs)
- [sw/host/tests/ownership/rescue_limit_test.rs](sw/host/tests/ownership/rescue_limit_test.rs)
- [sw/host/tests/ownership/rescue_permission_test.rs](sw/host/tests/ownership/rescue_permission_test.rs)
- [sw/host/tests/ownership/transfer_lib.rs](sw/host/tests/ownership/transfer_lib.rs)
- [sw/host/tests/ownership/transfer_test.rs](sw/host/tests/ownership/transfer_test.rs)

</details>



## Purpose and Scope

This page describes the ROM_EXT (ROM Extension), the mutable second-stage bootloader stored in flash that runs after the immutable first-stage ROM. ROM_EXT is responsible for: verifying and launching owner firmware (BL0), managing chip ownership transfer, handling boot service requests, and triggering rescue mode when normal boot fails.

For details on the first-stage ROM that loads and verifies ROM_EXT itself, see [First-Stage ROM](#4.1.1). For details on the signature schemes and manifest format used to verify both ROM_EXT and owner firmware, see [Verified Boot and Signature Schemes](#4.1.3). For the DICE certificate chain managed during boot, see [DICE Certificate Management](#4.3.2).

---

## Entry Point

`rom_ext_main` in `sw/device/silicon_creator/rom_ext/rom_ext.c` is the C entry point, called from the assembly startup in `rom_ext_start.S`. It:

1. Calls `rom_ext_check_rom_expectations()` to validate ePMP state and `sec_mmio` register values inherited from ROM.
2. Calls `rom_ext_start()` with a stack-allocated `boot_data_t` and a pointer to the `boot_log_t` in retention SRAM.
3. If the result is `kErrorWriteBootdataThenReboot`, flushes `boot_data` to flash and reboots.
4. Falls through to `shutdown_finalize(error)` on any unrecoverable error.

Sources: [sw/device/silicon_creator/rom_ext/rom_ext.c:1]()

---

## Boot Orchestration

The top-level orchestration is inside `rom_ext_start`. The following diagram shows the complete call graph from entry to owner code execution, mapping natural language subsystems to code entities.

**Figure: ROM_EXT Boot Orchestration Flow**

```mermaid
flowchart TD
    A["rom_ext_main()"] --> B["rom_ext_check_rom_expectations()"]
    B --> C["rom_ext_start()"]
    C --> D["rom_ext_init()"]
    D --> E["lifecycle_state_get()"]
    D --> F["boot_data_read()"]
    C --> G["rom_ext_advance_secver()"]
    C --> H["dice_chain_init() + dice_chain_rom_ext_check()"]
    C --> I["boot_log_check_or_init()"]
    C --> J["rom_ext_flash_protect_self()"]
    C --> K["ownership_init()"]
    K --> K1["flash_ctrl_info_read() x2"]
    K --> K2["owner_block_parse()"]
    C --> L["rom_ext_sram_exec()"]
    C --> M["boot_svc_handler()"]
    C --> N{"rescue_detect_entry()"}
    N -->|"kHardenedBoolFalse"| O["rom_ext_try_next_stage()"]
    N -->|"kHardenedBoolTrue"| R["rom_ext_rescue_lockdown()"]
    O --> P["rom_ext_verify()"]
    P -->|"kErrorOk"| Q["rom_ext_boot()"]
    Q --> Q1["dice_chain_attestation_owner()"]
    Q --> Q2["ownership_flash_lockdown()"]
    Q --> Q3["owner_stage_entry_point()"]
    O -->|"all slots failed"| R
    R --> S["rescue_protocol()"]
```

Sources: [sw/device/silicon_creator/rom_ext/rom_ext.c:1]()

---

## Initialization (`rom_ext_init`)

`rom_ext_init` performs setup before business logic runs:

| Step | Code | Notes |
|---|---|---|
| Re-init sec_mmio stage | `sec_mmio_next_stage_init()` | Separates ROM_EXT's mmio tracking from ROM's |
| Read lifecycle state | `lifecycle_state_get()` → `lc_state` | Used throughout for key selection |
| Read OTP flash ECC config | `otp_read32(...)` → `flash_ecc_exc_handler_en` | Controls ECC exception handling |
| Init pinmux | `pinmux_init()` | Configures pad mux for UART |
| Init UART | `uart_init(kUartNCOValue)` | Enables `dbg_printf` output |
| Reclaim ePMP entries 0–7 | `epmp_clear(i)` for i in 7..0 | Releases entries used by ROM and immutable section |
| Check retention SRAM | `retention_sram_check_version()` | Validates SRAM layout version |
| Read boot data | `boot_data_read(lc_state, boot_data)` | Reads ownership state, nonce, security versions |

Sources: [sw/device/silicon_creator/rom_ext/rom_ext.c:1]()

---

## Owner Configuration System

The ownership system manages which entity owns the chip and what firmware it is allowed to run. It is composed of several cooperating modules under `sw/device/silicon_creator/lib/ownership/`.

### Owner Block Data Types

The central data structure is `owner_block_t`, a fixed 2048-byte structure stored in two redundant flash INFO pages, defined in [sw/device/silicon_creator/lib/ownership/datatypes.h:174-195]().

**Figure: `owner_block_t` Layout**

```mermaid
block-beta
  columns 1
  block:header["tlv_header_t header (tag=OWNR, length=2048)"]
  end
  block:meta["config_version, sram_exec_mode, ownership_key_alg, update_mode, min_security_version_bl0, lock_constraint, device_id[8], reserved[16]"]
  end
  block:keys["owner_key (owner_keydata_t, 96B), activate_key (owner_keydata_t, 96B), unlock_key (owner_keydata_t, 96B)"]
  end
  block:data["data[1536] - TLV items: APPK, FLSH, INFO, RESQ, ISFB"]
  end
  block:sig["signature (owner_signature_t, 64B)"]
  end
  block:seal["seal[8] (32B)"]
  end
```

The `data` region holds variable-length TLV-encoded sub-structures, parsed by `owner_block_parse` [sw/device/silicon_creator/lib/ownership/owner_block.c:1]() :

| TLV Tag Constant | Tag Bytes | Purpose |
|---|---|---|
| `kTlvTagApplicationKey` | `APPK` | Owner application signing key (ECDSA, Hybrid SPX+) |
| `kTlvTagNvmConfig` | `FLSH` | Flash region permissions for owner firmware |
| `kTlvTagInfoConfig` | `INFO` | Flash INFO page access configuration |
| `kTlvTagRescueConfig` | `RESQ` | Rescue mode protocol and trigger configuration |
| `kTlvTagIntegrationSpecificFirmwareBinding` | `ISFB` | Integrator-specific firmware binding (product expressions) |
| `kTlvTagNotPresent` | `ZZZZ` | Sentinel: end of TLV items |

Sources: [sw/device/silicon_creator/lib/ownership/datatypes.h:132-150](), [sw/device/silicon_creator/lib/ownership/owner_block.c:1]()

---

### Ownership State Machine

The chip's ownership state is persisted in `boot_data_t::ownership_state`. The states are defined in `ownership_state_t` [sw/device/silicon_creator/lib/ownership/datatypes.h:51-62]().

**Figure: Ownership State Transitions**

```mermaid
stateDiagram-v2
    [*] --> LockedOwner: "factory / activate"
    LockedOwner --> UnlockedSelf: "boot_svc UnlockReq (update_mode=SELF)"
    LockedOwner --> UnlockedAny: "boot_svc UnlockReq (update_mode=OPEN)"
    LockedOwner --> UnlockedEndorsed: "boot_svc UnlockReq (endorsed next_owner)"
    UnlockedSelf --> LockedOwner: "boot_svc ActivateReq (same owner key)"
    UnlockedAny --> LockedOwner: "boot_svc ActivateReq (any valid page1)"
    UnlockedEndorsed --> LockedOwner: "boot_svc ActivateReq (endorsed key)"
    LockedOwner --> Recovery: "both owner pages invalid"
    UnlockedSelf --> Recovery: "page0 not sealed"
    Recovery --> LockedOwner: "sku_creator_owner_init writes page0"
    note right of LockedOwner: "kOwnershipStateLockedOwner (OWND)"
    note right of UnlockedSelf: "kOwnershipStateUnlockedSelf (USLF)"
    note right of UnlockedAny: "kOwnershipStateUnlockedAny (UANY)"
    note right of UnlockedEndorsed: "kOwnershipStateUnlockedEndorsed (UEND)"
    note right of Recovery: "kOwnershipStateRecovery (0)"
```

Sources: [sw/device/silicon_creator/lib/ownership/datatypes.h:51-62](), [sw/device/silicon_creator/lib/ownership/ownership.c:1]()

---

### `ownership_init`

`ownership_init` [sw/device/silicon_creator/lib/ownership/ownership.c:1]() is called once per boot from `rom_ext_start`. It:

1. Opens owner INFO pages with full read/write/erase permissions and ECC+scrambling enabled.
2. Reads both pages into the global `owner_page[2]` array [sw/device/silicon_creator/lib/ownership/owner_block.c:21]().
3. Validates each page with `owner_page_validity_check`, which calls `ownership_seal_check` or `ownership_key_validate` [sw/device/silicon_creator/lib/ownership/ownership.c:24-62]().
4. Dispatches to `locked_owner_init`, `unlocked_init`, or recovery based on `ownership_state`.
5. Calls `owner_block_parse` to populate `owner_config_t` and application keyring.

Sources: [sw/device/silicon_creator/lib/ownership/ownership.c:1](), [sw/device/silicon_creator/lib/ownership/owner_block.c:21]()

---

### Ownership Activate & Unlock

`ownership_activate` [sw/device/silicon_creator/lib/ownership/ownership_activate.c:1]() is invoked during `LockedOwner` update flows or via `kBootSvcOwnershipActivateReqType`. It seals page 1, updates `min_security_version_bl0`, and commits it to flash.

`ownership_unlock.c` processes `kBootSvcOwnershipUnlockReqType`, verifying the unlock signature against `unlock_key` and checking the `update_mode` constraints.

Sources: [sw/device/silicon_creator/lib/ownership/ownership_activate.c:1](), [sw/device/silicon_creator/lib/ownership/ownership_unlock.c:1]()

---

## Firmware Verification

`rom_ext_try_next_stage` iterates over a priority-ordered list of owner firmware manifests (slot A or B). For each candidate manifest, it calls `rom_ext_verify` [sw/device/silicon_creator/rom_ext/rom_ext_verify.c:1](), which checks:
1. Manifest identifier and bounds.
2. ECDSA signature against keys in the keyring.
3. Optional SPHINCS+ signature.
4. Usage constraints (device ID, lifecycle state).
5. ISFB rules.

On success, `flash_exec` is set to `kSigverifySignExec` (`0xa26a38f7`) as a hardened guard before jumping to the owner entry point.

Sources: [sw/device/silicon_creator/rom_ext/rom_ext.c:1](), [sw/device/silicon_creator/rom_ext/rom_ext_verify.c:1]()

---

## Boot Handoff (`rom_ext_boot`)

`rom_ext_boot` prepares the CPU environment and jumps to owner firmware:

1. **Attestation**: Calls `dice_chain_attestation_owner()` to generate the CDI_1 DICE certificate.
2. **Flash cert lockdown**: Restricts write/erase access to DICE certificate pages.
3. **Creator lockdown**: Blocks further access to silicon creator resources.
4. **ePMP setup**: Configures execution regions.
5. **Address translation**: Maps physical addresses to virtual windows if enabled.
6. **Jump**: Jumps to `owner_stage_entry_point`.

**Figure: `rom_ext_boot` Pre-Jump Security Sequence**

```mermaid
sequenceDiagram
    participant RomExt as "rom_ext_boot()"
    participant DICE as "dice_chain_attestation_owner()"
    participant Flash as "flash_ctrl_*_lockdown()"
    participant EPMP as "epmp_set_tor() / epmp_set_napot()"
    participant Ibex as "ibex_addr_remap_*"
    participant Owner as "owner_stage_entry_point()"

    RomExt->>DICE: "generate CDI_1 cert"
    DICE-->>RomExt: "kErrorOk"
    RomExt->>Flash: "cert page restrict + creator lockdown"
    RomExt->>EPMP: "configure text execute region (entries 2/3)"
    RomExt->>Ibex: "set/lock address translation windows"
    RomExt->>Flash: "ownership_flash_lockdown + ownership_pages_lockdown"
    RomExt->>Owner: "jump to entry_point"
```

Sources: [sw/device/silicon_creator/rom_ext/rom_ext.c:1]()

---

## Rescue Mode and Boot Services

Rescue mode provides a fallback path when owner firmware cannot be booted, supporting XModem (`0x58`), USB-DFU (`0x55`), and SPI-DFU (`0x53`) protocols [sw/device/silicon_creator/rom_ext/defs.bzl:36-161]().

Boot services handle requests such as slot overriding (`kBootSvcNextBl0SlotReqType`), security version updates (`kBootSvcMinBl0SecVerReqType`), and ownership transfers via retention SRAM messages [sw/device/silicon_creator/lib/error.h:47]().

Sources: [sw/device/silicon_creator/rom_ext/defs.bzl:36-161](), [sw/device/silicon_creator/lib/error.h:47]()

---

## SiVal Owner Configuration

For Silicon Validation (SiVal) production flows, `sival_owner.c` overrides `sku_creator_owner_init` to program production owner keys [sw/device/silicon_creator/rom_ext/sival/sival_owner.c:1-156](). For test and FPGA environments, `test_owner.c` provides fake key configurations [sw/device/silicon_creator/lib/ownership/test_owner.c:1-166]().

Sources: [sw/device/silicon_creator/rom_ext/sival/sival_owner.c:1-156](), [sw/device/silicon_creator/lib/ownership/test_owner.c:1-166]()

---

