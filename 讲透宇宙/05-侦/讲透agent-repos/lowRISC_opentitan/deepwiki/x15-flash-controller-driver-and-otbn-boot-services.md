<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Flash Controller Driver and OTBN Boot Services · fetched 2026-11-19 -->

# Flash Controller Driver and OTBN Boot Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/examples/sram_program/sram_program.ld](sw/device/examples/sram_program/sram_program.ld)
- [sw/device/lib/crypto/drivers/keymgr_dpe.c](sw/device/lib/crypto/drivers/keymgr_dpe.c)
- [sw/device/lib/crypto/drivers/keymgr_dpe.h](sw/device/lib/crypto/drivers/keymgr_dpe.h)
- [sw/device/lib/crypto/drivers/keymgr_dpe_test.c](sw/device/lib/crypto/drivers/keymgr_dpe_test.c)
- [sw/device/lib/dif/dif_keymgr_dpe.c](sw/device/lib/dif/dif_keymgr_dpe.c)
- [sw/device/lib/dif/dif_keymgr_dpe.h](sw/device/lib/dif/dif_keymgr_dpe.h)
- [sw/device/lib/dif/dif_keymgr_dpe_unittest.cc](sw/device/lib/dif/dif_keymgr_dpe_unittest.cc)
- [sw/device/lib/testing/test_framework/ottf_common.ld](sw/device/lib/testing/test_framework/ottf_common.ld)
- [sw/device/lib/testing/test_rom/test_rom_start.S](sw/device/lib/testing/test_rom/test_rom_start.S)
- [sw/device/silicon_creator/lib/BUILD](sw/device/silicon_creator/lib/BUILD)
- [sw/device/silicon_creator/lib/drivers/BUILD](sw/device/silicon_creator/lib/drivers/BUILD)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe.c](sw/device/silicon_creator/lib/drivers/keymgr_dpe.c)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe.h](sw/device/silicon_creator/lib/drivers/keymgr_dpe.h)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe_functest.c](sw/device/silicon_creator/lib/drivers/keymgr_dpe_functest.c)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe_unittest.cc](sw/device/silicon_creator/lib/drivers/keymgr_dpe_unittest.cc)
- [sw/device/silicon_creator/lib/drivers/pwrmgr.c](sw/device/silicon_creator/lib/drivers/pwrmgr.c)
- [sw/device/silicon_creator/lib/drivers/pwrmgr.h](sw/device/silicon_creator/lib/drivers/pwrmgr.h)
- [sw/device/silicon_creator/lib/drivers/rram_ctrl.c](sw/device/silicon_creator/lib/drivers/rram_ctrl.c)
- [sw/device/silicon_creator/lib/drivers/rram_ctrl.h](sw/device/silicon_creator/lib/drivers/rram_ctrl.h)
- [sw/device/silicon_creator/lib/drivers/rram_ctrl_info_pages.c](sw/device/silicon_creator/lib/drivers/rram_ctrl_info_pages.c)
- [sw/device/silicon_creator/lib/flash_exc_handler.S](sw/device/silicon_creator/lib/flash_exc_handler.S)
- [sw/device/silicon_creator/lib/irq_asm.S](sw/device/silicon_creator/lib/irq_asm.S)
- [sw/device/silicon_creator/lib/rram_exc_handler.S](sw/device/silicon_creator/lib/rram_exc_handler.S)
- [sw/device/silicon_creator/lib/sigverify/BUILD](sw/device/silicon_creator/lib/sigverify/BUILD)
- [sw/device/silicon_creator/manuf/lib/sram_program.ld](sw/device/silicon_creator/manuf/lib/sram_program.ld)
- [sw/device/silicon_creator/manuf/lib/sram_start.S](sw/device/silicon_creator/manuf/lib/sram_start.S)
- [sw/device/silicon_creator/manuf/lib/sram_start_no_ast_init.S](sw/device/silicon_creator/manuf/lib/sram_start_no_ast_init.S)
- [sw/device/silicon_creator/rom/BUILD](sw/device/silicon_creator/rom/BUILD)
- [sw/device/silicon_creator/rom/rom.c](sw/device/silicon_creator/rom/rom.c)
- [sw/device/silicon_creator/rom/rom.ld](sw/device/silicon_creator/rom/rom.ld)
- [sw/device/silicon_creator/rom/rom_epmp_init.S](sw/device/silicon_creator/rom/rom_epmp_init.S)
- [sw/device/silicon_creator/rom/rom_start.S](sw/device/silicon_creator/rom/rom_start.S)
- [sw/device/silicon_creator/rom/rom_state.c](sw/device/silicon_creator/rom/rom_state.c)
- [sw/device/silicon_creator/rom/rom_state.h](sw/device/silicon_creator/rom/rom_state.h)
- [sw/device/silicon_creator/rom_ext/e2e/handoff/fault_common.ld](sw/device/silicon_creator/rom_ext/e2e/handoff/fault_common.ld)
- [sw/device/silicon_creator/rom_ext/imm_section/BUILD](sw/device/silicon_creator/rom_ext/imm_section/BUILD)
- [sw/device/silicon_creator/rom_ext/imm_section/defs.bzl](sw/device/silicon_creator/rom_ext/imm_section/defs.bzl)
- [sw/device/silicon_creator/rom_ext/imm_section/e2e/exec_env/BUILD](sw/device/silicon_creator/rom_ext/imm_section/e2e/exec_env/BUILD)
- [sw/device/silicon_creator/rom_ext/imm_section/e2e/exec_env/env_independent_test.py](sw/device/silicon_creator/rom_ext/imm_section/e2e/exec_env/env_independent_test.py)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section.c](sw/device/silicon_creator/rom_ext/imm_section/imm_section.c)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section.h](sw/device/silicon_creator/rom_ext/imm_section/imm_section.h)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section_common.ld](sw/device/silicon_creator/rom_ext/imm_section/imm_section_common.ld)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section_epmp.h](sw/device/silicon_creator/rom_ext/imm_section/imm_section_epmp.h)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section_start.S](sw/device/silicon_creator/rom_ext/imm_section/imm_section_start.S)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section_version.h](sw/device/silicon_creator/rom_ext/imm_section/imm_section_version.h)
- [sw/device/silicon_creator/rom_ext/imm_section/imm_section_version_def.c](sw/device/silicon_creator/rom_ext/imm_section/imm_section_version_def.c)
- [sw/device/silicon_creator/rom_ext/imm_section/utils.bzl](sw/device/silicon_creator/rom_ext/imm_section/utils.bzl)
- [sw/device/silicon_creator/rom_ext/rom_ext_common.ld](sw/device/silicon_creator/rom_ext/rom_ext_common.ld)
- [sw/device/silicon_creator/rom_ext/rom_ext_start.S](sw/device/silicon_creator/rom_ext/rom_ext_start.S)
- [sw/device/silicon_owner/bare_metal/bare_metal_common.ld](sw/device/silicon_owner/bare_metal/bare_metal_common.ld)
- [sw/device/tests/crypto/otcrypto_export_size.c](sw/device/tests/crypto/otcrypto_export_size.c)
- [sw/device/tests/rom_exit_immediately.S](sw/device/tests/rom_exit_immediately.S)
- [util/py/packages/impl/object_size/memory.py](util/py/packages/impl/object_size/memory.py)
- [util/py/scripts/mapfile_to_json.py](util/py/scripts/mapfile_to_json.py)

