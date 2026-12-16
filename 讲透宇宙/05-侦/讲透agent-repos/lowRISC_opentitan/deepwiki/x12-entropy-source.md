<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Entropy Source · fetched 2026-11-19 -->

# Entropy Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/entropy_src/README.md](hw/ip/entropy_src/README.md)
- [hw/ip/entropy_src/data/entropy_src.hjson](hw/ip/entropy_src/data/entropy_src.hjson)
- [hw/ip/entropy_src/doc/registers.md](hw/ip/entropy_src/doc/registers.md)
- [hw/ip/entropy_src/doc/theory_of_operation.md](hw/ip/entropy_src/doc/theory_of_operation.md)
- [hw/ip/entropy_src/dv/cov/entropy_src_cov_if.sv](hw/ip/entropy_src/dv/cov/entropy_src_cov_if.sv)
- [hw/ip/entropy_src/dv/entropy_src_rng16bits_sim_cfg.hjson](hw/ip/entropy_src/dv/entropy_src_rng16bits_sim_cfg.hjson)
- [hw/ip/entropy_src/dv/entropy_src_rng4bits_sim_cfg.hjson](hw/ip/entropy_src/dv/entropy_src_rng4bits_sim_cfg.hjson)
- [hw/ip/entropy_src/dv/env/entropy_src_dut_cfg.sv](hw/ip/entropy_src/dv/env/entropy_src_dut_cfg.sv)
- [hw/ip/entropy_src/dv/env/entropy_src_env.sv](hw/ip/entropy_src/dv/env/entropy_src_env.sv)
- [hw/ip/entropy_src/dv/env/entropy_src_env_cfg.sv](hw/ip/entropy_src/dv/env/entropy_src_env_cfg.sv)
- [hw/ip/entropy_src/dv/env/entropy_src_env_pkg.sv](hw/ip/entropy_src/dv/env/entropy_src_env_pkg.sv)
- [hw/ip/entropy_src/dv/env/entropy_src_path_if.sv](hw/ip/entropy_src/dv/env/entropy_src_path_if.sv)
- [hw/ip/entropy_src/dv/env/entropy_src_scoreboard.sv](hw/ip/entropy_src/dv/env/entropy_src_scoreboard.sv)
- [hw/ip/entropy_src/dv/env/seq_lib/entropy_src_base_vseq.sv](hw/ip/entropy_src/dv/env/seq_lib/entropy_src_base_vseq.sv)
- [hw/ip/entropy_src/dv/env/seq_lib/entropy_src_err_vseq.sv](hw/ip/entropy_src/dv/env/seq_lib/entropy_src_err_vseq.sv)
- [hw/ip/entropy_src/dv/env/seq_lib/entropy_src_intr_vseq.sv](hw/ip/entropy_src/dv/env/seq_lib/entropy_src_intr_vseq.sv)
- [hw/ip/entropy_src/dv/env/seq_lib/entropy_src_rng_vseq.sv](hw/ip/entropy_src/dv/env/seq_lib/entropy_src_rng_vseq.sv)
- [hw/ip/entropy_src/dv/env/seq_lib/entropy_src_smoke_vseq.sv](hw/ip/entropy_src/dv/env/seq_lib/entropy_src_smoke_vseq.sv)
- [hw/ip/entropy_src/dv/tb/tb.sv](hw/ip/entropy_src/dv/tb/tb.sv)
- [hw/ip/entropy_src/dv/tests/entropy_src_fw_ov_contiguous_test.sv](hw/ip/entropy_src/dv/tests/entropy_src_fw_ov_contiguous_test.sv)
- [hw/ip/entropy_src/dv/tests/entropy_src_fw_ov_test.sv](hw/ip/entropy_src/dv/tests/entropy_src_fw_ov_test.sv)
- [hw/ip/entropy_src/dv/tests/entropy_src_intr_test.sv](hw/ip/entropy_src/dv/tests/entropy_src_intr_test.sv)
- [hw/ip/entropy_src/dv/tests/entropy_src_rng_test.sv](hw/ip/entropy_src/dv/tests/entropy_src_rng_test.sv)
- [hw/ip/entropy_src/dv/tests/entropy_src_smoke_test.sv](hw/ip/entropy_src/dv/tests/entropy_src_smoke_test.sv)
- [hw/ip/entropy_src/rtl/entropy_src.sv](hw/ip/entropy_src/rtl/entropy_src.sv)
- [hw/ip/entropy_src/rtl/entropy_src_ack_sm.sv](hw/ip/entropy_src/rtl/entropy_src_ack_sm.sv)
- [hw/ip/entropy_src/rtl/entropy_src_adaptp_ht.sv](hw/ip/entropy_src/rtl/entropy_src_adaptp_ht.sv)
- [hw/ip/entropy_src/rtl/entropy_src_adaptps_ht.sv](hw/ip/entropy_src/rtl/entropy_src_adaptps_ht.sv)
- [hw/ip/entropy_src/rtl/entropy_src_bucket_ht.sv](hw/ip/entropy_src/rtl/entropy_src_bucket_ht.sv)
- [hw/ip/entropy_src/rtl/entropy_src_core.sv](hw/ip/entropy_src/rtl/entropy_src_core.sv)
- [hw/ip/entropy_src/rtl/entropy_src_main_sm.sv](hw/ip/entropy_src/rtl/entropy_src_main_sm.sv)
- [hw/ip/entropy_src/rtl/entropy_src_markov_ht.sv](hw/ip/entropy_src/rtl/entropy_src_markov_ht.sv)
- [hw/ip/entropy_src/rtl/entropy_src_pkg.sv](hw/ip/entropy_src/rtl/entropy_src_pkg.sv)
- [hw/ip/entropy_src/rtl/entropy_src_reg_pkg.sv](hw/ip/entropy_src/rtl/entropy_src_reg_pkg.sv)
- [hw/ip/entropy_src/rtl/entropy_src_reg_top.sv](hw/ip/entropy_src/rtl/entropy_src_reg_top.sv)
- [hw/ip/entropy_src/rtl/entropy_src_repcnt_ht.sv](hw/ip/entropy_src/rtl/entropy_src_repcnt_ht.sv)
- [hw/ip/entropy_src/rtl/entropy_src_repcnts_ht.sv](hw/ip/entropy_src/rtl/entropy_src_repcnts_ht.sv)
- [hw/ip/entropy_src/rtl/entropy_src_watermark_reg.sv](hw/ip/entropy_src/rtl/entropy_src_watermark_reg.sv)
- [sw/device/lib/crypto/drivers/entropy.c](sw/device/lib/crypto/drivers/entropy.c)
- [sw/device/lib/crypto/drivers/entropy_test.c](sw/device/lib/crypto/drivers/entropy_test.c)
- [sw/device/lib/crypto/impl/cmvp.c](sw/device/lib/crypto/impl/cmvp.c)
- [sw/device/lib/crypto/impl/config.c](sw/device/lib/crypto/impl/config.c)
- [sw/device/lib/crypto/impl/drbg.c](sw/device/lib/crypto/impl/drbg.c)
- [sw/device/lib/crypto/impl/integrity.c](sw/device/lib/crypto/impl/integrity.c)
- [sw/device/lib/crypto/impl/kats.c](sw/device/lib/crypto/impl/kats.c)
- [sw/device/lib/crypto/impl/kats.h](sw/device/lib/crypto/impl/kats.h)
- [sw/device/lib/crypto/impl/mock_state.cc](sw/device/lib/crypto/impl/mock_state.cc)
- [sw/device/lib/crypto/impl/self_integrity.c](sw/device/lib/crypto/impl/self_integrity.c)
- [sw/device/lib/crypto/impl/state.c](sw/device/lib/crypto/impl/state.c)
- [sw/device/lib/crypto/impl/state.h](sw/device/lib/crypto/impl/state.h)
- [sw/device/lib/crypto/include/api_config.bzl](sw/device/lib/crypto/include/api_config.bzl)
- [sw/device/lib/crypto/include/cmvp.h](sw/device/lib/crypto/include/cmvp.h)
- [sw/device/lib/crypto/include/config.h](sw/device/lib/crypto/include/config.h)
- [sw/device/lib/crypto/include/entropy_src.h](sw/device/lib/crypto/include/entropy_src.h)
- [sw/device/lib/crypto/include/integrity.h](sw/device/lib/crypto/include/integrity.h)
- [sw/device/lib/crypto/include/self_integrity.h](sw/device/lib/crypto/include/self_integrity.h)
- [sw/device/lib/dif/dif_entropy_src.c](sw/device/lib/dif/dif_entropy_src.c)
- [sw/device/lib/dif/dif_entropy_src.h](sw/device/lib/dif/dif_entropy_src.h)
- [sw/device/lib/dif/dif_entropy_src_unittest.cc](sw/device/lib/dif/dif_entropy_src_unittest.cc)
- [sw/device/tests/crypto/drbg_functest.c](sw/device/tests/crypto/drbg_functest.c)
- [sw/device/tests/crypto/kats_functest.c](sw/device/tests/crypto/kats_functest.c)
- [sw/device/tests/crypto/stateful_kats_functest.c](sw/device/tests/crypto/stateful_kats_functest.c)
- [sw/device/tests/crypto/symmetric_keygen_functest.c](sw/device/tests/crypto/symmetric_keygen_functest.c)

