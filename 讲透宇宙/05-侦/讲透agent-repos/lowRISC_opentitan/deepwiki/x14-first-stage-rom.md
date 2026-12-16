<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page First-Stage ROM · fetched 2026-11-19 -->

# First-Stage ROM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/top_darjeeling/dv/verilator/chip_sim.core](hw/top_darjeeling/dv/verilator/chip_sim.core)
- [hw/top_darjeeling/dv/verilator/chip_sim_tb.sv](hw/top_darjeeling/dv/verilator/chip_sim_tb.sv)
- [hw/top_darjeeling/ip/ast/lint/ast.vlt](hw/top_darjeeling/ip/ast/lint/ast.vlt)
- [hw/top_darjeeling/sw/dt/sim_verilator.c](hw/top_darjeeling/sw/dt/sim_verilator.c)
- [hw/top_earlgrey/dv/verilator/chip_sim.core](hw/top_earlgrey/dv/verilator/chip_sim.core)
- [hw/top_earlgrey/dv/verilator/chip_sim_tb.sv](hw/top_earlgrey/dv/verilator/chip_sim_tb.sv)
- [hw/top_earlgrey/sw/dt/BUILD](hw/top_earlgrey/sw/dt/BUILD)
- [hw/top_earlgrey/sw/dt/fpga_cw305.c](hw/top_earlgrey/sw/dt/fpga_cw305.c)
- [hw/top_englishbreakfast/chip_englishbreakfast_verilator.core](hw/top_englishbreakfast/chip_englishbreakfast_verilator.core)
- [hw/top_englishbreakfast/dv/verilator/chip_sim.core](hw/top_englishbreakfast/dv/verilator/chip_sim.core)
- [hw/top_englishbreakfast/dv/verilator/chip_sim_tb.sv](hw/top_englishbreakfast/dv/verilator/chip_sim_tb.sv)
- [hw/top_englishbreakfast/ip/ast/lint/ast.vlt](hw/top_englishbreakfast/ip/ast/lint/ast.vlt)
- [rules/opentitan/defs.bzl](rules/opentitan/defs.bzl)
- [sw/device/examples/sram_program/sram_program.ld](sw/device/examples/sram_program/sram_program.ld)
- [sw/device/lib/crypto/drivers/keymgr_dpe.c](sw/device/lib/crypto/drivers/keymgr_dpe.c)
- [sw/device/lib/crypto/drivers/keymgr_dpe.h](sw/device/lib/crypto/drivers/keymgr_dpe.h)
- [sw/device/lib/crypto/drivers/keymgr_dpe_test.c](sw/device/lib/crypto/drivers/keymgr_dpe_test.c)
- [sw/device/lib/dif/dif_keymgr_dpe.c](sw/device/lib/dif/dif_keymgr_dpe.c)
- [sw/device/lib/dif/dif_keymgr_dpe.h](sw/device/lib/dif/dif_keymgr_dpe.h)
- [sw/device/lib/dif/dif_keymgr_dpe_unittest.cc](sw/device/lib/dif/dif_keymgr_dpe_unittest.cc)
- [sw/device/lib/testing/test_framework/ottf_common.ld](sw/device/lib/testing/test_framework/ottf_common.ld)
- [sw/device/lib/testing/test_rom/BUILD](sw/device/lib/testing/test_rom/BUILD)
- [sw/device/lib/testing/test_rom/test_rom.c](sw/device/lib/testing/test_rom/test_rom.c)
- [sw/device/lib/testing/test_rom/test_rom.ld](sw/device/lib/testing/test_rom/test_rom.ld)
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



The first-stage ROM is the immutable silicon firmware that executes immediately after chip reset on OpenTitan Earl Grey and related device tops. It resides in on-chip ROM and cannot be modified after fabrication. Its core responsibilities are early hardware initialization, cryptographic verification of the ROM_EXT (second-stage bootloader), setup of physical memory protection (`epmp`) and address translation, bootstrap handling, and handing execution over to the verified boot target.