</details>



## Purpose and Scope

This page documents two silicon creator libraries used during the OpenTitan boot process:

1. **Flash Controller Driver** — a low-level C driver at `sw/device/silicon_creator/lib/drivers/flash_ctrl.h` that provides the ROM and ROM_EXT with typed access to flash data and info partitions, including region protection, scrambling/ECC configuration, permission management, and creator lockdown.

2. **OTBN Boot Services** — a C library at `sw/device/silicon_creator/lib/otbn_boot_services.h` that wraps an OTBN-resident assembly program to perform ECDSA-P256 key generation, private key storage in OTBN scratchpad, message signing, and signature verification during boot attestation.

These components are consumed by the ROM, ROM_EXT, and DICE certificate generation code. For higher-level certificate chain construction that uses these primitives, see [DICE Certificate Management](#4.3.2). For context on where they fit in the overall boot flow, see [Secure Boot Chain](#4.1).

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.h:1-648](), [sw/device/silicon_creator/lib/otbn_boot_services.h:1-228]()

---

## Flash Controller Driver

### Overview

The silicon creator flash driver wraps the flash hardware IP's register interface using `abs_mmio` and `sec_mmio` accessors. All security-sensitive register writes go through `sec_mmio_write32`, which maintains a shadow copy to detect fault injection. The driver is distinct from the DIF-layer (`dif_flash_ctrl`) used in test code; it is purpose-built for the ROM/ROM_EXT security requirements.

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.h:1-648](), [sw/device/silicon_creator/lib/drivers/flash_ctrl.c:1-645]()

