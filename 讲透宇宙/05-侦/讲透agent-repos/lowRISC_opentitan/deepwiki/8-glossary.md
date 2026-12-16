<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [SUMMARY.md](SUMMARY.md)
- [ci/scripts/check-generated.sh](ci/scripts/check-generated.sh)
- [doc/contributing/README.md](doc/contributing/README.md)
- [doc/contributing/detailed_contribution_guide/README.md](doc/contributing/detailed_contribution_guide/README.md)
- [doc/contributing/doc/README.md](doc/contributing/doc/README.md)
- [doc/contributing/hw/design.md](doc/contributing/hw/design.md)
- [doc/images/ottemple.svg](doc/images/ottemple.svg)
- [doc/project_governance/useraccounts.md](doc/project_governance/useraccounts.md)
- [hw/BUILD](hw/BUILD)
- [hw/Makefile](hw/Makefile)
- [hw/ip/BUILD](hw/ip/BUILD)
- [hw/ip/README.md](hw/ip/README.md)
- [hw/ip/lc_ctrl/lc_ctrl_pkg.core](hw/ip/lc_ctrl/lc_ctrl_pkg.core)
- [hw/ip/soc_dbg_ctrl/data/soc_dbg_ctrl_sec_cm_testplan.hjson](hw/ip/soc_dbg_ctrl/data/soc_dbg_ctrl_sec_cm_testplan.hjson)
- [hw/top/BUILD](hw/top/BUILD)
- [hw/top/README.md](hw/top/README.md)
- [hw/top/defs.bzl](hw/top/defs.bzl)
- [hw/top/doc/create_top.md](hw/top/doc/create_top.md)
- [hw/top/doc/top_desc.md](hw/top/doc/top_desc.md)
- [hw/top/tock/BUILD](hw/top/tock/BUILD)
- [hw/top_darjeeling/README.md](hw/top_darjeeling/README.md)
- [hw/top_darjeeling/data/otp/BUILD](hw/top_darjeeling/data/otp/BUILD)
- [hw/top_darjeeling/data/otp/defs.bzl](hw/top_darjeeling/data/otp/defs.bzl)
- [hw/top_darjeeling/defs.bzl](hw/top_darjeeling/defs.bzl)
- [hw/top_earlgrey/README.md](hw/top_earlgrey/README.md)
- [hw/top_earlgrey/data/otp/BUILD](hw/top_earlgrey/data/otp/BUILD)
- [hw/top_earlgrey/data/otp/defs.bzl](hw/top_earlgrey/data/otp/defs.bzl)
- [hw/top_earlgrey/data/otp/emulation/BUILD](hw/top_earlgrey/data/otp/emulation/BUILD)
- [hw/top_earlgrey/data/otp/sival_skus/BUILD](hw/top_earlgrey/data/otp/sival_skus/BUILD)
- [hw/top_earlgrey/defs.bzl](hw/top_earlgrey/defs.bzl)
- [hw/top_earlgrey/doc/checklist.md](hw/top_earlgrey/doc/checklist.md)
- [hw/top_earlgrey/doc/datasheet.md](hw/top_earlgrey/doc/datasheet.md)
- [hw/top_earlgrey/doc/design/README.md](hw/top_earlgrey/doc/design/README.md)
- [hw/top_earlgrey/doc/top_earlgrey_block_diagram.svg](hw/top_earlgrey/doc/top_earlgrey_block_diagram.svg)
- [hw/top_englishbreakfast/BUILD](hw/top_englishbreakfast/BUILD)
- [hw/top_englishbreakfast/README.md](hw/top_englishbreakfast/README.md)
- [hw/top_englishbreakfast/bitstream/BUILD](hw/top_englishbreakfast/bitstream/BUILD)
- [hw/top_englishbreakfast/defs.bzl](hw/top_englishbreakfast/defs.bzl)
- [hw/top_englishbreakfast/dv/verilator/BUILD](hw/top_englishbreakfast/dv/verilator/BUILD)
- [rules/autogen.bzl](rules/autogen.bzl)
- [rules/opentitan/hw.bzl](rules/opentitan/hw.bzl)
- [rules/otp.bzl](rules/otp.bzl)
- [sw/device/lib/crypto/drivers/cryptolib_build_info.h](sw/device/lib/crypto/drivers/cryptolib_build_info.h)
- [sw/device/lib/crypto/impl/cryptolib_build_info.c](sw/device/lib/crypto/impl/cryptolib_build_info.c)
- [sw/device/lib/crypto/impl/integrity_unittest.cc](sw/device/lib/crypto/impl/integrity_unittest.cc)
- [sw/device/lib/crypto/include/cryptolib_build_info.h](sw/device/lib/crypto/include/cryptolib_build_info.h)
- [sw/device/lib/dif/autogen/BUILD](sw/device/lib/dif/autogen/BUILD)
- [sw/device/silicon_creator/lib/base/chip.h](sw/device/silicon_creator/lib/base/chip.h)
- [sw/device/tock/BUILD](sw/device/tock/BUILD)
- [util/design/data/BUILD](util/design/data/BUILD)
- [util/design/gen-lfsr-seed.py](util/design/gen-lfsr-seed.py)
- [util/design/gen-otp-img.py](util/design/gen-otp-img.py)
- [util/design/gen-top-docs.py](util/design/gen-top-docs.py)
- [util/design/lib/LcStEnc.py](util/design/lib/LcStEnc.py)
- [util/design/lib/OtpMemImg.py](util/design/lib/OtpMemImg.py)
- [util/design/lib/common.py](util/design/lib/common.py)
- [util/design/lib/common_test.py](util/design/lib/common_test.py)
- [util/design/sparse-fsm-encode.py](util/design/sparse-fsm-encode.py)
- [util/reggen/ip_block.py](util/reggen/ip_block.py)
- [util/topgen/secure_prng.py](util/topgen/secure_prng.py)
- [util/topgen/secure_prng_test.py](util/topgen/secure_prng_test.py)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts within the OpenTitan project. It aims to equip onboarding engineers with the necessary understanding to navigate the hardware, software, verification, and manufacturing aspects of the codebase. Each entry includes code pointers to facilitate exploration.

