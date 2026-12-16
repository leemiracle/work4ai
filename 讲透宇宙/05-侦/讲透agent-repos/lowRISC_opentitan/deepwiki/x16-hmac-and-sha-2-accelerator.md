<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page HMAC and SHA-2 Accelerator · fetched 2026-11-19 -->

# HMAC and SHA-2 Accelerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/hmac/README.md](hw/ip/hmac/README.md)
- [hw/ip/hmac/data/hmac.hjson](hw/ip/hmac/data/hmac.hjson)
- [hw/ip/hmac/data/hmac_sec_cm_testplan.hjson](hw/ip/hmac/data/hmac_sec_cm_testplan.hjson)
- [hw/ip/hmac/data/hmac_testplan.hjson](hw/ip/hmac/data/hmac_testplan.hjson)
- [hw/ip/hmac/doc/checklist.md](hw/ip/hmac/doc/checklist.md)
- [hw/ip/hmac/doc/interfaces.md](hw/ip/hmac/doc/interfaces.md)
- [hw/ip/hmac/doc/programmers_guide.md](hw/ip/hmac/doc/programmers_guide.md)
- [hw/ip/hmac/doc/registers.md](hw/ip/hmac/doc/registers.md)
- [hw/ip/hmac/doc/theory_of_operation.md](hw/ip/hmac/doc/theory_of_operation.md)
- [hw/ip/hmac/dv/cryptoc_dpi/README.md](hw/ip/hmac/dv/cryptoc_dpi/README.md)
- [hw/ip/hmac/dv/env/hmac_env.core](hw/ip/hmac/dv/env/hmac_env.core)
- [hw/ip/hmac/dv/env/hmac_env.sv](hw/ip/hmac/dv/env/hmac_env.sv)
- [hw/ip/hmac/dv/env/hmac_env_cfg.sv](hw/ip/hmac/dv/env/hmac_env_cfg.sv)
- [hw/ip/hmac/dv/env/hmac_env_cov.sv](hw/ip/hmac/dv/env/hmac_env_cov.sv)
- [hw/ip/hmac/dv/env/hmac_env_pkg.sv](hw/ip/hmac/dv/env/hmac_env_pkg.sv)
- [hw/ip/hmac/dv/env/hmac_scoreboard.sv](hw/ip/hmac/dv/env/hmac_scoreboard.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_back_pressure_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_back_pressure_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_base_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_base_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_burst_wr_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_burst_wr_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_common_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_common_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_datapath_stress_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_datapath_stress_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_directed_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_directed_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_error_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_error_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_long_msg_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_long_msg_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_smoke_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_smoke_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_stress_all_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_stress_all_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_stress_reset_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_stress_reset_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_test_vectors_hmac_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_test_vectors_hmac_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_test_vectors_sha_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_test_vectors_sha_vseq.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_vseq_list.sv](hw/ip/hmac/dv/env/seq_lib/hmac_vseq_list.sv)
- [hw/ip/hmac/dv/env/seq_lib/hmac_wipe_secret_vseq.sv](hw/ip/hmac/dv/env/seq_lib/hmac_wipe_secret_vseq.sv)
- [hw/ip/hmac/dv/hmac_sim_cfg.hjson](hw/ip/hmac/dv/hmac_sim_cfg.hjson)
- [hw/ip/hmac/dv/tb/tb.sv](hw/ip/hmac/dv/tb/tb.sv)
- [hw/ip/hmac/dv/tests/hmac_base_test.sv](hw/ip/hmac/dv/tests/hmac_base_test.sv)
- [hw/ip/hmac/hmac.core](hw/ip/hmac/hmac.core)
- [hw/ip/hmac/rtl/hmac.sv](hw/ip/hmac/rtl/hmac.sv)
- [hw/ip/hmac/rtl/hmac_core.sv](hw/ip/hmac/rtl/hmac_core.sv)
- [hw/ip/prim/rtl/prim_sha2.sv](hw/ip/prim/rtl/prim_sha2.sv)
- [hw/ip/prim/rtl/prim_sha2_pad.sv](hw/ip/prim/rtl/prim_sha2_pad.sv)

</details>



## Purpose and Scope