---

### Partition Model

Flash is divided into a data partition and three information partition types. The `flash_ctrl_partition_t` enum encodes the partition type in a compact bitfield:

| Constant | Value | Description |
|---|---|---|
| `kFlashCtrlPartitionData` | `0` | Main data partition |
| `kFlashCtrlPartitionInfo0` | `0b001` | Info type 0 — 10 pages per bank |
| `kFlashCtrlPartitionInfo1` | `0b011` | Info type 1 — 1 page per bank |
| `kFlashCtrlPartitionInfo2` | `0b101` | Info type 2 — 2 pages per bank |

Bit 0 distinguishes info from data; bits 1–2 encode `INFO_SEL` for the `CONTROL` register.

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.h:26-49]()

---

### Info Page Table

All silicon-creator-accessible info pages are type 0 and declared via the `FLASH_CTRL_INFO_PAGES_DEFINE(X)` X-macro. This macro is used to generate `extern flash_ctrl_info_page_t` declarations, switch-case tables, and test maps consistently.

**Info Page Map — Type 0:**

| Constant | Bank | Page | Purpose |
|---|---|---|---|
| `kFlashCtrlInfoPageFactoryId` | 0 | 0 | Device identity |
| `kFlashCtrlInfoPageCreatorSecret` | 0 | 1 | Creator secret key material |
| `kFlashCtrlInfoPageOwnerSecret` | 0 | 2 | Owner secret key material |
| `kFlashCtrlInfoPageWaferAuthSecret` | 0 | 3 | Wafer-level auth secret |
| `kFlashCtrlInfoPageAttestationKeySeeds` | 0 | 4 | Additional seeds for attestation keygen |
| `kFlashCtrlInfoPageOwnerReserved0–3` | 0 | 5–8 | Owner-reserved |
| `kFlashCtrlInfoPageFactoryCerts` | 0 | 9 | Factory certificates |
| `kFlashCtrlInfoPageBootData0` | 1 | 0 | Boot data slot 0 |
| `kFlashCtrlInfoPageBootData1` | 1 | 1 | Boot data slot 1 |
| `kFlashCtrlInfoPageOwnerSlot0` | 1 | 2 | Owner firmware slot 0 |
| `kFlashCtrlInfoPageOwnerSlot1` | 1 | 3 | Owner firmware slot 1 |
| `kFlashCtrlInfoPageCreatorReserved0` | 1 | 4 | Creator-reserved |
| `kFlashCtrlInfoPageOwnerReserved4–7` | 1 | 5–8 | Owner-reserved |
| `kFlashCtrlInfoPageDiceCerts` | 1 | 9 | DICE certificates |

