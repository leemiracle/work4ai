<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · page 4 Software Architecture · fetched 2026-11-19 -->

# Software Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/lib/dif/BUILD](sw/device/lib/dif/BUILD)
- [sw/device/lib/dif/dif_mbx.c](sw/device/lib/dif/dif_mbx.c)
- [sw/device/lib/dif/dif_mbx.h](sw/device/lib/dif/dif_mbx.h)
- [sw/device/lib/dif/dif_mbx_unittest.cc](sw/device/lib/dif/dif_mbx_unittest.cc)
- [sw/device/lib/dif/dif_pwrmgr.c](sw/device/lib/dif/dif_pwrmgr.c)
- [sw/device/lib/dif/dif_pwrmgr.h](sw/device/lib/dif/dif_pwrmgr.h)
- [sw/device/lib/dif/dif_pwrmgr_unittest.cc](sw/device/lib/dif/dif_pwrmgr_unittest.cc)
- [sw/device/lib/dif/dif_rstmgr.c](sw/device/lib/dif/dif_rstmgr.c)
- [sw/device/lib/dif/dif_rstmgr.h](sw/device/lib/dif/dif_rstmgr.h)
- [sw/device/lib/dif/dif_soc_dbg_ctrl.c](sw/device/lib/dif/dif_soc_dbg_ctrl.c)
- [sw/device/lib/dif/dif_soc_dbg_ctrl.h](sw/device/lib/dif/dif_soc_dbg_ctrl.h)
- [sw/device/lib/testing/nv_counter_testutils.c](sw/device/lib/testing/nv_counter_testutils.c)
- [sw/device/lib/testing/nv_counter_testutils.h](sw/device/lib/testing/nv_counter_testutils.h)
- [sw/device/silicon_creator/lib/error.h](sw/device/silicon_creator/lib/error.h)
- [sw/device/silicon_creator/lib/ownership/BUILD](sw/device/silicon_creator/lib/ownership/BUILD)
- [sw/device/silicon_creator/lib/ownership/datatypes.h](sw/device/silicon_creator/lib/ownership/datatypes.h)
- [sw/device/silicon_creator/lib/ownership/mock_ownership_key.cc](sw/device/silicon_creator/lib/ownership/mock_ownership_key.cc)
- [sw/device/silicon_creator/lib/ownership/mock_ownership_key.h](sw/device/silicon_creator/lib/ownership/mock_ownership_key.h)
- [sw/device/silicon_creator/lib/ownership/owner_block.c](sw/device/silicon_creator/lib/ownership/owner_block.c)
- [sw/device/silicon_creator/lib/ownership/owner_block.h](sw/device/silicon_creator/lib/ownership/owner_block.h)
- [sw/device/silicon_creator/lib/ownership/owner_block_unittest.cc](sw/device/silicon_creator/lib/ownership/owner_block_unittest.cc)
- [sw/device/silicon_creator/lib/ownership/ownership.c](sw/device/silicon_creator/lib/ownership/ownership.c)
- [sw/device/silicon_creator/lib/ownership/ownership_activate.c](sw/device/silicon_creator/lib/ownership/ownership_activate.c)
- [sw/device/silicon_creator/lib/ownership/ownership_activate_unittest.cc](sw/device/silicon_creator/lib/ownership/ownership_activate_unittest.cc)
- [sw/device/silicon_creator/lib/ownership/ownership_key.c](sw/device/silicon_creator/lib/ownership/ownership_key.c)
- [sw/device/silicon_creator/lib/ownership/ownership_key.h](sw/device/silicon_creator/lib/ownership/ownership_key.h)
- [sw/device/silicon_creator/lib/ownership/ownership_unlock.c](sw/device/silicon_creator/lib/ownership/ownership_unlock.c)
- [sw/device/silicon_creator/lib/ownership/ownership_unlock_unittest.cc](sw/device/silicon_creator/lib/ownership/ownership_unlock_unittest.cc)
- [sw/device/silicon_creator/lib/ownership/test_owner.c](sw/device/silicon_creator/lib/ownership/test_owner.c)
- [sw/device/silicon_creator/lib/ownership/testdata/basic_owner.json5](sw/device/silicon_creator/lib/ownership/testdata/basic_owner.json5)
- [sw/device/silicon_creator/lib/ownership/testdata/basic_owner_testdata.h](sw/device/silicon_creator/lib/ownership/testdata/basic_owner_testdata.h)
- [sw/device/silicon_creator/rom_ext/BUILD](sw/device/silicon_creator/rom_ext/BUILD)
- [sw/device/silicon_creator/rom_ext/defs.bzl](sw/device/silicon_creator/rom_ext/defs.bzl)
- [sw/device/silicon_creator/rom_ext/e2e/verified_boot/BUILD](sw/device/silicon_creator/rom_ext/e2e/verified_boot/BUILD)
- [sw/device/silicon_creator/rom_ext/rom_ext.c](sw/device/silicon_creator/rom_ext/rom_ext.c)
- [sw/device/silicon_creator/rom_ext/rom_ext_boot_services_unittest.cc](sw/device/silicon_creator/rom_ext/rom_ext_boot_services_unittest.cc)
- [sw/device/silicon_creator/rom_ext/sival/BUILD](sw/device/silicon_creator/rom_ext/sival/BUILD)
- [sw/device/silicon_creator/rom_ext/sival/sival_owner.c](sw/device/silicon_creator/rom_ext/sival/sival_owner.c)
- [sw/device/tests/sim_dv/pwrmgr_b2b_sleep_reset_test.c](sw/device/tests/sim_dv/pwrmgr_b2b_sleep_reset_test.c)
- [sw/device/tests/sim_dv/pwrmgr_random_sleep_power_glitch_reset_test.c](sw/device/tests/sim_dv/pwrmgr_random_sleep_power_glitch_reset_test.c)
- [sw/device/tests/sim_dv/pwrmgr_sysrst_ctrl_test.c](sw/device/tests/sim_dv/pwrmgr_sysrst_ctrl_test.c)