This page covers the production ROM (`mask_rom`) and the test ROM used in simulation and testing. For the ROM_EXT that the ROM loads, see [ROM_EXT Second-Stage Bootloader](#4.1.2). For the manifest structure and signing infrastructure used during verification, see [Verified Boot and Signature Schemes](#4.1.3). For the manufacturing flow that provisions the OTP fields the ROM reads, see [Manufacturing Library and OTP Configuration](#5.1).

---

## Source Layout

All production ROM source files reside under `sw/device/silicon_creator/rom/`.

| File | Role |
|------|------|
| `rom_start.S` | RISC-V assembly entry point (`_rom_start_boot`), interrupt vectors (`_rom_interrupt_vector_asm`, `_rom_interrupt_vector_c`), pre-C hardware initialization |
| `rom.c` / `rom.h` | `rom_main`, state-machine callbacks, `rom_verify`, `rom_boot` |
| `rom_state.c` / `rom_state.h` | Generic ROM FSM infrastructure (`rom_state_fsm_walk`) |
| `rom_epmp.c` / `rom_epmp_init.S` | Physical Memory Protection (ePMP) setup and shadow configuration |
| `bootstrap.c` / `bootstrap.h` | SPI bootstrap flash-programming mode |
| `boot_policy.c` / `boot_policy_ptrs.c` | ROM_EXT slot ordering and validation policy |
| `sigverify_keys_ecdsa_p256.c` | ECDSA P-256 key table and lookup |
| `sigverify_keys_spx.c` | SPHINCS+ key table and lookup |
| `sigverify_otp_keys.c` | Loading signing keys from OTP into RAM (`sigverify_otp_keys_init`) |
| `rom.ld` | Production ROM linker script |

Sources: [sw/device/silicon_creator/rom/BUILD:1-204]()

---

## Boot Flow Overview

**Figure 1 — High-level boot flow from reset to ROM_EXT hand-off (`_rom_start_boot` to `rom_main`)**

```mermaid
flowchart TD
    reset["Reset"] --> ivec["_rom_interrupt_vector_asm"]
    ivec --> start["_rom_start_boot\n(rom_start.S)"]
    start --> execen{"OTP: CREATOR_SW_CFG_ROM_EXEC_EN != 0?"}
    execen -->|"No"| halt["wfi halt loop"]
    execen -->|"Yes"| wdt["Enable watchdog (AON_TIMER)\nEnable power-manager resets"]
    wdt --> entropy["Init entropy subsystem\n(ENTROPY_SRC, CSRNG, EDN0)"]
    entropy --> sram["Scramble + init main SRAM\n(SRAM_CTRL)"]
    sram --> epmpinit["rom_epmp_init()"]
    epmpinit --> crt["Clear .bss, set sp, shadow stack (x18)\nSwitch mtvec to _rom_interrupt_vector_c"]
    crt --> rommain["rom_main() — rom.c"]
    rommain --> fsm["rom_state_fsm_walk()"]
    fsm --> sinit["kRomStateInit\nrom_state_init()"]
    sinit --> sbcheck["kRomStateBootstrapCheck\nrom_state_bootstrap_check()"]
    sbcheck -->|"bootstrap_request=true"| sboot["kRomStateBootstrap\nrom_state_bootstrap()"]
    sbcheck -->|"bootstrap_request=false"| sbootext["kRomStateBootRomExt\nrom_state_boot_rom_ext()"]
    sbootext --> trybboot["rom_try_boot()"]
    trybboot --> verifya["rom_verify(slot A)"]
    verifya -->|"kErrorOk"| boota["rom_boot() -> jump to ROM_EXT slot A"]
    verifya -->|"error"| verifyb["rom_verify(slot B)"]
    verifyb --> bootb["rom_boot() -> jump to ROM_EXT slot B"]
```

Sources: [sw/device/silicon_creator/rom/rom_start.S:1-527](), [sw/device/silicon_creator/rom/rom.c:1-1062]()

---

## Assembly Entry Point (`rom_start.S`)

`_rom_start_boot` defined in [sw/device/silicon_creator/rom/rom_start.S]() is the RISC-V reset handler executing before the C runtime is initialized.

### Interrupt Vectors

Two 256-byte aligned interrupt tables are defined in `.vectors`:

- **`_rom_interrupt_vector_asm`** — Active immediately at reset. Entries 0–31 each jump to `_asm_exception_handler`. The 33rd entry (Ibex reset handler) jumps directly to `_rom_start_boot` [sw/device/silicon_creator/rom/rom_start.S:70-85]().
- **`_rom_interrupt_vector_c`** — Installed after C runtime initialization. Entry 0 jumps to `nvm_exception_handler`, entries 1–30 jump to `rom_interrupt_handler`, and entry 31 jumps to `rom_nmi_handler` [sw/device/silicon_creator/rom/rom_start.S:90-105]().

### Early Hardware Initialization

| Step | Key OTP / Register | Behavior |
|------|-----------------|----------|
| Halt gate | `CREATOR_SW_CFG_ROM_EXEC_EN` | If zero, loops infinitely on `wfi`; otherwise proceeds [sw/device/silicon_creator/rom/rom_start.S:150-160]() |
| NMI enable | `RV_CORE_IBEX_NMI_ENABLE_WDOG_EN_BIT` | Enables watchdog NMI via Ibex configuration [sw/device/silicon_creator/rom/rom_start.S:163-167]() |
| Power manager | `PWRMGR_RESET_EN` | Enables all reset request types [sw/device/silicon_creator/rom/rom_start.S:168-176]() |
| Watchdog | `AON_TIMER_WDOG_BARK_THOLD`, `AON_TIMER_WDOG_BITE_THOLD` | Configures bark (~1.125 s) and bite (~1.0 s) thresholds at 200 kHz [sw/device/silicon_creator/rom/rom_start.S:185-195]() |
| Low-power skip | `RSTMGR_RESET_INFO_LOW_POWER_EXIT_BIT` | Skips watchdog re-init if waking from low power mode [sw/device/silicon_creator/rom/rom_start.S:178-184]() |
| AST init | `CREATOR_SW_CFG_AST_INIT_EN`, `CREATOR_SW_CFG_AST_CFG_OFFSET` | Copies AST calibration data from OTP to AST registers [sw/device/lib/testing/test_rom/test_rom_start.S:174-188]() |
| Jitter clock | `CREATOR_SW_CFG_JITTER_EN_OFFSET` | Enables jittery clock in `CLKMGR` unless explicitly disabled in OTP [sw/device/lib/testing/test_rom/test_rom_start.S:200-210]() |
| ePMP setup | `rom_epmp_init` | Initializes Physical Memory Protection before SRAM access [sw/device/silicon_creator/rom/rom_start.S:260-280]() |
| C runtime | `_bss_start`/`_bss_end`, `_stack_end`, `_rom_shadow_stack` | Clears BSS, sets stack pointer (`sp`) and shadow stack register (`x18`) [sw/device/silicon_creator/rom/rom_start.S:115-122]() |
| Jump to C | `tail rom_main` | Jumps to C runtime entry point |

Sources: [sw/device/silicon_creator/rom/rom_start.S:1-527]()

---

## ROM State Machine

`rom_main()` invokes `rom_state_fsm_walk()` to execute the states defined by the `ROM_STATES` macro.

**Figure 2 — ROM Finite State Machine**

```mermaid
stateDiagram-v2
    [*] --> kRomStateInit
    kRomStateInit --> kRomStateBootstrapCheck : "rom_init() ok"
    kRomStateBootstrapCheck --> kRomStateBootstrap : "bootstrap_request = kHardenedBoolTrue"
    kRomStateBootstrapCheck --> kRomStateBootRomExt : "bootstrap_request = kHardenedBoolFalse"
    kRomStateBootstrap --> [*] : "SPI flash programming / reset"
    kRomStateBootRomExt --> [*] : "rom_try_boot() -> ROM_EXT jump (no return)"
```

State constants use sparse 16-bit encodings with a minimum Hamming distance of 6 to protect against fault injection:

| State Constant | Encoding | Callback Function |
|---|---|---|
| `kRomStateInit` | `0x5616` | `rom_state_init` [sw/device/silicon_creator/rom/rom.c:799-805]() |
| `kRomStateBootstrapCheck` | `0x0a92` | `rom_state_bootstrap_check` [sw/device/silicon_creator/rom/rom.c:806-810]() |
| `kRomStateBootstrap` | `0xd0a0` | `rom_state_bootstrap` [sw/device/silicon_creator/rom/rom.c:811-814]() |
| `kRomStateBootRomExt` | `0xed14` | `rom_state_boot_rom_ext` [sw/device/silicon_creator/rom/rom.c:815-818]() |

Sources: [sw/device/silicon_creator/rom/rom.c:799-818](), [sw/device/silicon_creator/rom/rom_state.h:1-180]()

### CFI Counters

Control Flow Integrity (CFI) counters track expected call sequences in `rom.c`:

| Counter Name | Initial Value |
|---|---|
| `kCfiRomMain` | `0x4ab` [sw/device/silicon_creator/rom/rom.c:83]() |
| `kCfiRomInit` | `0x1df` [sw/device/silicon_creator/rom/rom.c:84]() |
| `kCfiRomVerify` | `0x2ec` [sw/device/silicon_creator/rom/rom.c:85]() |
| `kCfiRomVerifyImm` | `0x565` [sw/device/silicon_creator/rom/rom.c:86]() |
| `kCfiRomTryBoot` | `0x7b6` [sw/device/silicon_creator/rom/rom.c:87]() |
| `kCfiRomPreBootCheck` | `0x339` [sw/device/silicon_creator/rom/rom.c:88]() |
| `kCfiRomBoot` | `0x65a` [sw/device/silicon_creator/rom/rom.c:89]() |

Sources: [sw/device/silicon_creator/rom/rom.c:80-90]()

---

## ROM Initialization (`rom_init`)

`rom_init()` executes inside `kRomStateInit`, performing high-level initialization requiring initialized C and SRAM. Key steps include:
- Initializing secure MMIO shadow registers via `sec_mmio_init()` [sw/device/silicon_creator/rom/rom.c:181-220]()
- Reading and verifying reset reasons and pinmux/UART parameters [sw/device/silicon_creator/rom/rom.c:221-250]()
- Fetching lifecycle state via `lifecycle_state_get()` into global `lc_state` [sw/device/silicon_creator/rom/rom.c:33-96]()
- Configuring ePMP debug ROM, watchdog, sensor control, and alert handlers [sw/device/silicon_creator/rom/rom.c:251-299]()

Sources: [sw/device/silicon_creator/rom/rom.c:178-299]()

---

## ROM_EXT Verification (`rom_verify`)

`rom_verify()` handles cryptographic verification of each ROM_EXT slot.

**Figure 3 — `rom_verify()` internal flow**

```mermaid
flowchart TD
    start["rom_verify(manifest, flash_exec)"] --> rollback{"manifest->security_version < boot_data.min_security_version_rom_ext?"}
    rollback -->|"yes"| poison["anti_rollback = &extra_word (UINT32_MAX)"]
    rollback -->|"no"| nopois["anti_rollback = NULL, len = 0"]
    poison --> polchk["boot_policy_manifest_check(manifest, &boot_data)"]
    nopois --> polchk
    polchk --> otbnload["otbn_boot_app_load()"]
    otbnload --> otpkeys["sigverify_otp_keys_init(&sigverify_ctx)"]
    otpkeys --> ecdsakey["sigverify_ecdsa_p256_key_get() via sigverify_ctx"]
    ecdsakey --> spxen{"sigverify_spx_verify_enabled(lc_state) != kSigverifySpxDisabledOtp?"}
    spxen -->|"enabled"| spxkey["sigverify_spx_key_get() + manifest_ext_get_spx_signature()"]
    spxen -->|"disabled"| hashinit["hmac_sha256_init()"]
    spxkey --> hashinit
    hashinit --> h1["hmac_sha256_update(anti_rollback)"]
    h1 --> h2["hmac_sha256_update(usage_constraints_from_hw)"]
    h2 --> h3["hmac_sha256_update(digest_region: manifest + ROM_EXT body)"]
    h3 --> hfin["hmac_sha256_final(&rev_digest)"]
    hfin --> storemeas["memcpy to boot_measurements.rom_ext (.static_critical)"]
    storemeas --> rndorder{"rnd_uint32() < 0x80000000?"}
    rndorder -->|"true"| ecdsa1st["sigverify_ecdsa_p256_verify(), then sigverify_spx_verify()"]
    rndorder -->|"false"| spx1st["sigverify_spx_verify(), then sigverify_ecdsa_p256_verify()"]
    ecdsa1st --> done["Return result; flash_exec updated by both calls"]
    spx1st --> done
```

- **Anti-rollbacks** — Enforces minimum security versions via `boot_data` [sw/device/silicon_creator/rom/rom.c:312-360]().
- **Randomized checks** — Randomizes ECDSA and SPHINCS+ verification order using `rnd_uint32()` to mitigate side-channel timing attacks [sw/device/silicon_creator/rom/rom.c:380-424]().
- **OTBN Acceleration** — Utilizes OTBN for public key cryptography via `otbn_boot_app_load()` [sw/device/silicon_creator/rom/rom.c:350-370]().

Sources: [sw/device/silicon_creator/rom/rom.c:312-424]()

---

## Boot Preparation (`rom_boot`)

Following successful verification, `rom_boot()` configures key manager bindings (`sc_keymgr_sw_binding_set`), address translation remap tables (`ibex_addr_remap_set`), ePMP execution permissions (`rom_epmp_unlock_rom_ext_rx`), and performs pre-boot integrity checks before jumping to the ROM_EXT entry point.

Sources: [sw/device/silicon_creator/rom/rom.c:553-686]()

---

## Immutable ROM_EXT Section

Optional immutable code regions verified via OTP-stored SHA-256 hashes (`CREATOR_SW_CFG_IMMUTABLE_ROM_EXT_EN`) allow locking down critical ROM_EXT boot routines directly in immutable flash/ROM structures [sw/device/silicon_creator/rom/rom.c:688-743]().

Sources: [sw/device/silicon_creator/rom/rom.c:688-743]()

---

## ePMP Configuration

The ROM configures RISC-V physical memory protection (`epmp`) progressively from reset (ROM RX, SRAM locked, flash locked) through initialization and boot-time slot unlocking (`rom_epmp_unlock_rom_ext_rx`) [sw/device/silicon_creator/rom/rom_epmp_init.S:1-120](), [sw/device/silicon_creator/rom/rom.c:587-630]().

Sources: [sw/device/silicon_creator/rom/rom_epmp_init.S:1-120](), [sw/device/silicon_creator/rom/rom.c:587-630]()

---

## Bootstrap Mode

SPI bootstrap is controlled by OTP configuration (`OWNER_SW_CFG_ROM_BOOTSTRAP_DIS`) and sampled GPIO strap pins. When active, `bootstrap.c` programs incoming binary images over SPI directly into flash memory [sw/device/silicon_creator/rom/bootstrap.c:1-57]().

Sources: [sw/device/silicon_creator/rom/bootstrap.c:1-57](), [sw/device/silicon_creator/rom/rom.c:796-816]()

---

## Test ROM

Simulation and verification targets use `test_rom` (`sw/device/lib/testing/test_rom/test_rom.c`), which bypasses signature verification and initializes the test framework directly [sw/device/lib/testing/test_rom/test_rom.c:106-200]().

Sources: [sw/device/lib/testing/test_rom/BUILD:30-266](), [sw/device/lib/testing/test_rom/test_rom.c:1-200]()

---

## Code Entity Map

**Figure 4 — Mapping system modules and source files in the ROM architecture**

```mermaid
graph TD
    subgraph "Assembly Entry"
        rss["sw/device/silicon_creator/rom/rom_start.S\n_rom_start_boot"]
        epmpasm["sw/device/silicon_creator/rom/rom_epmp_init.S\nrom_epmp_init"]
    end

    subgraph "C Core Logic"
        romc["sw/device/silicon_creator/rom/rom.c\nrom_main()\nrom_init()\nrom_verify()\nrom_boot()"]
        romstate["sw/device/silicon_creator/rom/rom_state.c\nrom_state_fsm_walk()"]
        epmpc["sw/device/silicon_creator/rom/rom_epmp.c\nrom_epmp_unlock_rom_ext_rx()"]
    end

    subgraph "Crypto & Sigverify"
        sigverify["sw/device/silicon_creator/lib/sigverify/sigverify.c\nsigverify_ecdsa_p256_verify()\nsigverify_spx_verify()"]
        otpkeys["sw/device/silicon_creator/rom/sigverify_otp_keys.c\nsigverify_otp_keys_init()"]
    end

    rss --> romc
    rss --> epmpasm
    romc --> romstate
    romc --> epmpc
    romc --> sigverify
    sigverify --> otpkeys
```

Sources: [sw/device/silicon_creator/rom/BUILD:112-200](), [sw/device/silicon_creator/rom/rom.c:1-55]()

---

## Build Targets

Production ROM builds under `//sw/device/silicon_creator/rom:mask_rom` with optimizations (`minsize`, `lto`). Test ROM builds under `//sw/device/lib/testing/test_rom:test_rom` [sw/device/silicon_creator/rom/BUILD:215-264](), [sw/device/lib/testing/test_rom/BUILD:30-88]().

Sources: [sw/device/silicon_creator/rom/BUILD:215-264](), [sw/device/lib/testing/test_rom/BUILD:30-88]()

---