Each `flash_ctrl_info_page_t` struct holds `base_addr`, `cfg_offset`, and `cfg_wen_offset` relative to the flash controller register base.

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.h:69-115]()

---

### Core Data Types

**`flash_ctrl_info_page_t`** — describes a single info page:

```c
typedef struct flash_ctrl_info_page {
  uint32_t base_addr;       // byte address in flash
  uint32_t cfg_wen_offset;  // BANK*_INFO0_REGWEN_* offset
  uint32_t cfg_offset;      // BANK*_INFO0_PAGE_CFG_* offset
} flash_ctrl_info_page_t;
```

**`flash_ctrl_perms_t`** — access permissions using `kMultiBitBool4True`/`False`:

```c
typedef struct flash_ctrl_perms {
  uint32_t read  : 4;
  uint32_t write : 4;
  uint32_t erase : 4;
  // ... padding
} flash_ctrl_perms_t;
```

**`flash_ctrl_cfg_t`** — flash region configuration:

```c
typedef struct flash_ctrl_cfg {
  uint32_t scrambling : 4;
  uint32_t ecc        : 4;
  uint32_t he         : 4;  // high endurance
  // ... padding
} flash_ctrl_cfg_t;
```

**`flash_ctrl_erase_type_t`** — uses sparse FSM-encoded values to harden against fault injection:

| Constant | Value |
|---|---|
| `kFlashCtrlEraseTypePage` | `0xaf0eab8b` |
| `kFlashCtrlEraseTypeBank` | `0x80329be9` |

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.h:102-537]()

---

### Initialization

`flash_ctrl_init()` performs these steps in order:

1. Reads `CREATOR_SW_CFG_FLASH_HW_INFO_CFG_OVERRIDE` from OTP. If set, writes the `HW_INFO_CFG_OVERRIDE` register to disable scrambling or ECC on hardware-managed info pages.
2. Writes the `INIT` register to start the flash controller (non-blocking).
3. Reads `CREATOR_SW_CFG_FLASH_DATA_DEFAULT_CFG` from OTP and applies scrambling/ECC/HE to the data partition default region via `flash_ctrl_data_default_cfg_set()`.
4. Reads `CREATOR_SW_CFG_FLASH_INFO_BOOT_DATA_CFG` from OTP and applies config to `kFlashCtrlInfoPageBootData0` and `kFlashCtrlInfoPageBootData1` via `flash_ctrl_info_cfg_set()`.

The OTP fields are decoded using `FLASH_CTRL_OTP_FIELD_SCRAMBLING`, `FLASH_CTRL_OTP_FIELD_ECC`, and `FLASH_CTRL_OTP_FIELD_HE` bitfield descriptors.

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.c:244-290]()

---

### Read, Write, and Erase Operations

**Diagram: Flash Transaction Execution Path**

```mermaid
flowchart TD
    A["flash_ctrl_data_read / flash_ctrl_info_read"] --> B["transaction_start(transaction_params_t)"]
    B --> B1["abs_mmio_write32(FLASH_CTRL_ADDR_REG_OFFSET, addr)"]
    B --> B2["abs_mmio_write32(FLASH_CTRL_CONTROL_REG_OFFSET, ctrl)"]
    B2 --> C["fifo_read(word_count, data)"]
    C --> C1["abs_mmio_read32(FLASH_CTRL_RD_FIFO_REG_OFFSET)"]
    C --> D["wait_for_done(error)"]
    D --> D1["poll FLASH_CTRL_OP_STATUS_DONE_BIT"]

    E["flash_ctrl_data_write / flash_ctrl_info_write"] --> F["write(addr, partition, ...)"]
    F --> F1["split at window boundaries (kWindowWordCount)"]
    F1 --> B
    F --> G["fifo_write(word_count, data)"]
    G --> G1["abs_mmio_write32(FLASH_CTRL_PROG_FIFO_REG_OFFSET)"]
    G --> D

    H["flash_ctrl_data_erase / flash_ctrl_info_erase"] --> B
    B --> D
```

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.c:88-229]()

