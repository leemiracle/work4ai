<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page AES Accelerator · fetched 2026-11-19 -->

# AES Accelerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/aes/README.md](hw/ip/aes/README.md)
- [hw/ip/aes/aes.core](hw/ip/aes/aes.core)
- [hw/ip/aes/data/aes.hjson](hw/ip/aes/data/aes.hjson)
- [hw/ip/aes/data/aes_sec_cm_testplan.hjson](hw/ip/aes/data/aes_sec_cm_testplan.hjson)
- [hw/ip/aes/data/aes_testplan.hjson](hw/ip/aes/data/aes_testplan.hjson)
- [hw/ip/aes/doc/aes_block_diagram.svg](hw/ip/aes/doc/aes_block_diagram.svg)
- [hw/ip/aes/doc/ghash_masked_algorithm.svg](hw/ip/aes/doc/ghash_masked_algorithm.svg)
- [hw/ip/aes/doc/ghash_masked_block_diagram.svg](hw/ip/aes/doc/ghash_masked_block_diagram.svg)
- [hw/ip/aes/doc/interfaces.md](hw/ip/aes/doc/interfaces.md)
- [hw/ip/aes/doc/programmers_guide.md](hw/ip/aes/doc/programmers_guide.md)
- [hw/ip/aes/doc/registers.md](hw/ip/aes/doc/registers.md)
- [hw/ip/aes/doc/theory_of_operation.md](hw/ip/aes/doc/theory_of_operation.md)
- [hw/ip/aes/dv/aes_base_sim_cfg.hjson](hw/ip/aes/dv/aes_base_sim_cfg.hjson)
- [hw/ip/aes/dv/aes_gcm_masked_sim_cfg.hjson](hw/ip/aes/dv/aes_gcm_masked_sim_cfg.hjson)
- [hw/ip/aes/dv/aes_gcm_tests.hjson](hw/ip/aes/dv/aes_gcm_tests.hjson)
- [hw/ip/aes/dv/aes_gcm_unmasked_sim_cfg.hjson](hw/ip/aes/dv/aes_gcm_unmasked_sim_cfg.hjson)
- [hw/ip/aes/dv/aes_model_dpi/aes_model_dpi.c](hw/ip/aes/dv/aes_model_dpi/aes_model_dpi.c)
- [hw/ip/aes/dv/aes_model_dpi/aes_model_dpi.h](hw/ip/aes/dv/aes_model_dpi/aes_model_dpi.h)
- [hw/ip/aes/dv/aes_model_dpi/aes_model_dpi_pkg.sv](hw/ip/aes/dv/aes_model_dpi/aes_model_dpi_pkg.sv)
- [hw/ip/aes/dv/cov/aes_cov_if.sv](hw/ip/aes/dv/cov/aes_cov_if.sv)
- [hw/ip/aes/dv/env/aes_env.core](hw/ip/aes/dv/env/aes_env.core)
- [hw/ip/aes/dv/env/aes_env.sv](hw/ip/aes/dv/env/aes_env.sv)
- [hw/ip/aes/dv/env/aes_env_cfg.sv](hw/ip/aes/dv/env/aes_env_cfg.sv)
- [hw/ip/aes/dv/env/aes_env_pkg.sv](hw/ip/aes/dv/env/aes_env_pkg.sv)
- [hw/ip/aes/dv/env/aes_message_item.sv](hw/ip/aes/dv/env/aes_message_item.sv)
- [hw/ip/aes/dv/env/aes_ral_extension.svh](hw/ip/aes/dv/env/aes_ral_extension.svh)
- [hw/ip/aes/dv/env/aes_scoreboard.sv](hw/ip/aes/dv/env/aes_scoreboard.sv)
- [hw/ip/aes/dv/env/aes_seq_item.sv](hw/ip/aes/dv/env/aes_seq_item.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_alert_reset_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_alert_reset_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_base_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_base_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_gcm_save_restore_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_gcm_save_restore_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_ghash_fi_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_ghash_fi_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_nist_vectors_gcm_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_nist_vectors_gcm_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_nist_vectors_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_nist_vectors_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_readability_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_readability_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_reseed_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_reseed_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_vseq_list.sv](hw/ip/aes/dv/env/seq_lib/aes_vseq_list.sv)
- [hw/ip/aes/dv/err_injection_if/fi_ghash_if.sv](hw/ip/aes/dv/err_injection_if/fi_ghash_if.sv)
- [hw/ip/aes/dv/tb/tb.sv](hw/ip/aes/dv/tb/tb.sv)
- [hw/ip/aes/dv/tests/aes_gcm_save_restore_test.sv](hw/ip/aes/dv/tests/aes_gcm_save_restore_test.sv)
- [hw/ip/aes/dv/tests/aes_ghash_fi_test.sv](hw/ip/aes/dv/tests/aes_ghash_fi_test.sv)
- [hw/ip/aes/dv/tests/aes_test.core](hw/ip/aes/dv/tests/aes_test.core)
- [hw/ip/aes/dv/tests/aes_test_pkg.sv](hw/ip/aes/dv/tests/aes_test_pkg.sv)
- [hw/ip/aes/lint/aes.waiver](hw/ip/aes/lint/aes.waiver)
- [hw/ip/aes/rtl/aes.sv](hw/ip/aes/rtl/aes.sv)
- [hw/ip/aes/rtl/aes_cipher_control_fsm.sv](hw/ip/aes/rtl/aes_cipher_control_fsm.sv)
- [hw/ip/aes/rtl/aes_control.sv](hw/ip/aes/rtl/aes_control.sv)
- [hw/ip/aes/rtl/aes_control_fsm.sv](hw/ip/aes/rtl/aes_control_fsm.sv)
- [hw/ip/aes/rtl/aes_control_fsm_n.sv](hw/ip/aes/rtl/aes_control_fsm_n.sv)
- [hw/ip/aes/rtl/aes_control_fsm_p.sv](hw/ip/aes/rtl/aes_control_fsm_p.sv)
- [hw/ip/aes/rtl/aes_core.sv](hw/ip/aes/rtl/aes_core.sv)
- [hw/ip/aes/rtl/aes_ctrl_gcm_reg_shadowed.sv](hw/ip/aes/rtl/aes_ctrl_gcm_reg_shadowed.sv)
- [hw/ip/aes/rtl/aes_ghash.sv](hw/ip/aes/rtl/aes_ghash.sv)
- [hw/ip/aes/rtl/aes_pkg.sv](hw/ip/aes/rtl/aes_pkg.sv)
- [hw/ip/aes/rtl/aes_reg_pkg.sv](hw/ip/aes/rtl/aes_reg_pkg.sv)
- [hw/ip/aes/rtl/aes_reg_top.sv](hw/ip/aes/rtl/aes_reg_top.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/rtl/flash_phy_scramble.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/rtl/flash_phy_scramble.sv)
- [sw/device/lib/dif/dif_aes.c](sw/device/lib/dif/dif_aes.c)
- [sw/device/lib/dif/dif_aes.h](sw/device/lib/dif/dif_aes.h)
- [sw/device/tests/aes_gcm_test.c](sw/device/tests/aes_gcm_test.c)