## AON (Always-On) Domain

The Always-On (AON) domain refers to the portion of the chip that remains powered and operational even when the main system is in a low-power state. This domain typically includes critical security and power management components that need to be continuously active.

In the OpenTitan top-level HJSON configurations, AON clocks and resets are explicitly defined. For example, in Earl Grey, the `aon` clock source is defined with `aon: yes` [hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson:48-51](), and various reset nodes like `por_aon` [hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson:173-185]() and `lc_aon` [hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson:291-304]() are associated with the AON domain. Similarly, Darjeeling defines an `aon` clock [hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson:47-50]() and AON-related resets [hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson:139-152]().

Sources:
* [hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson:48-51]()
* [hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson:173-185]()
* [hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson:291-304]()
* [hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson:47-50]()
* [hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson:139-152]()

## Bazel

Bazel is the build system used by OpenTitan. It is a fast, scalable, and multi-language build tool. OpenTitan leverages Bazel for managing dependencies, compiling code, and running tests across hardware, software, and verification components.

The `MODULE.bazel.lock` file [MODULE.bazel.lock:1-20385]() tracks the resolved versions and hashes of external Bazel modules, ensuring reproducible builds. The `opentitan_test` [sw/device/tests/BUILD:30]() and `opentitan_binary` [sw/device/tests/BUILD:29]() rules are custom Bazel macros defined in `rules/opentitan:defs.bzl` that simplify the creation of device-side tests and binaries, respectively. These rules abstract away complexities related to execution environments, linker scripts, and dependency management.

Sources:
* [MODULE.bazel.lock:1-20385]()
* [sw/device/tests/BUILD:29]()
* [sw/device/tests/BUILD:30]()

## CDI (Compound Device Identifier)

CDI refers to the Compound Device Identifier, a cryptographic identity derived during the secure boot process. OpenTitan uses a chain of CDIs (CDI_0, CDI_1) as part of its DICE (Device Identifier Composition Engine) attestation mechanism. These identifiers are derived from measurements of the boot stages and are used to establish trust in the device's software and hardware configuration.

The `dice_chain.h` [sw/device/silicon_creator/lib/cert/dice_chain.h]() header defines structures and functions related to the DICE certificate chain. The `ft_personalize.c` [sw/device/silicon_creator/manuf/base/ft_personalize.c:35-39]() file, part of the manufacturing firmware, includes the generation of CDI_0 and CDI_1 certificates. The `cert_key_id_pair_t` structure [sw/device/silicon_creator/manuf/base/ft_personalize.c:139-150]() is used to manage the endorsement and certificate public key IDs for each CDI in the chain.