This page covers the `hmac` hardware IP block: its RTL structure, supported algorithms, operating modes, message FIFO, context-switching (Save and Restore), the `wipe_secret` facility, register interface, error handling, and UVM verification environment.

This IP is **not hardened** against side-channel analysis (SCA) or fault injection (FI). For hardened MAC operations, use the KMAC accelerator. The software cryptographic driver that programs this block is described in [Cryptographic Drivers and Symmetric Primitives](#4.2.1).

Sources: [hw/ip/hmac/data/hmac.hjson:7-14](), [hw/ip/hmac/README.md:35-37]()

---

## Overview

The HMAC/SHA-2 accelerator supports two modes:

- **SHA-only**: Unkeyed SHA-2 256, SHA-2 384, or SHA-2 512 hashing (NIST FIPS 180-4).
- **HMAC**: Keyed-hash MAC using SHA-2 256/384/512 (NIST FIPS 198-1).

Supported HMAC key lengths: 128, 256, 384, 512 bits (any digest size); 1024 bits (SHA-2 384/512 only). Keys can also be sideloaded directly from the key manager (`keymgr_dpe`).

The IP exposes a TL-UL register interface for configuration and control, and a dedicated 4 KiB memory window (`MSG_FIFO`) for streaming input data.

Sources: [hw/ip/hmac/data/hmac.hjson:7-14](), [hw/ip/hmac/data/hmac.hjson:103-152]()

---

## RTL Structure

The top-level SystemVerilog module is `hmac`, defined in [hw/ip/hmac/rtl/hmac.sv](). It imports `prim_sha2_pkg` and `hmac_reg_pkg` for type definitions.

### Module Hierarchy Diagram

```mermaid
graph TB
    hmac["hmac(hmac.sv)"]
    u_reg["hmac_reg_top(hmac_reg_top.sv)"]
    u_hmac["hmac_core(hmac_core.sv)"]
    u_prim_sha2_512["prim_sha2_32(prim_sha2_32.sv)"]
    u_msg_fifo["prim_fifo_sync"]
    u_tlul_adapter["tlul_adapter_sram"]
    u_packer["prim_packer"]
    sha2_pad["prim_sha2_pad(prim_sha2_pad.sv)"]
    sha2_engine["prim_sha2(prim_sha2.sv)"]

    hmac --> u_reg
    hmac --> u_hmac
    hmac --> u_prim_sha2_512
    hmac --> u_msg_fifo
    hmac --> u_tlul_adapter
    hmac --> u_packer
    u_prim_sha2_512 --> sha2_pad
    u_prim_sha2_512 --> sha2_engine
```

Sources: [hw/ip/hmac/rtl/hmac.sv:9-31](), [hw/ip/prim/rtl/prim_sha2.sv:9-49](), [hw/ip/prim/rtl/prim_sha2_pad.sv:1-35]()

### Sub-module Roles

| Instance / Module | File | Role |
|---|---|---|
| `hmac_reg_top` | `hmac_reg_top.sv` | Auto-generated register file; connects TL-UL bus to `reg2hw`/`hw2reg` structs. |
| `hmac_core` | `hmac_core.sv` | HMAC-specific orchestration: i_pad/o_pad injection, two-round HMAC FSM. |
| `prim_sha2_32` | `prim_sha2_32.sv` | Accumulates 32-bit words into 64-bit words; wraps `prim_sha2_pad` and `prim_sha2`. |
| `prim_sha2_pad` | `prim_sha2_pad.sv` | NIST SHA-2 padding: appends `0x80`, zero fill, message-length suffix. |
| `prim_sha2` | `prim_sha2.sv` | Core compression engine; multimode (SHA-2 256/384/512) when `MultimodeEn=1`. |
| `u_msg_fifo` | — | 32-entry message FIFO bridging software writes to the SHA engine. |
| `u_packer` | — | Handles sub-word and unaligned writes, packing them to 32-bit words. |

Sources: [hw/ip/hmac/rtl/hmac.sv:557-685](), [hw/ip/hmac/rtl/hmac_core.sv:9-48](), [hw/ip/prim/rtl/prim_sha2.sv:86-172]()

---

## Data Path

### Data Flow Diagram

```mermaid
flowchart LR
    SWWRITE["SWWRITE(MSG_FIFO)"]
    adapter["tlul_adapter_sram"]
    packer["prim_packer"]
    msgfifo["prim_fifo_sync"]
    hmaccore["hmac_core(hmac_core.sv)"]
    sha32["prim_sha2_32"]
    sha_pad["prim_sha2_pad"]
    sha_engine["prim_sha2"]
    digest_regs["DIGEST_0_15_CSRs"]

    SWWRITE --> adapter
    adapter --> packer
    packer --> msgfifo
    msgfifo -->|"fifo_rdata"| hmaccore
    digest_regs -->|"hmac_fifo_wsel=1"| msgfifo
    hmaccore -->|"shaf_rdata"| sha32
    sha32 --> sha_pad
    sha_pad --> sha_engine
    sha_engine -->|"digest_o"| digest_regs
```

Sources: [hw/ip/hmac/rtl/hmac.sv:529-685](), [hw/ip/hmac/rtl/hmac_core.sv:191-210](), [hw/ip/hmac/rtl/hmac_core.sv:38-41]()

Key control signals in `hmac.sv`:
- `msg_allowed`: set by `hash_start_or_continue`, cleared by `packer_flush_done`. Blocks `MSG_FIFO` writes until a hash is active. [hw/ip/hmac/rtl/hmac.sv:126-127]()
- `cfg_block`: set by `hash_start_or_continue`, cleared by `reg_hash_done || reg_hash_stop`. Prevents `CFG`/`KEY` register changes while hashing. [hw/ip/hmac/rtl/hmac.sv:125]()
- `hmac_fifo_wsel` (from `hmac_core`): when `1`, selects digest register content as the FIFO write source, enabling the outer-round HMAC feed. [hw/ip/hmac/rtl/hmac_core.sv:38]()

---

## Algorithm Configuration and Sideloading

The `CFG.digest_size` field is a 4-bit one-hot encoding and `CFG.key_length` is a 6-bit one-hot encoding.

| `digest_size` | Encoding | Block Size | Rounds | Digest Bits |
|---|---|---|---|---|
| `SHA2_256` | `4'b0001` | 512 bits | 64 | 256 |
| `SHA2_384` | `4'b0010` | 1024 bits | 80 | 384 |
| `SHA2_512` | `4'b0100` | 1024 bits | 80 | 512 |
| `SHA2_None` | `4'b1000` | — | — | blocked |

| `key_length` | Encoding | Notes |
|---|---|---|
| `Key_128` | `6'b00_0001` | Allowed with any digest size |
| `Key_256` | `6'b00_0010` | Allowed with any digest size |
| `Key_384` | `6'b00_0100` | Allowed with any digest size |
| `Key_512` | `6'b00_1000` | Allowed with any digest size |
| `Key_1024` | `6'b01_0000` | SHA-2 384/512 only; **blocked** for SHA-2 256 |
| `Key_None` | `6'b10_0000` | Blocks HMAC start |

Additionally, setting `CFG.sideload` instructs the IP to consume secret keys directly from `keymgr_key_i` sourced by the key manager (`keymgr_dpe`), bypassing software-written key registers (`KEY_0..31`).

Sources: [hw/ip/hmac/data/hmac.hjson:169-172](), [hw/ip/hmac/data/hmac.hjson:241-337](), [hw/ip/hmac/rtl/hmac.sv:285-323](), [hw/ip/hmac/doc/programmers_guide.md:74-94]()

---

## Operating Modes

### SHA-only Mode (`hmac_en = 0`)

`hmac_core` bypasses its internal state machine: it forwards FIFO data directly to `prim_sha2_32`, and the command signals pass through unmodified.

```sv
assign sha_hash_start_o    = (hmac_en_i) ? hash_start    : reg_hash_start_i;
assign sha_hash_process_o  = (hmac_en_i) ? reg_hash_process_i | hash_process : reg_hash_process_i;
assign hash_done_o         = (hmac_en_i) ? hmac_hash_done                    : sha_hash_done_i;
```

Sources: [hw/ip/hmac/rtl/hmac_core.sv:122-126]()

### HMAC Mode (`hmac_en = 1`)

HMAC computes `SHA-2(o_pad || SHA-2(i_pad || message))`. The `hmac_core` state machine orchestrates two SHA-2 rounds.

### HMAC Core State Machine Diagram

```mermaid
flowchart TD
    StIdle["StIdle"]
    StIPad["StIPad: stream i_pad block to SHA"]
    StMsg["StMsg: stream message from MSG_FIFO"]
    StPushToMsgFifo["StPushToMsgFifo: write inner digest words back to MSG_FIFO"]
    StWaitResp["StWaitResp: wait for inner sha_hash_done"]
    StOPad["StOPad: stream o_pad block to SHA"]
    StDone["StDone: assert hmac_hash_done"]

    StIdle -->|"hmac_en && reg_hash_start"| StIPad
    StIPad -->|"txcnt_eq_blksz"| StMsg
    StMsg -->|"reg_hash_process_flag && sha_hash_done"| StPushToMsgFifo
    StPushToMsgFifo -->|"all digest words written"| StWaitResp
    StWaitResp -->|"sha_hash_done"| StOPad
    StOPad -->|"txcnt_eq_blksz"| StDone
    StDone -->|"always"| StIdle
```

Sources: [hw/ip/hmac/rtl/hmac_core.sv:105-115](), [hw/ip/hmac/rtl/hmac_core.sv:316-420]()

The `i_pad` and `o_pad` values are derived from the secret key XOR'd with `0x36` and `0x5c` byte patterns respectively. Assignments are handled for all key lengths in [hw/ip/hmac/rtl/hmac_core.sv:132-189]().

---

## Context Switching (Save and Restore)

Context switching allows time-multiplexed hashing across multiple message streams. Switches may only occur at **complete block boundaries** (512-bit for SHA-2 256; 1024-bit for SHA-2 384/512).

### Save and Restore Sequence Diagram

```mermaid
sequenceDiagram
    participant SW as "Software"
    participant HMAC as "HMAC(hmac.sv)"

    SW->>HMAC: "Write CMD.hash_stop"
    HMAC-->>SW: "Interrupt hmac_done (block boundary reached)"
    SW->>HMAC: "Read DIGEST_0..15 (save current digest)"
    SW->>HMAC: "Read MSG_LENGTH_LOWER / MSG_LENGTH_UPPER"
    SW->>HMAC: "Write CFG.sha_en = 0 (unlock DIGEST and MSG_LENGTH)"
    SW->>HMAC: "Write DIGEST_0..15 (restore target context)"
    SW->>HMAC: "Write MSG_LENGTH_LOWER / MSG_LENGTH_UPPER"
    SW->>HMAC: "Write CFG (restore target CFG)"
    SW->>HMAC: "Write KEY_0..N (restore key if HMAC mode)"
    SW->>HMAC: "Write CFG.sha_en = 1"
    SW->>HMAC: "Write CMD.hash_continue"
```

Sources: [hw/ip/hmac/doc/programmers_guide.md:83-130](), [hw/ip/hmac/dv/env/seq_lib/hmac_base_vseq.sv:94-98]()

The UVM base sequence `hmac_base_vseq` models SAR scenarios including `sar_stop_and_continue`, `sar_same_context`, and `sar_different_context`. [hw/ip/hmac/dv/env/seq_lib/hmac_base_vseq.sv:94-98]()

---

## wipe_secret

Writing any 32-bit value to `WIPE_SECRET` overwrites the following internal registers with the written value replicated across their full width:

- Secret key (`secret_key`, 1024 bits) [hw/ip/hmac/rtl/hmac.sv:205-206]()
- SHA-2 working variables (`hash_q`) [hw/ip/prim/rtl/prim_sha2.sv:126-127]()
- Message scheduling array (`w_q`) [hw/ip/prim/rtl/prim_sha2.sv:95-96]()
- Digest registers (`digest_q`) [hw/ip/prim/rtl/prim_sha2.sv:149-150]()

Sources: [hw/ip/hmac/README.md:59-62](), [hw/ip/hmac/rtl/hmac.sv:205-206]()

---

## Register Interface

The block address space is 13-bit wide. The `MSG_FIFO` window at offset `0x1000` occupies 4 KiB.

| Register | Offset | Access | Description |
|---|---|---|---|
| `INTR_STATE` | `0x000` | RW1C | Interrupt state: `hmac_done`, `fifo_empty`, `hmac_err`. |
| `CFG` | `0x010` | RW | `hmac_en`, `sha_en`, `endian_swap`, `digest_swap`, `key_swap`, `digest_size`, `key_length`. |
| `CMD` | `0x014` | W1 | `hash_start`, `hash_process`, `hash_stop`, `hash_continue`. |
| `STATUS` | `0x018` | RO | `hmac_idle`, `fifo_empty`, `fifo_full`, `fifo_depth[5:0]`. |
| `ERR_CODE` | `0x01c` | RO | Latched error code. |
| `WIPE_SECRET` | `0x020` | WO | Secret wipe value. |
| `KEY_0..31` | `0x024..0x0a0` | WO | 32 × 32-bit secret key. |
| `DIGEST_0..15` | `0x0a4..0x0e0` | RW* | 16 × 32-bit digest output. |
| `MSG_LENGTH_LOWER` | `0x0e4` | RW* | Message length bits [31:0]. |
| `MSG_FIFO` | `0x1000` | WO | 4096-byte write-only message window. |

\* Writable only when `STATUS.hmac_idle = 1`.

Sources: [hw/ip/hmac/doc/registers.md:6-60](), [hw/ip/hmac/data/hmac.hjson:173-520]()

---

## UVM Verification Environment

### Verification Component Map Diagram

```mermaid
graph TB
    hmac_base_test["hmac_base_test(hmac_base_test.sv)"]
    hmac_env["hmac_env(hmac_env.sv)"]
    hmac_env_cfg["hmac_env_cfg(hmac_env_cfg.sv)"]
    hmac_scoreboard["hmac_scoreboard(hmac_scoreboard.sv)"]
    hmac_env_cov["hmac_env_cov(hmac_env_cov.sv)"]
    hmac_base_vseq["hmac_base_vseq(hmac_base_vseq.sv)"]

    hmac_base_test --> hmac_env
    hmac_env --> hmac_env_cfg
    hmac_env --> hmac_scoreboard
    hmac_env --> hmac_env_cov
    hmac_env --> hmac_base_vseq
```

Sources: [hw/ip/hmac/dv/env/hmac_scoreboard.sv:5-8](), [hw/ip/hmac/dv/env/hmac_env_cov.sv:47-48](), [hw/ip/hmac/dv/env/seq_lib/hmac_base_vseq.sv:5-9]()

### Key Environment Classes

| Class | Responsibility |
|---|---|
| `hmac_scoreboard` | Processes TL-UL transactions, calls `predict_digest` via DPI, and checks `exp_digest` against read-back values. [hw/ip/hmac/dv/env/hmac_scoreboard.sv:46-75]() |
| `hmac_env_cov` | Coverage groups: `cfg_cg`, `status_cg`, `msg_len_cg`, `err_code_cg`, and NIST KAT coverage. [hw/ip/hmac/dv/env/hmac_env_cov.sv:52-160]() |
| `hmac_base_vseq` | Orchestrates common tasks: `hmac_init`, `wr_key`, `wr_msg`, `trigger_hash`, `save_and_restore`. [hw/ip/hmac/dv/env/seq_lib/hmac_base_vseq.sv:56-98]() |

The test suite includes `hmac_smoke`, `hmac_long_msg`, `hmac_error`, `hmac_wipe_secret`, and NIST KAT vector tests for all SHA-2 and HMAC-SHA-2 configurations. [hw/ip/hmac/dv/hmac_sim_cfg.hjson:55-161]()

Sources: [hw/ip/hmac/dv/env/hmac_scoreboard.sv:46-75](), [hw/ip/hmac/dv/env/hmac_env_cov.sv:47-160](), [hw/ip/hmac/dv/env/seq_lib/hmac_base_vseq.sv:56-98](), [hw/ip/hmac/dv/hmac_sim_cfg.hjson:55-161]()

---

