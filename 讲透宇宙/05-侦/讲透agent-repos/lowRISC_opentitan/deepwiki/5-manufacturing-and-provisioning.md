<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · page 5 Manufacturing and Provisioning · fetched 2026-11-19 -->

# Manufacturing and Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/lib/testing/json/provisioning_data.h](sw/device/lib/testing/json/provisioning_data.h)
- [sw/device/silicon_creator/lib/cert/cert.h](sw/device/silicon_creator/lib/cert/cert.h)
- [sw/device/silicon_creator/manuf/base/BUILD](sw/device/silicon_creator/manuf/base/BUILD)
- [sw/device/silicon_creator/manuf/base/ft_personalize.c](sw/device/silicon_creator/manuf/base/ft_personalize.c)
- [sw/device/silicon_creator/manuf/base/perso_tlv_data.c](sw/device/silicon_creator/manuf/base/perso_tlv_data.c)
- [sw/device/silicon_creator/manuf/base/perso_tlv_data.h](sw/device/silicon_creator/manuf/base/perso_tlv_data.h)
- [sw/device/silicon_creator/manuf/base/perso_tlv_data_unittest.cc](sw/device/silicon_creator/manuf/base/perso_tlv_data_unittest.cc)
- [sw/device/silicon_creator/manuf/base/personalize_ext.h](sw/device/silicon_creator/manuf/base/personalize_ext.h)
- [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl](sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl)
- [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c](sw/device/silicon_creator/manuf/base/sram_ft_individualize.c)
- [sw/device/silicon_creator/manuf/base/tpm_personalize_ext.c](sw/device/silicon_creator/manuf/base/tpm_personalize_ext.c)
- [sw/host/provisioning/ft/src/main.rs](sw/host/provisioning/ft/src/main.rs)
- [sw/host/provisioning/ft_lib/src/lib.rs](sw/host/provisioning/ft_lib/src/lib.rs)
- [sw/host/provisioning/orchestrator/README.md](sw/host/provisioning/orchestrator/README.md)
- [sw/host/provisioning/orchestrator/configs/skus/BUILD](sw/host/provisioning/orchestrator/configs/skus/BUILD)
- [sw/host/provisioning/orchestrator/src/BUILD](sw/host/provisioning/orchestrator/src/BUILD)
- [sw/host/provisioning/orchestrator/src/ca_config.py](sw/host/provisioning/orchestrator/src/ca_config.py)
- [sw/host/provisioning/orchestrator/src/device_id.py](sw/host/provisioning/orchestrator/src/device_id.py)
- [sw/host/provisioning/orchestrator/src/orchestrator.py](sw/host/provisioning/orchestrator/src/orchestrator.py)
- [sw/host/provisioning/orchestrator/src/ot_dut.py](sw/host/provisioning/orchestrator/src/ot_dut.py)
- [sw/host/provisioning/orchestrator/src/sku_config.py](sw/host/provisioning/orchestrator/src/sku_config.py)
- [sw/host/provisioning/orchestrator/src/util.py](sw/host/provisioning/orchestrator/src/util.py)
- [sw/host/provisioning/orchestrator/tests/BUILD](sw/host/provisioning/orchestrator/tests/BUILD)
- [sw/host/provisioning/orchestrator/tests/device_id_test.py](sw/host/provisioning/orchestrator/tests/device_id_test.py)
- [sw/host/provisioning/orchestrator/tests/e2e.sh](sw/host/provisioning/orchestrator/tests/e2e.sh)
- [sw/host/provisioning/orchestrator/tests/e2e_ate_individ.sh](sw/host/provisioning/orchestrator/tests/e2e_ate_individ.sh)
- [sw/host/provisioning/orchestrator/tests/e2e_option_flags.sh](sw/host/provisioning/orchestrator/tests/e2e_option_flags.sh)

</details>



## Purpose and Scope

This page provides an overview of the manufacturing and provisioning pipeline for OpenTitan devices, detailing how virgin silicon is transformed into production-ready chips with unique identities, cryptographic keys, and attestation certificates. The overall workflow spans wafer chip probe (CP), final test individualization and personalization, certificate endorsement, and transition into mission mode.