Sources:
* [sw/device/silicon_creator/lib/cert/dice_chain.h]()
* [sw/device/silicon_creator/manuf/base/ft_personalize.c:35-39]()
* [sw/device/silicon_creator/manuf/base/ft_personalize.c:139-150]()

## CP (Chip Production) Stage

The Chip Production (CP) stage is an early phase in the manufacturing process where initial provisioning and testing occur, typically at the wafer level. During this stage, basic device identification and configuration data are programmed into the chip's One-Time Programmable (OTP) memory.

The `sram_cp_provision` binary [sw/device/silicon_creator/manuf/base/BUILD:50]() is a RAM-based firmware image executed during the CP stage. Its purpose is to provision the `CreatorSwCfg` and `OwnerSwCfg` partitions of the OTP. The `cp_device_id_header` rule [sw/device/silicon_creator/manuf/base/BUILD:40]() generates a header file containing the device ID specific to the CP stage. The `run_cp` method in the Python orchestrator [sw/host/provisioning/orchestrator/src/ot_dut.py]() is responsible for orchestrating the CP provisioning process on the host side.

Sources:
* [sw/device/silicon_creator/manuf/base/BUILD:40]()
* [sw/device/silicon_creator/manuf/base/BUILD:50]()
* [sw/host/provisioning/orchestrator/src/ot_dut.py]()

## CSRNG (Cryptographically Secure Random Number Generator)

The CSRNG is a hardware IP block responsible for generating high-quality random numbers suitable for cryptographic applications. It typically employs a Deterministic Random Bit Generator (DRBG) construction, often based on a block cipher in counter mode (CTR_DRBG), seeded by a true random number source (e.g., an entropy source).

The `csrng_c_regs` [sw/device/lib/crypto/drivers/BUILD:225]() header provides C register definitions for the CSRNG IP. The `entropy.c` driver [sw/device/lib/crypto/drivers/entropy.c]() interacts with the CSRNG to provide random numbers to the software. The `dma_pkg.sv` [hw/ip/dma/rtl/dma_pkg.sv]() and `dma_reg_pkg.sv` [hw/ip/dma/rtl/dma_reg_pkg.sv]() files, while not directly CSRNG, illustrate how packages define constants and types for hardware modules, similar to how CSRNG's internal components would be defined.

Sources:
* [sw/device/lib/crypto/drivers/BUILD:225]()
* [sw/device/lib/crypto/drivers/entropy.c]()
* [hw/ip/dma/rtl/dma_pkg.sv]()
* [hw/ip/dma/rtl/dma_reg_pkg.sv]()

## DICE (Device Identifier Composition Engine)

DICE is a security architecture that enables a device to cryptographically attest to its identity and configuration. In OpenTitan, DICE is implemented through a chain of measurements and cryptographic derivations, starting from an immutable root of trust (ROM) and extending through subsequent boot stages. This process generates CDIs (Compound Device Identifiers) that reflect the integrity of the loaded software and hardware state.

The `dice_chain.h` [sw/device/silicon_creator/lib/cert/dice_chain.h]() header defines the data structures and functions for managing the DICE certificate chain. The `ft_personalize.c` [sw/device/silicon_creator/manuf/base/ft_personalize.c:39]() firmware is responsible for generating the DICE certificates during the factory personalization stage. The `validate_cwt_dice_chain` function [sw/host/provisioning/ft_lib/src/lib.rs:20]() in the `ft_lib` Rust crate is used on the host side to validate the generated DICE chain.

Sources:
* [sw/device/silicon_creator/lib/cert/dice_chain.h]()
* [sw/device/silicon_creator/manuf/base/ft_personalize.c:39]()
* [sw/host/provisioning/ft_lib/src/lib.rs:20]()

## DIF (Device Interface Function)

DIFs are a set of low-level C functions that provide a hardware abstraction layer for interacting with OpenTitan's peripheral IPs. They encapsulate the register-level access and control logic, allowing software to configure and operate hardware blocks without direct knowledge of their register maps. DIFs are typically autogenerated from HJSON specifications.