</details>



## Purpose and Scope

The Advanced Encryption Standard (AES) Accelerator is a hardware IP block providing symmetric encryption and decryption services across OpenTitan chip designs (such as Earl Grey and Darjeeling). It supports AES-128, AES-192, and AES-256 block cipher operations in Electronic Codebook (ECB), Cipher Block Chaining (CBC), Cipher Feedback (CFB), Output Feedback (OFB), Counter (CTR), and Galois/Counter Mode (GCM). 

This wiki page covers the internal architecture of `aes_core`, dual-redundant control FSMs (`aes_control_fsm_p.sv` and `aes_control_fsm_n.sv`), the GHASH unit for AES-GCM (`hw/ip/aes/rtl/aes_ghash.sv`), domain-oriented masking and PRNG reseeding mechanisms, register interfaces (`hw/ip/aes/data/aes.hjson`), Device Interface Functions (DIF), and the UVM verification environment including NIST vector test sequences (`hw/ip/aes/dv/env/seq_lib/aes_nist_vectors_gcm_vseq.sv`).

Sources: [hw/ip/aes/data/aes.hjson:7-16](), [hw/ip/aes/rtl/aes_core.sv:9-58]()

---

## 1. Hardware Architecture and Data Flow

The AES accelerator top-level module (`aes.sv`) instantiates the primary cryptographic engine `aes_core`, which manages register inputs, key scheduling, cipher transformations, and feedback modes.

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space: AES Top-Level Architecture"
        TLUL["TL-UL Bus Interface"] --> REG["aes_reg_top.sv"]
        REG --> CORE["aes_core.sv"]
        CORE --> CTRL["aes_control.sv"]
        CTRL --> FSM_P["aes_control_fsm_p.sv"]
        CTRL --> FSM_N["aes_control_fsm_n.sv"]
        CORE --> CIPH["aes_cipher_core.sv"]
        CORE --> GHASH["aes_ghash.sv"]
        CORE --> PRNG["Clearing/Masking LFSRs"]
    end