Because this is a parent page, topics are introduced at a high level. For full technical details, refer to the child pages:
- [Manufacturing Library and OTP Configuration](#5.1)
- [Provisioning Infrastructure](#5.2)
- [Device Lifecycle Management](#5.3)

---

## 5.1. Manufacturing Library and OTP Configuration

The device-side manufacturing firmware comprises specialized SRAM programs and flash-based binaries that execute OTP partition programming, AST configuration patching, and cryptographic secret injection. These operations are governed by SKU-specific configuration inputs defined in build rules [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl:1-103]().

Key binaries include `sram_cp_provision` for chip probe secret injection [sw/device/silicon_creator/manuf/base/BUILD:46-82](), `sram_ft_individualize` for OTP software configuration partitions [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c:1-212](), and `ft_personalize` for secret storage and DICE certificate creation [sw/device/silicon_creator/manuf/base/ft_personalize.c:1-1309]().

For deep technical details on firmware routines, partition layout structures, and AST patching mechanics, see [Manufacturing Library and OTP Configuration](#5.1).

```mermaid
graph TB
    subgraph "Device Firmware Entity Space"
        CP_PROV["sram_cp_provision.c"]
        FT_INDIV["sram_ft_individualize.c"]
        INDIV_LIB["individualize.c"]
        INDIV_SW["individualize_sw_cfg.c"]
        PERSO_FW["ft_personalize.c"]
    end
    
    subgraph "OTP / Flash Target Space"
        SECRET0["SECRET0 Partition"]
        HW_CFG["HW_CFG* Partitions"]
        SW_CFG["CREATOR_SW_CFG & OWNER_SW_CFG"]
        SECRETS["SECRET1 & SECRET2 Partitions"]
        FLASH_CERTS["Flash Info Page Certs"]
    end
    
    CP_PROV -->|"manuf_cp_provisioning_data"| SECRET0
    FT_INDIV --> INDIV_LIB
    INDIV_LIB --> HW_CFG
    FT_INDIV --> INDIV_SW
    INDIV_SW --> SW_CFG
    PERSO_FW --> SECRETS
    PERSO_FW --> FLASH_CERTS
    
    style CP_PROV fill:#f9f9f9
    style FT_INDIV fill:#f9f9f9
    style PERSO_FW fill:#f9f9f9
```

**Sources:**
- [sw/device/silicon_creator/manuf/base/BUILD:35-82]()
- [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c:1-212]()
- [sw/device/silicon_creator/manuf/base/ft_personalize.c:1-100]()
- [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl:1-103]()

---

## 5.2. Provisioning Infrastructure

Host-side provisioning infrastructure coordinates communication between the test station and the device. It relies on the Python orchestrator script (`orchestrator.py`), the device abstraction class (`OtDut`), SKU configurations (`sku_config.py`), and CA tools (`ca_config.py`) [sw/host/provisioning/orchestrator/src/orchestrator.py:1-215](), [sw/host/provisioning/orchestrator/src/ot_dut.py:1-372]().

Data exchange during individualization and personalization utilizes a structured Type-Length-Value (TLV) format (`PersoBlob`) sent over the SPI console via the micro-JSON (`ujson`) serialization framework [sw/device/lib/testing/json/provisioning_data.h:145-153](), [sw/device/silicon_creator/manuf/base/perso_tlv_data.h:1-76](). Extension hooks allow customization for alternative certificate chains or customer-specific post-processing.

For comprehensive documentation on host workflows, library APIs, and extension points, see [Provisioning Infrastructure](#5.2).

```mermaid
graph LR
    subgraph "Host Orchestrator Space"
        ORCH["orchestrator.py"]
        DUT["ot_dut.py: OtDut"]
        FT_LIB["ft_lib/src/lib.rs"]
    end
    
    subgraph "Communication Layer"
        OT_TOOL["opentitantool"]
        SPI_CONS["SpiConsoleDevice"]
        JTAG_INT["JtagParams"]
    end
    
    subgraph "Device Execution Space"
        SRAM_PROG["sram_ft_individualize"]
        PERSO_PROG["ft_personalize"]
    end
    
    ORCH --> DUT
    DUT --> FT_LIB
    FT_LIB --> OT_TOOL
    OT_TOOL --> SPI_CONS
    OT_TOOL --> JTAG_INT
    SPI_CONS --> PERSO_PROG
    JTAG_INT --> SRAM_PROG
    
    style ORCH fill:#f9f9f9
    style DUT fill:#f9f9f9
    style FT_LIB fill:#f9f9f9
```

**Sources:**
- [sw/host/provisioning/orchestrator/src/orchestrator.py:1-215]()
- [sw/host/provisioning/orchestrator/src/ot_dut.py:1-372]()
- [sw/host/provisioning/ft_lib/src/lib.rs:1-81]()
- [sw/device/lib/testing/json/provisioning_data.h:1-173]()
- [sw/device/silicon_creator/manuf/base/perso_tlv_data.h:1-76]()

---

## 5.3. Device Lifecycle Management

OpenTitan security relies strictly on the device lifecycle state machine (managed by `lc_ctrl`) to gate debug capabilities, memory access, and execution privileges [sw/host/provisioning/ft_lib/src/lib.rs:45-81](). States range from `RAW` and `TEST_LOCKED0` through `TEST_UNLOCKED*` manufacturing states to mission modes (`DEV`, `PROD`, `PROD_END`, and `RMA`).

Transitions between states require cryptographic tokens (such as `test_unlock_token`, `test_exit_token`, and `rma_unlock_token`) injected via JTAG test access ports (TAPs) [sw/host/provisioning/ft/src/main.rs:67-82](). Debug capabilities and provisioning paths are automatically locked or exposed based on the active state encoding.

For detailed information on lifecycle state transitions, token encryption, and debug restrictions, see [Device Lifecycle Management](#5.3).

```mermaid
graph TB
    subgraph "Lifecycle State Space"
        RAW["RAW State"]
        TL0["TEST_LOCKED0"]
        TU1["TEST_UNLOCKED1-7"]
        DEV["DEV / PROD / PROD_END"]
        RMA["RMA State"]
    end
    
    RAW -->|"raw_unlock token"| TL0
    TL0 -->|"test_unlock token"| TU1
    TU1 -->|"test_exit token"| DEV
    DEV -->|"rma_unlock token"| RMA
    
    style RAW fill:#f9f9f9
    style DEV fill:#f9f9f9
    style RMA fill:#f9f9f9
```

**Sources:**
- [sw/host/provisioning/ft_lib/src/lib.rs:45-81]()
- [sw/host/provisioning/ft/src/main.rs:67-82]()
- [sw/device/lib/testing/json/provisioning_data.h:45-56]()

---