For example, the `dif_aes` [sw/device/tests/BUILD:78]() library provides DIFs for the AES IP. Similarly, `dif_flash_ctrl` [sw/device/silicon_creator/manuf/base/BUILD:68]() provides functions for the flash controller. The `opentitan_ip_c_header` Bazel rule (not directly shown in provided files, but mentioned in the prompt's TOC) is used to autogenerate these C headers and their corresponding DIFs.

Sources:
* [sw/device/tests/BUILD:78]()
* [sw/device/silicon_creator/manuf/base/BUILD:68]()

## DMA (Direct Memory Access) Controller

The DMA controller is a hardware IP block that enables data transfers between memory and peripherals without direct CPU intervention. This offloads the CPU, improving system performance. The OpenTitan DMA supports various transfer modes, including memory-to-memory and inline hashing.

The `dma.sv` [hw/ip/dma/rtl/dma.sv:7-50]() file contains the top-level SystemVerilog module for the DMA controller, defining its interfaces and parameters. The `dma_reg_top.sv` [hw/ip/dma/rtl/dma_reg_top.sv]() module handles the register interface for the DMA. The `dma_scoreboard.sv` [hw/ip/dma/dv/env/dma_scoreboard.sv:5-10]() in the verification environment is responsible for checking the correctness of DMA operations by monitoring transactions on the TL-UL interfaces and comparing them against expected behavior.

```mermaid
graph TD
    A["CPU"] -->|"Configures"| B["dma.sv"]
    B -->|"Initiates Transfers"| C["tlul_pkg"]
    C --> D["Memory / Peripherals"]
    D --> C
    C --> B
    B -->|"Interrupts"| A
    B -- "Monitored by" --> E["dma_scoreboard.sv"]
    E -- "Checks against" --> F["dma_seq_item.sv"]
    F -- "Derived from" --> G["dma.hjson"]

    subgraph Hardware
        B
        C
        D
    end

    subgraph Verification
        E
        F
    end

    subgraph Configuration
        G
    end
```
Sources:
* [hw/ip/dma/rtl/dma.sv:7-50]()
* [hw/ip/dma/rtl/dma_reg_top.sv]()
* [hw/ip/dma/dv/env/dma_scoreboard.sv:5-10]()
* [hw/ip/dma/data/dma.hjson]()
* [hw/ip/dma/dv/env/dma_seq_item.sv]()

## Earl Grey

Earl Grey is one of OpenTitan's primary chip designs, representing a specific configuration of IP blocks, clocking, reset, and memory maps. It serves as a concrete implementation target for hardware and software development.

The `top_earlgrey.hjson` [hw/top_earlgrey/data/top_earlgrey.hjson]() file defines the high-level configuration for the Earl Grey chip. This HJSON is processed by `topgen.py` [util/topgen.py:69-71]() to generate the SystemVerilog RTL (`top_earlgrey.sv` [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv]()) and other artifacts. The `EARLGREY_TEST_ENVS` [sw/device/tests/BUILD:24]() Bazel variable defines the set of execution environments (e.g., Verilator, FPGA, QEMU) supported for Earl Grey tests.

Sources:
* [hw/top_earlgrey/data/top_earlgrey.hjson]()
* [util/topgen.py:69-71]()
* [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv]()
* [sw/device/tests/BUILD:24]()

## English Breakfast

English Breakfast is another OpenTitan chip design, often representing a minimal or specialized configuration compared to Earl Grey or Darjeeling. It is used for specific testing or development purposes where a full-featured chip is not required.

The `top_englishbreakfast.gen.hjson` [hw/top_englishbreakfast/data/autogen/top_englishbreakfast.gen.hjson]() file contains the autogenerated HJSON configuration for the English Breakfast chip. The `is_english_breakfast` Bazel configuration [sw/device/tests/BUILD:199]() allows conditional compilation or selection of dependencies based on whether the target is English Breakfast.

Sources:
* [hw/top_englishbreakfast/data/autogen/top_englishbreakfast.gen.hjson]()
* [sw/device/tests/BUILD:199]()

## Entropy Source

The Entropy Source (ES) is a hardware IP block that generates true random numbers from a physical source, such as a ring oscillator or thermal noise. It includes health tests to ensure the quality and unpredictability of the generated entropy, making it suitable for seeding the CSRNG and other cryptographic operations.

The `entropy_src_c_regs` [sw/device/lib/crypto/drivers/BUILD:227]() header provides C register definitions for the Entropy Source. The `entropy.c` driver [sw/device/lib/crypto/drivers/entropy.c]() provides software access to the ES. The `entropy_testutils` [sw/device/tests/BUILD:200]() library contains utility functions for testing the Entropy Source.

Sources:
* [sw/device/lib/crypto/drivers/BUILD:227]()
* [sw/device/lib/crypto/drivers/entropy.c]()
* [sw/device/tests/BUILD:200]()

## FT (Factory Test) Stage

The Factory Test (FT) stage is a critical phase in the manufacturing process where comprehensive testing, individualization, and personalization of the chip occur. This includes programming unique device identifiers, cryptographic keys, and certificates into OTP and flash memory, and transitioning the device to a mission mode lifecycle state.

The `sram_ft_individualize` binary [sw/device/silicon_creator/manuf/base/BUILD:165]() is a RAM-based firmware image executed during the FT stage to perform individualization tasks. The `ft_personalize.c` [sw/device/silicon_creator/manuf/base/ft_personalize.c]() firmware handles the generation and storage of certificates. The `ft_lib` Rust crate [sw/host/provisioning/ft_lib/src/lib.rs]() provides host-side functions like `run_sram_ft_individualize` [sw/host/provisioning/ft_lib/src/lib.rs:84]() and `test_exit` [sw/host/provisioning/ft_lib/src/lib.rs:150]() to interact with the device during the FT stage. The `orchestrator.py` [sw/host/provisioning/orchestrator/src/ot_dut.py]() script orchestrates the entire FT process.

Sources:
* [sw/device/silicon_creator/manuf/base/BUILD:165]()
* [sw/device/silicon_creator/manuf/base/ft_personalize.c]()
* [sw/host/provisioning/ft_lib/src/lib.rs]()
* [sw/host/provisioning/ft_lib/src/lib.rs:84]()
* [sw/host/provisioning/ft_lib/src/lib.rs:150]()
* [sw/host/provisioning/orchestrator/src/ot_dut.py]()

## HJSON

HJSON is a human-friendly JSON format used extensively in OpenTitan for hardware specifications, configuration files, and build definitions. It allows for comments, unquoted keys, and other features that improve readability compared to standard JSON.

The `topgen.py` [util/topgen.py:69-71]() script takes HJSON files, such as `top_earlgrey.hjson` [hw/top_earlgrey/data/top_earlgrey.hjson]() or `top_darjeeling.hjson` [hw/top_darjeeling/data/top_darjeeling.hjson](), as input to generate the top-level RTL and other derived files. The `ipgen_hjson_render` function [util/topgen.py:135]() in `topgen.py` is responsible for rendering IP HJSON templates.

Sources:
* [util/topgen.py:69-71]()
* [hw/top_earlgrey/data/top_earlgrey.hjson]()
* [hw/top_darjeeling/data/top_darjeeling.hjson]()
* [util/topgen.py:135]()

## HMAC (Keyed-Hash Message Authentication Code)

HMAC is a cryptographic primitive that combines a secret key with a hash function (e.g., SHA-256) to produce a message authentication code. It is used to verify both the data integrity and the authenticity of a message. OpenTitan includes a dedicated HMAC hardware accelerator.

The `hmac.c` driver [sw/device/lib/crypto/drivers/hmac.c]() provides software access to the HMAC hardware IP. The `hmac_digest_t` structure [sw/device/silicon_creator/manuf/base/ft_personalize.c:130]() is used to represent an HMAC digest, for example, in the context of measuring OTP partitions during personalization. The `hmac_digest_t` is also used for `owner_history_hash` [sw/device/silicon_creator/rom_ext/rom_ext.c:107]() in the ROM_EXT.

Sources:
* [sw/device/lib/crypto/drivers/hmac.c]()
* [sw/device/silicon_creator/manuf/base/ft_personalize.c:130]()
* [sw/device/silicon_creator/rom_ext/rom_ext.c:107]()

## IP (Intellectual Property) Block

An IP block refers to a reusable component of a hardware design, such as a CPU core, a memory controller, or a cryptographic accelerator. OpenTitan's chip designs are composed of numerous IP blocks, each with its own specification, RTL implementation, and verification environment.

The `hw/ip` directory contains the source code for all individual IP blocks. The `dma` IP block, for instance, has its RTL in `hw/ip/dma/rtl/dma.sv` [hw/ip/dma/rtl/dma.sv]() and its HJSON specification in `hw/ip/dma/data/dma.hjson` [hw/ip/dma/data/dma.hjson](). The `topgen.py` script [util/topgen.py:177-187]() uses the `IpBlockRenderer` to render IP templates and generate IP-specific files.

Sources:
* [hw/ip/dma/rtl/dma.sv]()
* [hw/ip/dma/data/dma.hjson]()
* [util/topgen.py:177-187]()

## LC (Lifecycle) State

The lifecycle (LC) state of an OpenTitan chip defines its operational mode and the security policies enforced. Chips transition through various LC states (e.g., `TEST_LOCKED0`, `DEV`, `PROD`, `RMA`) during manufacturing, development, and deployment. Each state gates access to debug features, provisioning capabilities, and other sensitive operations.

The `DifLcCtrlState` enum [sw/host/provisioning/ft_lib/src/lib.rs:35]() in the `ft_lib` Rust crate represents the different lifecycle states. The `trigger_lc_transition` function [sw/host/provisioning/ft_lib/src/lib.rs:61]() is used to initiate a lifecycle state transition. The `lc_state` variable [sw/device/silicon_creator/rom_ext/rom_ext.c:91]() in the ROM_EXT stores the current lifecycle state of the chip.

Sources:
* [sw/host/provisioning/ft_lib/src/lib.rs:35]()
* [sw/host/provisioning/ft_lib/src/lib.rs:61]()
* [sw/device/silicon_creator/rom_ext/rom_ext.c:91]()

## OTP (One-Time Programmable) Memory

OTP memory is a type of non-volatile memory that can be programmed only once. In OpenTitan, OTP is used to store critical, immutable configuration data, such as device unique identifiers, cryptographic keys, and lifecycle state information. Once programmed, the data cannot be altered.

The `otp_ctrl_c_regs` [hw/top/otp_ctrl_c_regs]() header provides C register definitions for the OTP controller. The `otp_image` Bazel rule [sw/device/tests/BUILD:15]() is used to generate OTP images for testing. The `otp_read32` function [sw/device/silicon_creator/rom_ext/rom_ext.c:153]() is used by the ROM_EXT to read 32-bit words from OTP. The `kDiceMeasuredOtpPartitionMaxSizeIn32bitWords` constant [sw/device/silicon_creator/manuf/base/ft_personalize.c:67-75]() defines the maximum size of an OTP partition measured for DICE.

Sources:
* [hw/top/otp_ctrl_c_regs]()
* [sw/device/tests/BUILD:15]()
* [sw/device/silicon_creator/rom_ext/rom_ext.c:153]()
* [sw/device/silicon_creator/manuf/base/ft_personalize.c:67-75]()

## OTTF (OpenTitan Test Framework)

The OpenTitan Test Framework (OTTF) is a device-side testing framework that provides a standardized way to write and execute tests on OpenTitan hardware. It includes utilities for logging, error checking, and interacting with host-side test harnesses.

The `ottf_main` [sw/device/tests/BUILD:82]() and `ottf_alerts` [sw/device/tests/BUILD:81]() libraries are core components of the OTTF, providing the main entry point and alert handling mechanisms for device-side tests. The `OTTF_DEFINE_TEST_CONFIG` macro [sw/device/silicon_creator/manuf/base/ft_personalize.c:111-117]() is used to configure test-specific parameters, such as console type and GPIO indicators.

Sources:
* [sw/device/tests/BUILD:82]()
* [sw/device/tests/BUILD:81]()
* [sw/device/silicon_creator/manuf/base/ft_personalize.c:111-117]()

## Owner Block

The owner block is a data structure stored in flash memory that contains configuration and cryptographic material related to the device owner. This includes owner-specific keys, boot policies, and other settings that govern the behavior of the device after the ROM_EXT has loaded.

The `owner_block.h` [sw/device/silicon_creator/lib/ownership/owner_block.h]() header defines the structure of the owner block. The `owner_config_t` variable [sw/device/silicon_creator/rom_ext/rom_ext.c:97]() in the ROM_EXT stores the parsed owner configuration. The `owner_block.c` [sw/device/silicon_creator/lib/ownership/owner_block.c]() file contains functions for managing and verifying the owner block.

Sources:
* [sw/device/silicon_creator/lib/ownership/owner_block.h]()
* [sw/device/silicon_creator/rom_ext/rom_ext.c:97]()
* [sw/device/silicon_creator/lib/ownership/owner_block.c]()

## RACL (Register Access Control List)

RACLs are hardware-enforced access control mechanisms for registers within IP blocks. They define which agents (e.g., CPU, DMA) can read, write, or execute specific registers, often based on the current lifecycle state or other security policies. RACLs are crucial for preventing unauthorized access to sensitive configuration or data.

The `dma.sv` [hw/ip/dma/rtl/dma.sv:18-22]() module includes parameters for `EnableRacl` and `RaclErrorRsp`, indicating its support for RACLs. The `dma_reg_top.sv` [hw/ip/dma/rtl/dma_reg_top.sv]() module instantiates the RACL logic for the DMA's registers. The `topgen.py` script [util/topgen.py:51]() uses `amend_racl` to integrate RACL policies into the top-level design. The `racl_config` field [hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson:13]() in the top-level HJSON specifies the RACL configuration file.

Sources:
* [hw/ip/dma/rtl/dma.sv:18-22]()
* [hw/ip/dma/rtl/dma_reg_top.sv]()
* [util/topgen.py:51]()
* [hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson:13]()

## ROM (Read-Only Memory)

The ROM is the immutable first-stage bootloader of the OpenTitan chip. It is the hardware root of trust, responsible for initializing the system, performing critical security checks, and verifying and loading the ROM_EXT. The ROM's code is fixed during manufacturing and cannot be updated.

The `rom_ext_check_rom_expectations` function [sw/device/silicon_creator/rom_ext/rom_ext.c:140]() in the ROM_EXT verifies that the ROM has left the system in an expected state. The `_rom_chip_info_start` symbol [sw/device/silicon_creator/rom_ext/rom_ext.c:84]() points to the chip information structure stored in ROM.

Sources:
* [sw/device/silicon_creator/rom_ext/rom_ext.c:140]()
* [sw/device/silicon_creator/rom_ext/rom_ext.c:84]()

## ROM_EXT (ROM Extension)

The ROM_EXT is the second-stage bootloader in OpenTitan's secure boot chain. It is loaded and verified by the immutable ROM. The ROM_EXT is typically stored in flash memory and can be updated, allowing for flexible boot policies and feature enhancements. It is responsible for further system initialization, loading owner firmware, and handling boot services.

The `rom_ext_main` function [sw/device/silicon_creator/rom_ext/rom_ext.c]() is the entry point for the ROM_EXT. The `kRomExtSizeInPages` [sw/device/silicon_creator/rom_ext/rom_ext.c:70]() constant defines the size of the ROM_EXT in flash pages. The `EARLGREY_SILICON_OWNER_ROM_EXT_ENVS` [sw/device/tests/BUILD:23]() Bazel variable specifies execution environments for ROM_EXT tests on Earl Grey silicon.

```mermaid
graph TD
    A["rom_start.S"] -->|"Verifies & Loads"| B["rom_ext_main"]
    B -->|"Initializes System"| C["Hardware Peripherals"]
    B -->|"Verifies & Loads"| D["Owner Firmware"]
    B -->|"Handles"| E["Boot Services"]
    B -- "Uses" --> F["owner_block.h"]
    F -- "Stored in" --> G["Flash Memory"]

    subgraph Secure Boot Chain
        A
        B
        D
    end

    subgraph ROM_EXT Responsibilities
        C
        E
        F
        G
    end
```
Sources:
* [sw/device/silicon_creator/rom_ext/rom_ext.c]()
* [sw/device/silicon_creator/rom_ext/rom_ext.c:70]()
* [sw/device/tests/BUILD:23]()

## SRAM (Static Random-Access Memory)

SRAM is a type of volatile memory used for high-speed data storage. In OpenTitan, SRAM is used for various purposes, including CPU instruction and data caches, and for loading small, temporary programs like manufacturing firmware.

The `sram_cp_provision` [sw/device/silicon_creator/manuf/base/BUILD:50]() and `sram_ft_individualize` [sw/device/silicon_creator/manuf/base/BUILD:165]() binaries are examples of SRAM-based programs. These programs are loaded into SRAM and executed to perform specific tasks during manufacturing. The `SRAM_MAGIC_SP_EXECUTION_DONE` constant [sw/host/provisioning/ft_lib/src/lib.rs:31]() is a magic value used to indicate the successful completion of an SRAM program.

Sources:
* [sw/device/silicon_creator/manuf/base/BUILD:50]()
* [sw/device/silicon_creator/manuf/base/BUILD:165]()
* [sw/host/provisioning/ft_lib/src/lib.rs:31]()

## TL-UL (TileLink-Uncached Lightweight)

TL-UL is a lightweight, uncached variant of the TileLink interconnect protocol. It is used as the primary on-chip bus for communication between the CPU, memory, and peripheral IP blocks in OpenTitan. TL-UL defines the handshake signals and data transfer mechanisms for these interactions.

The `tlul_pkg` [hw/ip/dma/rtl/dma.sv:8]() SystemVerilog package defines the types and constants for the TL-UL protocol. The `dma.sv` [hw/ip/dma/rtl/dma.sv:39-46]() module exposes TL-UL interfaces for device, host, and CTN (Chip-to-Network) communication. The `dma_scoreboard.sv` [hw/ip/dma/dv/env/dma_scoreboard.sv:14]() monitors TL-UL transactions on the source and destination interfaces to verify DMA behavior.

Sources:
* [hw/ip/dma/rtl/dma.sv:8]()
* [hw/ip/dma/rtl/dma.sv:39-46]()
* [hw/ip/dma/dv/env/dma_scoreboard.sv:14]()

## topgen.py

`topgen.py` is a Python script used to generate the top-level SystemVerilog RTL and other derived files for OpenTitan chip designs (e.g., Earl Grey, Darjeeling). It takes a high-level HJSON configuration file as input and orchestrates the instantiation and interconnection of various IP blocks, clocks, resets, and crossbar configurations.

The script's main function is `generate_top` [util/topgen.py:177-187](), which renders the top-level template. Key steps in the generation process include `amend_alert`, `amend_interrupt`, `amend_racl`, and `amend_resets` [util/topgen/merge.py](), which modify and connect various signals based on the HJSON configuration. The script also handles the generation of DV (Design Verification) artifacts via `gen_dv` [util/topgen/gen_dv.py]() and documentation via `gen_top_docs` [util/topgen/gen_top_docs.py]().

Sources:
* [util/topgen.py:177-187]()
* [util/topgen/merge.py]()
* [util/topgen/gen_dv.py]()
* [util/topgen/gen_top_docs.py]()

## UDS (Unique Device Secret)

The UDS is a unique, cryptographically strong secret provisioned into each OpenTitan device during manufacturing. It serves as the root of cryptographic identity for the device and is used to derive other keys and identifiers, such as the CDI chain, through a process known as DICE (Device Identifier Composition Engine).

The `uds.h` [sw/device/silicon_creator/lib/cert/uds.h]() header defines structures and functions related to the UDS. The `ft_personalize.c` [sw/device/silicon_creator/manuf/base/ft_personalize.c:37]() firmware is responsible for generating the UDS certificate during the factory personalization stage. The `uds_key_ids` structure [sw/device/silicon_creator/manuf/base/ft_personalize.c:140-143]() manages the endorsement and certificate public key IDs for the UDS.

Sources:
* [sw/device/silicon_creator/lib/cert/uds.h]()
* [sw/device/silicon_creator/manuf/base/ft_personalize.c:37]()
* [sw/device/silicon_creator/manuf/base/ft_personalize.c:140-143]()

## UVM (Universal Verification Methodology)

UVM is a standardized methodology for verifying hardware designs. OpenTitan extensively uses UVM for IP-level and chip-level verification. It provides a framework for creating reusable, scalable, and robust testbenches, including components like sequencers, drivers, monitors, and scoreboards.

The `cip_base_scoreboard` [hw/ip/dma/dv/env/dma_scoreboard.sv:5]() is a base class for UVM scoreboards, providing common functionality for checking expected behavior. The `dma_scoreboard` [hw/ip/dma/dv/env/dma_scoreboard.sv:5-10]() extends this base class to verify the DMA IP. The `dma_base_vseq` [hw/ip/dma/dv/env/seq_lib/dma_base_vseq.sv]() is a base virtual sequence for the DMA, defining common test sequences.

Sources:
* [hw/ip/dma/dv/env/dma_scoreboard.sv:5]()
* [hw/ip/dma/dv/env/dma_scoreboard.sv:5-10]()
* [hw/ip/dma/dv/env/seq_lib/dma_base_vseq.sv]()