</details>



## Overview

This page describes the `entropy_src` IP block, which collects raw bits from a Physical True Random Number Generator (PTRNG) noise source, applies statistical health tests, optionally conditions the bits through SHA3, and delivers 384-bit seeds to downstream consumers. `entropy_src` is designed to be compliant with NIST SP 800-90B (FIPS) and BSI AIS31 (CC) recommendations.

The primary consumer of `entropy_src` output is the CSRNG block; for documentation on CSRNG and its CTR_DRBG construction, see [CSRNG](#3.2.4).

Sources: [hw/ip/entropy_src/data/entropy_src.hjson:4-15](), [hw/ip/entropy_src/doc/theory_of_operation.md:1-6]()

---

## RTL Module Hierarchy

The top-level module `entropy_src` is defined in [hw/ip/entropy_src/rtl/entropy_src.sv]() and instantiates the register bank and the core. All entropy processing logic resides in `entropy_src_core`.

**RTL module hierarchy:**

```mermaid
flowchart TD
    top["entropy_src\n(entropy_src.sv)"]
    reg["entropy_src_reg_top\n(entropy_src_reg_top.sv)"]
    core["entropy_src_core\n(entropy_src_core.sv)"]
    main_sm["entropy_src_main_sm\n(entropy_src_main_sm.sv)"]
    repcnt["entropy_src_repcnt_ht\n(entropy_src_repcnt_ht.sv)"]
    repcnts["entropy_src_repcnts_ht\n(entropy_src_repcnts_ht.sv)"]
    adaptp["entropy_src_adaptp_ht\n(entropy_src_adaptp_ht.sv)"]
    bucket["entropy_src_bucket_ht\n(entropy_src_bucket_ht.sv)"]
    markov["entropy_src_markov_ht\n(entropy_src_markov_ht.sv)"]

    top --> reg
    top --> core
    core --> main_sm
    core --> repcnt
    core --> repcnts
    core --> adaptp
    core --> bucket
    core --> markov
```

Sources: [hw/ip/entropy_src/rtl/entropy_src.sv:1-150](), [hw/ip/entropy_src/rtl/entropy_src_core.sv:1-100](), [hw/ip/entropy_src/rtl/entropy_src_main_sm.sv:1-50]()

### Top-Level Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `RngBusWidth` | 4 | Bit width of noise source data bus (4–256, divisible by 4) |
| `RngBusBitSelWidth` | 2 | `log2(RngBusWidth)` |
| `HealthTestWindowWidth` | 18 | `16 + log2(RngBusWidth)` |
| `EsFifoDepth` | 3 | Entries in `sfifo_esfinal` (each 385 bits wide) |
| `DistrFifoDepth` | 2 | Entries in `sfifo_distr` (32-bit wide; absorbs conditioner backpressure) |

Sources: [hw/ip/entropy_src/rtl/entropy_src_core.sv:9-16](), [hw/ip/entropy_src/data/entropy_src.hjson:156-215]()

---

## External Interfaces

| Signal | Direction | Type | Description |
|--------|-----------|------|-------------|
| `tl_i` / `tl_o` | Device | TL-UL | Register access |
| `otp_en_entropy_src_fw_read_i` | Input | `mubi8_t` | OTP gate for `ENTROPY_DATA` firmware reads |
| `otp_en_entropy_src_fw_over_i` | Input | `mubi8_t` | OTP gate for firmware override mode |
| `rng_fips_o` | Output | `logic` | Requests PTRNG conservative mode |
| `entropy_src_rng_enable_o` | Output | `logic` | Keeps PTRNG active while IP is enabled |
| `entropy_src_rng_valid_i` | Input | `logic` | PTRNG valid strobe |
| `entropy_src_rng_bits_i` | Input | `[RngBusWidth-1:0]` | Raw entropy bits from PTRNG |
| `entropy_src_hw_if_i` / `_o` | Req/Rsp | `entropy_src_hw_if_req/rsp_t` | Entropy delivery to CSRNG |
| `entropy_src_xht_*` | Output/Input | mixed | External health test interface |

Sources: [hw/ip/entropy_src/rtl/entropy_src_core.sv:18-57](), [hw/ip/entropy_src/data/entropy_src.hjson:41-155]()

---

## Data Path and Internal FIFOs

Raw entropy flows through a fixed pipeline of FIFOs inside `entropy_src_core`. The core constants defining widths are: `SeedLen = 384`, `PostHTWidth = 32`, `PreCondWidth = 64`, `ObserveFifoWidth = 32`.

**ENTROPY_SRC internal data pipeline:**

```mermaid
flowchart LR
    ptrng["PTRNG noise source"]
    esrng["sfifo_esrng\n(RngBusWidth-bit)"]
    postht["pfifo_postht\n(packs to 32-bit)"]
    ht["Health Tests\nREPCNT / REPCNTS\nADAPTP / BUCKET\nMARKOV / EXTHT"]
    observe["sfifo_observe\n(32-bit x 32 deep)"]
    distr["sfifo_distr\n(32-bit x 2 deep)"]
    precon["pfifo_precon\n(packs to 64-bit)"]
    bypass["pfifo_bypass\n(packs to 384-bit)"]
    sha3["SHA3 conditioner\n(SHAKE256)"]
    esfinal["sfifo_esfinal\n(385-bit x 3 deep)"]
    csrng["CSRNG\nentropy_src_hw_if"]
    sw["ENTROPY_DATA\nregister"]

    ptrng --> esrng
    esrng --> postht
    postht --> ht
    ht --> observe
    ht --> distr
    observe -->|"FW_OV Insert"| precon
    distr --> precon
    distr --> bypass
    precon --> sha3
    sha3 --> esfinal
    bypass --> esfinal
    esfinal --> csrng
    esfinal -->|"ES_ROUTE=True"| sw
```

### FIFO Summary

| FIFO | Instance | Width | Depth | Purpose |
|------|-----------|-------|-------|---------|
| `sfifo_esrng` | `u_sfifo_esrng` | `RngBusWidth` | 2 | Buffers raw PTRNG samples |
| `sfifo_observe` | `u_sfifo_observe` | 32 | 32 | Observe FIFO for firmware monitoring |
| `sfifo_distr` | `u_sfifo_distr` | 32 | `DistrFifoDepth` | Absorbs SHA3 conditioner backpressure |
| `sfifo_esfinal` | `u_sfifo_esfinal` | 385 | `EsFifoDepth` | Output seed queue (384-bit + FIPS bit) |

Sources: [hw/ip/entropy_src/rtl/entropy_src_core.sv:135-180](), [hw/ip/entropy_src/doc/theory_of_operation.md:128-173]()

---

## Operating Modes

### Boot-time / Bypass Mode
Activated when `CONF.FIPS_ENABLE = kMultiBitBool4False`. Health tests run using the `HEALTH_TEST_WINDOWS.BYPASS_WINDOW` (default: 384 bits). Conditioned output is bypassed; health-tested bits are packed directly into 384-bit seeds via `pfifo_bypass`.

### FIPS/CC Compliant Mode
Activated by setting `CONF.FIPS_ENABLE = kMultiBitBool4True`. Health-tested bits flow into the SHA3 conditioner, which compresses `HEALTH_TEST_WINDOWS.FIPS_WINDOW` symbols (default: 512) into a 384-bit seed.

### Firmware Override Mode
Requires `otp_en_entropy_src_fw_over_i = kMultiBitBool8True` and `FW_OV_CONTROL.FW_OV_MODE = kMultiBitBool4True`.
- **Observe**: Firmware reads post-HT entropy from `FW_OV_RD_DATA`.
- **Extract & Insert**: Post-HT entropy is collected in the observe FIFO only. Firmware re-injects via `FW_OV_WR_DATA`. Firmware controls SHA3 conditioning by toggling `FW_OV_SHA3_START.FW_OV_INSERT_START`.

Sources: [hw/ip/entropy_src/doc/theory_of_operation.md:19-74](), [hw/ip/entropy_src/doc/programmers_guide.md:27-80]()

---

## Health Tests

Health tests run on all incoming PTRNG data. Each test has separate threshold registers for bypass mode and FIPS mode.

| Test | Description |
|------|-------------|
| REPCNT | Per-channel bit repetition count; detects stuck bits |
| REPCNTS | Full-symbol repetition count |
| ADAPTP | Proportion of 1s in a window; high and low bounds |
| BUCKET | Counts of 4-bit nibble values in a window |
| MARKOV | Consecutive bit-transition counts |
| EXTHT | Vendor-defined via external interface |

Sources: [hw/ip/entropy_src/doc/theory_of_operation.md:76-108](), [hw/ip/entropy_src/rtl/entropy_src_core.sv:226-350]()

---

## Main State Machine

The `entropy_src_main_sm` module uses sparse one-hot state encoding. The current state is readable via the `MAIN_SM_STATE` register.

**entropy_src_main_sm states and transitions:**

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> BootHTRunning : "enable (bypass)"
    BootHTRunning --> BootPostHTChk : "ht_done"
    BootPostHTChk --> BootPhaseDone : "ht pass"
    BootPhaseDone --> StartupHTStart : "FIPS enabled"
    StartupHTStart --> StartupPhase1 : "start window"
    StartupPhase1 --> StartupPass1 : "ht pass"
    StartupPass1 --> ContHTStart : "startup complete"
    ContHTStart --> ContHTRunning : "normal FIPS"
    ContHTRunning --> Sha3MsgDone : "window pass"
    ContHTRunning --> AlertState : "alert_thresh_fail"
    Sha3MsgDone --> Sha3Process
    Sha3Process --> Sha3Valid
    Sha3Valid --> Sha3Done
    Sha3Done --> ContHTStart
```

Sources: [hw/ip/entropy_src/rtl/entropy_src_main_sm.sv:1-200](), [hw/ip/entropy_src/dv/env/seq_lib/entropy_src_rng_vseq.sv:47-61]()

---

## DIF API

The DIF is declared in `sw/device/lib/dif/dif_entropy_src.h`.

**DIF API function groupings:**

```mermaid
flowchart TB
    subgraph config["Configuration"]
        C1["dif_entropy_src_configure()"]
        C2["dif_entropy_src_health_test_configure()"]
    end
    subgraph ctrl["Control"]
        L1["dif_entropy_src_set_enabled()"]
        L2["dif_entropy_src_stop()"]
    end
    subgraph read["Entropy Access"]
        R1["dif_entropy_src_non_blocking_read()"]
        R2["dif_entropy_src_observe_fifo_blocking_read()"]
        R3["dif_entropy_src_fw_ov_data_write()"]
    end
```

Sources: [sw/device/lib/dif/dif_entropy_src.c:1-100]()

---

## UVM Verification Environment

The verification environment is located at `hw/ip/entropy_src/dv/`.

### Environment Structure

```mermaid
classDiagram
    class entropy_src_env {
        +m_rng_agent push_pull_agent
        +m_csrng_agent push_pull_agent
        +m_xht_agent entropy_src_xht_agent
    }
    class entropy_src_scoreboard {
        +health_test_data_q queue_of_rng_val_t
        +entropy_data_q bit_queue
        +observe_fifo_q bit_queue
        +process_csrng()
    }
    class entropy_src_base_vseq {
        +entropy_src_init()
        +enable_dut()
        +disable_dut()
    }

    cip_base_env <|-- entropy_src_env
    cip_base_scoreboard <|-- entropy_src_scoreboard
    cip_base_vseq <|-- entropy_src_base_vseq
```

Sources: [hw/ip/entropy_src/dv/env/entropy_src_env_pkg.sv:1-30](), [hw/ip/entropy_src/dv/env/entropy_src_scoreboard.sv:5-130](), [hw/ip/entropy_src/dv/env/seq_lib/entropy_src_base_vseq.sv:5-15]()

---