```

### Key Submodules and Data Paths
* **`aes_core.sv`**: Coordinates the data inputs (`data_in`), key registers (`key_init`), and initialization vectors (`iv`), applying multiplexers to feed either the cipher core or the GHASH unit [hw/ip/aes/rtl/aes_core.sv:95-137]().
* **`aes_control.sv`**: Manages the handshake between the register file write/read enables and the execution state machines.
* **`aes_cipher_core.sv`**: Executes the round-based AES transformations (SubBytes, ShiftRows, MixColumns, AddRoundKey) utilizing domain-oriented masking when enabled.

Sources: [hw/ip/aes/rtl/aes_core.sv:9-58](), [hw/ip/aes/rtl/aes_control.sv:11-133]()

---

## 2. Control FSMs and Fault Countermeasures

To deter fault injection (FI) attacks targeting the control flow, the AES control engine utilizes redundant state machines: a positive logic FSM (`aes_control_fsm_p.sv`) and a negative logic FSM (`aes_control_fsm_n.sv`).

```mermaid
graph TD
    subgraph "Control Path Redundancy"
        TRIG["Manual/Auto Start Trigger"] --> CTRL_TOP["aes_control.sv"]
        CTRL_TOP --> FSMP["aes_control_fsm_p.sv"]
        CTRL_TOP --> FSMN["aes_control_fsm_n.sv"]
        FSMP --> CMP["State Mismatch Detector"]
        FSMN --> CMP
        CMP -->|Mismatch Detected| ALERT["Fatal Alert (alert_fatal_o)"]
    end
```

* **Redundant Encoding**: The positive and negative FSMs evaluate control state transitions in complementary logic domains, ensuring that single-event upsets (SEUs) or transient laser faults causing divergence are immediately caught by mismatch detectors.
* **Alert Generation**: Any discrepancy between `aes_control_fsm_p` and `aes_control_fsm_n` triggers a fatal fault condition, asserting `alert_fatal_o` and transitioning the core into a locked/cleared error state [hw/ip/aes/rtl/aes_core.sv:51-54]().

Sources: [hw/ip/aes/rtl/aes_control.sv:11-49](), [hw/ip/aes/rtl/aes_core.sv:51-54]()

---

## 3. GHASH Unit and GCM Support

When `AESGCMEnable` is active, `aes_ghash.sv` implements the GHASH function required for Galois/Counter Mode (GCM) authentication [hw/ip/aes/rtl/aes_ghash.sv:5-124].

```mermaid
graph TD
    subgraph "GHASH Data Flow"
        AAD["Additional Authenticated Data (AAD)"] --> GHASH_CORE["aes_ghash.sv"]
        CT["Ciphertext Blocks"] --> GHASH_CORE
        SUBKEY["Hash Subkey (H)"] --> GHASH_CORE
        GHASH_CORE --> MULT["GF(2^128) Multiplier"]
        MULT --> TAG["Authentication Tag Output"]
    end