Write operations split data at programming window boundaries. The window size is `FLASH_CTRL_PARAM_REG_BUS_PGM_RES_BYTES / 4` words. A write starting mid-window writes only the remaining words of that window, then continues in full-window increments.

`flash_ctrl_data_erase_verify()` reads back every word in the erased region and checks that all words equal `kFlashCtrlErasedWord` (`UINT32_MAX`). It uses a hardened counter loop.

`flash_ctrl_info_read_zeros_on_read_error()` is a variant of `flash_ctrl_info_read` that checks `flash_ctrl_error_code_t.rd_err` and returns all zeros if a read error occurs, rather than propagating the error.

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.c:88-235](), [sw/device/silicon_creator/lib/drivers/flash_ctrl.h:1-648]()

---

### Permission and Configuration Management

| Function | Register touched | `sec_mmio` increments |
|---|---|---|
| `flash_ctrl_data_default_perms_set()` | `FLASH_CTRL_DEFAULT_REGION` | 1 |
| `flash_ctrl_info_perms_set()` | `BANK*_INFO0_PAGE_CFG_*` | 1 |
| `flash_ctrl_data_default_cfg_set()` | `FLASH_CTRL_DEFAULT_REGION` | 1 |
| `flash_ctrl_info_cfg_set()` | `BANK*_INFO0_PAGE_CFG_*` | 1 |
| `flash_ctrl_info_cfg_lock()` | `BANK*_INFO0_REGWEN_*` ← 0 | 1 |
| `flash_ctrl_info_lock()` | `BANK*_INFO0_REGWEN_*` ← 0 | 0 (uses `abs_mmio`) |
| `flash_ctrl_bank_erase_perms_set()` | `MP_BANK_CFG_SHADOWED` | — |
| `flash_ctrl_exec_set()` | `FLASH_CTRL_EXEC` | 1 |

All config functions do a read-modify-write to preserve unrelated bits. Functions that write security-sensitive registers use `sec_mmio_write32` and declare their increment count via `kFlashCtrlSecMmio*` enum constants.

`flash_ctrl_data_region_protect()` configures `MP_REGION_${region}` (bounds) and `MP_REGION_CFG_${region}` (permissions + config) registers. It temporarily clears the config register using `abs_mmio` before writing the final value via `sec_mmio`.

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.c:477-611]()

---

### Certificate Info Page Management

Certificate pages (`kFlashCtrlInfoPageFactoryCerts`, `kFlashCtrlInfoPageDiceCerts`) follow a two-phase access model:

**Phase 1 (Creator code — ROM and ROM_EXT):** Full read/write/erase access, with scrambling and ECC enabled.

```
kCertificateInfoPageCfg = { scrambling=true, ecc=true, he=false }
kCertificateInfoPageCreatorAccess = { read=true, write=true, erase=true }
```

`flash_ctrl_cert_info_page_creator_cfg(info_page)` sets both the config and creator permissions. Increments sec_mmio by 2.

**Phase 2 (Before owner handover):** Permissions are restricted to read-only and the write-enable register is locked.

```
kCertificateInfoPageOwnerAccess = { read=true, write=false, erase=false }
```

`flash_ctrl_cert_info_page_owner_restrict(info_page)` sets owner permissions and clears the `cfg_wen_offset` register. Increments sec_mmio by 2.

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.c:645](), [sw/device/silicon_creator/lib/drivers/flash_ctrl.h:648]()

---

### Creator Info Pages Lockdown

`flash_ctrl_creator_info_pages_lockdown()` is called by ROM_EXT immediately before transferring execution to the owner boot stage. It iterates over `kInfoPagesNoOwnerAccess` and calls `page_lockdown()` on each, which writes zero to both `cfg_offset` (disabling access) and `cfg_wen_offset` (preventing re-enable).