</details>



## Purpose and Scope

This page documents the high-level software architecture of the OpenTitan project, covering the firmware stack executed on the Ibex RISC-V processor [sw/device/silicon_creator/rom_ext/rom_ext.c:1-700](). The device software stack is structured hierarchically, spanning immutable mask ROM, the ROM_EXT second-stage bootloader [sw/device/silicon_creator/rom_ext/rom_ext.c:113-136](), owner application firmware, cryptographic libraries [sw/device/lib/crypto/BUILD:1-85](), Device Interface Functions (DIFs) [sw/device/lib/dif/BUILD:18-123](), and testing frameworks [sw/device/lib/testing/test_framework/ottf_main.c]().

As a parent page, this document provides an architectural overview and points to dedicated child pages for deep technical details. For related hardware architecture, see [Hardware Architecture](#3); for build configuration, see [Build System and Dependencies](#2).

Sources: [sw/device/silicon_creator/rom_ext/rom_ext.c:1-700](), [sw/device/lib/crypto/BUILD:1-85](), [sw/device/lib/dif/BUILD:18-123](), [sw/device/lib/testing/test_framework/ottf_main.c]()

## Software Stack Overview

The software stack executes across distinct privilege levels and trust domains, ensuring that each stage cryptographically validates its successor before transferring control.

```mermaid
graph TD
    subgraph "Boot Stages"
        ROM["Mask ROM<br/>(Immutable silicon)"]
        ROM_EXT["ROM_EXT Second-Stage Bootloader<br/>[sw/device/silicon_creator/rom_ext/rom_ext.c]()"]
        OWNER["Owner Firmware<br/>(Application code)"]
    end
    
    subgraph "Support & Crypto Libraries"
        CRYPTOLIB["Cryptography Library (otcrypto)<br/>[sw/device/lib/crypto/BUILD]()"]
        CREATOR_LIBS["Silicon Creator Libraries<br/>[sw/device/silicon_creator/lib/drivers/]()"]
        DIFS["Device Interface Functions (DIFs)<br/>[sw/device/lib/dif/BUILD]()"]
    end
    
    subgraph "Testing Frameworks"
        OTTF["OpenTitan Test Framework (OTTF)<br/>[sw/device/lib/testing/test_framework/ottf_main.c]()"]
    end
    
    ROM -->|"Verifies & boots"| ROM_EXT
    ROM_EXT -->|"Verifies & boots"| OWNER
    
    ROM_EXT -.->|"Uses"| CRYPTOLIB
    ROM_EXT -.->|"Uses"| CREATOR_LIBS
    OWNER -.->|"Uses"| CRYPTOLIB
    OWNER -.->|"Uses"| DIFS
    OTTF -.->|"Executes"| OWNER
```

Sources: [sw/device/silicon_creator/rom_ext/rom_ext.c:1-700](), [sw/device/lib/crypto/BUILD:1-85](), [sw/device/lib/dif/BUILD:18-123]()

## 4.1. Secure Boot Chain

The OpenTitan secure boot chain implements a root-of-trust anchored in immutable mask ROM. The boot flow progresses from the first-stage ROM through the ROM_EXT bootloader to owner firmware, verifying digital signatures (ECDSA P-256, RSA, and SPHINCS+) at each transition [sw/device/silicon_creator/rom_ext/BUILD:38-46](). It also manages retention state, boot data structures [sw/device/silicon_creator/lib/boot_data.h](), ownership state machines [sw/device/silicon_creator/lib/ownership/ownership.c:24-62](), and fallback rescue protocols [sw/device/silicon_creator/rom_ext/defs.bzl:36-124]().

For deep technical details, manifest layouts, and state machine transitions, see [Secure Boot Chain](#4.1).

Sources: [sw/device/silicon_creator/rom_ext/BUILD:38-46](), [sw/device/silicon_creator/lib/boot_data.h](), [sw/device/silicon_creator/lib/ownership/ownership.c:24-62](), [sw/device/silicon_creator/rom_ext/defs.bzl:36-124]()

## 4.2. Cryptography Library (cryptolib)

The `otcrypto` library provides a high-level public API for symmetric, asymmetric, and hashing primitives with robust hardware acceleration and side-channel attack countermeasures [sw/device/lib/crypto/include/BUILD:1-89](). It abstracts underlying hardware blocks (`aes`, `hmac`, `kmac`, `otbn`) and handles blinded key management (`otcrypto_blinded_key_t`, `keyblob.c`) [sw/device/lib/crypto/impl/keyblob.c:54-110](), FIPS/CMVP compliance modes, and automated test vector validation via the cryptotest framework.

For comprehensive API definitions, key transport protocols, and algorithm listings, see [Cryptography Library (cryptolib)](#4.2).

Sources: [sw/device/lib/crypto/include/BUILD:1-89](), [sw/device/lib/crypto/impl/keyblob.c:54-110]()

## 4.3. Silicon Creator Libraries and Drivers

Silicon creator support libraries provide low-level drivers and services required during boot and manufacturing [sw/device/silicon_creator/lib/drivers/](). This includes flash controller management (`flash_ctrl.c`), OTBN-backed boot services for attestation key generation, and Device Identity and Attestation (DICE) certificate chain management (UDS, CDI_0, CDI_1) [sw/device/silicon_creator/rom_ext/rom_ext.c:24-30]().

For details on low-level silicon creator drivers, attestation workflows, and DICE certificate generation, see [Silicon Creator Libraries and Drivers](#4.3).

Sources: [sw/device/silicon_creator/rom_ext/rom_ext.c:24-30]()

## 4.4. Device Libraries and Testing Framework

The `sw/device/lib` subtree houses Device Interface Functions (DIFs) [sw/device/lib/dif/BUILD:18-123]() which provide typed C APIs for interacting with hardware peripheral registers. Additionally, the OpenTitan Test Framework (`OTTF`) provides test harness initialization, console logging, interrupt service routines, and test orchestration across simulation and hardware targets [sw/device/lib/testing/test_framework/ottf_main.c]().

For detailed documentation on DIF generation, mock MMIO unit testing, and OTTF execution environments, see [Device Libraries and Testing Framework](#4.4).

Sources: [sw/device/lib/dif/BUILD:18-123](), [sw/device/lib/testing/test_framework/ottf_main.c]()

## 4.5. Penetration Testing Framework

OpenTitan includes a specialized Fault Injection (FI) and Side-Channel Analysis (SCA) penetration testing framework spanning device-side firmware modules (`ibex_fi`, `crypto_fi`, `rng_fi`, `aes_sca`, etc.) and host-side Python orchestration scripts [sw/device/tests/sim_dv/pwrmgr_sysrst_ctrl_test.c](). This framework enables evaluation of hardware hardening countermeasures against physical attacks.

For architectural specifics of pentest firmware triggers, ujson command dispatch, and host test benches, see [Penetration Testing Framework](#4.5).

Sources: [sw/device/tests/sim_dv/pwrmgr_sysrst_ctrl_test.c]()

---