```

### Implementation Details
* **Data Representation**: Unlike the 4-dimensional array format used by `aes_cipher_core`, `aes_ghash` uses 128-bit bit strings mapped according to NIST SP 800-38D [hw/ip/aes/rtl/aes_ghash.sv:34-80].
* **Phases**: Operates across defined GCM phases managed by `ctrl_gcm_shadowed`: `GCM_INIT`, `GCM_RESTORE`, `GCM_AAD`, `GCM_TEXT`, `GCM_SAVE`, and `GCM_TAG` [hw/ip/aes/dv/env/aes_scoreboard.sv:106-125]().

Sources: [hw/ip/aes/rtl/aes_ghash.sv:5-124](), [hw/ip/aes/dv/env/aes_scoreboard.sv:106-167]()

---

## 4. Masking, PRNG, and Reseeding Mechanisms

To mitigate Side-Channel Analysis (SCA), the AES Accelerator implements first-order domain-oriented masking (DOM) across both the cipher core and the GHASH unit.

* **Masking Parameter (`SecMasking`)**: Controlled via Verilog parameters (`SecMasking = 1`), where data is split into two shares (masked data share and mask share) [hw/ip/aes/data/aes.hjson:82-91]().
* **PRNG Reseeding**: Internal LFSR-based PRNGs (`entropy_clearing_req_o`, `entropy_masking_req_o`) periodically request fresh entropy from the EDN/CSRNG infrastructure to update masking states and clear sensitive registers [hw/ip/aes/rtl/aes_core.sv:34-41]().
* **Key-Touch Reseeding**: Writing to key registers or triggering sideload operations can automatically force a PRNG reseed if `KEY_TOUCH_FORCES_RESEED` is enabled [hw/ip/aes/dv/env/seq_lib/aes_reseed_vseq.sv:103-121]().

Sources: [hw/ip/aes/data/aes.hjson:82-132](), [hw/ip/aes/rtl/aes_core.sv:34-41](), [hw/ip/aes/dv/env/seq_lib/aes_reseed_vseq.sv:76-121]()

---

## 5. Register Interface

The register block is specified in `hw/ip/aes/data/aes.hjson` and autogenerated via `regtool`. Key register windows include:

| Register Name | Offset | Description |
| :--- | :--- | :--- |
| `CTRL_SHADOWED` | `0x0` | Main control register (Operation, Mode, Key Length, Sideload, PRNG Reseeding Rate) [hw/ip/aes/dv/env/aes_scoreboard.sv:75-97]() |
| `CTRL_GCM_SHADOWED` | `0x4` | GCM control register (Phase and valid byte counts) [hw/ip/aes/dv/env/aes_scoreboard.sv:106-117]() |
| `STATUS` | `0x8` | Status register (Idle, Stall, Output Valid, Input Ready, Alert flags) [hw/ip/aes/dv/env/aes_scoreboard.sv:109-116]() |
| `TRIGGER` | `0xc` | Trigger register (Start, Clear, Reseed commands) [hw/ip/aes/dv/env/aes_base_vseq.sv:120-146]() |
| `KEY_SHARE0_0` to `7` | `0x10+` | Initial key storage (Share 0) |
| `KEY_SHARE1_0` to `7` | `0x30+` | Initial key storage (Share 1 - Mask) |
| `IV_0` to `3` | `0x50+` | Initialization vector registers |
| `DATA_IN_0` to `3` | `0x60+` | Plaintext/Ciphertext input data registers |
| `DATA_OUT_0` to `3` | `0x70+` | Plaintext/Ciphertext output data registers |

Sources: [hw/ip/aes/data/aes.hjson](), [hw/ip/aes/dv/env/aes_scoreboard.sv:75-116](), [hw/ip/aes/dv/env/seq_lib/aes_base_vseq.sv:120-146]()

---

## 6. Device Interface Functions (DIF)

Software interaction with the AES accelerator is mediated by the DIF library located in `sw/device/lib/dif/dif_aes.c` and `dif_aes.h`.

* **Initialization**: `dif_aes_init()` binds the MMIO base address to a `dif_aes_t` handle.
* **Configuration**: Functions like `dif_aes_configure()` write operational modes, key lengths, and sideload preferences to `CTRL_SHADOWED`.
* **Data Transfer**: Polling or interrupt-driven APIs (`dif_aes_start_encrypt()`, `dif_aes_write()`, `dif_aes_read()`) manage block streaming into `DATA_IN` and out of `DATA_OUT`.

Sources: [hw/ip/aes/data/aes.hjson:24](), [sw/device/lib/dif/dif_aes.c](), [sw/device/lib/dif/dif_aes.h]()

---

## 7. UVM Verification Environment and NIST Vector Sequences

The AES DV environment (`hw/ip/aes/dv/`) verifies functional correctness, fault injection resistance, and compliance with cryptographic standards.

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space: UVM Verification Architecture"
        ENV["aes_env.sv"] --> VSEQ["aes_base_vseq.sv"]
        VSEQ --> V_NIST["aes_nist_vectors_vseq.sv"]
        VSEQ --> V_GCM["aes_nist_vectors_gcm_vseq.sv"]
        VSEQ --> V_RESEED["aes_reseed_vseq.sv"]
        ENV --> SCB["aes_scoreboard.sv"]
        SCB --> DPI["aes_model_dpi.c"]
    end
```

### Key Verification Components
* **`aes_scoreboard.sv`**: Intercepts TL-UL transactions, tracks expected cipher outputs via DPI calls to golden models (`aes_model_dpi.c`), and verifies state transitions and alert handling [hw/ip/aes/dv/env/aes_scoreboard.sv:8-40]().
* **`aes_nist_vectors_gcm_vseq.sv`**: Automatically loads official NIST GCM test vectors, configures the GCM phases (`GCM_INIT`, `GCM_AAD`, `GCM_TEXT`, `GCM_TAG`), streams AAD and plaintext blocks, and verifies both ciphertext output and authentication tags against expected vectors [hw/ip/aes/dv/env/seq_lib/aes_nist_vectors_gcm_vseq.sv:10-160]().
* **`aes_reseed_vseq.sv`**: Validates PRNG reseeding behavior, monitoring `entropy_clearing_req` and `entropy_masking_req` handshakes [hw/ip/aes/dv/env/seq_lib/aes_reseed_vseq.sv:7-87]().

Sources: [hw/ip/aes/dv/env/aes_env.core](), [hw/ip/aes/dv/env/aes_scoreboard.sv:8-40](), [hw/ip/aes/dv/env/seq_lib/aes_nist_vectors_gcm_vseq.sv:10-160](), [hw/ip/aes/dv/env/seq_lib/aes_reseed_vseq.sv:7-87]()

---