Pages locked by this function:

| Page |
|---|
| `kFlashCtrlInfoPageFactoryId` |
| `kFlashCtrlInfoPageCreatorSecret` |
| `kFlashCtrlInfoPageOwnerSecret` |
| `kFlashCtrlInfoPageWaferAuthSecret` |
| `kFlashCtrlInfoPageBootData0` |
| `kFlashCtrlInfoPageBootData1` |
| `kFlashCtrlInfoPageCreatorReserved0` |

The loop is hardened with a double-counting idiom (`i++, r--`) and `HARDENED_CHECK_EQ` assertions. The total sec_mmio increment is `2 * 7 = 14` (`kFlashCtrlSecMmioCreatorInfoPagesLockdown`).

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.c:645]()

---

## OTBN Boot Services

### Overview

The OTBN boot services library interfaces with the `boot` OTBN application (an assembly program loaded into OTBN's IMEM) to perform cryptographic operations that benefit from OTBN's side-channel-resistant execution environment. The library dispatches different operations using a mode word written to OTBN DMEM, then runs the program and reads back results.

Sources: [sw/device/silicon_creator/lib/otbn_boot_services.h:1-228](), [sw/device/silicon_creator/lib/otbn_boot_services.c:1-301]()

---

### OTBN Boot App Structure

**Diagram: OTBN Boot App Variables and Modes**

```mermaid
graph TD
    APP["kOtbnAppBoot (boot OTBN app)"]

    APP --> MODE["kOtbnVarBootMode\n(mode selector word)"]
    APP --> MSG["kOtbnVarBootMsg\n(SHA-256 digest)"]
    APP --> X["kOtbnVarBootX\n(public key x-coord)"]
    APP --> Y["kOtbnVarBootY\n(public key y-coord)"]
    APP --> R["kOtbnVarBootR\n(signature r)"]
    APP --> S["kOtbnVarBootS\n(signature s)"]
    APP --> XR["kOtbnVarBootXr\n(recovered r)"]
    APP --> OK["kOtbnVarBootOk\n(verification status)"]
    APP --> SEED["kOtbnVarBootAttestationAdditionalSeed\n(320-bit extra seed)"]

    MODE --> M1["0x7d3 = kOtbnBootModeSigverify"]
    MODE --> M2["0x2bf = kOtbnBootModeAttestationKeygen"]
    MODE --> M3["0x5e8 = kOtbnBootModeAttestationEndorse"]
    MODE --> M4["0x64d = kOtbnBootModeAttestationKeySave"]
```

Sources: [sw/device/silicon_creator/lib/otbn_boot_services.c:21-80]()

---

### Operation: Attestation Key Generation

`otbn_boot_attestation_keygen(additional_seed_idx, key_type, diversification, public_key)` produces an ECDSA-P256 keypair as follows:

```
d = (additional_seed XOR keymgr_seed) mod n
public_key = d * G
```

Where:
- `keymgr_seed` is sideloaded from the key manager into OTBN using `sc_keymgr_generate_key_otbn(key_type, diversification)`.
- `additional_seed` (320 bits / 10 words) is read from `kFlashCtrlInfoPageAttestationKeySeeds` by `otbn_boot_attestation_keygen_seed(additional_seed_idx, seed)`.
- `n` is the P256 curve order, `G` is the P256 base point.

The 320-bit seed buffer is zero-padded to the next 256-bit OTBN alignment boundary before writing to DMEM.

**Diagram: Attestation Key Generation Flow**

```mermaid
sequenceDiagram
    participant CPU as "CPU (otbn_boot_attestation_keygen)"
    participant KM as "Key Manager (sc_keymgr_generate_key_otbn)"
    participant OTBN as "OTBN (boot app)"
    participant Flash as "Flash (kFlashCtrlInfoPageAttestationKeySeeds)"

    CPU->>KM: "generate_key_otbn(key_type, diversification)"
    KM-->>OTBN: "sideload keymgr_seed"
    CPU->>OTBN: "dmem_write(kOtbnVarBootMode = kOtbnBootModeAttestationKeygen)"
    CPU->>Flash: "otbn_boot_attestation_keygen_seed(idx, seed)"
    Flash-->>CPU: "320-bit additional_seed"
    CPU->>OTBN: "dmem_write(kOtbnVarBootAttestationAdditionalSeed, seed)"
    CPU->>OTBN: "sc_otbn_execute() [blocking]"
    OTBN-->>CPU: "dmem_read(kOtbnVarBootX, kOtbnVarBootY)"
    CPU-->>CPU: "return public_key"
```

Sources: [sw/device/silicon_creator/lib/otbn_boot_services.c:84-126](), [sw/device/silicon_creator/lib/otbn_boot_services.h:33-70]()

`otbn_boot_cert_ecc_p256_keygen()` is a higher-level wrapper that calls `otbn_boot_attestation_keygen()`, converts the public key from little-endian to big-endian (for certificate embedding), then computes a SHA-256 `pubkey_id` using `hmac_sha256`. The digest is also byte-reversed into big-endian.

---

### Operation: Private Key Save and Endorsement

The save/endorse pattern is used to sign a certificate with the previous boot stage's private key after advancing the key manager:

1. **`otbn_boot_attestation_key_save(seed_idx, key_type, diversification)`** — same DMEM setup as keygen, but sets `kOtbnBootModeAttestationKeySave`. The private key `d` is stored in OTBN's scratchpad (not exported to CPU).

2. **`otbn_boot_attestation_endorse(digest, sig)`** — sets mode to `kOtbnBootModeAttestationEndorse`, writes the SHA-256 digest to `kOtbnVarBootMsg`, runs OTBN, then reads `sig.r` from `kOtbnVarBootR` and `sig.s` from `kOtbnVarBootS`. After endorsement, the saved key is overwritten with randomness by the OTBN program.

3. **`otbn_boot_attestation_key_clear()`** — triggers a full DMEM wipe via `sc_otbn_dmem_sec_wipe()`, then reloads only the data section of the boot app (`kOtbnAppBoot.dmem_data_start` to `kOtbnAppBoot.dmem_data_end`) to restore the app's initialized data. IMEM is not reloaded.

Sources: [sw/device/silicon_creator/lib/otbn_boot_services.c:162-218](), [sw/device/silicon_creator/lib/otbn_boot_services.h:90-147]()

---

### Operation: Signature Verification

`otbn_boot_sigverify(key, sig, digest, recovered_r)` combines two steps:

- **`otbn_boot_sigverify_start(key, sig, digest)`**: Writes `kOtbnBootModeSigverify` to mode, writes public key coordinates to `kOtbnVarBootX`/`kOtbnVarBootY`, digest to `kOtbnVarBootMsg`, and `sig.r`/`sig.s` to `kOtbnVarBootR`/`kOtbnVarBootS`. Calls `sc_otbn_execute_start()` (non-blocking).

- **`otbn_boot_sigverify_finish(recovered_r)`**: Calls `sc_otbn_execute_finish()`, reads `kOtbnVarBootOk` twice for hardening, then reads the recovered `r` from `kOtbnVarBootXr`. Returns `kErrorSigverifyBadEcdsaSignature` if `ok != kHardenedBoolTrue`.

The caller is responsible for comparing `recovered_r` to `sig.r`. The split start/finish interface allows overlapping OTBN execution with CPU-side work.

Sources: [sw/device/silicon_creator/lib/otbn_boot_services.c:246-301](), [sw/device/silicon_creator/lib/otbn_boot_services.h:155-222]()

---

### Public API Summary

**Diagram: otbn_boot_services Public API**

```mermaid
graph LR
    LOAD["otbn_boot_app_load()"] --> SC["sc_otbn_load_app(kOtbnAppBoot)"]

    KEYGEN["otbn_boot_attestation_keygen()"] --> SIDELOAD["sc_keymgr_generate_key_otbn()"]
    KEYGEN --> SEED_READ["otbn_boot_attestation_keygen_seed()"]
    KEYGEN --> EXEC["sc_otbn_execute()"]
    KEYGEN --> READ_PK["sc_otbn_dmem_read(kOtbnVarBootX, kOtbnVarBootY)"]

    CERTKEYGEN["otbn_boot_cert_ecc_p256_keygen()"] --> KEYGEN
    CERTKEYGEN --> HMAC["hmac_sha256(pubkey) → pubkey_id"]

    KEYSAVE["otbn_boot_attestation_key_save()"] --> SIDELOAD
    KEYSAVE --> EXEC

    ENDORSE["otbn_boot_attestation_endorse()"] --> EXEC
    ENDORSE --> READ_SIG["sc_otbn_dmem_read(kOtbnVarBootR, kOtbnVarBootS)"]

    CLEAR["otbn_boot_attestation_key_clear()"] --> WIPE["sc_otbn_dmem_sec_wipe()"]
    CLEAR --> RELOAD["sc_otbn_dmem_write(dmem_data_start...)"]

    VERIFY["otbn_boot_sigverify()"] --> START["otbn_boot_sigverify_start()"]
    VERIFY --> FINISH["otbn_boot_sigverify_finish()"]
    FINISH --> READ_R["sc_otbn_dmem_read(kOtbnVarBootXr)"]
```

Sources: [sw/device/silicon_creator/lib/otbn_boot_services.h:1-228]()

---

### Additional Seed for Attestation Keys

`otbn_boot_attestation_keygen_seed()` is declared in `otbn_boot_services.h` but its implementation is **top-specific** — different OpenTitan hardware configurations may source the additional seed from different locations or return all-zero if not required.

The seed index argument maps to offsets within `kFlashCtrlInfoPageAttestationKeySeeds`. Known indices used in tests:

| Index constant | Key type |
|---|---|
| `kFlashInfoFieldUdsKeySeedIdx` | UDS attestation key |
| `kFlashInfoFieldCdi0KeySeedIdx` | CDI_0 attestation key |
| `kFlashInfoFieldCdi1KeySeedIdx` | CDI_1 attestation key |
| `kFlashInfoFieldTpmEkKeySeedIdx` | TPM EK sealing key |

Each seed is `kAttestationSeedWords = 10` words (320 bits).

Sources: [sw/device/silicon_creator/lib/attestation.h:15-28](), [sw/device/silicon_creator/lib/otbn_boot_services.h:172-195](), [sw/device/silicon_creator/lib/otbn_boot_services_functest.c:57-96]()

---

### Functional Tests

`sw/device/silicon_creator/lib/otbn_boot_services_functest.c` exercises the following:

| Test function | What it verifies |
|---|---|
| `sigverify_test()` | `otbn_boot_sigverify` returns valid recovered_r for known key/sig |
| `attestation_keygen_test()` | Different seed indices produce different keys; same inputs reproduce same key; different diversification produces different keys |
| `attestation_advance_and_endorse_test()` | Save/endorse cycle; advancing keymgr changes the key; post-endorse second call produces invalid signature |
| `attestation_save_clear_key_test()` | Clear wipes the key; endorsing after clear triggers `kErrorOtbnExecutionFailed` |

The test manually programs seed values into `kFlashCtrlInfoPageAttestationKeySeeds` using the DIF-layer `flash_ctrl_testutils` before loading the OTBN boot app.

Sources: [sw/device/silicon_creator/lib/otbn_boot_services_functest.c:66-210]()

---

