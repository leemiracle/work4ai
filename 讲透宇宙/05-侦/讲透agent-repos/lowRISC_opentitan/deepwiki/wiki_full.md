# Page: OpenTitan Overview

# OpenTitan Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [ci/scripts/check-generated.sh](ci/scripts/check-generated.sh)
- [doc/contributing/README.md](doc/contributing/README.md)
- [doc/contributing/detailed_contribution_guide/README.md](doc/contributing/detailed_contribution_guide/README.md)
- [doc/contributing/doc/README.md](doc/contributing/doc/README.md)
- [doc/contributing/hw/design.md](doc/contributing/hw/design.md)
- [doc/images/ottemple.svg](doc/images/ottemple.svg)
- [doc/project_governance/useraccounts.md](doc/project_governance/useraccounts.md)
- [hw/Makefile](hw/Makefile)
- [hw/ip/README.md](hw/ip/README.md)
- [hw/ip/lc_ctrl/lc_ctrl_pkg.core](hw/ip/lc_ctrl/lc_ctrl_pkg.core)
- [hw/ip/soc_dbg_ctrl/data/soc_dbg_ctrl_sec_cm_testplan.hjson](hw/ip/soc_dbg_ctrl/data/soc_dbg_ctrl_sec_cm_testplan.hjson)
- [hw/top_darjeeling/README.md](hw/top_darjeeling/README.md)
- [hw/top_earlgrey/README.md](hw/top_earlgrey/README.md)
- [hw/top_earlgrey/doc/datasheet.md](hw/top_earlgrey/doc/datasheet.md)
- [hw/top_earlgrey/doc/design/README.md](hw/top_earlgrey/doc/design/README.md)
- [hw/top_earlgrey/doc/top_earlgrey_block_diagram.svg](hw/top_earlgrey/doc/top_earlgrey_block_diagram.svg)
- [hw/top_englishbreakfast/README.md](hw/top_englishbreakfast/README.md)
- [util/design/gen-lfsr-seed.py](util/design/gen-lfsr-seed.py)
- [util/design/gen-top-docs.py](util/design/gen-top-docs.py)
- [util/design/lib/LcStEnc.py](util/design/lib/LcStEnc.py)
- [util/design/lib/common.py](util/design/lib/common.py)
- [util/design/lib/common_test.py](util/design/lib/common_test.py)
- [util/design/sparse-fsm-encode.py](util/design/sparse-fsm-encode.py)
- [util/reggen/ip_block.py](util/reggen/ip_block.py)
- [util/topgen/secure_prng.py](util/topgen/secure_prng.py)
- [util/topgen/secure_prng_test.py](util/topgen/secure_prng_test.py)

</details>



## Purpose and Scope

OpenTitan is an open-source silicon Root of Trust (RoT) platform designed to provide transparent, high-quality, and cryptographically secure hardware foundations for chips and systems. Developed under the governance of lowRISC C.I.C., the OpenTitan project encompasses production-grade hardware IP blocks, SoC integration scripts, a comprehensive embedded software stack (including a multi-stage secure bootloader, cryptographic libraries, and test frameworks), and rigorous verification environments.

This parent page introduces the OpenTitan project, its major chip configurations, project governance, and the high-level architecture of its hardware and software ecosystems. For detailed setup guides, see [Getting Started](#1.1). For repository layout and contribution policies, see [Repository Layout and Contribution Workflow](#1.2).

Sources: [hw/top_earlgrey/doc/design/README.md:1-18](), [doc/project_governance/useraccounts.md:1-15]()

---

## Key Chip Designs

OpenTitan supports multiple top-level System-on-Chip (SoC) architectures, each tailored for different deployment targets, feature sets, and silicon technologies:

1. **Earl Grey (`top_earlgrey`)**: The flagship discrete secure microcontroller architecture. Earl Grey integrates an Ibex RISC-V CPU core supporting both RV32I and CHERIoT base ISAs, Resistive RAM (RRAM) as on-chip non-volatile memory, extensive cryptographic accelerators (`aes`, `hmac`, `kmac`, `otbn`), and full I/O peripherals including `usbdev` and `i2c` [hw/top_earlgrey/doc/datasheet.md:1-130]().
2. **Darjeeling (`top_darjeeling`)**: A streamlined top-level configuration designed for integrated SoC scenarios, featuring advanced Resource Access Control List (`racl_ctrl`) policies and specialized memory controllers [hw/Makefile:56]().
3. **English Breakfast (`top_englishbreakfast`)**: A reduced-scale reference top-level configuration used primarily for lightweight simulation, CI flows, and verification of core IP integration [hw/Makefile:56]().

**Top-Level Generation Architecture**

```mermaid
graph TB
    subgraph "Configuration Input Space"
        TOP_HJSON["top_earlgrey.hjson<br/>(hw/top_earlgrey/data/)"]
        IP_HJSON["ip_block.hjson<br/>(hw/ip/*/data/)"]
    end
    
    subgraph "Code Generation Engine"
        TOPGEN["topgen.py<br/>(util/topgen.py)"]
        MERGE["merge.py<br/>(util/topgen/merge.py)"]
        TLGEN["tlgen.py<br/>(util/tlgen.py)"]
    end
    
    subgraph "Generated RTL and Software"
        TOP_RTL["top_earlgrey.sv<br/>(hw/top_earlgrey/rtl/autogen/)"]
        XBAR["xbar_main.sv<br/>(hw/top_earlgrey/rtl/autogen/)"]
        C_HEADER["top_earlgrey.h<br/>(hw/top_earlgrey/sw/autogen/)"]
    end
    
    TOP_HJSON --> TOPGEN
    IP_HJSON --> TOPGEN
    TOPGEN --> MERGE
    TOPGEN --> TLGEN
    TLGEN --> XBAR
    MERGE --> TOP_RTL
    TOPGEN --> C_HEADER
```

Sources: [hw/Makefile:56-130](), [util/topgen.py:1-50](), [hw/top_earlgrey/doc/design/README.md:1-28]()

---

## Project Governance and Participation

OpenTitan is developed transparently as an open-source project managed by lowRISC C.I.C. Contributors participate either as **Partner Individuals** (designated representatives of project partner organizations) or as **Individual Collaborators** (independent contributors) [doc/project_governance/useraccounts.md:1-35](). 

All contributions are governed by the OpenTitan Contributor License Agreement (CLA), ensuring clear intellectual property rights and maintaining compliance with open-source licensing standards. Security vulnerabilities are handled through a responsible disclosure policy overseen by the security team [SECURITY.md:1-13]().

Sources: [doc/project_governance/useraccounts.md:1-44](), [SECURITY.md:1-13]()

---

## High-Level Architecture of Hardware IP Ecosystem and Software Stack

The OpenTitan platform is structured around a Comportable peripheral architecture where hardware IP blocks adhere to strict design guidelines for bus interfaces (`tlul`), interrupts, alerts, and power domains [hw/top_earlgrey/doc/design/README.md:15-52]().

### Hardware Ecosystem
* **Security & Cryptography**: Hardware accelerators for AES (`aes`), HMAC (`hmac`), KMAC (`kmac`), OTBN (`otbn`), and true random number generation (`entropy_src`, `csrng`, `edn`) [hw/ip/README.md:1-39]().
* **System & Control**: Central processing unit (`rv_core_ibex`), lifecycle controller (`lc_ctrl`), one-time programmable memory controller (`otp_ctrl`), and flash/RRAM controllers [hw/ip/README.md:1-39]().

### Software Stack
The software stack is organized into distinct security domains, starting from the immutable hardware ROM and progressing through second-stage bootloaders to application firmware [sw/device/silicon_creator/rom/rom.c:1-50]().

**Secure Boot Flow and Verification Architecture**

```mermaid
graph TD
    subgraph "Immutable ROM Execution Space"
        START["rom_start.S<br/>(sw/device/silicon_creator/rom/)"]
        MAIN["rom_main()<br/>(sw/device/silicon_creator/rom/rom.c)"]
        VERIFY["rom_verify()<br/>(sw/device/silicon_creator/rom/rom.c)"]
    end

    subgraph "Verification Libraries"
        SIG["sigverify()<br/>(sw/device/silicon_creator/lib/sigverify/)"]
        KEYS["sigverify_otp_keys.h<br/>(sw/device/silicon_creator/lib/sigverify/)"]
    end

    subgraph "Second-Stage Boot"
        ROM_EXT["rom_ext_main()<br/>(sw/device/silicon_creator/rom_ext/)"]
    end

    START --> MAIN
    MAIN --> VERIFY
    VERIFY --> SIG
    SIG --> KEYS
    VERIFY -->|"Success"| ROM_EXT
```

Sources: [sw/device/silicon_creator/rom/rom.c:1-60](), [sw/device/silicon_creator/rom/rom_start.S:1-40](), [sw/device/silicon_creator/lib/sigverify/sigverify.c:1-50]()

---

## Child Sections

For detailed information on setting up and contributing to OpenTitan, consult the child sections:
- [Getting Started](#1.1) — Setup guides for FPGA (CW310/CW340) and Verilator, building software, toolchain installation, and documentation tooling.
- [Repository Layout and Contribution Workflow](#1.2) — Mapping of top-level directories (`hw/`, `sw/`, `util/`, `rules/`, `signing/`, `site/`, `release/`) and code review conventions.

Sources: [hw/top_earlgrey/doc/design/README.md:1-18](), [doc/contributing/README.md:1-20]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/monthly.yml](.github/workflows/monthly.yml)
- [compile_flags.txt](compile_flags.txt)
- [doc/contributing/bazel_notes.md](doc/contributing/bazel_notes.md)
- [doc/contributing/fpga/debugging_with_ila.md](doc/contributing/fpga/debugging_with_ila.md)
- [doc/contributing/fpga/get_a_board.md](doc/contributing/fpga/get_a_board.md)
- [doc/contributing/fpga/ref_manual_fpga.md](doc/contributing/fpga/ref_manual_fpga.md)
- [doc/contributing/system_list.md](doc/contributing/system_list.md)
- [doc/getting_started/build_sw.md](doc/getting_started/build_sw.md)
- [doc/getting_started/ci_fpga_bistream_archive_artifact.png](doc/getting_started/ci_fpga_bistream_archive_artifact.png)
- [doc/getting_started/cw340-bottom-lowres.webp](doc/getting_started/cw340-bottom-lowres.webp)
- [doc/getting_started/cw340-bottom.webp](doc/getting_started/cw340-bottom.webp)
- [doc/getting_started/cw340-top-lowres.webp](doc/getting_started/cw340-top-lowres.webp)
- [doc/getting_started/cw340-top.webp](doc/getting_started/cw340-top.webp)
- [doc/getting_started/hyperdebug_setup.webp](doc/getting_started/hyperdebug_setup.webp)
- [doc/getting_started/install_vivado/README.md](doc/getting_started/install_vivado/README.md)
- [doc/getting_started/setup_fpga.md](doc/getting_started/setup_fpga.md)
- [doc/getting_started/setup_verilator.md](doc/getting_started/setup_verilator.md)
- [doc/getting_started/using_openocd.md](doc/getting_started/using_openocd.md)
- [hw/ip/otbn/dv/uvm/get-toolchain-paths.sh](hw/ip/otbn/dv/uvm/get-toolchain-paths.sh)
- [hw/ip/usbdev/doc/programmers_guide.md](hw/ip/usbdev/doc/programmers_guide.md)
- [hw/top_earlgrey/util/vivado_hook_synth_design_pre.tcl](hw/top_earlgrey/util/vivado_hook_synth_design_pre.tcl)
- [hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl](hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl)
- [hw/top_earlgrey/util/vivado_setup_hooks.tcl](hw/top_earlgrey/util/vivado_setup_hooks.tcl)
- [rules/BUILD](rules/BUILD)
- [rules/actions.bzl](rules/actions.bzl)
- [rules/certificates.bzl](rules/certificates.bzl)
- [rules/cross_platform.bzl](rules/cross_platform.bzl)
- [rules/quality.bzl](rules/quality.bzl)
- [sw/device/examples/teacup_demos/data/BUILD](sw/device/examples/teacup_demos/data/BUILD)
- [sw/device/lib/base/freestanding/BUILD](sw/device/lib/base/freestanding/BUILD)
- [sw/device/lib/base/freestanding/string.h](sw/device/lib/base/freestanding/string.h)
- [sw/device/lib/crt/BUILD](sw/device/lib/crt/BUILD)
- [sw/device/lib/crt/crt.S](sw/device/lib/crt/crt.S)
- [sw/device/lib/dif/dif_rv_core_ibex.c](sw/device/lib/dif/dif_rv_core_ibex.c)
- [sw/device/silicon_creator/manuf/tests/sram_empty_functest.c](sw/device/silicon_creator/manuf/tests/sram_empty_functest.c)
- [sw/device/silicon_creator/manuf/tests/sram_exec_test.c](sw/device/silicon_creator/manuf/tests/sram_exec_test.c)
- [sw/device/tests/crt_test.c](sw/device/tests/crt_test.c)
- [sw/device/tests/rv_core_ibex_epmp_test.c](sw/device/tests/rv_core_ibex_epmp_test.c)
- [third_party/coremark/top_earlgrey/BUILD](third_party/coremark/top_earlgrey/BUILD)
- [third_party/coremark/top_earlgrey/core_portme.c](third_party/coremark/top_earlgrey/core_portme.c)
- [third_party/coremark/top_earlgrey/ee_printf.c](third_party/coremark/top_earlgrey/ee_printf.c)
- [third_party/lowrisc/BUILD](third_party/lowrisc/BUILD)
- [third_party/lowrisc/BUILD.lowrisc_cheriot_toolchain.bazel](third_party/lowrisc/BUILD.lowrisc_cheriot_toolchain.bazel)
- [third_party/lowrisc/BUILD.lowrisc_rv32imcb_toolchain.bazel](third_party/lowrisc/BUILD.lowrisc_rv32imcb_toolchain.bazel)
- [third_party/lowrisc/extensions.bzl](third_party/lowrisc/extensions.bzl)
- [third_party/lowrisc/toolchain.bzl](third_party/lowrisc/toolchain.bzl)
- [toolchain/BUILD](toolchain/BUILD)

</details>



## Purpose and Scope
This page provides comprehensive setup and execution guides for getting started with the OpenTitan project. It details the installation of toolchains, setting up simulation environments using Verilator, configuring and running hardware on FPGA boards (ChipWhisperer CW310 and CW340), building and testing device software via Bazel, and working with documentation site tooling.

Sources: [doc/getting_started/setup_fpga.md:1-17](), [doc/getting_started/setup_verilator.md:1-9](), [doc/getting_started/build_sw.md:1-10]()

---

## Toolchain Installation and Configuration

OpenTitan utilizes custom-built LLVM/Clang toolchains targeting RV32IMCB (RISC-V 32-bit with integer, multiplication, compression, and bitmanipulation extensions) and CHERIOT architectures. Toolchain dependencies are declared via Bazel module extensions and external repositories [third_party/lowrisc/extensions.bzl:26-28]().

The core compilation toolchain is defined in `toolchain/BUILD` [toolchain/BUILD:149-161](), wiring actions such as C/C++ compilation, assembly, and archiving to the binaries supplied by `@lowrisc_rv32imcb_toolchain`.

```mermaid
graph TD
    subgraph "External Repositories"
        A["@lowrisc_rv32imcb_toolchain"] -->|Provides Binaries| C["cc_tool_map"]
        B["@lowrisc_cheriot_toolchain"] -->|Provides Binaries| D["cheriot_tool_map"]
    end
    subgraph "Toolchain Definitions"
        C -->|Configures| E["cc_toolchain_opentitan"]
        D -->|Configures| F["cc_toolchain_cheriot"]
    end
    subgraph "Platform Targets"
        E -->|Targets| G["opentitan_platform"]
        F -->|Targets| H["cheriot_platform"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Toolchain architecture mapping Bazel tool maps to target platforms.*

Sources: [toolchain/BUILD:64-161](), [third_party/lowrisc/extensions.bzl:1-28]()

---

## Verilator Simulation Environment

Verilator compiles synthesizable SystemVerilog/Verilog RTL into a cycle-accurate C++ simulation model (`Vchip_sim_tb`) [doc/getting_started/setup_verilator.md:7-8](). 

### Setting Up and Running Simulations
Users can execute tests on the Verilator simulation model using Bazel [doc/getting_started/setup_verilator.md:47-66](). When a test such as `uart_smoketest_sim_verilator` is invoked, Bazel delegates simulation orchestration to `opentitantool` [doc/getting_started/setup_verilator.md:75-76]().

```mermaid
graph TD
    subgraph "Bazel Execution Space"
        T["bazel test //sw/device/tests:uart_smoketest_sim_verilator"] -->|Spawns| OT["opentitantool"]
    end
    subgraph "Simulation Engine"
        OT -->|Loads Memory Images| V["Vchip_sim_tb"]
        V -->|Rom Image| ROM["test_rom_sim_verilator.scr.39.vmem"]
        V -->|Flash Image| FL["uart_smoketest_prog_sim_verilator.64.scr.vmem"]
        V -->|OTP Image| OTP["img_rma.vmem"]
    end
    subgraph "IO & Monitoring"
        V -->|UART / GPIO Pipes| MON["Host Console / FIFO Logs"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: Data flow and execution path for Verilator simulation targets.*

Sources: [doc/getting_started/setup_verilator.md:1-76]()

---

## FPGA Setup and Bitstream Management

For hardware evaluation without an ASIC tapeout, OpenTitan supports FPGA platforms including the ChipWhisperer CW310 and CW340 boards [doc/getting_started/setup_fpga.md:5-18]().

### Obtaining Bitstreams
Bitstreams can either be downloaded from the public Google Cloud Storage (GCS) cache bucket [doc/getting_started/setup_fpga.md:35-37]() or built locally via Bazel and FuseSoC [doc/getting_started/setup_fpga.md:73-85]().

```sh
export BOARD=cw340
export INTERFACE=hyper340
bazel build //hw/bitstream/vivado:fpga_${BOARD}_test_rom
```

### Vivado Build Optimizations
To speed up FPGA synthesis and implementation, a build-time optimized flow is configured in `hw/top_earlgrey/util/vivado_setup_hooks.tcl` and `hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl` [doc/getting_started/setup_fpga.md:95-100](), [hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl:16-33](). If timing closure fails by a marginal amount, the pre-write hook automatically triggers `phys_opt_design` and re-routes [hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl:16-27]().

Sources: [doc/getting_started/setup_fpga.md:1-134](), [hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl:1-40]()

---

## Building and Testing Software

All device and host software is managed through Bazel [doc/getting_started/build_sw.md:8](). 

### Automatic and Manual Bazel Invocation
Users can invoke Bazel via the repository wrapper script `bazelisk.sh`:
```console
$REPO_TOP/bazelisk.sh test --test_output=streamed //sw/device/tests:uart_smoketest_sim_verilator
```

### Test Tags and Filtering
Bazel test targets are categorized using descriptive tags to enable selective execution [doc/getting_started/build_sw.md:112-128]().
* `cw340`: Requires a connected CW340 FPGA board.
* `verilator`: Requires building the Verilator simulation model.
* `vivado`: Depends on Xilinx Vivado licenses and tooling.
* `broken`: Excluded from normal CI/CD pipelines due to known failures.

Device startup and low-level runtime initialization checks are verified through dedicated test routines such as `sw/device/tests/crt_test.c`, which validates `.bss` clearing and `.data` copying routines [sw/device/tests/crt_test.c:70-192]().

Sources: [doc/getting_started/build_sw.md:1-128](), [sw/device/tests/crt_test.c:1-192]()

---

## Documentation Site and Tooling

Documentation and code-generation tooling leverage tools like `opentitantool` to generate source code, certificates, and site assets [rules/certificates.bzl:8-40](). The `certificate_template` macro invokes `opentitantool certificate codegen` to produce formatted C/C++ header and source structures from templates [rules/certificates.bzl:69-144]().

Sources: [rules/certificates.bzl:1-144]()

---

# Page: Repository Layout and Contribution Workflow

# Repository Layout and Contribution Workflow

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
- [hw/top_darjeeling/data/otp/BUILD](hw/top_darjeeling/data/otp/BUILD)
- [hw/top_darjeeling/data/otp/defs.bzl](hw/top_darjeeling/data/otp/defs.bzl)
- [hw/top_darjeeling/defs.bzl](hw/top_darjeeling/defs.bzl)
- [hw/top_earlgrey/data/otp/BUILD](hw/top_earlgrey/data/otp/BUILD)
- [hw/top_earlgrey/data/otp/defs.bzl](hw/top_earlgrey/data/otp/defs.bzl)
- [hw/top_earlgrey/data/otp/emulation/BUILD](hw/top_earlgrey/data/otp/emulation/BUILD)
- [hw/top_earlgrey/data/otp/sival_skus/BUILD](hw/top_earlgrey/data/otp/sival_skus/BUILD)
- [hw/top_earlgrey/defs.bzl](hw/top_earlgrey/defs.bzl)
- [hw/top_earlgrey/doc/checklist.md](hw/top_earlgrey/doc/checklist.md)
- [hw/top_englishbreakfast/BUILD](hw/top_englishbreakfast/BUILD)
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
- [util/design/gen-otp-img.py](util/design/gen-otp-img.py)
- [util/design/lib/LcStEnc.py](util/design/lib/LcStEnc.py)
- [util/design/lib/OtpMemImg.py](util/design/lib/OtpMemImg.py)
- [util/design/lib/common.py](util/design/lib/common.py)
- [util/design/lib/common_test.py](util/design/lib/common_test.py)
- [util/reggen/ip_block.py](util/reggen/ip_block.py)
- [util/topgen/secure_prng.py](util/topgen/secure_prng.py)
- [util/topgen/secure_prng_test.py](util/topgen/secure_prng_test.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical map of the OpenTitan codebase structure, detailing how top-level directories correspond to distinct hardware, software, build rule, and utility subsystems. Additionally, it outlines the repository's contribution procedures, code style standards across multiple programming and specification languages, and code review conventions enforced through Continuous Integration (CI).

Sources: `[SUMMARY.md:1-124]()`, `[doc/contributing/directory_structure.md]()`

---

## Top-Level Directory Subsystem Mapping

The OpenTitan repository root organizes source code, build scripts, validation collateral, and documentation into specialized top-level directories. Each directory serves a distinct subsystem in the ASIC design, verification, firmware development, and host tooling lifecycle.

The following table summarizes the primary top-level directories and their subsystem mappings:

| Directory | Subsystem / Domain | Description | Key Code Entities & Scripts |
| :--- | :--- | :--- | :--- |
| `hw/` | Hardware & Verification | RTL source files, IP block definitions, top-level designs (Earl Grey, Darjeeling, English Breakfast), UVM simulation environments, and FPGA collateral. | `[hw/top/BUILD]`, `[hw/BUILD]`, `[hw/Makefile]` |
| `sw/` | Device Software | Embedded firmware including immutable boot ROM, ROM_EXT, cryptographic libraries (`otcrypto`), silicon creator drivers, and test frameworks (`OTTF`). | `[sw/device/lib/dif/autogen/BUILD]()`, `[sw/device/tock/BUILD]()` |
| `util/` | Host Utilities & Design Automation | Python and shell scripts for register generation (`regtool.py`), top-level ASIC generation (`topgen.py`), device tables (`dtgen`), and workspace status extraction. | `[util/reggen/ip_block.py]`, `[util/design/lib/OtpMemImg.py]()` |
| `rules/` | Build Infrastructure | Bazel build rules, custom macros, stamp configuration, OTP image generation rule wrappers, and platform definitions. | `[rules/autogen.bzl]`, `[rules/otp.bzl]` |
| `signing/` | Cryptographic Signing | Image signing infrastructure, manifest structures, HSM integration utilities, and offline key management scripts. | `[signing/]` |
| `site/` | Documentation Source | Documentation site definitions, mdBook configuration, and user guides. | `[SUMMARY.md:1-124]()` |
| `release/` | Release Packaging | Release scripts, bitstream archiving configurations, and packaging manifests. | `[release/]` |

```mermaid
graph TD
    Root["OpenTitan Repository Root"] --> HW["hw/"]
    Root --> SW["sw/"]
    Root --> Util["util/"]
    Root --> Rules["rules/"]
    Root --> Signing["signing/"]
    Root --> Site["site/"]
    Root --> Release["release/"]

    HW --> HWIps["hw/ip/ (IP blocks: aes, kmac, otbn)"]
    HW --> HWTop["hw/top/ (Top-level selection & defs.bzl)"]
    HW --> HWTopEG["hw/top_earlgrey/ (Earl Grey ASIC/FPGA target)"]

    SW --> SWDevice["sw/device/ (ROM, ROM_EXT, DIFs, cryptolib)"]
    SW --> SWSilicon["sw/device/silicon_creator/ (Boot services, rescue)"]

    Util --> UtilReg["util/reggen/ (ip_block.py, regtool.py)"]
    Util --> UtilTop["util/topgen.py (Top-level generator)"]

    Rules --> RulesAutoGen["rules/autogen.bzl (opentitan_ip_c_header)"]
    Rules --> RulesOtp["rules/otp.bzl (otp_json, otp_partition)"]

    style Root fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: `[SUMMARY.md:1-124]()`, `[hw/BUILD:1-191]()`, `[rules/autogen.bzl:1-86]()`

---

## Build System, Autogeneration, and Rule Architecture

OpenTitan relies heavily on Bazel as its primary build orchestrator alongside specialized Python code generation engines (`reggen`, `topgen`, `dtgen`). The build system bridges abstract HJSON hardware descriptions to concrete C/Rust headers, Verilog SystemVerilog RTL, and linker scripts.

The following diagram illustrates the relationship between top-level build rules (`rules/autogen.bzl`, `hw/top/BUILD`), Python generator tools (`util/reggen/ip_block.py`, `util/topgen.py`), and hardware/software targets:

```mermaid
graph TD
    HjsonInput["IP & Top HJSON Spec (hw/ip/*/data/*.hjson)"] --> Regtool["util/regtool.py"]
    HjsonInput --> Topgen["util/topgen.py"]
    
    Regtool --> AutogenBzl["rules/autogen.bzl:_opentitan_ip_c_header_impl"]
    Topgen --> TopDefs["hw/top/defs.bzl:ALL_IP_NAMES"]

    AutogenBzl --> CRegs["hw/top/BUILD:opentitan_ip_c_header"]
    TopDefs --> TopLib["hw/top/BUILD:top_lib"]

    CRegs --> CcTarget["cc_library (DIFs & Cryptolib)"]
    TopLib --> TopSelect["Bazel string_flag: //hw/top=earlgrey"]

    style HjsonInput fill:#f9f,stroke:#333,stroke-width:2px
    style AutogenBzl fill:#f9f,stroke:#333,stroke-width:2px
    style CRegs fill:#f9f,stroke:#333,stroke-width:2px
```

### Key Autogeneration Components
- **Register Generation (`regtool.py` & `rules/autogen.bzl`)**: Reads IP HJSON register definitions and automatically emits C header files (`_regs.h`) via `opentitan_ip_c_header_rule` (`[rules/autogen.bzl:22-66]()`) and Rust modules via `opentitan_ip_rust_module_rule` (`[rules/autogen.bzl:101-134]()`).
- **Top-Level Selection (`hw/top/BUILD` & `hw/top/defs.bzl`)**: Implements Bazel `string_flag` selectors (`[hw/top/BUILD:32-36]()`) to configure the active top (`earlgrey`, `darjeeling`, `englishbreakfast`), driving conditional compilation and compatibility constraints across target platforms.
- **OTP Image Generation (`rules/otp.bzl`)**: Serializes partition structures (`otp_partition`) into JSON configurations (`_otp_json_builder`) that are compiled into memory preload images (`OtpMemImg.py`) for simulation and FPGA emulation.

Sources: `[rules/autogen.bzl:1-213]()`, `[hw/top/BUILD:1-189]()`, `[util/reggen/ip_block.py:1-76]()`, `[rules/otp.bzl:1-125]()`

---

## Contribution Guidelines and Coding Style Standards

OpenTitan enforces strict style guides and coding conventions across all subsystems to ensure maintainability, cross-platform portability, and security compliance. Contributors must adhere to specific standards depending on the file type and target subsystem:

### 1. Specification Files (HJSON)
- Follow the HJSON style guidelines (`[doc/contributing/style_guides/hjson_usage_style.md]()`).
- Ensure all register blocks define unique `cip_id` values as specified in `[util/reggen/ip_block.py:27-76]()`.
- Maintain strict ordering of fields (`name`, `cip_id`, `clocking`, `bus_interfaces`, `registers`).

### 2. Python Coding Style
- Follow PEP 8 with specific formatting conventions detailed in `[doc/contributing/style_guides/python_coding_style.md]()`.
- All generator scripts (`topgen.py`, `regtool.py`, `dtgen`) must include type hints and pass automated static analysis checks.

### 3. C & C++ Coding Style
- Follow the MISRA-aligned C coding standards outlined in `[doc/contributing/style_guides/c_cpp_coding_style.md]`.
- Use explicit integer width types (`uint32_t`, `int32_t`) and hardened boolean wrappers (`bitfield`, `mubi`).
- Ensure all Device Interface Functions (DIFs) implement correct return status checks (`kErrorOk`).

### 4. Assembly Coding Style (RISC-V & OTBN)
- RISC-V assembly must adhere to `[doc/contributing/style_guides/asm_coding_style.md]()`.
- OTBN assembly programs must follow `[doc/contributing/style_guides/otbn_style_guide.md]()`, managing scalar/vector register constraints and secure wipe sequences.

Sources: `[SUMMARY.md:65-74]()`, `[util/reggen/ip_block.py:1-76]()`, `[doc/contributing/detailed_contribution_guide/README.md]()`

---

## Code Review Conventions and Governance

Contributions to the OpenTitan repository undergo rigorous peer review and automated validation pipelines prior to merging:

- **Pull Request Workflow**: All changes must be submitted via pull requests against the main branch. PRs require review and approval from designated subsystem maintainers and committers (`[doc/project_governance/committers.md]()`).
- **Continuous Integration (CI) Checks**: Automated GitHub Actions workflows enforce linting, formatting, autogeneration synchronization checks (`[ci/scripts/check-generated.sh]()`), and Verilator simulation testing.
- **Generated File Verification**: If an HJSON or hardware template changes, developers must run local generation commands (e.g., `make -C hw` via `[hw/Makefile:1-138]()`) and commit the resulting autogenerated collateral. CI checks will fail if repository sources drift from autogenerated outputs.

Sources: `[SUMMARY.md:33-44]()`, `[hw/Makefile:93-138]()`, `[doc/contributing/ci/README.md]()`

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [.bazelrc](.bazelrc)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [ci/scripts/test-airgapped-build.sh](ci/scripts/test-airgapped-build.sh)
- [doc/contributing/style_guides/c_cpp_coding_style.md](doc/contributing/style_guides/c_cpp_coding_style.md)
- [doc/contributing/sw/README.md](doc/contributing/sw/README.md)
- [doc/getting_started/README.md](doc/getting_started/README.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [hw/bitstream/BUILD](hw/bitstream/BUILD)
- [hw/bitstream/cw340/BUILD](hw/bitstream/cw340/BUILD)
- [hw/bitstream/universal/BUILD](hw/bitstream/universal/BUILD)
- [hw/bitstream/vivado/BUILD](hw/bitstream/vivado/BUILD)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv)
- [rules/bitstreams.bzl](rules/bitstreams.bzl)
- [rules/fusesoc.bzl](rules/fusesoc.bzl)
- [rules/host.bzl](rules/host.bzl)
- [rules/nonhermetic.bzl](rules/nonhermetic.bzl)
- [rules/opentitan/static_library.bzl](rules/opentitan/static_library.bzl)
- [rules/rv.bzl](rules/rv.bzl)
- [rules/scripts/bitstreams_workspace.py](rules/scripts/bitstreams_workspace.py)
- [rules/scripts/bitstreams_workspace_test.py](rules/scripts/bitstreams_workspace_test.py)
- [rules/tock.bzl](rules/tock.bzl)
- [rules/ujson.bzl](rules/ujson.bzl)
- [signing/tokens/BUILD](signing/tokens/BUILD)
- [sw/device/silicon_creator/rom/doc/e2e_tests.md](sw/device/silicon_creator/rom/doc/e2e_tests.md)
- [sw/device/tests/doc/sival/README.md](sw/device/tests/doc/sival/README.md)
- [sw/host/hsmtool/BUILD](sw/host/hsmtool/BUILD)
- [sw/host/opentitanlib/BUILD](sw/host/opentitanlib/BUILD)
- [sw/host/opentitanlib/reexport.rs](sw/host/opentitanlib/reexport.rs)
- [sw/host/opentitanlib/src/app/config/mod.rs](sw/host/opentitanlib/src/app/config/mod.rs)
- [sw/host/opentitanlib/src/backend/mod.rs](sw/host/opentitanlib/src/backend/mod.rs)
- [sw/host/opentitanlib/src/transport/mod.rs](sw/host/opentitanlib/src/transport/mod.rs)
- [sw/host/opentitanlib/src/util/fs.rs](sw/host/opentitanlib/src/util/fs.rs)
- [sw/host/opentitanlib/src/util/mod.rs](sw/host/opentitanlib/src/util/mod.rs)
- [sw/host/opentitanlib/src/util/regex.rs](sw/host/opentitanlib/src/util/regex.rs)
- [sw/host/opentitantool/src/command/transport.rs](sw/host/opentitantool/src/command/transport.rs)
- [sw/host/ot_transports/dediprog/BUILD](sw/host/ot_transports/dediprog/BUILD)
- [sw/host/ot_transports/dediprog/config/dediprog.json5](sw/host/ot_transports/dediprog/config/dediprog.json5)
- [sw/host/ot_transports/dediprog/src/gpio.rs](sw/host/ot_transports/dediprog/src/gpio.rs)
- [sw/host/ot_transports/ftdi/BUILD](sw/host/ot_transports/ftdi/BUILD)
- [sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5](sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5)
- [sw/host/ot_transports/ftdi/src/chip.rs](sw/host/ot_transports/ftdi/src/chip.rs)
- [sw/host/ot_transports/ftdi/src/gpio.rs](sw/host/ot_transports/ftdi/src/gpio.rs)
- [sw/host/ot_transports/ftdi/src/lib.rs](sw/host/ot_transports/ftdi/src/lib.rs)
- [sw/host/ot_transports/verilator/BUILD](sw/host/ot_transports/verilator/BUILD)
- [sw/host/ot_transports/verilator/config/opentitan_verilator.json5](sw/host/ot_transports/verilator/config/opentitan_verilator.json5)
- [sw/host/ot_transports/verilator/src/gpio.rs](sw/host/ot_transports/verilator/src/gpio.rs)
- [sw/host/ot_transports/verilator/src/lib.rs](sw/host/ot_transports/verilator/src/lib.rs)
- [sw/host/ot_transports/verilator/src/subprocess.rs](sw/host/ot_transports/verilator/src/subprocess.rs)
- [sw/host/ot_transports/verilator/src/transport.rs](sw/host/ot_transports/verilator/src/transport.rs)
- [third_party/cc/patches/BUILD](third_party/cc/patches/BUILD)
- [third_party/cc/patches/remove_gold.patch](third_party/cc/patches/remove_gold.patch)
- [third_party/hsm/BUILD.opensc.bazel](third_party/hsm/BUILD.opensc.bazel)
- [third_party/rust/BUILD](third_party/rust/BUILD)
- [third_party/rust/Cargo.lock](third_party/rust/Cargo.lock)
- [third_party/rust/Cargo.toml](third_party/rust/Cargo.toml)
- [third_party/rust/extensions.bzl](third_party/rust/extensions.bzl)
- [third_party/tock/BUILD](third_party/tock/BUILD)
- [tool_data.json](tool_data.json)
- [toolchain/README.md](toolchain/README.md)
- [util/prep-bazel-airgapped-build.sh](util/prep-bazel-airgapped-build.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the OpenTitan build system infrastructure, including Bazel configuration via Bzlmod, external dependency management for Rust and Python, execution environments for multi-target validation, and the autogeneration pipeline mapping HJSON specifications to hardware RTL and software headers.

For details on continuous integration workflows, see [GitHub Actions Workflows](#7.1). For top-level hardware generation, see [Top-Level Generation with topgen.py](#3.1).

---

## Bazel Build System Overview

OpenTitan uses Bazel as its primary build system with Bzlmod enabled (`--enable_bzlmod`), replacing legacy WORKSPACE configurations [.bazelrc:5-7](). The build infrastructure relies on several core configuration and lock files:

- **Module Declarations**: `MODULE.bazel` specifies external repository dependencies and toolchains [MODULE.bazel:1-23]().
- **Locking & Reproducibility**: `MODULE.bazel.lock` enforces strict version pinning for registry modules [MODULE.bazel.lock:1-10]().
- **Project Settings**: `.bazelrc` defines default flags, compiler options (such as `-std=gnu++17` for C++ and `-std=gnu11` for C), and configurations like `--config=riscv32` [.bazelrc:12-35]().

```mermaid
graph TD
    subgraph "Bazel Build Control Plane"
        RC[".bazelrc<br/>(Flags & Configs)"]
        MOD["MODULE.bazel<br/>(bazel_dep declarations)"]
        LOCK["MODULE.bazel.lock<br/>(Lockfile State)"]
    end

    subgraph "Workspace & Execution Rules"
        FUSESOC["rules/fusesoc.bzl<br/>(fusesoc_build)"]
        EXEC["rules/opentitan/exec_env.bzl<br/>(ExecEnvInfo)"]
        WORKSPACE_STATUS["util/get_workspace_status.sh<br/>(Workspace Status)"]
    end

    RC -->|enforces| MOD
    MOD -->|resolves via| LOCK
    RC -->|configures| WORKSPACE_STATUS
    MOD -->|invokes| FUSESOC
    MOD -->|supplies| EXEC

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
```
**Bazel Build System Architecture**

Sources: [MODULE.bazel:1-413](), [.bazelrc:1-35](), [rules/fusesoc.bzl:117-150]()

For a detailed walkthrough of Bzlmod setup, patch management via `single_version_override` and `archive_override`, and reproducibility guarantees, see [Bazel Build Framework](#2.1).

---

## Dependency Management Architecture

OpenTitan manages dependencies across multiple languages and tooling ecosystems, ensuring hermetic builds and airgapped compatibility.

```mermaid
graph TD
    subgraph "Dependency Inputs"
        CARGO["third_party/rust/Cargo.toml<br/>(Cargo Manifest)"]
        CARGO_LOCK["third_party/rust/Cargo.lock<br/>(Cargo Lockfile)"]
        PY_PROJECT["pyproject.toml<br/>(Python Metadata)"]
        FLAKE["flake.nix<br/>(Nix EDA Environment)"]
    end

    subgraph "Bazel Integration Layer"
        CRATE_EXT["rules_rust crate_universe<br/>(crate_index)"]
        RULE_PY["rules_python<br/>(Pip Extension)"]
        AIRGAPPED["util/prep-bazel-airgapped-build.sh<br/>(Airgapped Bundling)"]
    end

    CARGO -->|parsed by| CRATE_EXT
    CARGO_LOCK -->|locked by| CRATE_EXT
    PY_PROJECT -->|integrated via| RULE_PY
    FLAKE -->|supplies tools| AIRGAPPED
    CRATE_EXT -->|generates targets| BAZEL_BUILD["Bazel Build Actions"]
    RULE_PY -->|generates targets| BAZEL_BUILD
    AIRGAPPED -->|bundles cache| BAZEL_BUILD

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
```
**Dependency Management and Integration Pipeline**

Sources: [third_party/rust/Cargo.toml:1-16](), [third_party/rust/Cargo.lock:1-10](), [util/prep-bazel-airgapped-build.sh:1-20](), [flake.nix:1-88]()

### Rust Dependencies
Rust crates are declared in `third_party/rust/Cargo.toml` [third_party/rust/Cargo.toml:16-98]() and locked via `third_party/rust/Cargo.lock` [third_party/rust/Cargo.lock:1-10](). Bazel integrates these through `rules_rust`'s `crate_universe` extension to establish the `@crate_index` repository [MODULE.bazel:148-174]().

### Python and C++ Dependencies
Python requirements are tracked through standard project metadata and locked for deterministic packaging. C++ libraries leverage standard BCR modules such as `abseil-cpp` and `googletest` [MODULE.bazel:8-10]().

### Airgapped Builds
To support isolated environments without external network connectivity, OpenTitan provides packaging scripts like `util/prep-bazel-airgapped-build.sh` to vendor repository cache entries and dependencies [util/prep-bazel-airgapped-build.sh:1-40]().

For detailed instructions on managing Cargo, `uv`-based Python packaging, Nix flakes, and airgapped CI validation (`check-lock-files`), see [Dependency Management](#2.2).

---

## Execution Environments

OpenTitan defines an execution environment abstraction (`exec_env`) via rules such as `opentitan_binary` and `opentitan_test`. This mechanism allows identical software binaries to target multiple execution fabrics without source modification.

- **Supported Target Fabrics**: Includes simulation models (`sim_dv`, `sim_verilator`), FPGA platforms (`fpga_cw310`, `fpga_cw340`), emulation (`qemu`), and physical silicon (`silicon`) [rules/opentitan/exec_env.bzl:1-40]().
- **Test Target Groups**: Pre-configured groupings like `EARLGREY_TEST_ENVS` and `DARJEELING_TEST_ENVS` bundle the relevant target environments for each chip design variant.

For detailed information on environment parameters, providers (`ExecEnvInfo`), and target mappings, see [Execution Environments](#2.3).

Sources: [rules/opentitan/exec_env.bzl:1-42]()

---

## Code and Hardware Autogeneration

OpenTitan uses an autogeneration pipeline to ensure synchronization between hardware IP register specifications (written in HJSON) and software interfaces.

```mermaid
graph TD
    subgraph "Specification Sources"
        HJSON["IP Specification<br/>(*.hjson)"]
    end

    subgraph "Autogeneration Tools"
        REGTOOL["util/regtool.py<br/>(Register Generation)"]
        AUTODIF["util/autogen_dif.py<br/>(DIF Generation)"]
        DTTOOL["util/dttool.py<br/>(Device Table Gen)"]
    end

    subgraph "Generated Code Artifacts"
        CHEAD["C Header<br/>(ip_regs.h)"]
        RUSTMOD["Rust Module<br/>(ip.rs)"]
        DIF_CODE["DIF Library<br/>(dif_ip.c / h)"]
        DT_CODE["Device Tables<br/>(dt_ip.h)"]
    end

    HJSON --> REGTOOL
    HJSON --> AUTODIF
    HJSON --> DTTOOL

    REGTOOL --> CHEAD
    REGTOOL -->RUSTMOD
    AUTODIF --> DIF_CODE
    DTTOOL --> DT_CODE

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
```
**Autogeneration Pipeline Architecture**

Sources: [rules/autogen.bzl:22-167](), [util/dtgen/helper.py:1-24]()

### Pipeline Components
- **Register Generation**: `regtool.py` processes HJSON specifications to emit C register headers (`opentitan_ip_c_header`) and Rust register modules (`opentitan_ip_rust_module`) [rules/autogen.bzl:68-153]().
- **Device Interface Functions**: `autogen_dif.py` generates boilerplate DIF implementation stubs (`opentitan_autogen_dif`) [rules/autogen.bzl:201-220]().
- **Device Tables**: `dttool.py` compiles system topology into structured device tables (`opentitan_top_dt_gen`) [util/dtgen/helper.py:4-15]().

For further details on register RTL generation via `reggen`, template instantiation via `ipgen` and `tlgen`, and software header generation, see [Code and Hardware Autogeneration](#2.4).

---

## Build System Details

For deeper technical documentation on specific sub-systems, refer to the respective child pages:

- [Bazel Build Framework](#2.1) — Detailed MODULE.bazel setup, patch overrides, and lockfile behavior.
- [Dependency Management](#2.2) — Crate management, Python requirements, and airgapped build execution.
- [Execution Environments](#2.3) — Target environments (`sim_verilator`, `fpga_cw340`, etc.) and test configurations.
- [Code and Hardware Autogeneration](#2.4) — HJSON pipeline, reggen, and DIF/header generation.

---

# Page: Bazel Build Framework

# Bazel Build Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [compile_flags.txt](compile_flags.txt)
- [doc/contributing/style_guides/c_cpp_coding_style.md](doc/contributing/style_guides/c_cpp_coding_style.md)
- [hw/bitstream/universal/BUILD](hw/bitstream/universal/BUILD)
- [hw/ip/otbn/dv/uvm/get-toolchain-paths.sh](hw/ip/otbn/dv/uvm/get-toolchain-paths.sh)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv)
- [rules/BUILD](rules/BUILD)
- [rules/actions.bzl](rules/actions.bzl)
- [rules/certificates.bzl](rules/certificates.bzl)
- [rules/cross_platform.bzl](rules/cross_platform.bzl)
- [rules/host.bzl](rules/host.bzl)
- [rules/quality.bzl](rules/quality.bzl)
- [rules/rv.bzl](rules/rv.bzl)
- [sw/device/examples/teacup_demos/data/BUILD](sw/device/examples/teacup_demos/data/BUILD)
- [sw/device/lib/base/freestanding/BUILD](sw/device/lib/base/freestanding/BUILD)
- [sw/device/lib/base/freestanding/string.h](sw/device/lib/base/freestanding/string.h)
- [sw/device/lib/crt/BUILD](sw/device/lib/crt/BUILD)
- [sw/device/lib/crt/crt.S](sw/device/lib/crt/crt.S)
- [sw/device/silicon_creator/manuf/tests/sram_empty_functest.c](sw/device/silicon_creator/manuf/tests/sram_empty_functest.c)
- [sw/device/silicon_creator/manuf/tests/sram_exec_test.c](sw/device/silicon_creator/manuf/tests/sram_exec_test.c)
- [sw/device/tests/crt_test.c](sw/device/tests/crt_test.c)
- [sw/device/tests/rv_core_ibex_epmp_test.c](sw/device/tests/rv_core_ibex_epmp_test.c)
- [sw/host/hsmtool/BUILD](sw/host/hsmtool/BUILD)
- [sw/host/opentitanlib/BUILD](sw/host/opentitanlib/BUILD)
- [sw/host/opentitanlib/reexport.rs](sw/host/opentitanlib/reexport.rs)
- [sw/host/opentitanlib/src/app/config/mod.rs](sw/host/opentitanlib/src/app/config/mod.rs)
- [sw/host/opentitanlib/src/backend/mod.rs](sw/host/opentitanlib/src/backend/mod.rs)
- [sw/host/opentitanlib/src/transport/mod.rs](sw/host/opentitanlib/src/transport/mod.rs)
- [sw/host/opentitanlib/src/util/fs.rs](sw/host/opentitanlib/src/util/fs.rs)
- [sw/host/opentitanlib/src/util/mod.rs](sw/host/opentitanlib/src/util/mod.rs)
- [sw/host/opentitanlib/src/util/regex.rs](sw/host/opentitanlib/src/util/regex.rs)
- [sw/host/opentitantool/src/command/transport.rs](sw/host/opentitantool/src/command/transport.rs)
- [sw/host/ot_transports/dediprog/BUILD](sw/host/ot_transports/dediprog/BUILD)
- [sw/host/ot_transports/dediprog/config/dediprog.json5](sw/host/ot_transports/dediprog/config/dediprog.json5)
- [sw/host/ot_transports/dediprog/src/gpio.rs](sw/host/ot_transports/dediprog/src/gpio.rs)
- [sw/host/ot_transports/ftdi/BUILD](sw/host/ot_transports/ftdi/BUILD)
- [sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5](sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5)
- [sw/host/ot_transports/ftdi/src/chip.rs](sw/host/ot_transports/ftdi/src/chip.rs)
- [sw/host/ot_transports/ftdi/src/gpio.rs](sw/host/ot_transports/ftdi/src/gpio.rs)
- [sw/host/ot_transports/ftdi/src/lib.rs](sw/host/ot_transports/ftdi/src/lib.rs)
- [sw/host/ot_transports/verilator/BUILD](sw/host/ot_transports/verilator/BUILD)
- [sw/host/ot_transports/verilator/config/opentitan_verilator.json5](sw/host/ot_transports/verilator/config/opentitan_verilator.json5)
- [sw/host/ot_transports/verilator/src/gpio.rs](sw/host/ot_transports/verilator/src/gpio.rs)
- [sw/host/ot_transports/verilator/src/lib.rs](sw/host/ot_transports/verilator/src/lib.rs)
- [sw/host/ot_transports/verilator/src/subprocess.rs](sw/host/ot_transports/verilator/src/subprocess.rs)
- [sw/host/ot_transports/verilator/src/transport.rs](sw/host/ot_transports/verilator/src/transport.rs)
- [third_party/cc/patches/BUILD](third_party/cc/patches/BUILD)
- [third_party/cc/patches/remove_gold.patch](third_party/cc/patches/remove_gold.patch)
- [third_party/coremark/top_earlgrey/BUILD](third_party/coremark/top_earlgrey/BUILD)
- [third_party/coremark/top_earlgrey/core_portme.c](third_party/coremark/top_earlgrey/core_portme.c)
- [third_party/coremark/top_earlgrey/ee_printf.c](third_party/coremark/top_earlgrey/ee_printf.c)
- [third_party/lowrisc/BUILD](third_party/lowrisc/BUILD)
- [third_party/lowrisc/BUILD.lowrisc_cheriot_toolchain.bazel](third_party/lowrisc/BUILD.lowrisc_cheriot_toolchain.bazel)
- [third_party/lowrisc/BUILD.lowrisc_rv32imcb_toolchain.bazel](third_party/lowrisc/BUILD.lowrisc_rv32imcb_toolchain.bazel)
- [third_party/lowrisc/extensions.bzl](third_party/lowrisc/extensions.bzl)
- [third_party/lowrisc/toolchain.bzl](third_party/lowrisc/toolchain.bzl)
- [third_party/rust/Cargo.lock](third_party/rust/Cargo.lock)
- [third_party/rust/Cargo.toml](third_party/rust/Cargo.toml)
- [toolchain/BUILD](toolchain/BUILD)
- [toolchain/README.md](toolchain/README.md)

</details>



## Purpose and Scope

This document describes the Bazel build framework used to manage external dependencies, compile firmware, and orchestrate tests across multiple execution environments. It covers the `MODULE.bazel` configuration, external module resolution via `bazel_dep`, patch management using `single_version_override` and `archive_override`, `.bazelrc` options, and the role of `MODULE.bazel.lock` in ensuring reproducible builds [MODULE.bazel:1-175](), [.bazelrc:1-152]().

## Overview

OpenTitan uses Bazel's Bzlmod system for dependency management, enabled via `.bazelrc` [.bazelrc:6-7](). The framework provides a unified interface for building binaries targeting DV simulation, Verilator, FPGA (`CW310`, `CW340`), and silicon devices. It abstracts platform differences through toolchain resolution [.bazelrc:34-38](), `cc_toolchain` [toolchain/BUILD:124-146](), and execution environment rules.

**Key Features:**
- **Bzlmod Integration:** Centralized dependency declaration in `MODULE.bazel` [MODULE.bazel:5-23]().
- **Reproducible Builds:** Dependency pinning and registry hashing via `MODULE.bazel.lock` [MODULE.bazel.lock:1-56]().
- **Patch Management:** Built-in support for patching external rulesets (e.g., `rules_rust`, `rules_cc`) via `single_version_override` and `archive_override` [MODULE.bazel:41-101]().
- **Multi-Platform Targeting:** Single-source builds supporting RISC-V (`opentitan_platform`) and CHERIoT (`cheriot_platform`) targets [toolchain/BUILD:71-88]().

Sources: [.bazelrc:6-7](), [MODULE.bazel:5-101](), [MODULE.bazel.lock:1-56](), [toolchain/BUILD:71-88]()

## Dependency Declaration and Resolution

External dependencies are declared in the root `MODULE.bazel` file using `bazel_dep`. Bzlmod replaces the legacy `WORKSPACE` system [.bazelrc:6-7]().

### Module Resolution Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RootModule[""OpenTitanRootMODULE""]
        CentralRegistry[""BazelCentralRegistry""]
    end

    subgraph "CodeEntitySpace"
        MOD["MODULE.bazel"]
        B_DEP["bazel_dep(name, version) [MODULE.bazel:8-23]"]
        LOCK["MODULE.bazel.lock [MODULE.bazel.lock:1-56]"]
        OVR_ARCH["archive_override [MODULE.bazel:41-46]"]
        OVR_SINGLE["single_version_override [MODULE.bazel:48-55]"]
        R_CC["rules_cc [MODULE.bazel:14]"]
        R_RUST["rules_rust [MODULE.bazel:21]"]
    end

    RootModule --> MOD
    MOD --> B_DEP
    B_DEP --> CentralRegistry
    CentralRegistry --> LOCK
    MOD --> OVR_ARCH
    MOD --> OVR_SINGLE
    OVR_SINGLE --> R_CC
    LOCK --> R_RUST
```
Sources: [MODULE.bazel:5-101](), [MODULE.bazel.lock:1-56]()

### Key Dependencies

| Module Name | Version | Purpose in OpenTitan |
|-------------|---------|----------------------|
| `abseil-cpp` | `20240116.1` | Common C++ utility library [MODULE.bazel:8]() |
| `bazel_skylib` | `1.8.2` | Core Skylark library extensions [MODULE.bazel:9]() |
| `googletest` | `1.14.0.bcr.1` | C++ unit testing framework [MODULE.bazel:10]() |
| `openssl` | `3.5.5.bcr.4` | Cryptographic backend support [MODULE.bazel:11]() |
| `opentitan_signing_infra` | `0.0.0` | Signing infrastructure integration [MODULE.bazel:12]() |
| `rules_cc` | `0.1.2` (Overridden) | C/C++ compilation rules [MODULE.bazel:14], [MODULE.bazel:48-55]() |
| `rules_foreign_cc` | `0.9.0` | Build rules for non-Bazel external packages [MODULE.bazel:15]() |
| `rules_rust` | `0.59.2` | Rust toolchain and compilation rules [MODULE.bazel:21]() |
| `toolchains_llvm` | `1.1.2` | LLVM cross-compilation toolchains [MODULE.bazel:22]() |

Sources: [MODULE.bazel:8-23](), [MODULE.bazel:48-55]()

## Patch and Override Management

OpenTitan requires precise modifications to upstream Bazel rulesets to support custom linker flags, strip build logs for determinism, or adapt toolchain configurations. This is achieved using `single_version_override` and `archive_override` in `MODULE.bazel`.

### Single Version Overrides and Patches
For BCR modules that require local patches, `single_version_override` specifies the version, patch files, and strip level [MODULE.bazel:48-55], [MODULE.bazel:57-64]().

```python
single_version_override(
    module_name = "rules_cc",
    patch_strip = 1,
    patches = [
        "@lowrisc_opentitan//third_party/cc/patches:remove_gold.patch",
    ],
    version = "0.1.2",
)
```
Sources: [MODULE.bazel:48-55]()

Additional single-version overrides are applied to `rules_rust`, `rules_rust_bindgen`, `rules_foreign_cc`, and `toolchains_llvm` to ensure deterministic output and correct toolchain resolution [MODULE.bazel:57-101]().

### Archive Overrides
For modules hosted outside the BCR or pinned to specific git release tags, `archive_override` downloads and verifies archives using SHA-256 integrity hashes [MODULE.bazel:41-46], [MODULE.bazel:86-91]().

```python
archive_override(
    module_name = "opentitan_signing_infra",
    integrity = "sha256-v7WqgkRbp0J9xz9PRTF+935XE2aQBKO37eajLUtIOQ8=",
    strip_prefix = "opentitan-signing-infra-2026-09-03-release-1",
    urls = ["https://github.com/lowRISC/opentitan-signing-infra/archive/refs/tags/2026-09-03-release-1.tar.gz"],
)
```
Sources: [MODULE.bazel:41-46]()

## Reproducibility and MODULE.bazel.lock

The `MODULE.bazel.lock` file ensures that all developer environments and CI/CD pipelines resolve external dependencies identically. It stores:
1. **Registry File Hashes:** Hashes of `bazel_registry.json` and module descriptors [MODULE.bazel.lock:3-11]().
2. **Resolved Module Graph:** Fully pinned dependency trees.
3. **Subresource Integrity (SRI) Hashes:** Cryptographic hashes for every downloaded archive.

When a dependency is modified in `MODULE.bazel`, Bazel updates `MODULE.bazel.lock`. Continuous integration jobs verify lockfile consistency to catch unpinned changes.

Sources: [MODULE.bazel.lock:1-56]()

## Toolchain Configuration and Execution Environments

OpenTitan defines multi-target toolchains for host compilation, RISC-V embedded targets, and CHERIoT capability architectures [toolchain/BUILD:64-146]().

### Toolchain Mapping Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HostExec[""HostExecutionEnvironment""]
        DeviceTarget[""RISC-V33TargetDevice""]
    end

    subgraph "CodeEntitySpace"
        P_OT["opentitan_platform [toolchain/BUILD:71]"]
        P_CH["cheriot_platform [toolchain/BUILD:80]"]
        TC_OT["cc_toolchain_opentitan [toolchain/BUILD:124]"]
        TC_CH["cc_toolchain_cheriot [toolchain/BUILD:136]"]
        R_HOST["rust_host [MODULE.bazel:105]"]
        R_TOCK["rust_tock [MODULE.bazel:124]"]
    end

    HostExec --> R_HOST
    DeviceTarget --> P_OT
    DeviceTarget --> P_CH
    P_OT --> TC_OT
    P_CH --> TC_CH
    P_OT --> R_TOCK
```
Sources: [MODULE.bazel:105-142](), [toolchain/BUILD:71-146]()

### Rust Toolchains
Rust toolchains are configured via the `rules_rust` extension `use_extension("@rules_rust//rust:extensions.bzl", "rust")` [MODULE.bazel:104]():
1. **`rust_host`:** Configured for `x86_64-unknown-linux-gnu` building host utilities (`opentitantool`, `opentitanlib`) using Rust edition 2024 [MODULE.bazel:105-122]().
2. **`rust_tock`:** Nightly toolchain (`2023-07-30`) targeting `riscv32imc-unknown-none-elf` for embedded RISC-V software [MODULE.bazel:123-142]().

### C++ Toolchains and .bazelrc Options
The C++ toolchain uses `cc_toolchain` rules defined in `toolchain/BUILD` to bind compiler actions (`c_compile`, `link_actions`) to LLVM binaries [toolchain/BUILD:124-180](). Key build behaviors are controlled through `.bazelrc`:
- Bzlmod is enabled (`common --enable_bzlmod`, `common --enable_workspace=no`) [.bazelrc:6-7]().
- Standard C++17 and C11 flags are enforced (`build --cxxopt='-std=gnu++17'`, `build --conlyopt='-std=gnu11'`) [.bazelrc:14-15]().
- Target platform shortcuts are defined (e.g., `--config=riscv32` maps to `--platforms=@//toolchain:opentitan_platform`) [.bazelrc:34]().

Sources: [.bazelrc:6-38](), [toolchain/BUILD:124-180]()

Sources: [.bazelrc:1-152](), [MODULE.bazel:1-175](), [MODULE.bazel.lock:1-56](), [toolchain/BUILD:1-233]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [ci/scripts/test-airgapped-build.sh](ci/scripts/test-airgapped-build.sh)
- [doc/contributing/sw/README.md](doc/contributing/sw/README.md)
- [doc/contributing/sw/adding_python_depedencies.md](doc/contributing/sw/adding_python_depedencies.md)
- [doc/getting_started/README.md](doc/getting_started/README.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [hw/bitstream/BUILD](hw/bitstream/BUILD)
- [hw/bitstream/cw340/BUILD](hw/bitstream/cw340/BUILD)
- [hw/bitstream/vivado/BUILD](hw/bitstream/vivado/BUILD)
- [pyproject.toml](pyproject.toml)
- [python-requirements.txt](python-requirements.txt)
- [rules/bitstreams.bzl](rules/bitstreams.bzl)
- [rules/fusesoc.bzl](rules/fusesoc.bzl)
- [rules/nonhermetic.bzl](rules/nonhermetic.bzl)
- [rules/opentitan/static_library.bzl](rules/opentitan/static_library.bzl)
- [rules/scripts/bitstreams_workspace.py](rules/scripts/bitstreams_workspace.py)
- [rules/scripts/bitstreams_workspace_test.py](rules/scripts/bitstreams_workspace_test.py)
- [rules/tock.bzl](rules/tock.bzl)
- [rules/ujson.bzl](rules/ujson.bzl)
- [signing/tokens/BUILD](signing/tokens/BUILD)
- [sw/device/silicon_creator/rom/doc/e2e_tests.md](sw/device/silicon_creator/rom/doc/e2e_tests.md)
- [sw/device/tests/doc/sival/README.md](sw/device/tests/doc/sival/README.md)
- [third_party/hsm/BUILD.opensc.bazel](third_party/hsm/BUILD.opensc.bazel)
- [third_party/rust/BUILD](third_party/rust/BUILD)
- [third_party/rust/extensions.bzl](third_party/rust/extensions.bzl)
- [third_party/tock/BUILD](third_party/tock/BUILD)
- [tool_data.json](tool_data.json)
- [util/basegen/__init__.py](util/basegen/__init__.py)
- [util/basegen/typing.py](util/basegen/typing.py)
- [util/prep-bazel-airgapped-build.sh](util/prep-bazel-airgapped-build.sh)
- [util/reggen/BUILD](util/reggen/BUILD)
- [util/reggen/gen_dv.py](util/reggen/gen_dv.py)
- [util/reggen/gen_fpv.py](util/reggen/gen_fpv.py)
- [util/reggen/gen_rtl.py](util/reggen/gen_rtl.py)
- [util/reggen/gen_sec_cm_testplan.py](util/reggen/gen_sec_cm_testplan.py)
- [util/sh/scripts/gen-python-requirements.sh](util/sh/scripts/gen-python-requirements.sh)
- [util/tlgen/BUILD](util/tlgen/BUILD)
- [util/tlgen/generate.py](util/tlgen/generate.py)
- [util/tlgen/generate_tb.py](util/tlgen/generate_tb.py)
- [util/topgen/BUILD](util/topgen/BUILD)
- [util/topgen/gen_dv.py](util/topgen/gen_dv.py)
- [uv.lock](uv.lock)

</details>



This page describes how the OpenTitan repository manages its software and hardware dependencies across multiple language ecosystems and build tools: Rust crates, Python packages via `pyproject.toml` and `uv`, C++ third-party libraries, Nix flakes (`flake.nix`), airgapped build preparation scripts, and CI lock-file verification checks.

---

## Overview

OpenTitan's dependency management follows a reproducible design where human-edited specification files declare requirements, and machine-generated lock files pin exact versions and cryptographic hashes.

**Dependency management by ecosystem:**

| Ecosystem | Specification File | Lock File | Integration Mechanism |
|---|---|---|---|
| Rust | `third_party/rust/Cargo.toml` | `third_party/rust/Cargo.lock` | Bazel `crate_index` via `crate.from_cargo()` |
| Python | `pyproject.toml` | `python-requirements.txt` | `uv2nix` / `uv` / `ot_python_deps` via `pip.parse()` |
| Nix | `flake.nix` | `flake.lock` | `flake-utils`, `pyproject-nix`, `uv2nix`, `lowrisc-nix` |
| C++ (BCR) | `MODULE.bazel` | `MODULE.bazel.lock` | Bazel module resolution (`bazel_dep`) |

Sources: [pyproject.toml:1-89](), [flake.nix:1-63]()

---

## Python Package Management via `pyproject.toml` and `uv`

### Specification and Lock Files

Python dependencies are declared in `pyproject.toml` under the `[project]` table with version constraints (e.g., `hjson==3.1.0`, `mako ~= 1.2`, `ruff>=0.9.6`) [pyproject.toml:11-52](). The workspace also declares members such as `util/testplantool` [pyproject.toml:88-89]().

The locked package versions and cryptographic hashes are stored in `python-requirements.txt`, which is generated via `util/sh/scripts/gen-python-requirements.sh` [python-requirements.txt:1-6]().

### Natural Language to Code Entity Mapping: Python Environment Pipeline

```mermaid
flowchart TD
  PT["pyproject.toml\n[project.dependencies]"] --> UV["util/sh/scripts/gen-python-requirements.sh\n(uv pip compile)"]
  UV --> RT["python-requirements.txt\n(Pinned hashes)"]
  FN["flake.nix\n(uv2nix workspace.loadWorkspace)"] --> NE["pythonEnv\n(opentitan-env virtualenv)"]
  RT --> NE
  
  subgraph "Code Entity Space"
    PT
    UV
    RT
    FN
    NE
  end
```
Sources: [pyproject.toml:11-71](), [python-requirements.txt:1-13](), [flake.nix:69-87]()

---

## Nix Flake Environment Integration

OpenTitan provides a fully reproducible EDA development environment and package set via Nix (`flake.nix` and `flake.lock`) [flake.nix:1-204](), pinned to the NixOS channel (`nixos-26.05`) [flake.nix:8-10]() and utilizing `lowrisc-nix` [flake.nix:38-39]() along with `uv2nix` [flake.nix:20-26]() to build Python environments directly from `pyproject.toml` and `uv.lock`.

### Flake Outputs and Workspaces

The flake evaluates `flake-utils.lib.eachDefaultSystem` [flake.nix:64]() to construct:
- `workspace`: Loaded via `uv2nix.lib.workspace.loadWorkspace` [flake.nix:72]().
- `pythonEnv`: Built using `pythonSet.mkVirtualEnv` [flake.nix:87]().
- `edaPkgs`: Bundles pinned tool versions such as `verilator_5_048`, `verible_0_0_4080`, `bazel_8_7_0`, and `yosys` [flake.nix:112-143]().
- `eda`: An FHS development shell built on `lowrisc-nix`'s `mkEdaShell` [flake.nix:160]().

Sources: [flake.nix:1-165](), [flake.lock:1-238]()

---

## Rust Crate Management

All Rust dependencies are managed in `third_party/rust/Cargo.toml` and locked via `third_party/rust/Cargo.lock`. Bazel integrates these dependencies via `crate.from_cargo()`, maintaining separate indexes for general host tools (`crate_index`) and bare-metal Tock OS components (`tock_index`).

Additionally, vendor patches such as `third_party/rust/patches/cryptoki-vendor-defined-mechanism-type.patch` adjust dependency behaviors, while local lowRISC libraries like `serde_annotate` are fetched as `http_archive` targets to comply with airgapped build requirements [third_party/rust/Cargo.toml:107-115]().

Sources: [third_party/rust/BUILD:1-48]()

---

## Airgapped Build Preparation and Testing

Airgapped builds execute on isolated machines without internet access. OpenTitan provides `util/prep-bazel-airgapped-build.sh` to bundle all required Bazel binaries, vendor directories, and bitstream caches [util/prep-bazel-airgapped-build.sh:24-39]().

### Natural Language to Code Entity Mapping: Airgapped Pipeline

```mermaid
flowchart TD
  AB["util/prep-bazel-airgapped-build.sh\n(Main Script Driver)"] --> BZ["bazel release download\n(curl bazel-${BAZEL_VERSION})"]
  AB --> VND["bazel vendor --vendor_dir\n(Bazel Cache & Vendor Dir)"]
  AB --> BST["rules/scripts/bitstreams_workspace.py\n(Bitstream Cache Manager)"]
  BST --> TST["ci/scripts/test-airgapped-build.sh\n(unshare network namespace test)"]

  subgraph "Code Entity Space"
    AB
    BZ
    VND
    BST
    TST
  end
```
Sources: [util/prep-bazel-airgapped-build.sh:103-145](), [rules/scripts/bitstreams_workspace.py:1-140](), [ci/scripts/test-airgapped-build.sh:1-45]()

### Verifying Airgapped Builds in CI

The script `ci/scripts/test-airgapped-build.sh` verifies airgapped execution by running inside an isolated user/network namespace (`unshare -rnm`) with an empty repository cache, ensuring that all dependencies are successfully resolved from the vendored directory (`--vendor_dir`) without external network access [ci/scripts/test-airgapped-build.sh:27-43]().

Sources: [ci/scripts/test-airgapped-build.sh:1-49]()

---

## Lock File CI Enforcement

Continuous integration checks enforce that committed lock files remain fully synchronized with their specification files. 

- **Python Requirements Check**: Validates that `python-requirements.txt` matches `pyproject.toml`.
- **Cargo Lock Check**: Verifies that `Cargo.lock` is up-to-date with `Cargo.toml`.

If any specification is modified without updating the corresponding lock file, the CI lint pipeline halts with an error.

Sources: [pyproject.toml:1-89](), [python-requirements.txt:1-13]()

---

# Page: Execution Environments

# Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/top_darjeeling/BUILD](hw/top_darjeeling/BUILD)
- [hw/top_darjeeling/dv/verilator/BUILD](hw/top_darjeeling/dv/verilator/BUILD)
- [hw/top_darjeeling/dv/verilator/chip_sim.core](hw/top_darjeeling/dv/verilator/chip_sim.core)
- [hw/top_darjeeling/dv/verilator/chip_sim_tb.cc](hw/top_darjeeling/dv/verilator/chip_sim_tb.cc)
- [hw/top_darjeeling/dv/verilator/chip_sim_tb.sv](hw/top_darjeeling/dv/verilator/chip_sim_tb.sv)
- [hw/top_darjeeling/ip/ast/lint/ast.vlt](hw/top_darjeeling/ip/ast/lint/ast.vlt)
- [hw/top_darjeeling/sw/BUILD](hw/top_darjeeling/sw/BUILD)
- [hw/top_darjeeling/sw/dt/BUILD](hw/top_darjeeling/sw/dt/BUILD)
- [hw/top_darjeeling/sw/dt/sim_dv.c](hw/top_darjeeling/sw/dt/sim_dv.c)
- [hw/top_darjeeling/sw/dt/sim_verilator.c](hw/top_darjeeling/sw/dt/sim_verilator.c)
- [hw/top_earlgrey/BUILD](hw/top_earlgrey/BUILD)
- [hw/top_earlgrey/dv/verilator/chip_sim.core](hw/top_earlgrey/dv/verilator/chip_sim.core)
- [hw/top_earlgrey/dv/verilator/chip_sim_tb.sv](hw/top_earlgrey/dv/verilator/chip_sim_tb.sv)
- [hw/top_earlgrey/sw/dt/BUILD](hw/top_earlgrey/sw/dt/BUILD)
- [hw/top_earlgrey/sw/dt/fpga_cw305.c](hw/top_earlgrey/sw/dt/fpga_cw305.c)
- [hw/top_englishbreakfast/chip_englishbreakfast_verilator.core](hw/top_englishbreakfast/chip_englishbreakfast_verilator.core)
- [hw/top_englishbreakfast/dv/verilator/chip_sim.core](hw/top_englishbreakfast/dv/verilator/chip_sim.core)
- [hw/top_englishbreakfast/dv/verilator/chip_sim_tb.sv](hw/top_englishbreakfast/dv/verilator/chip_sim_tb.sv)
- [hw/top_englishbreakfast/ip/ast/lint/ast.vlt](hw/top_englishbreakfast/ip/ast/lint/ast.vlt)
- [rules/manifest.bzl](rules/manifest.bzl)
- [rules/opentitan/cc.bzl](rules/opentitan/cc.bzl)
- [rules/opentitan/defs.bzl](rules/opentitan/defs.bzl)
- [rules/opentitan/exec_env.bzl](rules/opentitan/exec_env.bzl)
- [rules/opentitan/fpga.bzl](rules/opentitan/fpga.bzl)
- [rules/opentitan/legacy.bzl](rules/opentitan/legacy.bzl)
- [rules/opentitan/silicon.bzl](rules/opentitan/silicon.bzl)
- [rules/opentitan/sim_dv.bzl](rules/opentitan/sim_dv.bzl)
- [rules/opentitan/sim_verilator.bzl](rules/opentitan/sim_verilator.bzl)
- [rules/opentitan/transform.bzl](rules/opentitan/transform.bzl)
- [sw/device/lib/testing/test_rom/BUILD](sw/device/lib/testing/test_rom/BUILD)
- [sw/device/lib/testing/test_rom/test_rom.c](sw/device/lib/testing/test_rom/test_rom.c)
- [sw/device/lib/testing/test_rom/test_rom.ld](sw/device/lib/testing/test_rom/test_rom.ld)
- [sw/device/silicon_creator/lib/manifest.h](sw/device/silicon_creator/lib/manifest.h)
- [sw/device/silicon_creator/rom/e2e/BUILD](sw/device/silicon_creator/rom/e2e/BUILD)
- [sw/device/silicon_creator/rom/e2e/presigned_images/BUILD](sw/device/silicon_creator/rom/e2e/presigned_images/BUILD)
- [sw/host/opentitanlib/src/image/image.rs](sw/host/opentitanlib/src/image/image.rs)
- [sw/host/opentitanlib/src/image/manifest.rs](sw/host/opentitanlib/src/image/manifest.rs)
- [sw/host/opentitanlib/src/image/manifest_def.rs](sw/host/opentitanlib/src/image/manifest_def.rs)
- [sw/host/opentitanlib/src/image/manifest_ext.rs](sw/host/opentitanlib/src/image/manifest_ext.rs)
- [sw/host/opentitanlib/src/util/file.rs](sw/host/opentitanlib/src/util/file.rs)
- [sw/host/opentitanlib/testdata/image/manifest.hjson](sw/host/opentitanlib/testdata/image/manifest.hjson)
- [sw/host/opentitanlib/testdata/image/manifest_ext.hjson](sw/host/opentitanlib/testdata/image/manifest_ext.hjson)
- [sw/host/opentitanlib/testdata/image/manifest_missing.hjson](sw/host/opentitanlib/testdata/image/manifest_missing.hjson)
- [sw/host/opentitantool/src/command/bootstrap.rs](sw/host/opentitantool/src/command/bootstrap.rs)
- [sw/host/opentitantool/src/command/image.rs](sw/host/opentitantool/src/command/image.rs)

</details>



## Purpose and Scope

This document describes the **execution environment** system in OpenTitan, which defines the target platforms where software binaries and tests can run. An execution environment specifies the hardware platform (FPGA, simulation, or silicon), boot configuration (ROM, OTP), signing keys, and test execution parameters.

Execution environments are implemented as Bazel targets providing the `ExecEnvInfo` provider [rules/opentitan/exec_env.bzl:46-48](), which encapsulates all configuration needed to build and execute software for a specific platform.

Sources: [rules/opentitan/exec_env.bzl:46-48]()

## Overview

Execution environments are defined using specialized rules like `fpga_cw340()`, `sim_verilator()`, `sim_dv()`, or `sim_qemu()` [rules/opentitan/defs.bzl:86-102](). When a test or binary is built via `opentitan_test` or `opentitan_binary`, it references these environments via the `exec_env` parameter [sw/device/silicon_creator/rom/e2e/BUILD:67-72]().

The build system performs the following data flow:
1. **Compilation**: Compiles software with environment-specific libraries and linker scripts [rules/opentitan/cc.bzl:84-128]().
2. **Signing**: Signs the binary with environment-appropriate keys (ECDSA, RSA, or SPHINCS+) [rules/opentitan/cc.bzl:19]().
3. **Transformation**: Packages the binary into environment-specific formats (VMEM for simulation, bitstream-spliced images for FPGA) [rules/opentitan/transform.bzl:12-93]().
4. **Dispatch**: Generates test wrapper scripts containing environment-specific execution commands [rules/opentitan/fpga.bzl:45-69]().

### Natural Language to Code Entity Space: Test Execution Flow

The following diagram maps high-level test concepts to the specific code entities that handle them during the build and execution phases.

```mermaid
graph TD
    subgraph "Natural Language Space"
        test_def["Test Definition"]
        env_selection["Target Platform Selection"]
        signing_step["Binary Signing"]
        exec_step["Test Execution"]
    end

    subgraph "Code Entity Space"
        opentitan_test["opentitan_test macro<br/>(rules/opentitan/cc.bzl)"]
        ExecEnvInfo["ExecEnvInfo provider<br/>(rules/opentitan/exec_env.bzl)"]
        sign_binary["sign_binary function<br/>(@opentitan_signing_infra//signing:defs.bzl)"]
        test_dispatch["_TEST_SCRIPT template<br/>(rules/opentitan/fpga.bzl)"]
        test_cmd_attr["test_cmd attribute<br/>(rules/opentitan/exec_env.bzl)"]
    end

    test_def --> opentitan_test
    env_selection --> ExecEnvInfo
    signing_step --> sign_binary
    exec_step --> test_dispatch
    test_dispatch --> test_cmd_attr
```

Sources: [rules/opentitan/cc.bzl:18-25](), [rules/opentitan/exec_env.bzl:46-48](), [rules/opentitan/fpga.bzl:45-69]()

## Core Execution Environment Types

OpenTitan supports several primary execution environment types, each tailored for different stages of the development lifecycle.

| Type | Rule Function | Primary Use | Hardware/Tool Required |
|------|--------------|-------------|-------------------|
| FPGA (CW340) | `fpga_cw340()` | Testing on ChipWhisperer 340 | CW340 board + HyperDebug [hw/top_earlgrey/BUILD:119-156]() |
| FPGA (CW305) | `fpga_cw305()` | Testing on legacy CW310/305 | CW310 board + HyperDebug [hw/top_earlgrey/BUILD:97-110]() |
| DV Simulation | `sim_dv()` | Chip-level UVM verification | VCS/Xcelium + sim_dv rule [rules/opentitan/sim_dv.bzl:51-52]() |
| Verilator | `sim_verilator()` | Fast functional simulation | Verilator [rules/opentitan/sim_verilator.bzl:54-57]() |
| QEMU | `sim_qemu()` | ISA-level simulation | QEMU [rules/opentitan/qemu.bzl:59-62]() |
| Silicon | `silicon()` | Physical silicon testing | Physical Chip [rules/opentitan/silicon.bzl:44-47]() |

Sources: [rules/opentitan/defs.bzl:86-102](), [hw/top_earlgrey/BUILD:97-156]()

## ExecEnvInfo Provider and Attributes

The `ExecEnvInfo` provider is the core data structure used to communicate environment requirements to the build rules. It is defined in [rules/opentitan/exec_env.bzl:46-48]().

### Key Provider Fields
The provider fields are managed via `_FIELDS` in [rules/opentitan/exec_env.bzl:12-40]():

*   **`design`**: The top-level design name (e.g., `earlgrey`, `darjeeling`) [rules/opentitan/exec_env.bzl:13]().
*   **`libs`**: Libraries providing environment-specific constants (e.g., clock frequencies) [rules/opentitan/exec_env.bzl:15]().
*   **`linker_script`**: Linker script defining memory layout for the target slot [rules/opentitan/exec_env.bzl:16]().
*   **`ecdsa_key`, `rsa_key`, `spx_key`**: Signing keys used during the build process [rules/opentitan/exec_env.bzl:17-19]().
*   **`test_cmd`**: A template string used to construct the final execution command [rules/opentitan/exec_env.bzl:27]().
*   **`otp` / `rom` / `rom_ext`**: Boot artifacts required to initialize the environment [rules/opentitan/exec_env.bzl:21-23]().

### Code Mapping: Provider Structure

```mermaid
graph LR
    subgraph "ExecEnvInfo (rules/opentitan/exec_env.bzl)"
        design_f["design: attr.design"]
        libs_f["libs: attr.libs"]
        keys_f["Keys: ecdsa_key, rsa_key, spx_key"]
        boot_f["Boot: rom, rom_ext, otp"]
        exec_f["Execution: test_cmd, args, param"]
    end

    subgraph "Usage Site (rules/opentitan/cc.bzl)"
        ot_binary["ot_binary function"]
        _build_binary["_build_binary function"]
    end

    design_f -.-> ot_binary
    libs_f -.-> ot_binary
    keys_f -.-> _build_binary
    boot_f -.-> _build_binary
    exec_f -.-> _build_binary
```

Sources: [rules/opentitan/exec_env.bzl:12-48](), [rules/opentitan/cc.bzl:39-128]()

## Predefined Environment Sets

To simplify test targeting, the build system defines sets of environments that tests typically run against.

### EARLGREY_TEST_ENVS
Defined in [rules/opentitan/defs.bzl:115-121](), this set includes standard simulation and FPGA environments for Earl Grey:
*   `//hw/top_earlgrey:fpga_cw340_sival_rom_ext`
*   `//hw/top_earlgrey:fpga_cw340_rom_with_fake_keys`
*   `//hw/top_earlgrey:sim_dv`
*   `//hw/top_earlgrey:sim_verilator`
*   `//hw/top_earlgrey:sim_qemu_rom_with_fake_keys`

### DARJEELING_TEST_ENVS
Defined in [rules/opentitan/defs.bzl:138-141](), this set targets the Darjeeling top-level:
*   `//hw/top_darjeeling:sim_dv`
*   `//hw/top_darjeeling:sim_verilator`

### EARLGREY_CW340_TEST_ENVS
Specific to the CW340 FPGA board, covering various boot stages (test_rom, rom_ext, sival) [rules/opentitan/defs.bzl:129-135]().

Sources: [rules/opentitan/defs.bzl:115-141]()

## Environment-Specific Parameters

The `opentitan_test` macro allows overriding parameters for specific environment types using helper functions like `fpga_params()`, `dv_params()`, and `verilator_params()`.

### FPGA Parameters (`fpga_params`)
Used to configure FPGA-specific test behavior [rules/opentitan/fpga.bzl:140-166]():
*   `bitstream`: Specifies a custom bitstream to use for the test.
*   `test_cmd`: Overrides the default execution command.
*   `otp`: Custom OTP image overlay.

### DV Parameters (`dv_params`)
Used for chip-level DV simulation [rules/opentitan/sim_dv.bzl:50-52]():
*   Configures simulator-specific options (e.g., plusargs for the UVM testbench).

Sources: [rules/opentitan/fpga.bzl:140-166](), [rules/opentitan/sim_dv.bzl:50-52]()

## Data Flow and Artifact Transformation

The transformation of a compiled ELF into an environment-ready artifact is handled by transformation utilities in `rules/opentitan/transform.bzl` and rule-specific implementations.

### Simulation (DV and Verilator)
Simulation environments typically convert the binary into VMEM format for backdoor memory loading:
1.  `obj_transform` converts ELF to raw binary [rules/opentitan/transform.bzl:12-47]().
2.  `convert_to_vmem` produces the VMEM file [rules/opentitan/transform.bzl:188-210]().
3.  For ROM tests, `convert_to_scrambled_rom_vmem` applies hardware-specific scrambling [rules/opentitan/fpga.bzl:87-96]().

### FPGA (CW340)
The FPGA flow involves generating a test wrapper script (`_TEST_SCRIPT`) that invokes `opentitantool` to load the binary and interact with the console [rules/opentitan/fpga.bzl:45-69]().

Sources: [rules/opentitan/transform.bzl:12-210](), [rules/opentitan/fpga.bzl:45-96]()

---

# Page: Code and Hardware Autogeneration

# Code and Hardware Autogeneration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SUMMARY.md](SUMMARY.md)
- [hw/BUILD](hw/BUILD)
- [hw/ip/BUILD](hw/ip/BUILD)
- [hw/ip/prim/rtl/prim_subreg.sv](hw/ip/prim/rtl/prim_subreg.sv)
- [hw/ip_templates/alert_handler/dv/env/alert_handler_env.core.tpl](hw/ip_templates/alert_handler/dv/env/alert_handler_env.core.tpl)
- [hw/top/BUILD](hw/top/BUILD)
- [hw/top/README.md](hw/top/README.md)
- [hw/top/defs.bzl](hw/top/defs.bzl)
- [hw/top/doc/create_top.md](hw/top/doc/create_top.md)
- [hw/top/doc/top_desc.md](hw/top/doc/top_desc.md)
- [hw/top/tock/BUILD](hw/top/tock/BUILD)
- [hw/top_darjeeling/data/otp/BUILD](hw/top_darjeeling/data/otp/BUILD)
- [hw/top_darjeeling/data/otp/defs.bzl](hw/top_darjeeling/data/otp/defs.bzl)
- [hw/top_darjeeling/defs.bzl](hw/top_darjeeling/defs.bzl)
- [hw/top_darjeeling/ip_autogen/alert_handler/dv/env/alert_handler_env.core](hw/top_darjeeling/ip_autogen/alert_handler/dv/env/alert_handler_env.core)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/doc/interfaces.md](hw/top_darjeeling/ip_autogen/racl_ctrl/doc/interfaces.md)
- [hw/top_earlgrey/data/otp/BUILD](hw/top_earlgrey/data/otp/BUILD)
- [hw/top_earlgrey/data/otp/defs.bzl](hw/top_earlgrey/data/otp/defs.bzl)
- [hw/top_earlgrey/data/otp/emulation/BUILD](hw/top_earlgrey/data/otp/emulation/BUILD)
- [hw/top_earlgrey/data/otp/sival_skus/BUILD](hw/top_earlgrey/data/otp/sival_skus/BUILD)
- [hw/top_earlgrey/defs.bzl](hw/top_earlgrey/defs.bzl)
- [hw/top_earlgrey/doc/checklist.md](hw/top_earlgrey/doc/checklist.md)
- [hw/top_earlgrey/ip_autogen/alert_handler/dv/env/alert_handler_env.core](hw/top_earlgrey/ip_autogen/alert_handler/dv/env/alert_handler_env.core)
- [hw/top_englishbreakfast/BUILD](hw/top_englishbreakfast/BUILD)
- [hw/top_englishbreakfast/bitstream/BUILD](hw/top_englishbreakfast/bitstream/BUILD)
- [hw/top_englishbreakfast/defs.bzl](hw/top_englishbreakfast/defs.bzl)
- [hw/top_englishbreakfast/dv/verilator/BUILD](hw/top_englishbreakfast/dv/verilator/BUILD)
- [rules/autogen.bzl](rules/autogen.bzl)
- [rules/coverage/BUILD](rules/coverage/BUILD)
- [rules/opentitan/hw.bzl](rules/opentitan/hw.bzl)
- [rules/otp.bzl](rules/otp.bzl)
- [sw/device/BUILD](sw/device/BUILD)
- [sw/device/info_sections.ld](sw/device/info_sections.ld)
- [sw/device/lib/crypto/drivers/cryptolib_build_info.h](sw/device/lib/crypto/drivers/cryptolib_build_info.h)
- [sw/device/lib/crypto/impl/cryptolib_build_info.c](sw/device/lib/crypto/impl/cryptolib_build_info.c)
- [sw/device/lib/crypto/impl/integrity_unittest.cc](sw/device/lib/crypto/impl/integrity_unittest.cc)
- [sw/device/lib/crypto/include/cryptolib_build_info.h](sw/device/lib/crypto/include/cryptolib_build_info.h)
- [sw/device/lib/dif/autogen/BUILD](sw/device/lib/dif/autogen/BUILD)
- [sw/device/lib/runtime/log.h](sw/device/lib/runtime/log.h)
- [sw/device/lib/testing/test_framework/ottf_start.S](sw/device/lib/testing/test_framework/ottf_start.S)
- [sw/device/silicon_creator/lib/base/chip.h](sw/device/silicon_creator/lib/base/chip.h)
- [sw/device/tock/BUILD](sw/device/tock/BUILD)
- [util/basegen/BUILD](util/basegen/BUILD)
- [util/basegen/lib.py](util/basegen/lib.py)
- [util/dashboard/gen_dashboard_entry.py](util/dashboard/gen_dashboard_entry.py)
- [util/design/data/BUILD](util/design/data/BUILD)
- [util/design/gen-otp-img.py](util/design/gen-otp-img.py)
- [util/design/lib/OtpMemImg.py](util/design/lib/OtpMemImg.py)
- [util/device_sw_utils/extract_sw_logs.py](util/device_sw_utils/extract_sw_logs.py)
- [util/dtgen/dt_api.c.tpl](util/dtgen/dt_api.c.tpl)
- [util/dtgen/dt_api.h.tpl](util/dtgen/dt_api.h.tpl)
- [util/dtgen/dt_ip.c.tpl](util/dtgen/dt_ip.c.tpl)
- [util/dtgen/dt_ip.h.tpl](util/dtgen/dt_ip.h.tpl)
- [util/dtgen/helper.py](util/dtgen/helper.py)
- [util/dttool.py](util/dttool.py)
- [util/fpvgen.py](util/fpvgen.py)
- [util/fpvgen/README.md](util/fpvgen/README.md)
- [util/i2csvg/convert.py](util/i2csvg/convert.py)
- [util/ipgen/README.md](util/ipgen/README.md)
- [util/ipgen/lib.py](util/ipgen/lib.py)
- [util/ipgen/renderer.py](util/ipgen/renderer.py)
- [util/make_new_dif.py](util/make_new_dif.py)
- [util/make_new_dif/ip.py](util/make_new_dif/ip.py)
- [util/make_new_dif/templates/dif_autogen.c.tpl](util/make_new_dif/templates/dif_autogen.c.tpl)
- [util/make_new_dif/templates/dif_autogen.h.tpl](util/make_new_dif/templates/dif_autogen.h.tpl)
- [util/mdbook/difgen.py](util/mdbook/difgen.py)
- [util/mdbook_code_snippet.py](util/mdbook_code_snippet.py)
- [util/reggen/access.py](util/reggen/access.py)
- [util/reggen/alert.py](util/reggen/alert.py)
- [util/reggen/bits.py](util/reggen/bits.py)
- [util/reggen/bus_interfaces.py](util/reggen/bus_interfaces.py)
- [util/reggen/clocking.py](util/reggen/clocking.py)
- [util/reggen/enum_entry.py](util/reggen/enum_entry.py)
- [util/reggen/feature.py](util/reggen/feature.py)
- [util/reggen/field.py](util/reggen/field.py)
- [util/reggen/gen_cfg_md.py](util/reggen/gen_cfg_md.py)
- [util/reggen/inter_signal.py](util/reggen/inter_signal.py)
- [util/reggen/interrupt.py](util/reggen/interrupt.py)
- [util/reggen/lib.py](util/reggen/lib.py)
- [util/reggen/multi_register.py](util/reggen/multi_register.py)
- [util/reggen/params.py](util/reggen/params.py)
- [util/reggen/reg_base.py](util/reggen/reg_base.py)
- [util/reggen/reg_block.py](util/reggen/reg_block.py)
- [util/reggen/reg_pkg.sv.tpl](util/reggen/reg_pkg.sv.tpl)
- [util/reggen/register.py](util/reggen/register.py)
- [util/reggen/systemrdl/BUILD](util/reggen/systemrdl/BUILD)
- [util/reggen/systemrdl/udp.py](util/reggen/systemrdl/udp.py)
- [util/reggen/systemrdl/udp.rdl](util/reggen/systemrdl/udp.rdl)
- [util/reggen/systemrdl_exporter.py](util/reggen/systemrdl_exporter.py)
- [util/reggen/validate.py](util/reggen/validate.py)
- [util/reggen/window.py](util/reggen/window.py)
- [util/tlgen/README.md](util/tlgen/README.md)
- [util/tlgen/item.py](util/tlgen/item.py)
- [util/tlgen/lib.py](util/tlgen/lib.py)
- [util/tlgen/validate.py](util/tlgen/validate.py)
- [util/tlgen/xbar.pkg.sv.tpl](util/tlgen/xbar.pkg.sv.tpl)
- [util/tlgen/xbar.rtl.sv.tpl](util/tlgen/xbar.rtl.sv.tpl)
- [util/topgen/c.py](util/topgen/c.py)
- [util/topgen/intermodule.py](util/topgen/intermodule.py)
- [util/topgen/rust.py](util/topgen/rust.py)
- [util/topgen/templates/toplevel_rnd_cnst_pkg.sv.tpl](util/topgen/templates/toplevel_rnd_cnst_pkg.sv.tpl)
- [util/topgen/top.py](util/topgen/top.py)
- [util/topgen/top_uvm_reg.sv.tpl](util/topgen/top_uvm_reg.sv.tpl)

</details>



## Purpose and Scope

This page details the autogeneration pipeline in OpenTitan that transforms high-level HJSON IP specifications and top-level configurations into C headers, Rust register modules, Device Interface Functions (DIFs), Device Tables (DTs via `dtgen` and `dttool`), register RTL via `reggen` (`register.py`, `ip_block.py`, `gen_rtl.py`), and templated IP/crossbar logic via `ipgen` and `tlgen`. These artifacts are generated at build time using Bazel rules defined in [rules/autogen.bzl:1-20]() and host utilities located in `util/`.

---

## Pipeline Overview and Code Mapping

The autogeneration ecosystem bridges natural language hardware specifications with concrete software APIs, build rules, and synthesis-ready RTL modules. The flow is orchestrated by Bazel and Python host scripts.

**Autogeneration pipeline architecture and code mapping**

```mermaid
flowchart TD
    subgraph "Specification Space"
        A["IP HJSON Specification\n(e.g. hw/ip/uart/data/uart.hjson)"]
        B["Top-Level HJSON\n(top_earlgrey.hjson)"]
    end

    subgraph "Host Generation Tooling Space"
        C["regtool.py\n(util/regtool.py)"]
        D["autogen_dif.py\n(util/autogen_dif.py)"]
        E["dttool.py\n(util/dttool.py)"]
        F["gen_rtl.py\n(util/reggen/gen_rtl.py)"]
    end

    subgraph "Code Entity Output Space"
        G["{ip}_regs.h\n(opentitan_ip_c_header)"]
        H["{ip}.rs\n(opentitan_ip_rust_module)"]
        I["dif_{ip}_autogen.h / .c\n(opentitan_autogen_dif)"]
        J["dt_{ip}.h / dt_{ip}.c\n(Per-IP Device Tables)"]
        K["{ip}_reg_pkg.sv & {ip}_reg_top.sv\n(Register RTL)"]
    end

    A --> C
    A --> D
    A --> E
    A --> F
    B --> E

    C --> G
    C --> H
    D --> I
    E --> J
    F --> K
```

Sources: [rules/autogen.bzl:22-199](), [util/dttool.py:1-100](), [hw/top/BUILD:122-138]()

---

## HJSON IP Specifications and reggen Core

Every IP block in OpenTitan is defined by an HJSON specification file. These files are parsed and validated by the `reggen` library.

- **`IpBlock`**: Defined in [util/reggen/ip_block.py:168-194](), this class parses the top-level block structure, including configuration parameters, register blocks, memories, interrupts, and alerts.
- **`Register`**: Defined in [util/reggen/register.py:100-119](), this class represents individual registers, validating properties like software access (`swaccess`), hardware access (`hwaccess`), and shadowed register attributes (`shadowed`, `update_err_alert`).
- **`Field`**: Defined in [util/reggen/field.py:75-88](), this class models bit fields within registers, computing reset values (`resval`) and multi-bit boolean (`mubi`) encodings.

Sources: [util/reggen/ip_block.py:87-194](), [util/reggen/register.py:100-135](), [util/reggen/field.py:75-135]()

---

## C and Rust Register Headers

### Bazel Rules and Ruleset Integration

C register headers and Rust modules are generated via Bazel macros in [rules/autogen.bzl:22-167](). 

- **`opentitan_ip_c_header`**: Wrapped around `opentitan_ip_c_header_rule` [rules/autogen.bzl:68-86](), this rule invokes `util/regtool.py` with the `-D` flag to emit `#define` macros for every register and field offset. It returns a `CcInfo` provider [rules/autogen.bzl:55-58]() so that consumers can depend on it via `cc_library`.
- **`opentitan_ip_rust_module`**: Wrapped around `opentitan_ip_rust_module_rule` [rules/autogen.bzl:136-153](), this rule calls `util/regtool.py` with `--rust` or `--tock` flags to produce type-safe Rust register modules [rules/autogen.bzl:110-115]().

**Mass instantiation of register headers** in [hw/top/BUILD:122-138]():
```python
[
    opentitan_ip_c_header(
        name = "{}_c_regs".format(ip),
        ip = ip,
    )
    for ip in ALL_IP_NAMES
]
```

Sources: [rules/autogen.bzl:22-167](), [hw/top/BUILD:122-138]()

---

## Device Interface Functions (DIFs)

Device Interface Functions provide the low-level runtime C API for interacting with hardware peripherals. 

### Autogeneration via `autogen_dif`

The Bazel macro `opentitan_autogen_dif` (defined in [rules/autogen.bzl:201-255]()) invokes the `autogen_dif` execution rule ([rules/autogen.bzl:169-199]()). 

**DIF autogeneration data flow**

```mermaid
flowchart LR
    A["IP HJSON\n(hw/ip/{ip}/data/{ip}.hjson)"] --> B["autogen_dif.py\n(util/autogen_dif.py)"]
    B --> C["Mako Templates\n(util/make_new_dif/templates/)"]
    C --> D["dif_{ip}_autogen.h\nAutogenerated Header"]
    C --> E["dif_{ip}_autogen.c\nAutogenerated Source"]
    C --> F["dif_{ip}_autogen_unittest.cc\nUnit Test Scaffolding"]
```

Sources: [rules/autogen.bzl:169-255](), [util/make_new_dif/templates/dif_autogen.c.tpl:1-50]()

---

## Device Tables via dtgen and dttool

The Device Table (DT) system decouples firmware from hardcoded memory maps by generating a unified C descriptor structure for all chip instances.

### Key Python Classes and Templates

- **`TopHelper` and `IpHelper`**: Located in `util/dtgen/helper.py`, these classes aggregate top-level module instances and IP-specific register blocks, interrupts, alerts, and clocks.
- **BaseType Hierarchy**: `BaseType`, `ScalarType`, `ArrayMapType`, and `StructType` in [util/dtgen/helper.py:24-192]() handle the programmatic rendering of C types, struct layouts, and static initializers.
- **Templates**: `util/dtgen/dt_ip.h.tpl`, `util/dtgen/dt_ip.c.tpl`, and `util/dtgen/dt_api.h.tpl` define the structure of generated DT headers. For instance, `dt_{ip}_reg_block` and `dt_{ip}_irq_to_plic_id` are generated directly from these templates [util/dtgen/dt_ip.h.tpl:166-222]().

Sources: [util/dttool.py:1-100](), [util/dtgen/helper.py:24-192](), [util/dtgen/dt_ip.h.tpl:1-150]()

---

## Register RTL Generation (`gen_rtl.py`)

When building hardware targets, `regtool.py` or `gen_rtl.py` translates IP HJSON specifications into synthesizable SystemVerilog register files.

- **`{block}_reg_pkg.sv`**: Generates type definitions, register address decoding constants, and `reg2hw`/`hw2reg` packed struct definitions.
- **`{block}_reg_top.sv`**: Implements the TL-UL bus protocol adapter, register write/read handshaking, error signaling, and shadowed register parity checkers.

Sources: [util/reggen/register.py:1-50](), [util/reggen/field.py:1-50](), [hw/ip/rram_ctrl/rtl/rram_ctrl.sv:19-110]()

---

## IPGen and TLGen Templates

Beyond standard register generation, OpenTitan utilizes templating engines for parametric IP blocks and interconnect crossbars:

- **`ipgen` (`util/ipgen/`)**: Renders parametric IP instances from template directories (`hw/ip_templates/`) based on top-level instantiation parameters.
- **`tlgen` (`util/tlgen/`)**: Generates Tile-Link Uncached (TL-UL) crossbars (`xbar.rtl.sv.tpl`), routing requests and responses between host and device ports based on address decoding maps.

Sources: [util/ipgen/lib.py:1-50](), [util/tlgen/xbar.rtl.sv.tpl:1-50]()

---

# Page: Hardware Architecture

# Hardware Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/prim_generic/prim_generic_ram_1p.core](hw/ip/prim_generic/prim_generic_ram_1p.core)
- [hw/ip/prim_generic/prim_generic_ram_1r1w.core](hw/ip/prim_generic/prim_generic_ram_1r1w.core)
- [hw/ip/prim_generic/prim_generic_ram_2p.core](hw/ip/prim_generic/prim_generic_ram_2p.core)
- [hw/ip/prim_xilinx/prim_xilinx_ram_1p.core](hw/ip/prim_xilinx/prim_xilinx_ram_1p.core)
- [hw/top_darjeeling/chip_darjeeling_asic.core](hw/top_darjeeling/chip_darjeeling_asic.core)
- [hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson](hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson)
- [hw/top_darjeeling/data/top_darjeeling.hjson](hw/top_darjeeling/data/top_darjeeling.hjson)
- [hw/top_darjeeling/rtl/autogen/darjeeling_pd_main.sv](hw/top_darjeeling/rtl/autogen/darjeeling_pd_main.sv)
- [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv](hw/top_darjeeling/rtl/autogen/top_darjeeling.sv)
- [hw/top_darjeeling/top_darjeeling.core](hw/top_darjeeling/top_darjeeling.core)
- [hw/top_earlgrey/chip_earlgrey_asic.core](hw/top_earlgrey/chip_earlgrey_asic.core)
- [hw/top_earlgrey/chip_earlgrey_cw340.core](hw/top_earlgrey/chip_earlgrey_cw340.core)
- [hw/top_earlgrey/chip_earlgrey_verilator.core](hw/top_earlgrey/chip_earlgrey_verilator.core)
- [hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson](hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson)
- [hw/top_earlgrey/data/top_earlgrey.hjson](hw/top_earlgrey/data/top_earlgrey.hjson)
- [hw/top_earlgrey/data/xbar_main.hjson](hw/top_earlgrey/data/xbar_main.hjson)
- [hw/top_earlgrey/ip/ast/ast.core](hw/top_earlgrey/ip/ast/ast.core)
- [hw/top_earlgrey/padring.core](hw/top_earlgrey/padring.core)
- [hw/top_earlgrey/rtl/autogen/earlgrey_pd_main.sv](hw/top_earlgrey/rtl/autogen/earlgrey_pd_main.sv)
- [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv](hw/top_earlgrey/rtl/autogen/top_earlgrey.sv)
- [hw/top_earlgrey/top_earlgrey.core](hw/top_earlgrey/top_earlgrey.core)
- [hw/top_englishbreakfast/chip_englishbreakfast_cw305.core](hw/top_englishbreakfast/chip_englishbreakfast_cw305.core)
- [hw/top_englishbreakfast/data/autogen/top_englishbreakfast.gen.hjson](hw/top_englishbreakfast/data/autogen/top_englishbreakfast.gen.hjson)
- [hw/top_englishbreakfast/data/top_englishbreakfast.hjson](hw/top_englishbreakfast/data/top_englishbreakfast.hjson)
- [hw/top_englishbreakfast/rtl/autogen/top_englishbreakfast.sv](hw/top_englishbreakfast/rtl/autogen/top_englishbreakfast.sv)
- [hw/top_englishbreakfast/top_englishbreakfast.core](hw/top_englishbreakfast/top_englishbreakfast.core)
- [hw/top_englishbreakfast/top_englishbreakfast_racl_pkg.core](hw/top_englishbreakfast/top_englishbreakfast_racl_pkg.core)
- [rules/opentitan/qemu.bzl](rules/opentitan/qemu.bzl)
- [util/topgen.py](util/topgen.py)
- [util/topgen/c_test.py](util/topgen/c_test.py)
- [util/topgen/lib.py](util/topgen/lib.py)
- [util/topgen/merge.py](util/topgen/merge.py)
- [util/topgen/templates/toplevel.c.tpl](util/topgen/templates/toplevel.c.tpl)
- [util/topgen/templates/toplevel.h.tpl](util/topgen/templates/toplevel.h.tpl)
- [util/topgen/templates/toplevel.rs.tpl](util/topgen/templates/toplevel.rs.tpl)
- [util/topgen/validate.py](util/topgen/validate.py)

</details>



This page provides an overview of the OpenTitan hardware architecture: how top-level chip designs are structured, what IP blocks they contain, how interconnects and access controls are established, and how hardware verification is organized. It serves as the parent page for the hardware subtree of the OpenTitan codebase.

- For the detailed top-level generation process, see [Top-Level Generation with topgen.py](#3.1).
- For deep dives on individual IP blocks and accelerators, see [Hardware IP Blocks](#3.2).
- For templated IP, RACL policies, and SoC integration wrappers, see [IP Templates, RACL and SoC Integration](#3.3).
- For verification methodologies, lint flows, and simulation setups, see [Hardware Verification](#3.4).

---

## Chip Designs and Top-Level Generation

OpenTitan supports multiple top-level chip configurations, each defined by an HJSON specification file and synthesized into concrete SystemVerilog RTL via `util/topgen.py` [util/topgen.py:5-75](). The three primary targets are **Earl Grey** (discrete silicon root of trust), **Darjeeling** (integrated embedded root of trust), and **English Breakfast** (reduced FPGA subset).

| Design | Config HJSON | Generated RTL | Description |
|---|---|---|---|
| **Earl Grey** | [hw/top_earlgrey/data/top_earlgrey.hjson]() | [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv]() | Discrete silicon RoT with dedicated Flash and Key Manager |
| **Darjeeling** | [hw/top_darjeeling/data/top_darjeeling.hjson]() | [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv]() | Integrated RoT with DMA, DOE Mailboxes, and RACL support |
| **English Breakfast** | [hw/top_englishbreakfast/data/top_englishbreakfast.hjson]() | [hw/top_englishbreakfast/rtl/autogen/top_englishbreakfast.sv]() | Streamlined FPGA subset for lightweight prototyping |

### Top-Level Generation Data Flow

```mermaid
flowchart TD
  A["TopHjsonSpec[\"top_earlgrey.hjson\"]" --> B["TopgenScript[\"util/topgen.py\"]"]
  C["IpBlockSpec[\"hw/ip/\"]" --> B
  D["IpTemplate[\"hw/ip_templates/\"]" --> B
  B --> E["GenHjson[\"top_earlgrey.gen.hjson\"]"]
  B --> F["TopLevelRtl[\"top_earlgrey.sv\"]"]
  B --> G["CrossbarRtl[\"xbar_main.sv\"]"]
  B --> H["IpAutogen[\"ip_autogen/\"]"]
```
Sources: [util/topgen.py:5-75](), [hw/top_earlgrey/data/top_earlgrey.hjson:1-10](), [hw/top_darjeeling/data/top_darjeeling.hjson:1-10]()

For details on configuration parameters, Mako templating, and amend steps, see [Top-Level Generation with topgen.py](#3.1).

---

## Bus Interconnect, Address Spaces, and RACL

All peripheral and security IP blocks communicate over **TL-UL** (TileLink Uncached Lightweight), a standardized, low-overhead request/response bus protocol. Modules expose `tl_h2d_t` and `tl_d2h_t` signals, interconnected via auto-generated crossbars (`xbar_main`, `xbar_peri`) [hw/top_earlgrey/data/xbar_main.hjson:1-10]().

Darjeeling introduces advanced multi-domain address spaces and **RACL** (Register Access Control List) policies to restrict peripheral and memory access based on execution context and hardware roles:

| Address Space / Policy | Target Code Entity | Purpose |
|---|---|---|
| `hart` | [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv:144-147]() | Main RISC-V CPU and debug module memory map |
| `soc_mbx` | [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv:107-116]() | External SoC mailbox communication windows |
| `racl_config` | [hw/top_darjeeling/data/top_darjeeling.hjson:13]() | System-wide RACL access control policies |

Sources: [hw/top_darjeeling/data/top_darjeeling.hjson:13](), [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv:107-151]()

---

## Clock and Reset Architecture

Clocks and resets are centrally managed by `clkmgr_aon` and `rstmgr_aon`. Clocks are divided into power-up, transactional (`trans` for AES, HMAC, KMAC, OTBN), peripheral (`peri`), and infrastructure groups with configurable software gating (`sw_cg`) [hw/top_earlgrey/data/top_earlgrey.hjson:98-110](), [hw/top_darjeeling/data/top_darjeeling.hjson:86-96](). Resets form a hierarchical tree rooted at power-on-reset (`por_aon`), tracking power domains and synchronizing clocks [hw/top_earlgrey/data/top_earlgrey.hjson:120-155](), [hw/top_darjeeling/data/top_darjeeling.hjson:100-141]().

Sources: [hw/top_earlgrey/data/top_earlgrey.hjson:34-110](), [hw/top_darjeeling/data/top_darjeeling.hjson:40-141]()

---

## Hardware IP Blocks Overview

The OpenTitan IP ecosystem combines cryptographic accelerators, security managers, and standard peripherals. 

### IP and SoC Integration Architecture

```mermaid
flowchart LR
  subgraph "SecurityCore"
    Ibex["IbexCore[\"rv_core_ibex\"]"]
    KeyMgr["KeyManager[\"keymgr_dpe\"]"]
  end
  subgraph "CryptoAccelerators"
    AES["AesBlock[\"aes\"]"]
    KMAC["KmacBlock[\"kmac\"]"]
    OTBN["OtbnBlock[\"otbn\"]"]
  end
  subgraph "SoCIntegration"
    DMA["DmaController[\"dma\"]"]
    Mailbox["MbxBlock[\"mbx_hostif\"]"]
    RaclCtrl["RaclControl[\"racl_ctrl\"]"]
  end
  Ibex --> AES
  Ibex --> KMAC
  KeyMgr --> AES
  DMA --> Mailbox
  RaclCtrl --> AES
```
Sources: [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv:13-156](), [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv:13-152]()

### Child Topics under Hardware IP Blocks
- **DMA Controller**: High-speed memory-to-memory copy, inline SHA2 hashing, and RACL enforcement [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv:110-115](). For details, see [DMA Controller](#3.2.1).
- **USBDEV Controller**: USB 2.0 device controller, endpoint FIFOs, AON wakeup, and UVM environment [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv:65-68](). For details, see [USBDEV Controller](#3.2.2).
- **Entropy Source & CSRNG**: Health tests, NIST SP800-90A CTR_DRBG construction, and secure PRNG pipelines [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv:120-126](). For details, see [Entropy Source](#3.2.3) and [CSRNG](#3.2.4).
- **HMAC, AES, KMAC & OTBN**: Cryptographic engines supporting SHA-2/3, AES-GCM, keyed MAC, and big-number elliptic curve/RSA operations [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv:95-117](). For details, see [HMAC and SHA-2 Accelerator](#3.2.5), [AES Accelerator](#3.2.10), [KMAC and SHA-3](#3.2.11), and [OTBN Big Number Accelerator](#3.2.12).
- **Key Manager DPE**: DICE Protection Environment support, key derivation, and sideloading [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv:79-80](). For details, see [Key Manager DPE](#3.2.6).
- **DOE Mailbox**: Secure request/response channel between host SoC and Root of Trust [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv:96-104](). For details, see [DOE Mailbox](#3.2.7).
- **I2C, I3C, and Peripherals**: Communication controllers, SPI hosts/devices, GPIO, and UART [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv:15-54](). For details, see [I2C and I3C Controllers](#3.2.8).
- **Debug, ROM, and Lifecycle**: RISC-V debug module (`rv_dm`), scrambled ROM controllers (`rom_ctrl`), lifecycle state machine (`lc_ctrl`), and OTP controller (`otp_ctrl`) [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv:55-146](). For details, see [RISC-V Debug Module (RV_DM)](#3.2.9), [ROM Controller and Memory Controllers](#3.2.13), and [Lifecycle Controller and OTP](#3.2.14).

For complete sub-block descriptions, see [Hardware IP Blocks](#3.2).

---

## IP Templates, RACL and SoC Integration

Templated IP blocks (`hw/ip_templates/`) are instantiated and customized per top-level target via `ipgen` and `topgen.py` [util/topgen.py:25-26](). This includes register access control enforcement (`racl_ctrl`, `top_racl_pkg`), Ibex core wrappers (`rv_core_ibex`), analog sensor top models (`ast`), and chip-level padring/wrapper definitions [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv:13-152]().

- For RACL policies and access range checkers, see [RACL Control and Access Range Check](#3.3.1).
- For Ibex core wrappers and SoC proxies, see [Ibex Core Wrapper and SoC Proxy](#3.3.2).
- For AST analog blocks and chiplevel wrappers, see [Analog Sensor Top (AST) and Chip-Level Wrappers](#3.3.3).

---

## Hardware Verification Methodology

OpenTitan employs a rigorous, multi-layered verification strategy combining IP-level UVM testbenches, chip-level simulation, formal property verification (FPV), lint checks, and clock domain crossing (CDC/RDC) analysis.

```mermaid
flowchart TD
  UVMBase["UvmBaseLibrary[\"hw/dv/sv/cip_lib/\"]" --> IpDv["IpLevelDv[\"hw/ip/*/dv/\"]"]
  UVMBase --> ChipDv["ChipLevelDv[\"hw/top_*/dv/\"]"]
  IpDv --> Formal["FormalVerification[\"fpv/\"]"]
  ChipDv --> SimEnv["SimulationEnvs[\"sim_verilator\"]"]
```
Sources: [util/topgen.py:42](), [hw/top_darjeeling/dv/env/chip_if.sv]()

- For chip-level simulation configurations and testplans, see [Chip-Level Verification Strategy](#3.4.1).
- For CIP base classes, TL-UL agents, and backdoor access utilities, see [IP-Level Verification with UVM](#3.4.2).
- For lint, slang elaboration, and JasperGold formal scripts, see [Lint, Formal and Synthesis Flows](#3.4.3).

---
Sources: [util/topgen.py:5-75](), [hw/top_earlgrey/data/top_earlgrey.hjson:1-155](), [hw/top_darjeeling/data/top_darjeeling.hjson:1-166](), [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv:13-152](), [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv:13-156]()

---

# Page: Top-Level Generation with topgen.py

# Top-Level Generation with topgen.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip_templates/alert_handler/dv/env/alert_handler_env.core.tpl](hw/ip_templates/alert_handler/dv/env/alert_handler_env.core.tpl)
- [hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson](hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson)
- [hw/top_darjeeling/data/top_darjeeling.hjson](hw/top_darjeeling/data/top_darjeeling.hjson)
- [hw/top_darjeeling/ip_autogen/alert_handler/dv/env/alert_handler_env.core](hw/top_darjeeling/ip_autogen/alert_handler/dv/env/alert_handler_env.core)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/doc/interfaces.md](hw/top_darjeeling/ip_autogen/racl_ctrl/doc/interfaces.md)
- [hw/top_darjeeling/rtl/autogen/darjeeling_pd_main.sv](hw/top_darjeeling/rtl/autogen/darjeeling_pd_main.sv)
- [hw/top_darjeeling/rtl/autogen/top_darjeeling.sv](hw/top_darjeeling/rtl/autogen/top_darjeeling.sv)
- [hw/top_darjeeling/rtl/autogen/top_racl_pkg.sv](hw/top_darjeeling/rtl/autogen/top_racl_pkg.sv)
- [hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson](hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson)
- [hw/top_earlgrey/data/top_earlgrey.hjson](hw/top_earlgrey/data/top_earlgrey.hjson)
- [hw/top_earlgrey/doc/memory_map.md](hw/top_earlgrey/doc/memory_map.md)
- [hw/top_earlgrey/dv/autogen/tb__alert_handler_connect.sv](hw/top_earlgrey/dv/autogen/tb__alert_handler_connect.sv)
- [hw/top_earlgrey/dv/autogen/tb__xbar_connect.sv](hw/top_earlgrey/dv/autogen/tb__xbar_connect.sv)
- [hw/top_earlgrey/dv/autogen/xbar_env_pkg__params.sv](hw/top_earlgrey/dv/autogen/xbar_env_pkg__params.sv)
- [hw/top_earlgrey/dv/autogen/xbar_tgl_excl.cfg](hw/top_earlgrey/dv/autogen/xbar_tgl_excl.cfg)
- [hw/top_earlgrey/ip/xbar_main/data/autogen/xbar_main.gen.hjson](hw/top_earlgrey/ip/xbar_main/data/autogen/xbar_main.gen.hjson)
- [hw/top_earlgrey/ip/xbar_main/dv/autogen/xbar_cover.cfg](hw/top_earlgrey/ip/xbar_main/dv/autogen/xbar_cover.cfg)
- [hw/top_earlgrey/ip/xbar_main/dv/autogen/xbar_env_pkg__params.sv](hw/top_earlgrey/ip/xbar_main/dv/autogen/xbar_env_pkg__params.sv)
- [hw/top_earlgrey/ip/xbar_main/rtl/autogen/tl_main_pkg.sv](hw/top_earlgrey/ip/xbar_main/rtl/autogen/tl_main_pkg.sv)
- [hw/top_earlgrey/ip/xbar_peri/data/autogen/xbar_peri.gen.hjson](hw/top_earlgrey/ip/xbar_peri/data/autogen/xbar_peri.gen.hjson)
- [hw/top_earlgrey/ip/xbar_peri/dv/autogen/xbar_cover.cfg](hw/top_earlgrey/ip/xbar_peri/dv/autogen/xbar_cover.cfg)
- [hw/top_earlgrey/ip/xbar_peri/dv/autogen/xbar_env_pkg__params.sv](hw/top_earlgrey/ip/xbar_peri/dv/autogen/xbar_env_pkg__params.sv)
- [hw/top_earlgrey/ip/xbar_peri/rtl/autogen/tl_peri_pkg.sv](hw/top_earlgrey/ip/xbar_peri/rtl/autogen/tl_peri_pkg.sv)
- [hw/top_earlgrey/ip_autogen/alert_handler/dv/env/alert_handler_env.core](hw/top_earlgrey/ip_autogen/alert_handler/dv/env/alert_handler_env.core)
- [hw/top_earlgrey/rtl/autogen/chip_earlgrey_asic.sv](hw/top_earlgrey/rtl/autogen/chip_earlgrey_asic.sv)
- [hw/top_earlgrey/rtl/autogen/chip_earlgrey_cw340.sv](hw/top_earlgrey/rtl/autogen/chip_earlgrey_cw340.sv)
- [hw/top_earlgrey/rtl/autogen/chip_earlgrey_verilator.sv](hw/top_earlgrey/rtl/autogen/chip_earlgrey_verilator.sv)
- [hw/top_earlgrey/rtl/autogen/earlgrey_pd_aon.sv](hw/top_earlgrey/rtl/autogen/earlgrey_pd_aon.sv)
- [hw/top_earlgrey/rtl/autogen/earlgrey_pd_main.sv](hw/top_earlgrey/rtl/autogen/earlgrey_pd_main.sv)
- [hw/top_earlgrey/rtl/autogen/top_earlgrey.sv](hw/top_earlgrey/rtl/autogen/top_earlgrey.sv)
- [hw/top_earlgrey/rtl/autogen/top_earlgrey_pkg.sv](hw/top_earlgrey/rtl/autogen/top_earlgrey_pkg.sv)
- [hw/top_earlgrey/rtl/autogen/top_racl_pkg.sv](hw/top_earlgrey/rtl/autogen/top_racl_pkg.sv)
- [hw/top_earlgrey/sw/autogen/chip/top_earlgrey.rs](hw/top_earlgrey/sw/autogen/chip/top_earlgrey.rs)
- [hw/top_earlgrey/sw/autogen/top_earlgrey.h](hw/top_earlgrey/sw/autogen/top_earlgrey.h)
- [hw/top_earlgrey/sw/autogen/top_memory.h](hw/top_earlgrey/sw/autogen/top_memory.h)
- [hw/top_earlgrey/templates/chiplevel.sv.tpl](hw/top_earlgrey/templates/chiplevel.sv.tpl)
- [hw/top_englishbreakfast/data/autogen/top_englishbreakfast.gen.hjson](hw/top_englishbreakfast/data/autogen/top_englishbreakfast.gen.hjson)
- [hw/top_englishbreakfast/data/top_englishbreakfast.hjson](hw/top_englishbreakfast/data/top_englishbreakfast.hjson)
- [hw/top_englishbreakfast/ip/ast/rtl/ast.sv](hw/top_englishbreakfast/ip/ast/rtl/ast.sv)
- [hw/top_englishbreakfast/ip/ast/rtl/ast_aon.sv](hw/top_englishbreakfast/ip/ast/rtl/ast_aon.sv)
- [hw/top_englishbreakfast/rtl/autogen/chip_englishbreakfast_cw305.sv](hw/top_englishbreakfast/rtl/autogen/chip_englishbreakfast_cw305.sv)
- [hw/top_englishbreakfast/rtl/autogen/chip_englishbreakfast_verilator.sv](hw/top_englishbreakfast/rtl/autogen/chip_englishbreakfast_verilator.sv)
- [hw/top_englishbreakfast/rtl/autogen/top_englishbreakfast.sv](hw/top_englishbreakfast/rtl/autogen/top_englishbreakfast.sv)
- [hw/top_englishbreakfast/rtl/autogen/top_racl_pkg.sv](hw/top_englishbreakfast/rtl/autogen/top_racl_pkg.sv)
- [hw/top_englishbreakfast/templates/chiplevel.sv.tpl](hw/top_englishbreakfast/templates/chiplevel.sv.tpl)
- [util/ipgen/README.md](util/ipgen/README.md)
- [util/ipgen/lib.py](util/ipgen/lib.py)
- [util/ipgen/renderer.py](util/ipgen/renderer.py)
- [util/raclgen.py](util/raclgen.py)
- [util/raclgen/lib.py](util/raclgen/lib.py)
- [util/reggen/alert.py](util/reggen/alert.py)
- [util/reggen/bus_interfaces.py](util/reggen/bus_interfaces.py)
- [util/reggen/clocking.py](util/reggen/clocking.py)
- [util/reggen/gen_cfg_md.py](util/reggen/gen_cfg_md.py)
- [util/reggen/inter_signal.py](util/reggen/inter_signal.py)
- [util/reggen/interrupt.py](util/reggen/interrupt.py)
- [util/reggen/lib.py](util/reggen/lib.py)
- [util/reggen/params.py](util/reggen/params.py)
- [util/reggen/validate.py](util/reggen/validate.py)
- [util/tlgen/README.md](util/tlgen/README.md)
- [util/tlgen/item.py](util/tlgen/item.py)
- [util/tlgen/lib.py](util/tlgen/lib.py)
- [util/tlgen/validate.py](util/tlgen/validate.py)
- [util/tlgen/xbar.pkg.sv.tpl](util/tlgen/xbar.pkg.sv.tpl)
- [util/tlgen/xbar.rtl.sv.tpl](util/tlgen/xbar.rtl.sv.tpl)
- [util/topgen.py](util/topgen.py)
- [util/topgen/c.py](util/topgen/c.py)
- [util/topgen/c_test.py](util/topgen/c_test.py)
- [util/topgen/intermodule.py](util/topgen/intermodule.py)
- [util/topgen/lib.py](util/topgen/lib.py)
- [util/topgen/merge.py](util/topgen/merge.py)
- [util/topgen/rust.py](util/topgen/rust.py)
- [util/topgen/templates/top_racl_pkg.sv.tpl](util/topgen/templates/top_racl_pkg.sv.tpl)
- [util/topgen/templates/toplevel.c.tpl](util/topgen/templates/toplevel.c.tpl)
- [util/topgen/templates/toplevel.h.tpl](util/topgen/templates/toplevel.h.tpl)
- [util/topgen/templates/toplevel.rs.tpl](util/topgen/templates/toplevel.rs.tpl)
- [util/topgen/templates/toplevel_racl_pkg.sv.tpl](util/topgen/templates/toplevel_racl_pkg.sv.tpl)
- [util/topgen/templates/toplevel_racl_pkg_parameters.tpl](util/topgen/templates/toplevel_racl_pkg_parameters.tpl)
- [util/topgen/templates/toplevel_rnd_cnst_pkg.sv.tpl](util/topgen/templates/toplevel_rnd_cnst_pkg.sv.tpl)
- [util/topgen/top.py](util/topgen/top.py)
- [util/topgen/top_uvm_reg.sv.tpl](util/topgen/top_uvm_reg.sv.tpl)
- [util/topgen/validate.py](util/topgen/validate.py)

</details>



## Purpose and Scope

This page describes `util/topgen.py`, the core Python script responsible for generating top-level SystemVerilog RTL, crossbar interconnects, RACL access control packages, and elaborated HJSON configuration files from a chip's top-level HJSON specification. It covers the input format, validation rules, ordered merge and amendment passes (`util/topgen/merge.py`), ipgen-based dynamic IP rendering, Mako template rendering, crossbar generation, RACL package generation, and the concrete chiplevel templates and outputs for OpenTitan chip targets: Earl Grey, Darjeeling, and English Breakfast.

---

## Invocation and Command Structure

The canonical invocation script for generating top-level hardware artifacts is `util/topgen.py`. The command structure expects a top-level HJSON input file and an output directory path, as defined by `GENCMD` in `[util/topgen.py:71-72]()`:

```bash
util/topgen.py -t hw/{top_name}/data/{top_name}.hjson -o hw/{top_name}/
```

This command string is automatically stamped as a warning banner into all auto-generated SystemVerilog and HJSON output files across the repository.

Sources: `[util/topgen.py:71-72]()`

---

## Input Configuration Format and Schema Validation

Each chip variant is defined by a primary HJSON specification file located under `hw/top_{top_name}/data/top_{top_name}.hjson`. The input dictionary is validated by `validate_top` against required and optional dictionaries specified in `[util/topgen/validate.py:45-82]()`.

### Required and Optional Top-Level Keys

The top-level configuration structure must supply keys defined in `top_required` and may supply optional parameters defined in `top_optional`:

| Key | Type | Description |
|-----|------|-------------|
| `name` | string | Chip name identifier (`earlgrey`, `darjeeling`, `englishbreakfast`) |
| `type` | string | Constant identifier (`"top"`) |
| `clocks` | group | Raw clock sources, derived clocks, and clock grouping rules |
| `resets` | list | Hierarchical reset nodes and reset tree connections |
| `addr_spaces` | group | Named address spaces and subspace memory map definitions |
| `module` | list | List of instantiated IP blocks and their attributes |
| `xbar` | list | Crossbar interconnect configurations |
| `pinout` | group | Physical padring and IO bank assignments |
| `pinmux` | group | Pinmux multiplexer and dedicated signal mappings |
| `unmanaged_clocks` | list | External clock inputs bypassing `clkmgr` |

Optional keys include `racl_config` (specifying register access control policies for chips like Darjeeling), `power` domains, `reset_requests`, `seed` configurations, `outgoing_alert`, and `outgoing_interrupt`.

### Module Attributes (`attr`)

Within the `module` list, each IP instance specifies its processing mode via `attr`:
- **`normal`** (default): Loaded from `hw/ip/{type}/data/{type}.hjson`; no standalone code generation.
- **`ipgen`**: Rendered dynamically via `ipgen_render()` from `hw/ip_templates/{template_type}/` into `ip_autogen/{name}/` (`[util/topgen.py:158-176]()`).
- **`reggen_top`**: Instantiated and associated with a top-specific register file generated via `reggen`.
- **`reggen_only`**: Register file generated for internal or testing visibility, but not instantiated in the top-level RTL.

Sources: `[util/topgen/validate.py:45-82]()`, `[util/topgen.py:158-176]()`

---

## Generation Pipeline and Architecture

The `topgen.py` execution flow loads the top HJSON, loads all referenced IP HJSON blocks into a `name_to_block` dictionary, runs elaboration and amendment passes, renders dynamic IP templates, generates crossbar interconnects, and invokes Mako templates to produce the final RTL and elaborated HJSON files.

Diagram Title: "Topgen Pipeline Code Flow"

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Configuration Space"]
        TopHjson["top_X.hjson file"]
        IpBlockHjson["ip_block.hjson files"]
        IpTemplates["ip_templates/ directory"]
        XbarHjson["xbar.hjson files"]
        RaclHjson["racl.hjson policy"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (util/topgen.py)"]
        LoadTop["validate_top() in validate.py"]
        Elaborate["elaborate_instances() in merge.py"]
        Amend["amend_* functions in merge.py"]
        IpgenRender["ipgen_render() / ipgen_hjson_render()"]
        XbarGen["get_hjsonobj_xbars() in topgen/"]
        TopTpl["generate_top() via Mako Template"]
    end

    subgraph OutputSpace ["Generated Artifacts"]
        GenHjson["top_X.gen.hjson"]
        TopSv["top_X.sv RTL wrapper"]
        IpAutogen["ip_autogen/ directory"]
        XbarRtl["xbar_*.sv RTL"]
    end

    TopHjson --> LoadTop
    IpBlockHjson --> Elaborate
    IpTemplates --> IpgenRender
    XbarHjson --> XbarGen
    RaclHjson --> Amend

    LoadTop --> Elaborate
    Elaborate --> Amend
    Amend --> IpgenRender
    Amend --> XbarGen
    Amend --> TopTpl

    IpgenRender --> IpAutogen
    XbarGen --> XbarRtl
    Amend --> GenHjson
    TopTpl --> TopSv
```

Sources: `[util/topgen.py:36-58]`, `[util/topgen.py:138-186]()`, `[util/topgen/merge.py:54-65]()`

---

## Merge and Amendment Phase (`merge.py`)

After loading IP blocks and top specifications, `topgen.py` delegates to `util/topgen/merge.py` to execute an ordered sequence of amendment and wiring passes that mutate the top-level configuration dictionary in place.

Diagram Title: "Amendment Pipeline Code Entities"

```mermaid
flowchart TD
    Start["Load top_X.hjson and IpBlock objects"] --> Elaborate["elaborate_instances(top, name_to_block) [merge.py:54]"]
    Elaborate --> ExtractClocks["extract_clocks(top) [merge.py:23]"]
    ExtractClocks --> ConnectClocks["connect_clocks(top) [merge.py:51]"]
    ConnectClocks --> AmendResets["amend_resets(top) [merge.py:46]"]
    AmendResets --> AmendWkup["amend_wkup(top) [merge.py:46]"]
    AmendWkup --> AmendResetReq["amend_reset_request(top) [merge.py:46]"]
    AmendInterrupt["amend_interrupt(top) [merge.py:46]"] --> AmendAlert["amend_alert(top) [merge.py:46]"]
    AmendResets --> AmendInterrupt
    AmendAlert --> AmendRacl["amend_racl(top) [merge.py:46]"]
    AmendRacl --> AmendPinmux["amend_pinmux_io(top) [merge.py:46]"]
    AmendPinmux --> ValidateFinal["validate_top(top) [validate.py:11]"]
```

### Key Amendment Functions

1. **`elaborate_instances()` (`[util/topgen/merge.py:54-65]()`)**: Iterates through `top['module']`, fetches the corresponding `IpBlock` object from `name_to_block`, and invokes `elaborate_instance()` to build parameter lists (`param_list`), base address mappings (`base_addrs`), and memory definitions.
2. **`connect_clocks()` (`[util/topgen/merge.py:51]()`)**: Resolves each module's clock requirements against the `clocks.groups` hierarchy declared in the top HJSON, generating fully-qualified clock connection nets.
3. **`amend_interrupt()` (`[util/topgen/merge.py:46]()`)**: Scans all module inter-signal lists for interrupt requests and aggregates them into the interrupt controller structure (`rv_plic`).
4. **`amend_alert()` (`[util/topgen/merge.py:46]()`)**: Collects security alerts from all modules, assigns Local Parameter Groups (LPGs) via `create_alert_lpgs()`, and connects them to `alert_handler`.
5. **`amend_racl()` (`[util/topgen/merge.py:46]()`)**: Active on Darjeeling-class designs with RACL enabled. Parses the RACL configuration file using `raclgen.lib.parse_racl_config` and injects RACL role and policy wires into participating bus endpoints and peripherals.

Sources: `[util/topgen.py:47-53]()`, `[util/topgen/merge.py:54-65]()`

---

## Crossbar (`xbar`) and Interconnect Generation

Top-level communication buses and TL-UL crossbars are generated using `tlgen` and `topgen` helper functions. The `xbar` list in the top HJSON defines instances such as `xbar_main` and `xbar_peri`. 
- `get_hjsonobj_xbars()` (`[util/topgen.py:36]()`) parses crossbar HJSON files.
- `tlgen` calculates address decoders, multiplexers, arbitration policies, and generates the TL-UL crossbar SystemVerilog modules under `hw/top_{top_name}/ip/xbar_{name}/rtl/autogen/`.

Sources: `[util/topgen.py:20-20]`, `[util/topgen.py:36]()`

---

## RACL Package Generation (`top_racl_pkg.sv`)

For chips utilizing Register Access Control Lists (such as Darjeeling), topgen incorporates `raclgen` (`[util/topgen.py:31]()`, `[util/topgen/merge.py:14]()`). 
- The RACL configuration file specified by `racl_config` (e.g., `racl/racl.hjson`, `[hw/top_darjeeling/data/top_darjeeling.hjson:13]`) defines access roles, rigid security policies, and permission mappings.
- `raclgen` generates `top_racl_pkg.sv` (`[hw/top_darjeeling/rtl/autogen/top_racl_pkg.sv:1]()`), which provides SystemVerilog types, role definitions, and policy checking structures consumed by `racl_ctrl` and protected IP blocks.

Sources: `[util/topgen.py:31]`, `[hw/top_darjeeling/data/top_darjeeling.hjson:13]`, `[hw/top_darjeeling/rtl/autogen/top_racl_pkg.sv:1]()`

---

## ipgen-Based IP Rendering

IP blocks defined with `attr: "ipgen"` require template-based instantiation where top-level parameters (such as alert counts, interrupt counts, or bus widths) dictate the generated RTL and HJSON. 

`_ipgen_render_prelude()` (`[util/topgen.py:116-134]()`) initializes an `IpConfig` object linking the template name, instance name, and top-level parameters. `ipgen_render()` (`[util/topgen.py:158-176]()`) uses `IpBlockRenderer` from the `ipgen` package to write rendered files into `ip_autogen/{module_name}/`.

Sources: `[util/topgen.py:25-26]`, `[util/topgen.py:116-176]()`

---

## Mako Template Rendering and Top-Level SystemVerilog Generation

Once all amendment passes, crossbar generations, and IP renderers complete, `generate_top()` (`[util/topgen.py:179-186]`) compiles the final top-level SystemVerilog module using Mako templates.

Each chip defines its Mako template under its respective top directory (e.g., `hw/top_earlgrey/templates/toplevel.sv.tpl`, `hw/top_darjeeling/templates/toplevel.sv.tpl`). These templates iterate over the elaborated `top` dictionary and use helper functions from `topgen.lib` (`[util/topgen/lib.py:1-30]()`) to construct port declarations, interconnect wiring, power domain wrappers, and module instantiations.

Sources: `[util/topgen.py:179-186]`, `[util/topgen/lib.py:1-30]()`

---

## Random Constant Seeding

Security-critical parameters and pseudo-random constants (`RandParameter`) within IP blocks and top-level modules (such as scrambling keys and reset permutations) are populated during `elaborate_instance()` (`[util/topgen/merge.py:67-171]()`). 

Values are fetched using `SecurePrngFactory.get("topgen")` (`[util/topgen/merge.py:33]()`), ensuring reproducible cryptographic seeds governed by the seed configuration validated by `validate_seed_cfg()` (`[util/topgen/validate.py:58]()`).

Sources: `[util/topgen/merge.py:30-51]`, `[util/topgen/validate.py:58]()`

---

## Chip-Level Wrappers and Outputs for Earl Grey, Darjeeling, and English Breakfast

The topgen execution generates tailored outputs for each chip variant, reflecting distinct architectural trade-offs:

| Feature / Attribute | Earl Grey | Darjeeling | English Breakfast |
|---------------------|-----------|------------|-------------------|
| **Top Specification** | `hw/top_earlgrey/data/top_earlgrey.hjson` | `hw/top_darjeeling/data/top_darjeeling.hjson` | `hw/top_englishbreakfast/data/top_englishbreakfast.hjson` |
| **Generated Gen Hjson** | `hw/top_earlgrey/data/autogen/top_earlgrey.gen.hjson` | `hw/top_darjeeling/data/autogen/top_darjeeling.gen.hjson` | `hw/top_englishbreakfast/data/autogen/top_englishbreakfast.gen.hjson` |
| **Top RTL Module** | `hw/top_earlgrey/rtl/autogen/top_earlgrey.sv` | `hw/top_darjeeling/rtl/autogen/top_darjeeling.sv` | `hw/top_englishbreakfast/rtl/autogen/top_englishbreakfast.sv` |
| **Clock Sources** | `main`, `io`, `usb`, `aon` (`[hw/top_earlgrey/data/top_earlgrey.hjson:48-57]()`) | `main`, `io`, `aon` (`[hw/top_darjeeling/data/top_darjeeling.hjson:48-52]()`) | `main`, `io`, `usb`, `aon` (`[hw/top_englishbreakfast/data/autogen/top_englishbreakfast.gen.hjson:26-52]()`) |
| **RACL Support** | Disabled | Enabled (`racl/racl.hjson`) (`[hw/top_darjeeling/rtl/autogen/top_racl_pkg.sv:1]()`) | Disabled |
| **Key Manager** | `keymgr` | `keymgr_dpe` | `keymgr` (subset) |
| **USB Controller** | `usbdev` (`[hw/top_earlgrey/rtl/autogen/top_earlgrey.sv:66]()`) | None | `usbdev` |
| **External Reset Wait**| `false` (`[hw/top_earlgrey/data/top_earlgrey.hjson:21]()`) | `true` (`[hw/top_darjeeling/data/top_darjeeling.hjson:26]()`) | `false` (`[hw/top_englishbreakfast/data/autogen/top_englishbreakfast.gen.hjson:21]()`) |

Sources: `[hw/top_earlgrey/data/top_earlgrey.hjson:1-67]()`, `[hw/top_darjeeling/data/top_darjeeling.hjson:1-52]()`, `[hw/top_englishbreakfast/data/autogen/top_englishbreakfast.gen.hjson:1-52]()`, `[hw/top_earlgrey/rtl/autogen/top_earlgrey.sv:1-70]()`, `[hw/top_darjeeling/rtl/autogen/top_darjeeling.sv:1-70]()`

---

# Page: Hardware IP Blocks

# Hardware IP Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/aes/rtl/aes_prng_masking.sv](hw/ip/aes/rtl/aes_prng_masking.sv)
- [hw/ip/aon_timer/README.md](hw/ip/aon_timer/README.md)
- [hw/ip/aon_timer/data/aon_timer.hjson](hw/ip/aon_timer/data/aon_timer.hjson)
- [hw/ip/aon_timer/data/aon_timer_testplan.hjson](hw/ip/aon_timer/data/aon_timer_testplan.hjson)
- [hw/ip/aon_timer/doc/interfaces.md](hw/ip/aon_timer/doc/interfaces.md)
- [hw/ip/aon_timer/doc/registers.md](hw/ip/aon_timer/doc/registers.md)
- [hw/ip/aon_timer/doc/theory_of_operation.md](hw/ip/aon_timer/doc/theory_of_operation.md)
- [hw/ip/aon_timer/dv/README.md](hw/ip/aon_timer/dv/README.md)
- [hw/ip/aon_timer/dv/aon_timer_sim_cfg.hjson](hw/ip/aon_timer/dv/aon_timer_sim_cfg.hjson)
- [hw/ip/aon_timer/dv/cov/aon_timer_unr_excl.el](hw/ip/aon_timer/dv/cov/aon_timer_unr_excl.el)
- [hw/ip/aon_timer/dv/cov/aon_timer_unr_manually_excluded_excl.el](hw/ip/aon_timer/dv/cov/aon_timer_unr_manually_excluded_excl.el)
- [hw/ip/aon_timer/dv/cov/rtl_exclusions_pending_rtl_changes.el](hw/ip/aon_timer/dv/cov/rtl_exclusions_pending_rtl_changes.el)
- [hw/ip/aon_timer/dv/env/aon_timer_env.core](hw/ip/aon_timer/dv/env/aon_timer_env.core)
- [hw/ip/aon_timer/dv/env/aon_timer_env.sv](hw/ip/aon_timer/dv/env/aon_timer_env.sv)
- [hw/ip/aon_timer/dv/env/aon_timer_env_cfg.sv](hw/ip/aon_timer/dv/env/aon_timer_env_cfg.sv)
- [hw/ip/aon_timer/dv/env/aon_timer_env_cov.sv](hw/ip/aon_timer/dv/env/aon_timer_env_cov.sv)
- [hw/ip/aon_timer/dv/env/aon_timer_env_pkg.sv](hw/ip/aon_timer/dv/env/aon_timer_env_pkg.sv)
- [hw/ip/aon_timer/dv/env/aon_timer_scoreboard.sv](hw/ip/aon_timer/dv/env/aon_timer_scoreboard.sv)
- [hw/ip/aon_timer/dv/env/aon_timer_virtual_sequencer.sv](hw/ip/aon_timer/dv/env/aon_timer_virtual_sequencer.sv)
- [hw/ip/aon_timer/dv/env/seq_lib/aon_timer_base_vseq.sv](hw/ip/aon_timer/dv/env/seq_lib/aon_timer_base_vseq.sv)
- [hw/ip/aon_timer/dv/env/seq_lib/aon_timer_common_vseq.sv](hw/ip/aon_timer/dv/env/seq_lib/aon_timer_common_vseq.sv)
- [hw/ip/aon_timer/dv/env/seq_lib/aon_timer_custom_intr_vseq.sv](hw/ip/aon_timer/dv/env/seq_lib/aon_timer_custom_intr_vseq.sv)
- [hw/ip/aon_timer/dv/env/seq_lib/aon_timer_jump_vseq.sv](hw/ip/aon_timer/dv/env/seq_lib/aon_timer_jump_vseq.sv)
- [hw/ip/aon_timer/dv/env/seq_lib/aon_timer_prescaler_vseq.sv](hw/ip/aon_timer/dv/env/seq_lib/aon_timer_prescaler_vseq.sv)
- [hw/ip/aon_timer/dv/env/seq_lib/aon_timer_smoke_max_thold_vseq.sv](hw/ip/aon_timer/dv/env/seq_lib/aon_timer_smoke_max_thold_vseq.sv)
- [hw/ip/aon_timer/dv/env/seq_lib/aon_timer_smoke_min_thold_vseq.sv](hw/ip/aon_timer/dv/env/seq_lib/aon_timer_smoke_min_thold_vseq.sv)
- [hw/ip/aon_timer/dv/env/seq_lib/aon_timer_smoke_vseq.sv](hw/ip/aon_timer/dv/env/seq_lib/aon_timer_smoke_vseq.sv)
- [hw/ip/aon_timer/dv/env/seq_lib/aon_timer_stress_all_vseq.sv](hw/ip/aon_timer/dv/env/seq_lib/aon_timer_stress_all_vseq.sv)
- [hw/ip/aon_timer/dv/env/seq_lib/aon_timer_vseq_list.sv](hw/ip/aon_timer/dv/env/seq_lib/aon_timer_vseq_list.sv)
- [hw/ip/dma/data/dma.hjson](hw/ip/dma/data/dma.hjson)
- [hw/ip/dma/data/dma_sec_cm_testplan.hjson](hw/ip/dma/data/dma_sec_cm_testplan.hjson)
- [hw/ip/dma/data/dma_testplan.hjson](hw/ip/dma/data/dma_testplan.hjson)
- [hw/ip/dma/doc/registers.md](hw/ip/dma/doc/registers.md)
- [hw/ip/dma/dv/cov/dma_cov.core](hw/ip/dma/dv/cov/dma_cov.core)
- [hw/ip/dma/dv/cov/dma_cov_bind.sv](hw/ip/dma/dv/cov/dma_cov_bind.sv)
- [hw/ip/dma/dv/cov/dma_cov_if.sv](hw/ip/dma/dv/cov/dma_cov_if.sv)
- [hw/ip/dma/dv/dma_sim.core](hw/ip/dma/dv/dma_sim.core)
- [hw/ip/dma/dv/dma_sim_cfg.hjson](hw/ip/dma/dv/dma_sim_cfg.hjson)
- [hw/ip/dma/dv/env/dma_env.core](hw/ip/dma/dv/env/dma_env.core)
- [hw/ip/dma/dv/env/dma_env.sv](hw/ip/dma/dv/env/dma_env.sv)
- [hw/ip/dma/dv/env/dma_env_cfg.sv](hw/ip/dma/dv/env/dma_env_cfg.sv)
- [hw/ip/dma/dv/env/dma_env_cov.sv](hw/ip/dma/dv/env/dma_env_cov.sv)
- [hw/ip/dma/dv/env/dma_env_pkg.sv](hw/ip/dma/dv/env/dma_env_pkg.sv)
- [hw/ip/dma/dv/env/dma_if.sv](hw/ip/dma/dv/env/dma_if.sv)
- [hw/ip/dma/dv/env/dma_pull_seq.sv](hw/ip/dma/dv/env/dma_pull_seq.sv)
- [hw/ip/dma/dv/env/dma_scoreboard.sv](hw/ip/dma/dv/env/dma_scoreboard.sv)
- [hw/ip/dma/dv/env/dma_seq_item.sv](hw/ip/dma/dv/env/dma_seq_item.sv)
- [hw/ip/dma/dv/env/dma_virtual_sequencer.sv](hw/ip/dma/dv/env/dma_virtual_sequencer.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_base_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_base_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_generic_smoke_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_generic_smoke_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_generic_stress_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_generic_stress_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_generic_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_generic_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_handshake_smoke_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_handshake_smoke_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_handshake_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_handshake_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_vseq_list.sv](hw/ip/dma/dv/env/seq_lib/dma_vseq_list.sv)
- [hw/ip/dma/dv/sva/dma_bind.sv](hw/ip/dma/dv/sva/dma_bind.sv)
- [hw/ip/dma/dv/sva/dma_sva.core](hw/ip/dma/dv/sva/dma_sva.core)
- [hw/ip/dma/dv/tb/tb.sv](hw/ip/dma/dv/tb/tb.sv)
- [hw/ip/dma/lint/dma.waiver](hw/ip/dma/lint/dma.waiver)
- [hw/ip/dma/rtl/dma.sv](hw/ip/dma/rtl/dma.sv)
- [hw/ip/dma/rtl/dma_pkg.sv](hw/ip/dma/rtl/dma_pkg.sv)
- [hw/ip/dma/rtl/dma_reg_pkg.sv](hw/ip/dma/rtl/dma_reg_pkg.sv)
- [hw/ip/dma/rtl/dma_reg_top.sv](hw/ip/dma/rtl/dma_reg_top.sv)
- [hw/ip/kmac/README.md](hw/ip/kmac/README.md)
- [hw/ip/kmac/data/kmac.hjson](hw/ip/kmac/data/kmac.hjson)
- [hw/ip/kmac/doc/interfaces.md](hw/ip/kmac/doc/interfaces.md)
- [hw/ip/kmac/doc/kmac-data-path.svg](hw/ip/kmac/doc/kmac-data-path.svg)
- [hw/ip/kmac/doc/programmers_guide.md](hw/ip/kmac/doc/programmers_guide.md)
- [hw/ip/kmac/doc/registers.md](hw/ip/kmac/doc/registers.md)
- [hw/ip/kmac/doc/theory_of_operation.md](hw/ip/kmac/doc/theory_of_operation.md)
- [hw/ip/kmac/dv/cov/kmac_cov_bind.sv](hw/ip/kmac/dv/cov/kmac_cov_bind.sv)
- [hw/ip/kmac/dv/env/kmac_env_pkg.sv](hw/ip/kmac/dv/env/kmac_env_pkg.sv)
- [hw/ip/kmac/pre_dv/kmac_reduced_tb/rtl/kmac_reduced_tb.sv](hw/ip/kmac/pre_dv/kmac_reduced_tb/rtl/kmac_reduced_tb.sv)
- [hw/ip/kmac/rtl/keccak_round.sv](hw/ip/kmac/rtl/keccak_round.sv)
- [hw/ip/kmac/rtl/kmac.sv](hw/ip/kmac/rtl/kmac.sv)
- [hw/ip/kmac/rtl/kmac_app.sv](hw/ip/kmac/rtl/kmac_app.sv)
- [hw/ip/kmac/rtl/kmac_core.sv](hw/ip/kmac/rtl/kmac_core.sv)
- [hw/ip/kmac/rtl/kmac_entropy.sv](hw/ip/kmac/rtl/kmac_entropy.sv)
- [hw/ip/kmac/rtl/kmac_errchk.sv](hw/ip/kmac/rtl/kmac_errchk.sv)
- [hw/ip/kmac/rtl/kmac_msgfifo.sv](hw/ip/kmac/rtl/kmac_msgfifo.sv)
- [hw/ip/kmac/rtl/kmac_pkg.sv](hw/ip/kmac/rtl/kmac_pkg.sv)
- [hw/ip/kmac/rtl/kmac_reduced.sv](hw/ip/kmac/rtl/kmac_reduced.sv)
- [hw/ip/kmac/rtl/kmac_reg_pkg.sv](hw/ip/kmac/rtl/kmac_reg_pkg.sv)
- [hw/ip/kmac/rtl/kmac_reg_top.sv](hw/ip/kmac/rtl/kmac_reg_top.sv)
- [hw/ip/kmac/rtl/sha3.sv](hw/ip/kmac/rtl/sha3.sv)
- [hw/ip/kmac/rtl/sha3_pkg.sv](hw/ip/kmac/rtl/sha3_pkg.sv)
- [hw/ip/prim/pre_dv/prim_trivium/rtl/prim_trivium_tb.sv](hw/ip/prim/pre_dv/prim_trivium/rtl/prim_trivium_tb.sv)
- [hw/ip/prim/rtl/prim_trivium.sv](hw/ip/prim/rtl/prim_trivium.sv)
- [hw/ip/spi_device/dv/tb/tb.sv](hw/ip/spi_device/dv/tb/tb.sv)
- [hw/ip/spi_host/README.md](hw/ip/spi_host/README.md)
- [hw/ip/spi_host/data/spi_host.hjson](hw/ip/spi_host/data/spi_host.hjson)
- [hw/ip/spi_host/data/spi_host_testplan.hjson](hw/ip/spi_host/data/spi_host_testplan.hjson)
- [hw/ip/spi_host/doc/checklist.md](hw/ip/spi_host/doc/checklist.md)
- [hw/ip/spi_host/doc/programmers_guide.md](hw/ip/spi_host/doc/programmers_guide.md)
- [hw/ip/spi_host/doc/registers.md](hw/ip/spi_host/doc/registers.md)
- [hw/ip/spi_host/doc/theory_of_operation.md](hw/ip/spi_host/doc/theory_of_operation.md)
- [hw/ip/spi_host/dv/README.md](hw/ip/spi_host/dv/README.md)
- [hw/ip/spi_host/dv/env/seq_lib/spi_host_base_vseq.sv](hw/ip/spi_host/dv/env/seq_lib/spi_host_base_vseq.sv)
- [hw/ip/spi_host/dv/env/seq_lib/spi_host_error_cmd_vseq.sv](hw/ip/spi_host/dv/env/seq_lib/spi_host_error_cmd_vseq.sv)
- [hw/ip/spi_host/dv/env/seq_lib/spi_host_event_vseq.sv](hw/ip/spi_host/dv/env/seq_lib/spi_host_event_vseq.sv)
- [hw/ip/spi_host/dv/env/seq_lib/spi_host_passthrough_mode_vseq.sv](hw/ip/spi_host/dv/env/seq_lib/spi_host_passthrough_mode_vseq.sv)
- [hw/ip/spi_host/dv/env/seq_lib/spi_host_spien_vseq.sv](hw/ip/spi_host/dv/env/seq_lib/spi_host_spien_vseq.sv)
- [hw/ip/spi_host/dv/env/seq_lib/spi_host_status_stall_vseq.sv](hw/ip/spi_host/dv/env/seq_lib/spi_host_status_stall_vseq.sv)
- [hw/ip/spi_host/dv/env/seq_lib/spi_host_sw_reset_vseq.sv](hw/ip/spi_host/dv/env/seq_lib/spi_host_sw_reset_vseq.sv)
- [hw/ip/spi_host/dv/env/seq_lib/spi_host_tx_rx_vseq.sv](hw/ip/spi_host/dv/env/seq_lib/spi_host_tx_rx_vseq.sv)
- [hw/ip/spi_host/dv/env/seq_lib/spi_host_upper_range_clkdiv_vseq.sv](hw/ip/spi_host/dv/env/seq_lib/spi_host_upper_range_clkdiv_vseq.sv)
- [hw/ip/spi_host/dv/env/seq_lib/spi_host_vseq_list.sv](hw/ip/spi_host/dv/env/seq_lib/spi_host_vseq_list.sv)
- [hw/ip/spi_host/dv/env/spi_host_env.core](hw/ip/spi_host/dv/env/spi_host_env.core)
- [hw/ip/spi_host/dv/env/spi_host_env_cfg_pkg.core](hw/ip/spi_host/dv/env/spi_host_env_cfg_pkg.core)
- [hw/ip/spi_host/dv/env/spi_host_env_cfg_pkg.sv](hw/ip/spi_host/dv/env/spi_host_env_cfg_pkg.sv)
- [hw/ip/spi_host/dv/env/spi_host_env_pkg.sv](hw/ip/spi_host/dv/env/spi_host_env_pkg.sv)
- [hw/ip/spi_host/dv/env/spi_host_scoreboard.sv](hw/ip/spi_host/dv/env/spi_host_scoreboard.sv)
- [hw/ip/spi_host/dv/env/spi_host_seq_cfg.sv](hw/ip/spi_host/dv/env/spi_host_seq_cfg.sv)
- [hw/ip/spi_host/dv/env/spi_transaction_item.sv](hw/ip/spi_host/dv/env/spi_transaction_item.sv)
- [hw/ip/spi_host/dv/spi_host_fsm_if.sv](hw/ip/spi_host/dv/spi_host_fsm_if.sv)
- [hw/ip/spi_host/dv/spi_host_sim.core](hw/ip/spi_host/dv/spi_host_sim.core)
- [hw/ip/spi_host/dv/spi_host_sim_cfg.hjson](hw/ip/spi_host/dv/spi_host_sim_cfg.hjson)
- [hw/ip/spi_host/dv/sva/spi_host_bind.sv](hw/ip/spi_host/dv/sva/spi_host_bind.sv)
- [hw/ip/spi_host/dv/sva/spi_host_data_stable_sva.sv](hw/ip/spi_host/dv/sva/spi_host_data_stable_sva.sv)
- [hw/ip/spi_host/dv/sva/spi_host_sva.core](hw/ip/spi_host/dv/sva/spi_host_sva.core)
- [hw/ip/spi_host/dv/tb.sv](hw/ip/spi_host/dv/tb.sv)
- [hw/ip/spi_host/rtl/spi_host.sv](hw/ip/spi_host/rtl/spi_host.sv)
- [hw/ip/spi_host/rtl/spi_host_cmd_pkg.sv](hw/ip/spi_host/rtl/spi_host_cmd_pkg.sv)
- [hw/ip/spi_host/rtl/spi_host_command_queue.sv](hw/ip/spi_host/rtl/spi_host_command_queue.sv)
- [hw/ip/spi_host/rtl/spi_host_core.sv](hw/ip/spi_host/rtl/spi_host_core.sv)
- [hw/ip/spi_host/rtl/spi_host_fsm.sv](hw/ip/spi_host/rtl/spi_host_fsm.sv)
- [hw/ip/spi_host/rtl/spi_host_reg_pkg.sv](hw/ip/spi_host/rtl/spi_host_reg_pkg.sv)
- [sw/device/lib/dif/dif_spi_host.c](sw/device/lib/dif/dif_spi_host.c)
- [sw/device/lib/dif/dif_spi_host.h](sw/device/lib/dif/dif_spi_host.h)
- [sw/device/lib/dif/dif_spi_host_unittest.cc](sw/device/lib/dif/dif_spi_host_unittest.cc)

</details>



This page provides an overview of the hardware Intellectual Property (IP) blocks within the OpenTitan system. IP blocks are reusable, self-contained hardware components that implement specific functions such as data movement, peripheral communication, or cryptographic operations. 

For details on how these IP blocks are generated and integrated into the top-level design, see [Top-Level Generation with topgen.py](#3.1). For verification methodologies applied to IP blocks, see [IP Templates, RACL and SoC Integration](#3.3).

## IP Block System Architecture

IP blocks in OpenTitan are instantiated within the chip's top-level hierarchy and connect to various bus fabrics and interfaces. The hardware generation system creates integration logic, crossbars, and register interfaces that allow these blocks to communicate with the CPU, other peripherals, and external interfaces.

### IP Block Integration Structure

```mermaid
graph TB
    subgraph "Top-Level Integration (topgen.py)"
        TOPGEN["topgen.py"]
        HJSON["IP HJSON Definitions"]
        REGGEN["reggen<br/>(Register Generation)"]
    end
    
    subgraph "IP Block Structure"
        IP_RTL["IP RTL Module<br/>(e.g., dma.sv, usbdev.sv)"]
        IP_REG["Register Interface<br/>(e.g., dma_reg_top.sv)"]
        IP_PKG["IP Package<br/>(e.g., dma_pkg.sv)"]
    end
    
    subgraph "Bus Fabric"
        TL_DEVICE["TL-UL Device Port<br/>(Register Access)"]
        TL_HOST["TL-UL Host Port<br/>(Memory/Peripheral Access)"]
        XBAR["Crossbar"]
    end
    
    subgraph "Peripheral Interfaces"
        LSIO["LSIO Triggers<br/>(Handshake Signals)"]
        USB_PHY["USB PHY Interface"]
        ALERTS["Alert Signals"]
        INTRS["Interrupt Signals"]
    end
    
    HJSON -->|"Generate"| REGGEN
    REGGEN -->|"Creates"| IP_REG
    TOPGEN -->|"Instantiates"| IP_RTL
    
    IP_RTL --> IP_REG
    IP_RTL --> IP_PKG
    
    IP_REG --> TL_DEVICE
    IP_RTL --> TL_HOST
    
    TL_DEVICE --> XBAR
    TL_HOST --> XBAR
    
    IP_RTL --> LSIO
    IP_RTL --> USB_PHY
    IP_RTL --> ALERTS
    IP_RTL --> INTRS
```

**Sources:** [hw/ip/dma/rtl/dma.sv:7-50](), [hw/ip/dma/data/dma.hjson:1-25](), [hw/ip/dma/rtl/dma_reg_top.sv:1-30]()

The IP blocks follow a consistent structure:
- **RTL Module**: Core functional logic (e.g., `dma` module in [hw/ip/dma/rtl/dma.sv:7-50]())
- **Register Interface**: Auto-generated from HJSON specs (e.g., `dma_reg_top` in [hw/ip/dma/rtl/dma_reg_top.sv:164-178]())
- **Package**: Type definitions and parameters (e.g., `dma_pkg` in [hw/ip/dma/rtl/dma_pkg.sv:1-40]())

---

## Overview of Hardware IP Blocks

The OpenTitan architecture comprises a diverse set of security-critical accelerators, cryptographic engines, system controllers, and communication peripherals. Below is a summary of the individual hardware IP blocks, categorized by their subsystem roles. For detailed descriptions, RTL structures, register maps, and verification environments, refer to the respective child pages.

### 1. DMA Controller
The secure DMA controller offloads the Ibex core by moving data blobs securely between OpenTitan memory and SoC memory map [hw/ip/dma/data/dma.hjson:10-15](). It supports memory-to-memory transfers and hardware handshake modes with inline SHA2 hashing [hw/ip/dma/rtl/dma.sv:52-60](). For details, see [DMA Controller](#3.2.1).

### 2. USBDEV Controller
The USBDEV IP implements a USB 2.0 Full-Speed device controller, managing endpoints, packet buffering, and Always-On (AON) wake capabilities. For details, see [USBDEV Controller](#3.2.2).

### 3. Entropy Source
The Entropy Source IP collects physical entropy from an analog noise source, executes NIST SP 800-90B health tests (such as repetition count and adaptive proportion tests), and conditions the entropy stream. For details, see [Entropy Source](#3.2.3).

### 4. CSRNG
The Cryptographically Secure Random Number Generator (CSRNG) implements the CTR_DRBG construction to supply cryptographically secure pseudorandom bits to hardware and software consumers. For details, see [CSRNG](#3.2.4).

### 5. HMAC and SHA-2 Accelerator
This accelerator provides dedicated hardware support for SHA-256, SHA-384, SHA-512, and HMAC message authentication codes, featuring secure message FIFOs and context switching. For details, see [HMAC and SHA-2 Accelerator](#3.2.5).

### 6. Key Manager DPE
The Key Manager DPE implements the DICE Protection Environment (DPE) specification, managing hierarchical key derivation, working state machines, and sideloading keys to AES, KMAC, and OTBN. For details, see [Key Manager DPE](#3.2.6).

### 7. DOE Mailbox
The DOE Mailbox establishes a secure request/response channel between an external host SoC and the OpenTitan Root of Trust, enforcing access control policies via RACL. For details, see [DOE Mailbox](#3.2.7).

### 8. I2C and I3C Controllers
These communication blocks provide robust multi-mode I2C and newer I3C peripheral and controller interfaces, supporting clock stretching, arbitration, and Command Code Class (CCC) handling. For details, see [I2C and I3C Controllers](#3.2.8).

### 9. RISC-V Debug Module (RV_DM)
The RV_DM IP provides JTAG and DMI access compliant with the RISC-V Debug Specification, integrating lifecycle gating and System Bus Access (SBA) over TL-UL. For details, see [RISC-V Debug Module (RV_DM)](#3.2.9).

### 10. AES Accelerator
The AES engine implements symmetric encryption and decryption supporting various modes of operation (such as GCM with GHASH), hardware masking, and secure state reseeding. For details, see [AES Accelerator](#3.2.10).

### 11. KMAC and SHA-3
The KMAC IP incorporates the Keccak cryptographic core to provide SHA-3 hashing, SHAKE extendable-output functions, and KMAC message authentication with sideload capabilities. For details, see [KMAC and SHA-3](#3.2.11).

### 12. OTBN Big Number Accelerator
The OpenTitan Big Number Accelerator (OTBN) is a co-processor tailored for asymmetric cryptography (RSA, ECC), featuring a custom instruction set, hardware masking, and simulation support. For details, see [OTBN Big Number Accelerator](#3.2.12).

### 13. ROM Controller and Memory Controllers
These components manage immutable boot ROM execution with scrambled data paths and integrity checks, alongside SRAM and RRAM memory controllers. For details, see [ROM Controller and Memory Controllers](#3.2.13).

### 14. Lifecycle Controller and OTP
The Lifecycle Controller and One-Time Programmable (OTP) memory controller manage chip states (TEST, DEV, PROD, RMA), secure token authentication, and device personalization. For details, see [Lifecycle Controller and OTP](#3.2.14).

---

## Register Interface Architecture

All IP blocks use a consistent register interface pattern generated by `reggen` from HJSON specifications.

### Register Interface Components

```mermaid
graph TB
    subgraph "Software Access"
        TL_REQ["TL-UL Request<br/>(tl_i)"]
        TL_RSP["TL-UL Response<br/>(tl_o)"]
    end
    
    subgraph "Register Top Module (e.g., dma_reg_top)"
        ADAPTER["tlul_adapter_reg"]
        INTG_CHK["tlul_cmd_intg_chk<br/>(Integrity Check)"]
        WE_CHK["prim_reg_we_check<br/>(Write Enable Check)"]
    end
    
    subgraph "Register Interfaces"
        REG2HW["reg2hw_t<br/>(SW to HW)"]
        HW2REG["hw2reg_t<br/>(HW to SW)"]
    end
    
    subgraph "IP Core Logic"
        CORE["IP Core<br/>(e.g., dma module)"]
        FSM["Control FSM"]
    end
    
    TL_REQ --> INTG_CHK
    INTG_CHK --> ADAPTER
    ADAPTER --> WE_CHK
    
    ADAPTER --> REG2HW
    HW2REG --> ADAPTER
    ADAPTER --> TL_RSP
    
    REG2HW --> CORE
    CORE --> HW2REG
```

**Sources:** [hw/ip/dma/rtl/dma_reg_top.sv:1-131](), [hw/ip/dma/rtl/dma.sv:164-178]()

## Interrupt and Alert System

IP blocks generate interrupts and alerts through a standardized interface.

### DMA Interrupts
| Interrupt | Type | Purpose |
|-----------|------|---------|
| `dma_done` | Status | DMA operation completed [hw/ip/dma/data/dma.hjson:122-125]() |
| `dma_chunk_done` | Status | Single chunk transfer completed [hw/ip/dma/data/dma.hjson:126-129]() |
| `dma_error` | Status | Error occurred [hw/ip/dma/data/dma.hjson:130-133]() |

### DMA Alerts
| Alert | Purpose |
|-------|---------|
| `fatal_fault` | Triggered on fatal TL-UL bus integrity fault [hw/ip/dma/data/dma.hjson:136-138]() |

**Sources:** [hw/ip/dma/data/dma.hjson:121-138](), [hw/ip/dma/rtl/dma.sv:28-30]()

## State Machine Architecture

IP blocks use sparse FSM encoding for security and fault detection. For example, the DMA controller uses `dma_ctrl_state_e` defined in the package.

**Example from DMA Package** [hw/ip/dma/rtl/dma_pkg.sv:67-85]():
```systemverilog
typedef enum logic [7:0] {
  DmaIdle                = 8'b11110111,
  DmaClearIntrSrc        = 8'b10101100,
  DmaWaitIntrSrcResponse = 8'b00101011,
  DmaAddrSetup           = 8'b11110000,
  DmaSendRead            = 8'b01000011,
  DmaWaitReadResponse    = 8'b00011111,
  DmaSendWrite           = 8'b10010100,
  DmaWaitWriteResponse   = 8'b11011001,
  DmaError               = 8'b01010110
} dma_ctrl_state_e;
```

**Sources:** [hw/ip/dma/rtl/dma_pkg.sv:67-100](), [hw/ip/dma/rtl/dma.sv:87-88]()

---

# Page: DMA Controller

# DMA Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/dma/data/dma.hjson](hw/ip/dma/data/dma.hjson)
- [hw/ip/dma/data/dma_sec_cm_testplan.hjson](hw/ip/dma/data/dma_sec_cm_testplan.hjson)
- [hw/ip/dma/data/dma_testplan.hjson](hw/ip/dma/data/dma_testplan.hjson)
- [hw/ip/dma/doc/interfaces.md](hw/ip/dma/doc/interfaces.md)
- [hw/ip/dma/doc/registers.md](hw/ip/dma/doc/registers.md)
- [hw/ip/dma/doc/sub_words.svg](hw/ip/dma/doc/sub_words.svg)
- [hw/ip/dma/dv/cov/dma_cov.core](hw/ip/dma/dv/cov/dma_cov.core)
- [hw/ip/dma/dv/cov/dma_cov_bind.sv](hw/ip/dma/dv/cov/dma_cov_bind.sv)
- [hw/ip/dma/dv/cov/dma_cov_if.sv](hw/ip/dma/dv/cov/dma_cov_if.sv)
- [hw/ip/dma/dv/dma_sim.core](hw/ip/dma/dv/dma_sim.core)
- [hw/ip/dma/dv/dma_sim_cfg.hjson](hw/ip/dma/dv/dma_sim_cfg.hjson)
- [hw/ip/dma/dv/env/dma_env.core](hw/ip/dma/dv/env/dma_env.core)
- [hw/ip/dma/dv/env/dma_env.sv](hw/ip/dma/dv/env/dma_env.sv)
- [hw/ip/dma/dv/env/dma_env_cfg.sv](hw/ip/dma/dv/env/dma_env_cfg.sv)
- [hw/ip/dma/dv/env/dma_env_cov.sv](hw/ip/dma/dv/env/dma_env_cov.sv)
- [hw/ip/dma/dv/env/dma_env_pkg.sv](hw/ip/dma/dv/env/dma_env_pkg.sv)
- [hw/ip/dma/dv/env/dma_if.sv](hw/ip/dma/dv/env/dma_if.sv)
- [hw/ip/dma/dv/env/dma_pull_seq.sv](hw/ip/dma/dv/env/dma_pull_seq.sv)
- [hw/ip/dma/dv/env/dma_scoreboard.sv](hw/ip/dma/dv/env/dma_scoreboard.sv)
- [hw/ip/dma/dv/env/dma_seq_item.sv](hw/ip/dma/dv/env/dma_seq_item.sv)
- [hw/ip/dma/dv/env/dma_virtual_sequencer.sv](hw/ip/dma/dv/env/dma_virtual_sequencer.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_base_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_base_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_generic_smoke_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_generic_smoke_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_generic_stress_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_generic_stress_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_generic_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_generic_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_handshake_smoke_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_handshake_smoke_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_handshake_vseq.sv](hw/ip/dma/dv/env/seq_lib/dma_handshake_vseq.sv)
- [hw/ip/dma/dv/env/seq_lib/dma_vseq_list.sv](hw/ip/dma/dv/env/seq_lib/dma_vseq_list.sv)
- [hw/ip/dma/dv/sva/dma_bind.sv](hw/ip/dma/dv/sva/dma_bind.sv)
- [hw/ip/dma/dv/sva/dma_sva.core](hw/ip/dma/dv/sva/dma_sva.core)
- [hw/ip/dma/dv/tb/tb.sv](hw/ip/dma/dv/tb/tb.sv)
- [hw/ip/dma/lint/dma.waiver](hw/ip/dma/lint/dma.waiver)
- [hw/ip/dma/rtl/dma.sv](hw/ip/dma/rtl/dma.sv)
- [hw/ip/dma/rtl/dma_pkg.sv](hw/ip/dma/rtl/dma_pkg.sv)
- [hw/ip/dma/rtl/dma_reg_pkg.sv](hw/ip/dma/rtl/dma_reg_pkg.sv)
- [hw/ip/dma/rtl/dma_reg_top.sv](hw/ip/dma/rtl/dma_reg_top.sv)
- [sw/device/lib/dif/dif_dma.c](sw/device/lib/dif/dif_dma.c)
- [sw/device/lib/dif/dif_dma.h](sw/device/lib/dif/dif_dma.h)
- [sw/device/lib/dif/dif_dma_unittest.cc](sw/device/lib/dif/dif_dma_unittest.cc)

</details>



This document describes the OpenTitan DMA Controller IP block, covering its hardware architecture, register interface, operating modes, security features, and verification approach. The DMA Controller provides secure data movement capabilities within OpenTitan, offloading data transfer operations from the Ibex core.

For information about software-level device testing that may utilize the DMA, see [Device Libraries and Testing Framework](#4.4). For details on the overall hardware architecture, see [Hardware IP Blocks](#3.2).

Sources: [hw/ip/dma/data/dma.hjson:1-30]()

## Overview and Purpose

The DMA Controller enables secure data movement between different address spaces in the OpenTitan system:
- OpenTitan internal 32-bit bus
- SoC Control register bus (32-bit)
- SoC System address bus (64-bit)

The controller supports two primary operating modes: memory-to-memory transfers and hardware handshake mode for FIFO draining from low-speed IO peripherals. Additionally, it can perform inline SHA256/384/512 hashing during data transfers.

Sources: [hw/ip/dma/data/dma.hjson:10-15](), [hw/ip/dma/rtl/dma.sv:1-50]()

## Hardware Architecture

### Top-Level Block Structure

```mermaid
graph TB
    subgraph "DMA Controller (dma.sv)"
        REG["dma_reg_top<br/>Register Interface"]
        CTRL["Control FSM<br/>ctrl_state_q"]
        SHA["prim_sha2_32<br/>SHA Engine"]
        CLK_GATE["prim_clock_gating<br/>Dynamic Clock Gating"]
    end
    
    subgraph "TL-UL Interfaces"
        TL_DEV["tl_d_i/tl_d_o<br/>Device Port<br/>(Configuration)"]
        TL_HOST["host_tl_h_i/host_tl_h_o<br/>Host Port<br/>(OT Internal)"]
        TL_CTN["ctn_tl_h2d_o/ctn_tl_d2h_i<br/>CTN Port<br/>(SoC Control)"]
    end
    
    subgraph "System Interface"
        SYS["sys_i/sys_o<br/>SoC System Bus<br/>(64-bit)"]
    end
    
    subgraph "Control Signals"
        LSIO["lsio_trigger_i<br/>Hardware Handshake<br/>(11 signals)"]
        INTR["Interrupts<br/>dma_done<br/>dma_chunk_done<br/>dma_error"]
        ALERT["alert_tx_o<br/>fatal_fault"]
    end
    
    TL_DEV --> REG
    REG --> CTRL
    CTRL --> SHA
    CTRL --> TL_HOST
    CTRL --> TL_CTN
    CTRL --> SYS
    LSIO --> CTRL
    CTRL --> INTR
    CTRL --> ALERT
    CLK_GATE -.->|"Gates Clock"| CTRL
```

Sources: [hw/ip/dma/rtl/dma.sv:23-50](), [hw/ip/dma/data/dma.hjson:21-26]()

### Address Space Identifiers (ASIDs)

The DMA controller uses 4-bit fault-injected encoded ASIDs to identify address spaces:

| ASID Name | Encoding | Description | Address Width |
|-----------|----------|-------------|---------------|
| `OtInternalAddr` | `4'h7` | OpenTitan internal bus | 32-bit |
| `SocControlAddr` | `4'ha` | SoC control register bus | 32-bit |
| `SocSystemAddr` | `4'h9` | SoC system address bus | 64-bit |

Each transfer specifies both source and destination ASIDs via the `ADDR_SPACE_ID` register. The controller validates these values and routes requests to the appropriate interface.

Sources: [hw/ip/dma/rtl/dma_pkg.sv:30-37](), [hw/ip/dma/data/dma.hjson:238-283]()

### TL-UL Host Adapters

```mermaid
graph LR
    CTRL["DMA Control FSM"]
    
    subgraph "Host Adapter (tlul_adapter_host)"
        HOST_ADAPT["u_dma_host_tlul_host<br/>MAX_REQS=1"]
    end
    
    subgraph "CTN Adapter (tlul_adapter_host)"
        CTN_ADAPT["u_dma_ctn_tlul_host<br/>MAX_REQS=1"]
    end
    
    CTRL -->|"req_i<br/>addr_i<br/>we_i<br/>wdata_i"| HOST_ADAPT
    CTRL -->|"req_i<br/>addr_i<br/>we_i<br/>wdata_i"| CTN_ADAPT
    
    HOST_ADAPT -->|"host_tl_h_o"| OT_BUS["OT Internal Bus"]
    CTN_ADAPT -->|"ctn_tl_h2d_o"| CTN_BUS["SoC Control Bus"]
    
    OT_BUS -->|"host_tl_h_i"| HOST_ADAPT
    CTN_BUS -->|"ctn_tl_d2h_i"| CTN_ADAPT
    
    HOST_ADAPT -->|"valid_o<br/>rdata_o<br/>err_o"| CTRL
    CTN_ADAPT -->|"valid_o<br/>rdata_o<br/>err_o"| CTRL
```

The DMA controller instantiates two `tlul_adapter_host` modules to convert internal control signals to TL-UL bus transactions. Both adapters are configured with `MAX_REQS=1`, meaning only one outstanding request is permitted at a time.

Sources: [hw/ip/dma/rtl/dma.sv:206-257]()

## Control State Machine

### FSM States and Encoding

The DMA controller implements a sparse-encoded finite state machine for security:

```mermaid
stateDiagram-v2
    [*] --> DmaIdle
    
    DmaIdle --> DmaClearIntrSrc: Handshake Mode<br/>& clear_intr_src set
    DmaIdle --> DmaAddrSetup: Go bit set
    
    DmaClearIntrSrc --> DmaWaitIntrSrcResponse: Write issued
    DmaClearIntrSrc --> DmaAddrSetup: No clear needed
    
    DmaWaitIntrSrcResponse --> DmaClearIntrSrc: Next interrupt
    DmaWaitIntrSrcResponse --> DmaAddrSetup: All cleared
    DmaWaitIntrSrcResponse --> DmaError: Bus error
    
    DmaAddrSetup --> DmaError: Invalid config
    DmaAddrSetup --> DmaSendRead: Config valid
    
    DmaSendRead --> DmaWaitReadResponse: Read issued
    
    DmaWaitReadResponse --> DmaSendWrite: Read complete
    DmaWaitReadResponse --> DmaError: Bus error
    
    DmaSendWrite --> DmaWaitWriteResponse: Write issued
    
    DmaWaitWriteResponse --> DmaIdle: Transfer complete<br/>(mem-to-mem)
    DmaWaitWriteResponse --> DmaAddrSetup: Next transaction
    DmaWaitWriteResponse --> DmaShaFinalize: Hashing complete
    DmaWaitWriteResponse --> DmaError: Bus error
    
    DmaShaFinalize --> DmaShaWait: SHA processing
    
    DmaShaWait --> DmaIdle: Digest ready
    
    DmaError --> DmaIdle: Abort/Clear
    
    DmaIdle --> [*]
```

The FSM uses sparse encoding with minimum Hamming distance of 3 for fault detection. The encoding is defined in `dma_ctrl_state_e`:

| State | Encoding | Description |
|-------|----------|-------------|
| `DmaIdle` | `8'b11110111` | Waiting for GO bit |
| `DmaClearIntrSrc` | `8'b10101100` | Clearing interrupt sources |
| `DmaWaitIntrSrcResponse` | `8'b00101011` | Waiting for clear response |
| `DmaAddrSetup` | `8'b11110000` | Validating configuration |
| `DmaSendRead` | `8'b01000011` | Issuing read request |
| `DmaWaitReadResponse` | `8'b00011111` | Waiting for read data |
| `DmaSendWrite` | `8'b10010100` | Issuing write request |
| `DmaWaitWriteResponse` | `8'b11011001` | Waiting for write response |
| `DmaError` | `8'b01010110` | Error condition |
| `DmaShaFinalize` | `8'b00110001` | Finalizing SHA digest |
| `DmaShaWait` | `8'b01111010` | Waiting for SHA completion |

Sources: [hw/ip/dma/rtl/dma_pkg.sv:67-100](), [hw/ip/dma/rtl/dma.sv:86-88](), [hw/ip/dma/rtl/dma.sv:586-936]()

### Configuration Capture

During operation, configuration registers are locked via the `CFG_REGWEN` register. To handle registers that cannot use REGWEN (like `CONTROL`), the controller captures configuration at the start of an operation into `control_state_t`:

```mermaid
graph TB
    REG_IF["Register Interface<br/>reg2hw"]
    
    subgraph "Configuration Capture"
        CONTROL_D["control_d<br/>(Mux from registers)"]
        CONTROL_Q["control_q<br/>(Captured state)"]
    end
    
    FSM["Control FSM<br/>ctrl_state_q"]
    
    REG_IF -->|"control.opcode.q<br/>control.hardware_handshake_enable.q<br/>range_valid.q<br/>enabled_memory_range_*"| CONTROL_D
    
    CONTROL_D -->|"capture_state=1"| CONTROL_Q
    
    CONTROL_Q -->|"Used throughout<br/>operation"| FSM
```

The `control_state_t` structure contains:
- `opcode`: Operation type (Copy, SHA256/384/512)
- `cfg_handshake_en`: Hardware handshake enable
- `cfg_digest_swap`: Byte swap for digest output
- `range_valid`: Memory range validation enable
- `enabled_memory_range_base/limit`: DMA-enabled memory bounds

Sources: [hw/ip/dma/rtl/dma_pkg.sv:54-64](), [hw/ip/dma/rtl/dma.sv:269-296]()

## Register Interface

### Key Configuration Registers

| Register | Offset | Description |
|----------|--------|-------------|
| `SRC_ADDR_LO/HI` | 0x10, 0x14 | 64-bit source address |
| `DST_ADDR_LO/HI` | 0x18, 0x1C | 64-bit destination address |
| `ADDR_SPACE_ID` | 0x20 | Source and destination ASIDs |
| `TOTAL_DATA_SIZE` | 0x2C | Total bytes to transfer |
| `CHUNK_DATA_SIZE` | 0x30 | Bytes per chunk (for handshake mode) |
| `TRANSFER_WIDTH` | 0x34 | Transaction width (1/2/4 bytes) |
| `CONTROL` | 0x38 | Opcode, handshake enable, GO bit |
| `SRC_CONFIG` | 0x3C | Address increment/wrap control |
| `DST_CONFIG` | 0x40 | Address increment/wrap control |
| `STATUS` | 0x44 | Busy, done, error, digest valid flags |

The register interface is auto-generated from the HJSON specification via `reggen` and implements bus integrity checking.

Sources: [hw/ip/dma/data/dma.hjson:156-662](), [hw/ip/dma/rtl/dma_reg_top.sv:1-10]()

### Memory Range Protection

```mermaid
graph TB
    subgraph "Range Configuration Registers"
        BASE["ENABLED_MEMORY_RANGE_BASE<br/>(32-bit base address)"]
        LIMIT["ENABLED_MEMORY_RANGE_LIMIT<br/>(32-bit inclusive limit)"]
        VALID["RANGE_VALID<br/>(1-bit enable)"]
        REGWEN["RANGE_REGWEN<br/>(MuBi4 lock)"]
    end
    
    subgraph "Validation Logic"
        CHECK["Range Checking<br/>(lines 842-905)"]
    end
    
    BASE --> CHECK
    LIMIT --> CHECK
    VALID --> CHECK
    
    CHECK -->|"Valid range"| ALLOW["Transfer proceeds"]
    CHECK -->|"Invalid range"| ERROR["DmaRangeValidErr<br/>DmaBaseLimitErr<br/>DmaSrcAddrErr<br/>DmaDstAddrErr"]
    
    REGWEN -.->|"Locks when<br/>!= MuBi4True"| BASE
    REGWEN -.->|"Locks when<br/>!= MuBi4True"| LIMIT
    REGWEN -.->|"Locks when<br/>!= MuBi4True"| VALID
```

The DMA-enabled memory range restricts which addresses the DMA controller can access when transferring data between OT internal memory and external address spaces. The range is enforced when:
- Source ASID is `OtInternalAddr` and destination ASID is external (`SocControlAddr` or `SocSystemAddr`)
- Destination ASID is `OtInternalAddr` and source ASID is external

Sources: [hw/ip/dma/data/dma.hjson:284-348](), [hw/ip/dma/rtl/dma.sv:840-905]()

## Operating Modes

### Memory-to-Memory Mode

In memory-to-memory mode, the DMA controller performs a single transfer of the configured size:

1. Software configures source/destination addresses and ASIDs
2. Software sets `TOTAL_DATA_SIZE` and `CHUNK_DATA_SIZE` (both equal for single transfer)
3. Software sets `CONTROL.go` bit
4. Hardware performs read-then-write transactions until complete
5. Hardware sets `STATUS.done` and raises `intr_dma_done`

For multi-chunk transfers, `CHUNK_DATA_SIZE` < `TOTAL_DATA_SIZE`, and `intr_dma_chunk_done` is raised after each chunk.

Sources: [hw/ip/dma/data/dma_testplan.hjson:14-40](), [hw/ip/dma/rtl/dma.sv:647-684]()

### Hardware Handshake Mode

```mermaid
sequenceDiagram
    participant SW as Software
    participant DMA as DMA Controller
    participant LSIO as LSIO Peripheral
    participant MEM as Memory
    
    SW->>DMA: Configure src/dst/size
    SW->>DMA: Set CONTROL.hardware_handshake_enable
    SW->>DMA: Set handshake_intr_enable
    SW->>DMA: Configure clear_intr_src registers
    SW->>DMA: Set CONTROL.go
    
    loop Until SW clears GO
        LSIO->>DMA: Assert lsio_trigger_i[n]
        
        alt clear_intr_src enabled
            DMA->>MEM: Write to interrupt clear address
            Note over DMA: DmaClearIntrSrc state
        end
        
        DMA->>MEM: Read chunk_data_size bytes
        Note over DMA: DmaSendRead/WaitReadResponse
        
        DMA->>MEM: Write chunk_data_size bytes
        Note over DMA: DmaSendWrite/WaitWriteResponse
        
        DMA->>SW: Raise intr_dma_chunk_done
        
        LSIO->>DMA: Deassert lsio_trigger_i[n]
    end
    
    SW->>DMA: Clear CONTROL.go
    DMA->>SW: Set STATUS.done
```

Hardware handshake mode enables the DMA to drain FIFOs from low-speed IO peripherals:
- `lsio_trigger_i` is a vector of 11 handshake signals defined in `dma_pkg::lsio_trigger_t` [hw/ip/dma/rtl/dma_pkg.sv:8]()
- `handshake_intr_enable` register masks which triggers are active [hw/ip/dma/rtl/dma_reg_pkg.sv:189]()
- `clear_intr_src` register specifies which interrupt sources to clear before reading [hw/ip/dma/rtl/dma_reg_pkg.sv:193]()
- `intr_src_addr[n]` and `intr_src_wr_val[n]` specify addresses and values for clearing [hw/ip/dma/rtl/dma_reg_pkg.sv:201-205]()
- `clear_intr_bus` selects OT internal or CTN bus for each clear operation [hw/ip/dma/rtl/dma_reg_pkg.sv:197]()
- Controller remains busy until software clears the `CONTROL.go` bit [hw/ip/dma/rtl/dma.sv:647-672]()

Sources: [hw/ip/dma/data/dma.hjson:485-497](), [hw/ip/dma/rtl/dma.sv:259-267](), [hw/ip/dma/rtl/dma.sv:673-721](), [hw/ip/dma/data/dma_testplan.hjson:41-70]()

## Inline Hashing

### SHA-2 Integration

The DMA controller includes a `prim_sha2_32` module for inline SHA256/384/512 computation during data transfers:

```mermaid
graph TB
    subgraph "DMA Data Path"
        READ["Read Data<br/>read_return_data_q"]
        WRITE["Write Data"]
    end
    
    subgraph "SHA Engine (prim_sha2_32)"
        FIFO["FIFO Interface<br/>sha2_valid/sha2_data"]
        CORE["SHA-2 Core<br/>Multimode"]
        DIGEST["Digest Output<br/>sha2_digest[7:0]"]
    end
    
    subgraph "Control"
        FSM["Control FSM"]
        MODE["digest_mode_i<br/>(SHA2_256/384/512)"]
        LEN["message_length_i<br/>(bits)"]
    end
    
    READ -->|"When opcode in<br/>{OpcSha256,OpcSha384,OpcSha512}"| FIFO
    FIFO --> CORE
    CORE --> DIGEST
    
    FSM -->|"sha2_hash_start"| CORE
    FSM -->|"sha2_hash_process"| CORE
    MODE --> CORE
    LEN --> CORE
    
    DIGEST -->|"After DmaShaWait"| SHA_REGS["SHA2_DIGEST_0..15<br/>Registers"]
    
    READ -->|"Always"| WRITE
```

Key characteristics:
- Hashing operates in parallel with data movement [hw/ip/dma/rtl/dma.sv:410-430]()
- Only 4-byte transfer width is supported for hashing operations [hw/ip/dma/dv/env/dma_seq_item.sv:128-132]()
- The SHA engine starts when entering `DmaShaFinalize` state [hw/ip/dma/rtl/dma.sv:623-630]()
- Final digest is written to `SHA2_DIGEST_0` through `SHA2_DIGEST_15` registers [hw/ip/dma/rtl/dma_reg_pkg.sv:312-327]()
- `CONTROL.digest_swap` controls byte ordering in output registers [hw/ip/dma/rtl/dma.sv:442-445]()
- `STATUS.sha2_digest_valid` indicates when digest is ready [hw/ip/dma/rtl/dma_reg_pkg.sv:172-174]()

Sources: [hw/ip/dma/rtl/dma.sv:396-465](), [hw/ip/dma/data/dma.hjson:465-506]()

### SHA Operation Modes

| Opcode | Value | Digest Mode | Output Size |
|--------|-------|-------------|-------------|
| `OpcCopy` | `4'h0` | N/A | N/A |
| `OpcSha256` | `4'h1` | `SHA2_256` | 8 words (256 bits) |
| `OpcSha384` | `4'h2` | `SHA2_384` | 12 words (384 bits) |
| `OpcSha512` | `4'h3` | `SHA2_512` | 16 words (512 bits) |

Sources: [hw/ip/dma/rtl/dma_pkg.sv:40-45](), [hw/ip/dma/rtl/dma.sv:433-440]()

## Security Features

### Countermeasures Summary

| Countermeasure | Type | Implementation |
|----------------|------|----------------|
| `BUS.INTEGRITY` | Integrity | TL-UL end-to-end integrity on all interfaces [hw/ip/dma/rtl/dma_reg_top.sv:58-97]() |
| `ASID.INTERSIG.MUBI` | Encoding | 4-bit FI-protected ASID encoding [hw/ip/dma/rtl/dma_pkg.sv:30-37]() |
| `RANGE.CONFIG.REGWEN_MUBI` | Locking | MuBi4 lock for memory range configuration [hw/ip/dma/data/dma.hjson:147-149]() |
| `FSM.SPARSE` | Encoding | Sparse FSM encoding (Hamming distance ≥ 3) [hw/ip/dma/rtl/dma_pkg.sv:88-100]() |

Sources: [hw/ip/dma/data/dma.hjson:140-153]()

### Configuration Validation

The DMA controller validates all configuration parameters before starting a transfer in the `DmaAddrSetup` state:

```mermaid
graph TB
    START["DmaAddrSetup State"]
    
    START --> CHECK_SIZE{"chunk_data_size > 0<br/>total_data_size > 0"}
    CHECK_SIZE -->|No| ERR_SIZE["DmaSizeErr"]
    
    CHECK_SIZE -->|Yes| CHECK_OPC{"opcode valid"}
    CHECK_OPC -->|No| ERR_OPC["DmaOpcodeErr"]
    
    CHECK_OPC -->|Yes| CHECK_WIDTH{"transfer_width valid<br/>& SHA compat"}
    CHECK_WIDTH -->|No| ERR_SIZE2["DmaSizeErr"]
    
    CHECK_WIDTH -->|Yes| CHECK_ASID{"src_asid valid<br/>dst_asid valid"}
    CHECK_ASID -->|No| ERR_ASID["DmaAsidErr"]
    
    CHECK_ASID -->|Yes| CHECK_RANGE{"range_valid set"}
    CHECK_RANGE -->|No| ERR_RANGE["DmaRangeValidErr"]
    
    CHECK_RANGE -->|Yes| CHECK_BASE{"base <= limit"}
    CHECK_BASE -->|No| ERR_BASE["DmaBaseLimitErr"]
    
    CHECK_BASE -->|Yes| CHECK_ALIGN{"Addresses aligned"}
    CHECK_ALIGN -->|No| ERR_ADDR["DmaSrcAddrErr<br/>DmaDstAddrErr"]
    
    CHECK_ALIGN -->|Yes| CHECK_BOUNDS{"Addresses in range"}
    CHECK_BOUNDS -->|No| ERR_ADDR2["DmaSrcAddrErr<br/>DmaDstAddrErr"]
    
    CHECK_BOUNDS -->|Yes| PROCEED["DmaSendRead"]
    
    ERR_SIZE --> ERROR["DmaError State"]
    ERR_OPC --> ERROR
    ERR_SIZE2 --> ERROR
    ERR_ASID --> ERROR
    ERR_RANGE --> ERROR
    ERR_BASE --> ERROR
    ERR_ADDR --> ERROR
    ERR_ADDR2 --> ERROR
```

All detected errors are recorded in the `ERROR_CODE` register [hw/ip/dma/rtl/dma_reg_pkg.sv:288-309]() with individual error bits defined in `dma_pkg::dma_error_e` [hw/ip/dma/rtl/dma_pkg.sv:11-21]().

Sources: [hw/ip/dma/rtl/dma.sv:813-905](), [hw/ip/dma/data/dma.hjson:663-712]()

### Abort Mechanism

The `CONTROL.abort` bit provides immediate termination:
- Setting `CONTROL.abort` forces FSM to `DmaIdle` regardless of current state [hw/ip/dma/rtl/dma.sv:640-645]()
- OpenTitan-internal transactions are guaranteed to complete
- `STATUS.aborted` bit is set upon completion [hw/ip/dma/rtl/dma_reg_pkg.sv:274-277]()
- Abort has highest priority and overrides all other operations [hw/ip/dma/rtl/dma.sv:587-590]()

Sources: [hw/ip/dma/rtl/dma.sv:639-646](), [hw/ip/dma/data/dma.hjson:517-527]()

## Verification Approach

### DV Environment Architecture

```mermaid
graph TB
    subgraph "UVM Testbench (dma_env)"
        ENV["dma_env"]
        CFG["dma_env_cfg"]
        VSEQ["dma_virtual_sequencer"]
        SB["dma_scoreboard"]
        COV["dma_env_cov"]
    end
    
    subgraph "TL-UL Agents"
        DEV_AGENT["Device Agent<br/>(Configuration)"]
        HOST_AGENT["Host Agent<br/>(OT Internal)"]
        CTN_AGENT["CTN Agent<br/>(SoC Control)"]
        SYS_AGENT["SYS Agent<br/>(SoC System)"]
    end
    
    subgraph "Memory Models"
        HOST_MEM["mem_model<br/>(Host)"]
        CTN_MEM["mem_model<br/>(CTN)"]
        SYS_MEM["mem_model<br/>(SYS)"]
    end
    
    subgraph "FIFO Models"
        HOST_FIFO["dma_handshake_mode_fifo<br/>(Host src/dst)"]
        CTN_FIFO["dma_handshake_mode_fifo<br/>(CTN src/dst)"]
        SYS_FIFO["dma_handshake_mode_fifo<br/>(SYS src/dst)"]
    end
    
    subgraph "Pull Sequences"
        HOST_SEQ["dma_pull_seq<br/>(Host)"]
        CTN_SEQ["dma_pull_seq<br/>(CTN)"]
        SYS_SEQ["dma_pull_seq<br/>(SYS)"]
    end
    
    ENV --> CFG
    ENV --> VSEQ
    ENV --> SB
    ENV --> COV
    
    VSEQ --> DEV_AGENT
    VSEQ --> HOST_SEQ
    VSEQ --> CTN_SEQ
    VSEQ --> SYS_SEQ
    
    HOST_SEQ --> HOST_AGENT
    HOST_SEQ --> HOST_MEM
    HOST_SEQ --> HOST_FIFO
    
    CTN_SEQ --> CTN_AGENT
    CTN_SEQ --> CTN_MEM
    CTN_SEQ --> CTN_FIFO
    
    SYS_SEQ --> SYS_AGENT
    SYS_SEQ --> SYS_MEM
    SYS_SEQ --> SYS_FIFO
    
    HOST_AGENT -->|"A/D Channel"| SB
    CTN_AGENT -->|"A/D Channel"| SB
    SYS_AGENT -->|"A/D Channel"| SB
```

The verification environment uses:
- **`dma_seq_item`**: Randomized DMA configuration parameters [hw/ip/dma/dv/env/dma_seq_item.sv:32]()
- **`dma_pull_seq`**: TL-UL device sequences that respond to DMA requests [hw/ip/dma/dv/env/dma_pull_seq.sv]()
- **`dma_scoreboard`**: Checks data integrity and protocol compliance [hw/ip/dma/dv/env/dma_scoreboard.sv:5]()
- **`mem_model`**: Provides read/write data for memory-to-memory transfers [hw/ip/dma/dv/env/seq_lib/dma_base_vseq.sv:51-56]()
- **`dma_handshake_mode_fifo`**: Models FIFO behavior for handshake mode [hw/ip/dma/dv/env/dma_handshake_mode_fifo.sv]()

Sources: [hw/ip/dma/dv/env/dma_env_pkg.sv:1-75](), [hw/ip/dma/dv/env/dma_env.sv:1-20](), [hw/ip/dma/dv/env/dma_scoreboard.sv:1-110]()

### Test Sequence Hierarchy

```mermaid
graph TB
    BASE["dma_base_vseq<br/>(Common methods)"]
    
    GENERIC["dma_generic_vseq<br/>(Generic transfers)"]
    MEMORY["dma_memory_vseq<br/>(Memory-only constraint)"]
    HANDSHAKE["dma_handshake_vseq<br/>(Handshake-only constraint)"]
    
    GENERIC_SMOKE["dma_generic_smoke_vseq<br/>(8 txns, 1 iter)"]
    MEMORY_SMOKE["dma_memory_smoke_vseq<br/>(8 txns, 1 iter)"]
    HANDSHAKE_SMOKE["dma_handshake_smoke_vseq<br/>(8 txns, 1 iter)"]
    
    STRESS_G["dma_generic_stress_vseq"]
    STRESS_M["dma_memory_stress_vseq"]
    STRESS_H["dma_handshake_stress_vseq"]
    STRESS_ALL["dma_stress_all_vseq"]
    
    SPECIAL["dma_abort_vseq<br/>dma_config_lock_vseq<br/>dma_memory_region_lock_vseq<br/>dma_mem_enabled_vseq<br/>dma_short_transfer_vseq<br/>dma_longer_transfer_vseq"]
    
    BASE --> GENERIC
    GENERIC --> MEMORY
    GENERIC --> HANDSHAKE
    
    GENERIC --> GENERIC_SMOKE
    MEMORY --> MEMORY_SMOKE
    HANDSHAKE --> HANDSHAKE_SMOKE
    
    GENERIC --> STRESS_G
    MEMORY --> STRESS_M
    HANDSHAKE --> STRESS_H
    GENERIC --> STRESS_ALL
    
    BASE --> SPECIAL
```

Sources: [hw/ip/dma/dv/env/seq_lib/dma_vseq_list.sv:1-22](), [hw/ip/dma/dv/dma_sim_cfg.hjson:48-120]()

### Scoreboard Checking

The `dma_scoreboard` performs comprehensive checking:

**Address Channel Checking** (`process_tl_addr_txn`):
- Address alignment (4-byte for all transactions) [hw/ip/dma/dv/env/dma_scoreboard.sv:146]()
- Address range validation against expected ranges [hw/ip/dma/dv/env/dma_scoreboard.sv:135-155]()
- DMA-enabled memory range enforcement [hw/ip/dma/dv/env/dma_scoreboard.sv:144-145]()
- Source/destination ASID matching
- Transaction size and byte enable checking
- Byte-by-byte data comparison for writes

**Data Channel Checking** (`process_tl_data_txn`):
- Matching address and data channel transactions by source ID
- TL-UL error detection and propagation [hw/ip/dma/dv/env/dma_scoreboard.sv:39-40]()
- Completion prediction (chunk done vs. transfer done) [hw/ip/dma/dv/env/dma_scoreboard.sv:29-33]()
- Interrupt prediction based on configuration [hw/ip/dma/dv/env/dma_scoreboard.sv:52-60]()

Sources: [hw/ip/dma/dv/env/dma_scoreboard.sv:5-110](), [hw/ip/dma/dv/env/dma_scoreboard.sv:124-537]()

### Coverage Collection

The `dma_env_cov` class defines functional coverage:

**Configuration Coverage** (`dma_config_cg`):
- Source/destination addresses and alignment [hw/ip/dma/dv/env/dma_env_cov.sv:54-68]()
- ASIDs and their combinations [hw/ip/dma/dv/env/dma_env_cov.sv:70-72]()
- Transfer sizes and transaction widths [hw/ip/dma/dv/env/dma_env_cov.sv:74-86]()
- Handshake mode and address increment/wrap settings [hw/ip/dma/dv/env/dma_env_cov.sv:96-104]()
- Memory range configurations [hw/ip/dma/dv/env/dma_env_cov.sv:88-94]()

**Error Coverage** (`dma_error_code_cg`):
- Each error type (source/destination address, opcode, size, ASID, etc.) [hw/ip/dma/dv/env/dma_env_cov.sv:209-215]()
- Bus errors on all three address spaces [hw/ip/dma/dv/env/dma_env_cov.sv:219-235]()

Sources: [hw/ip/dma/dv/env/dma_env_cov.sv:1-300](), [hw/ip/dma/dv/env/dma_env_cov.sv:49-263]()

### Address Generation Patterns

The DMA controller generates addresses based on `SRC_CONFIG` and `DST_CONFIG` registers:

**Auto-Increment Mode** (`increment=1`, `wrap=0`):
- Address increments by `transfer_width` after each transaction [hw/ip/dma/rtl/dma.sv:740-811]()

**Fixed Address Mode** (`increment=0`):
- Address remains constant [hw/ip/dma/rtl/dma_pkg.sv:49]()

**Chunk Wrap Mode** (`increment=1`, `wrap=1`):
- Address increments within chunk and resets at chunk boundary [hw/ip/dma/rtl/dma_pkg.sv:50]()

Sources: [hw/ip/dma/rtl/dma.sv:740-811](), [hw/ip/dma/data/dma.hjson:547-599]()

---

# Page: USBDEV Controller

# USBDEV Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/usb20_agent/usb20_agent_cfg.sv](hw/dv/sv/usb20_agent/usb20_agent_cfg.sv)
- [hw/dv/sv/usb20_agent/usb20_driver.sv](hw/dv/sv/usb20_agent/usb20_driver.sv)
- [hw/dv/sv/usb20_agent/usb20_item.sv](hw/dv/sv/usb20_agent/usb20_item.sv)
- [hw/dv/sv/usb20_agent/usb20_monitor.sv](hw/dv/sv/usb20_agent/usb20_monitor.sv)
- [hw/ip/uart/dv/env/uart_env.core](hw/ip/uart/dv/env/uart_env.core)
- [hw/ip/usbdev/README.md](hw/ip/usbdev/README.md)
- [hw/ip/usbdev/data/usbdev.hjson](hw/ip/usbdev/data/usbdev.hjson)
- [hw/ip/usbdev/data/usbdev_testplan.hjson](hw/ip/usbdev/data/usbdev_testplan.hjson)
- [hw/ip/usbdev/doc/interfaces.md](hw/ip/usbdev/doc/interfaces.md)
- [hw/ip/usbdev/doc/registers.md](hw/ip/usbdev/doc/registers.md)
- [hw/ip/usbdev/doc/theory_of_operation.md](hw/ip/usbdev/doc/theory_of_operation.md)
- [hw/ip/usbdev/dv/README.md](hw/ip/usbdev/dv/README.md)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_bad_traffic_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_bad_traffic_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_base_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_base_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_bitstuff_err_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_bitstuff_err_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_bus_rand_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_bus_rand_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_device_timeout_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_device_timeout_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_dpi_config_host_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_dpi_config_host_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_in_iso_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_in_iso_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_link_out_err_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_link_out_err_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_low_speed_traffic_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_low_speed_traffic_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_max_non_iso_usb_traffic_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_max_non_iso_usb_traffic_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_max_usb_traffic_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_max_usb_traffic_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_nak_trans_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_nak_trans_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_out_trans_nak_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_out_trans_nak_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_pending_in_trans_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_pending_in_trans_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_rxenable_out_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_rxenable_out_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_spray_packets_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_spray_packets_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_stall_trans_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_stall_trans_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_streaming_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_streaming_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_tx_rx_disruption_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_tx_rx_disruption_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv)
- [hw/ip/usbdev/dv/env/timed_reg.sv](hw/ip/usbdev/dv/env/timed_reg.sv)
- [hw/ip/usbdev/dv/env/usbdev_bfm.sv](hw/ip/usbdev/dv/env/usbdev_bfm.sv)
- [hw/ip/usbdev/dv/env/usbdev_env.core](hw/ip/usbdev/dv/env/usbdev_env.core)
- [hw/ip/usbdev/dv/env/usbdev_env_cfg.sv](hw/ip/usbdev/dv/env/usbdev_env_cfg.sv)
- [hw/ip/usbdev/dv/env/usbdev_scoreboard.sv](hw/ip/usbdev/dv/env/usbdev_scoreboard.sv)
- [hw/ip/usbdev/dv/env/usbdev_timed_regs.sv](hw/ip/usbdev/dv/env/usbdev_timed_regs.sv)
- [hw/ip/usbdev/dv/usbdev_sim_cfg.hjson](hw/ip/usbdev/dv/usbdev_sim_cfg.hjson)
- [hw/ip/usbdev/rtl/usbdev.sv](hw/ip/usbdev/rtl/usbdev.sv)

</details>



## Purpose and Scope

The USBDEV Controller is a hardware IP block that implements a USB 2.0 compliant full-speed device controller (12 Mbit/s) supporting up to 12 bidirectional endpoints and various transfer types including control, bulk, interrupt, and isochronous transfers. This document covers the controller's architecture, endpoint management, packet buffer organization, register interface, AON wake integration, and UVM verification environment (`usbdev_env`).

Sources: [hw/ip/usbdev/data/usbdev.hjson:5-14](), [hw/ip/usbdev/rtl/usbdev.sv:1-100](), [hw/ip/usbdev/dv/env/usbdev_env_core:1-35]()

---

## Hardware Architecture Overview

### Top-Level Block Diagram and Code Mapping

The `usbdev` top-level RTL module (`hw/ip/usbdev/rtl/usbdev.sv`) integrates the USB interface logic (`usbdev_usbif`), endpoint manager, packet buffer memory (SRAM), FIFO structures, and register block generated via `reggen`.

```mermaid
graph TB
    subgraph "USB Physical Interface"
        USB_P["usb_dp"]
        USB_N["usb_dn"]
        USB_VBUS["sense"]
        DIFF_RX["prim_usb_diff_rx"]
    end
    
    subgraph "usbdev Core [hw/ip/usbdev/rtl/usbdev.sv]"
        PHY_CFG["phy_config"]
        USB_CTRL["usbctrl"]
        EP_MGR["EndpointManager"]
        PKT_BUF["PacketBufferRAM<br/>[hw/ip/usbdev/rtl/usbdev.sv:97-104]"]
        FIFOS["BufferFIFOs<br/>[hw/ip/usbdev/rtl/usbdev.sv:106-116]"]
        INTR["InterruptController<br/>[hw/ip/usbdev/rtl/usbdev.sv:75-92]"]
        USBIF["usbdev_usbif"]
    end
    
    subgraph "TL-UL Interface"
        TL_H2D["tl_i"]
        TL_D2H["tl_o"]
    end
    
    subgraph "AON/Wake Module"
        AON_WAKE["usbdev_aon_wake"]
        AON_EVENTS["WakeEvents"]
    end
    
    USB_P --> DIFF_RX
    USB_N --> DIFF_RX
    DIFF_RX -->|usb_rx_d_i| USBIF
    USB_P --> USBIF
    USB_N --> USBIF
    USB_VBUS --> USBIF
    
    USBIF -->|cio_usb_dp_o| USB_P
    USBIF -->|cio_usb_dn_o| USB_N
    USBIF -->|usb_dp_pullup_o| USB_P
    
    TL_H2D --> USB_CTRL
    TL_H2D --> PHY_CFG
    TL_H2D --> EP_MGR
    TL_H2D --> PKT_BUF
    TL_H2D --> FIFOS
    TL_H2D --> INTR
    
    USB_CTRL --> TL_D2H
    PHY_CFG --> TL_D2H
    EP_MGR --> TL_D2H
    PKT_BUF --> TL_D2H
    FIFOS --> TL_D2H
    INTR --> TL_D2H
    
    USBIF --> EP_MGR
    EP_MGR --> PKT_BUF
    PKT_BUF --> FIFOS
    FIFOS --> INTR
    EP_MGR --> INTR
    
    USB_VBUS --> AON_WAKE
    USB_P --> AON_WAKE
    USB_N --> AON_WAKE
    AON_WAKE --> AON_EVENTS
    AON_EVENTS --> USBIF
    
    USBIF -.->|usb_ref_pulse_o| SOF_REF["SofReference"]
```

Sources: [hw/ip/usbdev/rtl/usbdev.sv:1-118](), [hw/ip/usbdev/data/usbdev.hjson:38-181]()

---

## Endpoint Management and Data Flow

### Endpoint Configuration and FIFOs

The USBDEV controller manages up to 12 endpoints (`NEndpoints = 12`). Software interacts with endpoints through available buffer FIFOs (`avoutbuffer`, `avsetupbuffer`), received packet FIFOs (`rxfifo`), and IN endpoint configuration registers (`configin[ep]`).

```mermaid
graph LR
    subgraph "Endpoint Registers [hw/ip/usbdev/data/usbdev.hjson]"
        EP_OUT_EN["ep_out_enable"]
        EP_IN_EN["ep_in_enable"]
        RXEN_SETUP["rxenable_setup"]
        RXEN_OUT["rxenable_out"]
        SET_NAK["set_nak_out"]
        OUT_STALL["out_stall"]
        IN_STALL["in_stall"]
    end
    
    subgraph "usbdev_bfm State [hw/ip/usbdev/dv/env/usbdev_bfm.sv]"
        CONFIGIN["configin_t configin[NEndpoints]"]
        AVOUT_FIFO["avout_fifo[$]"]
        AVSETUP_FIFO["avsetup_fifo[$]"]
        RX_FIFO["rx_fifo[$]"]
    end
    
    subgraph "Status Registers"
        IN_SENT["in_sent"]
        IN_TOGGLES["in_toggles"]
        OUT_TOGGLES["out_toggles"]
    end
    
    EP_OUT_EN --> RXEN_OUT
    EP_OUT_EN --> RXEN_SETUP
    RXEN_OUT --> AVOUT_FIFO
    RXEN_SETUP --> AVSETUP_FIFO
    
    AVOUT_FIFO -->|PacketReceived| RX_FIFO
    AVSETUP_FIFO -->|SetupReceived| RX_FIFO
    
    EP_IN_EN --> CONFIGIN
    CONFIGIN -->|InToken| IN_SENT
    
    OUT_STALL -.->|Override| AVOUT_FIFO
    IN_STALL -.->|Override| CONFIGIN
    SET_NAK -.->|AutoClear| RXEN_OUT
```

Sources: [hw/ip/usbdev/dv/env/usbdev_bfm.sv:29-100](), [hw/ip/usbdev/data/usbdev.hjson:190-195]()

### Transaction Flow Sequences

```mermaid
sequenceDiagram
    participant Host as USB Host
    participant USBIF as usbdev_usbif
    participant EPM as EndpointManager
    participant BUF as PacketBufferRAM
    participant SW as Software
    
    Note over Host,SW: OUT Transaction Flow
    SW->>EPM: Write avoutbuffer
    SW->>EPM: Set rxenable_out[ep] = 1
    Host->>USBIF: OUT Token
    Host->>USBIF: DATA0/DATA1 Packet
    USBIF->>BUF: Write buffer memory
    BUF->>EPM: Packet Complete
    EPM->>Host: ACK Handshake
    EPM->>SW: Push rxfifo entry
    EPM->>SW: Assert intr_pkt_received
    SW->>BUF: Read packet memory
    
    Note over Host,SW: IN Transaction Flow
    SW->>BUF: Write packet data
    SW->>EPM: configin[ep].buffer & size & rdy=1
    Host->>USBIF: IN Token
    EPM->>BUF: Read packet memory
    USBIF->>Host: DATA0/DATA1 Packet
    Host->>USBIF: ACK Handshake
    USBIF->>EPM: Clear configin[ep].rdy
    EPM->>SW: Set in_sent[ep] = 1
    EPM->>SW: Assert intr_pkt_sent
```

Sources: [hw/ip/usbdev/data/usbdev_testplan.hjson:15-45](), [hw/ip/usbdev/dv/env/seq_lib/usbdev_smoke_vseq.sv:1-72]()

---

## Packet Buffer Memory Organization

The packet buffer SRAM has 512 entries of 32 bits each (2 KiB total), partitioned into 32 packet buffers of 64 bytes (`MaxPktSizeByte = 64`) each.

```mermaid
graph TB
    subgraph "Packet Buffer Memory [hw/ip/usbdev/rtl/usbdev.sv:97-104]"
        BUF0["Buffer 0 (Bytes 0-63)"]
        BUF1["Buffer 1 (Bytes 64-127)"]
        BUFN["... Buffers 2-30 ..."]
        BUF31["Buffer 31 (Bytes 1984-2047)"]
    end
    
    subgraph "Buffers Management [hw/ip/usbdev/dv/env/usbdev_bfm.sv]"
        BFM_BUF["logic [31:0] buffer[NumBuffers * MaxPktSizeByte / 4]"]
        AVOUT["avout_fifo[$]"]
        AVSETUP["avsetup_fifo[$]"]
        RXF["rx_fifo[$]"]
    end
    
    BFM_BUF --> BUF0
    BFM_BUF --> BUF1
    BFM_BUF --> BUF31
    AVOUT --> BUF0
    AVSETUP --> BUF1
```

Sources: [hw/ip/usbdev/rtl/usbdev.sv:97-105](), [hw/ip/usbdev/dv/env/usbdev_bfm.sv:104-118]()

---

## Verification Environment Architecture

The UVM verification environment (`usbdev_env`) is defined in `hw/ip/usbdev/dv/env/usbdev_env.core` and instantiates the `usb20_agent`, `usbdev_bfm`, `usbdev_scoreboard`, and virtual sequences.

### Verification Environment Components

```mermaid
graph TB
    subgraph "Virtual Sequencer [usbdev_virtual_sequencer]"
        VSEQ["usbdev_base_vseq"]
    end
    
    subgraph "Agents"
        TL_AGENT["tl_agent (CSR Access)"]
        USB20_AGENT["usb20_agent [hw/dv/sv/usb20_agent/]"]
    end
    
    subgraph "usb20_agent Elements"
        DRV["usb20_driver"]
        MON["usb20_monitor [hw/dv/sv/usb20_monitor.sv]"]
        ITEM["usb20_item [hw/dv/sv/usb20_item.sv]"]
    end
    
    subgraph "Scoreboard & BFM [hw/ip/usbdev/dv/env/]"
        SCB["usbdev_scoreboard [usbdev_scoreboard.sv]"]
        BFM["usbdev_bfm [usbdev_bfm.sv]"]
        TIMED_REGS["usbdev_timed_regs"]
    end
    
    VSEQ --> TL_AGENT
    VSEQ --> USB20_AGENT
    USB20_AGENT --> DRV
    USB20_AGENT --> MON
    MON --> SCB
    SCB --> BFM
    SCB --> TIMED_REGS
```

- **`usb20_monitor`**: Decodes bus symbols, packets (`usb20_item`), and bus events (`hw/dv/sv/usb20_monitor.sv`) [hw/dv/sv/usb20_monitor.sv:5-134]().
- **`usbdev_bfm`**: Functional model mimicking device state, endpoint configuration, data toggles, and buffer memory (`hw/ip/usbdev/dv/env/usbdev_bfm.sv`) [hw/ip/usbdev/dv/env/usbdev_bfm.sv:6-180]().
- **`usbdev_scoreboard`**: Compares DUT behavior against `usbdev_bfm` and checks timed registers (`hw/ip/usbdev/dv/env/usbdev_scoreboard.sv`) [hw/ip/usbdev/dv/env/usbdev_scoreboard.sv:5-115]().

Sources: [hw/ip/usbdev/dv/env/usbdev_env.core:1-113](), [hw/dv/sv/usb20_agent/usb20_monitor.sv:1-134](), [hw/ip/usbdev/dv/env/usbdev_bfm.sv:1-180](), [hw/ip/usbdev/dv/env/usbdev_scoreboard.sv:1-115]()

---

## AON/Wake Module Integration

The `usbdev_aon_wake` module operates on `clk_aon_i` to monitor bus activity while the main 48 MHz clock domain is gated off or powered down.

```mermaid
graph TB
    subgraph "Physical Pins"
        DP["usb_dp"]
        DN["usb_dn"]
        VBUS["sense"]
    end
    
    subgraph "usbdev_aon_wake"
        DETECT["WakeDetectionLogic"]
    end
    
    subgraph "Inter-Signals [hw/ip/usbdev/data/usbdev.hjson:127-174]"
        SUS_REQ["usb_aon_suspend_req_o"]
        WAKE_ACK["usb_aon_wake_ack_o"]
        BUS_RESET["usb_aon_bus_reset_i"]
        SENSE_LOST["usb_aon_sense_lost_i"]
        NOT_IDLE["usb_aon_bus_not_idle_i"]
    end
    
    DP --> DETECT
    DN --> DETECT
    VBUS --> DETECT
    DETECT --> BUS_RESET
    DETECT --> SENSE_LOST
    DETECT --> NOT_IDLE
```

Sources: [hw/ip/usbdev/rtl/usbdev.sv:56-65](), [hw/ip/usbdev/data/usbdev.hjson:127-174]()

---

## Key Test Sequences

The USBDEV verification test suite contains specialized sequences configured in `hw/ip/usbdev/dv/usbdev_sim_cfg.hjson` and implemented in `hw/ip/usbdev/dv/env/seq_lib/`:

| Sequence Name | Purpose / Description | Cited Source File |
|---------------|-----------------------|-------------------|
| `usbdev_smoke_vseq` | Basic data transfer smoke test for setup, out, and in packets. | [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:8]() |
| `usbdev_in_trans_vseq` | Verifies IN transaction status flags and register clearing (`in_sent`). | [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:27]() |
| `usbdev_av_buffer_vseq` | Tests available OUT and SETUP buffer FIFO operations. | [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:10]() |
| `usbdev_aon_wake_vseq` | Exercises AON wake for disconnect, reset, and resume signaling. | [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:77]() |
| `usbdev_fifo_levels_vseq` | Stresses FIFO fill levels and overflow handling. | [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:21]() |

Sources: [hw/ip/usbdev/dv/usbdev_sim_cfg.hjson:53-195](), [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:1-85]()

---

# Page: Entropy Source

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

# Page: CSRNG

# CSRNG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/csrng_agent/csrng_agent.sv](hw/dv/sv/csrng_agent/csrng_agent.sv)
- [hw/dv/sv/csrng_agent/csrng_agent_cfg.sv](hw/dv/sv/csrng_agent/csrng_agent_cfg.sv)
- [hw/dv/sv/csrng_agent/csrng_if.sv](hw/dv/sv/csrng_agent/csrng_if.sv)
- [hw/dv/sv/csrng_agent/csrng_item.sv](hw/dv/sv/csrng_agent/csrng_item.sv)
- [hw/dv/sv/csrng_agent/csrng_monitor.sv](hw/dv/sv/csrng_agent/csrng_monitor.sv)
- [hw/dv/sv/csrng_agent/csrng_sequencer.sv](hw/dv/sv/csrng_agent/csrng_sequencer.sv)
- [hw/ip/csrng/data/csrng.hjson](hw/ip/csrng/data/csrng.hjson)
- [hw/ip/csrng/data/csrng_sec_cm_testplan.hjson](hw/ip/csrng/data/csrng_sec_cm_testplan.hjson)
- [hw/ip/csrng/data/csrng_testplan.hjson](hw/ip/csrng/data/csrng_testplan.hjson)
- [hw/ip/csrng/doc/interfaces.md](hw/ip/csrng/doc/interfaces.md)
- [hw/ip/csrng/doc/registers.md](hw/ip/csrng/doc/registers.md)
- [hw/ip/csrng/dv/README.md](hw/ip/csrng/dv/README.md)
- [hw/ip/csrng/dv/cov/csrng_cov_if.sv](hw/ip/csrng/dv/cov/csrng_cov_if.sv)
- [hw/ip/csrng/dv/env/csrng_env.sv](hw/ip/csrng/dv/env/csrng_env.sv)
- [hw/ip/csrng/dv/env/csrng_env_cfg.sv](hw/ip/csrng/dv/env/csrng_env_cfg.sv)
- [hw/ip/csrng/dv/env/csrng_env_pkg.sv](hw/ip/csrng/dv/env/csrng_env_pkg.sv)
- [hw/ip/csrng/dv/env/csrng_path_if.sv](hw/ip/csrng/dv/env/csrng_path_if.sv)
- [hw/ip/csrng/dv/env/csrng_scoreboard.sv](hw/ip/csrng/dv/env/csrng_scoreboard.sv)
- [hw/ip/csrng/dv/env/csrng_virtual_sequencer.sv](hw/ip/csrng/dv/env/csrng_virtual_sequencer.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_alert_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_alert_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_base_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_base_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_cmds_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_cmds_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_err_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_err_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_intr_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_intr_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_regwen_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_regwen_vseq.sv)
- [hw/ip/csrng/dv/env/seq_lib/csrng_smoke_vseq.sv](hw/ip/csrng/dv/env/seq_lib/csrng_smoke_vseq.sv)
- [hw/ip/csrng/dv/tb.sv](hw/ip/csrng/dv/tb.sv)
- [hw/ip/csrng/rtl/csrng.sv](hw/ip/csrng/rtl/csrng.sv)
- [hw/ip/csrng/rtl/csrng_block_encrypt.sv](hw/ip/csrng/rtl/csrng_block_encrypt.sv)
- [hw/ip/csrng/rtl/csrng_cmd_stage.sv](hw/ip/csrng/rtl/csrng_cmd_stage.sv)
- [hw/ip/csrng/rtl/csrng_core.sv](hw/ip/csrng/rtl/csrng_core.sv)
- [hw/ip/csrng/rtl/csrng_pkg.sv](hw/ip/csrng/rtl/csrng_pkg.sv)
- [hw/ip/csrng/rtl/csrng_reg_pkg.sv](hw/ip/csrng/rtl/csrng_reg_pkg.sv)
- [hw/ip/csrng/rtl/csrng_reg_top.sv](hw/ip/csrng/rtl/csrng_reg_top.sv)
- [hw/ip/csrng/rtl/csrng_state_db.sv](hw/ip/csrng/rtl/csrng_state_db.sv)
- [sw/device/lib/dif/dif_csrng.c](sw/device/lib/dif/dif_csrng.c)
- [sw/device/lib/dif/dif_csrng.h](sw/device/lib/dif/dif_csrng.h)

</details>



## Overview

This page describes the Cryptographically Secure Random Number Generator (CSRNG) IP block in OpenTitan. It covers the CTR_DRBG construction, application interfaces for hardware and software consumers, the internal command processing pipeline, state storage, the DIF software API, and the UVM verification environment.

CSRNG sits between the Entropy Source (see [3.2.3]()) and entropy consumers such as the two Entropy Distribution Networks (EDN). It is a single shared hardware block implemented by `csrng_core.sv` that maintains independent DRBG state per client application. For information about how EDN distributes random bits to peripherals, see [3.2]().

Sources: [hw/ip/csrng/data/csrng.hjson:4-11](), [hw/ip/csrng/rtl/csrng_core.sv:27-34]()

---

## CTR_DRBG Construction

CSRNG implements the CTR_DRBG construction as specified in NIST SP 800-90A Rev1, using AES-256 as the underlying block cipher. It targets compliance with NIST SP 800-90C and BSI AIS31.

Key algorithm parameters, defined in [hw/ip/csrng/rtl/csrng_pkg.sv:15-23]():

| Parameter | Value | Description |
|---|---|---|
| `BlkLen` | 128 bits | Block size (AES output, also size of working variable V) |
| `KeyLen` | 256 bits | AES key length |
| `SeedLen` | 384 bits | Seed length = `BlkLen + KeyLen` |
| `CtrLen` | 32 bits | Counter field width fed into the cipher |
| `RsCtrWidth` | 32 bits | Reseed counter width per instance |

The five DRBG operations exposed to consumers are: **Instantiate**, **Reseed**, **Generate**, **Update**, and **Uninstantiate**. These are encoded in the 3-bit `acmd_e` enum defined in [hw/ip/csrng/rtl/csrng_pkg.sv:87-94]():

| Enum Value | Code Symbol | Meaning |
|---|---|---|
| `3'h0` | `INV` | Invalid |
| `3'h1` | `INS` | Instantiate |
| `3'h2` | `RES` | Reseed |
| `3'h3` | `GEN` | Generate |
| `3'h4` | `UPD` | Update |
| `3'h5` | `UNI` | Uninstantiate |

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:77-94](), [hw/ip/csrng/data/csrng.hjson:7-16]()

---

## RTL Module Structure

The top-level wrapper is `csrng.sv`. It instantiates the register adapter (`csrng_reg_top`) and the main logic core (`csrng_core`).

Diagram: CSRNG RTL Module Hierarchy bridging system components to code entities (`csrng.sv`, `csrng_reg_top.sv`, `csrng_core.sv`, `csrng_cmd_stage.sv`, `csrng_main_sm.sv`, `csrng_ctr_drbg`, `csrng_block_encrypt.sv`, `csrng_state_db.sv`).

```mermaid
graph TD
  csrng["csrng.sv"]
  reg_top["csrng_reg_top.sv"]
  core["csrng_core.sv"]
  cmd_stage["csrng_cmd_stage.sv"]
  arbiter["prim_arbiter_ppc"]
  main_sm["csrng_main_sm.sv"]
  ctr_drbg["csrng_ctr_drbg"]
  block_enc["csrng_block_encrypt.sv"]
  state_db["csrng_state_db.sv"]

  csrng --> reg_top
  csrng --> core
  core --> cmd_stage
  core --> arbiter
  core --> main_sm
  core --> ctr_drbg
  core --> block_enc
  core --> state_db
```

Sources: [hw/ip/csrng/rtl/csrng_core.sv:509-944](), [hw/ip/csrng/rtl/csrng_reg_top.sv:9-20]()

---

## Application Interfaces

CSRNG supports `NumApps = 3` concurrent application contexts: two hardware interfaces (used by EDN0 and EDN1) and one software interface (via TL-UL registers).

### Hardware Interfaces

Two hardware interfaces are exposed as `csrng_req_t`/`csrng_rsp_t` struct pairs, defined in [hw/ip/csrng/rtl/csrng_pkg.sv:57-83]():

```
csrng_req_t {
    csrng_req_valid  : logic         // command valid strobe
    csrng_req_bus    : logic[31:0]   // command word (CmdBusWidth=32)
    genbits_ready    : logic         // consumer ready to accept bits
}

csrng_rsp_t {
    csrng_req_ready  : logic         // CSRNG ready to accept command
    csrng_rsp_ack    : logic         // command acknowledged
    csrng_rsp_sts    : csrng_cmd_sts_e  // completion status
    genbits_valid    : logic         // output bits valid
    genbits_fips     : logic         // output is FIPS/CC compliant
    genbits_bus      : logic[127:0]  // 128-bit output block
}
```

These signals are wired in [hw/ip/csrng/rtl/csrng_core.sv:25-31]() within the application interface connections.

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:57-83](), [hw/ip/csrng/rtl/csrng_core.sv:25-31]()

### Software Interface

The software application context is index `NumApps-1` (index 2). Commands are submitted by writing to the `CMD_REQ` register (`csrng_reg2hw_cmd_req_reg_t`). Generated bits are read from the `GENBITS` register (`csrng_hw2reg_genbits_reg_t`).

Reading `GENBITS` is gated by two conditions checked in hardware:
1. `CTRL.SW_APP_ENABLE = kMultiBitBool4True`
2. OTP input `otp_en_csrng_sw_app_read_i`

If either condition is false, `GENBITS` reads as 0.

Diagram: Application Interface Signal Map connecting hardware and software clients to `csrng_core.sv` and `csrng_reg_top.sv`.

```mermaid
graph LR
  subgraph "HW_App_0_and_1"
    hw0_req["csrng_cmd_i[0_1]"]
    hw0_rsp["csrng_cmd_o[0_1]"]
  end
  subgraph "SW_App"
    sw_cmd["cmd_req_reg"]
    sw_gen["genbits_reg"]
  end
  subgraph "csrng_core.sv"
    cs_core["csrng_core"]
  end

  hw0_req --> cs_core
  sw_cmd --> cs_core
  cs_core --> hw0_rsp
  cs_core --> sw_gen
```

Sources: [hw/ip/csrng/rtl/csrng_core.sv:18-31](), [hw/ip/csrng/rtl/csrng_reg_pkg.sv:107-121]()

### Application Command Format

Each command is a 32-bit word (matching `CmdBusWidth`). The `csrng_cmd_t` struct layout is defined in [hw/ip/csrng/rtl/csrng_pkg.sv:96-104]():

| Bits | Field | Description |
|---|---|---|
| `[2:0]` | `acmd` | Command type (`acmd_e`) |
| `[3]` | `gap` | Unused gap bit |
| `[7:4]` | `clen` | Number of additional 32-bit data words (0–12) |
| `[11:8]` | `flag0` | Entropy source toggle (`MuBi4`): `True` = deterministic mode |
| `[27:16]` | `glen` | Generate length in 128-bit blocks |
| `[31:28]` | `resv` | Reserved bits |

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:96-104](), [hw/ip/csrng/rtl/csrng_core.sv:810-831]()

---

## Command Processing Pipeline

### Command Staging — `csrng_cmd_stage`

Each application port has one `csrng_cmd_stage.sv` instance. It provides a command FIFO (`sfifo_cmd`), a genbits FIFO (`sfifo_genbits`), sequence validation, and reseed interval checking.

Sources: [hw/ip/csrng/rtl/csrng_cmd_stage.sv:9-60](), [hw/ip/csrng/rtl/csrng_pkg.sv:46-63]()

### Main State Machine — `csrng_main_sm`

`csrng_main_sm` coordinates entropy fetching and dispatches commands. It uses a sparse FSM encoding (`MAIN_SM.FSM.SPARSE`).

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:152-187]()

### CTR_DRBG Core — `csrng_ctr_drbg`

`csrng_ctr_drbg` implements the CTR_DRBG_Update and CTR_DRBG_Generate functions using `csrng_core_data_t` structs defined in [hw/ip/csrng/rtl/csrng_pkg.sv:109-126]().

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:109-126]()

### Block Encryption — `csrng_block_encrypt`

`csrng_block_encrypt.sv` wraps `aes_cipher_core` for use as the AES-256 primitive in CTR_DRBG.

Sources: [hw/ip/csrng/rtl/csrng_core.sv:132-139]()

---

## State Storage — `csrng_state_db`

`csrng_state_db.sv` holds one `csrng_state_t` entry per application instance (indexed 0 to `NumApps-1`). The struct layout is defined in [hw/ip/csrng/rtl/csrng_pkg.sv:129-148]().

Sources: [hw/ip/csrng/rtl/csrng_pkg.sv:129-148]()

---

## Entropy Source Interface

CSRNG connects to the Entropy Source block via `entropy_src_hw_if_req_t` and `entropy_src_hw_if_rsp_t` signals defined in [hw/ip/csrng/rtl/csrng_core.sv:25-26]().

Sources: [hw/ip/csrng/rtl/csrng_core.sv:25-26](), [hw/ip/csrng/data/csrng.hjson:34-45]()

---

## Reseed Interval Enforcement

The `RESEED_INTERVAL` register [hw/ip/csrng/doc/registers.md:15-15]() limits how many consecutive Generate commands are allowed per instance without an intervening Instantiate or Reseed.

Sources: [hw/ip/csrng/doc/registers.md:15-15](), [hw/ip/csrng/rtl/csrng_core.sv:546-551]()

---

## Internal State Readout

The internal CTR_DRBG state of any instance can be read via `INT_STATE_NUM` and `INT_STATE_VAL` registers if enabled.

Sources: [hw/ip/csrng/doc/registers.md:24-25](), [hw/ip/csrng/rtl/csrng_state_db.sv:43-140]()

---

## Software DIF API

The DIF is defined in [sw/device/lib/dif/dif_csrng.h:27-430]() and implemented in `sw/device/lib/dif/dif_csrng.c`.

| Function | Description |
|---|---|
| `dif_csrng_init()` | Initializes the CSRNG handle |
| `dif_csrng_configure()` | Configures the CSRNG module |
| `dif_csrng_instantiate()` | Sends an instantiate command |
| `dif_csrng_reseed()` | Sends a reseed command |
| `dif_csrng_generate_start()` | Sends a generate command |
| `dif_csrng_uninstantiate()` | Sends an uninstantiate command |

Sources: [sw/device/lib/dif/dif_csrng.h:27-164]()

---

## Register Map

The register definitions are autogenerated from `csrng.hjson`. Key registers include `INTR_STATE`, `CTRL`, `CMD_REQ`, `SW_CMD_STS`, `GENBITS`, and `ERR_CODE`.

Sources: [hw/ip/csrng/doc/registers.md:6-44](), [hw/ip/csrng/data/csrng.hjson:4-84]()

---

## Interrupts and Alerts

Interrupts (`cs_cmd_req_done`, `cs_entropy_req`, `cs_hw_inst_exc`, `cs_fatal_err`) and alerts (`recov_alert`, `fatal_alert`) are defined in [hw/ip/csrng/data/csrng.hjson:63-84]().

Sources: [hw/ip/csrng/data/csrng.hjson:63-84](), [hw/ip/csrng/rtl/csrng_core.sv:33-43]()

---

## Verification Environment

The DV environment is located in `hw/ip/csrng/dv/`. Key sequences include `csrng_intr_vseq.sv` and `csrng_err_vseq.sv`.

Sources: [hw/ip/csrng/dv/env/seq_lib/csrng_intr_vseq.sv:8-58](), [hw/ip/csrng/dv/env/seq_lib/csrng_err_vseq.sv:7-35]()

---

# Page: HMAC and SHA-2 Accelerator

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

# Page: Key Manager DPE

# Key Manager DPE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/keymgr_dpe/BUILD](hw/ip/keymgr_dpe/BUILD)
- [hw/ip/keymgr_dpe/README.md](hw/ip/keymgr_dpe/README.md)
- [hw/ip/keymgr_dpe/data/BUILD](hw/ip/keymgr_dpe/data/BUILD)
- [hw/ip/keymgr_dpe/data/keymgr_dpe.hjson](hw/ip/keymgr_dpe/data/keymgr_dpe.hjson)
- [hw/ip/keymgr_dpe/data/keymgr_dpe_sec_cm_testplan.hjson](hw/ip/keymgr_dpe/data/keymgr_dpe_sec_cm_testplan.hjson)
- [hw/ip/keymgr_dpe/data/keymgr_dpe_testplan.hjson](hw/ip/keymgr_dpe/data/keymgr_dpe_testplan.hjson)
- [hw/ip/keymgr_dpe/doc/checklist.md](hw/ip/keymgr_dpe/doc/checklist.md)
- [hw/ip/keymgr_dpe/doc/interfaces.md](hw/ip/keymgr_dpe/doc/interfaces.md)
- [hw/ip/keymgr_dpe/doc/keymgr_dpe_diagram.svg](hw/ip/keymgr_dpe/doc/keymgr_dpe_diagram.svg)
- [hw/ip/keymgr_dpe/doc/programmers_guide.md](hw/ip/keymgr_dpe/doc/programmers_guide.md)
- [hw/ip/keymgr_dpe/doc/registers.md](hw/ip/keymgr_dpe/doc/registers.md)
- [hw/ip/keymgr_dpe/doc/theory_of_operation.md](hw/ip/keymgr_dpe/doc/theory_of_operation.md)
- [hw/ip/keymgr_dpe/dv/cov/keymgr_dpe_cov_bind.sv](hw/ip/keymgr_dpe/dv/cov/keymgr_dpe_cov_bind.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_ctrl_if.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_ctrl_if.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env.core](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env.core)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_cfg.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_cfg.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_cov.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_cov.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_pkg.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_env_pkg.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_if.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_if.sv)
- [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv](hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv)
- [hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_base_vseq.sv](hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_base_vseq.sv)
- [hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_smoke_vseq.sv](hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_smoke_vseq.sv)
- [hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_vseq_list.sv](hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_vseq_list.sv)
- [hw/ip/keymgr_dpe/dv/sva/keymgr_dpe_bind.sv](hw/ip/keymgr_dpe/dv/sva/keymgr_dpe_bind.sv)
- [hw/ip/keymgr_dpe/dv/tb.sv](hw/ip/keymgr_dpe/dv/tb.sv)
- [hw/ip/keymgr_dpe/keymgr_dpe_pkg.core](hw/ip/keymgr_dpe/keymgr_dpe_pkg.core)
- [hw/ip/keymgr_dpe/lint/keymgr_dpe.vlt](hw/ip/keymgr_dpe/lint/keymgr_dpe.vlt)
- [hw/ip/keymgr_dpe/lint/keymgr_dpe.waiver](hw/ip/keymgr_dpe/lint/keymgr_dpe.waiver)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_cfg_en.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_cfg_en.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_op_state_ctrl.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_op_state_ctrl.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_pkg.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_pkg.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_reg_pkg.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_reg_pkg.sv)
- [hw/ip/keymgr_dpe/rtl/keymgr_dpe_reg_top.sv](hw/ip/keymgr_dpe/rtl/keymgr_dpe_reg_top.sv)
- [hw/ip/otp_ctrl/rtl/otp_ctrl_pkg.sv](hw/ip/otp_ctrl/rtl/otp_ctrl_pkg.sv)
- [sw/device/lib/crypto/drivers/keymgr_dpe.c](sw/device/lib/crypto/drivers/keymgr_dpe.c)
- [sw/device/lib/crypto/drivers/keymgr_dpe.h](sw/device/lib/crypto/drivers/keymgr_dpe.h)
- [sw/device/lib/crypto/drivers/keymgr_dpe_test.c](sw/device/lib/crypto/drivers/keymgr_dpe_test.c)
- [sw/device/lib/dif/dif_keymgr_dpe.c](sw/device/lib/dif/dif_keymgr_dpe.c)
- [sw/device/lib/dif/dif_keymgr_dpe.h](sw/device/lib/dif/dif_keymgr_dpe.h)
- [sw/device/lib/dif/dif_keymgr_dpe_unittest.cc](sw/device/lib/dif/dif_keymgr_dpe_unittest.cc)
- [sw/device/silicon_creator/lib/BUILD](sw/device/silicon_creator/lib/BUILD)
- [sw/device/silicon_creator/lib/drivers/BUILD](sw/device/silicon_creator/lib/drivers/BUILD)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe.c](sw/device/silicon_creator/lib/drivers/keymgr_dpe.c)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe.h](sw/device/silicon_creator/lib/drivers/keymgr_dpe.h)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe_functest.c](sw/device/silicon_creator/lib/drivers/keymgr_dpe_functest.c)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe_unittest.cc](sw/device/silicon_creator/lib/drivers/keymgr_dpe_unittest.cc)
- [sw/device/silicon_creator/lib/drivers/pwrmgr.c](sw/device/silicon_creator/lib/drivers/pwrmgr.c)
- [sw/device/silicon_creator/lib/drivers/pwrmgr.h](sw/device/silicon_creator/lib/drivers/pwrmgr.h)
- [sw/device/silicon_creator/lib/sigverify/BUILD](sw/device/silicon_creator/lib/sigverify/BUILD)
- [sw/device/silicon_creator/rom/BUILD](sw/device/silicon_creator/rom/BUILD)
- [sw/device/silicon_creator/rom/rom.c](sw/device/silicon_creator/rom/rom.c)
- [sw/device/silicon_creator/rom/rom_state.c](sw/device/silicon_creator/rom/rom_state.c)
- [sw/device/silicon_creator/rom/rom_state.h](sw/device/silicon_creator/rom/rom_state.h)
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

</details>



This page describes the Key Manager DPE (`keymgr_dpe`) hardware IP block: its RTL structure, key slot model, working state machine, KMAC-based and OTBN-based key derivation, sideload key interfaces, OTP/ROM_CTRL inputs, register interface, and UVM verification environment.

For information about the software-facing cryptographic driver that talks to this block, see [4.2.1](). For the DICE certificate chain that consumes the keys produced here, see [4.3.2]().

---

## Purpose and Scope

`keymgr_dpe` is the core hardware block for the **DICE Protection Environment (DPE)**, a TCG standard for managing hierarchically-derived cryptographic contexts across boot stages [hw/ip/keymgr_dpe/data/keymgr_dpe.hjson:9-11](). It maintains up to `NumInstHwSlot` independent key slots [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:32](), each associated with a boot stage, policy, and secret key material. Software and hardware consumers can derive versioned child keys from any valid slot by invoking KMAC- or OTBN-based key derivation.

Sources: [hw/ip/keymgr_dpe/data/keymgr_dpe.hjson:8-11](), [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:32]()

---

## RTL Module Hierarchy

The top-level module is implemented in `keymgr_dpe` [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:10](). It instantiates several submodules to handle register access, control logic, entropy, and external interfaces.

Title: Top-Level Module Hierarchy bridging System Architecture to Code Entities

```mermaid
graph TD
  subgraph NaturalLanguage["System Architecture"]
    TopBlock["Key Manager DPE Top"]
    RegBlock["Register File Top"]
    CtrlBlock["Main Controller FSM"]
  end

  subgraph CodeSpace["Code Entities"]
    keymgr_dpe["keymgr_dpe\n(hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv)"]
    u_reg["keymgr_dpe_reg_top\n(hw/ip/keymgr_dpe/rtl/keymgr_dpe_reg_top.sv)"]
    u_ctrl["keymgr_dpe_ctrl\n(hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv)"]
    u_reseed_ctrl["keymgr_reseed_ctrl\n(hw/ip/keymgr/rtl/keymgr_reseed_ctrl.sv)"]
    u_lfsr["prim_lfsr\n(hw/ip/prim/rtl/prim_lfsr.sv)"]
  end

  TopBlock --> keymgr_dpe
  RegBlock --> u_reg
  CtrlBlock --> u_ctrl

  keymgr_dpe --> u_reg
  keymgr_dpe --> u_ctrl
  keymgr_dpe --> u_reseed_ctrl
  keymgr_dpe --> u_lfsr
```

Sources: [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:10](), [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:171](), [hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv:10]()

---

## External Interfaces

`keymgr_dpe` communicates with the SoC bus, cryptographic accelerators, and lifecycle controllers via well-defined interface ports.

**Signals at `keymgr_dpe` Port**

| Signal | Direction | Package / Type | Description |
|---|---|---|---|
| `tl_i / tl_o` | in/out | `tlul_pkg` | TL-UL register bus [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:47-48]() |
| `lc_keymgr_en_i` | in | `lc_ctrl_pkg::lc_tx_t` | Lifecycle enable multibit signal [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:73]() |
| `lc_keymgr_div_i` | in | `lc_ctrl_pkg::lc_keymgr_div_t` | Lifecycle key manager diversification value [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:74]() |
| `creator_root_key_i` | in | `keymgr_dpe_creator_root_key_t` | Creator root key shares [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:75]() |
| `secondary_root_key_i` | in | `keymgr_dpe_creator_root_key_t` | Secondary root key shares [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:76]() |
| `device_id_i` | in | `keymgr_dpe_device_id_t` | OTP device identifier [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:79]() |
| `rom_digest_i` | in | `rom_ctrl_pkg::keymgr_data_t` | ROM digests from ROM controller [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:87]() |
| `edn_o / edn_i` | out/in | `edn_pkg` | EDN entropy interface [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:83-84]() |
| `kmac_app_o / kmac_app_i` | out/in | `kmac_pkg::app_req/rsp_t` | KMAC KDF application interface [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:57-58]() |
| `aes_key_o` | out | `hw_key_req_t` | AES sideload key output [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:51]() |
| `kmac_key_o` | out | `hw_key_req_t` | KMAC sideload key output [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:52]() |
| `hmac_key_o` | out | `wide_hw_key_req_t` | HMAC sideload key output [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:53]() |
| `otbn_key_o` | out | `wide_hw_key_req_t` | OTBN sideload key output [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:54]() |

Sources: [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:39-93](), [hw/ip/keymgr_dpe/data/keymgr_dpe.hjson:31-162]()

---

## Key Slot Model and Boot Stages

`keymgr_dpe` consists of `NumInstHwSlot` slots (defaulting to 4 hardware slots) [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:32](). Each slot stores a DPE context comprising a secret key, validity bit, boot stage, max key version, and key policy.

### Slot Structure

Each slot is dynamically controlled by software commands while secret keys remain protected within hardware. Software can read back metadata through the `METADATA_LOW` and `METADATA_HIGH` registers [hw/ip/keymgr_dpe/doc/theory_of_operation.md:73-75]().

### Key Policy

Each slot carries policy bits restricting advance and key generation:
- `allow_child`: If set, further advance operations can be requested from this slot [hw/ip/keymgr_dpe/doc/theory_of_operation.md:60-62]().
- `retain_parent`: If set, the parent slot remains valid after an advance call [hw/ip/keymgr_dpe/doc/theory_of_operation.md:64-65]().
- `allow_keygen`: If set, key generation operations (both software and sideload outputs) can be requested [hw/ip/keymgr_dpe/doc/theory_of_operation.md:66-67]().

Sources: [hw/ip/keymgr_dpe/rtl/keymgr_dpe_pkg.sv:10-34](), [hw/ip/keymgr_dpe/doc/theory_of_operation.md:33-77]()

---

## State Machine Implementation

The main controller `keymgr_dpe_ctrl` uses a sparse FSM (`keymgr_dpe_working_state_e`) mapped to software-visible exposed states (`keymgr_dpe_exposed_working_state_e`) [hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv:109-124]().

Title: Key Manager DPE FSM State Transitions

```mermaid
stateDiagram-v2
  [*] --> StWorkDpeReset
  StWorkDpeReset --> StWorkDpeAvailable : root_key_valid
  StWorkDpeAvailable --> StWorkDpeDisabled : disable_cmd
  StWorkDpeAvailable --> StWorkDpeDisabled : en_i == 0
  StWorkDpeDisabled --> StWorkDpeInvalid : fault_detected
  StWorkDpeAvailable --> StWorkDpeInvalid : fault_detected
```

Sources: [hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv:109-124](), [hw/ip/keymgr_dpe/rtl/keymgr_dpe_ctrl.sv:447-583]()

---

## Key Derivation via KMAC and OTBN

`keymgr_dpe` supports KDF operations using either KMAC or software running on OTBN [hw/ip/keymgr_dpe/doc/theory_of_operation.md:15-18]().

### Advance Operation

An advance operation (`OpDpeAdvance`) derives a child key from a source slot. The input message to the KDF depends on the boot stage and bound software inputs (`SoftwareBinding`, `HardwareRevisionSecret`, `DeviceIdentifier`, `RomDigests`, etc.) [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:18-45]().

### Generate Operation

Versioned key generation (`OpDpeGenSwOut` or `OpDpeGenHwOut`) compares `max_key_version` against the requested `key_version` before triggering the KMAC transaction with salt and key IDs [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:81-86]().

Sources: [hw/ip/keymgr_dpe/doc/theory_of_operation.md:12-25](), [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:18-87]()

---

## Sideload Interfaces

Derived keys can be securely sideloaded to hardware accelerators without exposing them to the CPU [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:50-54]().
- **AES**: `aes_key_o` [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:51]()
- **KMAC**: `kmac_key_o` [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:52]()
- **HMAC**: `hmac_key_o` [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:53]()
- **OTBN**: `otbn_key_o` [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:54]()

Sources: [hw/ip/keymgr_dpe/rtl/keymgr_dpe.sv:50-54](), [hw/ip/keymgr_dpe/doc/interfaces.md]()

---

## UVM Verification Environment and Drivers

The verification environment is located in `hw/ip/keymgr_dpe/dv/` and is built on the CIP base classes [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:8-12]().

Title: Verification Environment and UVM Component Hierarchy

```mermaid
graph TD
  subgraph VerificationComponents["UVM Testbench Architecture"]
    tb["tb.sv\n(hw/ip/keymgr_dpe/dv/tb.sv)"]
    env["keymgr_dpe_env"]
    scb["keymgr_dpe_scoreboard\n(hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv)"]
    vif["keymgr_dpe_if\n(hw/ip/keymgr_dpe/dv/env/keymgr_dpe_if.sv)"]
    kmac_agent["m_kmac_agent\n(kmac_app_agent)"]
  end

  tb --> env
  env --> scb
  env --> kmac_agent
  tb --> vif
  vif -.-> scb
```

### Key Scoreboard and Virtual Sequence
- `keymgr_dpe_scoreboard`: Tracks internal key slots and predicts KDF outputs [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:8-12]().
- `keymgr_dpe_base_vseq`: Base virtual sequence providing routines for initialization, advance, erase, and generate tests [hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_base_vseq.sv:5-188]().
- `keymgr_dpe_if`: Interface abstracting OTP, lifecycle, and EDN connections [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_if.sv:6-32]().

Sources: [hw/ip/keymgr_dpe/dv/tb.sv:5-150](), [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_scoreboard.sv:8-131](), [hw/ip/keymgr_dpe/dv/env/keymgr_dpe_if.sv:6-110](), [hw/ip/keymgr_dpe/dv/env/seq_lib/keymgr_dpe_base_vseq.sv:5-188]()

---

# Page: DOE Mailbox

# DOE Mailbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/mbx/data/mbx.hjson](hw/ip/mbx/data/mbx.hjson)
- [hw/ip/mbx/data/mbx_sec_cm_testplan.hjson](hw/ip/mbx/data/mbx_sec_cm_testplan.hjson)
- [hw/ip/mbx/data/mbx_testplan.hjson](hw/ip/mbx/data/mbx_testplan.hjson)
- [hw/ip/mbx/doc/interfaces.md](hw/ip/mbx/doc/interfaces.md)
- [hw/ip/mbx/doc/registers.md](hw/ip/mbx/doc/registers.md)
- [hw/ip/mbx/dv/env/mbx_env.core](hw/ip/mbx/dv/env/mbx_env.core)
- [hw/ip/mbx/dv/env/mbx_env.sv](hw/ip/mbx/dv/env/mbx_env.sv)
- [hw/ip/mbx/dv/env/mbx_env_cfg.sv](hw/ip/mbx/dv/env/mbx_env_cfg.sv)
- [hw/ip/mbx/dv/env/mbx_env_cov.sv](hw/ip/mbx/dv/env/mbx_env_cov.sv)
- [hw/ip/mbx/dv/env/mbx_env_pkg.sv](hw/ip/mbx/dv/env/mbx_env_pkg.sv)
- [hw/ip/mbx/dv/env/mbx_scoreboard.sv](hw/ip/mbx/dv/env/mbx_scoreboard.sv)
- [hw/ip/mbx/dv/env/mbx_seq_item.sv](hw/ip/mbx/dv/env/mbx_seq_item.sv)
- [hw/ip/mbx/dv/env/mbx_virtual_sequencer.sv](hw/ip/mbx/dv/env/mbx_virtual_sequencer.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_async_msg_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_async_msg_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_base_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_base_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_common_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_common_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_doe_intr_msg_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_doe_intr_msg_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_imbx_oob_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_imbx_oob_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_reg_reset_val_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_reg_reset_val_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_smoke_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_smoke_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_stress_vseq.sv](hw/ip/mbx/dv/env/seq_lib/mbx_stress_vseq.sv)
- [hw/ip/mbx/dv/env/seq_lib/mbx_vseq_list.sv](hw/ip/mbx/dv/env/seq_lib/mbx_vseq_list.sv)
- [hw/ip/mbx/dv/mbx_sim_cfg.hjson](hw/ip/mbx/dv/mbx_sim_cfg.hjson)
- [hw/ip/mbx/dv/sva/mbx_bind.sv](hw/ip/mbx/dv/sva/mbx_bind.sv)
- [hw/ip/mbx/dv/sva/mbx_sva.core](hw/ip/mbx/dv/sva/mbx_sva.core)
- [hw/ip/mbx/dv/tb.sv](hw/ip/mbx/dv/tb.sv)
- [hw/ip/mbx/mbx.core](hw/ip/mbx/mbx.core)
- [hw/ip/mbx/rtl/mbx.sv](hw/ip/mbx/rtl/mbx.sv)
- [hw/ip/mbx/rtl/mbx_core_reg_top.sv](hw/ip/mbx/rtl/mbx_core_reg_top.sv)
- [hw/ip/mbx/rtl/mbx_fsm.sv](hw/ip/mbx/rtl/mbx_fsm.sv)
- [hw/ip/mbx/rtl/mbx_hostif.sv](hw/ip/mbx/rtl/mbx_hostif.sv)
- [hw/ip/mbx/rtl/mbx_imbx.sv](hw/ip/mbx/rtl/mbx_imbx.sv)
- [hw/ip/mbx/rtl/mbx_ombx.sv](hw/ip/mbx/rtl/mbx_ombx.sv)
- [hw/ip/mbx/rtl/mbx_reg_pkg.sv](hw/ip/mbx/rtl/mbx_reg_pkg.sv)
- [hw/ip/mbx/rtl/mbx_sramrwarb.sv](hw/ip/mbx/rtl/mbx_sramrwarb.sv)
- [hw/ip/mbx/rtl/mbx_sysif.sv](hw/ip/mbx/rtl/mbx_sysif.sv)

</details>



This page covers the DOE Mailbox (`mbx`) IP block: its purpose, internal sub-module structure, TL-UL interfaces, FSM, register map, interrupt/alert behavior, and verification environment. The `mbx` block implements the Data Object Exchange (DOE) mailbox mechanism that allows a SoC host to send requests to and receive responses from the OpenTitan Root of Trust (RoT). For details on how IP blocks are integrated into the chip top-level, see [Top-Level Generation with topgen.py](#3.1). For the RACL access control framework referenced below, see [Hardware IP Blocks](#3.2).

---

## Purpose

The DOE Mailbox provides a secure, DWORD-granular request/response channel between external SoC agents (CPU or execution engines) and OpenTitan firmware. It exposes two separate register interfaces connected over TL-UL:

- **Core interface** (`core_tl_d_i/o`): used by OpenTitan firmware to configure and monitor the mailbox [hw/ip/mbx/data/mbx.hjson:21-22]().
- **SoC interface** (`soc_tl_d_i/o`): used by the SoC requester to submit requests and read responses [hw/ip/mbx/data/mbx.hjson:24]().

Both directions use a private SRAM as intermediate storage, accessed through a third TL-UL **host port** (`sram_tl_h_i/o`) [hw/ip/mbx/rtl/mbx.sv:49-51]().

Sources: [hw/ip/mbx/data/mbx.hjson:1-25](), [hw/ip/mbx/rtl/mbx.sv:25-52]()

---

## Module Hierarchy

The top-level module is `mbx` in [hw/ip/mbx/rtl/mbx.sv](). It instantiates five sub-modules.

**Module instantiation and code-entity mapping**

```mermaid
graph TD
  mbx["mbx"]
  mbx --> u_hostif["mbx_hostif u_hostif"]
  mbx --> u_sysif["mbx_sysif u_sysif"]
  mbx --> u_imbx["mbx_imbx u_imbx"]
  mbx --> u_ombx["mbx_ombx u_ombx"]
  mbx --> u_sramrwarb["mbx_sramrwarb u_sramrwarb"]
  u_hostif --> u_regs_core["mbx_core_reg_top u_regs_core"]
  u_sysif --> u_regs_soc["mbx_soc_reg_top u_regs_soc"]
  u_imbx --> u_mbxfsm_imbx["mbx_fsm u_mbxfsm"]
  u_ombx --> u_mbxfsm_ombx["mbx_fsm u_mbxfsm"]
  u_sramrwarb --> u_sram_host_adapter["tlul_adapter_host u_sram_host_adapter"]
```

Sources: [hw/ip/mbx/rtl/mbx.sv:124-385](), [hw/ip/mbx/mbx.core:14-26]()

---

## Sub-Module Reference

| Sub-module | File | Role |
|---|---|---|
| `mbx_hostif` | `rtl/mbx_hostif.sv` | RoT-facing register interface, alerts, interrupts [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_sysif` | `rtl/mbx_sysif.sv` | SoC-facing register interface, DOE control/status, WDATA/RDATA windows [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_imbx` | `rtl/mbx_imbx.sv` | Inbound mailbox: accepts SoC writes, drives SRAM writes [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_ombx` | `rtl/mbx_ombx.sv` | Outbound mailbox: drives SRAM reads, serves SoC reads [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_sramrwarb` | `rtl/mbx_sramrwarb.sv` | Arbitrates SRAM TL-UL host port between imbx and ombx [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_fsm` | `rtl/mbx_fsm.sv` | Shared FSM; parameterised for inbound (`CfgOmbx=0`) or outbound (`CfgOmbx=1`) [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_core_reg_top` | `rtl/mbx_core_reg_top.sv` | Auto-generated register block for the core (RoT) interface [hw/ip/mbx/mbx.core:14-26]() |
| `mbx_soc_reg_top` | `rtl/mbx_soc_reg_top.sv` | Auto-generated register block for the SoC interface [hw/ip/mbx/mbx.core:14-26]() |

Sources: [hw/ip/mbx/mbx.core:14-26]()

---

## TL-UL Interfaces

The `mbx` module has three TL-UL ports:

**Interface connectivity mapping**

```mermaid
graph LR
  SoC["SoC_Host_CPU"]
  RoT["OpenTitan_Firmware"]
  SRAM["Private_SRAM"]

  SoC -- "soc_tl_d_i/o\n(device)" --> u_sysif["mbx_sysif"]
  RoT -- "core_tl_d_i/o\n(device)" --> u_hostif["mbx_hostif"]
  u_sramrwarb["mbx_sramrwarb"] -- "sram_tl_h_o/i\n(host)" --> SRAM
```

| Port | Direction | Connected To | Purpose |
|---|---|---|---|
| `core_tl_d_i/o` | Device | `mbx_hostif` → `mbx_core_reg_top` | RoT firmware registers [hw/ip/mbx/rtl/mbx.sv:44-45](), [hw/ip/mbx/data/mbx.hjson:22]() |
| `soc_tl_d_i/o` | Device | `mbx_sysif` → `mbx_soc_reg_top` | SoC control, WDATA/RDATA windows [hw/ip/mbx/rtl/mbx.sv:47-48](), [hw/ip/mbx/data/mbx.hjson:24]() |
| `sram_tl_h_i/o` | Host | `mbx_sramrwarb` → private SRAM | Inbound writes and outbound reads [hw/ip/mbx/rtl/mbx.sv:50-51]() |

Sources: [hw/ip/mbx/rtl/mbx.sv:44-52](), [hw/ip/mbx/data/mbx.hjson:21-25]()

---

## Top-Level Parameters

| Parameter | Default | Description |
|---|---|---|
| `CfgSramAddrWidth` | 32 | SRAM address bus width [hw/ip/mbx/rtl/mbx.sv:14]() |
| `CfgSramDataWidth` | 32 | SRAM data width (DWORD) [hw/ip/mbx/rtl/mbx.sv:15]() |
| `CfgObjectSizeWidth` | 11 | Width of outbound object size counter (max 1024 DWORDs) [hw/ip/mbx/rtl/mbx.sv:16]() |
| `DoeIrqSupport` | `1'b1` | Enables DOE interrupt capability straps [hw/ip/mbx/rtl/mbx.sv:17]() |
| `DoeAsyncMsgSupport` | `1'b1` | Enables DOE asynchronous message capability straps [hw/ip/mbx/rtl/mbx.sv:18]() |
| `EnableRacl` | `1'b0` | Enables RACL access control on both register banks [hw/ip/mbx/rtl/mbx.sv:19]() |
| `RaclErrorRsp` | `EnableRacl` | Returns a bus error on RACL violations [hw/ip/mbx/rtl/mbx.sv:20]() |
| `RaclPolicySelVecSoc` | `0` | Per-register RACL policy selectors for the SoC interface [hw/ip/mbx/rtl/mbx.sv:21]() |
| `RaclPolicySelWinSocWdata` | `0` | RACL policy for the WDATA window [hw/ip/mbx/rtl/mbx.sv:22]() |
| `RaclPolicySelWinSocRdata` | `0` | RACL policy for the RDATA window [hw/ip/mbx/rtl/mbx.sv:23]() |
| `RaclPolicySelVecCore` | `0` | Per-register RACL policy selectors for the core interface [hw/ip/mbx/rtl/mbx.sv:24]() |

Sources: [hw/ip/mbx/rtl/mbx.sv:10-24]()

---

## Register Map

### Core (RoT-Facing) Registers — `mbx_core_reg_top`

Address width: `CoreAw = 7`. Defined in `mbx_reg_pkg.sv` as `NumRegsCore = 17` [hw/ip/mbx/rtl/mbx_reg_pkg.sv:13-17].

| Offset | Name | SW Access | Description |
|---|---|---|---|
| `0x00` | `INTR_STATE` | RW1C | Interrupt state: `mbx_ready`, `mbx_abort`, `mbx_error` [hw/ip/mbx/rtl/mbx_reg_pkg.sv:209]() |
| `0x04` | `INTR_ENABLE` | RW | Interrupt enable mask [hw/ip/mbx/rtl/mbx_reg_pkg.sv:210]() |
| `0x08` | `INTR_TEST` | WO | Software-triggered interrupt test [hw/ip/mbx/rtl/mbx_reg_pkg.sv:211]() |
| `0x0C` | `ALERT_TEST` | WO | Software-triggered alert test [hw/ip/mbx/rtl/mbx_reg_pkg.sv:212]() |
| `0x10` | `CONTROL` | RW | `abort` (clear abort), `error` (set error), `sys_async_msg` [hw/ip/mbx/rtl/mbx_reg_pkg.sv:213]() |
| `0x14` | `STATUS` | RO | `busy`, `sys_intr_state`, `sys_intr_enable`, `sys_async_enable` (aliases) [hw/ip/mbx/rtl/mbx_reg_pkg.sv:214]() |
| `0x18` | `ADDRESS_RANGE_REGWEN` | RW0C | MuBi4 lock for base/limit registers; locks until reset [hw/ip/mbx/rtl/mbx_reg_pkg.sv:215]() |
| `0x1C` | `ADDRESS_RANGE_VALID` | RW | Set to mark base/limit registers as valid [hw/ip/mbx/rtl/mbx_reg_pkg.sv:216]() |
| `0x20` | `INBOUND_BASE_ADDRESS` | RW | Base address of inbound SRAM region [hw/ip/mbx/rtl/mbx_reg_pkg.sv:217]() |
| `0x24` | `INBOUND_LIMIT_ADDRESS` | RW | Inclusive end address of inbound SRAM region [hw/ip/mbx/rtl/mbx_reg_pkg.sv:218]() |
| `0x28` | `INBOUND_WRITE_PTR` | RO | Hardware-updated write pointer for inbound data [hw/ip/mbx/rtl/mbx_reg_pkg.sv:219]() |
| `0x2C` | `OUTBOUND_BASE_ADDRESS` | RW | Base address of outbound SRAM region [hw/ip/mbx/rtl/mbx_reg_pkg.sv:220]() |
| `0x30` | `OUTBOUND_LIMIT_ADDRESS` | RW | Inclusive end address of outbound SRAM region [hw/ip/mbx/rtl/mbx_reg_pkg.sv:221]() |
| `0x34` | `OUTBOUND_READ_PTR` | RO | Hardware-updated read pointer for outbound data [hw/ip/mbx/rtl/mbx_reg_pkg.sv:222]() |
| `0x38` | `OUTBOUND_OBJECT_SIZE` | RW | Number of DWORDs in the outbound response object [hw/ip/mbx/rtl/mbx_reg_pkg.sv:223]() |
| `0x3C` | `DOE_INTR_MSG_ADDR` | RO | Read-only alias of SoC's `SOC_DOE_INTR_MSG_ADDR` [hw/ip/mbx/data/mbx.hjson:330-340]() |
| `0x40` | `DOE_INTR_MSG_DATA` | RO | Read-only alias of SoC's `SOC_DOE_INTR_MSG_DATA` [hw/ip/mbx/data/mbx.hjson:341-355]() |

Sources: [hw/ip/mbx/rtl/mbx_reg_pkg.sv:208-225](), [hw/ip/mbx/data/mbx.hjson:104-355]()

### SoC-Facing Registers — `mbx_soc_reg_top`

Address width: `SocAw = 5`. Defined in `mbx_reg_pkg.sv` as `NumRegsSoc = 4` [hw/ip/mbx/rtl/mbx_reg_pkg.sv:14-18].

| Offset | Name | SW Access | Description |
|---|---|---|---|
| `0x08` | `SOC_CONTROL` | RW | `abort`, `doe_intr_en`, `doe_async_msg_en`, `go` [hw/ip/mbx/data/mbx.hjson:356-395]() |
| `0x0C` | `SOC_STATUS` | RO/RW1C | `busy`, `doe_intr_status`, `error`, `doe_async_msg_status`, `ready` [hw/ip/mbx/data/mbx.hjson:396-440]() |
| `0x10` | `WDATA` (window) | WO | Write data register; each write adds one DWORD to inbound object [hw/ip/mbx/data/mbx.hjson:441-455]() |
| `0x14` | `RDATA` (window) | RW | Read data register; read returns next DWORD; write ACKs read [hw/ip/mbx/data/mbx.hjson:456-475]() |
| `0x18` | `SOC_DOE_INTR_MSG_ADDR` | RW | Interrupt message target address [hw/ip/mbx/data/mbx.hjson:476-490]() |
| `0x1C` | `SOC_DOE_INTR_MSG_DATA` | RW | Interrupt message data [hw/ip/mbx/data/mbx.hjson:491-506]() |

Sources: [hw/ip/mbx/data/mbx.hjson:356-506](), [hw/ip/mbx/rtl/mbx_sysif.sv:91-138]()

---

## FSM — `mbx_fsm`

A single parameterized FSM module (`mbx_fsm`) is used twice — once for the inbound mailbox (`CfgOmbx=0`) and once for the outbound mailbox (`CfgOmbx=1`) [hw/ip/mbx/rtl/mbx_imbx.sv:153-154](), [hw/ip/mbx/rtl/mbx_fsm.sv:7-8]().

**FSM state transition diagram**

```mermaid
stateDiagram-v2
  [*] --> MbxIdle
  MbxIdle --> MbxWrite : "range_valid & writer_write_valid"
  MbxIdle --> MbxRead : "range_valid & writer_close_mbx"
  MbxIdle --> MbxError : "mbx_error_set"
  MbxIdle --> MbxSysAbortHost : "sysif_control_abort_set"
  MbxWrite --> MbxWaitFinalWord : "writer_close_mbx & ~writer_last_word_written"
  MbxWrite --> MbxRead : "writer_close_mbx & writer_last_word_written"
  MbxWrite --> MbxError : "mbx_error_set"
  MbxWrite --> MbxSysAbortHost : "sysif_control_abort_set"
  MbxWaitFinalWord --> MbxRead : "writer_last_word_written"
  MbxWaitFinalWord --> MbxError : "mbx_error_set"
  MbxWaitFinalWord --> MbxSysAbortHost : "sysif_control_abort_set"
  MbxRead --> MbxIdle : "sys_read_all"
  MbxRead --> MbxError : "mbx_error_set"
  MbxRead --> MbxSysAbortHost : "sysif_control_abort_set"
  MbxError --> MbxSysAbortHost : "sysif_control_abort_set"
  MbxSysAbortHost --> MbxIdle : "hostif_abort_ack"
```

Sources: [hw/ip/mbx/rtl/mbx_fsm.sv:32-176]()

---

## Data Flow

### Inbound Transfer (SoC → RoT)

1. SoC writes DWORDs sequentially to `WDATA` window [hw/ip/mbx/rtl/mbx_sysif.sv:59-60]().
2. `mbx_imbx` asserts `hostif_sram_write_req_o` with current `sram_write_ptr_q` [hw/ip/mbx/rtl/mbx_imbx.sv:51-76]().
3. `mbx_sramrwarb` arbitrates SRAM host port and forwards via `u_sram_host_adapter` [hw/ip/mbx/rtl/mbx_sramrwarb.sv:99-125]().
4. On `SOC_CONTROL.go`, the FSM transitions to `MbxRead` and asserts `intr_mbx_ready_o` [hw/ip/mbx/rtl/mbx_fsm.sv:67](), [hw/ip/mbx/rtl/mbx_hostif.sv:131-142]().

Sources: [hw/ip/mbx/rtl/mbx_imbx.sv:1-211](), [hw/ip/mbx/rtl/mbx_sysif.sv:59-67](), [hw/ip/mbx/rtl/mbx_sramrwarb.sv:42-97]()

### Outbound Transfer (RoT → SoC)

1. RoT writes response data to outbound SRAM region and sets `OUTBOUND_OBJECT_SIZE` [hw/ip/mbx/rtl/mbx_ombx.sv:187-245]().
2. `mbx_ombx` initiates SRAM read requests [hw/ip/mbx/rtl/mbx_ombx.sv:60-75]().
3. FSM enters `MbxRead`, setting `SOC_STATUS.ready` and `doe_intr_o` [hw/ip/mbx/rtl/mbx_ombx.sv:108-115](), [hw/ip/mbx/rtl/mbx_sysif.sv:114-122]().
4. SoC reads `RDATA` until all words are consumed, returning FSM to `MbxIdle` [hw/ip/mbx/rtl/mbx_ombx.sv:112-114]().

Sources: [hw/ip/mbx/rtl/mbx_ombx.sv:1-317](), [hw/ip/mbx/rtl/mbx_sysif.sv:192-224]()

---

## SRAM Arbiter — `mbx_sramrwarb`

`mbx_sramrwarb` arbitrates between inbound (write) and outbound (read) requests on the single SRAM TL-UL host port [hw/ip/mbx/rtl/mbx_sramrwarb.sv:7-36](). Read requests take priority over writes [hw/ip/mbx/rtl/mbx_sramrwarb.sv:42-49](). Up to `LCFG_MAX_REQS = 4` outstanding requests are tracked [hw/ip/mbx/rtl/mbx_sramrwarb.sv:39-97]().

Sources: [hw/ip/mbx/rtl/mbx_sramrwarb.sv:1-141]()

---

## Interrupts and Alerts

Three interrupts are driven from `mbx_hostif`: `intr_mbx_ready_o`, `intr_mbx_abort_o`, `intr_mbx_error_o` [hw/ip/mbx/rtl/mbx.sv:29-31](). Protocol straps include `doe_intr_o` and `doe_async_msg_support_o` [hw/ip/mbx/rtl/mbx.sv:33-36]().

Two alerts (`fatal_fault`, `recov_fault`) are supported via `prim_alert_sender` [hw/ip/mbx/rtl/mbx_hostif.sv:92-107]().

Sources: [hw/ip/mbx/rtl/mbx_hostif.sv:80-142](), [hw/ip/mbx/data/mbx.hjson:76-94]()

---

## Verification (DV) Environment

The IP-level verification environment for `mbx` is structured around UVM and CIP base classes [hw/ip/mbx/dv/env/seq_lib/mbx_base_vseq.sv:19-24]().

- **`mbx_env_cfg`**: Configures RAL models (`mbx_core_reg_block`, `mbx_soc_reg_block`) and the SRAM device agent `m_tl_agent_sram_cfg` [hw/ip/mbx/dv/env/mbx_env_cfg.sv:5-56]().
- **`mbx_base_vseq`**: Implements basic stimulus generation alternating requests, responses, and fault injections (SOC aborts, core errors, panics) [hw/ip/mbx/dv/env/seq_lib/mbx_base_vseq.sv:6-68]().
- **`mbx_scoreboard`**: Monitors transactions across core, SoC, and SRAM TL-UL channels to verify mailbox state consistency [hw/ip/mbx/dv/env/mbx_scoreboard.sv:5-48]().

Sources: [hw/ip/mbx/dv/env/mbx_env_cfg.sv:1-69](), [hw/ip/mbx/dv/env/seq_lib/mbx_base_vseq.sv:1-170](), [hw/ip/mbx/dv/env/mbx_scoreboard.sv:1-48]()

---

# Page: I2C and I3C Controllers

# I2C and I3C Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/i3c/README.md](hw/ip/i3c/README.md)
- [hw/ip/i3c/data/i3c.hjson](hw/ip/i3c/data/i3c.hjson)
- [hw/ip/i3c/doc/design_parameters.md](hw/ip/i3c/doc/design_parameters.md)
- [hw/ip/i3c/doc/implementation_status.md](hw/ip/i3c/doc/implementation_status.md)
- [hw/ip/i3c/doc/integration_notes.md](hw/ip/i3c/doc/integration_notes.md)
- [hw/ip/i3c/doc/interfaces.md](hw/ip/i3c/doc/interfaces.md)
- [hw/ip/i3c/doc/programmers_guide.md](hw/ip/i3c/doc/programmers_guide.md)
- [hw/ip/i3c/doc/registers.md](hw/ip/i3c/doc/registers.md)
- [hw/ip/i3c/doc/theory_of_operation.md](hw/ip/i3c/doc/theory_of_operation.md)
- [hw/ip/i3c/doc/tti.md](hw/ip/i3c/doc/tti.md)
- [hw/ip/i3c/lint/i3c.waiver](hw/ip/i3c/lint/i3c.waiver)
- [hw/ip/i3c/rtl/i3c_async_event_pkg.sv](hw/ip/i3c/rtl/i3c_async_event_pkg.sv)
- [hw/ip/i3c/rtl/i3c_buffer.sv](hw/ip/i3c/rtl/i3c_buffer.sv)
- [hw/ip/i3c/rtl/i3c_cmd_decode.sv](hw/ip/i3c/rtl/i3c_cmd_decode.sv)
- [hw/ip/i3c/rtl/i3c_consts_pkg.sv](hw/ip/i3c/rtl/i3c_consts_pkg.sv)
- [hw/ip/i3c/rtl/i3c_controller_ccc.sv](hw/ip/i3c/rtl/i3c_controller_ccc.sv)
- [hw/ip/i3c/rtl/i3c_controller_fsm.sv](hw/ip/i3c/rtl/i3c_controller_fsm.sv)
- [hw/ip/i3c/rtl/i3c_controller_pkg.sv](hw/ip/i3c/rtl/i3c_controller_pkg.sv)
- [hw/ip/i3c/rtl/i3c_controller_state.sv](hw/ip/i3c/rtl/i3c_controller_state.sv)
- [hw/ip/i3c/rtl/i3c_controller_trx.sv](hw/ip/i3c/rtl/i3c_controller_trx.sv)
- [hw/ip/i3c/rtl/i3c_core.sv](hw/ip/i3c/rtl/i3c_core.sv)
- [hw/ip/i3c/rtl/i3c_ctrl_ccc_pkg.sv](hw/ip/i3c/rtl/i3c_ctrl_ccc_pkg.sv)
- [hw/ip/i3c/rtl/i3c_ctrl_req_gen.sv](hw/ip/i3c/rtl/i3c_ctrl_req_gen.sv)
- [hw/ip/i3c/rtl/i3c_fifo_pkg.sv](hw/ip/i3c/rtl/i3c_fifo_pkg.sv)
- [hw/ip/i3c/rtl/i3c_input_buffers.sv](hw/ip/i3c/rtl/i3c_input_buffers.sv)
- [hw/ip/i3c/rtl/i3c_pkg.sv](hw/ip/i3c/rtl/i3c_pkg.sv)
- [hw/ip/i3c/rtl/i3c_reg_pkg.sv](hw/ip/i3c/rtl/i3c_reg_pkg.sv)
- [hw/ip/i3c/rtl/i3c_reg_top.sv](hw/ip/i3c/rtl/i3c_reg_top.sv)
- [hw/ip/i3c/rtl/i3c_targ_async_events.sv](hw/ip/i3c/rtl/i3c_targ_async_events.sv)
- [hw/ip/i3c/rtl/i3c_targ_ccc_pkg.sv](hw/ip/i3c/rtl/i3c_targ_ccc_pkg.sv)
- [hw/ip/i3c/rtl/i3c_target.sv](hw/ip/i3c/rtl/i3c_target.sv)
- [hw/ip/i3c/rtl/i3c_target_ccc.sv](hw/ip/i3c/rtl/i3c_target_ccc.sv)
- [hw/ip/i3c/rtl/i3c_target_fsm.sv](hw/ip/i3c/rtl/i3c_target_fsm.sv)
- [hw/ip/i3c/rtl/i3c_target_pkg.sv](hw/ip/i3c/rtl/i3c_target_pkg.sv)
- [hw/ip/i3c/rtl/i3c_target_trx.sv](hw/ip/i3c/rtl/i3c_target_trx.sv)

</details>



## Purpose and Scope

This page documents two related hardware IP blocks in OpenTitan: the established **I2C Controller/Target** (`hw/ip/i2c/`) and the newer **MIPI I3C Controller/Target** (`hw/ip/i3c/`). 

It covers the RTL module structures, controller and target operating modes, FIFO and message buffer architectures, bus arbitration, clock stretching, timing parameter configuration, Common Command Code (CCC) handling, asynchronous events, the target reset detector, and their respective register and interrupt interfaces.

For DMA-assisted transfers using triggers, see [3.2.1](). For host-side test transport implementations (e.g., HyperDebug), see [6.2](). For verification environments, see [3.4.2]().

---

## Part 1: I2C Controller (`hw/ip/i2c/`)

### Protocol Support & Features

The I2C IP implements the I2C specification rev. 6 and supports:
- **Speed Modes**: Standard (100 kbaud), Fast (400 kbaud), Fast-mode Plus (1 Mbaud).
- **Address Space**: 7-bit target addresses with mask-based matching.
- **Functional Modes**: Controller, Target, or both simultaneously.
- **Clock Stretching**: Detection in controller mode; automatic generation in target mode.
- **Multi-Controller**: Clock synchronization and bus arbitration.
- **SMBus Compatibility**: Bus timeout (`tTIMEOUT`), cumulative stretch timeout, ACK Control Mode.

Sources: [hw/ip/i2c/data/i2c.hjson:1-30](), [hw/ip/i2c/README.md:15-46]()

### I2C RTL Module Hierarchy

```mermaid
graph TD
  ipkg["i2c_pkg\nrtl/i2c_pkg.sv"]
  rpkg["i2c_reg_pkg\nrtl/i2c_reg_pkg.sv"]
  top["i2c\nrtl/i2c.sv"]
  reg["i2c_reg_top\nrtl/i2c_reg_top.sv"]
  core["i2c_core\nrtl/i2c_core.sv"]
  mon["i2c_bus_monitor\nrtl/i2c_bus_monitor.sv"]
  cfsm["i2c_controller_fsm\nrtl/i2c_controller_fsm.sv"]
  tfsm["i2c_target_fsm\nrtl/i2c_target_fsm.sv"]
  fifos["i2c_fifos\nrtl/i2c_fifos.sv"]
  sram["i2c_fifo_sync_sram_adapter\nrtl/i2c_fifo_sync_sram_adapter.sv"]

  top --> reg
  top --> core
  reg -.->|"imports"| rpkg
  core -.->|"imports"| ipkg
  core --> mon
  core --> cfsm
  core --> tfsm
  core --> fifos
  fifos --> sram
```

Sources: [hw/ip/i2c/i2c.core:7-27](), [hw/ip/i2c/rtl/i2c.sv:1-60](), [hw/ip/i2c/rtl/i2c_core.sv:1-50]()

### I2C FIFO Architecture

| FIFO | Width (bits) | Default Depth | Direction | Software Access |
|------|-------------|---------------|-----------|-----------------|
| FMT FIFO | 13 | 64 | SW → Controller FSM | Write via `FDATA` register |
| RX FIFO | 8 | 64 | Controller FSM → SW | Read via `RDATA` register |
| TX FIFO | 8 | 64 | SW → Target FSM | Write via `TXDATA` register |
| ACQ FIFO | 11 | 268 | Target FSM → SW | Read via `ACQDATA` register |

Sources: [hw/ip/i2c/rtl/i2c_pkg.sv:40-51](), [hw/ip/i2c/rtl/i2c_reg_pkg.sv:9-12]()

---

## Part 2: MIPI I3C Controller and Target (`hw/ip/i3c/`)

### Overview and Protocol Support

The I3C IP block (`hw/ip/i3c/`) implements the MIPI Alliance Improved Inter-Integrated Chip (I3C) protocol, providing both Controller- and Target-side functionality. The Controller side implements both the Transaction Command Response Interface (TCRI) and Host Controller Interface (HCI). The Target side implements a bespoke Target Transaction Interface (TTI) supporting up to four Virtual Targets.

Supported bus modes include:
- **Single Data Rate (SDR)**: Broadly similar to I2C signaling (Start, Repeated Start, Stop), transferring 8 data bits and a T-bit in 9 SCL cycles.
- **Double Data Rate (HDR-DDR)**: Transfers data on both edges of SCL, employing parity and checksum error detection (16 data bits, preamble, and parity in 10 SCL cycles).

Sources: [hw/ip/i3c/data/i3c.hjson:8-13](), [hw/ip/i3c/doc/theory_of_operation.md:20-29]()

### I3C RTL Module Hierarchy

```mermaid
graph TD
  corepkg["i3c_pkg\nrtl/i3c_pkg.sv"]
  rpkg["i3c_reg_pkg\nrtl/i3c_reg_pkg.sv"]
  top["i3c\nrtl/i3c.sv"]
  reg["i3c_reg_top\nrtl/i3c_reg_top.sv"]
  i3ccore["i3c_core\nrtl/i3c_core.sv"]
  cfsm["i3c_controller_fsm\nrtl/i3c_controller_fsm.sv"]
  ctrx["i3c_controller_trx\nrtl/i3c_controller_trx.sv"]
  tfsm["i3c_target_fsm\nrtl/i3c_target_fsm.sv"]
  ttrx["i3c_target_trx\nrtl/i3c_target_trx.sv"]
  rstd["i3c_reset_detector\nrtl/i3c_reset_detector.sv"]

  top --> reg
  top --> i3ccore
  reg -.->|"imports"| rpkg
  i3ccore -.->|"imports"| corepkg
  i3ccore --> cfsm
  i3ccore --> ctrx
  i3ccore --> tfsm
  i3ccore --> ttrx
  i3ccore --> rstd
```

Sources: [hw/ip/i3c/rtl/i3c_core.sv:16-143](), [hw/ip/i3c/rtl/i3c_controller_fsm.sv:8-28](), [hw/ip/i3c/rtl/i3c_target_fsm.sv:8-24]()

### Clocking and Message Buffer

The I3C design operates predominantly on a 50 MHz IP clock (`clk_i`), but parts of the Target transceiver operate directly on the Controller-supplied `SCL` clock to meet tight protocol turnaround times without excessive oversampling [hw/ip/i3c/doc/theory_of_operation.md:50-58](). 

Cross-domain data transfers between SCL and IP domains utilize a toggle handshake mechanism (`i3c_sync_data`) rather than traditional valid/ready FIFOs [hw/ip/i3c/doc/theory_of_operation.md:59-61]().

The shared internal memory implements separate logically-partitioned FIFOs/buffers for Controller TX/RX, Command/Response queues, In-Band Interrupts (IBI), and TTI descriptors [hw/ip/i3c/doc/theory_of_operation.md:39-44]().

Sources: [hw/ip/i3c/doc/theory_of_operation.md:39-65]()

### I3C Controller Submodules

- **`i3c_controller_fsm.sv`**: Manages Command and Response queues, command parsing, Device Address Table (DAT), Device Characteristics Table (DCT) access, and bus state machine transitions.
- **`i3c_controller_trx.sv`**: SCL-driving transmitter/receiver supporting SDR, HDR-DDR, start/stop/repeated start generation, and half-cycle SCL high extensions (`HalfCycleScl`) [hw/ip/i3c/rtl/i3c_controller_trx.sv:9-20]().

Sources: [hw/ip/i3c/rtl/i3c_controller_fsm.sv:8-28](), [hw/ip/i3c/rtl/i3c_controller_trx.sv:9-21]()

### I3C Target Submodules

- **`i3c_target.sv` / `i3c_target_fsm.sv`**: Manages Virtual Targets, Dynamic Address Assignment (DAA), Max Write/Read Length (MWL/MRL), Group Addresses, Common Command Code (CCC) execution, and In-Band Interrupt (IBI) generation [hw/ip/i3c/rtl/i3c_target_fsm.sv:5-75]().
- **`i3c_target_trx.sv`**: Reactive SCL/SDA transceiver sampling incoming data on SCL edges and transmitting private reads or CCC responses [hw/ip/i3c/rtl/i3c_target_trx.sv:5-22]().
- **`i3c_reset_detector.sv`**: Placed in an Always-On (AON) power domain (secondary partition) to detect the Target Reset Pattern and wake up the core [hw/ip/i3c/data/i3c.hjson:30-46]().

Sources: [hw/ip/i3c/rtl/i3c_target.sv:9-21](), [hw/ip/i3c/rtl/i3c_target_fsm.sv:8-24](), [hw/ip/i3c/rtl/i3c_target_trx.sv:24-34]()

---

## Register and Interrupt Summary

### I3C Register Summary (Selected)

| Register | Offset | Description |
|----------|--------|-------------|
| `INTR_STATE` / `INTR_ENABLE` | `0x0`–`0x4` | Global HCI and Target interrupt states |
| `CTRL_STATUS` | `0x14` | Controller-side Status register |
| `TARG_CONTROL` | `0x1c` | Target Control register |
| `TARG_STATUS` | `0x20` | Target-side Status register |
| `RESET_DET_CTRL` / `STATUS` | `0x2c`–`0x30` | Target Reset Detector control and status |
| `CTRL_TIME_SP` / `OD` / `PP` / `SDR0`–`4` | `0x34`–`0x50` | Controller timing parameter configuration |
| `BUFFER_CTRL` / `STATUS` | `0x6c`–`0x70` | Buffer control and status |

Sources: [hw/ip/i3c/doc/registers.md:6-45]()

### Interrupts
- `hci`: Global HCI interrupt, asserted when any HCI interrupt source is pending [hw/ip/i3c/data/i3c.hjson:76-82]().
- `targ`: Global Target interrupt, asserted when any Target interrupt source is pending [hw/ip/i3c/data/i3c.hjson:83-89]().

Sources: [hw/ip/i3c/data/i3c.hjson:76-89]()

---

## Security Features

Both controllers incorporate:
- **TL-UL Integrity Checking**: Incoming requests are checked via `tlul_cmd_intg_chk` and register write enable checkers (`prim_reg_we_check`) to prevent fault injection [hw/ip/i3c/rtl/i3c_reg_top.sv:71-87]().
- **RACL (Register Access Control Lists)**: Gated register access policies managed via `racl_policies_i` and `racl_error_o` [hw/ip/i3c/rtl/i3c_reg_top.sv:37-40]().

Sources: [hw/ip/i3c/rtl/i3c_reg_top.sv:37-100]()

---

# Page: RISC-V Debug Module (RV_DM)

# RISC-V Debug Module (RV_DM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/jtag_dmi_agent/jtag_dmi_monitor.sv](hw/dv/sv/jtag_dmi_agent/jtag_dmi_monitor.sv)
- [hw/ip/lc_ctrl/dv/env/lc_ctrl_scoreboard.sv](hw/ip/lc_ctrl/dv/env/lc_ctrl_scoreboard.sv)
- [hw/ip/rv_dm/README.md](hw/ip/rv_dm/README.md)
- [hw/ip/rv_dm/data/rv_dm.hjson](hw/ip/rv_dm/data/rv_dm.hjson)
- [hw/ip/rv_dm/doc/checklist.md](hw/ip/rv_dm/doc/checklist.md)
- [hw/ip/rv_dm/doc/interfaces.md](hw/ip/rv_dm/doc/interfaces.md)
- [hw/ip/rv_dm/doc/registers.md](hw/ip/rv_dm/doc/registers.md)
- [hw/ip/rv_dm/dv/cov/rv_dm_cov_excl.el](hw/ip/rv_dm/dv/cov/rv_dm_cov_excl.el)
- [hw/ip/rv_dm/dv/env/rv_dm_env.sv](hw/ip/rv_dm/dv/env/rv_dm_env.sv)
- [hw/ip/rv_dm/dv/env/rv_dm_env_pkg.sv](hw/ip/rv_dm/dv/env/rv_dm_env_pkg.sv)
- [hw/ip/rv_dm/dv/env/rv_dm_if.sv](hw/ip/rv_dm/dv/env/rv_dm_if.sv)
- [hw/ip/rv_dm/dv/env/rv_dm_scoreboard.sv](hw/ip/rv_dm/dv/env/rv_dm_scoreboard.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_abstractcmd_status_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_abstractcmd_status_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_base_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_base_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_busy_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_busy_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_exception_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_exception_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_halt_resume_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_halt_resume_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_not_supported_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_not_supported_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_common_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_common_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_dataaddr_rw_access_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_dataaddr_rw_access_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_debug_disabled_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_debug_disabled_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_halt_resume_whereto_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_halt_resume_whereto_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_hart_unavail_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_hart_unavail_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dmi_debug_disabled_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dmi_debug_disabled_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dmi_dm_inactive_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dmi_dm_inactive_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dtm_hard_reset_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dtm_hard_reset_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dtm_idle_hint_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_jtag_dtm_idle_hint_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_mem_tl_access_halted_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_mem_tl_access_halted_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_mem_tl_access_resuming_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_mem_tl_access_resuming_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_ndmreset_req_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_ndmreset_req_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_sba_debug_disabled_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_sba_debug_disabled_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_smoke_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_smoke_vseq.sv)
- [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_stress_all_vseq.sv](hw/ip/rv_dm/dv/env/seq_lib/rv_dm_stress_all_vseq.sv)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_agent.core](hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_agent.core)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_agent.svh](hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_agent.svh)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_driver.svh](hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_driver.svh)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_if.sv](hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_if.sv)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_seq_item.svh](hw/ip/rv_dm/dv/rv_dm_mode_agent/rv_dm_mode_seq_item.svh)
- [hw/ip/rv_dm/dv/rv_dm_mode_agent/seq/rv_dm_mode_seq.svh](hw/ip/rv_dm/dv/rv_dm_mode_agent/seq/rv_dm_mode_seq.svh)
- [hw/ip/rv_dm/dv/sva/rv_dm_bind.sv](hw/ip/rv_dm/dv/sva/rv_dm_bind.sv)
- [hw/ip/rv_dm/dv/sva/rv_dm_enable_checker.sv](hw/ip/rv_dm/dv/sva/rv_dm_enable_checker.sv)
- [hw/ip/rv_dm/dv/tb.sv](hw/ip/rv_dm/dv/tb.sv)
- [hw/ip/rv_dm/lint/rv_dm.waiver](hw/ip/rv_dm/lint/rv_dm.waiver)
- [hw/ip/rv_dm/rtl/rv_dm.sv](hw/ip/rv_dm/rtl/rv_dm.sv)
- [hw/ip/rv_dm/rtl/rv_dm_dbg_reg_top.sv](hw/ip/rv_dm/rtl/rv_dm_dbg_reg_top.sv)
- [hw/ip/rv_dm/rtl/rv_dm_reg_pkg.sv](hw/ip/rv_dm/rtl/rv_dm_reg_pkg.sv)
- [hw/ip/rv_dm/rtl/rv_dm_regs_reg_top.sv](hw/ip/rv_dm/rtl/rv_dm_regs_reg_top.sv)
- [hw/ip/rv_dm/rv_dm.core](hw/ip/rv_dm/rv_dm.core)
- [hw/ip/tlul/generic_dv/tests/xbar_error_test.sv](hw/ip/tlul/generic_dv/tests/xbar_error_test.sv)
- [hw/ip/tlul/rtl/tlul_assert.sv](hw/ip/tlul/rtl/tlul_assert.sv)
- [hw/ip_templates/alert_handler/dv/env/alert_handler_scoreboard.sv.tpl](hw/ip_templates/alert_handler/dv/env/alert_handler_scoreboard.sv.tpl)
- [hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_scoreboard.sv](hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_scoreboard.sv)
- [hw/top_darjeeling/ip_autogen/alert_handler/dv/env/alert_handler_scoreboard.sv](hw/top_darjeeling/ip_autogen/alert_handler/dv/env/alert_handler_scoreboard.sv)
- [hw/top_earlgrey/ip_autogen/alert_handler/dv/env/alert_handler_scoreboard.sv](hw/top_earlgrey/ip_autogen/alert_handler/dv/env/alert_handler_scoreboard.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_scoreboard.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_scoreboard.sv)

</details>



## Purpose and Scope

This page covers the `rv_dm` IP block: the RISC-V Debug Module used in OpenTitan to provide debug access to the Ibex core and attached bus peripherals. It documents the RTL structure, lifecycle-gated enablement logic, System Bus Access (SBA), the register interface, NDM reset tracking, and the UVM verification environment.

The `rv_dm` block wraps the [PULP riscv-dbg](https://github.com/pulp-platform/riscv-dbg) `dm_top` module, adapting it to OpenTitan's TL-UL interconnect and lifecycle control signals. For background on lifecycle states that gate debug access, see the Device Lifecycle Management page ([5.3]()). For chip-level integration context, see the Top-Level Generation page ([3.1]()).

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:5-90](), [hw/ip/rv_dm/data/rv_dm.hjson:4-12](), [hw/ip/rv_dm/doc/interfaces.md:1-4]()

---

## Architecture Overview

`rv_dm` acts as a bridge between the external debug interface (JTAG TAP or a TL-UL-based DMI) and the Ibex core plus the TL-UL system bus. All debug traffic—both to the core and outward to bus-attached memory—passes through lifecycle-controlled TL-UL gates.

```mermaid
graph TD
    subgraph "External_Debug_Interface"
        JTAG["jtag_i / jtag_o"]
        DMI["dbg_tl_d (TL-UL DMI)"]
    end

    subgraph "hw/ip/rv_dm/rtl/rv_dm.sv"
        TAP["dmi_jtag (JTAG TAP)"]
        DMIGATE["rv_dm_dmi_gate"]
        DMTOP["dm_top (PULP Debug Module)"]
        SBATGATE["tlul_lc_gate (SBA)"]
        ROMGATE["tlul_lc_gate (ROM/MEM)"]
        REGS["rv_dm_regs_reg_top (CSRs)"]
    end

    subgraph "Lifecycle_Control"
        LCDEBUG["lc_hw_debug_en_i"]
        LCDFT["lc_dft_en_i"]
        PMDEBUG["pinmux_hw_debug_en_i"]
        OTP["otp_dis_rv_dm_late_debug_i"]
        LATECSR["LATE_DEBUG_ENABLE CSR"]
    end

    subgraph "System_Connections"
        CPU["Ibex Core (debug_req_o)"]
        SYSBUS["sba_tl_h (TL-UL System Bus)"]
        MEMTL["mem_tl_d (Debug Memory)"]
        REGSTL["regs_tl_d (Regs TL-UL)"]
    end

    JTAG --> TAP
    DMI --> DMIGATE
    TAP -->|"DMI req/rsp"| DMTOP
    DMIGATE -->|"DMI req/rsp"| DMTOP
    DMTOP --> SBATGATE --> SYSBUS
    DMTOP --> CPU
    MEMTL --> ROMGATE --> DMTOP
    REGS --> LATECSR
    LCDEBUG --> DMTOP
    LCDFT --> DMTOP
    PMDEBUG --> TAP
    OTP --> DMTOP
    LATECSR --> DMTOP
    REGSTL --> REGS
```

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:5-90](), [hw/ip/rv_dm/data/rv_dm.hjson:4-120]()

---

## Key Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `IdcodeValue` | `logic [31:0]` | `32'h0000_0001` | RISC-V debug module JTAG ID code |
| `UseDmiInterface` | `bit` | `0` | When 1, a TLUL-based DMI interface is used. When 0, a JTAG TAP is used. |
| `CheriotSupport` | `bit` | `0` | When 1, cheriot_ena can select CHERIoT mode. When 0, CHERIoT logic is removed. |
| `SecVolatileRawUnlockEn` | `bit` | `1'b0` | Disable (0) or enable (1) volatile RAW UNLOCK capability (test chips only) |
| `TlulHostUserRsvdBits` | `logic[...]` | `'0` | TLUL user bits sent on outgoing transfers |
| `NrHarts` | `int` | `1` | Number of hardware threads in the system |

Sources: [hw/ip/rv_dm/data/rv_dm.hjson:50-97](), [hw/ip/rv_dm/rtl/rv_dm.sv:17-28]()

---

## Lifecycle-Gated Debug Enablement

Debug access is gated by a combination of lifecycle signals, OTP configuration, and a software-writable CSR. The gating logic implements a "late debug enable" policy for the DEV lifecycle state.

### Enable Logic

The core gating logic computes `lc_hw_debug_en_gated` based on the lifecycle state and late debug configuration. This determines if the Debug Module is functionally active.

| Lifecycle State | `otp_dis_rv_dm_late_debug` | `LATE_DEBUG_ENABLE` CSR | Result |
|---|---|---|---|
| TEST_UNLOCKED\*, RMA | any | any | Debug **always enabled** (via `lc_dft_en`) |
| DEV | `MuBi8True` | any | Debug **always enabled** (via `lc_hw_debug_en`) |
| DEV | `MuBi8False` (or invalid) | `MuBi32True` | Debug **conditionally enabled** |
| DEV | `MuBi8False` (or invalid) | other | Debug **disabled** |
| TEST_LOCKED\*, PROD\*, invalid | any | any | Debug **always disabled** |

### Signal Routing

Two separate enable paths exist:
- **Bus-side** (`lc_hw_debug_en_gated`): Gates `dm_top`, SBA TL gate, ROM/MEM TL gate, `debug_req_o`, and the `en_ifetch` signal.
- **TAP-side** (`pinmux_hw_debug_en_i`): Gates the JTAG input/output mux and the `dmi_en` signal. This is a **latched** copy from pinmux, kept stable during NDM reset so debug sessions survive system reset.

```mermaid
flowchart LR
    A["lc_hw_debug_en_i"] -->|"prim_lc_sync"| B["lc_hw_debug_en"]
    C["lc_dft_en_i"] -->|"prim_lc_sync"| D["lc_dft_en"]
    E["otp_dis_rv_dm_late_debug_i"] -->|"prim_mubi8_sync"| F["otp_dis_rv_dm_late_debug"]
    G["LATE_DEBUG_ENABLE CSR"] -->|"prim_mubi32_sync"| H["late_debug_enable"]
    B --> MUX["gen_mubi_mux"]
    D --> MUX
    F --> MUX
    H --> MUX
    MUX --> I["lc_hw_debug_en_gated"]
    I -->|"NDM latch"| J["lc_hw_debug_en_gated_ndm"]
    J -->|"LcEnSba"| K["tlul_lc_gate_sba"]
    J -->|"LcEnRom"| L["tlul_lc_gate_rom"]
    J -->|"LcEnDebugReq"| M["debug_req_o gate"]
    J -->|"LcEnResetReq"| N["ndmreset_req gate"]
    P["pinmux_hw_debug_en_i"] -->|"prim_lc_sync"| Q["pinmux_hw_debug_en"]
    Q -->|"PmEnJtag"| R["JTAG mux"]
    Q -->|"PmEnDmiReq"| S["dmi_en gate"]
```

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:37-63](), [hw/ip/rv_dm/data/rv_dm.hjson:108-190]()

---

## Interface Summary

### TL-UL Bus Interfaces

| Interface | Direction | Name | Description |
|---|---|---|---|
| `regs_tl_d` | Device | `regs` | Comportable CSR access; supports RACL |
| `mem_tl_d` | Device | `mem` | Debug memory window into PULP debug module |
| `dbg_tl_d` | Device | `dbg` | TL-UL DMI access (when `UseDmiInterface=1`) |
| `sba_tl_h` | Host | `sba` | System Bus Access outgoing transactions |

### Key Inter-Module Signals

| Signal | Direction | Type | Description |
|---|---|---|---|
| `lc_hw_debug_en_i` | In | `lc_tx_t` | Live LC hardware debug enable from LC controller |
| `lc_dft_en_i` | In | `lc_tx_t` | Live LC DFT enable from LC controller |
| `pinmux_hw_debug_en_i` | In | `lc_tx_t` | Latched debug enable from pinmux (gates JTAG side) |
| `lc_hw_debug_clr_i` | In | `lc_tx_t` | Debug clear signal (asserted when debug transitions off) |
| `lc_init_done_i` | In | `lc_tx_t` | LC initialization done (clears NDM latch) |
| `otp_dis_rv_dm_late_debug_i` | In | `mubi8_t` | OTP signal for late debug mode disablement |
| `unavailable_i` | In | `logic` | Hart unavailability (e.g. power down) |
| `ndmreset_req_o` | Out | `logic` | Non-debug module reset request |
| `dmactive_o` | Out | `logic` | Debug module active |
| `debug_req_o` | Out | `logic` | Async debug request to harts |

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:29-90](), [hw/ip/rv_dm/data/rv_dm.hjson:42-190](), [hw/ip/rv_dm/doc/interfaces.md:1-31]()

---

## RTL Module Hierarchy

```mermaid
graph TD
    RV_DM["rv_dm (rv_dm.sv)"]
    REGS["u_reg_regs (rv_dm_regs_reg_top.sv)"]
    SBGATE["u_tlul_lc_gate_sba (tlul_lc_gate)"]
    ROMGATE["u_tlul_lc_gate_rom (tlul_lc_gate)"]
    DMTOP["u_dm_top (dm_top)"]

    subgraph "JTAG_Path"
        DMIJTAG["dap (dmi_jtag)"]
    end

    subgraph "DMI_Path"
        DBGREG["u_rv_dm_dbg_reg_top (rv_dm_dbg_reg_top.sv)"]
        DMIGATE["u_rv_dm_dmi_gate (rv_dm_dmi_gate.sv)"]
    end

    subgraph "LC_Sync"
        LCDBG["u_prim_lc_sync_lc_hw_debug_en"]
        LCDFT["u_prim_lc_sync_lc_dft_en"]
    end

    RV_DM --> REGS
    RV_DM --> SBGATE
    RV_DM --> ROMGATE
    RV_DM --> DMTOP
    RV_DM --> DMIJTAG
    RV_DM --> DBGREG
    RV_DM --> DMIGATE
    RV_DM --> LCDBG
    RV_DM --> LCDFT
```

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:133-147](), [hw/ip/rv_dm/rv_dm.core:8-30]()

---

## NDM Reset Tracking

Non-Debug Module (NDM) reset allows the debug module to reset the rest of the system while keeping itself alive. The tracking logic ensures the debug session survives system reset.

```mermaid
sequenceDiagram
    participant DM as "dm_top"
    participant RV as "rv_dm (NDM logic)"
    participant SYS as "Rest of System"
    participant LC as "LC Controller"

    DM->>RV: "ndmreset_o asserted"
    RV->>SYS: "ndmreset_req_o asserted"
    SYS->>LC: "System reset"
    LC->>RV: "rst_lc_ni asserted"
    SYS->>LC: "System comes back up"
    LC->>RV: "lc_init_done_i asserted"
    DM->>RV: "ndmreset_o deasserted"
    RV->>DM: "ndmreset_ack_i"
```

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:58-68](), [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_ndmreset_req_vseq.sv:42-98]()

---

## System Bus Access (SBA)

The System Bus Access (SBA) unit allows an external debugger to read and write system memory via TL-UL (`sba_tl_h`) without halting the processor harts. SBA transactions are protected by lifecycle gating (`u_tlul_lc_gate_sba`) and integrity checks.

Sources: [hw/ip/rv_dm/rtl/rv_dm.sv:72-74](), [hw/ip/rv_dm/data/rv_dm.hjson:43]()

---

## UVM Verification Environment

### Environment Structure

```mermaid
graph TD
    TB["tb.sv"]
    ENV["rv_dm_env (rv_dm_env_pkg)"]
    CFG["rv_dm_env_cfg"]
    SCB["rv_dm_scoreboard"]

    subgraph "Agents"
        JTAG["m_jtag_agent (jtag_agent)"]
        TL_REGS["m_tl_agent_rv_dm_regs_reg_block"]
        TL_MEM["m_tl_agent_rv_dm_mem_reg_block"]
        TL_SBA["m_tl_sba_agent"]
    end

    subgraph "RAL_Models"
        DTM_RAL["jtag_dtm_ral"]
        DMI_RAL["jtag_dmi_ral"]
        MEM_RAL["tl_mem_ral"]
    end

    TB --> ENV
    ENV --> CFG
    ENV --> SCB
    ENV --> JTAG
    ENV --> TL_REGS
    ENV --> TL_MEM
    ENV --> TL_SBA
    CFG --> DTM_RAL
    CFG --> DMI_RAL
    CFG --> MEM_RAL
```

Sources: [hw/ip/rv_dm/dv/tb.sv:5-181](), [hw/ip/rv_dm/dv/env/rv_dm_env.sv:15-42]()

### Base Virtual Sequence: `rv_dm_base_vseq`

`rv_dm_base_vseq` provides randomized control over lifecycle pins and JTAG/DMI traffic during test execution.

Sources: [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_base_vseq.sv:5-110]()

### Test Sequences

| Sequence | Key Behavior |
|---|---|
| `rv_dm_smoke_vseq` | Checks IDCODE, `haltreq` to `debug_req_o`, `ndmreset` to `ndmreset_req_o`, and `unavailable_i` to `dmstatus`. |
| `rv_dm_ndmreset_req_vseq` | Asserts NDM reset via DMI, verifies `ndmreset_req_o`, checks reset completion state and hart availability. |
| `rv_dm_cmderr_busy_vseq` | Issues conflicting DMI accesses during ongoing abstract commands to verify `CmdErrBusy`. |
| `rv_dm_debug_disabled_vseq` | Verifies that when `lc_hw_debug_en=0`, all debug access is correctly blocked. |

Sources: [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_smoke_vseq.sv:1-156](), [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_ndmreset_req_vseq.sv:5-147](), [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_cmderr_busy_vseq.sv:1-20](), [hw/ip/rv_dm/dv/env/seq_lib/rv_dm_debug_disabled_vseq.sv:1-20]()

---

# Page: AES Accelerator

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

# Page: KMAC and SHA-3

# KMAC and SHA-3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/aes/rtl/aes_prng_masking.sv](hw/ip/aes/rtl/aes_prng_masking.sv)
- [hw/ip/kmac/README.md](hw/ip/kmac/README.md)
- [hw/ip/kmac/data/kmac.hjson](hw/ip/kmac/data/kmac.hjson)
- [hw/ip/kmac/doc/interfaces.md](hw/ip/kmac/doc/interfaces.md)
- [hw/ip/kmac/doc/kmac-data-path.svg](hw/ip/kmac/doc/kmac-data-path.svg)
- [hw/ip/kmac/doc/programmers_guide.md](hw/ip/kmac/doc/programmers_guide.md)
- [hw/ip/kmac/doc/registers.md](hw/ip/kmac/doc/registers.md)
- [hw/ip/kmac/doc/theory_of_operation.md](hw/ip/kmac/doc/theory_of_operation.md)
- [hw/ip/kmac/dv/cov/kmac_cov_bind.sv](hw/ip/kmac/dv/cov/kmac_cov_bind.sv)
- [hw/ip/kmac/dv/env/kmac_env_pkg.sv](hw/ip/kmac/dv/env/kmac_env_pkg.sv)
- [hw/ip/kmac/pre_dv/kmac_reduced_tb/rtl/kmac_reduced_tb.sv](hw/ip/kmac/pre_dv/kmac_reduced_tb/rtl/kmac_reduced_tb.sv)
- [hw/ip/kmac/rtl/keccak_round.sv](hw/ip/kmac/rtl/keccak_round.sv)
- [hw/ip/kmac/rtl/kmac.sv](hw/ip/kmac/rtl/kmac.sv)
- [hw/ip/kmac/rtl/kmac_app.sv](hw/ip/kmac/rtl/kmac_app.sv)
- [hw/ip/kmac/rtl/kmac_core.sv](hw/ip/kmac/rtl/kmac_core.sv)
- [hw/ip/kmac/rtl/kmac_entropy.sv](hw/ip/kmac/rtl/kmac_entropy.sv)
- [hw/ip/kmac/rtl/kmac_errchk.sv](hw/ip/kmac/rtl/kmac_errchk.sv)
- [hw/ip/kmac/rtl/kmac_msgfifo.sv](hw/ip/kmac/rtl/kmac_msgfifo.sv)
- [hw/ip/kmac/rtl/kmac_pkg.sv](hw/ip/kmac/rtl/kmac_pkg.sv)
- [hw/ip/kmac/rtl/kmac_reduced.sv](hw/ip/kmac/rtl/kmac_reduced.sv)
- [hw/ip/kmac/rtl/kmac_reg_pkg.sv](hw/ip/kmac/rtl/kmac_reg_pkg.sv)
- [hw/ip/kmac/rtl/kmac_reg_top.sv](hw/ip/kmac/rtl/kmac_reg_top.sv)
- [hw/ip/kmac/rtl/sha3.sv](hw/ip/kmac/rtl/sha3.sv)
- [hw/ip/kmac/rtl/sha3_pkg.sv](hw/ip/kmac/rtl/sha3_pkg.sv)
- [hw/ip/prim/pre_dv/prim_trivium/rtl/prim_trivium_tb.sv](hw/ip/prim/pre_dv/prim_trivium/rtl/prim_trivium_tb.sv)
- [hw/ip/prim/rtl/prim_trivium.sv](hw/ip/prim/rtl/prim_trivium.sv)

</details>



## Purpose and Scope
This document specifies the hardware architecture, theory of operation, verification structure, and programming guide for the **KMAC and SHA-3 Accelerator (KMAC)** IP block in OpenTitan [hw/ip/kmac/data/kmac.hjson:1-18](). The KMAC hardware IP provides cryptographic primitives based on the Keccak sponge construction, including Secure Hash Algorithm 3 (SHA-3), eXtended Output Functions (SHAKE128/256), customizable SHAKE (cSHAKE128/256), and Keyed Message Authentication Code (KMAC128/256) [hw/ip/kmac/data/kmac.hjson:7-11](), [hw/ip/kmac/README.md:14-23](). It features first-order Domain-Oriented Masking (DOM) to mitigate side-channel analysis (SCA) [hw/ip/kmac/data/kmac.hjson:12-13](), [hw/ip/kmac/README.md:26-46](), robust fault-injection (FI) countermeasures [hw/ip/kmac/data/kmac.hjson:14-14](), key sideloading from the Key Manager [hw/ip/kmac/doc/theory_of_operation.md:8-10](), and multiple hardware application interfaces [hw/ip/kmac/data/kmac.hjson:145-161]().

Sources: `hw/ip/kmac/data/kmac.hjson:1-18](), [hw/ip/kmac/README.md:14-46]()`

---

## 1. Architectural Overview and Theory of Operation

The KMAC IP interfaces with the SoC via a TL-UL bus interface [hw/ip/kmac/data/kmac.hjson:46-48](), an Entropy Distribution Network (EDN) interface for remasking entropy [hw/ip/kmac/data/kmac.hjson:42-45](), a key manager sideload interface [hw/ip/kmac/rtl/kmac.sv:64-65](), and several hardware application interfaces [hw/ip/kmac/rtl/kmac.sv:67-69](). Internally, the top-level module `kmac` delegates control to `kmac_app`, `kmac_msgfifo`, and the underlying `sha3` / `keccak_round` engines.

Diagram: KMAC Architecture and Code Entities
```mermaid
graph TD
    subgraph Natural Language & System View
        TLUL["SoC Bus Interconnect"] --> RegTop["Register Adapter"]
        KeyMgr["Key Manager DPE"] --> SideLoad["Sideload Interface"]
        EDN["Entropy Complex"] --> Entropy["Entropy Interface"]
        AppIntf["Hardware Clients"] --> AppArb["Application Arbitrator"]
    end

    subgraph Code Entity Space (hw/ip/kmac/rtl/)
        RegTop --> RegPkg["kmac_reg_top.sv"]
        SideLoad --> KmacApp["kmac_app.sv"]
        AppArb --> KmacApp
        KmacApp --> MsgFifo["kmac_msgfifo.sv"]
        MsgFifo --> KmacCore["kmac_core.sv"]
        KmacCore --> Sha3Engine["sha3.sv"]
        Sha3Engine --> KeccakRound["keccak_round.sv"]
        Entropy --> KmacEntropy["kmac_entropy.sv"]
    end

    style RegPkg fill:#fff,stroke:#333,stroke-width:2px
    style KmacApp fill:#fff,stroke:#333,stroke-width:2px
    style MsgFifo fill:#fff,stroke:#333,stroke-width:2px
    style KmacCore fill:#fff,stroke:#333,stroke-width:2px
    style Sha3Engine fill:#fff,stroke:#333,stroke-width:2px
    style KeccakRound fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `hw/ip/kmac/rtl/kmac.sv:40-88](), [hw/ip/kmac/rtl/kmac_app.sv:17-146](), [hw/ip/kmac/doc/theory_of_operation.md:3-45]()`

---

## 2. Application Interfaces and Key Sideloading

The `kmac_app` module (`hw/ip/kmac/rtl/kmac_app.sv`) manages arbitration between software-initiated hashing sessions and hardware application interface requests (`app_i` / `app_o`) [hw/ip/kmac/rtl/kmac_app.sv:7-10](). 

OpenTitan defines several hardware application clients connected to KMAC:
- **Key Manager (`AppCfgKeyMgr`)**: Derives operational keys and handles DICE identity generation [hw/ip/kmac/data/kmac.hjson:152-161]()
- **Life Cycle Controller (`AppCfgLcCtrl`)**: Processes token validations and lifecycle state transitions [hw/ip/kmac/data/kmac.hjson:152-161]()
- **ROM Controller (`AppCfgRomCtrl`)**: Validates scrambled boot ROM integrity [hw/ip/kmac/data/kmac.hjson:152-161]()
- **OTBN (`AppCfgOtbn`)**: Supports big-number cryptographic routines [hw/ip/kmac/data/kmac.hjson:152-161]()

Diagram: Application Interface and Sideload Dataflow
```mermaid
graph TD
    KeyMgrSideload["keymgr_dpe_pkg::hw_key_req_t"] -->|keymgr_key_i| KmacAppCode["kmac_app.sv"]
    RegKeys["KEY_SHARE0 / KEY_SHARE1"] -->|reg_key_data_i| KmacAppCode
    AppClients["app_i[NumAppIntf-1:0]"] -->|app requests| KmacAppCode
    
    KmacAppCode -->|key_data_o[Share]| KmacCoreCode["kmac_core.sv"]
    KmacAppCode -->|kmac_data_o| MsgFifoCode["kmac_msgfifo.sv"]
    KmacAppCode -->|sha3_prefix_o| Sha3Code["sha3.sv"]

    style KmacAppCode fill:#fff,stroke:#333,stroke-width:2px
    style KmacCoreCode fill:#fff,stroke:#333,stroke-width:2px
    style MsgFifoCode fill:#fff,stroke:#333,stroke-width:2px
    style Sha3Code fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `hw/ip/kmac/rtl/kmac_app.sv:1-146](), [hw/ip/kmac/data/kmac.hjson:152-161]()`

The secret key can be supplied via CPU-written registers (`KEY_SHARE0` and `KEY_SHARE1`) or via the Key Manager sideload interface [hw/ip/kmac/doc/theory_of_operation.md:27-34](). When `CFG_SHADOWED.sideload` is enabled, the key is pulled automatically from the sideload port [hw/ip/kmac/doc/theory_of_operation.md:31-34](). Even if `EnMasking` parameter is disabled, the Key Manager always provides sideload keys in two shares; `kmac` unmasks them internally if needed [hw/ip/kmac/rtl/kmac.sv:93-95](), [hw/ip/kmac/doc/theory_of_operation.md:32-34]().

Sources: `hw/ip/kmac/rtl/kmac.sv:90-95](), [hw/ip/kmac/doc/theory_of_operation.md:27-34]()`

---

## 3. Message FIFO and Packer Architecture

Messages written by software or hardware clients pass through `kmac_msgfifo` (`hw/ip/kmac/rtl/kmac_msgfifo.sv`), which integrates a data packer (`u_packer`) and a synchronous FIFO (`u_msgfifo`) [hw/ip/kmac/rtl/kmac_msgfifo.sv:11-213]().

| Parameter | Value / Range | Description |
| :--- | :--- | :--- |
| `OutWidth` | `64` bits | Internal message datapath width [hw/ip/kmac/rtl/kmac_msgfifo.sv:16-16]() |
| `MsgDepth` | `9` or `10` entries | Synchronous FIFO entry depth [hw/ip/kmac/rtl/kmac_msgfifo.sv:22-22](), [hw/ip/kmac/rtl/kmac_reg_pkg.sv:12-12]() |
| `EnMasking` | `0` or `1` | Enables secure dual-share handling and packer duplicate counters [hw/ip/kmac/rtl/kmac_msgfifo.sv:18-20](), [hw/ip/kmac/rtl/kmac_msgfifo.sv:156-158]() |

The packer allows software to write arbitrary byte-aligned or unaligned words, packing them into 64-bit chunks before insertion into the message FIFO [hw/ip/kmac/doc/theory_of_operation.md:17-19](). When operating with shared masked data or hardware bypass modes, the FIFO data path adjusts accordingly [hw/ip/kmac/rtl/kmac_msgfifo.sv:59-84]().

Sources: `hw/ip/kmac/rtl/kmac_msgfifo.sv:11-225](), [hw/ip/kmac/doc/theory_of_operation.md:14-19]()`

---

## 4. Keccak Core and Domain-Oriented Masking (DOM)

The core cryptographic engine `sha3.sv` and `keccak_round.sv` execute the Keccak permutation [hw/ip/kmac/doc/theory_of_operation.md:35-44](). 

- **State Size**: 1600 bits standard, divided into two 800-bit shares when `EnMasking = 1` [hw/ip/kmac/doc/theory_of_operation.md:41-43]()
- **Round Function**: Executes `12 + 2 * L` rounds (24 rounds for Keccak-f[1600]) [hw/ip/kmac/doc/theory_of_operation.md:67-69]()
- **Phase Split**: Phase 1 executes Theta, Rho, and Pi. Phase 2 executes Chi and Iota using Domain-Oriented Masking (DOM) multipliers [hw/ip/kmac/doc/theory_of_operation.md:73-80]()
- **Entropy Requirement**: The DOM multipliers consume 800 bits of fresh entropy per round for remasking, supplied by the EDN interface [hw/ip/kmac/doc/theory_of_operation.md:89-91]()

Sources: `hw/ip/kmac/doc/theory_of_operation.md:46-94]()`

---

## 5. Registers and Programming Model

The register block is defined in `hw/ip/kmac/data/kmac.hjson` and instantiated via `kmac_reg_top` [hw/ip/kmac/rtl/kmac_reg_top.sv:9-29]().

### Key Control Registers
- **`CFG_SHADOWED`**: Configures hashing mode (`mode`), security strength (`kstrength`), KMAC enable (`kmac_en`), sideload selection (`sideload`), endianness, and entropy modes [hw/ip/kmac/rtl/kmac_reg_pkg.sv:84-129]()
- **`CMD`**: Issues operational commands such as `CmdStart`, `CmdProcess`, `CmdManualRun`, `CmdDone`, and `CmdStateWrite` [hw/ip/kmac/rtl/kmac_reg_pkg.sv:145-148](), [hw/ip/kmac/rtl/kmac_pkg.sv:96-108]()
- **`STATUS`**: Reports `sha3_idle`, `sha3_absorb`, `sha3_squeeze`, FIFO levels, and error flags [hw/ip/kmac/rtl/kmac_reg_pkg.sv:205-242]()
- **`KEY_SHARE0` / `KEY_SHARE1`**: Unrolled register arrays storing software-provided secret key shares [hw/ip/kmac/doc/registers.md:20-46]()

### Programmer's Workflow
1. Check that `STATUS.sha3_idle` is asserted [hw/ip/kmac/doc/programmers_guide.md:5-6]()
2. Program `CFG_SHADOWED` with `kmac_en`, `mode`, and `kstrength` [hw/ip/kmac/doc/programmers_guide.md:13-15]()
3. Populate `KEY_SHARE0` and `KEY_SHARE1` (or configure sideloading) [hw/ip/kmac/doc/programmers_guide.md:21-22]()
4. Issue `CmdStart` to `CMD` register [hw/ip/kmac/doc/programmers_guide.md:27-27]()
5. Write message bytes into the Message Window (`WIN_MSG_FIFO`) [hw/ip/kmac/doc/theory_of_operation.md:8-10]()
6. Issue `CmdProcess` to finalize absorption, then poll `STATUS.sha3_squeeze` or wait for `kmac_done` interrupt [hw/ip/kmac/doc/programmers_guide.md:32-36]()
7. Read the digest from the `STATE` memory window and issue `CmdDone` [hw/ip/kmac/doc/programmers_guide.md:39-44]()

Sources: `hw/ip/kmac/doc/registers.md:1-46](), [hw/ip/kmac/doc/programmers_guide.md:1-47](), [hw/ip/kmac/rtl/kmac_reg_top.sv:9-29]()`

---

# Page: OTBN Big Number Accelerator

# OTBN Big Number Accelerator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/otbn/README.md](hw/ip/otbn/README.md)
- [hw/ip/otbn/data/csr.yml](hw/ip/otbn/data/csr.yml)
- [hw/ip/otbn/data/otbn.hjson](hw/ip/otbn/data/otbn.hjson)
- [hw/ip/otbn/data/wsr.yml](hw/ip/otbn/data/wsr.yml)
- [hw/ip/otbn/doc/interfaces.md](hw/ip/otbn/doc/interfaces.md)
- [hw/ip/otbn/doc/registers.md](hw/ip/otbn/doc/registers.md)
- [hw/ip/otbn/doc/theory_of_operation.md](hw/ip/otbn/doc/theory_of_operation.md)
- [hw/ip/otbn/dv/memutil/otbn_memutil.cc](hw/ip/otbn/dv/memutil/otbn_memutil.cc)
- [hw/ip/otbn/dv/model/iss_wrapper.cc](hw/ip/otbn/dv/model/iss_wrapper.cc)
- [hw/ip/otbn/dv/model/iss_wrapper.h](hw/ip/otbn/dv/model/iss_wrapper.h)
- [hw/ip/otbn/dv/model/otbn_core_model.sv](hw/ip/otbn/dv/model/otbn_core_model.sv)
- [hw/ip/otbn/dv/model/otbn_model.cc](hw/ip/otbn/dv/model/otbn_model.cc)
- [hw/ip/otbn/dv/model/otbn_model.h](hw/ip/otbn/dv/model/otbn_model.h)
- [hw/ip/otbn/dv/model/otbn_model_dpi.h](hw/ip/otbn/dv/model/otbn_model_dpi.h)
- [hw/ip/otbn/dv/model/otbn_model_dpi.svh](hw/ip/otbn/dv/model/otbn_model_dpi.svh)
- [hw/ip/otbn/dv/model/otbn_trace_checker.cc](hw/ip/otbn/dv/model/otbn_trace_checker.cc)
- [hw/ip/otbn/dv/model/otbn_trace_checker.h](hw/ip/otbn/dv/model/otbn_trace_checker.h)
- [hw/ip/otbn/dv/otbnsim/sim/BUILD](hw/ip/otbn/dv/otbnsim/sim/BUILD)
- [hw/ip/otbn/dv/otbnsim/sim/constants.py](hw/ip/otbn/dv/otbnsim/sim/constants.py)
- [hw/ip/otbn/dv/otbnsim/sim/csr.py](hw/ip/otbn/dv/otbnsim/sim/csr.py)
- [hw/ip/otbn/dv/otbnsim/sim/ext_regs.py](hw/ip/otbn/dv/otbnsim/sim/ext_regs.py)
- [hw/ip/otbn/dv/otbnsim/sim/insn.py](hw/ip/otbn/dv/otbnsim/sim/insn.py)
- [hw/ip/otbn/dv/otbnsim/sim/load_elf.py](hw/ip/otbn/dv/otbnsim/sim/load_elf.py)
- [hw/ip/otbn/dv/otbnsim/sim/mai.py](hw/ip/otbn/dv/otbnsim/sim/mai.py)
- [hw/ip/otbn/dv/otbnsim/sim/mai_ispr.py](hw/ip/otbn/dv/otbnsim/sim/mai_ispr.py)
- [hw/ip/otbn/dv/otbnsim/sim/sim.py](hw/ip/otbn/dv/otbnsim/sim/sim.py)
- [hw/ip/otbn/dv/otbnsim/sim/state.py](hw/ip/otbn/dv/otbnsim/sim/state.py)
- [hw/ip/otbn/dv/otbnsim/sim/trivium.py](hw/ip/otbn/dv/otbnsim/sim/trivium.py)
- [hw/ip/otbn/dv/otbnsim/sim/wsr.py](hw/ip/otbn/dv/otbnsim/sim/wsr.py)
- [hw/ip/otbn/dv/otbnsim/stepped.py](hw/ip/otbn/dv/otbnsim/stepped.py)
- [hw/ip/otbn/dv/smoke/smoke_expected.txt](hw/ip/otbn/dv/smoke/smoke_expected.txt)
- [hw/ip/otbn/dv/smoke/smoke_test.s](hw/ip/otbn/dv/smoke/smoke_test.s)
- [hw/ip/otbn/dv/tracer/rtl/otbn_trace_if.sv](hw/ip/otbn/dv/tracer/rtl/otbn_trace_if.sv)
- [hw/ip/otbn/dv/tracer/rtl/otbn_tracer.sv](hw/ip/otbn/dv/tracer/rtl/otbn_tracer.sv)
- [hw/ip/otbn/dv/uvm/otbn_model_agent/otbn_model_if.sv](hw/ip/otbn/dv/uvm/otbn_model_agent/otbn_model_if.sv)
- [hw/ip/otbn/dv/uvm/tb.sv](hw/ip/otbn/dv/uvm/tb.sv)
- [hw/ip/otbn/dv/verilator/otbn_top_sim.sv](hw/ip/otbn/dv/verilator/otbn_top_sim.sv)
- [hw/ip/otbn/lint/otbn.vlt](hw/ip/otbn/lint/otbn.vlt)
- [hw/ip/otbn/lint/otbn.waiver](hw/ip/otbn/lint/otbn.waiver)
- [hw/ip/otbn/otbn.core](hw/ip/otbn/otbn.core)
- [hw/ip/otbn/pre_sca/alma/README.md](hw/ip/otbn/pre_sca/alma/README.md)
- [hw/ip/otbn/pre_sca/alma/cpp/verilator_tb_hpc_gadget_impl.h](hw/ip/otbn/pre_sca/alma/cpp/verilator_tb_hpc_gadget_impl.h)
- [hw/ip/otbn/pre_sca/alma/cpp/verilator_tb_mask_accelerator_impl.h](hw/ip/otbn/pre_sca/alma/cpp/verilator_tb_mask_accelerator_impl.h)
- [hw/ip/otbn/pre_sca/alma/rtl/otbn_top_coco.v](hw/ip/otbn/pre_sca/alma/rtl/otbn_top_coco.v)
- [hw/ip/otbn/pre_sca/alma/shorten_alma_identifiers.py](hw/ip/otbn/pre_sca/alma/shorten_alma_identifiers.py)
- [hw/ip/otbn/pre_sca/alma/verify_mai.sh](hw/ip/otbn/pre_sca/alma/verify_mai.sh)
- [hw/ip/otbn/pre_sca/alma/verify_sec_add.sh](hw/ip/otbn/pre_sca/alma/verify_sec_add.sh)
- [hw/ip/otbn/pre_sca/prolead/README.md](hw/ip/otbn/pre_sca/prolead/README.md)
- [hw/ip/otbn/pre_sca/prolead/evaluate.sh](hw/ip/otbn/pre_sca/prolead/evaluate.sh)
- [hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_a2b.json](hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_a2b.json)
- [hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_b2a.json](hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_b2a.json)
- [hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_sec_add.json](hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_sec_add.json)
- [hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_sec_add_mod.json](hw/ip/otbn/pre_sca/prolead/server_config_otbn_mask_accelerator_sca_wrapper_sec_add_mod.json)
- [hw/ip/otbn/pre_sca/prolead/server_config_otbn_sec_add_sca_wrapper.json](hw/ip/otbn/pre_sca/prolead/server_config_otbn_sec_add_sca_wrapper.json)
- [hw/ip/otbn/pre_sca/rtl/otbn_mask_accelerator_sca_wrapper.sv](hw/ip/otbn/pre_sca/rtl/otbn_mask_accelerator_sca_wrapper.sv)
- [hw/ip/otbn/pre_sca/rtl/otbn_mask_accelerator_sca_wrapper_prolead.sv](hw/ip/otbn/pre_sca/rtl/otbn_mask_accelerator_sca_wrapper_prolead.sv)
- [hw/ip/otbn/pre_sca/rtl/prim_hpc2_sca_wrapper.sv](hw/ip/otbn/pre_sca/rtl/prim_hpc2_sca_wrapper.sv)
- [hw/ip/otbn/pre_sca/rtl/prim_hpc2o_sca_wrapper.sv](hw/ip/otbn/pre_sca/rtl/prim_hpc2o_sca_wrapper.sv)
- [hw/ip/otbn/pre_sca/rtl/prim_hpc3_sca_wrapper.sv](hw/ip/otbn/pre_sca/rtl/prim_hpc3_sca_wrapper.sv)
- [hw/ip/otbn/pre_sca/rtl/prim_hpc3o_sca_wrapper.sv](hw/ip/otbn/pre_sca/rtl/prim_hpc3o_sca_wrapper.sv)
- [hw/ip/otbn/pre_syn/syn_yosys_mai.sh](hw/ip/otbn/pre_syn/syn_yosys_mai.sh)
- [hw/ip/otbn/pre_syn/tcl/yosys_run_synth_mai.tcl](hw/ip/otbn/pre_syn/tcl/yosys_run_synth_mai.tcl)
- [hw/ip/otbn/rtl/otbn.sv](hw/ip/otbn/rtl/otbn.sv)
- [hw/ip/otbn/rtl/otbn_alu_bignum.sv](hw/ip/otbn/rtl/otbn_alu_bignum.sv)
- [hw/ip/otbn/rtl/otbn_controller.sv](hw/ip/otbn/rtl/otbn_controller.sv)
- [hw/ip/otbn/rtl/otbn_core.sv](hw/ip/otbn/rtl/otbn_core.sv)
- [hw/ip/otbn/rtl/otbn_instruction_fetch.sv](hw/ip/otbn/rtl/otbn_instruction_fetch.sv)
- [hw/ip/otbn/rtl/otbn_keymgr_if.sv](hw/ip/otbn/rtl/otbn_keymgr_if.sv)
- [hw/ip/otbn/rtl/otbn_mac_bignum.sv](hw/ip/otbn/rtl/otbn_mac_bignum.sv)
- [hw/ip/otbn/rtl/otbn_mac_bignum_fsm.sv](hw/ip/otbn/rtl/otbn_mac_bignum_fsm.sv)
- [hw/ip/otbn/rtl/otbn_mai.sv](hw/ip/otbn/rtl/otbn_mai.sv)
- [hw/ip/otbn/rtl/otbn_mask_accelerator.sv](hw/ip/otbn/rtl/otbn_mask_accelerator.sv)
- [hw/ip/otbn/rtl/otbn_pkg.sv](hw/ip/otbn/rtl/otbn_pkg.sv)
- [hw/ip/otbn/rtl/otbn_predecode.sv](hw/ip/otbn/rtl/otbn_predecode.sv)
- [hw/ip/otbn/rtl/otbn_reg_pkg.sv](hw/ip/otbn/rtl/otbn_reg_pkg.sv)
- [hw/ip/otbn/rtl/otbn_reg_top.sv](hw/ip/otbn/rtl/otbn_reg_top.sv)
- [hw/ip/otbn/rtl/otbn_rnd.sv](hw/ip/otbn/rtl/otbn_rnd.sv)
- [hw/ip/otbn/rtl/otbn_sec_add.sv](hw/ip/otbn/rtl/otbn_sec_add.sv)
- [hw/ip/otbn/rtl/otbn_start_stop_control.sv](hw/ip/otbn/rtl/otbn_start_stop_control.sv)
- [hw/ip/otbn/util/shared/mem_layout.py](hw/ip/otbn/util/shared/mem_layout.py)
- [quality/BUILD.bazel](quality/BUILD.bazel)
- [sw/device/tests/otbn_isa_test.c](sw/device/tests/otbn_isa_test.c)
- [sw/otbn/crypto/p384_internal_mult.s](sw/otbn/crypto/p384_internal_mult.s)
- [sw/otbn/crypto/p384_mem.s](sw/otbn/crypto/p384_mem.s)
- [sw/otbn/crypto/tests/boot_key_endorse_valid.hjson](sw/otbn/crypto/tests/boot_key_endorse_valid.hjson)
- [sw/otbn/crypto/tests/p256_keygen_valid.hjson](sw/otbn/crypto/tests/p256_keygen_valid.hjson)
- [sw/otbn/crypto/tests/p256_scalar_reblind_test.exp](sw/otbn/crypto/tests/p256_scalar_reblind_test.exp)
- [sw/otbn/crypto/tests/p384_internal_mult_test.hjson](sw/otbn/crypto/tests/p384_internal_mult_test.hjson)
- [sw/otbn/crypto/tests/p384_masked_scalar_reblind_test.hjson](sw/otbn/crypto/tests/p384_masked_scalar_reblind_test.hjson)

</details>



## Purpose and Scope
This wiki page provides full technical documentation for the OpenTitan Big Number Accelerator (OTBN) hardware IP block (`otbn`), its core processing logic (`otbn_core`), instruction set architecture, register models (GPR, WDR, WSR, CSR), masking accelerator features, the Python Instruction Set Simulator (`otbnsim`), debugging tracer, and pre-silicon side-channel analysis (SCA) evaluation flows (ALMA and PROLEAD).

---

## 1. Hardware Architecture and RTL Structure (`otbn.sv`, `otbn_core.sv`)

OTBN is a programmable coprocessor optimized for wide integer arithmetic and asymmetric cryptographic algorithms (such as RSA, Elliptic Curve Cryptography, and Post-Quantum Cryptography) [hw/ip/otbn/data/otbn.hjson:8-12](). It is integrated into OpenTitan chip top levels as a bus device communicating over TileLink-UL (`tl_i`, `tl_o`) [hw/ip/otbn/rtl/otbn.sv:51-52]() and featuring robust security countermeasures against side-channel analysis (SCA) and fault injection (FI).

The top-level module `otbn` instantiates the processing core `otbn_core`, manages clock domains (`clk_i`, `clk_edn_i`, `clk_otp_i`), handles lifecycle requests (`lc_escalate_en_i`, `lc_rma_req_i`), interfaces with the Entropy Distribution Network (`edn_rnd_o`, `edn_urnd_o`), and connects to the KMAC block and key manager [hw/ip/otbn/rtl/otbn.sv:47-101]().

```mermaid
graph TD
    subgraph "otbn.sv"
        TL[("TL-UL Bus Interface")] --> RegTop["otbn_reg_top.sv"]
        RegTop --> Core["otbn_core.sv"]
        EDN["EDN Complex"] -->|edn_rnd / edn_urnd| Core
        OTP["OTP Controller"] -->|otbn_otp_key_o| Core
        KMAC["KMAC IP"] -->|kmac_app_o| Core
    end

    subgraph "otbn_core.sv"
        Core --> Ctrl["otbn_controller.sv"]
        Core --> RfBase["otbn_rf_base.sv"]
        Core --> RfBignum["otbn_rf_bignum.sv"]
        Core --> AluBn["otbn_alu_bignum.sv"]
        Core --> MacBn["otbn_mac_bignum.sv"]
        Core --> Mai["otbn_mask_accelerator.sv"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: High-level architectural dataflow from `otbn.sv` down to sub-components in `otbn_core.sv`.*

### Memories and Prefetch
OTBN employs a Harvard architecture with two dedicated on-chip memories:
* **IMEM (Instruction Memory)**: 16 KiB, 32-bit wide, supplying instruction streams [hw/ip/otbn/doc/theory_of_operation.md:11-17](). It is not directly readable or writable by user code via load/store instructions [hw/ip/otbn/doc/theory_of_operation.md:17-18]().
* **DMEM (Data Memory)**: 32 KiB total (16 KiB accessible via the register/bus interface, 16 KiB reserved for sensitive internal data to protect against leakage to Ibex) [hw/ip/otbn/doc/theory_of_operation.md:11-13,43-45](). It is 256 bits wide and accessible via base load/store instructions (`LW`, `SW`) or big number indirect instructions (`BN.LID`, `BN.SID`) [hw/ip/otbn/doc/theory_of_operation.md:20-25]().

An instruction prefetch stage pre-decodes instructions to support blanking SCA countermeasures without speculation or non-linear jumps without stalls [hw/ip/otbn/doc/theory_of_operation.md:49-55]().

Sources: [hw/ip/otbn/rtl/otbn.sv:11-101](), [hw/ip/otbn/rtl/otbn_core.sv:15-127](), [hw/ip/otbn/doc/theory_of_operation.md:9-55]()

---

## 2. Instruction Set Architecture & Register Model (GPR, WDR, WSR, CSR)

The OTBN instruction set architecture (ISA) is split into two disjoint execution subsets:
1. **Base Instruction Subset**: Operates on 32 General Purpose Registers (`x0` through `x31`, where `x0` is hardwired zero and `x1` interfaces with the built-in call stack) [hw/ip/otbn/README.md:64-78,83-93]() and handles control flow (branches, jumps, loops).
2. **Big Number Instruction Subset**: Operates on 32 Wide Data Registers (`w0` through `w31`), each 256 bits wide (`WLEN = 256`), supporting full-width wide arithmetic and 32-bit SIMD vector operations [hw/ip/otbn/README.md:27-29,68-70]().

### Register Files and Special Registers
* **GPRs (`otbn_rf_base`)**: Thirty-two 32-bit registers used for control flow and pointers [hw/ip/README.md]().
* **WDRs (`otbn_rf_bignum`)**: Thirty-two 256-bit registers used for wide data computation [hw/ip/otbn/README.md:28]().
* **WSRs (Wide Special Registers)**: Accessed via special instructions to manage flags, loop bounds, and cryptographic control state.
* **CSRs (Control and Status Registers)**: Exposed to software to interact with flag groups (`fg0`, `fg1`, `flags`), modulus operands (`mod0` through `mod7`), `urnd_ctrl`, `rnd_prefetch`, and the KMAC interface (`kmac_status`, `kmac_ctrl`, `kmac_cfg`) [hw/ip/otbn/data/csr.yml:5-173]().

Sources: [hw/ip/otbn/README.md:59-114](), [hw/ip/otbn/data/csr.yml:1-173](), [hw/ip/otbn/rtl/otbn_pkg.sv:11-46]()

---

## 3. Masking Accelerator and Side-Channel Countermeasures

OTBN implements rigorous hardware countermeasures to defeat Side-Channel Analysis (SCA) and Fault Injection (FI) [hw/ip/otbn/data/otbn.hjson:8-18]().

### Masking Accelerator Interface (MAI) and Mask Accelerator
The Masking Accelerator (`otbn_mask_accelerator.sv`) and its interface (`hw/ip/otbn/rtl/otbn_mai.sv`) provide first-order SCA-hardened masking operations using shared gadgets (`hpc3_vec`) [hw/ip/otbn/dv/otbnsim/sim/mai.py:14-68](). Operations fetch fresh randomness from the local Bivium PRNG (`URND`) and external EDN (`RND`) [hw/ip/otbn/doc/theory_of_operation.md:57-84]().

```mermaid
graph TD
    subgraph "Randomness Generation"
        EDN["EDN Complex"] -->|edn_rnd / edn_urnd| RndBlock["otbn_rnd.sv"]
        RndBlock -->|URND Keystream| Mai["otbn_mask_accelerator.sv"]
        RndBlock -->|RND Cache| RegAccess["RND CSR / WSR"]
    end

    subgraph "Masking & Arithmetic"
        Mai -->|HPC3 Gadgets| SecAdd["otbn_sec_add.sv"]
        SecAdd --> AluBn["otbn_alu_bignum.sv"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Randomness distribution and masking dataflow in OTBN.*

Sources: [hw/ip/otbn/rtl/otbn_mask_accelerator.sv](), [hw/ip/otbn/rtl/otbn_sec_add.sv](), [hw/ip/otbn/dv/otbnsim/sim/mai.py:1-68](), [hw/ip/otbn/doc/theory_of_operation.md:57-112]()

---

## 4. Python ISS (`otbnsim`) and Tracer

To verify OTBN assembly and firmware routines, OpenTitan provides a cycle-accurate Python Instruction Set Simulator (`otbnsim`) and a Verilog tracing interface (`otbn_trace_if.sv`).

### Python ISS (`otbnsim`)
`otbnsim` models the entire architectural state of OTBN, including GPRs, WDRs, DMEM, IMEM, FSM states, and cryptographic extensions.
* **`OTBNSim` (`hw/ip/otbn/dv/otbnsim/sim/sim.py`)**: Manages instruction loading, stepping, loop warps, and secure memory wipes [hw/ip/otbn/dv/otbnsim/sim/sim.py:26-66]().
* **`OTBNState` (`hw/ip/otbn/dv/otbnsim/sim/state.py`)**: Houses register files (`gprs`, `wdrs`), CSRs, WSRs, DMEM, and the execution FSM (`FsmState`) [hw/ip/otbn/dv/otbnsim/sim/state.py:80-115]().

### Tracer (`otbn_trace_if.sv`)
The tracer interface is bound into `otbn_core` to extract internal control, instruction fetch, register write-back, and error signals, translating them into uniform human-readable execution traces [hw/ip/otbn/dv/tracer/rtl/otbn_trace_if.sv:7-136]().

Sources: [hw/ip/otbn/dv/otbnsim/sim/sim.py:26-66](), [hw/ip/otbn/dv/otbnsim/sim/state.py:80-150](), [hw/ip/otbn/dv/tracer/rtl/otbn_trace_if.sv:27-136]()

---

## 5. Pre-SCA Evaluation Flows (ALMA, PROLEAD)

OpenTitan includes integration for pre-silicon Side-Channel Analysis (SCA) tooling such as **ALMA** and **PROLEAD** to evaluate hardware gadgets and wrapper modules for leakage before tapeout [quality/BUILD.bazel:78-87]().

* **Wrapper Testbenches**: Specialized Verilator testbenches under `hw/ip/otbn/pre_sca/alma/cpp/` (e.g., `verilator_tb_otbn_sec_add_sca_wrapper.cpp`, `verilator_tb_hpc_gadget_impl.h`) drive RTL modules under simulated power/leakage measurement models [quality/BUILD.bazel:84-87]().
* **Exclusions**: These pre-SCA verification frameworks maintain dedicated test harnesses and header structures exempted from general repository formatting rules [quality/BUILD.bazel:78-87]().

Sources: [quality/BUILD.bazel:78-87](), [hw/ip/otbn/pre_sca/alma/cpp/testbench.h]()

---

# Page: ROM Controller and Memory Controllers

# ROM Controller and Memory Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/hmac/dv/cov/hmac_cov_excl.el](hw/ip/hmac/dv/cov/hmac_cov_excl.el)
- [hw/ip/hmac/dv/cov/hmac_unr_excl.el](hw/ip/hmac/dv/cov/hmac_unr_excl.el)
- [hw/ip/kmac/lint/sha3.waiver](hw/ip/kmac/lint/sha3.waiver)
- [hw/ip/lc_ctrl/rtl/lc_ctrl_pkg.sv](hw/ip/lc_ctrl/rtl/lc_ctrl_pkg.sv)
- [hw/ip/prim/fpv/prim_alert_rxtx_async_fatal_fpv.core](hw/ip/prim/fpv/prim_alert_rxtx_async_fatal_fpv.core)
- [hw/ip/prim/fpv/prim_alert_rxtx_async_fpv.core](hw/ip/prim/fpv/prim_alert_rxtx_async_fpv.core)
- [hw/ip/prim/fpv/prim_alert_rxtx_fatal_fpv.core](hw/ip/prim/fpv/prim_alert_rxtx_fatal_fpv.core)
- [hw/ip/prim/fpv/prim_alert_rxtx_fpv.core](hw/ip/prim/fpv/prim_alert_rxtx_fpv.core)
- [hw/ip/prim/fpv/prim_diff_decode_fpv.core](hw/ip/prim/fpv/prim_diff_decode_fpv.core)
- [hw/ip/prim/fpv/tb/prim_diff_decode_bind_fpv.sv](hw/ip/prim/fpv/tb/prim_diff_decode_bind_fpv.sv)
- [hw/ip/prim/fpv/tb/rxtx_after_load.tcl](hw/ip/prim/fpv/tb/rxtx_after_load.tcl)
- [hw/ip/prim/fpv/vip/prim_diff_decode_assert_fpv.sv](hw/ip/prim/fpv/vip/prim_diff_decode_assert_fpv.sv)
- [hw/ip/prim/lint/prim_secded.waiver](hw/ip/prim/lint/prim_secded.waiver)
- [hw/ip/prim/prim_secded.core](hw/ip/prim/prim_secded.core)
- [hw/ip/prim/rtl/prim_secded_inc.svh](hw/ip/prim/rtl/prim_secded_inc.svh)
- [hw/ip/prim/rtl/prim_secded_pkg.sv](hw/ip/prim/rtl/prim_secded_pkg.sv)
- [hw/ip/rom_ctrl/README.md](hw/ip/rom_ctrl/README.md)
- [hw/ip/rom_ctrl/data/rom_ctrl.hjson](hw/ip/rom_ctrl/data/rom_ctrl.hjson)
- [hw/ip/rom_ctrl/data/rom_ctrl_sec_cm_testplan.hjson](hw/ip/rom_ctrl/data/rom_ctrl_sec_cm_testplan.hjson)
- [hw/ip/rom_ctrl/data/rom_ctrl_testplan.hjson](hw/ip/rom_ctrl/data/rom_ctrl_testplan.hjson)
- [hw/ip/rom_ctrl/doc/interfaces.md](hw/ip/rom_ctrl/doc/interfaces.md)
- [hw/ip/rom_ctrl/doc/programmers_guide.md](hw/ip/rom_ctrl/doc/programmers_guide.md)
- [hw/ip/rom_ctrl/doc/rom_ctrl_blockdiag.svg](hw/ip/rom_ctrl/doc/rom_ctrl_blockdiag.svg)
- [hw/ip/rom_ctrl/doc/theory_of_operation.md](hw/ip/rom_ctrl/doc/theory_of_operation.md)
- [hw/ip/rom_ctrl/dv/cov/cover_reg_top.cfg](hw/ip/rom_ctrl/dv/cov/cover_reg_top.cfg)
- [hw/ip/rom_ctrl/dv/cov/rom_ctrl_cov_excl.el](hw/ip/rom_ctrl/dv/cov/rom_ctrl_cov_excl.el)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env.core](hw/ip/rom_ctrl/dv/env/rom_ctrl_env.core)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env.sv](hw/ip/rom_ctrl/dv/env/rom_ctrl_env.sv)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cfg.sv](hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cfg.sv)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cov.sv](hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cov.sv)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env_pkg.sv](hw/ip/rom_ctrl/dv/env/rom_ctrl_env_pkg.sv)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_kmac_rsp_force_driver.svh](hw/ip/rom_ctrl/dv/env/rom_ctrl_kmac_rsp_force_driver.svh)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_kmac_rsp_force_item.svh](hw/ip/rom_ctrl/dv/env/rom_ctrl_kmac_rsp_force_item.svh)
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv](hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_base_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_base_vseq.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_common_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_common_vseq.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_kmac_err_chk_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_kmac_err_chk_vseq.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_override_digest_seq.svh](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_override_digest_seq.svh)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_skip_middle_with_digest_vseq.svh](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_skip_middle_with_digest_vseq.svh)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_smoke_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_smoke_vseq.sv)
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_throughput_vseq.sv](hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_throughput_vseq.sv)
- [hw/ip/rom_ctrl/dv/formal/rom_ctrl_formal_cfg.hjson](hw/ip/rom_ctrl/dv/formal/rom_ctrl_formal_cfg.hjson)
- [hw/ip/rom_ctrl/dv/formal/rom_ctrl_fpv.core](hw/ip/rom_ctrl/dv/formal/rom_ctrl_fpv.core)
- [hw/ip/rom_ctrl/dv/formal/tb.sv](hw/ip/rom_ctrl/dv/formal/tb.sv)
- [hw/ip/rom_ctrl/dv/formal/verify.tcl](hw/ip/rom_ctrl/dv/formal/verify.tcl)
- [hw/ip/rom_ctrl/dv/rom_ctrl_base_sim_cfg.hjson](hw/ip/rom_ctrl/dv/rom_ctrl_base_sim_cfg.hjson)
- [hw/ip/rom_ctrl/dv/rom_ctrl_ifs.core](hw/ip/rom_ctrl/dv/rom_ctrl_ifs.core)
- [hw/ip/rom_ctrl/dv/rom_ctrl_sim.core](hw/ip/rom_ctrl/dv/rom_ctrl_sim.core)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_bound_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_bound_if.sv)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_compare_bound_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_compare_bound_if.sv)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_compare_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_compare_if.sv)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_fsm_bound_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_fsm_bound_if.sv)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_fsm_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_fsm_if.sv)
- [hw/ip/rom_ctrl/dv/tb/rom_ctrl_if.sv](hw/ip/rom_ctrl/dv/tb/rom_ctrl_if.sv)
- [hw/ip/rom_ctrl/dv/tb/tb.sv](hw/ip/rom_ctrl/dv/tb/tb.sv)
- [hw/ip/rom_ctrl/rtl/rom_ctrl.sv](hw/ip/rom_ctrl/rtl/rom_ctrl.sv)
- [hw/ip/rom_ctrl/rtl/rom_ctrl_pkg.sv](hw/ip/rom_ctrl/rtl/rom_ctrl_pkg.sv)
- [hw/ip/rom_ctrl/util/mem.py](hw/ip/rom_ctrl/util/mem.py)
- [hw/ip/rom_ctrl/util/scramble_image.py](hw/ip/rom_ctrl/util/scramble_image.py)
- [hw/ip/rram_ctrl/README.md](hw/ip/rram_ctrl/README.md)
- [hw/ip/rram_ctrl/data/rram_ctrl.hjson](hw/ip/rram_ctrl/data/rram_ctrl.hjson)
- [hw/ip/rram_ctrl/data/rram_ctrl_sec_cm_testplan.hjson](hw/ip/rram_ctrl/data/rram_ctrl_sec_cm_testplan.hjson)
- [hw/ip/rram_ctrl/data/rram_ctrl_testplan.hjson](hw/ip/rram_ctrl/data/rram_ctrl_testplan.hjson)
- [hw/ip/rram_ctrl/doc/interfaces.md](hw/ip/rram_ctrl/doc/interfaces.md)
- [hw/ip/rram_ctrl/doc/programmers_guide.md](hw/ip/rram_ctrl/doc/programmers_guide.md)
- [hw/ip/rram_ctrl/doc/registers.md](hw/ip/rram_ctrl/doc/registers.md)
- [hw/ip/rram_ctrl/doc/rram_organization.svg](hw/ip/rram_ctrl/doc/rram_organization.svg)
- [hw/ip/rram_ctrl/doc/rram_subsystem.svg](hw/ip/rram_ctrl/doc/rram_subsystem.svg)
- [hw/ip/rram_ctrl/doc/theory_of_operation.md](hw/ip/rram_ctrl/doc/theory_of_operation.md)
- [hw/ip/rram_ctrl/rram_ctrl.core](hw/ip/rram_ctrl/rram_ctrl.core)
- [hw/ip/rram_ctrl/rtl/rram_ctrl.sv](hw/ip/rram_ctrl/rtl/rram_ctrl.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_arb.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_arb.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_core_reg_top.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_core_reg_top.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_lcmgr.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_lcmgr.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_mp.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_mp.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_mp_region_sel.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_mp_region_sel.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_otp.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_otp.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_pkg.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_pkg.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_rd.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_rd.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_reg_pkg.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_reg_pkg.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_region_cfg.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_region_cfg.sv)
- [hw/ip/rram_ctrl/rtl/rram_ctrl_wr.sv](hw/ip/rram_ctrl/rtl/rram_ctrl_wr.sv)
- [hw/ip/rram_ctrl/rtl/rram_phy.sv](hw/ip/rram_ctrl/rtl/rram_phy.sv)
- [hw/ip/rram_ctrl/rtl/rram_phy_rd.sv](hw/ip/rram_ctrl/rtl/rram_phy_rd.sv)
- [hw/ip/rram_ctrl/rtl/rram_phy_rd_buffer.sv](hw/ip/rram_ctrl/rtl/rram_phy_rd_buffer.sv)
- [hw/ip/rram_ctrl/rtl/rram_phy_wr.sv](hw/ip/rram_ctrl/rtl/rram_phy_wr.sv)
- [hw/ip/rram_ctrl/rtl/rram_scramble.sv](hw/ip/rram_ctrl/rtl/rram_scramble.sv)
- [hw/ip/spi_device/dv/cov/spi_device_1r1w_unr_cov_excl.el](hw/ip/spi_device/dv/cov/spi_device_1r1w_unr_cov_excl.el)
- [hw/ip/spi_device/dv/cov/spi_device_2p_unr_cov_excl.el](hw/ip/spi_device/dv/cov/spi_device_2p_unr_cov_excl.el)
- [hw/ip/spi_device/rtl/spi_device.sv](hw/ip/spi_device/rtl/spi_device.sv)
- [hw/ip/spi_host/rtl/spi_host_data_fifos.sv](hw/ip/spi_host/rtl/spi_host_data_fifos.sv)
- [hw/ip/spi_host/rtl/spi_host_shift_register.sv](hw/ip/spi_host/rtl/spi_host_shift_register.sv)
- [hw/ip/spi_host/rtl/spi_host_window.sv](hw/ip/spi_host/rtl/spi_host_window.sv)
- [hw/ip/sram_ctrl/data/sram_ctrl.hjson](hw/ip/sram_ctrl/data/sram_ctrl.hjson)
- [hw/ip/sram_ctrl/doc/interfaces.md](hw/ip/sram_ctrl/doc/interfaces.md)
- [hw/ip/sram_ctrl/doc/programmers_guide.md](hw/ip/sram_ctrl/doc/programmers_guide.md)
- [hw/ip/sram_ctrl/doc/theory_of_operation.md](hw/ip/sram_ctrl/doc/theory_of_operation.md)
- [hw/ip/sram_ctrl/rtl/sram_ctrl.sv](hw/ip/sram_ctrl/rtl/sram_ctrl.sv)
- [hw/ip/tlul/adapter_racl.core](hw/ip/tlul/adapter_racl.core)
- [hw/ip/tlul/adapter_sram_racl.core](hw/ip/tlul/adapter_sram_racl.core)
- [hw/ip/tlul/lint/tlul_adapter_racl.vlt](hw/ip/tlul/lint/tlul_adapter_racl.vlt)
- [hw/ip/tlul/lint/tlul_adapter_racl.waiver](hw/ip/tlul/lint/tlul_adapter_racl.waiver)
- [hw/ip/tlul/rtl/tlul_adapter_racl.sv](hw/ip/tlul/rtl/tlul_adapter_racl.sv)
- [hw/ip/tlul/rtl/tlul_adapter_reg_racl.sv](hw/ip/tlul/rtl/tlul_adapter_reg_racl.sv)
- [hw/ip/tlul/rtl/tlul_adapter_sram.sv](hw/ip/tlul/rtl/tlul_adapter_sram.sv)
- [hw/ip/tlul/rtl/tlul_adapter_sram_racl.sv](hw/ip/tlul/rtl/tlul_adapter_sram_racl.sv)
- [hw/ip_templates/otp_ctrl/README.md.tpl](hw/ip_templates/otp_ctrl/README.md.tpl)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/README.md](hw/top_darjeeling/ip_autogen/otp_ctrl/README.md)
- [hw/top_darjeeling/rtl/autogen/darjeeling_pd_aon.sv](hw/top_darjeeling/rtl/autogen/darjeeling_pd_aon.sv)
- [hw/top_earlgrey/formal/top_earlgrey_fpv_prim_cfgs.hjson](hw/top_earlgrey/formal/top_earlgrey_fpv_prim_cfgs.hjson)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/README.md](hw/top_earlgrey/ip_autogen/otp_ctrl/README.md)
- [util/design/data/secded_cfg.hjson](util/design/data/secded_cfg.hjson)
- [util/design/gen-flash-img.py](util/design/gen-flash-img.py)
- [util/design/gen-rram-img.py](util/design/gen-rram-img.py)
- [util/design/secded_gen.py](util/design/secded_gen.py)
- [util/design/test_secded_gen.py](util/design/test_secded_gen.py)

</details>



This section covers the architecture, implementation, verification environment, and host tooling for OpenTitan's memory subsystem IPs. This includes the ROM Controller (`rom_ctrl`), SRAM Controller (`sram_ctrl`) alongside Tile-Link SRAM adapters (`tlul_adapter_sram`), and the Darjeeling-class RRAM Controller (`rram_ctrl`) with its vendor macro interface.

---

## 1. ROM Controller (`rom_ctrl`)

The ROM Controller (`rom_ctrl`) manages the internal boot ROM, ensuring data integrity, confidentiality via address/data scrambling, and boot-time integrity checks using the KMAC hardware accelerator before releasing execution control to the power manager (`pwrmgr`) and key manager (`keymgr`).

### Implementation & Scrambled ROM
The ROM Controller interfaces with a physical ROM primitive (`prim_rom`) and supports hardware scrambling using the PRINCE cipher [hw/ip/rom_ctrl/rtl/rom_ctrl.sv:1-189](). Scrambling protects boot code from physical probing and fault injection. If scrambling is disabled via the `SecDisableScrambling` parameter, a raw 32-bit image is stored with on-the-fly ECC generation [hw/ip/rom_ctrl/rtl/rom_ctrl.sv:71-76]().

When scrambling is enabled, `rom_ctrl` transmits unshared data blocks to the KMAC application interface using a 64-bit request interface with byte enables [hw/ip/rom_ctrl/rtl/rom_ctrl.sv:132-152]().

```mermaid
graph TD
    subgraph "rom_ctrl.sv"
        A["rom_tl_i (TileLink Bus)"] --> B["u_tl_adapter_rom"]
        C["rom_cfg_i"] --> D["gen_rom_scramble_enabled.u_rom"]
        D --> E["prince_cipher"]
        E --> F["kmac_data_o"]
    end
    F --> G["kmac (SHA-3 / cSHAKE)"]
    G --> H["kmac_data_i"]
    H --> I["rom_ctrl_checker"]
    I --> J["pwrmgr_data_o"]
    I --> K["keymgr_data_o"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [hw/ip/rom_ctrl/rtl/rom_ctrl.sv:1-156]()*

### KMAC Digest Check and Boot FSM
During boot, `rom_ctrl` reads the entire contents of the ROM, streams them through the KMAC interface to compute a cryptographic digest, and compares the resulting digest against the expected digest embedded in the top words of the ROM image. 

The finite state machine (`rom_ctrl_fsm`) enforces strict control-flow checks. If a mismatch occurs, or if internal counters and state signals experience faults or unauthorized tampering, the FSM transitions to an invalid state, asserts fatal alerts, and prevents the assertion of `pwrmgr_data_o.done` [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv:13-52]().

### DV Environment and Verification
The `rom_ctrl` verification environment uses UVM with a custom scoreboard (`rom_ctrl_scoreboard`) [hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv:8-44]() and environment configuration (`rom_ctrl_env_cfg`) [hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cfg.sv:5-101](). It tracks requests sent to KMAC (`write_kmac_req`) [hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv:56-108]() and validates incoming responses against backdoor memory reads.

Specialized virtual sequences such as `rom_ctrl_corrupt_sig_fatal_chk_vseq` inject faults into FSM states, address counters, and multiplexer select signals to verify that fatal alerts are correctly raised [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv:5-96]().

```mermaid
graph TD
    subgraph "rom_ctrl_dv_env"
        A["rom_ctrl_virtual_sequencer"] --> B["rom_ctrl_base_vseq"]
        B --> C["rom_ctrl_corrupt_sig_fatal_chk_vseq"]
        D["rom_ctrl_scoreboard"] --> E["write_kmac_req"]
        D --> F["write_kmac_txn"]
        G["rom_ctrl_env_cfg"] --> H["kmac_app_agent_cfg"]
    end
    C --> I["tb.dut.gen_fsm_scramble_enabled.u_checker_fsm"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv:8-66](), [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv:5-27]()ခင်*

### Image Scrambling Tooling (`scramble_image.py`)
Host-side ROM and SRAM images are scrambled prior to flashing or simulation loading using `hw/ip/rom_ctrl/util/scramble_image.py`. This script reads top-level HJSON configuration files and secret parameters to apply PRINCE encryption and SECDED ECC generation matching the hardware configuration [hw/ip/rom_ctrl/util/scramble_image.py:29-71]().

---

## 2. SRAM Controller & TL-UL Adapters (`sram_ctrl`)

The SRAM controller (`sram_ctrl`) manages internal single-port RAM primitives (`prim_ram_1p_scr`), providing address/data scrambling, execution permission checks (`otp_en_sram_ifetch_i`), sideloaded encryption keys from OTP, and life-cycle escalation bindings [hw/ip/sram_ctrl/rtl/sram_ctrl.sv:10-84]().

### Tile-Link SRAM Adapter (`tlul_adapter_sram`)
The Tile-Link UL adapter (`tlul_adapter_sram`) bridges standard TL-UL host requests to SRAM-like memory interfaces. 

```mermaid
graph TD
    subgraph "tlul_adapter_sram.sv"
        A["tl_h2d_t (A Channel)"] --> B["tlul_adapter_sram"]
        B --> C["req_o"]
        B --> D["we_o"]
        B --> E["addr_o"]
        B --> F["wdata_o"]
        G["rdata_i"] --> B
        H["rvalid_i"] --> B
        B --> I["tl_d2h_t (D Channel)"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [hw/ip/tlul/rtl/tlul_adapter_sram.sv:60-116]()*

Key behaviors of `tlul_adapter_sram`:
- **Timing Decoupling**: There is no combinational path between A channel input signals (including `a_valid`) and `a_ready` to prevent long timing paths [hw/ip/tlul/rtl/tlul_adapter_sram.sv:14-20]().
- **Error Responses**: If the underlying memory is not ready (`gnt_i` is low) or protocol/integrity errors occur, the adapter can generate D channel error responses locally without forwarding requests to the memory primitive [hw/ip/tlul/rtl/tlul_adapter_sram.sv:21-27]().
- **RACL Integration**: Supports Register Access Control Lists (RACL) and policy filtering for multi-master isolation [hw/ip/sram_ctrl/rtl/sram_ctrl.sv:38-66]().

---

## 3. RRAM Controller and Macro (`rram_ctrl`)

The RRAM controller (`rram_ctrl`) manages integrated non-volatile resistive RAM (RRAM) memories designed for Darjeeling-class chips. It provides memory-mapped read access (`host_tl`) and configuration/operation access (`core_tl`) [hw/ip/rram_ctrl/rtl/rram_ctrl.sv:19-55]().

### Architecture and Interfaces
The controller interfaces with a third-party RRAM macro and handles the following subsystems:
- **Partitions**: Distinguishes between data and info partitions, supporting page-level memory protection and ECC [hw/ip/rram_ctrl/data/rram_ctrl.hjson:8-16]().
- **OTP Emulation**: Manages read, write, and zeroize requests directed to the emulated OTP region within RRAM via a read-set-write algorithm [hw/ip/rram_ctrl/data/rram_ctrl.hjson:13-14]().
- **Life Cycle and RMA**: Integrates with the Life Cycle Controller to handle `rma_req_i`, seed loading, and secure wipe operations [hw/ip/rram_ctrl/rtl/rram_ctrl.sv:41-68]().
- **Sideload Keys**: Interfaces with `otp_ctrl` for scrambled memory keys [hw/ip/rram_ctrl/rtl/rram_ctrl.sv:57-61]().

```mermaid
graph TD
    subgraph "rram_ctrl.sv"
        A["core_tl_i / host_tl_i"] --> B["rram_ctrl_core"]
        C["lc_creator_seed_sw_rw_en_i"] --> D["rram_ctrl_lcmgr"]
        E["otp_macro_i"] --> F["rram_ctrl_otp"]
        B --> G["rram_ctrl_arb"]
        D --> G
        F --> G
        G --> H["rram_macro_o (RRAM Macro)"]
    end
    H --> I["rram_macro_i"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [hw/ip/rram_ctrl/rtl/rram_ctrl.sv:19-85]()*

---

## Sources
- [hw/ip/rram_ctrl/data/rram_ctrl.hjson]()
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_scoreboard.sv]()
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_corrupt_sig_fatal_chk_vseq.sv]()
- [hw/ip/rram_ctrl/rtl/rram_ctrl.sv]()
- [hw/ip/rom_ctrl/rtl/rom_ctrl.sv]()
- [hw/ip/rram_ctrl/doc/registers.md]()
- [hw/ip/sram_ctrl/rtl/sram_ctrl.sv]()
- [hw/ip/rom_ctrl/dv/env/rom_ctrl_env_cfg.sv]()
- [hw/ip/rom_ctrl/dv/env/seq_lib/rom_ctrl_base_vseq.sv]()
- [hw/ip/rom_ctrl/util/scramble_image.py]()
- [hw/ip/tlul/rtl/tlul_adapter_sram.sv]()
- [hw/ip/rom_ctrl/dv/cov/rom_ctrl_cov_excl.el]()

---

# Page: Lifecycle Controller and OTP

# Lifecycle Controller and OTP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/cip_lib/cip_base_scoreboard.sv](hw/dv/sv/cip_lib/cip_base_scoreboard.sv)
- [hw/dv/sv/kmac_app_agent/kmac_app_if.sv](hw/dv/sv/kmac_app_agent/kmac_app_if.sv)
- [hw/ip/lc_ctrl/data/lc_ctrl.hjson](hw/ip/lc_ctrl/data/lc_ctrl.hjson)
- [hw/ip/lc_ctrl/doc/interfaces.md](hw/ip/lc_ctrl/doc/interfaces.md)
- [hw/ip/lc_ctrl/doc/lc_ctrl_function_signals_table.md](hw/ip/lc_ctrl/doc/lc_ctrl_function_signals_table.md)
- [hw/ip/lc_ctrl/doc/registers.md](hw/ip/lc_ctrl/doc/registers.md)
- [hw/ip/lc_ctrl/doc/theory_of_operation.md](hw/ip/lc_ctrl/doc/theory_of_operation.md)
- [hw/ip/lc_ctrl/dv/env/lc_ctrl_env_pkg.sv](hw/ip/lc_ctrl/dv/env/lc_ctrl_env_pkg.sv)
- [hw/ip/lc_ctrl/dv/env/lc_ctrl_if.sv](hw/ip/lc_ctrl/dv/env/lc_ctrl_if.sv)
- [hw/ip/lc_ctrl/dv/lc_ctrl_sim.core](hw/ip/lc_ctrl/dv/lc_ctrl_sim.core)
- [hw/ip/lc_ctrl/dv/sva/lc_ctrl_bind.sv](hw/ip/lc_ctrl/dv/sva/lc_ctrl_bind.sv)
- [hw/ip/lc_ctrl/dv/tb.sv](hw/ip/lc_ctrl/dv/tb.sv)
- [hw/ip/lc_ctrl/rtl/lc_ctrl.sv](hw/ip/lc_ctrl/rtl/lc_ctrl.sv)
- [hw/ip/lc_ctrl/rtl/lc_ctrl_fsm.sv](hw/ip/lc_ctrl/rtl/lc_ctrl_fsm.sv)
- [hw/ip_templates/otp_ctrl/data/otp_ctrl.hjson.tpl](hw/ip_templates/otp_ctrl/data/otp_ctrl.hjson.tpl)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg](hw/ip_templates/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_dai_fsm.svg](hw/ip_templates/otp_ctrl/doc/otp_ctrl_dai_fsm.svg)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_digests.md.tpl](hw/ip_templates/otp_ctrl/doc/otp_ctrl_digests.md.tpl)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_field_descriptions.md.tpl](hw/ip_templates/otp_ctrl/doc/otp_ctrl_field_descriptions.md.tpl)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_mmap.md.tpl](hw/ip_templates/otp_ctrl/doc/otp_ctrl_mmap.md.tpl)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_partitions.md.tpl](hw/ip_templates/otp_ctrl/doc/otp_ctrl_partitions.md.tpl)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg](hw/ip_templates/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg)
- [hw/ip_templates/otp_ctrl/doc/programmers_guide.md](hw/ip_templates/otp_ctrl/doc/programmers_guide.md)
- [hw/ip_templates/otp_ctrl/doc/theory_of_operation.md](hw/ip_templates/otp_ctrl/doc/theory_of_operation.md)
- [hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/ip_templates/otp_ctrl/rtl/otp_ctrl.sv.tpl](hw/ip_templates/otp_ctrl/rtl/otp_ctrl.sv.tpl)
- [hw/ip_templates/otp_ctrl/rtl/otp_ctrl_part_pkg.sv.tpl](hw/ip_templates/otp_ctrl/rtl/otp_ctrl_part_pkg.sv.tpl)
- [hw/top_darjeeling/data/autogen/top_darjeeling.secrets.testing.gen.hjson](hw/top_darjeeling/data/autogen/top_darjeeling.secrets.testing.gen.hjson)
- [hw/top_darjeeling/data/otp/otp_ctrl_mmap.hjson](hw/top_darjeeling/data/otp/otp_ctrl_mmap.hjson)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/data/otp_ctrl.hjson](hw/top_darjeeling/ip_autogen/otp_ctrl/data/otp_ctrl.hjson)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/data/top_darjeeling_otp_ctrl.ipconfig.hjson](hw/top_darjeeling/ip_autogen/otp_ctrl/data/top_darjeeling_otp_ctrl.ipconfig.hjson)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_dai_fsm.svg](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_dai_fsm.svg)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_digests.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_digests.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_field_descriptions.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_field_descriptions.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_mmap.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_mmap.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_partitions.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_partitions.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/programmers_guide.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/programmers_guide.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/registers.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/registers.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/theory_of_operation.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/theory_of_operation.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_core_reg_top.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_core_reg_top.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_part_pkg.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_part_pkg.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_reg_pkg.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/rtl/otp_ctrl_reg_pkg.sv)
- [hw/top_darjeeling/rtl/autogen/testing/top_darjeeling_rnd_cnst_pkg.sv](hw/top_darjeeling/rtl/autogen/testing/top_darjeeling_rnd_cnst_pkg.sv)
- [hw/top_earlgrey/data/autogen/top_earlgrey.secrets.testing.gen.hjson](hw/top_earlgrey/data/autogen/top_earlgrey.secrets.testing.gen.hjson)
- [hw/top_earlgrey/data/otp/otp_ctrl_mmap.hjson](hw/top_earlgrey/data/otp/otp_ctrl_mmap.hjson)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/data/otp_ctrl.hjson](hw/top_earlgrey/ip_autogen/otp_ctrl/data/otp_ctrl.hjson)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/data/top_earlgrey_otp_ctrl.ipconfig.hjson](hw/top_earlgrey/ip_autogen/otp_ctrl/data/top_earlgrey_otp_ctrl.ipconfig.hjson)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_digests.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_digests.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_field_descriptions.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_field_descriptions.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_mmap.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_mmap.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_partitions.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_partitions.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/programmers_guide.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/programmers_guide.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/registers.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/registers.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/theory_of_operation.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/theory_of_operation.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_core_reg_top.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_core_reg_top.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_part_pkg.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_part_pkg.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_reg_pkg.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl_reg_pkg.sv)
- [hw/top_earlgrey/rtl/autogen/testing/top_earlgrey_rnd_cnst_pkg.sv](hw/top_earlgrey/rtl/autogen/testing/top_earlgrey_rnd_cnst_pkg.sv)
- [sw/host/ot_hal/src/dif/otp_ctrl.rs](sw/host/ot_hal/src/dif/otp_ctrl.rs)
- [util/design/lib/OtpMemMap.py](util/design/lib/OtpMemMap.py)

</details>



## Purpose and Scope

The Lifecycle Controller (`lc_ctrl`) and One-Time Programmable Controller (`otp_ctrl`) form the root of trust (RoT) hardware security foundation in OpenTitan. The Lifecycle Controller manages chip lifecycle states, enforces security transitions, and broadcasts multi-bit encoded qualification signals (`lc_tx_t`) to gate access to processors, key managers, non-volatile memory (NVM/Flash), and debug infrastructure. The OTP Controller provides an abstraction layer over the proprietary OTP memory macro, managing logical partitions, ECC, scrambling, hardware digest verification, and direct access interfaces (DAI). 

This page details the RTL implementation, FSM state encodings, top-level autogenerated instances, memory mapping (`OtpMemMap.py`), and secret parameter generation pipelines.

Sources: `[hw/ip/lc_ctrl/rtl/lc_ctrl.sv](), [hw/ip/lc_ctrl/data/lc_ctrl.hjson](), [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv](), [hw/top_darjeeling/ip_otp_ctrl/data/otp_ctrl.hjson]()`

---

## 1. Lifecycle Controller (`lc_ctrl`) Architecture and FSM

The `lc_ctrl` module (`hw/ip/lc_ctrl/rtl/lc_ctrl.sv`) coordinates state transitions between manufacturing, prototyping, provisioning, and production phases. It interfaces with a JTAG TAP or TL-UL DMI interface, an OTP programming interface, and a KMAC hashing interface for secure token verification during raw unlocks [hw/ip/lc_ctrl/rtl/lc_ctrl.sv:10-126]().

### Lifecycle State Encoding and Qualification Signals
Lifecycle states are redundantly encoded using multi-bit values to prevent fault injection (FI) attacks. The controller broadcasts these encoded signals (`lc_tx_t`) across the SoC to control subsystem functionality:
* `lc_cpu_en_o`: Enables the RISC-V core (`rv_core_ibex`).
* `lc_keymgr_en_o`: Enables the Key Manager (`keymgr_dpe`).
* `lc_hw_debug_en_o`: Enables hardware debugging via RV_DM.
* `lc_escalate_en_o`: Triggers immediate system-wide wiping/scraping upon alert escalation.

```mermaid
graph TD
  subgraph "CodeEntitySpace"
    LC[lc_ctrl.sv] --> REG[lc_ctrl_reg_pkg.sv]
    LC --> ST[lc_ctrl_state_pkg.sv]
    LC --> JTAG[jtag_pkg]
    LC --> OTP_REQ[lc_otp_program_o]
    LC --> KMAC[kmac_data_o]
    LC --> BROADCAST[lc_cpu_en_o / lc_keymgr_en_o]
  end
  subgraph "NaturalLanguageSpace"
    NL_LC["Lifecycle Controller FSM"] --> NL_State["State Transition & Token Validation"]
    NL_State --> NL_Qual["Multi-bit Qualification Broadcast"]
  end
  NL_LC -.-> LC
  NL_Qual -.-> BROADCAST
```
Sources: `[hw/ip/lc_ctrl/rtl/lc_ctrl.sv](), [hw/ip/lc_ctrl/dv/tb.sv]()`

---

## 2. OTP Controller (`otp_ctrl`) Template and Autogen Instances

The OTP controller is implemented as an IP template (`hw/ip_templates/otp_ctrl/`) that is instantiated and customized per top-level design (`top_earlgrey`, `top_darjeeling`) via `topgen.py`. 

### RTL Structure and Data Flow
The top-level instance (`otp_ctrl.sv`) receives configuration parameters, bus interfaces (`core_tl_i`), power manager requests (`pwr_otp_i`), lifecycle programming requests (`lc_otp_program_i`), and scrambling key requests [hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv:10-96]().

```mermaid
graph TD
  subgraph "CodeEntitySpace"
    TOP[otp_ctrl.sv] --> MACRO[otp_ctrl_macro]
    TOP --> PART[otp_ctrl_part_pkg.sv]
    TOP --> REG[otp_ctrl_reg_pkg.sv]
    TOP --> EDN[edn_o / edn_i]
    TOP --> SLAD[sram_otp_key_i / nvm_otp_key_i]
  end
  subgraph "NaturalLanguageSpace"
    NL_OTP["OTP Controller IP Template"] --> NL_Map["Partition Buffering & Scrambling"]
    NL_Map --> NL_Dai["Direct Access Interface & Background Checks"]
  end
  NL_OTP -.-> TOP
  NL_Dai -.-> MACRO
```
Sources: `[hw/top_earlgrey/ip_autogen/otp_ctrl/rtl/otp_ctrl.sv](), [hw/top_earlgrey/ip_autogen/otp_ctrl/data/otp_ctrl.hjson]()`

---

## 3. OTP Memory Map and Python Generation (`OtpMemMap.py`)

The memory map of the OTP array is governed by `util/design/lib/OtpMemMap.py`, which parses the partition specifications in `otp_ctrl_mmap.hjson` [hw/top_earlgrey/data/otp/otp_ctrl_mmap.hjson](). 

### Partition Structure
An OTP memory map is partitioned into logically isolated regions with specific access controls:
* **Vendor Test (`VENDOR_TEST`)**: Unbuffered partition for manufacturing smoke checks.
* **Creator Software Config (`CREATOR_SW_CFG`)**: Stores AST configurations, ROM execution parameters, and signature verification flags.
* **Owner Software Config (`OWNER_SW_CFG`)**: Stores owner boot policy and lifecycle parameters.
* **Secret Partitions (`SECRET0`, `SECRET1`, `SECRET2`, `SECRET3`)**: Scrambled partitions containing key material for SRAM, NVM, and OTBN.
* **Lifecycle Partition (`LIFE_CYCLE`)**: Manages lifecycle transition state and transition counters (`LC_STATE` and `LC_CNT`).

Sources: `[util/design/lib/OtpMemMap.py](), [hw/top_earlgrey/data/otp/otp_ctrl_mmap.hjson]()`

---

## 4. Image Generation and Secrets HJSON

Compile-time secrets and pseudo-random constants are injected into the top-level design via autogenerated HJSON files such as `top_earlgrey.secrets.testing.gen.hjson` [hw/top_earlgrey/data/autogen/top_earlgrey.secrets.testing.gen.hjson:1-27]().

### Parameters and Seeds
The topgen pipeline (`util/topgen.py`) consumes the chip specification and outputs random constants for scrambling keys (`RndCnstScrmblKey0`, `RndCnstScrmblKey1`), digest constants (`RndCnstDigestConst0`), and initial vectors [hw/top_earlgrey/data/autogen/top_earlgrey.secrets.testing.gen.hjson:74-142]():

```json
{
  seed:
  {
    topgen_seed: { seed_mode: testing, value: 29644012399843606761155865046213904595566399179946856377972331600428548641958 }
    otp_img_seed: { seed_mode: testing, value: 52408960416235844780753299194502148156786072650816676092165912261205302331741 }
  }
  module:
  [
    {
      name: otp_ctrl
      param_list:
      [
        {
          name: RndCnstScrmblKey0
          default: 0xf9089cf2787c6c14b7d1a6c0618e831f
        }
      ]
    }
  ]
}
```
Sources: `[hw/top_earlgrey/data/autogen/top_earlgrey.secrets.testing.gen.hjson:1-125]()`

---

# Page: IP Templates, RACL and SoC Integration

# IP Templates, RACL and SoC Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/i2c/rtl/i2c_reg_top.sv](hw/ip/i2c/rtl/i2c_reg_top.sv)
- [hw/ip/mbx/rtl/mbx_soc_reg_top.sv](hw/ip/mbx/rtl/mbx_soc_reg_top.sv)
- [hw/ip/prim/lint/prim_racl_error_arb.waiver](hw/ip/prim/lint/prim_racl_error_arb.waiver)
- [hw/ip/prim/prim_racl_error_arb.core](hw/ip/prim/prim_racl_error_arb.core)
- [hw/ip/spi_device/rtl/spi_device_reg_top.sv](hw/ip/spi_device/rtl/spi_device_reg_top.sv)
- [hw/ip/spi_host/rtl/spi_host_reg_top.sv](hw/ip/spi_host/rtl/spi_host_reg_top.sv)
- [hw/ip/sram_ctrl/rtl/sram_ctrl_regs_reg_top.sv](hw/ip/sram_ctrl/rtl/sram_ctrl_regs_reg_top.sv)
- [hw/ip/uart/rtl/uart_reg_top.sv](hw/ip/uart/rtl/uart_reg_top.sv)
- [hw/ip_templates/racl_ctrl/data/racl_ctrl.hjson.tpl](hw/ip_templates/racl_ctrl/data/racl_ctrl.hjson.tpl)
- [hw/ip_templates/racl_ctrl/data/racl_ctrl.tpldesc.hjson](hw/ip_templates/racl_ctrl/data/racl_ctrl.tpldesc.hjson)
- [hw/ip_templates/racl_ctrl/doc/interfaces.md.tpl](hw/ip_templates/racl_ctrl/doc/interfaces.md.tpl)
- [hw/ip_templates/racl_ctrl/doc/registers.md.tpl](hw/ip_templates/racl_ctrl/doc/registers.md.tpl)
- [hw/ip_templates/racl_ctrl/lint/racl_ctrl.waiver.tpl](hw/ip_templates/racl_ctrl/lint/racl_ctrl.waiver.tpl)
- [hw/ip_templates/racl_ctrl/racl_ctrl.core.tpl](hw/ip_templates/racl_ctrl/racl_ctrl.core.tpl)
- [hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl](hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl)
- [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl](hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl)
- [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl](hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/data/racl_ctrl.hjson](hw/top_darjeeling/ip_autogen/racl_ctrl/data/racl_ctrl.hjson)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/data/top_darjeeling_racl_ctrl.ipconfig.hjson](hw/top_darjeeling/ip_autogen/racl_ctrl/data/top_darjeeling_racl_ctrl.ipconfig.hjson)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/doc/registers.md](hw/top_darjeeling/ip_autogen/racl_ctrl/doc/registers.md)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/lint/racl_ctrl.waiver](hw/top_darjeeling/ip_autogen/racl_ctrl/lint/racl_ctrl.waiver)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/racl_ctrl.core](hw/top_darjeeling/ip_autogen/racl_ctrl/racl_ctrl.core)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_pkg.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_pkg.sv)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_top.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_top.sv)
- [hw/top_darjeeling/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson](hw/top_darjeeling/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson)
- [hw/top_darjeeling/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv](hw/top_darjeeling/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv)
- [hw/top_earlgrey/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson](hw/top_earlgrey/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson)
- [hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv](hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv)
- [hw/top_englishbreakfast/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson](hw/top_englishbreakfast/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson)
- [hw/top_englishbreakfast/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv](hw/top_englishbreakfast/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv)
- [util/reggen/reg_top.sv.tpl](util/reggen/reg_top.sv.tpl)

</details>



## Purpose and Scope

OpenTitan uses generalized, parameterized IP templates located under `hw/ip_templates/` that are rendered, instantiated, and customized per top-level architecture (such as Earl Grey, Darjeeling, and English Breakfast) using the `ipgen` and `topgen` autogeneration pipelines. This page provides a high-level overview of these templated IP blocks, the Register Access Control List (RACL) infrastructure enforcing fine-grained hardware security policies, and SoC-facing integration modules like the Ibex core wrapper and SoC proxies.

For detailed technical specifications, verification environments, and register maps, refer to the child pages:
- [RACL Control and Access Range Check](#3.3.1)
- [Ibex Core Wrapper and SoC Proxy](#3.3.2)
- [Analog Sensor Top (AST) and Chip-Level Wrappers](#3.3.3)

Sources: [hw/ip_templates/racl_ctrl/data/racl_ctrl.hjson.tpl](), [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl]()

---

## 3.3.1 RACL Control and Access Range Check

Register Access Control List (RACL) policies provide hardware-enforced security domains over TileLink-UL (`tlul`) bus transactions, restricting read and write permissions to configuration registers and internal memory windows based on transaction attributes (such as the issuing host or privilege level). 

The `racl_ctrl` IP template (`hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl`) generates the central policy distribution unit for a chip top. It instantiates shadowed control registers (`POLICY_*_SHADOWED`) that hold read and write permission bitmasks and broadcasts them via the `top_racl_pkg::racl_policy_vec_t` inter-signal interface (`[hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl:29-29]()`). Concurrently, the `ac_range_check` IP blocks evaluate physical address ranges to assign appropriate RACL role selectors to incoming bus transactions.

```mermaid
title "RACL Infrastructure and Policy Distribution"
graph TD
    subgraph "Code Entity Space"
        RC["racl_ctrl.sv.tpl"] -->|racl_policies_o| RP["top_racl_pkg::racl_policy_vec_t"]
        RP -->|Distributed Policy Vector| RT["reg_top.sv"]
        AC["ac_range_check.sv"] -->|Address Range Match| TL["tlul_socket_1n"]
    end
    subgraph "Function"
        RC -->|Central Register Config| Security["Fine-Grained Bus Access Control"]
        AC -->|Range Verification| Security
    end
```
Sources: [hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl:1-34](), [hw/ip_templates/racl_ctrl/data/racl_ctrl.hjson.tpl:83-92]()

For details on policy generation tools (`raclgen`), the `racl_ctrl` DV environment, and the `ac_range_check` scoreboard, see [RACL Control and Access Range Check](#3.3.1).

---

## 3.3.2 Ibex Core Wrapper and SoC Proxy

The application and control processor for OpenTitan is the lowRISC Ibex RISC-V core, integrated into the SoC via the `rv_core_ibex` IP template (`hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl`). This wrapper translates Ibex's instruction and data interfaces into TileLink-UL host ports (`corei_tl_h_o`, `cored_tl_h_o`), manages lockstep operation, handles debug requests via the RISC-V Debug Module (`rv_dm`), and interfaces with the power manager and lifecycle controller (`lc_cpu_en_i`) (`[hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:97-136]()`).

In multi-core or complex multi-domain architectures such as Darjeeling, the `soc_proxy` module acts as an auxiliary bridge handling external SoC interrupts, alerts, and system resets between the Root of Trust subsystem and the host system.

```mermaid
title "Ibex Core Wrapper and Bus Interfaces"
graph TD
    subgraph "Code Entity Space"
        IBEX["rv_core_ibex.sv.tpl"] -->|Instruction TL-UL| CI["corei_tl_h_o"]
        IBEX -->|Data TL-UL| CD["cored_tl_h_o"]
        IBEX -->|Configuration Bus| CFG["cfg_tl_d_i"]
        PROXY["soc_proxy"] -->|External Interrupts/Resets| IBEX
    end
    subgraph "System Integration"
        CI -->|TileLink Bus| XBAR["crossbar"]
        CD -->|TileLink Bus| XBAR
    end
```
Sources: [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:97-145](), [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:47-56]()

For details on parameterizing address translation, non-maskable interrupts (NMI), fetch enables, vendored Ibex sources, and the Darjeeling `soc_proxy`, see [Ibex Core Wrapper and SoC Proxy](#3.3.2).

---

## 3.3.3 Analog Sensor Top (AST) and Chip-Level Wrappers

Chip-level integration brings together digital IP blocks, memory macros, and analog subsystems. The Analog Sensor Top (`ast`) serves as the primary analog block providing clock generation, voltage references, temperature sensors, glitch detectors, and entropy-source support. 

At the top level, the `chip_if` DV interface, padring instances, and target-specific wrappers (such as `chip_asic`, `chip_cw340`, and `verilator`) encapsulate the design for target platforms. Synthesis, placement, and timing closure are governed by strict Synopsys Design Constraints (`SDC`) and Xilinx Design Constraints (`XDC`) scripts.

```mermaid
title "Chip-Level Wrapper and AST Integration"
graph TD
    subgraph "Code Entity Space"
        AST["ast (Analog Sensor Top)"] -->|Clock & Voltage References| PM["pwr_mgr / rst_mgr"]
        PAD["padring"] -->|Chip I/O Signals| IF["chip_if"]
        TOP["chip_cw340 / chip_asic"] -->|Instantiates| AST
        TOP -->|Instantiates| PAD
    end
    subgraph "Target Execution"
        TOP -->|Synthesis & SDC/XDC| FPGA["CW310 / CW340 FPGA"]
        TOP -->|Simulation Model| VERILATOR["Verilator Sim"]
    end
```
Sources: [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:42-46]()

For details on the AST analog block model, `chip_if` drivers, padring configurations, and target wrappers, see [Analog Sensor Top (AST) and Chip-Level Wrappers](#3.3.3).

---

# Page: RACL Control and Access Range Check

# RACL Control and Access Range Check

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/i2c/rtl/i2c_reg_top.sv](hw/ip/i2c/rtl/i2c_reg_top.sv)
- [hw/ip/mbx/rtl/mbx_soc_reg_top.sv](hw/ip/mbx/rtl/mbx_soc_reg_top.sv)
- [hw/ip/prim/lint/prim_racl_error_arb.waiver](hw/ip/prim/lint/prim_racl_error_arb.waiver)
- [hw/ip/prim/prim_racl_error_arb.core](hw/ip/prim/prim_racl_error_arb.core)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env.core](hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env.core)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env_cfg.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env_cfg.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env_pkg.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_base_env_pkg.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_env.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_env.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_env_cov.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_env_cov.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_env_wrapper_cfg.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_env_wrapper_cfg.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_error_arb_predictor.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_error_arb_predictor.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_policies_if.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_policies_if.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_reg_window.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_reg_window.sv)
- [hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv](hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent.core](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent.core)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent_cfg.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent_cfg.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent_pkg.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_agent_pkg.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_driver.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_driver.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_if.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_if.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_item.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_item.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_monitor.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_monitor.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_sequencer.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_sequencer.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_vec_driver_item.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_vec_driver_item.sv)
- [hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_vec_item.sv](hw/ip/racl_ctrl/dv/env/racl_error_log_agent/racl_error_log_vec_item.sv)
- [hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv](hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv)
- [hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_smoke_vseq.sv](hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_smoke_vseq.sv)
- [hw/ip/racl_ctrl/dv/tests/racl_ctrl_base_test.sv](hw/ip/racl_ctrl/dv/tests/racl_ctrl_base_test.sv)
- [hw/ip/racl_ctrl/dv/tests/racl_ctrl_test.core](hw/ip/racl_ctrl/dv/tests/racl_ctrl_test.core)
- [hw/ip/racl_ctrl/dv/tests/racl_ctrl_test_pkg.sv](hw/ip/racl_ctrl/dv/tests/racl_ctrl_test_pkg.sv)
- [hw/ip/spi_device/rtl/spi_device_reg_top.sv](hw/ip/spi_device/rtl/spi_device_reg_top.sv)
- [hw/ip/spi_host/rtl/spi_host_reg_top.sv](hw/ip/spi_host/rtl/spi_host_reg_top.sv)
- [hw/ip/sram_ctrl/rtl/sram_ctrl_regs_reg_top.sv](hw/ip/sram_ctrl/rtl/sram_ctrl_regs_reg_top.sv)
- [hw/ip/uart/rtl/uart_reg_top.sv](hw/ip/uart/rtl/uart_reg_top.sv)
- [hw/ip_templates/ac_range_check/data/ac_range_check.hjson.tpl](hw/ip_templates/ac_range_check/data/ac_range_check.hjson.tpl)
- [hw/ip_templates/ac_range_check/data/ac_range_check_testplan.hjson](hw/ip_templates/ac_range_check/data/ac_range_check_testplan.hjson)
- [hw/ip_templates/ac_range_check/dv/README.md.tpl](hw/ip_templates/ac_range_check/dv/README.md.tpl)
- [hw/ip_templates/ac_range_check/dv/ac_range_check_sim.core.tpl](hw/ip_templates/ac_range_check/dv/ac_range_check_sim.core.tpl)
- [hw/ip_templates/ac_range_check/dv/ac_range_check_sim_cfg.hjson.tpl](hw/ip_templates/ac_range_check/dv/ac_range_check_sim_cfg.hjson.tpl)
- [hw/ip_templates/ac_range_check/dv/doc/tb.svg](hw/ip_templates/ac_range_check/dv/doc/tb.svg)
- [hw/ip_templates/ac_range_check/dv/env/ac_range_check_env.core.tpl](hw/ip_templates/ac_range_check/dv/env/ac_range_check_env.core.tpl)
- [hw/ip_templates/ac_range_check/dv/env/ac_range_check_env_pkg.sv.tpl](hw/ip_templates/ac_range_check/dv/env/ac_range_check_env_pkg.sv.tpl)
- [hw/ip_templates/ac_range_check/dv/sva/ac_range_check_sva.core.tpl](hw/ip_templates/ac_range_check/dv/sva/ac_range_check_sva.core.tpl)
- [hw/ip_templates/ac_range_check/dv/tb/tb.sv.tpl](hw/ip_templates/ac_range_check/dv/tb/tb.sv.tpl)
- [hw/ip_templates/ac_range_check/dv/tests/ac_range_check_test.core.tpl](hw/ip_templates/ac_range_check/dv/tests/ac_range_check_test.core.tpl)
- [hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl](hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl)
- [hw/ip_templates/racl_ctrl/data/racl_ctrl.hjson.tpl](hw/ip_templates/racl_ctrl/data/racl_ctrl.hjson.tpl)
- [hw/ip_templates/racl_ctrl/data/racl_ctrl.tpldesc.hjson](hw/ip_templates/racl_ctrl/data/racl_ctrl.tpldesc.hjson)
- [hw/ip_templates/racl_ctrl/doc/interfaces.md.tpl](hw/ip_templates/racl_ctrl/doc/interfaces.md.tpl)
- [hw/ip_templates/racl_ctrl/doc/registers.md.tpl](hw/ip_templates/racl_ctrl/doc/registers.md.tpl)
- [hw/ip_templates/racl_ctrl/dv/racl_ctrl_sim.core.tpl](hw/ip_templates/racl_ctrl/dv/racl_ctrl_sim.core.tpl)
- [hw/ip_templates/racl_ctrl/dv/tb.sv.tpl](hw/ip_templates/racl_ctrl/dv/tb.sv.tpl)
- [hw/ip_templates/racl_ctrl/lint/racl_ctrl.waiver.tpl](hw/ip_templates/racl_ctrl/lint/racl_ctrl.waiver.tpl)
- [hw/ip_templates/racl_ctrl/racl_ctrl.core.tpl](hw/ip_templates/racl_ctrl/racl_ctrl.core.tpl)
- [hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl](hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl)
- [hw/top_darjeeling/ip_autogen/ac_range_check/data/ac_range_check.hjson](hw/top_darjeeling/ip_autogen/ac_range_check/data/ac_range_check.hjson)
- [hw/top_darjeeling/ip_autogen/ac_range_check/data/ac_range_check_testplan.hjson](hw/top_darjeeling/ip_autogen/ac_range_check/data/ac_range_check_testplan.hjson)
- [hw/top_darjeeling/ip_autogen/ac_range_check/doc/interfaces.md](hw/top_darjeeling/ip_autogen/ac_range_check/doc/interfaces.md)
- [hw/top_darjeeling/ip_autogen/ac_range_check/doc/registers.md](hw/top_darjeeling/ip_autogen/ac_range_check/doc/registers.md)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/README.md](hw/top_darjeeling/ip_autogen/ac_range_check/dv/README.md)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/ac_range_check_sim_cfg.hjson](hw/top_darjeeling/ip_autogen/ac_range_check/dv/ac_range_check_sim_cfg.hjson)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/doc/tb.svg](hw/top_darjeeling/ip_autogen/ac_range_check/dv/doc/tb.svg)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env.core](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env.core)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_cfg.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_cfg.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_cov.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_cov.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_pkg.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_env_pkg.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_predictor.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_predictor.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_virtual_sequencer.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_virtual_sequencer.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_base_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_base_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_bypass_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_bypass_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_common_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_common_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_lock_range_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_lock_range_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_smoke_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_smoke_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_stress_all_vseq.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_stress_all_vseq.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_vseq_list.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/seq_lib/ac_range_check_vseq_list.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/tb/tb.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/tb/tb.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/dv/tests/ac_range_check_base_test.sv](hw/top_darjeeling/ip_autogen/ac_range_check/dv/tests/ac_range_check_base_test.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv](hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check_reg_pkg.sv](hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check_reg_pkg.sv)
- [hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check_reg_top.sv](hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check_reg_top.sv)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/data/racl_ctrl.hjson](hw/top_darjeeling/ip_autogen/racl_ctrl/data/racl_ctrl.hjson)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/data/top_darjeeling_racl_ctrl.ipconfig.hjson](hw/top_darjeeling/ip_autogen/racl_ctrl/data/top_darjeeling_racl_ctrl.ipconfig.hjson)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/doc/registers.md](hw/top_darjeeling/ip_autogen/racl_ctrl/doc/registers.md)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/dv/racl_ctrl_sim.core](hw/top_darjeeling/ip_autogen/racl_ctrl/dv/racl_ctrl_sim.core)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/dv/tb.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/dv/tb.sv)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/lint/racl_ctrl.waiver](hw/top_darjeeling/ip_autogen/racl_ctrl/lint/racl_ctrl.waiver)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/racl_ctrl.core](hw/top_darjeeling/ip_autogen/racl_ctrl/racl_ctrl.core)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_pkg.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_pkg.sv)
- [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_top.sv](hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl_reg_top.sv)
- [hw/top_darjeeling/rtl/autogen/top_racl_pkg.sv](hw/top_darjeeling/rtl/autogen/top_racl_pkg.sv)
- [hw/top_earlgrey/rtl/autogen/top_racl_pkg.sv](hw/top_earlgrey/rtl/autogen/top_racl_pkg.sv)
- [hw/top_englishbreakfast/rtl/autogen/top_racl_pkg.sv](hw/top_englishbreakfast/rtl/autogen/top_racl_pkg.sv)
- [util/raclgen.py](util/raclgen.py)
- [util/raclgen/lib.py](util/raclgen/lib.py)
- [util/reggen/reg_top.sv.tpl](util/reggen/reg_top.sv.tpl)
- [util/topgen/templates/top_racl_pkg.sv.tpl](util/topgen/templates/top_racl_pkg.sv.tpl)
- [util/topgen/templates/toplevel_racl_pkg.sv.tpl](util/topgen/templates/toplevel_racl_pkg.sv.tpl)
- [util/topgen/templates/toplevel_racl_pkg_parameters.tpl](util/topgen/templates/toplevel_racl_pkg_parameters.tpl)

</details>



## Purpose and Scope
This document details the Register Access Control List (RACL) subsystem within OpenTitan, covering RACL policy generation via `raclgen` and `top_racl_pkg`, the `racl_ctrl` IP template and its verification environment, and the `ac_range_check` IP block along with its scoreboard. RACL enforces granular, role-based read and write permissions across system registers and address ranges in complex multi-master SoC architectures such as Earl Grey and Darjeeling.

---

## 1. RACL Policy Generation (`raclgen` & `top_racl_pkg`)

RACL configurations are defined via HJSON files specifying system roles, groups, policies, and address/register mappings. The `util/raclgen/lib.py` module parses and validates these configurations, asserting policy constraints and computing default permission bitmasks [util/raclgen/lib.py:79-145]().

The top-level RACL package template `util/topgen/templates/toplevel_racl_pkg.sv.tpl` processes these parsed configurations to generate SystemVerilog packages (`top_${topcfg["name"]}_racl_pkg`) containing policy definitions, role vectors, and register mapping metadata for each IP instance [util/topgen/templates/toplevel_racl_pkg.sv.tpl:7-49]().

```mermaid
graph TD
    A["Top-level HJSON Config"] --> B["util/raclgen.py"]
    B --> C["util/raclgen/lib.py: parse_racl_config"]
    C --> D["util/raclgen/lib.py: parse_racl_mapping"]
    D --> E["util/topgen/templates/toplevel_racl_pkg.sv.tpl"]
    E --> F["top_darjeeling/rtl/autogen/top_racl_pkg.sv"]

    subgraph "Code Entity Space"
        C
        D
        E
        F
    end

    Sources: util/raclgen/lib.py:79-145, util/topgen/templates/toplevel_racl_pkg.sv.tpl:7-49
```

Sources: util/raclgen/lib.py:79-145, util/topgen/templates/toplevel_racl_pkg.sv.tpl:7-49

---

## 2. `racl_ctrl` IP Template and DV Environment

### Hardware Implementation
The `racl_ctrl` IP template (`hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl`, instantiated at `hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv`) implements the live RACL policy configuration registers (`POLICY_*`) and broadcasts the active policy vector (`racl_policies_o`) to all subscribing IPs [hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl:7-34]().

Policies are assigned from register fields and concatenated into a unified policy vector [hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl:115-138](). Errors from internal and external subscribing IPs are gathered and arbitrated using `prim_racl_error_arb` [hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv:122-154]().

### DV Environment & Scoreboard
The verification environment for `racl_ctrl` utilizes `racl_ctrl_scoreboard` (`hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv`) and `racl_ctrl_base_vseq` (`hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv`) [hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv:5-10](), [hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv:5-10](). 

The base virtual sequence periodically inspects and clears error logs via backdoor peeking and register transactions (`clear_error_log`) [hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv:101-163]().

```mermaid
graph TD
    A["racl_ctrl_base_vseq"] --> B["racl_ctrl_scoreboard"]
    B --> C["racl_ctrl_error_arb_predictor"]
    D["hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl"] --> E["hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv"]
    E --> F["prim_racl_error_arb"]

    subgraph "Code Entity Space"
        A
        B
        C
        E
        F
    end

    Sources: hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl:7-34, hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv:122-154, hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv:5-10
```

Sources: hw/ip_templates/racl_ctrl/rtl/racl_ctrl.sv.tpl:7-34, hw/top_darjeeling/ip_autogen/racl_ctrl/rtl/racl_ctrl.sv:122-154, hw/ip/racl_ctrl/dv/env/racl_ctrl_scoreboard.sv:5-10, hw/ip/racl_ctrl/dv/env/seq_lib/racl_ctrl_base_vseq.sv:101-163

---

## 3. Access Range Check (`ac_range_check`) IP and Scoreboard

### Hardware Implementation
The `ac_range_check` IP (`hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl`, instantiated at `hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv`) validates incoming TL-UL requests against configurable address ranges, RACL permissions, and instruction/data access types [hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl:7-42]().

The module extracts the RACL role from the TL-UL user bits (`ctn_tl_h2d_i.a_user.rsvd`) using `top_racl_pkg::tlul_extract_racl_role_bits` [hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl:123-134]() and evaluates whether the access is a read, write, or execute operation [hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl:140-147](). Blocked requests can trigger TL-UL error responses (`RangeCheckErrorRsp`) or drop writes and return zero-padded reads.

### DV Environment & Scoreboard
The `ac_range_check` scoreboard (`hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv`) manages expected filtered A-channel and unfiltered D-channel transactions against actual monitored traffic [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv:5-55](). The run phase forks verification threads to process FIFOs and compare responses (`tl_filt_wait_and_compare`, `tl_unfilt_wait_and_compare`) [hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv:85-126]().

```mermaid
graph TD
    A["ac_range_check_scoreboard"] --> B["ac_range_check_predictor"]
    B --> C["tl_filt_wait_and_compare"]
    B --> D["tl_unfilt_wait_and_compare"]
    E["hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl"] --> F["hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        F
    end

    Sources: hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl:7-42, hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv:123-147, hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv:5-126
```

Sources: hw/ip_templates/ac_range_check/rtl/ac_range_check.sv.tpl:7-42, hw/top_darjeeling/ip_autogen/ac_range_check/rtl/ac_range_check.sv:123-147, hw/top_darjeeling/ip_autogen/ac_range_check/dv/env/ac_range_check_scoreboard.sv:5-126

---

# Page: Ibex Core Wrapper and SoC Proxy

# Ibex Core Wrapper and SoC Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl](hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl)
- [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl](hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl)
- [hw/top_darjeeling/ip/soc_proxy/BUILD](hw/top_darjeeling/ip/soc_proxy/BUILD)
- [hw/top_darjeeling/ip/soc_proxy/README.md](hw/top_darjeeling/ip/soc_proxy/README.md)
- [hw/top_darjeeling/ip/soc_proxy/data/BUILD](hw/top_darjeeling/ip/soc_proxy/data/BUILD)
- [hw/top_darjeeling/ip/soc_proxy/data/soc_proxy.hjson](hw/top_darjeeling/ip/soc_proxy/data/soc_proxy.hjson)
- [hw/top_darjeeling/ip/soc_proxy/lint/soc_proxy.vlt](hw/top_darjeeling/ip/soc_proxy/lint/soc_proxy.vlt)
- [hw/top_darjeeling/ip/soc_proxy/lint/soc_proxy.waiver](hw/top_darjeeling/ip/soc_proxy/lint/soc_proxy.waiver)
- [hw/top_darjeeling/ip/soc_proxy/rtl/bat.sv](hw/top_darjeeling/ip/soc_proxy/rtl/bat.sv)
- [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv](hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv)
- [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_core_reg_top.sv](hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_core_reg_top.sv)
- [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_ctn_reg_top.sv](hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_ctn_reg_top.sv)
- [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_pkg.sv](hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_pkg.sv)
- [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_reg_pkg.sv](hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy_reg_pkg.sv)
- [hw/top_darjeeling/ip/soc_proxy/soc_proxy.core](hw/top_darjeeling/ip/soc_proxy/soc_proxy.core)
- [hw/top_darjeeling/ip/soc_proxy/soc_proxy_pkg.core](hw/top_darjeeling/ip/soc_proxy/soc_proxy_pkg.core)
- [hw/top_darjeeling/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson](hw/top_darjeeling/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson)
- [hw/top_darjeeling/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv](hw/top_darjeeling/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv)
- [hw/top_earlgrey/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson](hw/top_earlgrey/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson)
- [hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv](hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv)
- [hw/top_englishbreakfast/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson](hw/top_englishbreakfast/ip_autogen/rv_core_ibex/data/rv_core_ibex.hjson)
- [hw/top_englishbreakfast/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv](hw/top_englishbreakfast/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv)

</details>



The purpose of this page is to document the implementation and architecture of the `rv_core_ibex` core wrapper template, its per-top instances across OpenTitan chips (Earl Grey, Darjeeling, and English Breakfast), the vendored Ibex RISC-V core integration, and the Darjeeling-specific `soc_proxy` IP block used for managing external SoC interrupts, alerts, resets, and base address translation.

---

## 1. `rv_core_ibex` Architecture and Templating

The `rv_core_ibex` IP block is a comportable IP template located under `hw/ip_templates/rv_core_ibex/` [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:1-149]() that instantiates the Ibex RISC-V CPU core and adapts its native instruction and data buses into TileLink Uncached Light (TL-UL) host interfaces [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:1-15]. It also provides configuration/status registers (`cfg`), handles crash dumps, manages escalation and NMI reception via the power manager, and interfaces with the Entropy Distribution Network (EDN) and Cryptographic Secure Random Number Generator (CSRNG).

### Key Architectural Features
- **Bus Interfaces**: Provides a TileLink host interface for instruction fetches (`corei`) [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:48], data accesses (`cored`) [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:50] (unless CHERIoT is enabled), and a TileLink device interface for configuration registers (`cfg`) [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:53].
- **Security Mechanisms**: Supports dual-core lockstep operation, instruction cache scrambling (`icache_otp_key`), register file integrity, physical memory protection (PMP / Smepmp), and hardware-driven alert generation (`fatal_hw_err`, `recov_hw_err`, `fatal_sw_err`, `recov_sw_err`) [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:61-83].
- **Power Management & Lifecycle Gating**: Interfaces with `lc_ctrl` and `pwrmgr` through `lc_cpu_en_i` and `pwrmgr_cpu_en_i` to cleanly gate execution and handle low-power entry/exit states [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:134-136].

```mermaid
graph TD
    subgraph "rv_core_ibex_tpl"
      A["rv_core_ibex.sv.tpl"] --> B["ibex_top"]
      A --> C["rv_core_ibex_cfg_reg_top"]
      A --> D["tlul_adapter_host (corei)"]
      A --> E["tlul_adapter_host (cored)"]
    end
    F["TopGen Autogen"] --> G["rv_core_ibex instance"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Sources: `hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl` [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:1-149](), `hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl` [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:1-208]()*

---

## 2. Per-Top Instantiation and Integration

The `topgen` autogeneration pipeline renders the `rv_core_ibex` template for each chip target (Earl Grey, Darjeeling, and English Breakfast) [hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:1-155] [hw/top_darjeeling/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:1-153] [hw/top_englishbreakfast/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:1-153]().

### Top-Level Instantiation Parameters and Signals
- **Clock and Reset Domains**: Operates primarily on `clk_i` and `rst_ni`, with secondary clock domains for EDN (`clk_edn_i`), escalation receivers (`clk_esc_i`), and OTP key scrambling (`clk_otp_i`) [hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:64-146].
- **Fetch Enable and Reset Control**: Controlled by power manager and lifecycle inputs to manage `rst_cpu_n_o` feedback to `rstmgr`.
- **NMI and Escalation**: Receives watchdog NMI signals (`nmi_wdog_i`) and hardware escalation signals (`esc_tx_i` / `esc_rx_o`) to trigger non-maskable interrupts or fatal state transitions [hw/top_earlgrey/ip_autogen/rv_core_ibex/rtl/rv_core_ibex.sv:107-112].

---

## 3. Vendored Ibex Core & Sub-Modules

The actual CPU pipeline resides as a vendored dependency (`ibex_top`) instantiated within the wrapper. 
- **Pipeline Structure**: Implements a 3-stage or 4-stage pipeline depending on parameterization (RV32IMCB support with optional branch target ALU and instruction cache) [hw/ip_templates/rv_core_ibex/data/rv_core_ibex.hjson.tpl:7-11].
- **Lockstep Module**: In secure configurations (`SecureIbex = 1`), a duplicate Ibex core runs in lockstep with a configurable cycle offset (`LockstepOffset`), signaling divergence via major internal alerts [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:43-44].
- **Instruction Cache (ICache)**: Integrates a 4 KiB 2-way set-associative instruction cache with scrambling supported by OTP key interfaces (`icache_otp_key_o` / `icache_otp_key_i`) [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:36-38, 140-141].

```mermaid
graph LR
    subgraph "rv_core_ibex"
      I["ibex_top"] --> J["ibex_core"]
      I --> K["ibex_lockstep"]
      I --> L["ibex_icache"]
      J --> M["corei_tl_h_o"]
      J --> N["cored_tl_h_o"]
    end
    
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
*Sources: `hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl` [hw/ip_templates/rv_core_ibex/rtl/rv_core_ibex.sv.tpl:1-149]()*

---

## 4. Darjeeling SoC Proxy (`soc_proxy`) IP

In the Darjeeling SoC architecture, the `soc_proxy` IP block (`hw/top_darjeeling/ip/soc_proxy/`) acts as an intermediary bridge facilitating the breakout of internal signals, buses, triggers, and resets to and from the external SoC environment [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:5-16], [hw/top_darjeeling/ip/soc_proxy/data/soc_proxy.hjson:5-8].

### Key Components of `soc_proxy`
1. **TL-UL Egress Port Muxing**: Combines multiple incoming TileLink host ports (`ctn_tl_i`, `dma_tl_h2d_i`, `misc_tl_h2d_i`) into a single egress stream using `tlul_socket_m1` [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:64-100].
2. **Base Address Translation (BAT)**: Implements `bat.sv` to translate addresses before they exit through access control ranges, using an `integrator_id_i` input [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:35-36, 102-109].
3. **GPIO Feed-Through**: Directs asynchronous general-purpose inputs (`cio_soc_gpi_i`) and outputs (`soc_gpo_async_i`) across the boundary with enable controls [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:38-40, 111-114].
4. **AON Wakeup and Reset Synchronization**: Synchronizes asynchronous external wakeup requests (`soc_wkup_async_i`) and reset requests (`soc_rst_req_async_i`) onto the Always-On (AON) clock domain (`clk_aon_i`) using robust multi-flop synchronizers and glitch filters (`prim_filter`) [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:154-174].
5. **LSIO Trigger Collator**: Synchronizes and collates low-speed I/O triggers from UART, SPI Host, and I2C peripherals into a unified `dma_lsio_trigger` vector [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:42-46, 176-212].

```mermaid
graph TD
    subgraph "soc_proxy"
      A["ctn_tl_i"] --> M["u_ctn_egress_mux"]
      B["dma_tl_h2d_i"] --> M
      C["misc_tl_h2d_i"] --> M
      M --> D["u_bat (Base Address Translation)"]
      D --> E["ctn_tl_h2d_o"]
      
      F["soc_wkup_async_i"] --> G["u_prim_flop_2sync_soc_wkup"] --> H["wkup_external_req_o"]
      I["soc_rst_req_async_i"] --> J["u_prim_filter_soc_rst_req"] --> K["rst_req_external_o"]
      
      L["uart_i / i2c_i / spi_i"] --> N["prim_flop_2sync"] --> O["dma_lsio_trigger_o"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Sources: `hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv` [hw/top_darjeeling/ip/soc_proxy/rtl/soc_proxy.sv:1-221](), `hw/top_darjeeling/ip/soc_proxy/data/soc_proxy.hjson` [hw/top_darjeeling/ip/soc_proxy/data/soc_proxy.hjson:1-208]()*

---

# Page: Analog Sensor Top (AST) and Chip-Level Wrappers

# Analog Sensor Top (AST) and Chip-Level Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/prim_generic/prim_generic_ram_1p.core](hw/ip/prim_generic/prim_generic_ram_1p.core)
- [hw/ip/prim_generic/prim_generic_ram_1r1w.core](hw/ip/prim_generic/prim_generic_ram_1r1w.core)
- [hw/ip/prim_generic/prim_generic_ram_2p.core](hw/ip/prim_generic/prim_generic_ram_2p.core)
- [hw/ip/prim_xilinx/prim_xilinx_ram_1p.core](hw/ip/prim_xilinx/prim_xilinx_ram_1p.core)
- [hw/top_darjeeling/chip_darjeeling_asic.core](hw/top_darjeeling/chip_darjeeling_asic.core)
- [hw/top_darjeeling/dv/env/chip_if.sv](hw/top_darjeeling/dv/env/chip_if.sv)
- [hw/top_darjeeling/top_darjeeling.core](hw/top_darjeeling/top_darjeeling.core)
- [hw/top_earlgrey/chip_earlgrey_asic.core](hw/top_earlgrey/chip_earlgrey_asic.core)
- [hw/top_earlgrey/chip_earlgrey_cw340.core](hw/top_earlgrey/chip_earlgrey_cw340.core)
- [hw/top_earlgrey/chip_earlgrey_verilator.core](hw/top_earlgrey/chip_earlgrey_verilator.core)
- [hw/top_earlgrey/data/clocks.xdc](hw/top_earlgrey/data/clocks.xdc)
- [hw/top_earlgrey/data/clocks_cw341.xdc](hw/top_earlgrey/data/clocks_cw341.xdc)
- [hw/top_earlgrey/data/pins_cw341.xdc](hw/top_earlgrey/data/pins_cw341.xdc)
- [hw/top_earlgrey/data/placement.xdc](hw/top_earlgrey/data/placement.xdc)
- [hw/top_earlgrey/data/xbar_main.hjson](hw/top_earlgrey/data/xbar_main.hjson)
- [hw/top_earlgrey/dv/env/ast_ext_clk_if.sv](hw/top_earlgrey/dv/env/ast_ext_clk_if.sv)
- [hw/top_earlgrey/dv/env/ast_supply_if.sv](hw/top_earlgrey/dv/env/ast_supply_if.sv)
- [hw/top_earlgrey/dv/env/chip_if.sv](hw/top_earlgrey/dv/env/chip_if.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_adc_ctrl_sleep_debug_cable_wakeup_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_adc_ctrl_sleep_debug_cable_wakeup_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_ast_clk_rst_inputs_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_ast_clk_rst_inputs_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_deep_power_glitch_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_deep_power_glitch_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_main_power_glitch_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_main_power_glitch_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_pwrmgr_deep_sleep_all_wake_ups_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_pwrmgr_deep_sleep_all_wake_ups_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_sensor_ctrl_status_intr_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_sensor_ctrl_status_intr_vseq.sv)
- [hw/top_earlgrey/dv/sva/top_earlgrey_bind.sv](hw/top_earlgrey/dv/sva/top_earlgrey_bind.sv)
- [hw/top_earlgrey/formal/conn_csvs/ast_infra.csv](hw/top_earlgrey/formal/conn_csvs/ast_infra.csv)
- [hw/top_earlgrey/ip/ast/ast.core](hw/top_earlgrey/ip/ast/ast.core)
- [hw/top_earlgrey/ip/ast/data/ast.hjson](hw/top_earlgrey/ip/ast/data/ast.hjson)
- [hw/top_earlgrey/ip/ast/lint/ast.vlt](hw/top_earlgrey/ip/ast/lint/ast.vlt)
- [hw/top_earlgrey/ip/ast/lint/ast.waiver](hw/top_earlgrey/ip/ast/lint/ast.waiver)
- [hw/top_earlgrey/ip/ast/rtl/ast.sv](hw/top_earlgrey/ip/ast/rtl/ast.sv)
- [hw/top_earlgrey/ip/ast/rtl/ast_intraip_pkg.sv](hw/top_earlgrey/ip/ast/rtl/ast_intraip_pkg.sv)
- [hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv](hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv)
- [hw/top_earlgrey/ip/ast/rtl/ast_part_secondary.sv](hw/top_earlgrey/ip/ast/rtl/ast_part_secondary.sv)
- [hw/top_earlgrey/ip/ast/rtl/ast_pkg.sv](hw/top_earlgrey/ip/ast/rtl/ast_pkg.sv)
- [hw/top_earlgrey/padring.core](hw/top_earlgrey/padring.core)
- [hw/top_earlgrey/syn/chip_earlgrey_asic.sdc](hw/top_earlgrey/syn/chip_earlgrey_asic.sdc)
- [hw/top_earlgrey/syn/chip_earlgrey_asic_nonzero_upf_vals.tcl](hw/top_earlgrey/syn/chip_earlgrey_asic_nonzero_upf_vals.tcl)
- [hw/top_earlgrey/top_earlgrey.core](hw/top_earlgrey/top_earlgrey.core)
- [hw/top_englishbreakfast/chip_englishbreakfast_cw305.core](hw/top_englishbreakfast/chip_englishbreakfast_cw305.core)
- [hw/top_englishbreakfast/data/clocks.xdc](hw/top_englishbreakfast/data/clocks.xdc)
- [hw/top_englishbreakfast/top_englishbreakfast.core](hw/top_englishbreakfast/top_englishbreakfast.core)
- [hw/top_englishbreakfast/top_englishbreakfast_racl_pkg.core](hw/top_englishbreakfast/top_englishbreakfast_racl_pkg.core)
- [rules/opentitan/qemu.bzl](rules/opentitan/qemu.bzl)

</details>



## Purpose and Scope
This page details the Analog Sensor Top (AST) analog block model, the chip-level verification interface (`chip_if`), padring integration, chip-level wrappers across different deployment targets (ASIC, CW340/CW341 FPGA, and Verilator simulation), and the synthesis/timing constraints (SDC/XDC) used within the OpenTitan hardware ecosystem.

---

## 1. Analog Sensor Top (AST) Architecture

The Analog Sensor Top (`ast`) is a mixed-signal IP block responsible for power management, clock generation, voltage/temperature/clock sensing, entropy generation, and analog testing [hw/top_earlgrey/ip/ast/rtl/ast.sv:9-11](). Because analog requirements differ between technology nodes, the AST is wrapped and partitioned per top-level design. 

In OpenTitan architectures (such as Earl Grey), the AST is split into primary and secondary partitions corresponding to the main and always-on (AON) power domains:
* **Primary Partition (`ast_part_primary`)**: Resides in the main power domain and handles the TL-UL register interface [hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv:72-86](), main domain oscillators (SYS, IO, USB) [hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv:173-178](), and entropy/RNG streaming [hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv:24-30]().
* **Secondary Partition (`ast_part_secondary`)**: Resides in the AON power domain, handling power-on-reset (`rstmgr_por_n_o`), power status indication (`ast_pwst_h_o`), and always-on clock buffers (`u_clk_aon_buf`) [hw/top_earlgrey/ip/ast/rtl/ast_part_secondary.sv:38-41, 137-144]().

### AST Component Mapping Diagram

```mermaid
graph TD
    subgraph "MainDomain"
        AST_Pri["ast_part_primary.sv"]
        SYS_Clk["sys_clk.sv"]
        IO_Clk["io_clk.sv"]
        USB_Clk["usb_clk.sv"]
    end

    subgraph "AONDomain"
        AST_Sec["ast_part_secondary.sv"]
        AON_Buf["u_clk_aon_buf"]
    end

    AST_Top["ast.sv"] --> AST_Pri
    AST_Top --> AST_Sec
    AST_Pri --> SYS_Clk
    AST_Pri --> IO_Clk
    AST_Pri --> USB_Clk
    AST_Sec --> AON_Buf
```
**Sources:** `hw/top_earlgrey/ip/ast/rtl/ast.sv` [hw/top_earlgrey/ip/ast/rtl/ast.sv:15-119](), `hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv` [hw/top_earlgrey/ip/ast/rtl/ast_part_primary.sv:14-66](), `hw/top_earlgrey/ip/ast/rtl/ast_part_secondary.sv` [hw/top_earlgrey/ip/ast/rtl/ast_part_secondary.sv:15-98]()

---

## 2. Chip-Level Verification Interface (`chip_if`)

The chip-level verification interface (`chip_if`) serves as the top-level gateway between chip IO pads and functional verification agents in UVM environments [hw/top_earlgrey/dv/env/chip_if.sv:6-10](). It defines hierarchical path macros (`TOP_HIER`, `PD_MAIN_HIER`, `PD_AON_HIER`, and peripheral paths like `AES_HIER`, `UART_HIER`) to peer directly into DUT internal structures [hw/top_earlgrey/dv/env/chip_if.sv:33-80]().

### Key Features of `chip_if`
* **IO Signal Management**: Exposes direct IO (`dios`) and muxed IO (`mios`) wires along with `pins_if` helper interfaces [hw/top_earlgrey/dv/env/chip_if.sv:92-97]().
* **Weak Pull Configuration**: `cfg_default_weak_pulls_on_dios` applies safe default pull-downs (and pull-ups for active-low lines like `PorN` or `UsbP`) to avoid `X` propagation or SVA failures when agents are disconnected [hw/top_earlgrey/dv/env/chip_if.sv:112-141]().
* **X-Propagation Monitoring**: Continuously monitors muxed pads to detect multi-driver contention (where multiple peripherals attempt to drive the same muxed pad simultaneously) [hw/top_earlgrey/dv/env/chip_if.sv:143-147]().

### Chip Interface Verification Architecture

```mermaid
graph TD
    subgraph "Testbench"
        UVM_Env["UVM Environment"]
        Chip_IF["chip_if.sv"]
    end

    subgraph "DUT_Hierarchy"
        Top["top_earlgrey"]
        MainPD["earlgrey_pd_main"]
        AonPD["earlgrey_pd_aon"]
    end

    Chip_IF -->|Binds to| Top
    Chip_IF -->|Defines Macros| MainPD
    Chip_IF -->|Defines Macros| AonPD
    UVM_Env -->|Config DB| Chip_IF
```
**Sources:** `hw/top_earlgrey/dv/env/chip_if.sv` [hw/top_earlgrey/dv/env/chip_if.sv:20-147](), `hw/top_darjeeling/dv/env/chip_if.sv` [hw/top_darjeeling/dv/env/chip_if.sv:20-137]()

---

## 3. Padring and IO Infrastructure

The padring connects the internal core logic to physical package pins via dedicated IO cell primitives. 
* **Fixed IOs (DIO)**: Dedicated peripheral connections (e.g., USB transceiver pins, SPI device clock/data, power-on reset pins).
* **Muxed IOs (MIO)**: General-purpose input/output pads routed through the `pinmux` module, allowing dynamic assignment of peripheral signals to physical pins.
* **Differential USB Pads**: Specialized wrappers (`u_prim_usb_diff_rx`) handle differential USB full-speed receiving, timing skew budgeting, and open-drain emulation [hw/top_earlgrey/syn/chip_earlgrey_asic.sdc:110-124]().

**Sources:** `hw/top_earlgrey/padring.core` [hw/top_earlgrey/padring.core:1-1]()

---

## 4. Chip-Level Wrappers

OpenTitan provides distinct top-level wrappers tailored to different execution targets and fabrication flows:
* **ASIC Wrapper (`chip_earlgrey_asic.core`)**: Targets foundry tapeout requirements, integrating precise padring cells, UPF power intent files, and scan/DFT infrastructure.
* **FPGA Wrappers (`chip_earlgrey_cw340.core`, `chip_englishbreakfast_cw305.core`)**: Targets FPGA evaluation boards (ChipWhisperer CW310/CW340), mapping internal clock modules to FPGA primitives such as Xilinx MMCMs and BUFGs [hw/top_earlgrey/data/clocks_cw341.xdc:6-22]().
* **Verilator Simulation Wrapper (`chip_earlgrey_verilator.core`)**: Instantiates simulation-friendly clock drivers, DPI-C testbenches, and trace generators without strict synthesis restrictions.

**Sources:** `hw/top_earlgrey/chip_earlgrey_asic.core` [hw/top_earlgrey/chip_earlgrey_asic.core:1-1](), `hw/top_earlgrey/chip_earlgrey_cw340.core` [hw/top_earlgrey/chip_earlgrey_cw340.core:1-1](), `hw/top_earlgrey/chip_earlgrey_verilator.core` [hw/top_earlgrey/chip_earlgrey_verilator.core:1-1]()

---

## 5. Synthesis and Timing Constraints (SDC/XDC)

Synthesis and implementation flows rely on Synopsys Design Constraints (`.sdc`) for ASIC synthesis and Xilinx Design Constraints (`.xdc`) for FPGA implementations.

### Key Constraint Strategies
* **Ideal Clock Networks**: During early synthesis, architectural clock gating cells (`u_clkgate/Q`) and internal AST clock outputs are treated as ideal networks to avoid premature hold-time optimization failures [hw/top_earlgrey/syn/chip_earlgrey_asic.sdc:34-40]().
* **Generated Clocks**: MMCM and divider outputs are mapped explicitly using `create_generated_clock` to define derived domains (e.g., `clk_main`, `clk_io_div4`, `clk_usb_48`) [hw/top_earlgrey/data/clocks_cw341.xdc:16-21]().
* **USB and SPI Timing**: Strict input/output delay budgets and max-delay constraints are enforced on USB differential pairs (`USB_P`, `USB_N`) and SPI host/device lines to accommodate board skew and transition time specifications [hw/top_earlgrey/syn/chip_earlgrey_asic.sdc:82-124](), [hw/top_earlgrey/data/clocks_cw341.xdc:57-74]()

### Clock Tree & Constraint Flow Diagram

```mermaid
graph TD
    IO_CLK["IO_CLK Pin"] --> MMCM["MMCM / PLL (clkgen)"]
    MMCM -->|CLKOUT0| Clk_Main["clk_main (100MHz)"]
    MMCM -->|CLKOUT1| Clk_USB["clk_usb_48 (48MHz)"]
    MMCM -->|CLKOUT4| Clk_AON["clk_aon"]
    
    AST_Primary["ast_part_primary"] -->|IO Clock Source| Clk_IO["clk_io"]
    Clk_IO --> Clk_Div4["clk_io_div4 (clkmgr)"]
    
    subgraph "Constraints"
        SDC["chip_earlgrey_asic.sdc"]
        XDC["clocks_cw341.xdc"]
    end
    
    Clk_Main --> SDC
    Clk_USB --> SDC
    Clk_IO --> XDC
```
**Sources:** `hw/top_earlgrey/syn/chip_earlgrey_asic.sdc` [hw/top_earlgrey/syn/chip_earlgrey_asic.sdc:15-125](), `hw/top_earlgrey/data/clocks_cw341.xdc` [hw/top_earlgrey/data/clocks_cw341.xdc:6-55]()

---

# Page: Hardware Verification

# Hardware Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/cip_lib/cip_base_env_cfg.sv](hw/dv/sv/cip_lib/cip_base_env_cfg.sv)
- [hw/dv/sv/cip_lib/cip_base_test.sv](hw/dv/sv/cip_lib/cip_base_test.sv)
- [hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv](hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv)
- [hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh](hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh)
- [hw/dv/sv/csr_utils/README.md](hw/dv/sv/csr_utils/README.md)
- [hw/dv/sv/dv_base_reg/dv_base_reg_block.sv](hw/dv/sv/dv_base_reg/dv_base_reg_block.sv)
- [hw/dv/sv/dv_lib/dv_base_env.sv](hw/dv/sv/dv_lib/dv_base_env.sv)
- [hw/dv/sv/dv_lib/dv_base_env_cfg.sv](hw/dv/sv/dv_lib/dv_base_env_cfg.sv)
- [hw/dv/sv/dv_lib/dv_base_test.sv](hw/dv/sv/dv_lib/dv_base_test.sv)
- [hw/dv/sv/dv_utils/dv_report_catcher.sv](hw/dv/sv/dv_utils/dv_report_catcher.sv)
- [hw/dv/sv/tl_agent/dv/env/tl_agent_env_cfg.sv](hw/dv/sv/tl_agent/dv/env/tl_agent_env_cfg.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_common_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_common_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_stress_all_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_stress_all_vseq.sv)
- [hw/ip/aon_timer/dv/tests/aon_timer_base_test.sv](hw/ip/aon_timer/dv/tests/aon_timer_base_test.sv)
- [hw/ip/lc_ctrl/dv/tests/lc_ctrl_base_test.sv](hw/ip/lc_ctrl/dv/tests/lc_ctrl_base_test.sv)
- [hw/ip/rv_dm/dv/env/rv_dm_env_cfg.sv](hw/ip/rv_dm/dv/env/rv_dm_env_cfg.sv)
- [hw/ip/soc_dbg_ctrl/dv/env/soc_dbg_ctrl_env_cfg.sv](hw/ip/soc_dbg_ctrl/dv/env/soc_dbg_ctrl_env_cfg.sv)
- [hw/ip/tlul/generic_dv/env/xbar_env_cfg.sv](hw/ip/tlul/generic_dv/env/xbar_env_cfg.sv)
- [hw/top_earlgrey/data/chip_testplan.hjson](hw/top_earlgrey/data/chip_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson](hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson](hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson)
- [hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson](hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson)
- [hw/top_earlgrey/dv/chip_sim_cfg.hjson](hw/top_earlgrey/dv/chip_sim_cfg.hjson)
- [hw/top_earlgrey/dv/env/chip_env.core](hw/top_earlgrey/dv/env/chip_env.core)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv](hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv)
- [sw/device/tests/BUILD](sw/device/tests/BUILD)
- [sw/device/tests/clkmgr_off_peri_test.c](sw/device/tests/clkmgr_off_peri_test.c)
- [sw/device/tests/clkmgr_off_trans_impl.c](sw/device/tests/clkmgr_off_trans_impl.c)
- [sw/device/tests/rv_core_ibex_mcounteren_writable_test.c](sw/device/tests/rv_core_ibex_mcounteren_writable_test.c)
- [sw/device/tests/sival/BUILD](sw/device/tests/sival/BUILD)

</details>



## Purpose and Scope

This page provides a high-level overview of the hardware verification methodology used across the OpenTitan project, bridging shared UVM infrastructure, IP-level validation, chip-level simulation, and automated quality flows (lint, formal, synthesis). OpenTitan employs a rigorous, multi-tiered verification approach to ensure functional correctness, security robustness, and protocol compliance across all Comportable IPs and top-level ASIC designs such as Earl Grey and Darjeeling.

For detailed technical coverage, refer to the following child pages:
- For chip-level simulation configurations, testplans, `chip_sw_base_vseq` execution, and chip environments, see [Chip-Level Verification Strategy](#3.4.1).
- For IP-level UVM base classes (`cip_base_vseq`, `cip_base_scoreboard`, `dv_base_reg`), TL-UL agents, and error injection, see [IP-Level Verification with UVM](#3.4.2).
- For linting setups, slang elaboration, formal property verification (FPV), CDC/RDC flows, and synthesis scripts, see [Lint, Formal and Synthesis Flows](#3.4.3).

Sources: [hw/top_earlgrey/dv/chip_sim_cfg.hjson:1-50](), [hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:20-80]()

---

## Verification Methodology Overview

OpenTitan verification spans multiple abstraction layers, ranging from self-contained IP-level UVM environments to full-chip ASIC simulations and physical FPGA/silicon targets. 

**Diagram: Hardware Verification Ecosystem and Execution Flow**

```mermaid
flowchart TD
    subgraph "Verification Tiers"
        IP["IP-Level DV\n(`hw/ip/<ip>/dv`)"]
        Chip["Chip-Level DV\n(`hw/top_earlgrey/dv`)"]
        Formal["Formal Verification\n(`hw/ip/<ip>/fpv`)"]
        Lint["Lint & Quality Flows\n(`hw/lint`)"]
    end

    subgraph "Core Entities and Infrastructure"
        CV["`cip_base_vseq`\n`cip_base_scoreboard`"]
        CS["`chip_sim_cfg.hjson`\n`chip_testplan.hjson`"]
        BS["`chip_sw_base_vseq`\n`opentitan_test`"]
    end

    IP --> CV
    Chip --> CS
    Chip --> BS
    Lint --> Formal
```

Sources: [hw/top_earlgrey/dv/chip_sim_cfg.hjson:1-87](), [hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:20-35]()

---

## Chip-Level Verification Strategy

Chip-level verification exercises the complete ASIC design (such as `chip_earlgrey_asic`) by combining UVM testbench stimulus at chip boundaries with software test images executing on the embedded Ibex processor. The environment is configured via `chip_sim_cfg.hjson` and driven by comprehensive testplans (`chip_testplan.hjson`).

For detailed information on `chip_sim_cfg.hjson` parameters, the organization of `chip_testplan.hjson`, `chip_sw_base_vseq` initialization routines, and differences between Earl Grey and Darjeeling chip DV, see [Chip-Level Verification Strategy](#3.4.1).

Sources: [hw/top_earlgrey/dv/chip_sim_cfg.hjson:1-65](), [hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv:5-45]()

---

## IP-Level Verification with UVM

All Comportable IPs rely on a standardized UVM verification framework built on top of `dv_lib` and `cip_lib`. Base classes such as `cip_base_vseq`, `cip_base_scoreboard`, and `dv_base_reg_block` provide automated register model checking, TL-UL protocol verification, interrupt checking, and security countermeasure fault injection.

**Diagram: UVM Base Class Hierarchy**

```mermaid
classDiagram
    class dv_base_env_cfg {
        +bit is_active
        +bit en_scb
        +dv_base_reg_block ral
    }
    class cip_base_env_cfg {
        +alert_agent_cfg m_alert_agent_cfgs
        +int num_edn
    }
    class dv_base_vseq {
        +dv_base_reg_block ral
        +apply_reset()
    }
    class cip_base_vseq {
        +dv_base_reg all_csrs
        +tl_access()
        +run_csr_vseq()
    }
    dv_base_env_cfg <|-- cip_base_env_cfg
    dv_base_vseq <|-- cip_base_vseq
    cip_base_vseq ..> cip_base_env_cfg : uses
```

For detailed coverage of the CIP base libraries, TL-UL error sequence generation (`cip_base_vseq__tl_errors.svh`), shadow register testing, backdoor utilities (`mem_bkdr_util`), and `uvmdvgen` scaffolding, see [IP-Level Verification with UVM](#3.4.2).

Sources: [hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:20-80](), [hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:1-25]()

---

## Lint, Formal and Synthesis Flows

In addition to dynamic simulation, OpenTitan enforces strict static analysis and formal verification standards. Lint configurations and waiver files check RTL syntax and style, slang elaboration validates design consistency, and FPV (Formal Property Verification) configurations with JasperGold verify critical control logic and security invariants. Clock Domain Crossing (CDC) and Reset Domain Crossing (RDC) checks ensure safe cross-domain communication.

For details on per-top lint setups, formal verification configurations, CDC/RDC flows, and synthesis setups under `hw/syn`, see [Lint, Formal and Synthesis Flows](#3.4.3).

Sources: [hw/top_earlgrey/dv/chip_sim_cfg.hjson:100-136]()

---

# Page: Chip-Level Verification Strategy

# Chip-Level Verification Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/top_darjeeling/data/chip_conn_testplan.hjson](hw/top_darjeeling/data/chip_conn_testplan.hjson)
- [hw/top_darjeeling/data/chip_testplan.hjson](hw/top_darjeeling/data/chip_testplan.hjson)
- [hw/top_darjeeling/dv/chip_sim.core](hw/top_darjeeling/dv/chip_sim.core)
- [hw/top_darjeeling/dv/chip_sim_cfg.hjson](hw/top_darjeeling/dv/chip_sim_cfg.hjson)
- [hw/top_darjeeling/dv/chip_smoketests.hjson](hw/top_darjeeling/dv/chip_smoketests.hjson)
- [hw/top_darjeeling/dv/env/chip_env_cfg.sv](hw/top_darjeeling/dv/env/chip_env_cfg.sv)
- [hw/top_darjeeling/dv/env/chip_env_pkg.sv](hw/top_darjeeling/dv/env/chip_env_pkg.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_base_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_base_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_base_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_base_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_lc_base_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_lc_base_vseq.sv)
- [hw/top_darjeeling/dv/tb/tb.sv](hw/top_darjeeling/dv/tb/tb.sv)
- [hw/top_darjeeling/dv/tests/chip_base_test.sv](hw/top_darjeeling/dv/tests/chip_base_test.sv)
- [hw/top_darjeeling/dv/vcs_xprop.cfg](hw/top_darjeeling/dv/vcs_xprop.cfg)
- [hw/top_darjeeling/ip/ast/README.md](hw/top_darjeeling/ip/ast/README.md)
- [hw/top_darjeeling/ip/ast/ast.core](hw/top_darjeeling/ip/ast/ast.core)
- [hw/top_darjeeling/ip/ast/data/ast.hjson](hw/top_darjeeling/ip/ast/data/ast.hjson)
- [hw/top_darjeeling/ip/ast/data/ast_cdc_abstract.sgdc](hw/top_darjeeling/ip/ast/data/ast_cdc_abstract.sgdc)
- [hw/top_darjeeling/ip/ast/lint/ast.vbl](hw/top_darjeeling/ip/ast/lint/ast.vbl)
- [hw/top_darjeeling/ip/ast/lint/ast.waiver](hw/top_darjeeling/ip/ast/lint/ast.waiver)
- [hw/top_darjeeling/ip/ast/rtl/ast.sv](hw/top_darjeeling/ip/ast/rtl/ast.sv)
- [hw/top_darjeeling/ip/ast/rtl/ast_bhv_pkg.sv](hw/top_darjeeling/ip/ast/rtl/ast_bhv_pkg.sv)
- [hw/top_darjeeling/ip/ast/rtl/ast_pkg.sv](hw/top_darjeeling/ip/ast/rtl/ast_pkg.sv)
- [hw/top_darjeeling/ip/ast/rtl/ast_reg_pkg.sv](hw/top_darjeeling/ip/ast/rtl/ast_reg_pkg.sv)
- [hw/top_darjeeling/ip/ast/rtl/rng.sv](hw/top_darjeeling/ip/ast/rtl/rng.sv)
- [hw/top_darjeeling/rtl/autogen/chip_darjeeling_asic.sv](hw/top_darjeeling/rtl/autogen/chip_darjeeling_asic.sv)
- [hw/top_darjeeling/templates/chiplevel.sv.tpl](hw/top_darjeeling/templates/chiplevel.sv.tpl)
- [hw/top_earlgrey/data/chip_testplan.hjson](hw/top_earlgrey/data/chip_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson](hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_gpio_testplan.hjson](hw/top_earlgrey/data/ip/chip_gpio_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson](hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_pwrmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_pwrmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_spi_device_testplan.hjson](hw/top_earlgrey/data/ip/chip_spi_device_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_spi_host_testplan.hjson](hw/top_earlgrey/data/ip/chip_spi_host_testplan.hjson)
- [hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson](hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson)
- [hw/top_earlgrey/dv/chip_sim.core](hw/top_earlgrey/dv/chip_sim.core)
- [hw/top_earlgrey/dv/chip_sim_cfg.hjson](hw/top_earlgrey/dv/chip_sim_cfg.hjson)
- [hw/top_earlgrey/dv/env/chip_common_pkg.sv](hw/top_earlgrey/dv/env/chip_common_pkg.sv)
- [hw/top_earlgrey/dv/env/chip_env.core](hw/top_earlgrey/dv/env/chip_env.core)
- [hw/top_earlgrey/dv/env/chip_env_cfg.sv](hw/top_earlgrey/dv/env/chip_env_cfg.sv)
- [hw/top_earlgrey/dv/env/chip_env_pkg.sv](hw/top_earlgrey/dv/env/chip_env_pkg.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_base_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_base_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_padctrl_attributes_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_padctrl_attributes_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_rom_ctrl_integrity_check_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_rom_ctrl_integrity_check_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_rom_e2e_asm_init_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_rom_e2e_asm_init_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_host_tx_rx_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_host_tx_rx_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_passthrough_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_passthrough_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv](hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv)
- [hw/top_earlgrey/dv/tests/chip_base_test.sv](hw/top_earlgrey/dv/tests/chip_base_test.sv)
- [hw/top_earlgrey/ip/ast/doc/interfaces.md](hw/top_earlgrey/ip/ast/doc/interfaces.md)
- [hw/top_earlgrey/ip/ast/rtl/rng.sv](hw/top_earlgrey/ip/ast/rtl/rng.sv)
- [sw/device/lib/dif/dif_pwm.c](sw/device/lib/dif/dif_pwm.c)
- [sw/device/lib/dif/dif_pwm.h](sw/device/lib/dif/dif_pwm.h)
- [sw/device/lib/dif/dif_pwm_unittest.cc](sw/device/lib/dif/dif_pwm_unittest.cc)
- [sw/device/lib/dif/dif_rom_ctrl_unittest.cc](sw/device/lib/dif/dif_rom_ctrl_unittest.cc)
- [sw/device/tests/BUILD](sw/device/tests/BUILD)
- [sw/device/tests/chip_power_idle_load_test.c](sw/device/tests/chip_power_idle_load_test.c)
- [sw/device/tests/chip_power_sleep_load_test.c](sw/device/tests/chip_power_sleep_load_test.c)
- [sw/device/tests/clkmgr_off_peri_test.c](sw/device/tests/clkmgr_off_peri_test.c)
- [sw/device/tests/clkmgr_off_trans_impl.c](sw/device/tests/clkmgr_off_trans_impl.c)
- [sw/device/tests/gpio_smoketest.c](sw/device/tests/gpio_smoketest.c)
- [sw/device/tests/power_virus_systemtest.c](sw/device/tests/power_virus_systemtest.c)
- [sw/device/tests/rv_core_ibex_mcounteren_writable_test.c](sw/device/tests/rv_core_ibex_mcounteren_writable_test.c)
- [sw/device/tests/sim_dv/BUILD](sw/device/tests/sim_dv/BUILD)
- [sw/device/tests/sim_dv/gpio_test.c](sw/device/tests/sim_dv/gpio_test.c)
- [sw/device/tests/sim_dv/spi_host_tx_rx_test.c](sw/device/tests/sim_dv/spi_host_tx_rx_test.c)
- [sw/device/tests/sim_dv/spi_passthrough_test.c](sw/device/tests/sim_dv/spi_passthrough_test.c)
- [sw/device/tests/sival/BUILD](sw/device/tests/sival/BUILD)

</details>



This page documents the verification strategy for full-chip integration testing of OpenTitan top-level designs (Earl Grey and Darjeeling). It covers the simulation configuration structure, testplan organization, verification environment architecture, virtual sequences, software test definitions via Bazel targets, and architectural differences between chip DV setups.

For IP-level verification using UVM testbenches, see [IP-Level Verification with UVM](#3.4.2). For hardware generation infrastructure, see [Top-Level Generation with topgen.py](#3.1).

## Verification Approach

Chip-level verification validates the integration of all hardware IP blocks, system interconnects, and the software stack in a complete system context. Unlike IP-level verification, which targets individual blocks in isolation, chip-level tests verify:

- Cross-IP interactions and system-level protocols across the `xbar_main` and `xbar_peri` interconnects.
- End-to-end software execution paths starting from the boot ROM.
- System power management, clock manager, and reset sequences (`pwrmgr`, `clkmgr`, `rstmgr`).
- Chip I/O behavior, pinmux muxing, and pad attribute configurations.
- Security features, lifecycle states (`lc_ctrl`), and key management (`keymgr_dpe`).

The verification strategy combines:
- **UVM-based DV sequences** for hardware stimulus, register abstraction layer (RAL) checks, and bus transactions.
- **C-based software tests** executed via the OpenTitan Test Framework (OTTF) or direct ROM binaries.
- **Mixed HW/SW tests** where UVM sequences coordinate with software execution by monitoring test status interfaces.

### Test Architecture Overview

The following diagram maps high-level verification concepts to specific code entities in the repository.

```mermaid
graph TD
    subgraph "Test Specification (HJSON)"
        TP["hw/top_earlgrey/data/chip_testplan.hjson<br/>Test specifications"]
        IP_TP["hw/top_earlgrey/data/ip/chip_aes_testplan.hjson<br/>IP-specific testpoints"]
    end
    
    subgraph "Test Implementation (C/SV)"
        SW_TESTS["sw/device/tests/aes_smoketest.c<br/>Software Tests"]
        DV_TESTS["hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv<br/>chip_sw_base_vseq"]
        ENV["hw/top_earlgrey/dv/env/chip_env_cfg.sv<br/>chip_env_cfg"]
    end
    
    subgraph "Test Configuration (HJSON/Bazel)"
        SIM_CFG["hw/top_earlgrey/dv/chip_sim_cfg.hjson<br/>chip_sim_cfg.hjson"]
        BUILD_FILE["sw/device/tests/BUILD<br/>opentitan_test macro"]
    end
    
    subgraph "Execution Target"
        VCS["VCS / Xcelium<br/>sim_dv"]
        VERILATOR["Verilator<br/>sim_verilator"]
        FPGA["FPGA<br/>fpga_cw310 / fpga_cw340"]
    end
    
    TP -->|"imports"| IP_TP
    TP -->|"references"| SW_TESTS
    TP -->|"links to"| BUILD_FILE
    
    SIM_CFG -->|"defines tests"| DV_TESTS
    SIM_CFG -->|"specifies sw_images"| SW_TESTS
    
    BUILD_FILE -->|"builds"| SW_TESTS
    
    DV_TESTS -->|"inherits"| ENV
    ENV -->|"configures"| SIM_CFG
    
    SIM_CFG -->|"targets"| VCS
    BUILD_FILE -->|"targets"| VERILATOR
    BUILD_FILE -->|"targets"| FPGA
```
Sources: `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:1-33](), [hw/top_earlgrey/data/chip_testplan.hjson:1-55](), [sw/device/tests/BUILD:66-87]()`

---

## Simulation Configuration (`chip_sim_cfg.hjson`)

The simulation configuration files (`chip_sim_cfg.hjson`) for Earl Grey and Darjeeling control the execution of dvsim regressions, specifying the design under test (DUT), FuseSoC core files, testplans, RAL specifications, and coverage configurations.

### Key Configuration Fields

- **`dut`**: Defines the top-level Verilog module name, such as `chip_earlgrey_asic` `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:9]()` or `chip_darjeeling_asic` `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:9]()`.
- **`top_chip`**: Identifies the system top name (`top_earlgrey` `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:12]()` or `top_darjeeling` `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:12]()`).
- **`fusesoc_core`**: Specifies the FuseSoC target for building file lists, e.g., `lowrisc:dv:top_earlgrey_chip_sim:0.1` `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:21]()` or `lowrisc:dv:top_darjeeling_chip_sim:0.1` `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:21]()`.
- **`testplan`**: Points to the top-level testplan HJSON while excluding connectivity tests or non-DV items `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:40](), [hw/top_darjeeling/dv/chip_sim_cfg.hjson:39]()`.
- **`sim_tops`**: Lists additional bind modules instantiated during simulation, including clock/reset managers (`clkmgr_bind`, `pwrmgr_bind`, `rstmgr_bind`), crossbars (`xbar_main_bind`, `xbar_peri_bind`), and error injection interfaces `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:52-61](), [hw/top_darjeeling/dv/chip_sim_cfg.hjson:45-54]()`.
- **`overrides`**: Adjusts global parameters such as TL-UL data width (`tl_dw = 64`) to accommodate JTAG agents and coverage configuration files (`default_vcs_cov_cfg_file`) `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:90-136](), [hw/top_darjeeling/dv/chip_sim_cfg.hjson:86-132]()`.

Sources: `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:1-153](), [hw/top_darjeeling/dv/chip_sim_cfg.hjson:1-148]()`

---

## Testplan Organization (`chip_testplan.hjson`)

The chip-level testplan (`chip_testplan.hjson`) aggregates verification requirements from common test frameworks and individual IP integration testplans.

### Structure and Imports

The testplan imports common test standards (such as CSR tests, TL device access types, ROM e2e testplans, and manufacturing testplans) alongside IP-specific integration testplans `[hw/top_earlgrey/data/chip_testplan.hjson:8-54](), [hw/top_darjeeling/data/chip_testplan.hjson:8-15]()`.

| Testplan Component | Purpose | Source Reference |
|----------------|---------|------------------|
| `csr_testplan.hjson` | Standard register accessibility and reset value checks | `[hw/top_earlgrey/data/chip_testplan.hjson:9]()` |
| `rom_e2e_testplan.hjson` | Secure boot ROM and ROM_EXT integration tests | `[hw/top_earlgrey/data/chip_testplan.hjson:15]()` |
| `chip_aes_testplan.hjson` | AES accelerator top-level integration and sideload verification | `[hw/top_earlgrey/data/ip/chip_aes_testplan.hjson:1]()` |
| `chip_pin_mux` testpoint | Validates MIO/DIO signal muxing and pad attributes | `[hw/top_earlgrey/data/chip_testplan.hjson:95-118]()` |

Sources: `[hw/top_earlgrey/data/chip_testplan.hjson:1-55](), [hw/top_darjeeling/data/chip_testplan.hjson:1-16]()`

---

## Verification Environment and Virtual Sequences (`chip_env` and `chip_sw_base_vseq`)

The chip-level UVM environment (`chip_env`) inherits from `cip_base_env` and coordinates multiple external agents (UART, SPI, JTAG, I2C, USB) with firmware execution.

### Environment Configuration (`chip_env_cfg.sv`)

The configuration class `chip_env_cfg` manages testbench parameters, virtual interfaces, memory backdoor utilities, and software image paths (`sw_images`) `[hw/top_earlgrey/dv/env/chip_env_cfg.sv:5-145](), [hw/top_darjeeling/dv/env/chip_env_cfg.sv:5-131]()`.

- **`sw_images`**: Maps software types (`sw_type_e`) to file paths. During initialization, `resolve_sw_image_paths()` appends the build device suffix to locate `.elf`, `.vmem`, `.rodata.txt`, and `.logs.txt` files `[hw/top_earlgrey/dv/env/chip_env_cfg.sv:44-56](), [hw/top_darjeeling/dv/env/chip_env_cfg.sv:39-54]()`.
- **`mem_bkdr_util`**: Maintains backdoor access handles for ROM, flash/RRAM, and main/retention SRAMs to initialize memories or inject ECC errors `[hw/top_earlgrey/dv/env/chip_env_cfg.sv:27-29](), [hw/top_darjeeling/dv/env/chip_env_cfg.sv:24-26]()`.

### Virtual Sequences (`chip_sw_base_vseq.sv`)

`chip_sw_base_vseq` extends `chip_base_vseq` to handle software-driven test scenarios. Its core duties include:

1. **Backdoor Memory Loading**: Loads `.32.vmem` into ROM and scrambled `.128.scr.vmem` images into RRAM or flash `[hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv:105-140]()`.
2. **SRAM Initialization**: Randomizes main SRAM and retention memories to prevent undefined (`X`) propagation during boot `[hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv:80-103]()`.
3. **Software Test Status Polling**: Monitors `sw_test_status_vif` to track execution states (`SwTestStatusInBootRom`, `SwTestStatusInTest`, `SwTestStatusPassed`) `[hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv:25-43]()`.

```mermaid
sequenceDiagram
    participant TB as UVM Testbench (tb.sv)
    participant VSEQ as chip_sw_base_vseq
    participant CPU as Ibex CPU
    participant SW as Software Test (OTTF)

    VSEQ->>TB: Backdoor load Flash/ROM (.vmem)
    VSEQ->>TB: Release Reset
    TB->>CPU: Start execution
    CPU->>SW: Run rom_main / ottf_main
    loop Status Polling
        VSEQ->>TB: Monitor sw_test_status_vif
        SW->>TB: Write to SW_DV_TEST_STATUS_ADDR
    end
    SW->>VSEQ: Signal SwTestStatusPassed
    VSEQ->>TB: Terminate Simulation
```
Sources: `[hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv:5-145](), [hw/top_earlgrey/dv/env/chip_env_cfg.sv:1-160]()`

---

## Software Test Targets and `opentitan_test` Framework

Software tests in OpenTitan are packaged as Bazel targets using the `opentitan_test` macro defined in `//rules/opentitan:defs.bzl`.

### Macro Parameters and Execution Environments

`opentitan_test` configures the test binary, linker script, test kind (`rom`, `binary`), and execution environments (`exec_env`) `[sw/device/tests/BUILD:66-111](), [sw/device/tests/sim_dv/BUILD:8-79]()`.

- **`exec_env`**: Specifies where a test runs. Environments are aggregated into sets such as `EARLGREY_TEST_ENVS` (Verilator, CW310/CW340 FPGA, and simulation) and `DARJEELING_TEST_ENVS` `[sw/device/tests/BUILD:23-35, 69-72]()`.
- **`kind = "rom"`**: Identifies tests designed to run entirely within the boot ROM stage without loading the OTTF test framework (e.g., `rram_rma_unlocked_test`) `[sw/device/tests/sim_dv/BUILD:74-80]()`.

```python
opentitan_test(
    name = "aes_smoketest",
    srcs = ["aes_smoketest.c"],
    exec_env = dicts.add(
        EARLGREY_TEST_ENVS,
        EARLGREY_SILICON_OWNER_ROM_EXT_ENVS,
        DARJEELING_TEST_ENVS,
    ),
    deps = [
        "//sw/device/lib/dif:aes",
        "//sw/device/lib/testing/test_framework:ottf_main",
    ],
)
```
Sources: `[sw/device/tests/BUILD:66-234](), [sw/device/tests/sim_dv/BUILD:8-111]()`

---

## Darjeeling vs. Earl Grey Chip DV Differences

While both Earl Grey (`top_earlgrey`) and Darjeeling (`top_darjeeling`) share common DV infrastructure (`cip_base_env`, `dvsim.py`), their architectural differences impact simulation configurations and verification flows.

| Feature / Subsystem | Earl Grey (`top_earlgrey`) | Darjeeling (`top_darjeeling`) |
|---------------------|---------------------------|------------------------------|
| **Non-Volatile Memory** | Flash Controller (`flash_ctrl`) with flash pages | RRAM Controller (`rram_ctrl`) with RRAM tiles `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:35](), [sw/device/tests/sim_dv/BUILD:53-68]()` |
| **Mailbox / SoC Proxy** | Standard peripheral set | `soc_proxy` interface and `chip_soc_mbx_reg_block` / `mbx_tl` mailboxes `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:93-94]()` |
| **Simulation DUT Module** | `chip_earlgrey_asic` `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:9]()` | `chip_darjeeling_asic` `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:9]()` |
| **Backdoor Utilities** | `rram_ctrl_bkdr_util` vs. Flash memory models | `rram_ctrl_bkdr_util` required in `sv_flist_gen_flags` `[hw/top_darjeeling/dv/chip_sim_cfg.hjson:35]()` |

Sources: `[hw/top_earlgrey/dv/chip_sim_cfg.hjson:28-38](), [hw/top_darjeeling/dv/chip_sim_cfg.hjson:28-36](), [hw/top_darjeeling/dv/env/chip_env_cfg.sv:93-98]()`

---

# Page: IP-Level Verification with UVM

# IP-Level Verification with UVM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/cip_lib/cip_base_env_cfg.sv](hw/dv/sv/cip_lib/cip_base_env_cfg.sv)
- [hw/dv/sv/cip_lib/cip_base_scoreboard.sv](hw/dv/sv/cip_lib/cip_base_scoreboard.sv)
- [hw/dv/sv/cip_lib/cip_base_test.sv](hw/dv/sv/cip_lib/cip_base_test.sv)
- [hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv](hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv)
- [hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh](hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh)
- [hw/dv/sv/csr_utils/README.md](hw/dv/sv/csr_utils/README.md)
- [hw/dv/sv/dv_base_reg/dv_base_reg_block.sv](hw/dv/sv/dv_base_reg/dv_base_reg_block.sv)
- [hw/dv/sv/dv_lib/dv_base_env.sv](hw/dv/sv/dv_lib/dv_base_env.sv)
- [hw/dv/sv/dv_lib/dv_base_env_cfg.sv](hw/dv/sv/dv_lib/dv_base_env_cfg.sv)
- [hw/dv/sv/dv_lib/dv_base_test.sv](hw/dv/sv/dv_lib/dv_base_test.sv)
- [hw/dv/sv/dv_lib/dv_base_virtual_sequencer.sv](hw/dv/sv/dv_lib/dv_base_virtual_sequencer.sv)
- [hw/dv/sv/dv_utils/dv_report_catcher.sv](hw/dv/sv/dv_utils/dv_report_catcher.sv)
- [hw/dv/sv/jtag_riscv_agent/jtag_riscv_driver.sv](hw/dv/sv/jtag_riscv_agent/jtag_riscv_driver.sv)
- [hw/dv/sv/mem_bkdr_util/mem_bkdr_util.core](hw/dv/sv/mem_bkdr_util/mem_bkdr_util.core)
- [hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv](hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv)
- [hw/dv/sv/mem_bkdr_util/mem_bkdr_util_pkg.sv](hw/dv/sv/mem_bkdr_util/mem_bkdr_util_pkg.sv)
- [hw/dv/sv/mem_bkdr_util/mem_bkdr_util_row_adapter.sv](hw/dv/sv/mem_bkdr_util/mem_bkdr_util_row_adapter.sv)
- [hw/dv/sv/tl_agent/dv/env/tl_agent_env_cfg.sv](hw/dv/sv/tl_agent/dv/env/tl_agent_env_cfg.sv)
- [hw/dv/sv/tl_agent/tl_agent_cfg.sv](hw/dv/sv/tl_agent/tl_agent_cfg.sv)
- [hw/dv/sv/tl_agent/tl_agent_pkg.sv](hw/dv/sv/tl_agent/tl_agent_pkg.sv)
- [hw/dv/sv/tl_agent/tl_device_driver.sv](hw/dv/sv/tl_agent/tl_device_driver.sv)
- [hw/dv/sv/tl_agent/tl_host_driver.sv](hw/dv/sv/tl_agent/tl_host_driver.sv)
- [hw/dv/sv/tl_agent/tl_if.sv](hw/dv/sv/tl_agent/tl_if.sv)
- [hw/dv/sv/tl_agent/tl_monitor.sv](hw/dv/sv/tl_agent/tl_monitor.sv)
- [hw/dv/sv/tl_agent/tl_reg_adapter.sv](hw/dv/sv/tl_agent/tl_reg_adapter.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_common_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_common_vseq.sv)
- [hw/ip/aes/dv/env/seq_lib/aes_stress_all_vseq.sv](hw/ip/aes/dv/env/seq_lib/aes_stress_all_vseq.sv)
- [hw/ip/aon_timer/dv/tests/aon_timer_base_test.sv](hw/ip/aon_timer/dv/tests/aon_timer_base_test.sv)
- [hw/ip/lc_ctrl/dv/tests/lc_ctrl_base_test.sv](hw/ip/lc_ctrl/dv/tests/lc_ctrl_base_test.sv)
- [hw/ip/rv_dm/dv/env/rv_dm_env_cfg.sv](hw/ip/rv_dm/dv/env/rv_dm_env_cfg.sv)
- [hw/ip/rv_timer/data/rv_timer_testplan.hjson](hw/ip/rv_timer/data/rv_timer_testplan.hjson)
- [hw/ip/rv_timer/dv/env/rv_timer_env.core](hw/ip/rv_timer/dv/env/rv_timer_env.core)
- [hw/ip/rv_timer/dv/env/rv_timer_env_cov.sv](hw/ip/rv_timer/dv/env/rv_timer_env_cov.sv)
- [hw/ip/rv_timer/dv/env/rv_timer_scoreboard.sv](hw/ip/rv_timer/dv/env/rv_timer_scoreboard.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_base_vseq.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_base_vseq.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_cfg_update_on_fly_vseq.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_cfg_update_on_fly_vseq.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_max_vseq.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_max_vseq.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_min_vseq.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_min_vseq.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_random_vseq.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_random_vseq.sv)
- [hw/ip/rv_timer/dv/env/seq_lib/rv_timer_vseq_list.sv](hw/ip/rv_timer/dv/env/seq_lib/rv_timer_vseq_list.sv)
- [hw/ip/soc_dbg_ctrl/dv/env/soc_dbg_ctrl_env_cfg.sv](hw/ip/soc_dbg_ctrl/dv/env/soc_dbg_ctrl_env_cfg.sv)
- [hw/ip/sram_ctrl/dv/env/sram_ctrl_bkdr_util.core](hw/ip/sram_ctrl/dv/env/sram_ctrl_bkdr_util.core)
- [hw/ip/sram_ctrl/dv/env/sram_ctrl_bkdr_util.sv](hw/ip/sram_ctrl/dv/env/sram_ctrl_bkdr_util.sv)
- [hw/ip/tlul/generic_dv/env/xbar_env_cfg.sv](hw/ip/tlul/generic_dv/env/xbar_env_cfg.sv)
- [hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_bkdr_util.sv](hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_bkdr_util.sv)
- [hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_env_cfg.sv](hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_env_cfg.sv)
- [hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_env_pkg.sv](hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_env_pkg.sv)
- [hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_otf_scoreboard.sv](hw/ip_templates/flash_ctrl/dv/env/flash_ctrl_otf_scoreboard.sv)
- [hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_otf_base_vseq.sv](hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_otf_base_vseq.sv)
- [hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_read_word_sweep_vseq.sv](hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_read_word_sweep_vseq.sv)
- [hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_write_word_sweep_vseq.sv](hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_write_word_sweep_vseq.sv)
- [hw/ip_templates/flash_ctrl/dv/tb/tb.sv](hw/ip_templates/flash_ctrl/dv/tb/tb.sv)
- [hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv.tpl](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv.tpl)
- [hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/ip_templates/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/top_darjeeling/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/top_earlgrey/dv/tb/mem_bkdr_util_hier.core](hw/top_earlgrey/dv/tb/mem_bkdr_util_hier.core)
- [hw/top_earlgrey/dv/tb/mem_bkdr_util_hier.svh](hw/top_earlgrey/dv/tb/mem_bkdr_util_hier.svh)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_env_pkg.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/otp_ctrl_scoreboard.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_base_vseq.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_common_vseq.sv)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv](hw/top_earlgrey/ip_autogen/otp_ctrl/dv/env/seq_lib/otp_ctrl_init_fail_vseq.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_bkdr_util.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_bkdr_util.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_env_cfg.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_env_cfg.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_env_pkg.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_env_pkg.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_otf_scoreboard.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/flash_ctrl_otf_scoreboard.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/seq_lib/flash_ctrl_otf_base_vseq.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/seq_lib/flash_ctrl_otf_base_vseq.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/tb/tb.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/tb/tb.sv)

</details>



## Purpose and Scope

This page documents the IP-level Universal Verification Methodology (UVM) verification framework shared across all OpenTitan hardware IP blocks. This framework provides a common base infrastructure which includes the Common IP (CIP) verification library, DV base register classes (`dv_base_reg`, `dv_base_reg_block`), TileLink-UL (TL-UL) agents and protocol error injection sequences (`cip_base_vseq__tl_errors.svh`), memory backdoor access utilities (`mem_bkdr_util`), shadow register tests, and automated DV testbench scaffolding via `uvmdvgen`.

The goal is to standardize verification methodologies, minimize code duplication across IP verification teams, and ensure rigorous protocol and error checking while preserving flexibility for IP-specific features.

For chip-level verification, see [Chip-Level Verification Strategy](https://github.com/lowRISC/opentitan/wiki/3.3.1). For individual IP verification documentation, see the domain-specific pages under [Hardware IP Blocks](https://github.com/lowRISC/opentitan/wiki/3.2).

Sources: `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:1-158]()`, `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:1-100]()`

---

## CIP and DV Base Libraries

The CIP library (`hw/dv/sv/cip_lib/`) and DV base libraries (`hw/dv/sv/dv_lib/`, `hw/dv/sv/dv_base_reg/`) define the core architecture of OpenTitan IP verification environments.

### `cip_base_vseq`
The `cip_base_vseq` class extends `dv_base_vseq` and acts as the base virtual sequence for all IP-level test sequences. It provides:
- Parameterization over register blocks (`RAL_T`), configuration (`CFG_T`), coverage (`COV_T`), and virtual sequencers (`VIRTUAL_SEQUENCER_T`) `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:20-25]()`.
- Knobs for clearing interrupts (`do_clear_all_interrupts`), handling fatal alerts (`expect_fatal_alerts`), and managing transaction generators during reset `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:32-36]()`.
- Task `tl_access` for executing direct bus reads and writes with configurable error expectations, data masks, and timeouts `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:144-157]()`.
- Inclusion files for TL-UL errors, shadow register error checks, and security countermeasure fault injection `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:78-80]()`.

### `cip_base_scoreboard`
The `cip_base_scoreboard` class extends `dv_base_scoreboard` and manages scoreboarding for TL-UL traffic, alerts, and EDN/memory interactions:
- Analysis FIFOs (`tl_a_chan_fifos`, `tl_d_chan_fifos`, `alert_fifos`, `edn_fifos`) collect transactions from monitors `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:11-21]()`.
- Automated checks for bus protocol errors, alert protocol handshakes, and expected interrupt state transitions `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:135-143]()`.

### `dv_base_reg_block` and Register Classes
Register verification is anchored by `dv_base_reg_block`, `dv_base_reg`, and `dv_base_reg_field`:
- Manages mirrored values, shadowed register updates, and field-level access policies `[hw/dv/sv/dv_base_reg/dv_base_reg_block.sv:6-32]()`.
- Supports address decoding, unmapped address ranges, and register file exclusion objects (`csr_excl`) `[hw/dv/sv/dv_base_reg/dv_base_reg_block.sv:31-47]()`.

Sources: `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:1-158]()`, `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:1-83]()`, `[hw/dv/sv/dv_base_reg/dv_base_reg_block.sv:1-95]()`

---

## TileLink-UL (TL-UL) Agent and Error Sequences

OpenTitan IPs communicate over the TileLink-UL (TL-UL) protocol. The `tl_agent` (`hw/dv/sv/tl_agent/`) provides host and device functional blocks, drivers, monitors, and scoreboards.

### TL-UL Host Driver and Protocol Errors
The host driver (`tl_host_driver`) initiates A-channel requests, manages outstanding requests (`pending_a_req`), and drives D-channel ready responses `[hw/dv/sv/tl_agent/tl_host_driver.sv:6-112]()`. 

Error injection sequences (`cip_base_vseq__tl_errors.svh`) systematically test bus robustness by generating:
- **Unmapped Address Accesses:** Accessing valid address ranges that do not correspond to any register or memory, expecting error responses `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:32-65]()`.
- **Sub-Word / Less-Than-CSR-Width Writes:** Sending partial byte enables narrower than the register width, which must be rejected by the DUT without altering state `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:73-108]()`.
- **Protocol Errors:** Using `tl_host_protocol_err_seq` to inject malformed control signals or integrity violations `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:114-122]()`.

Sources: `[hw/dv/sv/tl_agent/tl_host_driver.sv:1-113]()`, `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:1-122]()`

---

## Backdoor Access with `mem_bkdr_util`

The `mem_bkdr_util` class (`hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv`) provides a class-based mechanism to manipulate and inspect memory instances in the design via RTL backdoor access without going through bus transactions `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:5-15]()`.

Key features include:
- **Runtime Configuration:** Initialized with hierarchical paths, bit width, depth, tiling parameters, and error detection schemes (parity, ECC) `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:15-62]()`.
- **Scrambling & ECC Support:** Integrates support for PRINCE-based memory scrambling rounds (`num_prince_rounds_half`) and multi-bit error injection up to `max_errors` `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:80-94]()`.
- **File Operations:** Coordinates file-based memory loading and dumping (`readmemh_event`, `writememh_event`) from testbench modules `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:82-91]()`.

Sources: `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:1-110]()`

---

## Shadow Register Verification and Error Testing

Many OpenTitan security-critical IP blocks implement shadow registers (duplicate storage with hardware comparison logic) to protect against fault injection. 

Shadow register verification in `cip_base_vseq` and `cip_base_scoreboard` verifies:
- **Shadow Update Errors:** Injecting mismatches between the first write and second write to a shadowed register triggers a shadow update error status flag (`shadow_update_err_status_fields`) and raises an alert `[hw/dv/sv/cip_lib/cip_base_env_cfg.sv:59-62]()`.
- **Shadow Storage Errors:** Backdoor-corrupting one of the duplicated storage flops inside the RTL triggers storage error detection mechanisms.

Sources: `[hw/dv/sv/cip_lib/cip_base_env_cfg.sv:55-63]()`, `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:75-80]()`

---

## Verification Scaffolding with `uvmdvgen`

To accelerate the creation of new IP verification environments, OpenTitan provides the `uvmdvgen` utility (`util/uvmdvgen/`). 

Given an IP HJSON specification, `uvmdvgen` automatically scaffolds:
- The DV environment directory structure (`hw/ip/<ip>/dv/`)
- Environment configuration (`<ip>_env_cfg.sv`), environment (`<ip>_env.sv`), and scoreboard (`<ip>_scoreboard.sv`)
- Virtual sequencer (`<ip>_virtual_sequencer.sv`) and base test sequence (`<ip>_base_vseq.sv`)
- UVM test files, testplan (`<ip>_testplan.hjson`), simulation build file (`rtl_<ip>_sim_vars.core`), and Bazel build rules.

Sources: `[util/uvmdvgen/]()` (implied by repository scaffolding tooling)

---

## Diagram: Natural Language to Code Entity Mapping

```mermaid
flowchart TD
    ConceptSeq["Test Sequence Concept"] --> ClassVSeq["cip_base_vseq"]
    ConceptScb["Scoreboard Concept"] --> ClassScb["cip_base_scoreboard"]
    ConceptReg["Register Model Concept"] --> ClassReg["dv_base_reg_block / dv_base_reg"]
    ConceptBus["Bus Agent Concept"] --> ClassBus["tl_host_driver / tl_monitor"]
    ConceptBkdr["Backdoor Access Concept"] --> ClassBkdr["mem_bkdr_util"]
    ConceptGen["Scaffolding Tool Concept"] --> ScriptGen["uvmdvgen"]

    subgraph CodeSpace ["Code Entity Space"]
    ClassVSeq
    ClassScb
    ClassReg
    ClassBus
    ClassBkdr
    ScriptGen
    end
```

Sources: `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq.sv:20-25]`, `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:5-10]`, `[hw/dv/sv/dv_base_reg/dv_base_reg_block.sv:6-10]`, `[hw/dv/sv/tl_agent/tl_host_driver.sv:6-7]`, `[hw/dv/sv/mem_bkdr_util/mem_bkdr_util.sv:15-16]`

---

## Diagram: TL-UL Transaction and Error Injection Flow

```mermaid
sequenceDiagram
    participant VSeq as "cip_base_vseq"
    participant TLSeq as "tl_host_custom_seq"
    participant Driver as "tl_host_driver"
    participant DUT as "DUT"
    participant Monitor as "tl_monitor"
    participant Scb as "cip_base_scoreboard"

    VSeq->>TLSeq: "`create_tl_access_error_case`"
    TLSeq->>Driver: Drive malformed/unmapped request
    Driver->>DUT: A channel transaction (addr/data/mask error)
    DUT->>Driver: D channel error response (`d_error = 1`)
    Driver->>Monitor: Observe transaction completion
    Monitor->>Scb: Analysis port push (`tl_seq_item`)
    Scb->>Scb: Validate error response & check expected alert
```

Sources: `[hw/dv/sv/cip_lib/seq_lib/cip_base_vseq__tl_errors.svh:5-25]`, `[hw/dv/sv/tl_agent/tl_host_driver.sv:50-100]`, `[hw/dv/sv/cip_lib/cip_base_scoreboard.sv:145-170]`

---

# Page: Lint, Formal and Synthesis Flows

# Lint, Formal and Synthesis Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/formal/tools/dvsim/common_fpv_cfg.hjson](hw/formal/tools/dvsim/common_fpv_cfg.hjson)
- [hw/formal/tools/jaspergold/fpv.tcl](hw/formal/tools/jaspergold/fpv.tcl)
- [hw/formal/tools/jaspergold/jaspergold.hjson](hw/formal/tools/jaspergold/jaspergold.hjson)
- [hw/formal/tools/jaspergold/synthesis_optimized.tcl](hw/formal/tools/jaspergold/synthesis_optimized.tcl)
- [hw/ip/prim/rtl/prim_fifo_assert.svh](hw/ip/prim/rtl/prim_fifo_assert.svh)
- [hw/ip/prim/rtl/prim_pad_wrapper_pkg.sv](hw/ip/prim/rtl/prim_pad_wrapper_pkg.sv)
- [hw/ip/prim_generic/lint/prim_generic_pad_wrapper.waiver](hw/ip/prim_generic/lint/prim_generic_pad_wrapper.waiver)
- [hw/ip/prim_generic/rtl/prim_pad_wrapper.sv](hw/ip/prim_generic/rtl/prim_pad_wrapper.sv)
- [hw/ip/prim_xilinx/rtl/prim_pad_wrapper.sv](hw/ip/prim_xilinx/rtl/prim_pad_wrapper.sv)
- [hw/ip/prim_xilinx_ultrascale/rtl/prim_pad_wrapper.sv](hw/ip/prim_xilinx_ultrascale/rtl/prim_pad_wrapper.sv)
- [hw/ip/rram_ctrl/dv/bkdr/rram_ctrl_bkdr_util_hier.svh](hw/ip/rram_ctrl/dv/bkdr/rram_ctrl_bkdr_util_hier.svh)
- [hw/ip/rram_ctrl/lint/rram_ctrl.waiver](hw/ip/rram_ctrl/lint/rram_ctrl.waiver)
- [hw/ip/rram_macro/README.md](hw/ip/rram_macro/README.md)
- [hw/ip/rram_macro/data/rram_macro.hjson](hw/ip/rram_macro/data/rram_macro.hjson)
- [hw/ip/rram_macro/lint/rram_macro.waiver](hw/ip/rram_macro/lint/rram_macro.waiver)
- [hw/ip/rram_macro/lint/rram_macro_lint.core](hw/ip/rram_macro/lint/rram_macro_lint.core)
- [hw/ip/rram_macro/pre_dv/rram_macro_sim.core](hw/ip/rram_macro/pre_dv/rram_macro_sim.core)
- [hw/ip/rram_macro/pre_dv/rram_macro_vendor_tests.core](hw/ip/rram_macro/pre_dv/rram_macro_vendor_tests.core)
- [hw/ip/rram_macro/pre_dv/rram_macro_vendor_tests.svh](hw/ip/rram_macro/pre_dv/rram_macro_vendor_tests.svh)
- [hw/ip/rram_macro/pre_dv/tb.sv](hw/ip/rram_macro/pre_dv/tb.sv)
- [hw/ip/rram_macro/rram_macro.core](hw/ip/rram_macro/rram_macro.core)
- [hw/ip/rram_macro/rram_macro_pkg.core](hw/ip/rram_macro/rram_macro_pkg.core)
- [hw/ip/rram_macro/rtl/rram_macro.sv](hw/ip/rram_macro/rtl/rram_macro.sv)
- [hw/ip/tlul/adapter_reg_racl.core](hw/ip/tlul/adapter_reg_racl.core)
- [hw/ip/tlul/lint/tlul_request_loopback.vlt](hw/ip/tlul/lint/tlul_request_loopback.vlt)
- [hw/ip/tlul/lint/tlul_request_loopback.waiver](hw/ip/tlul/lint/tlul_request_loopback.waiver)
- [hw/ip/tlul/request_loopback.core](hw/ip/tlul/request_loopback.core)
- [hw/ip/tlul/rtl/tlul_request_loopback.sv](hw/ip/tlul/rtl/tlul_request_loopback.sv)
- [hw/ip/tlul/tlul.core](hw/ip/tlul/tlul.core)
- [hw/ip_templates/clkmgr/dv/env/seq_lib/clkmgr_common_vseq.sv](hw/ip_templates/clkmgr/dv/env/seq_lib/clkmgr_common_vseq.sv)
- [hw/ip_templates/pinmux/fpv/pinmux_chip_expected_failure.hjson](hw/ip_templates/pinmux/fpv/pinmux_chip_expected_failure.hjson)
- [hw/top_darjeeling/dv/top_darjeeling_sim_cfgs.hjson](hw/top_darjeeling/dv/top_darjeeling_sim_cfgs.hjson)
- [hw/top_darjeeling/ip_autogen/clkmgr/dv/env/seq_lib/clkmgr_common_vseq.sv](hw/top_darjeeling/ip_autogen/clkmgr/dv/env/seq_lib/clkmgr_common_vseq.sv)
- [hw/top_darjeeling/lint/chip_darjeeling_asic.waiver](hw/top_darjeeling/lint/chip_darjeeling_asic.waiver)
- [hw/top_darjeeling/lint/top_darjeeling.vbl](hw/top_darjeeling/lint/top_darjeeling.vbl)
- [hw/top_darjeeling/lint/top_darjeeling.waiver](hw/top_darjeeling/lint/top_darjeeling.waiver)
- [hw/top_darjeeling/lint/top_darjeeling_dv_lint_cfgs.hjson](hw/top_darjeeling/lint/top_darjeeling_dv_lint_cfgs.hjson)
- [hw/top_darjeeling/lint/top_darjeeling_lint_cfgs.hjson](hw/top_darjeeling/lint/top_darjeeling_lint_cfgs.hjson)
- [hw/top_darjeeling/rtl/pad_orient_pkg.sv](hw/top_darjeeling/rtl/pad_orient_pkg.sv)
- [hw/top_earlgrey/dv/tb/chip_hier_macros.svh](hw/top_earlgrey/dv/tb/chip_hier_macros.svh)
- [hw/top_earlgrey/dv/tb/tb.sv](hw/top_earlgrey/dv/tb/tb.sv)
- [hw/top_earlgrey/dv/top_earlgrey_sim_cfgs.hjson](hw/top_earlgrey/dv/top_earlgrey_sim_cfgs.hjson)
- [hw/top_earlgrey/formal/after_load_tcl/otbn.tcl](hw/top_earlgrey/formal/after_load_tcl/otbn.tcl)
- [hw/top_earlgrey/formal/top_earlgrey_fpv_ip_cfgs.hjson](hw/top_earlgrey/formal/top_earlgrey_fpv_ip_cfgs.hjson)
- [hw/top_earlgrey/formal/top_earlgrey_fpv_sec_cm_cfgs.hjson](hw/top_earlgrey/formal/top_earlgrey_fpv_sec_cm_cfgs.hjson)
- [hw/top_earlgrey/ip/BUILD](hw/top_earlgrey/ip/BUILD)
- [hw/top_earlgrey/lint/chip_earlgrey_asic.waiver](hw/top_earlgrey/lint/chip_earlgrey_asic.waiver)
- [hw/top_earlgrey/lint/top_earlgrey.vbl](hw/top_earlgrey/lint/top_earlgrey.vbl)
- [hw/top_earlgrey/lint/top_earlgrey.waiver](hw/top_earlgrey/lint/top_earlgrey.waiver)
- [hw/top_earlgrey/lint/top_earlgrey_dv_lint_cfgs.hjson](hw/top_earlgrey/lint/top_earlgrey_dv_lint_cfgs.hjson)
- [hw/top_earlgrey/lint/top_earlgrey_fpv_lint_cfgs.hjson](hw/top_earlgrey/lint/top_earlgrey_fpv_lint_cfgs.hjson)
- [hw/top_earlgrey/lint/top_earlgrey_lint_cfgs.hjson](hw/top_earlgrey/lint/top_earlgrey_lint_cfgs.hjson)
- [hw/top_englishbreakfast/lint/top_englishbreakfast.vbl](hw/top_englishbreakfast/lint/top_englishbreakfast.vbl)
- [hw/top_englishbreakfast/lint/top_englishbreakfast.waiver](hw/top_englishbreakfast/lint/top_englishbreakfast.waiver)
- [util/site/blocks.json](util/site/blocks.json)
- [util/site/fetch_block_stats.py](util/site/fetch_block_stats.py)

</details>



## Purpose and Scope

This page details the static analysis, formal property verification (FPV), clock/reset domain crossing (CDC/RDC), and synthesis flows used across OpenTitan hardware designs (such as `top_earlgrey` and `top_darjeeling`). It covers how RTL linting is configured and batched via `dvsim` and FuseSoC, how waivers manage structural warnings, how JasperGold is driven for formal verification, and how synthesis environments are set up.

---

## 1. RTL Linting and Waiver Infrastructure

OpenTitan enforces strict RTL linting rules across all IP blocks and top-level designs. Lint regressions are managed via `dvsim` configurations (`_lint_cfgs.hjson`) that invoke lint tools for individual IPs and full chip assemblies.

When structural constructs (such as dedicated reset trees, scan multiplexers, or multi-driven analog pads) trigger lint errors, explicit waivers are maintained in per-top waiver files (`.waiver`).

### Lint Configuration Architecture

```mermaid
graph TD
    A["Top-Level Lint Config <br/> top_earlgrey_lint_cfgs.hjson"] -->|Imports| B["Common Project Config <br/> common_project_cfg.hjson"]
    A -->|Imports| C["Tool Lint Config <br/> common_lint_cfg.hjson"]
    A -->|Executes IP Batch| D["FuseSoC Cores <br/> lowrisc:ip:aes, lowrisc:ip:kmac"]
    E["Waiver File <br/> top_earlgrey.waiver"] -->|Suppresses| F["Lint Violations <br/> RESET_MUX, CLOCK_MUX"]
    
    subgraph "Code Entity Space"
      D
      E
      A
    end
```
*Sources: [hw/top_earlgrey/lint/top_earlgrey_lint_cfgs.hjson:1-35](), [hw/top_darjeeling/lint/top_darjeeling.waiver:1-25]()*

### Waiver Management Example
Waiver files use regular expressions to selectively mask intentional design patterns, such as dedicated reset routing or clock multiplexers:
* Reset multiplexers driven by specific primitives are waived in `top_darjeeling.waiver` [hw/top_darjeeling/lint/top_darjeeling.waiver:11-14]().
* Scan reset utilization and multi-driven pins connected to the Analog Sensor Top (AST) are handled via explicit rules in `chip_earlgrey_asic.waiver` [hw/top_earlgrey/lint/chip_earlgrey_asic.waiver:7-10]().

Sources:
- `hw/top_darjeeling/lint/top_darjeeling.waiver`
- `hw/top_darjeeling/lint/top_darjeeling_lint_cfgs.hjson`
- `hw/top_earlgrey/lint/top_earlgrey.waiver`
- `hw/top_earlgrey/lint/chip_earlgrey_asic.waiver`

---

## 2. Formal Property Verification (FPV) and JasperGold Flows

Formal verification in OpenTitan relies on JasperGold-driven flows configured via Tcl scripts and HJSON task descriptors. The primary FPV script (`hw/formal/tools/jaspergold/fpv.tcl`) handles design analysis, blackboxing of primitive macro blocks, clock/reset definition, and assertion evaluation.

### Formal Verification Pipeline

```mermaid
graph TD
    A["FPV HJSON Config <br/> top_earlgrey_fpv_ip_cfgs.hjson"] -->|Invokes| B["JasperGold Tcl Driver <br/> fpv.tcl"]
    B -->|Defines Analysis| C["Analyze Phase <br/> analyze -sv09 +define+FPV_ON"]
    C -->|Blackboxes Primitives| D["Blackbox Targets <br/> prim_ram_1p, prim_count"]
    B -->|Elaborates Top| E["Elaboration <br/> elaborate -top $env(DUT_TOP)"]
    E -->|Binds Clocks/Resets| F["Clock and Reset Setup <br/> clock clk_i -both_edges"]
    F -->|Evaluates SVA| G["Assertion / FPV Engine <br/> JasperGold Proof Tasks"]

    subgraph "Code Entity Space"
      B
      C
      E
    end
```
*Sources: [hw/formal/tools/jaspergold/fpv.tcl:30-105]()*, [hw/top_earlgrey/formal/top_earlgrey_fpv_ip_cfgs.hjson]()

### Key FPV Script Mechanics
* **Blackboxing Countermeasures**: When executing security countermeasure verification (`FpvSecCm`), primitives such as `prim_count`, `prim_double_lfsr`, `prim_onehot_check`, and memory wrappers (`prim_ram_1p`, `prim_ram_1p_scr`) are blackboxed to simplify state spaces [hw/formal/tools/jaspergold/fpv.tcl:43-54]().
* **Clock and Reset Expressions**: Distinct DUTs configure their multi-clock environments within `fpv.tcl`. For instance, `pinmux` defines dual clocks (`clk_i` and `clk_aon_i`) and combined active-low resets (`!rst_ni !rst_aon_ni !rst_sys_ni`) [hw/formal/tools/jaspergold/fpv.tcl:135-140]().

Sources:
- `hw/formal/tools/jaspergold/fpv.tcl`
- `hw/top_earlgrey/formal/top_earlgrey_fpv_ip_cfgs.hjson`

---

## 3. Clock Domain Crossing (CDC) and Reset Domain Crossing (RDC) Flows

OpenTitan uses dedicated synchronization primitives to safely pass control and data signals across asynchronous clock and reset boundaries.
* **Synchronizer Primitives**: Components like `prim_flop_2sync` and `prim_sync_reqack` handle multi-flop synchronization.
* **Waivers for Crossings**: Crossings that are structurally guaranteed by handshake protocols or static configuration are documented via lint and CDC waiver rules (e.g., `RESET_MUX`, `CLOCK_MUX`, and `MULTI_DRIVEN` rules found in top-level waiver files).

Sources:
- `hw/top_darjeeling/lint/top_darjeeling.waiver`
- `hw/top_earlgrey/lint/top_earlgrey.waiver`

---

## 4. Synthesis Setup

Synthesis flows target both FPGA evaluation boards (such as CW310/CW340 via Vivado) and ASIC netlists. The synthesis infrastructure integrates automatically generated top-level packages, pin mappings from HJSON definitions, and timing constraints (SDC/XDC).

Sources:
- `hw/formal/tools/jaspergold/synthesis_optimized.tcl`

---

# Page: Software Architecture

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

# Page: Secure Boot Chain

# Secure Boot Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/examples/sram_program/sram_program.ld](sw/device/examples/sram_program/sram_program.ld)
- [sw/device/lib/testing/test_framework/ottf_common.ld](sw/device/lib/testing/test_framework/ottf_common.ld)
- [sw/device/lib/testing/test_rom/test_rom_start.S](sw/device/lib/testing/test_rom/test_rom_start.S)
- [sw/device/silicon_creator/lib/drivers/rram_ctrl.c](sw/device/silicon_creator/lib/drivers/rram_ctrl.c)
- [sw/device/silicon_creator/lib/drivers/rram_ctrl.h](sw/device/silicon_creator/lib/drivers/rram_ctrl.h)
- [sw/device/silicon_creator/lib/drivers/rram_ctrl_info_pages.c](sw/device/silicon_creator/lib/drivers/rram_ctrl_info_pages.c)
- [sw/device/silicon_creator/lib/error.h](sw/device/silicon_creator/lib/error.h)
- [sw/device/silicon_creator/lib/flash_exc_handler.S](sw/device/silicon_creator/lib/flash_exc_handler.S)
- [sw/device/silicon_creator/lib/irq_asm.S](sw/device/silicon_creator/lib/irq_asm.S)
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
- [sw/device/silicon_creator/lib/rram_exc_handler.S](sw/device/silicon_creator/lib/rram_exc_handler.S)
- [sw/device/silicon_creator/manuf/lib/sram_program.ld](sw/device/silicon_creator/manuf/lib/sram_program.ld)
- [sw/device/silicon_creator/manuf/lib/sram_start.S](sw/device/silicon_creator/manuf/lib/sram_start.S)
- [sw/device/silicon_creator/manuf/lib/sram_start_no_ast_init.S](sw/device/silicon_creator/manuf/lib/sram_start_no_ast_init.S)
- [sw/device/silicon_creator/rom/rom.ld](sw/device/silicon_creator/rom/rom.ld)
- [sw/device/silicon_creator/rom/rom_epmp_init.S](sw/device/silicon_creator/rom/rom_epmp_init.S)
- [sw/device/silicon_creator/rom/rom_start.S](sw/device/silicon_creator/rom/rom_start.S)
- [sw/device/silicon_creator/rom_ext/BUILD](sw/device/silicon_creator/rom_ext/BUILD)
- [sw/device/silicon_creator/rom_ext/defs.bzl](sw/device/silicon_creator/rom_ext/defs.bzl)
- [sw/device/silicon_creator/rom_ext/e2e/handoff/fault_common.ld](sw/device/silicon_creator/rom_ext/e2e/handoff/fault_common.ld)
- [sw/device/silicon_creator/rom_ext/e2e/verified_boot/BUILD](sw/device/silicon_creator/rom_ext/e2e/verified_boot/BUILD)
- [sw/device/silicon_creator/rom_ext/rom_ext.c](sw/device/silicon_creator/rom_ext/rom_ext.c)
- [sw/device/silicon_creator/rom_ext/rom_ext_boot_services_unittest.cc](sw/device/silicon_creator/rom_ext/rom_ext_boot_services_unittest.cc)
- [sw/device/silicon_creator/rom_ext/rom_ext_common.ld](sw/device/silicon_creator/rom_ext/rom_ext_common.ld)
- [sw/device/silicon_creator/rom_ext/rom_ext_start.S](sw/device/silicon_creator/rom_ext/rom_ext_start.S)
- [sw/device/silicon_creator/rom_ext/sival/BUILD](sw/device/silicon_creator/rom_ext/sival/BUILD)
- [sw/device/silicon_creator/rom_ext/sival/sival_owner.c](sw/device/silicon_creator/rom_ext/sival/sival_owner.c)
- [sw/device/silicon_owner/bare_metal/bare_metal_common.ld](sw/device/silicon_owner/bare_metal/bare_metal_common.ld)
- [sw/device/tests/crypto/otcrypto_export_size.c](sw/device/tests/crypto/otcrypto_export_size.c)
- [sw/device/tests/rom_exit_immediately.S](sw/device/tests/rom_exit_immediately.S)
- [util/py/packages/impl/object_size/memory.py](util/py/packages/impl/object_size/memory.py)
- [util/py/scripts/mapfile_to_json.py](util/py/scripts/mapfile_to_json.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the OpenTitan secure boot chain, establishing a continuous chain of trust from immutable Mask ROM through the ROM_EXT second-stage bootloader to owner application firmware. At each stage transition, incoming binaries are cryptographically verified using signatures and policy checks before control is transferred.

As this is a parent overview page, deep implementation details are deferred to the child pages:
- **[First-Stage ROM](#4.1.1)** — Entry point (`rom_start.S`), Mask ROM FSM, ROM_EXT verification, ePMP setup, bootstrap, and test ROM configuration.
- **[ROM_EXT Second-Stage Bootloader](#4.1.2)** — Boot orchestration (`rom_ext_main`), ownership subsystem (`owner_block`, activation, unlock), boot services, and e2e test suites.
- **[Verified Boot and Signature Schemes](#4.1.3)** — Cryptographic signing infrastructure (ECDSA P-256, RSA, SPHINCS+), manifest structures, key management by lifecycle state, and offline/HSM signing workflows.
- **[Rescue and Firmware Update](#4.1.4)** — Emergency rescue modes (xmodem, SPI, USB DFU), boot service messages, and host-side tools (`opentitantool`).

Sources: [sw/device/silicon_creator/rom_ext/rom_ext.c:1-60]()

## Boot Chain Architecture Overview

The OpenTitan boot architecture divides the boot process into three distinct stages to ensure that core silicon root-of-trust logic remains decoupled from updatable platform and owner software.

```mermaid
graph TB
    subgraph "Stage 0: Mask ROM"
        ROM_START["Power-On Reset & Init"]
        ROM_VERIFY["Cryptographic Verification of ROM_EXT"]
    end
    
    subgraph "Stage 1: ROM_EXT"
        ROMEXT_MAIN["rom_ext_main()"]
        ROMEXT_OWNER["Ownership & Policy Checks"]
        ROMEXT_VERIFY["Cryptographic Verification of BL0"]
    end
    
    subgraph "Stage 2: Owner Firmware (BL0)"
        BL0_ENTRY["Owner Entry Point"]
        BL0_EXEC["Mission Mode Application"]
    end
    
    ROM_START --> ROM_VERIFY
    ROM_VERIFY -->|"Success"| ROMEXT_MAIN
    ROMEXT_MAIN --> ROMEXT_OWNER
    ROMEXT_OWNER --> ROMEXT_VERIFY
    ROMEXT_VERIFY -->|"Success"| BL0_ENTRY
    BL0_ENTRY --> BL0_EXEC
```

**Boot Chain Stages**: Progression from immutable silicon ROM to mutable owner firmware.

| Stage | Execution Context | Mutable | Primary Role |
|-------|------------------|---------|--------------|
| **Stage 0 (Mask ROM)** | On-chip Mask ROM | No | Hardware initialization, initial entropy/keymgr setup, and verifying ROM_EXT. |
| **Stage 1 (ROM_EXT)** | Flash (Slot A/B) | Yes (Signed) | Ownership policy enforcement, device attestation (DICE), boot services, and verifying owner firmware (BL0). |
| **Stage 2 (Owner Firmware)** | Flash (BL0 Slots) | Yes (Signed) | Application logic, runtime services, and mission-mode execution. |

For details on Stage 0, see [First-Stage ROM](#4.1.1). For details on Stage 1 orchestration, see [ROM_EXT Second-Stage Bootloader](#4.1.2).

Sources: [sw/device/silicon_creator/rom_ext/rom_ext.c:700](), [sw/device/silicon_creator/lib/ownership/ownership.c:69-125]()

## Cryptographic Verification and Manifests

Every updatable binary image (ROM_EXT and owner firmware) is prepended with a signed `manifest_t` structure. This manifest defines version constraints, security versions, load/entry addresses, and usage constraints alongside cryptographic signatures.

```mermaid
graph LR
    subgraph "Binary Image"
        MANIFEST["manifest_t<br/>(Header & Metadata)"]
        SIGNATURE["Cryptographic Signature<br/>(ECDSA / SPHINCS+ / Hybrid)"]
        PAYLOAD["Executable Code & Data"]
    end
    
    subgraph "Verification Engine"
        HASH["Compute SHA-256 Digest<br/>over Manifest & Payload Region"]
        CHECK_SIG["Verify Signature against Keyring"]
    end
    
    MANIFEST --> HASH
    PAYLOAD --> HASH
    HASH --> CHECK_SIG
    SIGNATURE --> CHECK_SIG
```

**Manifest Verification Flow**: Validation of signed executable regions.

Verification involves checking anti-rollback counters (minimum security versions), validating structural layout bounds, and verifying the digital signature using public keys stored in OTP or managed by the ownership subsystem.

For detailed signature algorithms, manifest field layouts, and offline/HSM signing flows, see [Verified Boot and Signature Schemes](#4.1.3).

Sources: [sw/device/silicon_creator/lib/error.h:96-108](), [sw/device/silicon_creator/lib/ownership/datatypes.h:174-195]()

## Key Management and Lifecycle State Integration

OpenTitan’s cryptographic keys and authorization policies change dynamically based on the device's lifecycle state (configured in OTP) and ownership state (stored in NVM info pages).

```mermaid
graph TB
    subgraph "Lifecycle States"
        TEST["TEST / DEV<br/>(Test keys & debug enabled)"]
        PROD["PROD / PROD_END<br/>(Production keys, locked debug)"]
        RMA["RMA<br/>(Failure analysis unlock)"]
    end
    
    subgraph "Ownership States"
        LOCKED["kOwnershipStateLockedOwner"]
        UNLOCKED_ANY["kOwnershipStateUnlockedAny"]
        UNLOCKED_SELF["kOwnershipStateUnlockedSelf"]
    end
    
    TEST --> PROD
    PROD --> RMA
    
    LOCKED -.->|"Ownership Transfer"| UNLOCKED_ANY
    UNLOCKED_ANY --> LOCKED
```

**Lifecycle and Ownership State Machine**: Key gating across chip lifecycle phases.

- **Manufacturing & Provisioning**: Initial keys are injected into OTP during wafer test and personalization. See [Manufacturing and Provisioning](#5).
- **Ownership Transfer**: In field deployment, devices support ownership transitions via signed activation packets and unlock mechanisms handled by ROM_EXT. For details, see [ROM_EXT Second-Stage Bootloader](#4.1.2).

Sources: [sw/device/silicon_creator/lib/ownership/datatypes.h:51-62](), [sw/device/silicon_creator/lib/ownership/ownership_activate.c:19-51]()

## Summary of Child Pages

To explore the secure boot chain in complete technical detail, refer to the child sections:
1. **[First-Stage ROM](#4.1.1)** — Low-level boot entry, Mask ROM FSM, and signature verification of ROM_EXT.
2. **[ROM_EXT Second-Stage Bootloader](#4.1.2)** — Boot management, ownership blocks, DICE integration, and boot services.
3. **[Verified Boot and Signature Schemes](#4.1.3)** — Cryptographic curves, manifest structures, and key distribution.
4. **[Rescue and Firmware Update](#4.1.4)** — Serial and transport recovery mechanisms.

Sources: [sw/device/silicon_creator/rom_ext/BUILD:38-46](), [sw/device/silicon_creator/rom_ext/sival/BUILD:133-150]()

---

# Page: First-Stage ROM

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

# Page: ROM_EXT Second-Stage Bootloader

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

# Page: Verified Boot and Signature Schemes

# Verified Boot and Signature Schemes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apt-requirements.txt](apt-requirements.txt)
- [ci/scripts/show-env.sh](ci/scripts/show-env.sh)
- [doc/getting_started/unofficial/fedora.md](doc/getting_started/unofficial/fedora.md)
- [hw/top_darjeeling/BUILD](hw/top_darjeeling/BUILD)
- [hw/top_darjeeling/dv/verilator/BUILD](hw/top_darjeeling/dv/verilator/BUILD)
- [hw/top_darjeeling/dv/verilator/chip_sim_tb.cc](hw/top_darjeeling/dv/verilator/chip_sim_tb.cc)
- [hw/top_darjeeling/sw/BUILD](hw/top_darjeeling/sw/BUILD)
- [hw/top_darjeeling/sw/dt/BUILD](hw/top_darjeeling/sw/dt/BUILD)
- [hw/top_darjeeling/sw/dt/sim_dv.c](hw/top_darjeeling/sw/dt/sim_dv.c)
- [hw/top_earlgrey/BUILD](hw/top_earlgrey/BUILD)
- [rules/manifest.bzl](rules/manifest.bzl)
- [rules/opentitan/cc.bzl](rules/opentitan/cc.bzl)
- [rules/opentitan/exec_env.bzl](rules/opentitan/exec_env.bzl)
- [rules/opentitan/fpga.bzl](rules/opentitan/fpga.bzl)
- [rules/opentitan/keyutils.bzl](rules/opentitan/keyutils.bzl)
- [rules/opentitan/legacy.bzl](rules/opentitan/legacy.bzl)
- [rules/opentitan/silicon.bzl](rules/opentitan/silicon.bzl)
- [rules/opentitan/sim_dv.bzl](rules/opentitan/sim_dv.bzl)
- [rules/opentitan/sim_verilator.bzl](rules/opentitan/sim_verilator.bzl)
- [rules/opentitan/transform.bzl](rules/opentitan/transform.bzl)
- [rules/ownership.bzl](rules/ownership.bzl)
- [rules/signing.bzl](rules/signing.bzl)
- [signing/BUILD](signing/BUILD)
- [sw/device/silicon_creator/lib/manifest.h](sw/device/silicon_creator/lib/manifest.h)
- [sw/device/silicon_creator/lib/ownership/keys/dummy/BUILD](sw/device/silicon_creator/lib/ownership/keys/dummy/BUILD)
- [sw/device/silicon_creator/lib/ownership/keys/fake/BUILD](sw/device/silicon_creator/lib/ownership/keys/fake/BUILD)
- [sw/device/silicon_creator/lib/ownership/mock_owner_verify.cc](sw/device/silicon_creator/lib/ownership/mock_owner_verify.cc)
- [sw/device/silicon_creator/lib/ownership/mock_owner_verify.h](sw/device/silicon_creator/lib/ownership/mock_owner_verify.h)
- [sw/device/silicon_creator/lib/ownership/owner_verify.h](sw/device/silicon_creator/lib/ownership/owner_verify.h)
- [sw/device/silicon_creator/lib/ownership/testdata/dummy_owner.json5](sw/device/silicon_creator/lib/ownership/testdata/dummy_owner.json5)
- [sw/device/silicon_creator/rom/e2e/BUILD](sw/device/silicon_creator/rom/e2e/BUILD)
- [sw/device/silicon_creator/rom/e2e/presigned_images/BUILD](sw/device/silicon_creator/rom/e2e/presigned_images/BUILD)
- [sw/device/silicon_creator/rom/keys/unauthorized/ecdsa/BUILD](sw/device/silicon_creator/rom/keys/unauthorized/ecdsa/BUILD)
- [sw/device/silicon_creator/rom/keys/unauthorized/spx/BUILD](sw/device/silicon_creator/rom/keys/unauthorized/spx/BUILD)
- [sw/device/silicon_creator/rom_ext/e2e/ownership/owner_transfer_inplace.c](sw/device/silicon_creator/rom_ext/e2e/ownership/owner_transfer_inplace.c)
- [sw/device/silicon_creator/rom_ext/sival/keys/BUILD](sw/device/silicon_creator/rom_ext/sival/keys/BUILD)
- [sw/device/silicon_creator/rom_ext/sival/keys/README.md](sw/device/silicon_creator/rom_ext/sival/keys/README.md)
- [sw/device/silicon_creator/rom_ext/sival/keys/appkey_dev_0.der](sw/device/silicon_creator/rom_ext/sival/keys/appkey_dev_0.der)
- [sw/device/silicon_creator/rom_ext/sival/keys/appkey_prod_0.der](sw/device/silicon_creator/rom_ext/sival/keys/appkey_prod_0.der)
- [sw/host/opentitanlib/src/image/image.rs](sw/host/opentitanlib/src/image/image.rs)
- [sw/host/opentitanlib/src/image/manifest.rs](sw/host/opentitanlib/src/image/manifest.rs)
- [sw/host/opentitanlib/src/image/manifest_def.rs](sw/host/opentitanlib/src/image/manifest_def.rs)
- [sw/host/opentitanlib/src/image/manifest_ext.rs](sw/host/opentitanlib/src/image/manifest_ext.rs)
- [sw/host/opentitanlib/src/util/file.rs](sw/host/opentitanlib/src/util/file.rs)
- [sw/host/opentitanlib/testdata/image/manifest.hjson](sw/host/opentitanlib/testdata/image/manifest.hjson)
- [sw/host/opentitanlib/testdata/image/manifest_ext.hjson](sw/host/opentitanlib/testdata/image/manifest_ext.hjson)
- [sw/host/opentitanlib/testdata/image/manifest_missing.hjson](sw/host/opentitanlib/testdata/image/manifest_missing.hjson)
- [sw/host/opentitantool/src/command/bootstrap.rs](sw/host/opentitantool/src/command/bootstrap.rs)
- [sw/host/opentitantool/src/command/ecdsa.rs](sw/host/opentitantool/src/command/ecdsa.rs)
- [sw/host/opentitantool/src/command/image.rs](sw/host/opentitantool/src/command/image.rs)
- [sw/host/opentitantool/src/command/spx.rs](sw/host/opentitantool/src/command/spx.rs)
- [sw/host/provisioning/orchestrator/tests/transition.bzl](sw/host/provisioning/orchestrator/tests/transition.bzl)
- [util/sh/scripts/BUILD](util/sh/scripts/BUILD)
- [yum-requirements.txt](yum-requirements.txt)

</details>



## Purpose and Scope

This page documents the verified boot process and cryptographic signature schemes used by `ROM_EXT` (the second-stage bootloader) to authenticate owner firmware before execution. It covers signature verification algorithms (ECDSA P-256, RSA, SPHINCS+, and ML-DSA-87 post-quantum extensions), key management through the owner application keyring, hardware acceleration via OTBN, and the integration with the manifest system.

For information about the `ROM_EXT` boot policy and slot selection, see [First-Stage ROM](#4.1.1) [sw/device/silicon_creator/rom/e2e/BUILD]()]. For details on the cryptography library's API and key blinding, see [Cryptography Library (cryptolib)](#4.2). For OTBN boot services in general (including attestation key generation), see [Silicon Creator Libraries and Drivers](#4.3).

Sources: [sw/device/silicon_creator/lib/manifest.h](), [sw/host/opentitanlib/src/image/manifest.rs]()

## Signature Verification Overview

`ROM_EXT` supports multiple signature schemes to balance security, performance, and quantum-resistance:

| Scheme | Algorithm | Key Size | Signature Size | Use Case |
|--------|-----------|----------|----------------|----------|
| **ECDSA P-256** | Elliptic Curve DSA | 256-bit | 512-bit (r,s) | Primary scheme, OTBN-accelerated |
| **RSA** | RSA PKCS#1 v1.5 | 3072-bit | 3072-bit | Alternative primary scheme |
| **Hybrid ECDSA/SPX+** | ECDSA + SPHINCS+ | 256-bit + 1056-bit | 512-bit + 17088-bit | Post-quantum resistant (SHAKE/SHA2) |
| **Hybrid ECDSA/ML-DSA** | ECDSA + ML-DSA-87 | 256-bit + 2592-bit | 512-bit + 4627-bit | Post-quantum resistant (FIPS-204) |

The verification process validates both the signature and that the signing key is present in the owner application keyring configured in OTP or flash info pages.

Sources: [sw/device/silicon_creator/lib/manifest.h](), [sw/host/opentitantool/src/command/image.rs:117-170]()

## Signature Verification Flow

Diagram: Signature Verification Code Execution Flow
```mermaid
graph TD
    Start["rom_ext_main() / rom_ext_verify()"] --> ComputeKeyID["ComputeKeyIDFromManifest()"]
    ComputeKeyID --> CheckExt["manifest_ext_get_spx_key() / mldsa"]
    CheckExt --> FindKey["owner_keyring_find_key()"]
    
    FindKey --> HashConstraints["hmac_sha256_init() / usage_constraints"]
    HashConstraints --> HashImage["hmac_sha256_update(digest_region)"]
    HashImage --> Finalize["hmac_sha256_final(&act_digest)"]
    
    Finalize --> CheckAlg{Key Algorithm Type}
    CheckAlg -->|ECDSA| ECDSAVerify["sigverify_ecdsa_p256_verify()"]
    CheckAlg -->|RSA| RSAVerify["sigverify_rsa_verify()"]
    CheckAlg -->|Hybrid| StartOTBN["sigverify_ecdsa_p256_start()"]
    
    StartOTBN --> RunIbex["rom_ext_spx_verify() / mldsa_verify()"]
    RunIbex --> FinishOTBN["sigverify_ecdsa_p256_finish()"]
    FinishOTBN --> CombineResult["Check both verifications == OK"]
    
    ECDSAVerify --> Result[Return Verification Status]
    RSAVerify --> Result
    CombineResult --> Result
    
    style Start fill:none
    style Result fill:none
    style FindKey fill:none
    style CheckAlg fill:none
```

Sources: [sw/device/silicon_creator/lib/manifest.h](), [sw/host/opentitanlib/src/image/manifest.rs:1-73]()

## Key Data Structures

### Manifest Signature Fields

The `manifest_t` structure contains the signature and public key information as defined in `sw/device/silicon_creator/lib/manifest.h` and mirrored in `sw/host/opentitanlib/src/image/manifest.rs`.

```mermaid
graph LR
    subgraph "manifest_t"
        Sig["signature (SigverifyBuffer)"]
        ResSig["reserved_signature (160B)"]
        Usage["usage_constraints (ManifestUsageConstraints)"]
        PubKey["pub_key (SigverifyBuffer)"]
        Exts["extensions (ManifestExtTable)"]
    end
    
    subgraph "Manifest Extensions"
        SPXKey["MANIFEST_EXT_ID_SPX_KEY"]
        SPXSig["MANIFEST_EXT_ID_SPX_SIGNATURE"]
        MLDSAKey["MANIFEST_EXT_ID_MLDSA87_KEY"]
        MLDSASig["MANIFEST_EXT_ID_MLDSA87_SIGNATURE"]
    end
    
    Exts --> SPXKey
    Exts --> SPXSig
    Exts --> MLDSAKey
    Exts --> MLDSASig
```

Sources: [sw/device/silicon_creator/lib/manifest.h:1-208](), [sw/host/opentitanlib/src/image/manifest.rs:93-120]()

## ECDSA P-256 Signature Verification

ECDSA signature verification is a primary authentication mechanism, hardware-accelerated by OTBN.

### Verification Process

The verification operates in two phases:
1. **Start Phase** (`sigverify_ecdsa_p256_start`): Loads the OTBN boot app, writes signature components `r` and `s`, public key coordinates `x` and `y`, and the message digest into OTBN DMEM, then starts execution [sw/host/opentitanlib/src/image/image.rs:79-106]().
2. **Finish Phase** (`sigverify_ecdsa_p256_finish`): Polls for completion, reads the recovered `r` value from DMEM, and performs a constant-time comparison against the signature `r` value [sw/host/opentitanlib/src/image/image.rs:97-106]().

Sources: [sw/host/opentitanlib/src/image/image.rs:79-135]()

## Hybrid and Post-Quantum Signature Verification

Hybrid signatures combine ECDSA with post-quantum algorithms such as SPHINCS+ or ML-DSA-87 (FIPS-204). 

### Verification Execution Model

During hybrid verification, the Ibex CPU executes the post-quantum signature check (`rom_ext_spx_verify` or `mldsa87_verify`) concurrently while OTBN computes the ECDSA P-256 verification. Both verifications must succeed for the image to be authenticated.

Sources: [sw/host/opentitanlib/src/image/image.rs:108-135]()

## OTBN Boot Services Integration

Diagram: OTBN Boot Services Data Flow
```mermaid
graph TB
    subgraph "Host Code / ROM_EXT"
        LoadApp["otbn_boot_app_load()"] --> WriteData["Write mode, msg, keys, sig to DMEM"]
        WriteData --> ExecStart["sc_otbn_execute_start()"]
    end
    
    subgraph "OTBN Hardware"
        ExecStart --> IMEM["IMEM Instruction Memory"]
        ExecStart --> DMEM["DMEM Data Memory"]
        IMEM --> Core["OTBN Execution Core"]
        DMEM --> Core
    end
    
    subgraph "Output Collection"
        Core --> Poll["Poll OTBN_INTR_STATE"]
        Poll --> ReadResults["Read ok flag and recovered r"]
    end
```

Sources: [sw/host/opentitantool/src/command/image.rs:1-80](), [sw/host/opentitanlib/src/image/image.rs:1-135]()

## Presigned Images and Signing Workflow

The build system can generate presigned images which embed manifests and public keys while leaving signature fields blank for offline or HSM signing.

```mermaid
graph TD
    Build["opentitan_binary Build"] --> Unsigned["Unsigned Binary (.bin)"]
    Unsigned --> PreUpdate["opentitantool image manifest update"]
    PreUpdate --> PreSign["Pre-signing Image (.pre-signing)"]
    PreSign --> Digest["opentitantool image digest"]
    Digest --> DigestFile["Digest File (.digest)"]
    
    DigestFile --> HSM["Offline HSM / hsmtool sign"]
    HSM --> Sig["Signature File (.sig)"]
    
    Sig --> Embed["opentitantool image manifest update"]
    Embed --> Final["Final Signed Firmware Image"]
```

Sources: [sw/host/opentitantool/src/command/image.rs:117-170](), [sw/host/opentitanlib/src/image/image.rs:135-205]()

---

# Page: Rescue and Firmware Update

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

# Page: Cryptography Library (cryptolib)

# Cryptography Library (cryptolib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/security/cryptolib/cryptolib_api.md](doc/security/cryptolib/cryptolib_api.md)
- [sw/device/lib/crypto/BUILD](sw/device/lib/crypto/BUILD)
- [sw/device/lib/crypto/configs/crypto_fips_all.txt](sw/device/lib/crypto/configs/crypto_fips_all.txt)
- [sw/device/lib/crypto/impl/BUILD](sw/device/lib/crypto/impl/BUILD)
- [sw/device/lib/crypto/impl/cmvp.h](sw/device/lib/crypto/impl/cmvp.h)
- [sw/device/lib/crypto/impl/cmvp_unittest.cc](sw/device/lib/crypto/impl/cmvp_unittest.cc)
- [sw/device/lib/crypto/include/BUILD](sw/device/lib/crypto/include/BUILD)
- [sw/device/lib/crypto/include/otcrypto.h](sw/device/lib/crypto/include/otcrypto.h)
- [sw/device/tests/crypto/BUILD](sw/device/tests/crypto/BUILD)
- [sw/device/tests/crypto/otcrypto_interface.c](sw/device/tests/crypto/otcrypto_interface.c)
- [sw/device/tests/crypto/otcrypto_interface.h](sw/device/tests/crypto/otcrypto_interface.h)

</details>



The OpenTitan Cryptography Library (`otcrypto`) provides a comprehensive C-based API for cryptographic operations on OpenTitan secure silicon. The library leverages hardware acceleration blocks (AES, OTBN, HMAC, KMAC) to deliver efficient symmetric and asymmetric schemes while enforcing side-channel and fault-injection countermeasures such as key blinding, masking, and hardened error propagation.

For API usage documentation and guidelines, see `doc/security/cryptolib/cryptolib_api.md` [doc/security/cryptolib/cryptolib_api.md:1-26](). For provisioning flows leveraging cryptolib, see [Provisioning Infrastructure](#5.2).

## Architecture and Public API

The cryptography library is structured into a public API header layer (`sw/device/lib/crypto/include/`), an implementation layer (`sw/device/lib/crypto/impl/`), and a hardware driver layer (`sw/device/lib/crypto/drivers/`). The unified API is exposed through `otcrypto.h` [sw/device/lib/crypto/include/otcrypto.h:1-49]().

```mermaid
graph TB
    subgraph "Public API Layer"
        API["otcrypto.h<br/>(Unified Headers)"]
        DATATYPES["datatypes.h<br/>(Buffers & Status)"]
    end
    
    subgraph "Implementation Layer"
        IMPL["sw/device/lib/crypto/impl/<br/>(Symmetric, Asymmetric, KDF, DRBG)"]
    end
    
    subgraph "Hardware Drivers"
        DRV["sw/device/lib/crypto/drivers/<br/>(AES, OTBN, HMAC, KMAC, Keymgr)"]
    end
    
    subgraph "Hardware Blocks"
        HW["OpenTitan HW IPs<br/>(hw/ip/*)"]
    end
    
    API --> IMPL
    DATATYPES --> IMPL
    IMPL --> DRV
    DRV --> HW
```

Sources: [sw/device/lib/crypto/include/otcrypto.h:1-49](), [sw/device/lib/crypto/BUILD:1-56]()

## FIPS and CMVP Modes

The cryptolib supports compile-time and runtime configurations for FIPS compliance and Cryptographic Module Validation Program (CMVP) evaluation. When built with FIPS mode enabled (via Bazel configurations and the `FIPS_MODE` definition), the library restricts available functions to approved algorithms and tracks service indicators using `otcrypto_cmvp_service_indicator` [sw/device/lib/crypto/include/cmvp.h:1-38]().

```mermaid
graph LR
    subgraph "FIPS Compilation"
        CONFIG["Bazel Configs<br/>//sw/device/lib/crypto/configs:hashed"]
        DEF["FIPS_MODE Define"]
    end
    
    subgraph "Runtime Verification"
        CMVP["otcrypto_cmvp_service_indicator()<br/>sw/device/lib/crypto/impl/cmvp.h"]
        STATUS["otcrypto_init / otcrypto_eval_exit<br/>(Health checks & Alerts)"]
    end
    
    CONFIG --> DEF
    DEF --> CMVP
    CMVP --> STATUS
```

Sources: [doc/security/cryptolib/cryptolib_api.md:60-73](), [sw/device/lib/crypto/impl/cmvp.h:1-187]()

## Cryptographic Drivers and Symmetric Primitives

Low-level hardware drivers for AES, HMAC, KMAC, Key Manager, and Entropy sources compose the foundation for symmetric primitives. These components handle key wrapping, keyblobs, AES modes (including GCM and KWP), HKDF/KDF, and hardened memory operations.

For complete technical details, code layouts, and driver implementations, see [Cryptographic Drivers and Symmetric Primitives](#4.2.1).

Sources: [sw/device/lib/crypto/impl/BUILD:1-77](), [sw/device/lib/crypto/BUILD:1-56]()

## Asymmetric Cryptography and OTBN Programs

Asymmetric cryptographic schemes—such as RSA (2048, 3072, 4096), ECDSA/ECDH (P-256, P-384), Curve25519/Ed25519, and post-quantum ML-DSA-87—are implemented using a combination of Ibex software logic and OpenTitan Big Number Accelerator (OTBN) assembly routines located in `sw/otbn/crypto`.

For details on OTBN instruction models, assembly pipelines, and curve arithmetic, see [Asymmetric Cryptography and OTBN Programs](#4.2.2).

Sources: [sw/device/lib/crypto/impl/BUILD:176-242](), [sw/device/lib/crypto/BUILD:1-56]()

## Cryptotest Framework

To validate cryptographic algorithms against standardized test vectors (NIST ACVP, Wycheproof, KATs), OpenTitan uses the cryptotest framework. This framework includes Bazel macros, ujson firmware command dispatchers, and host-side Rust runners.

For details on test vector generation, runner execution, and algorithm test coverage, see [Cryptotest Framework](#4.2.3).

Sources: [sw/device/tests/crypto/BUILD:1-50](), [sw/device/tests/crypto/otcrypto_interface.h:1-60]()

---

# Page: Cryptographic Drivers and Symmetric Primitives

# Cryptographic Drivers and Symmetric Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/lib/base/crc32.h](sw/device/lib/base/crc32.h)
- [sw/device/lib/base/hardened_memory.c](sw/device/lib/base/hardened_memory.c)
- [sw/device/lib/base/hardened_memory.h](sw/device/lib/base/hardened_memory.h)
- [sw/device/lib/base/hardened_memory_unittest.cc](sw/device/lib/base/hardened_memory_unittest.cc)
- [sw/device/lib/base/random_order.c](sw/device/lib/base/random_order.c)
- [sw/device/lib/base/random_order.h](sw/device/lib/base/random_order.h)
- [sw/device/lib/base/random_order_unittest.cc](sw/device/lib/base/random_order_unittest.cc)
- [sw/device/lib/crypto/drivers/BUILD](sw/device/lib/crypto/drivers/BUILD)
- [sw/device/lib/crypto/drivers/aes.c](sw/device/lib/crypto/drivers/aes.c)
- [sw/device/lib/crypto/drivers/aes.h](sw/device/lib/crypto/drivers/aes.h)
- [sw/device/lib/crypto/drivers/aes_test.c](sw/device/lib/crypto/drivers/aes_test.c)
- [sw/device/lib/crypto/drivers/entropy.c](sw/device/lib/crypto/drivers/entropy.c)
- [sw/device/lib/crypto/drivers/entropy.h](sw/device/lib/crypto/drivers/entropy.h)
- [sw/device/lib/crypto/drivers/entropy_kat.c](sw/device/lib/crypto/drivers/entropy_kat.c)
- [sw/device/lib/crypto/drivers/entropy_kat.h](sw/device/lib/crypto/drivers/entropy_kat.h)
- [sw/device/lib/crypto/drivers/entropy_test.c](sw/device/lib/crypto/drivers/entropy_test.c)
- [sw/device/lib/crypto/drivers/hmac.c](sw/device/lib/crypto/drivers/hmac.c)
- [sw/device/lib/crypto/drivers/hmac.h](sw/device/lib/crypto/drivers/hmac.h)
- [sw/device/lib/crypto/drivers/hmac_test.c](sw/device/lib/crypto/drivers/hmac_test.c)
- [sw/device/lib/crypto/drivers/kmac.c](sw/device/lib/crypto/drivers/kmac.c)
- [sw/device/lib/crypto/drivers/kmac.h](sw/device/lib/crypto/drivers/kmac.h)
- [sw/device/lib/crypto/drivers/kmac_test.c](sw/device/lib/crypto/drivers/kmac_test.c)
- [sw/device/lib/crypto/drivers/mock_entropy.cc](sw/device/lib/crypto/drivers/mock_entropy.cc)
- [sw/device/lib/crypto/drivers/mock_rv_core_ibex.cc](sw/device/lib/crypto/drivers/mock_rv_core_ibex.cc)
- [sw/device/lib/crypto/drivers/rv_core_ibex.c](sw/device/lib/crypto/drivers/rv_core_ibex.c)
- [sw/device/lib/crypto/drivers/rv_core_ibex.h](sw/device/lib/crypto/drivers/rv_core_ibex.h)
- [sw/device/lib/crypto/drivers/rv_core_ibex_test.c](sw/device/lib/crypto/drivers/rv_core_ibex_test.c)
- [sw/device/lib/crypto/impl/aes.c](sw/device/lib/crypto/impl/aes.c)
- [sw/device/lib/crypto/impl/aes_gcm.c](sw/device/lib/crypto/impl/aes_gcm.c)
- [sw/device/lib/crypto/impl/aes_gcm/BUILD](sw/device/lib/crypto/impl/aes_gcm/BUILD)
- [sw/device/lib/crypto/impl/aes_gcm/aes_gcm.c](sw/device/lib/crypto/impl/aes_gcm/aes_gcm.c)
- [sw/device/lib/crypto/impl/aes_gcm/aes_gcm.h](sw/device/lib/crypto/impl/aes_gcm/aes_gcm.h)
- [sw/device/lib/crypto/impl/aes_gcm/ghash.c](sw/device/lib/crypto/impl/aes_gcm/ghash.c)
- [sw/device/lib/crypto/impl/aes_gcm/ghash.h](sw/device/lib/crypto/impl/aes_gcm/ghash.h)
- [sw/device/lib/crypto/impl/aes_gcm/ghash_unittest.cc](sw/device/lib/crypto/impl/aes_gcm/ghash_unittest.cc)
- [sw/device/lib/crypto/impl/aes_kwp/BUILD](sw/device/lib/crypto/impl/aes_kwp/BUILD)
- [sw/device/lib/crypto/impl/aes_kwp/aes_kwp.c](sw/device/lib/crypto/impl/aes_kwp/aes_kwp.c)
- [sw/device/lib/crypto/impl/aes_kwp/aes_kwp.h](sw/device/lib/crypto/impl/aes_kwp/aes_kwp.h)
- [sw/device/lib/crypto/impl/cmac.c](sw/device/lib/crypto/impl/cmac.c)
- [sw/device/lib/crypto/impl/cmac_kdf.c](sw/device/lib/crypto/impl/cmac_kdf.c)
- [sw/device/lib/crypto/impl/cmvp.c](sw/device/lib/crypto/impl/cmvp.c)
- [sw/device/lib/crypto/impl/config.c](sw/device/lib/crypto/impl/config.c)
- [sw/device/lib/crypto/impl/drbg.c](sw/device/lib/crypto/impl/drbg.c)
- [sw/device/lib/crypto/impl/entropy_src.c](sw/device/lib/crypto/impl/entropy_src.c)
- [sw/device/lib/crypto/impl/hkdf.c](sw/device/lib/crypto/impl/hkdf.c)
- [sw/device/lib/crypto/impl/hmac.c](sw/device/lib/crypto/impl/hmac.c)
- [sw/device/lib/crypto/impl/integrity.c](sw/device/lib/crypto/impl/integrity.c)
- [sw/device/lib/crypto/impl/kats.c](sw/device/lib/crypto/impl/kats.c)
- [sw/device/lib/crypto/impl/kats.h](sw/device/lib/crypto/impl/kats.h)
- [sw/device/lib/crypto/impl/kdf_ctr.c](sw/device/lib/crypto/impl/kdf_ctr.c)
- [sw/device/lib/crypto/impl/key_transport.c](sw/device/lib/crypto/impl/key_transport.c)
- [sw/device/lib/crypto/impl/key_transport_unittest.cc](sw/device/lib/crypto/impl/key_transport_unittest.cc)
- [sw/device/lib/crypto/impl/keyblob.c](sw/device/lib/crypto/impl/keyblob.c)
- [sw/device/lib/crypto/impl/keyblob.h](sw/device/lib/crypto/impl/keyblob.h)
- [sw/device/lib/crypto/impl/keyblob_unittest.cc](sw/device/lib/crypto/impl/keyblob_unittest.cc)
- [sw/device/lib/crypto/impl/kmac.c](sw/device/lib/crypto/impl/kmac.c)
- [sw/device/lib/crypto/impl/kmac_kdf.c](sw/device/lib/crypto/impl/kmac_kdf.c)
- [sw/device/lib/crypto/impl/mock_state.cc](sw/device/lib/crypto/impl/mock_state.cc)
- [sw/device/lib/crypto/impl/self_integrity.c](sw/device/lib/crypto/impl/self_integrity.c)
- [sw/device/lib/crypto/impl/sha2.c](sw/device/lib/crypto/impl/sha2.c)
- [sw/device/lib/crypto/impl/sha3.c](sw/device/lib/crypto/impl/sha3.c)
- [sw/device/lib/crypto/impl/state.c](sw/device/lib/crypto/impl/state.c)
- [sw/device/lib/crypto/impl/state.h](sw/device/lib/crypto/impl/state.h)
- [sw/device/lib/crypto/impl/status.h](sw/device/lib/crypto/impl/status.h)
- [sw/device/lib/crypto/impl/status_unittest.cc](sw/device/lib/crypto/impl/status_unittest.cc)
- [sw/device/lib/crypto/include/aes.h](sw/device/lib/crypto/include/aes.h)
- [sw/device/lib/crypto/include/aes_gcm.h](sw/device/lib/crypto/include/aes_gcm.h)
- [sw/device/lib/crypto/include/api_config.bzl](sw/device/lib/crypto/include/api_config.bzl)
- [sw/device/lib/crypto/include/cmac.h](sw/device/lib/crypto/include/cmac.h)
- [sw/device/lib/crypto/include/cmvp.h](sw/device/lib/crypto/include/cmvp.h)
- [sw/device/lib/crypto/include/config.h](sw/device/lib/crypto/include/config.h)
- [sw/device/lib/crypto/include/drbg.h](sw/device/lib/crypto/include/drbg.h)
- [sw/device/lib/crypto/include/entropy_src.h](sw/device/lib/crypto/include/entropy_src.h)
- [sw/device/lib/crypto/include/hkdf.h](sw/device/lib/crypto/include/hkdf.h)
- [sw/device/lib/crypto/include/hmac.h](sw/device/lib/crypto/include/hmac.h)
- [sw/device/lib/crypto/include/integrity.h](sw/device/lib/crypto/include/integrity.h)
- [sw/device/lib/crypto/include/kdf_ctr.h](sw/device/lib/crypto/include/kdf_ctr.h)
- [sw/device/lib/crypto/include/key_transport.h](sw/device/lib/crypto/include/key_transport.h)
- [sw/device/lib/crypto/include/kmac.h](sw/device/lib/crypto/include/kmac.h)
- [sw/device/lib/crypto/include/kmac_kdf.h](sw/device/lib/crypto/include/kmac_kdf.h)
- [sw/device/lib/crypto/include/self_integrity.h](sw/device/lib/crypto/include/self_integrity.h)
- [sw/device/lib/crypto/include/sha2.h](sw/device/lib/crypto/include/sha2.h)
- [sw/device/lib/crypto/include/sha3.h](sw/device/lib/crypto/include/sha3.h)
- [sw/device/silicon_creator/lib/drivers/mock_rnd.cc](sw/device/silicon_creator/lib/drivers/mock_rnd.cc)
- [sw/device/silicon_creator/lib/drivers/rnd.c](sw/device/silicon_creator/lib/drivers/rnd.c)
- [sw/device/tests/crypto/aes_functest.c](sw/device/tests/crypto/aes_functest.c)
- [sw/device/tests/crypto/aes_gcm_functest.c](sw/device/tests/crypto/aes_gcm_functest.c)
- [sw/device/tests/crypto/aes_gcm_testutils.c](sw/device/tests/crypto/aes_gcm_testutils.c)
- [sw/device/tests/crypto/aes_gcm_timing_functest.c](sw/device/tests/crypto/aes_gcm_timing_functest.c)
- [sw/device/tests/crypto/aes_kwp_functest.c](sw/device/tests/crypto/aes_kwp_functest.c)
- [sw/device/tests/crypto/aes_kwp_kat_functest.c](sw/device/tests/crypto/aes_kwp_kat_functest.c)
- [sw/device/tests/crypto/aes_kwp_sideload_functest.c](sw/device/tests/crypto/aes_kwp_sideload_functest.c)
- [sw/device/tests/crypto/cmac_functest.c](sw/device/tests/crypto/cmac_functest.c)
- [sw/device/tests/crypto/cryptotest/firmware/aes.c](sw/device/tests/crypto/cryptotest/firmware/aes.c)
- [sw/device/tests/crypto/cryptotest/firmware/aes_gcm.c](sw/device/tests/crypto/cryptotest/firmware/aes_gcm.c)
- [sw/device/tests/crypto/cryptotest/firmware/hkdf.c](sw/device/tests/crypto/cryptotest/firmware/hkdf.c)
- [sw/device/tests/crypto/cryptotest/firmware/hkdf_otbn.c](sw/device/tests/crypto/cryptotest/firmware/hkdf_otbn.c)
- [sw/device/tests/crypto/cryptotest/firmware/hmac.c](sw/device/tests/crypto/cryptotest/firmware/hmac.c)
- [sw/device/tests/crypto/cryptotest/firmware/kdf.c](sw/device/tests/crypto/cryptotest/firmware/kdf.c)
- [sw/device/tests/crypto/cryptotest/firmware/kmac.c](sw/device/tests/crypto/cryptotest/firmware/kmac.c)
- [sw/device/tests/crypto/drbg_functest.c](sw/device/tests/crypto/drbg_functest.c)
- [sw/device/tests/crypto/ecdsa_p256_verify_functest.c](sw/device/tests/crypto/ecdsa_p256_verify_functest.c)
- [sw/device/tests/crypto/hkdf_functest.c](sw/device/tests/crypto/hkdf_functest.c)
- [sw/device/tests/crypto/hkdf_otbn_masked_functest.c](sw/device/tests/crypto/hkdf_otbn_masked_functest.c)
- [sw/device/tests/crypto/hmac_functest.c](sw/device/tests/crypto/hmac_functest.c)
- [sw/device/tests/crypto/hmac_multistream_functest.c](sw/device/tests/crypto/hmac_multistream_functest.c)
- [sw/device/tests/crypto/hmac_sha256_functest.c](sw/device/tests/crypto/hmac_sha256_functest.c)
- [sw/device/tests/crypto/hmac_sha384_functest.c](sw/device/tests/crypto/hmac_sha384_functest.c)
- [sw/device/tests/crypto/hmac_sha512_functest.c](sw/device/tests/crypto/hmac_sha512_functest.c)
- [sw/device/tests/crypto/kats_functest.c](sw/device/tests/crypto/kats_functest.c)
- [sw/device/tests/crypto/kdf_hmac_ctr_functest.c](sw/device/tests/crypto/kdf_hmac_ctr_functest.c)
- [sw/device/tests/crypto/kdf_kmac_functest.c](sw/device/tests/crypto/kdf_kmac_functest.c)
- [sw/device/tests/crypto/kdf_kmac_sideload_functest.c](sw/device/tests/crypto/kdf_kmac_sideload_functest.c)
- [sw/device/tests/crypto/kmac_functest.c](sw/device/tests/crypto/kmac_functest.c)
- [sw/device/tests/crypto/kmac_sideload_functest.c](sw/device/tests/crypto/kmac_sideload_functest.c)
- [sw/device/tests/crypto/rsa_3072_encryption_functest.c](sw/device/tests/crypto/rsa_3072_encryption_functest.c)
- [sw/device/tests/crypto/rsa_4096_encryption_functest.c](sw/device/tests/crypto/rsa_4096_encryption_functest.c)
- [sw/device/tests/crypto/sha256_functest.c](sw/device/tests/crypto/sha256_functest.c)
- [sw/device/tests/crypto/sha384_functest.c](sw/device/tests/crypto/sha384_functest.c)
- [sw/device/tests/crypto/sha512_functest.c](sw/device/tests/crypto/sha512_functest.c)
- [sw/device/tests/crypto/stateful_kats_functest.c](sw/device/tests/crypto/stateful_kats_functest.c)
- [sw/device/tests/crypto/status_functest.c](sw/device/tests/crypto/status_functest.c)
- [sw/device/tests/crypto/symmetric_keygen_functest.c](sw/device/tests/crypto/symmetric_keygen_functest.c)

</details>



## Purpose and Scope

This page details the low-level hardware drivers and symmetric cryptographic primitive implementations that form the foundation of the OpenTitan cryptography library (`cryptolib`). These components provide direct, register-level control over hardware IP blocks (`hmac`, `kmac`, `aes`, `keymgr_dpe`, `entropy`, `otbn`, `rv_core_ibex`) and compose them into robust symmetric primitives and key management pipelines (`hash.c`, `mac.c`, `sha2.c`, `sha3.c`, AES modes, AES-GCM, AES-KWP, HKDF, KDF, key transport, and keyblob handling).

Each driver enforces strict security invariants, including hardware entropy complex verification, key integrity checks, multi-share masking, and side-channel analysis (SCA) / fault injection (FI) countermeasures using hardened memory utilities.

For the higher-level public API (`otcrypto_*`) that wraps these drivers, see [Cryptography Library (cryptolib)](#4.2). For hardware IP specifications, see [Hardware IP Blocks](#3.2). All driver source files reside under `sw/device/lib/crypto/drivers/` and `sw/device/lib/crypto/impl/`.

Sources: 
[sw/device/lib/crypto/drivers/BUILD:1-73](), 
[sw/device/lib/crypto/impl/aes.c:1-53]()

---

## Driver Layer Architecture and Hardened Memory Utilities

The cryptolib architecture separates public interfaces (`include/`), implementation and composition logic (`impl/`), and low-level hardware abstraction (`drivers/`). To protect against fault injection and side-channel leakage, cryptographic state and operations rely heavily on hardened memory utilities (`sw/device/lib/base/hardened_memory.h`) and hardened boolean checks (`sw/device/lib/base/hardened.h`).

### Hardened Memory Utilities
- `hardened_memcpy`: Secure memory copy routine designed to minimize timing variations.
- `hardened_memshred`: Overwrites sensitive memory buffers (such as key shares and intermediate states) with random or zero data.
- `hardened_xor_in_place`: Performs secure in-place XOR operations on blinded key shares or state vectors.

**Diagram: Natural Language to Code Entity Mapping: Cryptolib Stack & Hardened Utilities**

```mermaid
graph TD
    subgraph "Public API Layer (include/)"
        A1["otcrypto_aes_encrypt()\nsw/device/lib/crypto/include/aes.h"]
        A2["otcrypto_kmac()\nsw/device/lib/crypto/include/kmac.h"]
    end

    subgraph "Implementation & Composition Layer (impl/)"
        B1["aes_key_construct()\nsw/device/lib/crypto/impl/aes.c"]
        B2["hmac_key_construct()\nsw/device/lib/crypto/impl/hmac.c"]
        B3["otcrypto_symmetric_keygen()\nsw/device/lib/crypto/impl/key_transport.c"]
    end

    subgraph "Hardware Driver Layer (drivers/)"
        C1["aes_write_key()\nsw/device/lib/crypto/drivers/aes.c"]
        C2["hmac_idle_wait()\nsw/device/lib/crypto/drivers/hmac.c"]
        C3["kmac_base()\nsw/device/lib/crypto/drivers/kmac.c"]
    end

    subgraph "Hardened Base Utilities (base/)"
        D1["hardened_memshred()\nsw/device/lib/base/hardened_memory.h"]
        D2["hardened_memcpy()\nsw/device/lib/base/hardened_memory.h"]
        D3["launder32()\nsw/device/lib/base/hardened.h"]
    end

    A1 --> B1
    A2 --> B2
    B1 --> C1
    B2 --> C2
    B3 --> D1
    C1 --> D2
    C1 --> D3
```

Sources: 
[sw/device/lib/crypto/impl/aes.c:47-138](), 
[sw/device/lib/crypto/drivers/aes.c:100-133](), 
[sw/device/lib/crypto/impl/hmac.c:82-166]()

---

## Low-Level Hardware Drivers

### HMAC Driver
**Files:** `sw/device/lib/crypto/drivers/hmac.c`, `hmac.h`

The HMAC driver controls the `hmac` hardware IP, supporting SHA-2 (SHA-256, SHA-384, SHA-512) and HMAC message authentication. It manages register-level configurations such as key swapping (`HMAC_CFG_KEY_SWAP_BIT`), digest swapping (`HMAC_CFG_DIGEST_SWAP_BIT`), and polling the `HMAC_STATUS` register for idle and error conditions [sw/device/lib/crypto/drivers/hmac.c:129-146].

- `hmac_idle_wait`: Polls `HMAC_STATUS` with a strict timeout (`kNumIterTimeout = 200`) to ensure hardware is idle and free of fatal errors [sw/device/lib/crypto/drivers/hmac.c:129-146].
- `hmac_context_wipe`: Erases sensitive stack context structures using random values fetched via `ibex_rnd32_read` [sw/device/lib/crypto/drivers/hmac.c:310-330].

Sources: 
[sw/device/lib/crypto/drivers/hmac.c:1-146](), 
[sw/device/lib/crypto/drivers/hmac.h:1-91]()

### KMAC Driver
**Files:** `sw/device/lib/crypto/drivers/kmac.c`, `kmac.h`

The KMAC driver interfaces with the Keccak-based `kmac` hardware IP, supporting SHA-3, SHAKE, cSHAKE, and KMAC operations.
- `kmac_base`: Resolves the primary register block address using device table queries (`dt_kmac_primary_reg_block`) [sw/device/lib/crypto/drivers/kmac.c:68-70].
- Key management: Handles two-share blinded keys (`KEY_SHARE0` and `KEY_SHARE1` multi-registers) or sideloaded keys via the key manager [sw/device/lib/crypto/drivers/kmac.c:87-147].

Sources: 
[sw/device/lib/crypto/drivers/kmac.c:1-70](), 
[sw/device/lib/crypto/drivers/kmac.h:1-67]()

### AES Driver
**Files:** `sw/device/lib/crypto/drivers/aes.c`, `aes.h`

The AES driver controls the `aes` block cipher hardware engine supporting ECB, CBC, CFB, OFB, and CTR modes.
- `aes_write_key`: Programs 128-, 192-, or 256-bit two-share keys into `KEY_SHARE0` and `KEY_SHARE1` registers after shredding local buffers with `hardened_memshred` [sw/device/lib/crypto/drivers/aes.c:100-133].
- `compute_ctrl_reg`: Constructs shadow-register configuration values for operation (encrypt/decrypt), sideloading, and cipher mode [sw/device/lib/crypto/drivers/aes.c:142-186].

Sources: 
[sw/device/lib/crypto/drivers/aes.c:1-186](), 
[sw/device/lib/crypto/drivers/aes.h:1-82]()

### Key Manager DPE Driver
**Files:** `sw/device/lib/crypto/drivers/keymgr_dpe.c`, `keymgr_dpe.h`

The Key Manager DPE driver interacts with the `keymgr` IP block to derive, manage, and sideload hardware keys into AES, KMAC, and OTBN. It validates diversification inputs, coordinates key generation states, and provides secure slot clearing (`keymgr_dpe_sideload_clear_aes`, `keymgr_dpe_sideload_clear_kmac`, `keymgr_dpe_sideload_clear_otbn`).

Sources: 
[sw/device/lib/crypto/impl/aes.c:55-63](), 
[sw/device/lib/crypto/impl/config.c:121-123]()

### Entropy Complex Driver
**Files:** `sw/device/lib/crypto/drivers/entropy.c`, `entropy.h`

Manages the `entropy_src`, `csrng`, `edn0`, and `edn1` hardware blocks. It configures health test thresholds (adaptive proportion, repetition count, bucket, markov tests), seeding parameters, and FIPS compliance flags required before cryptographic operations [sw/device/lib/crypto/drivers/entropy.c:152-233].

Sources: 
[sw/device/lib/crypto/drivers/entropy.c:1-233]()

### OTBN and RV Core Ibex Drivers
**Files:** `sw/device/lib/crypto/drivers/otbn.c`, `rv_core_ibex.c`

- **OTBN Driver**: Manages the OpenTitan Big Number Accelerator (`otbn`), loading microcode and data into DMEM/IMEM, starting execution, and polling status registers.
- **RV Core Ibex Driver**: Manages CPU-specific security configurations, such as enabling data-independent timing, dummy instructions, and fetching random entropy words (`ibex_rnd32_read`) [sw/device/lib/crypto/impl/config.c:39-65].

Sources: 
[sw/device/lib/crypto/impl/config.c:24-88](), 
[sw/device/lib/crypto/impl/hmac.c:137]()

---

## Composition and Symmetric Primitives

### Hash and MAC Composition (`hash.c`, `mac.c`, `sha2.c`, `sha3.c`)
Higher-level implementation files compose the low-level `hmac` and `kmac` drivers into standardized cryptographic interfaces:
- `sha2.c`: Wraps the HMAC driver's SHA-2 modes (`hmac_hash_sha256/384/512`) into standard streaming and one-shot hashing APIs [sw/device/lib/crypto/impl/hmac.c:33-65].
- `sha3.c`: Wraps KMAC driver functions for SHA-3 and SHAKE/cSHAKE XOF operations.
- `mac.c`: Implements HMAC authentication modes, utilizing redundant execution paths when security level is set to high to thwart fault injection [sw/device/lib/crypto/impl/hmac.c:125-146].

Sources: 
[sw/device/lib/crypto/impl/hmac.c:1-166]()

### AES Modes and AES-GCM / AES-KWP
- **AES Modes (ECB, CBC, CFB, OFB, CTR)**: Implemented in `sw/device/lib/crypto/impl/aes.c`, which constructs keys (`aes_key_construct`), checks integrity, handles sideloading via Key Manager DPE, and executes block cipher updates [sw/device/lib/crypto/impl/aes.c:47-138].
- **AES-GCM**: Implemented in `sw/device/lib/crypto/impl/aes_gcm/` and `aes_gcm.c`, combining CTR encryption with GHASH authentication. It includes fault-injection countermeasures such as double-encryption verification (encrypt, verify control registers, decrypt, and check equality) [sw/device/lib/crypto/impl/aes_gcm/aes_gcm.c:105-146].
- **AES-KWP (Key Wrap with Padding)**: Implemented in `sw/device/lib/crypto/impl/aes_kwp/aes_kwp.c`, providing NIST SP 800-38F key wrapping and unwrapping services using underlying AES block operations.

Sources: 
[sw/device/lib/crypto/impl/aes.c:1-138](), 
[sw/device/lib/crypto/impl/aes_gcm.c:1-175](), 
[sw/device/lib/crypto/impl/aes_gcm/aes_gcm.c:105-146]()

**Diagram: Natural Language to Code Entity Mapping: AES-GCM & Symmetric Composition**

```mermaid
graph TD
    subgraph "Public API Layer"
        P1["otcrypto_aes_gcm_encrypt()\nsw/device/lib/crypto/include/aes_gcm.h"]
        P2["otcrypto_aes_encrypt()\nsw/device/lib/crypto/include/aes.h"]
    end

    subgraph "Symmetric Implementation Layer"
        S1["aes_encrypt_block()\nsw/device/lib/crypto/impl/aes_gcm/aes_gcm.c"]
        S2["gctr_process_block()\nsw/device/lib/crypto/impl/aes_gcm/aes_gcm.c"]
        S3["aes_key_construct()\nsw/device/lib/crypto/impl/aes.c"]
    end

    subgraph "Hardware Driver Layer"
        D1["aes_encrypt_begin()\nsw/device/lib/crypto/drivers/aes.c"]
        D2["aes_update()\nsw/device/lib/crypto/drivers/aes.c"]
        D3["aes_end()\nsw/device/lib/crypto/drivers/aes.c"]
    end

    P1 --> S1
    P1 --> S2
    P2 --> S3
    S1 --> D1
    S1 --> D2
    S1 --> D3
    S2 --> D1
    S3 --> D1
```

Sources: 
[sw/device/lib/crypto/impl/aes.c:47-138](), 
[sw/device/lib/crypto/impl/aes_gcm/aes_gcm.c:105-167]()

---

## Key Management, Transport, and Keyblob Handling

### Keyblob and Key Transport (`key_transport.c`, `keyblob.c`)
Symmetric and asymmetric keys in cryptolib are wrapped inside `otcrypto_blinded_key_t` structures containing encrypted or shared key material (`keyblob`), configuration metadata, and a checksum for integrity verification.
- `otcrypto_symmetric_keygen`: Uses the DRBG subsystem (`otcrypto_drbg_instantiate`, `otcrypto_drbg_generate`) to populate multi-share keyblobs with fresh pseudorandom bits [sw/device/lib/crypto/impl/key_transport.c:25-72].
- `keyblob_to_shares`: Extracts and unmasks key share pointers after validating key integrity [sw/device/lib/crypto/impl/aes.c:69-73].
- `otcrypto_hw_backed_keygen`: Interacts with Key Manager DPE (`keymgr_dpe_generate_key_sw`) to produce software-accessible or sideloaded hardware-backed keys [sw/device/lib/crypto/impl/key_transport.c:143-182].

Sources: 
[sw/device/lib/crypto/impl/key_transport.c:1-182]()

### HKDF and KDF (Key Derivation Functions)
- **HKDF**: Implemented in `sw/device/lib/crypto/impl/hkdf.c`, providing HMAC-based key derivation (Extract and Expand steps).
- **KDF Counter Mode & KMAC KDF**: Implemented in `sw/device/lib/crypto/impl/kdf_ctr.c` and `kmac_kdf.c`, utilizing underlying HMAC and KMAC drivers to expand keys according to NIST SP 800-56C and NIST SP 800-108 standards.

Sources: 
[sw/device/lib/crypto/impl/drbg.c:1-187]()

---

## Build Targets and Testing

All symmetric drivers and composition libraries are compiled via Bazel under `sw/device/lib/crypto/drivers/BUILD`:
- `:aes`: AES driver and test target `:aes_test` [sw/device/lib/crypto/drivers/BUILD:95-135].
- `:kmac`: KMAC driver and test target `:kmac_test` [sw/device/lib/crypto/drivers/BUILD:180-223].
- `:keymgr_dpe`: Key Manager DPE driver and test target `:keymgr_dpe_test` [sw/device/lib/crypto/drivers/BUILD:137-178].
- Test environments include `EARLGREY_TEST_ENVS` and Verilator simulation targets [sw/device/lib/crypto/drivers/BUILD:33-39].

Sources: 
[sw/device/lib/crypto/drivers/BUILD:33-223]()

---

# Page: Asymmetric Cryptography and OTBN Programs

# Asymmetric Cryptography and OTBN Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/lib/crypto/drivers/otbn.c](sw/device/lib/crypto/drivers/otbn.c)
- [sw/device/lib/crypto/drivers/otbn.h](sw/device/lib/crypto/drivers/otbn.h)
- [sw/device/lib/crypto/drivers/otbn_test.c](sw/device/lib/crypto/drivers/otbn_test.c)
- [sw/device/lib/crypto/impl/ecc/BUILD](sw/device/lib/crypto/impl/ecc/BUILD)
- [sw/device/lib/crypto/impl/ecc/curve25519.c](sw/device/lib/crypto/impl/ecc/curve25519.c)
- [sw/device/lib/crypto/impl/ecc/curve25519.h](sw/device/lib/crypto/impl/ecc/curve25519.h)
- [sw/device/lib/crypto/impl/ecc/p256.c](sw/device/lib/crypto/impl/ecc/p256.c)
- [sw/device/lib/crypto/impl/ecc/p256.h](sw/device/lib/crypto/impl/ecc/p256.h)
- [sw/device/lib/crypto/impl/ecc/p384.c](sw/device/lib/crypto/impl/ecc/p384.c)
- [sw/device/lib/crypto/impl/ecc/p384.h](sw/device/lib/crypto/impl/ecc/p384.h)
- [sw/device/lib/crypto/impl/ecc_curve25519.c](sw/device/lib/crypto/impl/ecc_curve25519.c)
- [sw/device/lib/crypto/impl/ecc_p256.c](sw/device/lib/crypto/impl/ecc_p256.c)
- [sw/device/lib/crypto/impl/ecc_p384.c](sw/device/lib/crypto/impl/ecc_p384.c)
- [sw/device/lib/crypto/impl/hash.c](sw/device/lib/crypto/impl/hash.c)
- [sw/device/lib/crypto/impl/rsa.c](sw/device/lib/crypto/impl/rsa.c)
- [sw/device/lib/crypto/impl/rsa/BUILD](sw/device/lib/crypto/impl/rsa/BUILD)
- [sw/device/lib/crypto/impl/rsa/rsa_encryption.c](sw/device/lib/crypto/impl/rsa/rsa_encryption.c)
- [sw/device/lib/crypto/impl/rsa/rsa_encryption.h](sw/device/lib/crypto/impl/rsa/rsa_encryption.h)
- [sw/device/lib/crypto/impl/rsa/rsa_padding.c](sw/device/lib/crypto/impl/rsa/rsa_padding.c)
- [sw/device/lib/crypto/impl/rsa/rsa_padding.h](sw/device/lib/crypto/impl/rsa/rsa_padding.h)
- [sw/device/lib/crypto/impl/rsa/rsa_signature.c](sw/device/lib/crypto/impl/rsa/rsa_signature.c)
- [sw/device/lib/crypto/impl/rsa/rsa_signature.h](sw/device/lib/crypto/impl/rsa/rsa_signature.h)
- [sw/device/lib/crypto/impl/rsa/run_rsa.c](sw/device/lib/crypto/impl/rsa/run_rsa.c)
- [sw/device/lib/crypto/impl/rsa/run_rsa.h](sw/device/lib/crypto/impl/rsa/run_rsa.h)
- [sw/device/lib/crypto/impl/rsa/run_rsa_key_from_cofactor.c](sw/device/lib/crypto/impl/rsa/run_rsa_key_from_cofactor.c)
- [sw/device/lib/crypto/impl/rsa/run_rsa_key_from_cofactor.h](sw/device/lib/crypto/impl/rsa/run_rsa_key_from_cofactor.h)
- [sw/device/lib/crypto/impl/sha2/BUILD](sw/device/lib/crypto/impl/sha2/BUILD)
- [sw/device/lib/crypto/impl/sha2/sha256.c](sw/device/lib/crypto/impl/sha2/sha256.c)
- [sw/device/lib/crypto/impl/sha2/sha512.c](sw/device/lib/crypto/impl/sha2/sha512.c)
- [sw/device/lib/crypto/include/datatypes.h](sw/device/lib/crypto/include/datatypes.h)
- [sw/device/lib/crypto/include/ecc_curve25519.h](sw/device/lib/crypto/include/ecc_curve25519.h)
- [sw/device/lib/crypto/include/ecc_p256.h](sw/device/lib/crypto/include/ecc_p256.h)
- [sw/device/lib/crypto/include/ecc_p384.h](sw/device/lib/crypto/include/ecc_p384.h)
- [sw/device/lib/crypto/include/rsa.h](sw/device/lib/crypto/include/rsa.h)
- [sw/device/tests/crypto/ed25519_functest.c](sw/device/tests/crypto/ed25519_functest.c)
- [sw/device/tests/crypto/rsa_2048_encryption_functest.c](sw/device/tests/crypto/rsa_2048_encryption_functest.c)
- [sw/device/tests/crypto/rsa_2048_key_from_cofactor_functest.c](sw/device/tests/crypto/rsa_2048_key_from_cofactor_functest.c)
- [sw/device/tests/crypto/rsa_2048_keygen_functest.c](sw/device/tests/crypto/rsa_2048_keygen_functest.c)
- [sw/device/tests/crypto/rsa_2048_signature_functest.c](sw/device/tests/crypto/rsa_2048_signature_functest.c)
- [sw/device/tests/crypto/rsa_3072_key_from_cofactor_functest.c](sw/device/tests/crypto/rsa_3072_key_from_cofactor_functest.c)
- [sw/device/tests/crypto/rsa_4096_key_from_cofactor_functest.c](sw/device/tests/crypto/rsa_4096_key_from_cofactor_functest.c)
- [sw/device/tests/crypto/x25519_functest.c](sw/device/tests/crypto/x25519_functest.c)
- [sw/device/tests/crypto/x25519_sideload_functest.c](sw/device/tests/crypto/x25519_sideload_functest.c)
- [sw/device/tests/otbn_ecdsa_op_irq_test.c](sw/device/tests/otbn_ecdsa_op_irq_test.c)
- [sw/otbn/crypto/25519.s](sw/otbn/crypto/25519.s)
- [sw/otbn/crypto/25519_scalar.s](sw/otbn/crypto/25519_scalar.s)
- [sw/otbn/crypto/BUILD](sw/otbn/crypto/BUILD)
- [sw/otbn/crypto/boot.s](sw/otbn/crypto/boot.s)
- [sw/otbn/crypto/mldsa87/BUILD](sw/otbn/crypto/mldsa87/BUILD)
- [sw/otbn/crypto/mldsa87/README.md](sw/otbn/crypto/mldsa87/README.md)
- [sw/otbn/crypto/mldsa87/mldsa87.inc](sw/otbn/crypto/mldsa87/mldsa87.inc)
- [sw/otbn/crypto/mldsa87/mldsa87_arith.s](sw/otbn/crypto/mldsa87/mldsa87_arith.s)
- [sw/otbn/crypto/mldsa87/mldsa87_encoding.s](sw/otbn/crypto/mldsa87/mldsa87_encoding.s)
- [sw/otbn/crypto/mldsa87/mldsa87_expand.s](sw/otbn/crypto/mldsa87/mldsa87_expand.s)
- [sw/otbn/crypto/mldsa87/mldsa87_gadgets.s](sw/otbn/crypto/mldsa87/mldsa87_gadgets.s)
- [sw/otbn/crypto/mldsa87/mldsa87_mem.s](sw/otbn/crypto/mldsa87/mldsa87_mem.s)
- [sw/otbn/crypto/mldsa87/mldsa87_ntt.s](sw/otbn/crypto/mldsa87/mldsa87_ntt.s)
- [sw/otbn/crypto/mldsa87/mldsa87_ops.s](sw/otbn/crypto/mldsa87/mldsa87_ops.s)
- [sw/otbn/crypto/mldsa87/mldsa87_rounding.s](sw/otbn/crypto/mldsa87/mldsa87_rounding.s)
- [sw/otbn/crypto/mldsa87/mldsa87_sample.s](sw/otbn/crypto/mldsa87/mldsa87_sample.s)
- [sw/otbn/crypto/mldsa87/mldsa87_sign.s](sw/otbn/crypto/mldsa87/mldsa87_sign.s)
- [sw/otbn/crypto/mldsa87/mldsa87_utils.s](sw/otbn/crypto/mldsa87/mldsa87_utils.s)
- [sw/otbn/crypto/mldsa87/mldsa87_verify.s](sw/otbn/crypto/mldsa87/mldsa87_verify.s)
- [sw/otbn/crypto/mldsa87/tests/BUILD](sw/otbn/crypto/mldsa87/tests/BUILD)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_challenge_hash_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_challenge_hash_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_challenge_hash_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_challenge_hash_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_encode_w1_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_encode_w1_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_encode_w1_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_encode_w1_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_expand_a_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_expand_a_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_expand_a_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_expand_a_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_intt_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_intt_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_intt_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_intt_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_intt_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_intt_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_intt_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_intt_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_ntt_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_add_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_add_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_add_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_add_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_add_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_add_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_add_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_add_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_mul_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_sub_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_sub_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_poly_sub_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_poly_sub_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sample_in_ball_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_sample_in_ball_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sample_in_ball_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_sample_in_ball_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_bound_check_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_bound_check_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_bound_check_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_bound_check_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_decompose_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_decompose_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_decompose_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_decompose_test.s)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_mod5_test.hjson](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_mod5_test.hjson)
- [sw/otbn/crypto/mldsa87/tests/mldsa87_sec_mod5_test.s](sw/otbn/crypto/mldsa87/tests/mldsa87_sec_mod5_test.s)
- [sw/otbn/crypto/modexp.s](sw/otbn/crypto/modexp.s)
- [sw/otbn/crypto/p256_a2b.s](sw/otbn/crypto/p256_a2b.s)
- [sw/otbn/crypto/p256_base.s](sw/otbn/crypto/p256_base.s)
- [sw/otbn/crypto/p256_sign.s](sw/otbn/crypto/p256_sign.s)
- [sw/otbn/crypto/p256_verify.s](sw/otbn/crypto/p256_verify.s)
- [sw/otbn/crypto/p384_a2b.s](sw/otbn/crypto/p384_a2b.s)
- [sw/otbn/crypto/p384_b2a.s](sw/otbn/crypto/p384_b2a.s)
- [sw/otbn/crypto/p384_base_mult.s](sw/otbn/crypto/p384_base_mult.s)
- [sw/otbn/crypto/p384_curve_point_valid.s](sw/otbn/crypto/p384_curve_point_valid.s)
- [sw/otbn/crypto/p384_ecdsa_sca.s](sw/otbn/crypto/p384_ecdsa_sca.s)
- [sw/otbn/crypto/p384_isoncurve.s](sw/otbn/crypto/p384_isoncurve.s)
- [sw/otbn/crypto/p384_isoncurve_proj.s](sw/otbn/crypto/p384_isoncurve_proj.s)
- [sw/otbn/crypto/p384_keygen.s](sw/otbn/crypto/p384_keygen.s)
- [sw/otbn/crypto/p384_keygen_from_seed.s](sw/otbn/crypto/p384_keygen_from_seed.s)
- [sw/otbn/crypto/p384_scalar_mult.s](sw/otbn/crypto/p384_scalar_mult.s)
- [sw/otbn/crypto/p384_sign.s](sw/otbn/crypto/p384_sign.s)
- [sw/otbn/crypto/p384_verify.s](sw/otbn/crypto/p384_verify.s)
- [sw/otbn/crypto/rsa_key_from_cofactor.s](sw/otbn/crypto/rsa_key_from_cofactor.s)
- [sw/otbn/crypto/rsa_keygen.s](sw/otbn/crypto/rsa_keygen.s)
- [sw/otbn/crypto/rsa_modinv_f4.s](sw/otbn/crypto/rsa_modinv_f4.s)
- [sw/otbn/crypto/rsa_primality.s](sw/otbn/crypto/rsa_primality.s)
- [sw/otbn/crypto/run_curve25519.s](sw/otbn/crypto/run_curve25519.s)
- [sw/otbn/crypto/run_p256.s](sw/otbn/crypto/run_p256.s)
- [sw/otbn/crypto/run_p384.s](sw/otbn/crypto/run_p384.s)
- [sw/otbn/crypto/run_rsa.s](sw/otbn/crypto/run_rsa.s)
- [sw/otbn/crypto/run_rsa_key_from_cofactor.s](sw/otbn/crypto/run_rsa_key_from_cofactor.s)
- [sw/otbn/crypto/run_rsa_key_from_cofactor_mem.s](sw/otbn/crypto/run_rsa_key_from_cofactor_mem.s)
- [sw/otbn/crypto/run_rsa_mem.s](sw/otbn/crypto/run_rsa_mem.s)
- [sw/otbn/crypto/tests/BUILD](sw/otbn/crypto/tests/BUILD)
- [sw/otbn/crypto/tests/p256_proj_double_test.exp](sw/otbn/crypto/tests/p256_proj_double_test.exp)
- [sw/otbn/crypto/tests/p256_proj_double_test.s](sw/otbn/crypto/tests/p256_proj_double_test.s)
- [sw/otbn/crypto/tests/p384_boolean_to_arithmetic_test.hjson](sw/otbn/crypto/tests/p384_boolean_to_arithmetic_test.hjson)
- [sw/otbn/crypto/tests/p384_ecdh_shared_key_test.hjson](sw/otbn/crypto/tests/p384_ecdh_shared_key_test.hjson)
- [sw/otbn/crypto/tests/p384_ecdh_shared_key_test.s](sw/otbn/crypto/tests/p384_ecdh_shared_key_test.s)
- [sw/otbn/crypto/tests/p384_keygen_from_seed_test.hjson](sw/otbn/crypto/tests/p384_keygen_from_seed_test.hjson)
- [sw/otbn/crypto/tests/p384_scalar_mult_test.hjson](sw/otbn/crypto/tests/p384_scalar_mult_test.hjson)
- [sw/otbn/crypto/tests/p384_scalar_mult_test.s](sw/otbn/crypto/tests/p384_scalar_mult_test.s)
- [sw/otbn/crypto/tests/rsa_2048_check_modulus_negative_test.hjson](sw/otbn/crypto/tests/rsa_2048_check_modulus_negative_test.hjson)
- [sw/otbn/crypto/tests/rsa_2048_check_modulus_test.hjson](sw/otbn/crypto/tests/rsa_2048_check_modulus_test.hjson)
- [sw/otbn/crypto/tests/rsa_2048_check_modulus_test.s](sw/otbn/crypto/tests/rsa_2048_check_modulus_test.s)
- [sw/otbn/crypto/tests/x25519_test.s](sw/otbn/crypto/tests/x25519_test.s)
- [util/BUILD](util/BUILD)
- [util/dtgen/BUILD](util/dtgen/BUILD)
- [util/dtgen/__init__.py](util/dtgen/__init__.py)
- [util/dtgen/ipgen_ext.py](util/dtgen/ipgen_ext.py)
- [util/otbn_build.py](util/otbn_build.py)

</details>



This page details the asymmetric cryptography subsystem in OpenTitan, located within `sw/device/lib/crypto/` for host-side C implementations and driver wrappers, and `sw/otbn/crypto/` for OpenTitan Big Number Accelerator (OTBN) assembly programs and standalone applications. It covers RSA (2048/3072/4096), elliptic curve cryptography (ECDSA/ECDH P-256 and P-384, Curve25519/Ed25519), the ML-DSA-87 post-quantum signature scheme, and the associated OTBN build and simulation tooling.

---

## 1. Architecture Split: Ibex Host vs. OTBN Coprocessor

Asymmetric cryptographic operations are divided between the Ibex RIS-V host processor and the OTBN hardware coprocessor. The Ibex processor manages top-level API entry points, key normalization, integrity verification, padding schemes (such as PKCS#1 v1.5, PSS, and OAEP), and host-to-coprocessor data marshalling via Data Memory (DMEM) and Instruction Memory (IMEM). The OTBN coprocessor executes constant-time bignum arithmetic, field operations, scalar multiplications, and curve point validations.

```mermaid
graph TD
    subgraph "Ibex Host CPU"
        A["otcrypto_rsa_* / otcrypto_ecdsa_*"] --> B["rsa.c / ecc_p256.c / ecc_p384.c"]
        B --> C["rsa_padding.c / keyblob.c"]
        B --> D["otbn.c Driver API"]
    end

    subgraph "OTBN Coprocessor"
        D -->|"otbn_load_app()"| E["run_rsa / run_p256 / run_curve25519"]
        E --> F["IMEM / DMEM Buffers"]
        F --> G["Arith / Montmul / Modexp Units"]
    end

    Sources: [sw/device/lib/crypto/impl/rsa.c:1-165](), [sw/device/lib/crypto/impl/ecc_p256.c:1-167](), [sw/device/lib/crypto/impl/ecc/p256.c:1-110]()
```

Sources: [sw/device/lib/crypto/impl/rsa.c:1-165](), [sw/device/lib/crypto/impl/ecc_p256.c:1-167](), [sw/device/lib/crypto/impl/ecc/p256.c:1-110]()

---

## 2. RSA Implementations (2048, 3072, 4096)

RSA encryption, decryption, signature generation, and verification are implemented across `sw/device/lib/crypto/impl/rsa.c`, `sw/device/lib/crypto/impl/rsa/run_rsa.c`, and the OTBN application `run_rsa` (`sw/otbn/crypto/run_rsa.s`). 

### Host-Side Orchestration and Padding
The host driver `sw/device/lib/crypto/impl/rsa.c` maps public API types to internal sizes using `rsa_size_to_params()` and `rsa_size_from_num_words()` [sw/device/lib/crypto/impl/rsa.c:83-144]. Padding verification and encoding (such as PKCS#1 v1.5) are handled by `sw/device/lib/crypto/impl/rsa/rsa_padding.c`, which performs DER encoding lookup via `digest_info_length_get()` and constant-time comparisons using `hardened_memeq()` [sw/device/lib/crypto/impl/rsa/rsa_padding.c:29-145].

### OTBN Modexp Execution
The OTBN application `run_rsa` provides routines for modular exponentiation (`MODE_RSA_2048_MODEXP`, `MODE_RSA_3072_MODEXP`, `MODE_RSA_4096_MODEXP`) and specialized public exponent routines like exponent `F4` (`65537`) [sw/device/lib/crypto/impl/rsa/run_rsa.c:35-88]. The host waits for completion via `rsa_modexp_wait()` and checks execution status flags [sw/device/lib/crypto/impl/rsa/run_rsa.c:92-114].

```mermaid
sequenceDiagram
    participant App as Application Layer
    participant Host as rsa.c / run_rsa.c
    participant OTBN as OTBN run_rsa App

    App->>Host: otcrypto_rsa_sign() / encrypt()
    Host->>Host: rsa_padding_pkcs1v15_encode()
    Host->>OTBN: otbn_load_app(run_rsa)
    Host->>OTBN: otbn_dmem_write(n, d0/d1, inout)
    Host->>OTBN: otbn_execute()
    Note over OTBN: Constant-time Montgomery Modexp
    OTBN-->>Host: otbn_busy_wait_for_done()
    Host->>OTBN: rsa_check_otbn_status()
    OTBN-->>Host: Status OK (dmem: ok)
    Host-->>App: Operation Result
```

Sources: [sw/device/lib/crypto/impl/rsa.c:83-144](), [sw/device/lib/crypto/impl/rsa/run_rsa.c:35-114](), [sw/device/lib/crypto/impl/rsa/rsa_padding.c:29-145]()

---

## 3. Elliptic Curve Implementations

OpenTitan supports NIST curves P-256 and P-384, as well as Curve25519 (for X25519 ECDH and Ed25519 signatures).

### Curve P-256 and P-384
P-256 and P-384 implementations are structured around blinded private scalar management and OTBN app coordination:
* **P-256**: Managed by `sw/device/lib/crypto/impl/ecc_p256.c` and `sw/device/lib/crypto/impl/ecc/p256.c` [sw/device/lib/crypto/impl/ecc_p256.c:1-167], [sw/device/lib/crypto/impl/ecc/p256.c:1-118]. It loads the `run_p256` application [sw/device/lib/crypto/impl/ecc/p256.c:20-98] to perform key generation, ECDSA signing/verification, and ECDH shared secret derivation.
* **P-384**: Managed by `sw/device/lib/crypto/impl/ecc_p384.c` and `sw/device/lib/crypto/impl/ecc/p384.c` [sw/device/lib/crypto/impl/ecc_p384.c:1-89], [sw/device/lib/crypto/impl/ecc/p384.c:1-110]. It utilizes the `run_p384` OTBN application [sw/device/lib/crypto/impl/ecc/p384.c:19-110]. Hardware-backed keys use Key Manager DPE sideloading (`keymgr_dpe_generate_key_otbn`) [sw/device/lib/crypto/impl/ecc_p256.c:62-68].

```mermaid
graph TD
    subgraph "Host Drivers"
        A["ecc_p256.c"] -->|Load Shares| B["p256.c"]
        C["ecc_p384.c"] -->|Load Shares| D["p384.c"]
    end

    subgraph "OTBN Applications"
        B -->|otbn_load_app| E["run_p256 (run_p256.s)"]
        D -->|otbn_load_app| F["run_p384 (run_p384.s)"]
    end

    subgraph "OTBN Subroutines"
        E --> G["p256_base / p256_sign / p256_verify"]
        F --> H["p384_base / p384_sign / p384_verify"]
    end

    Sources: [sw/device/lib/crypto/impl/ecc_p256.c:40-68](), [sw/device/lib/crypto/impl/ecc/p256.c:90-98](), [sw/device/lib/crypto/impl/ecc/p384.c:19-110]()
```

Sources: [sw/device/lib/crypto/impl/ecc_p256.c:40-68](), [sw/device/lib/crypto/impl/ecc/p384.c:39-89](), [sw/device/lib/crypto/impl/ecc/p256.c:90-98](), [sw/device/lib/crypto/impl/ecc/p384.c:19-110]()

### Curve25519 and Ed25519
Curve25519 and Ed25519 routines are implemented in `sw/device/lib/crypto/impl/ecc_curve25519.c` and `sw/device/lib/crypto/impl/ecc/curve25519.c`, interfacing with the `run_curve25519` OTBN binary [sw/device/lib/crypto/impl/ecc/curve25519.c:18-58]. Masked scalar shares ($s_0, s_1$) and point coordinates are written to DMEM, and execution modes include `MODE_KEYGEN`, `MODE_SIGN_STAGE1`, `MODE_SIGN_STAGE2`, `MODE_VERIFY`, and `MODE_X25519` [sw/device/lib/crypto/impl/ecc/curve25519.c:50-58]. Instruction counts are verified against expected constant-time thresholds (e.g., `kModeKeygenInsCnt`) to mitigate timing side-channel attacks [sw/device/lib/crypto/impl/ecc/curve25519.c:60-78].

Sources: [sw/device/lib/crypto/impl/ecc_curve25519.c:40-109](), [sw/device/lib/crypto/impl/ecc/curve25519.c:18-78]()

---

## 4. Post-Quantum Cryptography: ML-DSA-87

OpenTitan includes preliminary post-quantum cryptographic support via an ML-DSA-87 (Module-Lattice-Based Digital Signature Algorithm, security category 5) implementation located in `sw/otbn/crypto/mldsa87/`. 

The ML-DSA-87 architecture includes:
* **Routines and Gadgets**: Polynomial arithmetic, NTT (Number Theoretic Transform), INTT, rejection sampling (`mldsa87_rej_ntt_poly`), challenge hashing, and encoding/decoding routines in `sw/otbn/crypto/mldsa87/` [sw/otbn/crypto/mldsa87/tests/BUILD:14-31].
* **Unit and NIST ACVP Tests**: Comprehensive test targets in `sw/otbn/crypto/mldsa87/tests/BUILD` validating common polynomial operations, key generation NIST ACVP vectors, and randomized NTT tests via `mldsa87_ntt_testgen` [sw/otbn/crypto/mldsa87/tests/BUILD:1-216].

Sources: [sw/otbn/crypto/mldsa87/tests/BUILD:1-216]()

---

## 5. OTBN Build Tooling and Simulation Framework

OTBN programs are built and tested using Bazel rules defined in `rules:otbn.bzl` and supported by Python build and simulation tooling (`util/otbn_build.py`).

### Testing Infrastructure
OTBN programs are validated through two primary mechanisms:
1. **Simulation Tests (`otbn_sim_test`)**: Executes assembly binaries against expected output trace files (`.exp`) or HJSON testcases [sw/otbn/crypto/tests/BUILD:9-41].
2. **Constant-Time Tests (`otbn_consttime_test`)**: Verifies that execution timing and branch paths do not depend on secret data stored in DMEM or register files [sw/otbn/crypto/tests/BUILD:42-51].

```mermaid
graph LR
    A[".s Assembly Files"] --> B["otbn_library / otbn_binary"]
    B --> C["otbn_sim_test"]
    B --> D["otbn_consttime_test"]
    C --> E["otbnsim / Verilator DV"]
    D --> F["Timing / Leakage Analysis"]

    Sources: [sw/otbn/crypto/tests/BUILD:9-51](), [sw/otbn/crypto/BUILD:9-30]()
```

Sources: [sw/otbn/crypto/tests/BUILD:9-51](), [sw/otbn/crypto/BUILD:9-30]()

---

# Page: Cryptotest Framework

# Cryptotest Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/tests/crypto/cryptotest/BUILD](sw/device/tests/crypto/cryptotest/BUILD)
- [sw/device/tests/crypto/cryptotest/cryptotest.bzl](sw/device/tests/crypto/cryptotest/cryptotest.bzl)
- [sw/device/tests/crypto/cryptotest/firmware/BUILD](sw/device/tests/crypto/cryptotest/firmware/BUILD)
- [sw/device/tests/crypto/cryptotest/firmware/ecdh.c](sw/device/tests/crypto/cryptotest/firmware/ecdh.c)
- [sw/device/tests/crypto/cryptotest/firmware/ecdsa.c](sw/device/tests/crypto/cryptotest/firmware/ecdsa.c)
- [sw/device/tests/crypto/cryptotest/firmware/firmware.c](sw/device/tests/crypto/cryptotest/firmware/firmware.c)
- [sw/device/tests/crypto/cryptotest/firmware/hash_otbn.c](sw/device/tests/crypto/cryptotest/firmware/hash_otbn.c)
- [sw/device/tests/crypto/cryptotest/firmware/rsa.c](sw/device/tests/crypto/cryptotest/firmware/rsa.c)
- [sw/device/tests/crypto/cryptotest/firmware/rsa.h](sw/device/tests/crypto/cryptotest/firmware/rsa.h)
- [sw/device/tests/crypto/cryptotest/json/BUILD](sw/device/tests/crypto/cryptotest/json/BUILD)
- [sw/device/tests/crypto/cryptotest/json/commands.h](sw/device/tests/crypto/cryptotest/json/commands.h)
- [sw/device/tests/crypto/cryptotest/json/ecdsa_commands.h](sw/device/tests/crypto/cryptotest/json/ecdsa_commands.h)
- [sw/device/tests/crypto/cryptotest/json/rsa_commands.c](sw/device/tests/crypto/cryptotest/json/rsa_commands.c)
- [sw/device/tests/crypto/cryptotest/json/rsa_commands.h](sw/device/tests/crypto/cryptotest/json/rsa_commands.h)
- [sw/device/tests/crypto/ecdh_p256_functest.c](sw/device/tests/crypto/ecdh_p256_functest.c)
- [sw/device/tests/crypto/ecdh_p256_sideload_functest.c](sw/device/tests/crypto/ecdh_p256_sideload_functest.c)
- [sw/device/tests/crypto/ecdh_p384_functest.c](sw/device/tests/crypto/ecdh_p384_functest.c)
- [sw/device/tests/crypto/ecdh_p384_sideload_functest.c](sw/device/tests/crypto/ecdh_p384_sideload_functest.c)
- [sw/device/tests/crypto/ecdsa_p256_functest.c](sw/device/tests/crypto/ecdsa_p256_functest.c)
- [sw/device/tests/crypto/ecdsa_p256_sideload_functest.c](sw/device/tests/crypto/ecdsa_p256_sideload_functest.c)
- [sw/device/tests/crypto/ecdsa_p384_functest.c](sw/device/tests/crypto/ecdsa_p384_functest.c)
- [sw/device/tests/crypto/ecdsa_p384_sideload_functest.c](sw/device/tests/crypto/ecdsa_p384_sideload_functest.c)
- [sw/device/tests/crypto/rsa_3072_signature_functest.c](sw/device/tests/crypto/rsa_3072_signature_functest.c)
- [sw/device/tests/crypto/rsa_4096_signature_functest.c](sw/device/tests/crypto/rsa_4096_signature_functest.c)
- [sw/device/tests/crypto/testvectors/BUILD](sw/device/tests/crypto/testvectors/BUILD)
- [sw/device/tests/crypto/testvectors/wycheproof/rsa_3072_verify_parse_testvectors.py](sw/device/tests/crypto/testvectors/wycheproof/rsa_3072_verify_parse_testvectors.py)
- [sw/host/cryptotest/testvectors/acvp/BUILD](sw/host/cryptotest/testvectors/acvp/BUILD)
- [sw/host/cryptotest/testvectors/acvp/aes_expected.hjson](sw/host/cryptotest/testvectors/acvp/aes_expected.hjson)
- [sw/host/cryptotest/testvectors/acvp/aes_vectors.hjson](sw/host/cryptotest/testvectors/acvp/aes_vectors.hjson)
- [sw/host/cryptotest/testvectors/acvp/cshake_expected.json](sw/host/cryptotest/testvectors/acvp/cshake_expected.json)
- [sw/host/cryptotest/testvectors/acvp/cshake_vectors.json](sw/host/cryptotest/testvectors/acvp/cshake_vectors.json)
- [sw/host/cryptotest/testvectors/acvp/ecdsa_expected.hjson](sw/host/cryptotest/testvectors/acvp/ecdsa_expected.hjson)
- [sw/host/cryptotest/testvectors/acvp/ecdsa_vectors.hjson](sw/host/cryptotest/testvectors/acvp/ecdsa_vectors.hjson)
- [sw/host/cryptotest/testvectors/acvp/eddsa_expected.hjson](sw/host/cryptotest/testvectors/acvp/eddsa_expected.hjson)
- [sw/host/cryptotest/testvectors/acvp/eddsa_vectors.hjson](sw/host/cryptotest/testvectors/acvp/eddsa_vectors.hjson)
- [sw/host/cryptotest/testvectors/acvp/hmac_sha256_expected.json](sw/host/cryptotest/testvectors/acvp/hmac_sha256_expected.json)
- [sw/host/cryptotest/testvectors/acvp/hmac_sha256_vectors.json](sw/host/cryptotest/testvectors/acvp/hmac_sha256_vectors.json)
- [sw/host/cryptotest/testvectors/acvp/kmac_expected.hjson](sw/host/cryptotest/testvectors/acvp/kmac_expected.hjson)
- [sw/host/cryptotest/testvectors/acvp/kmac_vectors.hjson](sw/host/cryptotest/testvectors/acvp/kmac_vectors.hjson)
- [sw/host/cryptotest/testvectors/acvp/rsa_expected.json](sw/host/cryptotest/testvectors/acvp/rsa_expected.json)
- [sw/host/cryptotest/testvectors/acvp/rsa_keygen_vectors.json](sw/host/cryptotest/testvectors/acvp/rsa_keygen_vectors.json)
- [sw/host/cryptotest/testvectors/acvp/rsa_vectors.json](sw/host/cryptotest/testvectors/acvp/rsa_vectors.json)
- [sw/host/cryptotest/testvectors/acvp/sha_expected.hjson](sw/host/cryptotest/testvectors/acvp/sha_expected.hjson)
- [sw/host/cryptotest/testvectors/acvp/sha_vectors.hjson](sw/host/cryptotest/testvectors/acvp/sha_vectors.hjson)
- [sw/host/cryptotest/testvectors/data/BUILD](sw/host/cryptotest/testvectors/data/BUILD)
- [sw/host/cryptotest/testvectors/data/schemas/BUILD](sw/host/cryptotest/testvectors/data/schemas/BUILD)
- [sw/host/cryptotest/testvectors/data/schemas/ed25519_schema.json](sw/host/cryptotest/testvectors/data/schemas/ed25519_schema.json)
- [sw/host/cryptotest/testvectors/parsers/BUILD](sw/host/cryptotest/testvectors/parsers/BUILD)
- [sw/host/cryptotest/testvectors/parsers/wycheproof_ed25519_parser.py](sw/host/cryptotest/testvectors/parsers/wycheproof_ed25519_parser.py)
- [sw/host/cryptotest/testvectors/parsers/wycheproof_rsa_parser.py](sw/host/cryptotest/testvectors/parsers/wycheproof_rsa_parser.py)
- [sw/host/cryptotest/ujson_lib/BUILD](sw/host/cryptotest/ujson_lib/BUILD)
- [sw/host/cryptotest/ujson_lib/src/lib.rs](sw/host/cryptotest/ujson_lib/src/lib.rs)
- [sw/host/tests/chip/spi_device_ujson_console_test/src/main.rs](sw/host/tests/chip/spi_device_ujson_console_test/src/main.rs)
- [sw/host/tests/crypto/acvp/BUILD](sw/host/tests/crypto/acvp/BUILD)
- [sw/host/tests/crypto/acvp/src/aes.rs](sw/host/tests/crypto/acvp/src/aes.rs)
- [sw/host/tests/crypto/acvp/src/cshake.rs](sw/host/tests/crypto/acvp/src/cshake.rs)
- [sw/host/tests/crypto/acvp/src/ecdsa.rs](sw/host/tests/crypto/acvp/src/ecdsa.rs)
- [sw/host/tests/crypto/acvp/src/eddsa.rs](sw/host/tests/crypto/acvp/src/eddsa.rs)
- [sw/host/tests/crypto/acvp/src/hmac.rs](sw/host/tests/crypto/acvp/src/hmac.rs)
- [sw/host/tests/crypto/acvp/src/kmac.rs](sw/host/tests/crypto/acvp/src/kmac.rs)
- [sw/host/tests/crypto/acvp/src/main.rs](sw/host/tests/crypto/acvp/src/main.rs)
- [sw/host/tests/crypto/acvp/src/rsa.rs](sw/host/tests/crypto/acvp/src/rsa.rs)
- [sw/host/tests/crypto/aes_gcm_nist_kat/src/main.rs](sw/host/tests/crypto/aes_gcm_nist_kat/src/main.rs)
- [sw/host/tests/crypto/aes_nist_kat/src/main.rs](sw/host/tests/crypto/aes_nist_kat/src/main.rs)
- [sw/host/tests/crypto/drbg_kat/src/main.rs](sw/host/tests/crypto/drbg_kat/src/main.rs)
- [sw/host/tests/crypto/ecdh_kat/src/main.rs](sw/host/tests/crypto/ecdh_kat/src/main.rs)
- [sw/host/tests/crypto/ecdsa_kat/src/main.rs](sw/host/tests/crypto/ecdsa_kat/src/main.rs)
- [sw/host/tests/crypto/hash_kat/src/main.rs](sw/host/tests/crypto/hash_kat/src/main.rs)
- [sw/host/tests/crypto/hmac_kat/src/main.rs](sw/host/tests/crypto/hmac_kat/src/main.rs)
- [sw/host/tests/crypto/kmac_kat/src/main.rs](sw/host/tests/crypto/kmac_kat/src/main.rs)
- [sw/host/tests/crypto/rsa_kat/src/main.rs](sw/host/tests/crypto/rsa_kat/src/main.rs)
- [sw/host/tests/crypto/sphincsplus_kat/src/main.rs](sw/host/tests/crypto/sphincsplus_kat/src/main.rs)
- [third_party/wycheproof/extensions.bzl](third_party/wycheproof/extensions.bzl)

</details>



## Purpose and Scope

This page covers the Cryptotest framework: the infrastructure used to validate OpenTitan's cryptographic library implementations against standard Known Answer Test (KAT) vectors. It describes the `cryptotest` Bazel macro defined in `sw/device/tests/crypto/cryptotest/cryptotest.bzl`, the device-side firmware in `sw/device/tests/crypto/cryptotest/firmware/firmware.c` that executes crypto operations, the ujson-based command serialization layer in `sw/device/tests/crypto/cryptotest/json/`, and the host-side Rust harnesses that drive test vectors.

For details on cryptographic drivers and library functions under test, see [Cryptographic Drivers and Symmetric Primitives](#4.2.1). For information on the device testing framework in general, see [Device Libraries and Testing Framework](#4.4).

Sources: [sw/device/tests/crypto/cryptotest/cryptotest.bzl:1-122](), [sw/device/tests/crypto/cryptotest/firmware/firmware.c:1-136]()

---

## Architecture Overview

The Cryptotest framework is a split-execution test system. The host loads JSON test vectors, serializes each test case over a SPI console to the device, and the device executes the cryptographic operation using the production cryptolib (`otcrypto_*`). The device responds with the result via ujson serialization, and the host verifies it against expected values.

```mermaid
flowchart TD
    TV["JsonTestVectors\n(NIST CAVP / Wycheproof)"]
    HR["HostRustHarness\n(sw/host/tests/crypto/rsa_kat/src/main.rs)"]
    CC["CryptotestCommands\n(sw/host/cryptotest/ujson_lib)"]
    SPI["SpiConsoleDevice\n(kOttfConsoleSpiDevice)"]
    FW["DeviceFirmware\n(firmware.c: process_cmd)"]
    DH["AlgorithmHandler\n(rsa.c: handle_rsa)"]
    CL["OpenTitanCryptolib\n(otcrypto_rsa_verify)"]
    RESP["UjsonResponse\n(RESP_OK / ujson_serialize)"]

    TV -->|"deserializes"| HR
    HR -->|"ConsoleSend::send"| CC
    CC -->|"serialized bytes"| SPI
    SPI -->|"ujson_deserialize_cryptotest_cmd_t"| FW
    FW -->|"switch cmd"| DH
    DH -->|"calls"| CL
    CL -->|"returns status"| DH
    DH -->|"ujson_serialize_*"| RESP
    RESP -->|"ConsoleRecv::recv"| HR
```

Sources: [sw/device/tests/crypto/cryptotest/firmware/firmware.c:59-127](), [sw/host/tests/crypto/rsa_kat/src/main.rs:168-237](), [sw/host/cryptotest/ujson_lib/src/lib.rs:1-14]()

---

## The `cryptotest` Bazel Macro

All Cryptotest targets are defined using the `cryptotest()` macro from [sw/device/tests/crypto/cryptotest/cryptotest.bzl:64-122](). It wraps `opentitan_test` and configures the shared firmware binary together with algorithm-specific test vectors and a host-side test harness.

**Macro parameters:**

| Parameter | Type | Description |
|---|---|---|
| `name` | string | Bazel target name |
| `test_vectors` | list | Bazel data targets for JSON vector files |
| `test_args` | string | Command-line flags passed to the harness (`rootpath` references to vector files) |
| `test_harness` | label | Host-side Rust binary target |
| `slow_test` | bool | If `True`, tagged as `slow_test` (runs in nightly CI only) |

The macro uses the single shared firmware binary from `//sw/device/tests/crypto/cryptotest/firmware:firmware.c` and supports execution environments defined in `CRYPTOTEST_EXEC_ENVS`:

| Execution Environment | Target Label |
|---|---|
| FPGA CW340 Test ROM | `//hw/top_earlgrey:fpga_cw340_test_rom` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:23]() |
| FPGA CW340 SiVal ROM_EXT | `//hw/top_earlgrey:fpga_cw340_sival_rom_ext` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:24]() |
| QEMU ROM with Fake Keys | `//hw/top_earlgrey:sim_qemu_rom_with_fake_keys` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:25]() |
| QEMU SiVal ROM_EXT | `//hw/top_earlgrey:sim_qemu_sival_rom_ext` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:26]() |
| Silicon Owner ROM_EXT | `EARLGREY_SILICON_OWNER_ROM_EXT_ENVS` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:27]() |

Sources: [sw/device/tests/crypto/cryptotest/cryptotest.bzl:16-122](), [sw/device/tests/crypto/cryptotest/BUILD:23-198]()

---

## Device-Side Firmware

### Entry Point and Command Dispatch

The firmware image is built from `sw/device/tests/crypto/cryptotest/firmware/firmware.c` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:85](). On startup, `test_main` initializes `otcrypto_init()`, clears CPU control bits for SPI stability, and enters `process_cmd()` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:129-136]().

`process_cmd` runs an infinite loop deserializing `cryptotest_cmd_t` via `ujson_deserialize_cryptotest_cmd_t` and dispatching to algorithm handlers [sw/device/tests/crypto/cryptotest/firmware/firmware.c:59-127]().

Sources: [sw/device/tests/crypto/cryptotest/firmware/firmware.c:59-136]()

### Per-Algorithm Handler Libraries

Each algorithm handler is implemented as a `cc_library` in `sw/device/tests/crypto/cryptotest/firmware/BUILD`. All handlers are aggregated into `FIRMWARE_DEPS` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:29-57]().

| Library Target | Source File | Handler Function | Cryptolib API |
|---|---|---|---|
| `//sw/device/tests/crypto/cryptotest/firmware:aes` [sw/device/tests/crypto/cryptotest/firmware/BUILD:14]() | `aes.c` [sw/device/tests/crypto/cryptotest/firmware/BUILD:16]() | `handle_aes` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:65]() | `otcrypto_aes_*` |
| `//sw/device/tests/crypto/cryptotest/firmware:ecdsa` [sw/device/tests/crypto/cryptotest/firmware/BUILD:47]() | `ecdsa.c` [sw/device/tests/crypto/cryptotest/firmware/BUILD:48]() | `handle_ecdsa` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:73]() | `otcrypto_ecc_p256_*` [sw/device/tests/crypto/cryptotest/firmware/ecdsa.c:90]() |
| `//sw/device/tests/crypto/cryptotest/firmware:ecdh` [sw/device/tests/crypto/cryptotest/firmware/BUILD:79]() | `ecdh.c` [sw/device/tests/crypto/cryptotest/firmware/BUILD:80]() | `handle_ecdh` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:77]() | `otcrypto_ecc_p256_private_key_import` [sw/device/tests/crypto/cryptotest/firmware/ecdh.c:135]() |
| `//sw/device/tests/crypto/cryptotest/firmware:rsa` [sw/device/tests/crypto/cryptotest/firmware/BUILD:190]() | `rsa.c` [sw/device/tests/crypto/cryptotest/firmware/BUILD:192]() | `handle_rsa` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:108]() | `run_rsa.h` [sw/device/tests/crypto/cryptotest/firmware/rsa.c:10]() |
| `//sw/device/tests/crypto/cryptotest/firmware:hash` [sw/device/tests/crypto/cryptotest/firmware/BUILD:140]() | `hash.c` [sw/device/tests/crypto/cryptotest/firmware/BUILD:141]() | `handle_hash` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:82]() | `otcrypto_sha2_*` / `otcrypto_sha3_*` |

Sources: [sw/device/tests/crypto/cryptotest/firmware/BUILD:14-218](), [sw/device/tests/crypto/cryptotest/firmware/firmware.c:59-127]()

---

## ujson Command Serialization Layer

### C Header Definitions

Each algorithm family defines command structs and subcommands using `UJSON_SERDE_STRUCT` and `UJSON_SERDE_ENUM` macros in `sw/device/tests/crypto/cryptotest/json/`. For example, `rsa_commands.h` defines `rsa_subcommand_t` and structs like `cryptotest_rsa_sign_t` and `cryptotest_rsa_verify_t` [sw/device/tests/crypto/cryptotest/json/rsa_commands.h:26-59]().

Sources: [sw/device/tests/crypto/cryptotest/json/rsa_commands.h:1-155]()

### Rust Binding Generation

The `ujson_rust()` macro in `sw/host/cryptotest/ujson_lib/BUILD` parses C headers to generate Rust structs and enums compile-time, packaged into the `cryptotest_commands` Rust crate [sw/host/cryptotest/ujson_lib/src/lib.rs:1-14]().

```mermaid
flowchart LR
    subgraph CHeaderSpace["C Header Files (sw/device/tests/crypto/cryptotest/json/)"]
        CH1["commands.h\nUJSON_SERDE_ENUM(CryptotestCommand)"]
        CH2["rsa_commands.h\nUJSON_SERDE_STRUCT(CryptotestRsaVerify)"]
        CH3["hash_commands.h\nUJSON_SERDE_STRUCT(CryptotestHashMessage)"]
    end

    subgraph BazelMacro["ujson_rust() Bazel Macro"]
        GEN["Generated .rs Bindings"]
    end

    subgraph RustCrate["cryptotest_commands Crate (sw/host/cryptotest/ujson_lib)"]
        LIB["rust_library :cryptotest_commands\nsrc/commands.rs\nsrc/rsa_commands.rs\nsrc/hash_commands.rs"]
    end

    CH1 -->|"ujson_rust"| GEN
    CH2 -->|"ujson_rust"| GEN
    CH3 -->|"ujson_rust"| GEN
    GEN -->|"include! macro"| LIB
```

Sources: [sw/host/cryptotest/ujson_lib/BUILD:1-63](), [sw/host/cryptotest/ujson_lib/src/lib.rs:1-14]()

---

## Host-Side Test Harnesses

Host test runners (such as `sw/host/tests/crypto/rsa_kat/src/main.rs` and `sw/host/tests/crypto/acvp/src/main.rs`) parse JSON test vector sets, send commands via `ConsoleSend::send` over `SpiConsoleDevice`, receive responses via `ConsoleRecv::recv`, and validate outputs against expected values [sw/host/tests/crypto/rsa_kat/src/main.rs:200-237](), [sw/host/tests/crypto/acvp/src/main.rs:1-35]().

Sources: [sw/host/tests/crypto/rsa_kat/src/main.rs:1-237](), [sw/host/tests/crypto/acvp/src/main.rs:1-112]()

---

## Test Vector Sources

Test vectors are integrated under `sw/host/cryptotest/testvectors/data/BUILD` using parser binaries and `run_binary` rules [sw/host/cryptotest/testvectors/data/BUILD:1-173]().

| Test Vector Source | Parser Tool | Target Algorithms |
|---|---|---|
| `@nist_cavp_drbg_sp_800_90a_root//` [sw/host/cryptotest/testvectors/data/BUILD:14]() | `nist_cavp_drbg_parser` [sw/host/cryptotest/testvectors/data/BUILD:42]() | CTR-DRBG [sw/host/cryptotest/testvectors/data/BUILD:28]() |
| `@nist_cavp_ecdsa_fips_186_4//` [sw/host/cryptotest/testvectors/data/BUILD:93]() | `nist_cavp_ecdsa_parser` [sw/host/cryptotest/testvectors/data/BUILD:106]() | ECDSA [sw/host/cryptotest/testvectors/data/BUILD:90]() |
| `@wycheproof//` [sw/host/cryptotest/testvectors/data/BUILD:135]() | `wycheproof_ecdsa_parser` [sw/host/cryptotest/testvectors/data/BUILD:147]() | Wycheproof ECDSA, RSA, Ed25519 [sw/host/cryptotest/testvectors/data/BUILD:149-173]() |

Sources: [sw/host/cryptotest/testvectors/data/BUILD:1-173]()

---

## Running Tests

Cryptotest targets are executed via Bazel test suites or manually via `bazel run`. For example, running ACVP HMAC tests:

```bash
./bazelisk.sh run \
    //sw/device/tests/crypto/cryptotest:hmac_sha256_acvp_fpga_cw340_sival_rom_ext
```

Test definitions and suites are located in `sw/device/tests/crypto/cryptotest/BUILD` [sw/device/tests/crypto/cryptotest/BUILD:30-198]().

Sources: [sw/device/tests/crypto/cryptotest/BUILD:1-198]()

---

# Page: Silicon Creator Libraries and Drivers

# Silicon Creator Libraries and Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/lib/crypto/drivers/keymgr_dpe.c](sw/device/lib/crypto/drivers/keymgr_dpe.c)
- [sw/device/lib/crypto/drivers/keymgr_dpe.h](sw/device/lib/crypto/drivers/keymgr_dpe.h)
- [sw/device/lib/crypto/drivers/keymgr_dpe_test.c](sw/device/lib/crypto/drivers/keymgr_dpe_test.c)
- [sw/device/lib/dif/dif_keymgr_dpe.c](sw/device/lib/dif/dif_keymgr_dpe.c)
- [sw/device/lib/dif/dif_keymgr_dpe.h](sw/device/lib/dif/dif_keymgr_dpe.h)
- [sw/device/lib/dif/dif_keymgr_dpe_unittest.cc](sw/device/lib/dif/dif_keymgr_dpe_unittest.cc)
- [sw/device/silicon_creator/lib/BUILD](sw/device/silicon_creator/lib/BUILD)
- [sw/device/silicon_creator/lib/drivers/BUILD](sw/device/silicon_creator/lib/drivers/BUILD)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe.c](sw/device/silicon_creator/lib/drivers/keymgr_dpe.c)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe.h](sw/device/silicon_creator/lib/drivers/keymgr_dpe.h)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe_functest.c](sw/device/silicon_creator/lib/drivers/keymgr_dpe_functest.c)
- [sw/device/silicon_creator/lib/drivers/keymgr_dpe_unittest.cc](sw/device/silicon_creator/lib/drivers/keymgr_dpe_unittest.cc)
- [sw/device/silicon_creator/lib/drivers/pwrmgr.c](sw/device/silicon_creator/lib/drivers/pwrmgr.c)
- [sw/device/silicon_creator/lib/drivers/pwrmgr.h](sw/device/silicon_creator/lib/drivers/pwrmgr.h)
- [sw/device/silicon_creator/lib/sigverify/BUILD](sw/device/silicon_creator/lib/sigverify/BUILD)
- [sw/device/silicon_creator/rom/BUILD](sw/device/silicon_creator/rom/BUILD)
- [sw/device/silicon_creator/rom/rom.c](sw/device/silicon_creator/rom/rom.c)
- [sw/device/silicon_creator/rom/rom_state.c](sw/device/silicon_creator/rom/rom_state.c)
- [sw/device/silicon_creator/rom/rom_state.h](sw/device/silicon_creator/rom/rom_state.h)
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

</details>



This page provides a high-level overview of the low-level drivers, hardware support libraries, OTBN boot services, and DICE certificate chain management utilities used by the OpenTitan Silicon Creator software stack (including the Mask ROM and ROM_EXT stages). 

**Scope**: This page serves as a parent overview. For detailed technical implementations, see the child pages:
- [Flash Controller Driver and OTBN Boot Services](#4.3.1)
- [DICE Certificate Management](#4.3.2)

Sources: [sw/device/silicon_creator/lib/drivers/BUILD:1-43](), [sw/device/silicon_creator/lib/BUILD:1-71]()

---

## Architecture Overview

The Silicon Creator support libraries bridge raw hardware peripherals with secure boot orchestration logic implemented in `rom.c` and `imm_section.c`.

```mermaid
graph TB
    subgraph "Boot Orchestration"
        ROM["rom_main<br/>(rom.c)"]
        IMM["imm_section_main<br/>(imm_section.c)"]
    end

    subgraph "Boot Services & Drivers Layer"
        FLASH_DRV["flash_ctrl<br/>(flash_ctrl.c)"]
        OTBN_SVC["otbn_boot_services<br/>(otbn_boot_services.c)"]
        KEYMGR_DPE["keymgr_dpe<br/>(keymgr_dpe.c)"]
        DICE_CHAIN["dice_chain<br/>(dice_chain.c)"]
    end

    subgraph "Hardware IP Registers"
        FLASH_HW["flash_ctrl_regs.h"]
        OTBN_HW["otbn_regs.h"]
        KEYMGR_HW["keymgr_dpe_regs.h"]
    end

    ROM -->|"Initializes and boots"| FLASH_DRV
    ROM -->|"Verifies via"| OTBN_SVC
    IMM -->|"Derives keys via"| KEYMGR_DPE
    IMM -->|"Builds certificates via"| DICE_CHAIN
    
    FLASH_DRV -->|"MMIO"| FLASH_HW
    OTBN_SVC -->|"MMIO"| OTBN_HW
    KEYMGR_DPE -->|"MMIO"| KEYMGR_HW
```

Sources: [sw/device/silicon_creator/rom/rom.c:1-62](), [sw/device/silicon_creator/lib/drivers/flash_ctrl.c:1-50](), [sw/device/silicon_creator/lib/drivers/keymgr_dpe.c:1-50]()

---

## Flash Controller Driver and OTBN Boot Services

The `flash_ctrl` driver (`sw/device/silicon_creator/lib/drivers/flash_ctrl.c`) manages access to main data partitions and information partitions, handling scrambling, ECC configuration, region protections, and creator lockdown. Concurrently, `otbn_boot_services` (`sw/device/silicon_creator/lib/otbn_boot_services.c`) utilizes the OpenTitan Big Number accelerator to execute deterministic attestation key generation, signature verification, and private key endorsement flows.

```mermaid
graph LR
    subgraph "Code Entity Space"
        FC["flash_ctrl.c"]
        OBS["otbn_boot_services.c"]
        KMD["keymgr_dpe.c"]
    end

    subgraph "Functionality"
        FC -->|"Manages info pages & ECC"| FP["Info Pages & Partitions"]
        OBS -->|"Executes P-256 / RSA"| SIG["Signature Verification"]
        KMD -->|"Derives DPE contexts"| KEY["Sideloaded Keys"]
    end
```

For complete technical details, code structures, and register-level interactions, see [Flash Controller Driver and OTBN Boot Services](#4.3.1).

Sources: [sw/device/silicon_creator/lib/drivers/flash_ctrl.c:1-40](), [sw/device/silicon_creator/lib/drivers/keymgr_dpe.c:1-60]()

---

## DICE Certificate Management

Device Identity Composition Engine (DICE) certificate generation is handled by libraries in `sw/device/silicon_creator/lib/cert/`, transforming measurements and key material into cryptographically bound X.509 and CBOR Web Token (CWT) structures.

```mermaid
graph TB
    subgraph "DICE Code Entities"
        DC["dice_chain.c"]
        DS["dice.c"]
        CWT["dice_cwt.c"]
    end

    subgraph "Certificate Artifacts"
        UDS["UDS Certificate"]
        CDI0["CDI_0 Certificate"]
        CDI1["CDI_1 Certificate"]
    end

    DC -->|"Initializes chain"| DS
    DS -->|"Builds X.509 TBS"| UDS
    DS -->|"Builds CDI contexts"| CDI0
    CWT -->|"Encodes CWT format"| CDI1
```

For comprehensive details on certificate validity checks, lifecycle progression, TBS creation, and flash info page storage, see [DICE Certificate Management](#4.3.2).

Sources: [sw/device/silicon_creator/rom_ext/imm_section/BUILD:60-70](), [sw/device/silicon_creator/rom/rom.c:110-130]()

---

# Page: Flash Controller Driver and OTBN Boot Services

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

# Page: DICE Certificate Management

# DICE Certificate Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/silicon_creator/lib/base/util.c](sw/device/silicon_creator/lib/base/util.c)
- [sw/device/silicon_creator/lib/base/util.h](sw/device/silicon_creator/lib/base/util.h)
- [sw/device/silicon_creator/lib/cert/BUILD](sw/device/silicon_creator/lib/cert/BUILD)
- [sw/device/silicon_creator/lib/cert/cdi_1.hjson](sw/device/silicon_creator/lib/cert/cdi_1.hjson)
- [sw/device/silicon_creator/lib/cert/cert.c](sw/device/silicon_creator/lib/cert/cert.c)
- [sw/device/silicon_creator/lib/cert/dice.c](sw/device/silicon_creator/lib/cert/dice.c)
- [sw/device/silicon_creator/lib/cert/dice.h](sw/device/silicon_creator/lib/cert/dice.h)
- [sw/device/silicon_creator/lib/cert/dice_chain.c](sw/device/silicon_creator/lib/cert/dice_chain.c)
- [sw/device/silicon_creator/lib/cert/dice_chain.h](sw/device/silicon_creator/lib/cert/dice_chain.h)
- [sw/device/silicon_creator/lib/cert/dice_cwt.c](sw/device/silicon_creator/lib/cert/dice_cwt.c)
- [sw/device/silicon_creator/lib/cert/dice_keys.c](sw/device/silicon_creator/lib/cert/dice_keys.c)
- [sw/device/silicon_creator/lib/cert/dice_keys.h](sw/device/silicon_creator/lib/cert/dice_keys.h)
- [sw/device/silicon_creator/lib/cert/tpm.c](sw/device/silicon_creator/lib/cert/tpm.c)
- [sw/device/silicon_creator/lib/cert/tpm.h](sw/device/silicon_creator/lib/cert/tpm.h)
- [sw/host/tests/attestation/BUILD](sw/host/tests/attestation/BUILD)
- [sw/host/tests/attestation/attestation_test.rs](sw/host/tests/attestation/attestation_test.rs)

</details>



## Purpose and Scope

This page describes the DICE (Device Identifier Composition Engine) certificate chain implementation in OpenTitan's silicon creator library. It covers the three-level certificate hierarchy (UDS, CDI_0, CDI_1), how certificates are generated and validated across boot stages, their storage in flash info pages, and the two supported certificate encodings (X.509 and CWT/CBOR).

For the flash controller driver and OTBN boot services that underpin key generation and signing used by this subsystem, see [Flash Controller Driver and OTBN Boot Services](#4.3.1). For the provisioning flow that initially writes the UDS certificate to flash, see [Manufacturing Library and OTP Configuration](#5.1).

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:1-35](), [sw/device/silicon_creator/lib/cert/dice.h:1-26]()

---

## Certificate Chain Overview

OpenTitan's DICE implementation follows the DICE specification by chaining measurements from the factory root through the ROM_EXT bootloader to the owner firmware. Each level produces an attestation key pair derived from the key manager and a certificate binding the new public key to a measurement of the software at that level.

**DICE Chain Hierarchy**

| Level | Certificate Name | Issuer Key | Subject Key | Measurement |
|-------|-----------------|------------|-------------|-------------|
| UDS   | `"UDS"`          | Factory CA | UDS pubkey  | OTP partition hashes |
| CDI_0 | `"CDI_0"`        | UDS key    | CDI_0 pubkey | ROM_EXT hash + security version |
| CDI_1 | `"CDI_1"`        | CDI_0 key  | CDI_1 pubkey | Owner FW + owner config hashes |

The UDS certificate is written once during factory provisioning and stored in `kFlashCtrlInfoPageFactoryCerts`. CDI_0 and CDI_1 are regenerated whenever the measured software changes and are stored in `kFlashCtrlInfoPageDiceCerts`.

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:98-102](), [sw/device/silicon_creator/lib/cert/dice_chain.h:20-40]()

---

## Certificate Formats

Two certificate encodings are supported, selected at build time via the `kDiceCertFormat` constant declared in `dice.h` and defined in either `dice.c` or `dice_cwt.c`:

| Constant | Format | Source File | `perso_tlv_object_type_t` |
|----------|--------|-------------|--------------------------|
| `kDiceCertFormatX509TcbInfo` | X.509 DER with TCG DICE TcbInfo extension | `dice.c` | `kPersoObjectTypeX509Cert` |
| `kDiceCertFormatCWTAndroid`  | CBOR Web Token (COSE_Sign1 / COSE_Key) | `dice_cwt.c` | `kPersoObjectTypeCwtCert` |

Both files implement the same API declared in `dice.h`: `dice_uds_tbs_cert_build`, `dice_cdi_0_cert_build`, `dice_cdi_1_cert_build`, and `dice_cert_check_valid`. Only one is linked into a given firmware image.

Sources: [sw/device/silicon_creator/lib/cert/dice.h:27-126](), [sw/device/silicon_creator/lib/cert/dice.c:32-33](), [sw/device/silicon_creator/lib/cert/dice_cwt.c:28-30]()

---

## Key Data Structures

**Data structure relationships**

```mermaid
classDiagram
    class dice_chain_t {
        "dice_page_t page"
        "hardened_bool_t data_dirty"
        "size_t tail_offset"
        "nvm_info_page_t info_page"
        "cert_key_id_pair_t key_ids"
        "hmac_digest_t endorsement_pubkey_id"
        "hmac_digest_t subject_pubkey_id"
        "ecdsa_p256_public_key_t subject_pubkey"
        "uint8_t scratch_cert[]"
        "perso_tlv_cert_obj_t cert_obj"
        "perso_blob_version_t blob_version"
        "hardened_bool_t cert_valid"
    }
    class dice_page_t {
        "uint8_t data[kDicePageDataSize]"
        "hmac_digest_t digest"
    }
    class cert_key_id_pair_t {
        "hmac_digest_t *endorsement"
        "hmac_digest_t *cert"
    }
    class static_dice_cdi_0_t {
        "hmac_digest_t uds_pubkey_id"
        "ecdsa_p256_public_key_t uds_pubkey"
        "hmac_digest_t cdi_0_pubkey_id"
        "ecdsa_p256_public_key_t cdi_0_pubkey"
        "uint32_t cert_size"
        "uint8_t cert_data[1024]"
    }
    class perso_tlv_cert_obj_t {
        "char name[]"
        "perso_tlv_object_type_t obj_type"
        "uint8_t *cert_body_p"
        "size_t cert_body_size"
        "size_t obj_size"
    }
    dice_chain_t --> dice_page_t : "contains"
    dice_chain_t --> cert_key_id_pair_t : "key_ids"
    dice_chain_t --> perso_tlv_cert_obj_t : "cert_obj"
```

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:32-96](), [sw/device/silicon_creator/lib/cert/dice_chain.h:33-40]()

- **`dice_chain_t`** (private, defined in `dice_chain.c`) — singleton state managing the in-RAM buffer of the active flash page, the current TLV cursor (`tail_offset`), and the active key IDs.
- **`dice_page_t`** — exactly one flash page in size: TLV-encoded certificate bytes followed by a SHA-256 integrity digest.
- **`cert_key_id_pair_t`** — a pair of pointers to `hmac_digest_t`, one for the endorser key and one for the subject key.

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:32-96](), [sw/device/silicon_creator/lib/cert/dice_chain.h:33-40]()

---

## Flash Storage Layout

Two flash info pages hold DICE certificates.

```mermaid
block-beta
    columns 1
    block:factory["kFlashCtrlInfoPageFactoryCerts"]:1
        columns 1
        tlvUDS["TLV: UDS certificate (name=&quot;UDS&quot;, type=X509/CWT)"]
        padFactory["... padding ..."]
        digestFactory["SHA-256 page digest (hmac_digest_t)"]
    end
    block:device["kFlashCtrlInfoPageDiceCerts"]:1
        columns 1
        tlvCDI0["TLV: CDI_0 certificate (name=&quot;CDI_0&quot;)"]
        tlvCDI1["TLV: CDI_1 certificate (name=&quot;CDI_1&quot;)"]
        padDevice["... padding ..."]
        digestDevice["SHA-256 page digest (hmac_digest_t)"]
    end
```

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.h:20-39]()

Each `dice_page_t` occupies exactly one flash page. The final `sizeof(hmac_digest_t)` bytes of each page store a SHA-256 digest over the preceding bytes.

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.h:20-39]()

---

## `dice_chain` Lifecycle

The `dice_chain` module exposes public functions called at distinct points during the boot sequence.

**Boot stage call sequence**

```mermaid
sequenceDiagram
    participant ROM as "First-stage ROM"
    participant ImmRomExt as "Immutable ROM_EXT"
    participant MutRomExt as "Mutable ROM_EXT"

    ROM->>ImmRomExt: "jump"
    ImmRomExt->>ImmRomExt: "dice_chain_init()"
    ImmRomExt->>ImmRomExt: "dice_chain_attestation_silicon()"
    note over ImmRomExt: "Generates UDS key pair,<br/>advances keymgr to CreatorRootKey"
    ImmRomExt->>ImmRomExt: "dice_chain_attestation_creator()"
    note over ImmRomExt: "Generates CDI_0 key pair,<br/>checks or regenerates CDI_0 cert"
    ImmRomExt->>MutRomExt: "jump (passes static_dice_cdi_0 in RAM)"
    MutRomExt->>MutRomExt: "dice_chain_rom_ext_check()"
    note over MutRomExt: "Verifies page digests,<br/>writes CDI_0 if regenerated"
    MutRomExt->>MutRomExt: "dice_chain_attestation_owner()"
    note over MutRomExt: "Generates CDI_1 key pair,<br/>checks or regenerates CDI_1 cert"
    MutRomExt->>MutRomExt: "dice_chain_flush_nvm()"
    note over MutRomExt: "Seals page and writes to flash<br/>if data_dirty == kHardenedBoolTrue"
```

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.h:59-174]()

### Function Descriptions

| Function | Caller Stage | Action |
|----------|-------------|--------|
| `dice_chain_init()` | Immutable ROM_EXT | Zeros the singleton state; configures info page access permissions. |
| `dice_chain_attestation_silicon()` | Immutable ROM_EXT | Initialises entropy, configures KMAC, advances the key manager to creator state, generates the UDS ECC key pair, and saves the UDS private key. |
| `dice_chain_attestation_creator()` | Immutable ROM_EXT | Generates CDI_0 key pair, checks if the cached CDI_0 cert is valid; if not, builds a new one via `dice_cdi_0_cert_build`. |
| `dice_chain_rom_ext_check()` | Mutable ROM_EXT | Verifies page digests for info pages; handles corruption by clearing the DICE page; writes CDI_0 to flash if needed. |
| `dice_chain_attestation_owner()` | Mutable ROM_EXT | Generates CDI_1 key pair, checks if cached CDI_1 cert is valid; if not, builds a new one via `dice_cdi_1_cert_build`. |
| `dice_chain_flush_nvm()` | Mutable ROM_EXT | If `data_dirty == kHardenedBoolTrue`, seals the page (writes digest) and writes the updated page back to flash. |

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.h:59-174]()

---

## Certificate Generation

### UDS TBS Certificate (`dice_uds_tbs_cert_build`)

The UDS certificate is generated during factory personalisation. The TBS (To-Be-Signed) portion includes OTP measurements, lifecycle debug state, UDS public key coordinates, and subject/authority key IDs. In X.509 mode (`dice.c`), the TBS is assembled using the template engine with `uds_build_tbs`. In CWT mode (`dice_cwt.c`), `dice_uds_tbs_cert_build` emits a COSE_Key structure encoding the UDS public key.

Sources: [sw/device/silicon_creator/lib/cert/dice.c:60-91](), [sw/device/silicon_creator/lib/cert/dice_cwt.c:188-214]()

### CDI_0 Certificate (`dice_cdi_0_cert_build`)

**X.509 path** (`dice.c`):
1. Populate `cdi_0_tbs_values_t` with ROM_EXT measurement, security version, CDI_0 public key coordinates, and key IDs.
2. Call `cdi_0_build_tbs` to render the TBS bytes.
3. SHA-256 hash the TBS buffer and call `otbn_boot_attestation_endorse` (signing with UDS private key).
4. Build final DER-encoded X.509 certificate via `cdi_0_build_cert`.
5. Save CDI_0 private key to OTBN DMEM via `otbn_boot_attestation_key_save`.

**CWT path** (`dice_cwt.c`):
1. Build a COSE_Key for CDI_0 pubkey via `cwt_cose_key_build`.
2. Build configuration descriptor and hash it.
3. Build `DiceChainEntryPayload` and `DiceChainEntryInput`.
4. Hash entry input and sign with `otbn_boot_attestation_endorse`.
5. Build final `DiceChainEntry`.

Sources: [sw/device/silicon_creator/lib/cert/dice.c:93-152](), [sw/device/silicon_creator/lib/cert/dice_cwt.c:216-311]()

### CDI_1 Certificate (`dice_cdi_1_cert_build`)

CDI_1 incorporates owner measurements, owner manifest measurements, owner history hash, security version, and key domain. The signing key is the CDI_0 private key held in OTBN DMEM.

Sources: [sw/device/silicon_creator/lib/cert/dice.c:154-208](), [sw/device/silicon_creator/lib/cert/dice_cwt.c:313-411]()

---

## Certificate Validity Checking

Before regenerating a certificate, `dice_chain` checks whether the cached certificate is still valid for the current key pair using `dice_cert_check_valid` (defined in both `dice.c` and `dice_cwt.c`).

- **X.509 check** (`dice.c`): Calls `cert_x509_asn1_check_serial_number` from `cert.c` to compare serial number bytes against `pubkey_id`.
- **CWT check** (`dice_cwt.c`): Inspects message magic bytes (`0xa5` = COSE_Key, `0x84` = COSE_Sign1) and compares public key coordinates or subject IDs.

Sources: [sw/device/silicon_creator/lib/cert/dice.h:120-125](), [sw/device/silicon_creator/lib/cert/cert.c:22-51]()

---

## In-RAM Buffer and TLV Navigation

The internal `dice_chain_t` singleton acts as a cursor over the TLV-encoded certificate page buffered in RAM.

**TLV page cursor state machine**

```mermaid
stateDiagram-v2
    [*] --> "idle": "dice_chain_init()"
    "idle" --> "page_loaded": "dice_chain_load_flash()"
    "page_loaded" --> "cert_parsed": "dice_chain_load_cert_obj()"
    "cert_parsed" --> "cert_valid_checked": "dice_cert_check_valid()"
    "cert_valid_checked" --> "cert_advanced": "dice_chain_next_cert_obj() [cert valid]"
    "cert_valid_checked" --> "cert_pushed": "dice_chain_push_cert() [cert invalid]"
    "cert_advanced" --> "page_loaded": "next cert"
    "cert_pushed" --> "page_loaded": "data_dirty=true"
    "cert_pushed" --> "flash_written": "dice_chain_flush_nvm()"
    "cert_advanced" --> "flash_written": "dice_chain_flush_nvm()"
    "flash_written" --> "idle"
```

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:32-195]()

---

## Static DICE RAM Section

The immutable and mutable ROM_EXT halves communicate DICE state through a dedicated RAM region (`.static_dice`).

- `static_dice_cdi_0` stores UDS and CDI_0 public keys, key IDs, and certificate buffers passed between ROM_EXT stages.

Sources: [sw/device/silicon_creator/lib/cert/dice_chain.c:13-13]()

---

## TPM Endorsement Key Certificate

`tpm.c` provides `tpm_ek_tbs_cert_build` for generating a TPM Endorsement Key X.509 TBS certificate using an owner-stage key derived from the key manager.

Sources: [sw/device/silicon_creator/lib/cert/tpm.c:56-85]()

---

## Certificate Template Engine

All certificate formats use a compile-time template system to separate static ASN.1/CBOR structures from variable fields filled at runtime.

**Template pipeline**

```mermaid
flowchart LR
    hjson["*.hjson template\n(e.g. cdi_0.hjson)"] --> |"certificate_template() Bazel rule"| genH["Generated header\n(e.g. cdi_0.h)"]
    genH --> |"Cdi0ConstBytes[], cdi_0_build_tbs()"| runtime["Runtime: template.c"]
    runtime --> |"template_init / template_push_const / template_push_bytes / template_finalize"| output["Encoded certificate bytes"]
```

Sources: [sw/device/silicon_creator/lib/cert/BUILD:16-40](), [sw/device/silicon_creator/lib/cert/template.h:1-99]()

---

## Build Targets

All sources reside under `sw/device/silicon_creator/lib/cert/`. Key Bazel targets include `:cert`, `:asn1`, `:template`, `:dice_api`, `:dice`, `:dice_cwt`, `:dice_chain`, `:tpm`, `:cbor`, and `:dice_keys`.

Sources: [sw/device/silicon_creator/lib/cert/BUILD:70-240]()

---

# Page: Device Libraries and Testing Framework

# Device Libraries and Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv](hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv)
- [sw/device/lib/dif/BUILD](sw/device/lib/dif/BUILD)
- [sw/device/lib/dif/dif_alert_handler.c](sw/device/lib/dif/dif_alert_handler.c)
- [sw/device/lib/dif/dif_alert_handler.h](sw/device/lib/dif/dif_alert_handler.h)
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
- [sw/device/lib/runtime/ibex.h](sw/device/lib/runtime/ibex.h)
- [sw/device/lib/testing/BUILD](sw/device/lib/testing/BUILD)
- [sw/device/lib/testing/aes_testutils.c](sw/device/lib/testing/aes_testutils.c)
- [sw/device/lib/testing/aes_testutils.h](sw/device/lib/testing/aes_testutils.h)
- [sw/device/lib/testing/alert_handler_testutils.c](sw/device/lib/testing/alert_handler_testutils.c)
- [sw/device/lib/testing/alert_handler_testutils.h](sw/device/lib/testing/alert_handler_testutils.h)
- [sw/device/lib/testing/aon_timer_testutils.c](sw/device/lib/testing/aon_timer_testutils.c)
- [sw/device/lib/testing/nv_counter_testutils.c](sw/device/lib/testing/nv_counter_testutils.c)
- [sw/device/lib/testing/nv_counter_testutils.h](sw/device/lib/testing/nv_counter_testutils.h)
- [sw/device/sca/aes_serial.c](sw/device/sca/aes_serial.c)
- [sw/device/sca/ecc256_sign_serial.c](sw/device/sca/ecc256_sign_serial.c)
- [sw/device/sca/ecc384_serial.c](sw/device/sca/ecc384_serial.c)
- [sw/device/sca/kmac_serial.c](sw/device/sca/kmac_serial.c)
- [sw/device/sca/otbn_vertical/otbn_vertical_serial.c](sw/device/sca/otbn_vertical/otbn_vertical_serial.c)
- [sw/device/sca/sha3_serial.c](sw/device/sca/sha3_serial.c)
- [sw/device/silicon_creator/lib/drivers/rnd_functest.c](sw/device/silicon_creator/lib/drivers/rnd_functest.c)
- [sw/device/tests/aes_masking_off_test.c](sw/device/tests/aes_masking_off_test.c)
- [sw/device/tests/aes_smoketest.c](sw/device/tests/aes_smoketest.c)
- [sw/device/tests/aon_timer_irq_test.c](sw/device/tests/aon_timer_irq_test.c)
- [sw/device/tests/edn_auto_mode.c](sw/device/tests/edn_auto_mode.c)
- [sw/device/tests/edn_kat.c](sw/device/tests/edn_kat.c)
- [sw/device/tests/edn_sw_mode.c](sw/device/tests/edn_sw_mode.c)
- [sw/device/tests/rstmgr_alert_info_test.c](sw/device/tests/rstmgr_alert_info_test.c)
- [sw/device/tests/rv_core_ibex_mem_test.c](sw/device/tests/rv_core_ibex_mem_test.c)
- [sw/device/tests/sim_dv/pwrmgr_b2b_sleep_reset_test.c](sw/device/tests/sim_dv/pwrmgr_b2b_sleep_reset_test.c)
- [sw/device/tests/sim_dv/pwrmgr_random_sleep_power_glitch_reset_test.c](sw/device/tests/sim_dv/pwrmgr_random_sleep_power_glitch_reset_test.c)
- [sw/device/tests/sim_dv/pwrmgr_sysrst_ctrl_test.c](sw/device/tests/sim_dv/pwrmgr_sysrst_ctrl_test.c)
- [sw/device/tests/sram_ctrl_subword_access_test.c](sw/device/tests/sram_ctrl_subword_access_test.c)

</details>



## Purpose and Scope

This document provides a high-level overview of the device software libraries and testing framework located under `sw/device/lib` and `sw/device/lib/testing`. The device library ecosystem encompasses foundational runtimes, memory-mapped I/O abstractions, Device Interface Functions (DIFs), and reusable test utilities. These libraries support application software, secure boot stages, and comprehensive on-device testing via the OpenTitan Test Framework (OTTF).

For detailed information on specific subsystems, refer to the child pages:
- [Device Interface Functions (DIFs)](#4.4.1) — Hand-written and autogenerated DIFs, naming/API conventions, mock MMIO unit tests, and generation templates.
- [OTTF and On-Device Test Harness](#4.4.2) — Test framework initialization, console I/O, exception/interrupt handling, linker scripts, test utilities, and Bazel integration.

Sources:
- `sw/device/lib/dif/BUILD:1-194()`
- `sw/device/lib/testing/BUILD:1-225()`

---

## Device Software Library Ecosystem (`sw/device/lib`)

The OpenTitan device library stack is layered to decouple high-level application and test code from hardware register layouts and memory maps.

```mermaid
graph TD
    subgraph "Application & Test Layer"
        TEST["DeviceTestCode (aes_smoketest.c)"]
        OTTF["OTTFTestFramework (ottf_main)"]
        TESTUTILS["TestUtilities (aes_testutils.c)"]
    end

    subgraph "Device Interface Functions"
        DIF_AES["dif_aes (dif_aes.c)"]
        DIF_PWRMGR["dif_pwrmgr (dif_pwrmgr.c)"]
        DIF_MBX["dif_mbx (dif_mbx.c)"]
    end

    subgraph "Base & Runtime Libraries"
        MMIO["MMIOUtilities (mmio.h)"]
        RT["RuntimeSupport (irq.h)"]
    end

    TEST --> OTTF
    OTTF --> TESTUTILS
    TESTUTILS --> DIF_AES
    TESTUTILS --> DIF_PWRMGR
    TEST --> DIF_MBX
    DIF_AES --> MMIO
    DIF_PWRMGR --> MMIO
    DIF_MBX --> MMIO
    MMIO --> RT
```

### Base and Runtime Libraries (`sw/device/lib/base`, `sw/device/lib/runtime`)
The base libraries provide primitive types, bitfield manipulation macros, multi-bit boolean types (`multibits.h`), and robust memory-mapped I/O (`mmio.h`, `abs_mmio.h`) operations. The runtime libraries handle core-specific tasks for the Ibex RISC-V core, including interrupt enabling/disabling (`irq.h`), physical memory protection (`pmp.h`), and logging (`log.h`).

Sources:
- `sw/device/lib/dif/BUILD:18-37()`
- `sw/device/lib/dif/dif_mbx.c:1-142()`

### Device Interface Functions (`sw/device/lib/dif`)
DIFs provide a standard C API for interacting with hardware IP blocks across OpenTitan chip tops (such as Earl Grey and Darjeeling). They translate abstract control requests into register reads and writes over MMIO regions. Both hand-written DIFs and autogenerated wrappers exist under `sw/device/lib/dif`.

For a comprehensive guide on DIF architecture, unit testing with mock MMIO, and generation scripts, see [Device Interface Functions (DIFs)](#4.4.1).

Sources:
- `sw/device/lib/dif/BUILD:39-143()`
- `sw/device/lib/dif/dif_pwrmgr.c:1-111()`

### Test Utilities (`sw/device/lib/testing`)
To facilitate robust on-device testing and verification, `sw/device/lib/testing` provides higher-level helper libraries (such as `aes_testutils`, `alert_handler_testutils`, and `nvm_testutils`). These utilities orchestrate complex initialization sequences, setup test fixtures, and parse crash dumps or status flags.

Sources:
- `sw/device/lib/testing/BUILD:24-225()`
- `sw/device/lib/testing/alert_handler_testutils.c:56-82()`

---

## OpenTitan Test Framework (OTTF)

The OpenTitan Test Framework (OTTF) is the primary execution harness for on-device tests. It standardizes test entry points, console initialization over UART/SPI, assertion checking (`CHECK`, `CHECK_DIF_OK`), and status reporting.

```mermaid
graph LR
    RESET["DeviceReset"] --> START["_ottf_start"]
    START --> MAIN["ottf_main"]
    MAIN --> INIT["InitializeConsoleAndIRQs"]
    INIT --> TEST["test_main"]
    TEST --> REPORT["ReportTestStatus"]
    REPORT --> WFI["WFI_Loop"]
```

For details on test harness execution flows, interrupt service routines, linker scripts, and the `opentitan_test` Bazel integration, see [OTTF and On-Device Test Harness](#4.4.2).

Sources:
- `sw/device/tests/rstmgr_alert_info_test.c:93-140()`
- `sw/device/tests/rv_core_ibex_mem_test.c:151-186()`

---

## Summary

The combination of foundational runtimes, standard DIF APIs, high-level test utilities, and the OTTF test framework enables consistent software development and verification across simulation, FPGA, and silicon targets.

Sources:
- `sw/device/lib/dif/BUILD:1-194()`
- `sw/device/lib/testing/BUILD:1-225()`

---

# Page: Device Interface Functions (DIFs)

# Device Interface Functions (DIFs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip/dma/doc/interfaces.md](hw/ip/dma/doc/interfaces.md)
- [hw/ip/dma/doc/sub_words.svg](hw/ip/dma/doc/sub_words.svg)
- [rules/coverage/BUILD](rules/coverage/BUILD)
- [sw/device/BUILD](sw/device/BUILD)
- [sw/device/info_sections.ld](sw/device/info_sections.ld)
- [sw/device/lib/dif/BUILD](sw/device/lib/dif/BUILD)
- [sw/device/lib/dif/dif_dma.c](sw/device/lib/dif/dif_dma.c)
- [sw/device/lib/dif/dif_dma.h](sw/device/lib/dif/dif_dma.h)
- [sw/device/lib/dif/dif_dma_unittest.cc](sw/device/lib/dif/dif_dma_unittest.cc)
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
- [sw/device/lib/runtime/log.h](sw/device/lib/runtime/log.h)
- [sw/device/lib/testing/nv_counter_testutils.c](sw/device/lib/testing/nv_counter_testutils.c)
- [sw/device/lib/testing/nv_counter_testutils.h](sw/device/lib/testing/nv_counter_testutils.h)
- [sw/device/lib/testing/test_framework/ottf_start.S](sw/device/lib/testing/test_framework/ottf_start.S)
- [sw/device/tests/sim_dv/pwrmgr_b2b_sleep_reset_test.c](sw/device/tests/sim_dv/pwrmgr_b2b_sleep_reset_test.c)
- [sw/device/tests/sim_dv/pwrmgr_random_sleep_power_glitch_reset_test.c](sw/device/tests/sim_dv/pwrmgr_random_sleep_power_glitch_reset_test.c)
- [sw/device/tests/sim_dv/pwrmgr_sysrst_ctrl_test.c](sw/device/tests/sim_dv/pwrmgr_sysrst_ctrl_test.c)
- [util/basegen/BUILD](util/basegen/BUILD)
- [util/basegen/lib.py](util/basegen/lib.py)
- [util/dashboard/gen_dashboard_entry.py](util/dashboard/gen_dashboard_entry.py)
- [util/device_sw_utils/extract_sw_logs.py](util/device_sw_utils/extract_sw_logs.py)
- [util/dtgen/dt_api.c.tpl](util/dtgen/dt_api.c.tpl)
- [util/dtgen/dt_api.h.tpl](util/dtgen/dt_api.h.tpl)
- [util/dtgen/dt_ip.c.tpl](util/dtgen/dt_ip.c.tpl)
- [util/dtgen/dt_ip.h.tpl](util/dtgen/dt_ip.h.tpl)
- [util/dtgen/helper.py](util/dtgen/helper.py)
- [util/dttool.py](util/dttool.py)
- [util/fpvgen.py](util/fpvgen.py)
- [util/fpvgen/README.md](util/fpvgen/README.md)
- [util/i2csvg/convert.py](util/i2csvg/convert.py)
- [util/make_new_dif.py](util/make_new_dif.py)
- [util/make_new_dif/ip.py](util/make_new_dif/ip.py)
- [util/make_new_dif/templates/dif_autogen.c.tpl](util/make_new_dif/templates/dif_autogen.c.tpl)
- [util/make_new_dif/templates/dif_autogen.h.tpl](util/make_new_dif/templates/dif_autogen.h.tpl)
- [util/mdbook/difgen.py](util/mdbook/difgen.py)
- [util/mdbook_code_snippet.py](util/mdbook_code_snippet.py)

</details>



## Purpose and Scope

Device Interface Functions (DIFs) form the low-level C library layer located in `sw/device/lib/dif/` [sw/device/lib/dif/BUILD:1-124](). Their primary purpose is to abstract memory-mapped I/O (MMIO) register accesses for hardware IP blocks across OpenTitan chips (such as Earl Grey, Darjeeling, and English Breakfast). DIFs provide a consistent, robust, and testable API used by the immutable boot ROM, the ROM_EXT bootloader, runtime firmware services, and on-device test frameworks.

---

## 1. Architecture: Hand-Written and Autogenerated DIFs

OpenTitan partitions IP driver logic into two complementary categories to maximize maintainability and reduce boilerplate:

*   **Autogenerated DIFs (`sw/device/lib/dif/autogen/`)**: Generated automatically from IP HJSON register specifications via the build and generation pipeline. They handle standard, repetitive register interfaces such as alert enables, interrupt flags, common configurations, and basic control registers.
*   **Hand-Written DIFs (`sw/device/lib/dif/dif_<ip>.c` and `.h`)**: Built on top of the autogenerated layer, hand-written DIFs implement complex transaction state machines, multi-step configuration protocols, data streaming, and specialized hardware features (e.g., DMA transfers, cryptographic accelerators).

```mermaid
graph TD
    subgraph "Hardware Specification"
        HJSON["IP HJSON Spec"]
    end

    subgraph "Code Autogeneration"
        REGS["reg_block Reg Headers"]
        AUTOGEN["Autogenerated DIFs<br/>sw/device/lib/dif/autogen/"]
    end

    subgraph "DIF Layer"
        HANDWRITTEN["Hand-Written DIFs<br/>sw/device/lib/dif/dif_<ip>.c/.h"]
        BASE["DIF Base & MMIO<br/>sw/device/lib/dif/dif_base.h"]
    end

    subgraph "Consumers"
        FIRMWARE["Runtime Firmware / ROM_EXT"]
    end

    HJSON --> REGS
    HJSON --> AUTOGEN
    REGS --> HANDWRITTEN
    AUTOGEN --> HANDWRITTEN
    BASE --> HANDWRITTEN
    HANDWRITTEN --> FIRMWARE

    style HJSON fill:#none,stroke:#333,stroke-width:2px
    style HANDWRITTEN fill:#none,stroke:#333,stroke-width:2px
    style FIRMWARE fill:#none,stroke:#333,stroke-width:2px
```

Sources: `sw/device/lib/dif/BUILD` [sw/device/lib/dif/BUILD:103-123](), `sw/device/lib/dif/dif_dma.c` [sw/device/lib/dif/dif_dma.c:22-74]()

---

## 2. Naming and API Conventions

To maintain uniformity across all IP drivers, DIFs adhere to strict naming, signature, and error-handling conventions:

*   **Function Naming**: Functions are named `dif_<ip>_<action>`, where `<ip>` matches the lowercase peripheral name (e.g., `dif_dma_configure`, `dif_pwrmgr_low_power_set`) [sw/device/lib/dif/dif_dma.h:101-104](), [sw/device/lib/dif/dif_pwrmgr.h:219-225]().
*   **Handle Parameters**: Every DIF function that operates on an instance accepts a pointer to a device handle structure (e.g., `const dif_dma_t *dma` or `const dif_pwrmgr_t *pwrmgr`) as its first argument [sw/device/lib/dif/dif_dma.h:102-103](), [sw/device/lib/dif/dif_pwrmgr.h:200-203]().
*   **Result Type**: All operations return `dif_result_t` (defined in `sw/device/lib/dif/dif_base.h`), returning values such as `kDifOk`, `kDifBadArg`, `kDifError`, or `kDifLocked`. Functions are annotated with `OT_WARN_UNUSED_RESULT` to ensure callers check return codes [sw/device/lib/dif/dif_dma.h:101-103]().
*   **Out-Parameters**: Values retrieved from hardware are passed back via pointer out-parameters placed at the end of the argument list [sw/device/lib/dif/dif_dma.h:173-174]().

Sources: `sw/device/lib/dif/dif_dma.h` [sw/device/lib/dif/dif_dma.h:92-142](), `sw/device/lib/dif/dif_pwrmgr.h` [sw/device/lib/dif/dif_pwrmgr.h:173-204]()

---

## 3. Unit Testing with Mock MMIO

DIFs are thoroughly unit-tested on host machines without requiring physical hardware by utilizing GoogleTest and the `mock_mmio` framework (`sw/device/lib/base/mock_mmio.h`). 

Unit tests verify that DIF functions perform the exact expected sequence of MMIO reads and writes to correct register offsets (defined in generated headers such as `hw/top/dma_regs.h`).

```mermaid
graph TD
    subgraph "Test Execution Environment"
        GTEST["GoogleTest Suite<br/>dif_dma_unittest.cc"]
        MMIO["Mock MMIO Device<br/>mock_mmio::MmioTest"]
    end

    subgraph "DIF Implementation Under Test"
        CONFIG["dif_dma_configure()"]
    end

    subgraph "Hardware Registers"
        REGS["Generated Offsets<br/>DMA_SRC_ADDR_LO_REG_OFFSET"]
    end

    GTEST -->|Calls| CONFIG
    CONFIG -->|Writes/Reads| MMIO
    MMIO -->|Validates Offsets| REGS

    style GTEST fill:#none,stroke:#333,stroke-width:2px
    style CONFIG fill:#none,stroke:#333,stroke-width:2px
    style MMIO fill:#none,stroke:#333,stroke-width:2px
```

### Example Unit Test Pattern
In `sw/device/lib/dif/dif_dma_unittest.cc`, transaction configurations verify expected register writes via `EXPECT_WRITE32`:

```cpp
TEST_P(ConfigureTest, Success) {
  dif_dma_transaction_t transaction = GetParam();
  EXPECT_WRITE32(
      DMA_SRC_ADDR_LO_REG_OFFSET,
      transaction.source.address & std::numeric_limits<uint32_t>::max());
  EXPECT_WRITE32(DMA_SRC_ADDR_HI_REG_OFFSET, transaction.source.address >> 32);
  EXPECT_DIF_OK(dif_dma_configure(&dma_, transaction));
}
```
*(Reference: [sw/device/lib/dif/dif_dma_unittest.cc:37-74]())*

Sources: `sw/device/lib/dif/dif_dma_unittest.cc` [sw/device/lib/dif/dif_dma_unittest.cc:1-75]()

---

## 4. Generation Tooling: `make_new_dif` and `dtgen`

Two primary tool chains automate the creation and binding of DIFs and Device Tables:

### `make_new_dif`
The utility script `util/make_new_dif.py` (along with its templates in `util/make_new_dif/templates/`) scaffolds new DIF libraries from IP HJSON definitions. It generates standard boilerplate files (`dif_<ip>.c`, `dif_<ip>.h`, and `dif_<ip>_autogen.h`) to speed up driver development.

### `dtgen` and Device Tables (DT)
Device Tables (`dtgen`, invoked via `util/dttool.py`) parse top-level HJSON specifications and IP descriptions to generate lightweight C data structures (`api.h`, `api.c`, and `dt_<ip>.h`) [util/dttool.py:84-212](). 

```mermaid
graph TD
    subgraph "Generation Pipeline"
        DTTOOL["dttool.py / dtgen"]
        TOPHJSON["Top-Level HJSON<br/>top_{name}.gen.hjson"]
        IPHJSON["IP Block HJSON"]
    end

    subgraph "Generated Device Table Artifacts"
        DTAPI["dt_api.h / dt_api.c<br/>hw/top/dt/api.h"]
        DTIP["IP Device Tables<br/>hw/top/dt/{ip}.h"]
    end

    subgraph "Runtime Usage"
        DIFCALL["DIF Queries<br/>dt_dma_from_instance_id()"]
    end

    TOPHJSON --> DTTOOL
        IPHJSON --> DTTOOL
    DTTOOL --> DTAPI
    DTTOOL --> DTIP
    DTAPI --> DIFCALL
    DTIP --> DIFCALL

    style DTTOOL fill:#none,stroke:#333,stroke-width:2px
    style DTAPI fill:#none,stroke:#333,stroke-width:2px
    style DTIP fill:#none,stroke:#333,stroke-width:2px
    style DIFCALL fill:#none,stroke:#333,stroke-width:2px
```

Device Tables replace hardcoded base addresses and instance IDs with dynamic query functions:
*   `dt_<ip>_from_instance_id(dt_instance_id_t inst_id)` [util/dtgen/dt_ip.h.tpl:148-148]()
*   `dt_<ip>_reg_block(dt_<ip>_t dt, dt_<ip>_reg_block_t reg_block)` [util/dtgen/dt_ip.h.tpl:166-168]()
*   `dt_plic_id_to_instance_id(dt_plic_irq_id_t irq)` [util/dtgen/dt_api.h.tpl:92-92]()

Sources: `util/dttool.py` [util/dttool.py:84-212](), `util/dtgen/dt_ip.h.tpl` [util/dtgen/dt_ip.h.tpl:1-182](), `util/dtgen/dt_api.h.tpl` [util/dtgen/dt_api.h.tpl:1-122]()

---

# Page: OTTF and On-Device Test Harness

# OTTF and On-Device Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv](hw/ip_templates/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv)
- [hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_vseq.sv](hw/top_darjeeling/dv/env/seq_lib/chip_sw_gpio_vseq.sv)
- [hw/top_earlgrey/data/chip_testplan.hjson](hw/top_earlgrey/data/chip_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson](hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_gpio_testplan.hjson](hw/top_earlgrey/data/ip/chip_gpio_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson](hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_spi_device_testplan.hjson](hw/top_earlgrey/data/ip/chip_spi_device_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_spi_host_testplan.hjson](hw/top_earlgrey/data/ip/chip_spi_host_testplan.hjson)
- [hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson](hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson)
- [hw/top_earlgrey/dv/chip_sim_cfg.hjson](hw/top_earlgrey/dv/chip_sim_cfg.hjson)
- [hw/top_earlgrey/dv/env/chip_common_pkg.sv](hw/top_earlgrey/dv/env/chip_common_pkg.sv)
- [hw/top_earlgrey/dv/env/chip_env.core](hw/top_earlgrey/dv/env/chip_env.core)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_smoke_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_gpio_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_host_tx_rx_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_host_tx_rx_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_passthrough_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_spi_passthrough_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv](hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv)
- [hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv](hw/top_englishbreakfast/ip_autogen/flash_ctrl/dv/env/seq_lib/flash_ctrl_mp_regions_vseq.sv)
- [sw/device/lib/dif/dif_alert_handler.c](sw/device/lib/dif/dif_alert_handler.c)
- [sw/device/lib/dif/dif_alert_handler.h](sw/device/lib/dif/dif_alert_handler.h)
- [sw/device/lib/dif/dif_pwm.c](sw/device/lib/dif/dif_pwm.c)
- [sw/device/lib/dif/dif_pwm.h](sw/device/lib/dif/dif_pwm.h)
- [sw/device/lib/dif/dif_pwm_unittest.cc](sw/device/lib/dif/dif_pwm_unittest.cc)
- [sw/device/lib/dif/dif_rom_ctrl_unittest.cc](sw/device/lib/dif/dif_rom_ctrl_unittest.cc)
- [sw/device/lib/runtime/BUILD](sw/device/lib/runtime/BUILD)
- [sw/device/lib/runtime/ibex.h](sw/device/lib/runtime/ibex.h)
- [sw/device/lib/runtime/print.c](sw/device/lib/runtime/print.c)
- [sw/device/lib/runtime/print.h](sw/device/lib/runtime/print.h)
- [sw/device/lib/testing/BUILD](sw/device/lib/testing/BUILD)
- [sw/device/lib/testing/aes_testutils.c](sw/device/lib/testing/aes_testutils.c)
- [sw/device/lib/testing/aes_testutils.h](sw/device/lib/testing/aes_testutils.h)
- [sw/device/lib/testing/alert_handler_testutils.c](sw/device/lib/testing/alert_handler_testutils.c)
- [sw/device/lib/testing/alert_handler_testutils.h](sw/device/lib/testing/alert_handler_testutils.h)
- [sw/device/lib/testing/aon_timer_testutils.c](sw/device/lib/testing/aon_timer_testutils.c)
- [sw/device/lib/testing/test_framework/BUILD](sw/device/lib/testing/test_framework/BUILD)
- [sw/device/lib/testing/test_framework/ottf_alerts.c](sw/device/lib/testing/test_framework/ottf_alerts.c)
- [sw/device/lib/testing/test_framework/ottf_alerts.h](sw/device/lib/testing/test_framework/ottf_alerts.h)
- [sw/device/lib/testing/test_framework/ottf_console.c](sw/device/lib/testing/test_framework/ottf_console.c)
- [sw/device/lib/testing/test_framework/ottf_console.h](sw/device/lib/testing/test_framework/ottf_console.h)
- [sw/device/lib/testing/test_framework/ottf_console_spi.c](sw/device/lib/testing/test_framework/ottf_console_spi.c)
- [sw/device/lib/testing/test_framework/ottf_console_spi.h](sw/device/lib/testing/test_framework/ottf_console_spi.h)
- [sw/device/lib/testing/test_framework/ottf_console_types.h](sw/device/lib/testing/test_framework/ottf_console_types.h)
- [sw/device/lib/testing/test_framework/ottf_console_uart.c](sw/device/lib/testing/test_framework/ottf_console_uart.c)
- [sw/device/lib/testing/test_framework/ottf_console_uart.h](sw/device/lib/testing/test_framework/ottf_console_uart.h)
- [sw/device/lib/testing/test_framework/ottf_isrs.c](sw/device/lib/testing/test_framework/ottf_isrs.c)
- [sw/device/lib/testing/test_framework/ottf_isrs.h](sw/device/lib/testing/test_framework/ottf_isrs.h)
- [sw/device/lib/testing/test_framework/ottf_main.c](sw/device/lib/testing/test_framework/ottf_main.c)
- [sw/device/lib/testing/test_framework/ottf_main.h](sw/device/lib/testing/test_framework/ottf_main.h)
- [sw/device/lib/testing/test_framework/ottf_test_config.h](sw/device/lib/testing/test_framework/ottf_test_config.h)
- [sw/device/lib/testing/test_framework/ujson_ottf.c](sw/device/lib/testing/test_framework/ujson_ottf.c)
- [sw/device/lib/ujson/example_roundtrip.c](sw/device/lib/ujson/example_roundtrip.c)
- [sw/device/lib/ujson/test_helpers.h](sw/device/lib/ujson/test_helpers.h)
- [sw/device/sca/aes_serial.c](sw/device/sca/aes_serial.c)
- [sw/device/sca/ecc256_sign_serial.c](sw/device/sca/ecc256_sign_serial.c)
- [sw/device/sca/ecc384_serial.c](sw/device/sca/ecc384_serial.c)
- [sw/device/sca/kmac_serial.c](sw/device/sca/kmac_serial.c)
- [sw/device/sca/otbn_vertical/otbn_vertical_serial.c](sw/device/sca/otbn_vertical/otbn_vertical_serial.c)
- [sw/device/sca/sha3_serial.c](sw/device/sca/sha3_serial.c)
- [sw/device/silicon_creator/lib/drivers/rnd_functest.c](sw/device/silicon_creator/lib/drivers/rnd_functest.c)
- [sw/device/tests/BUILD](sw/device/tests/BUILD)
- [sw/device/tests/aes_masking_off_test.c](sw/device/tests/aes_masking_off_test.c)
- [sw/device/tests/aes_smoketest.c](sw/device/tests/aes_smoketest.c)
- [sw/device/tests/aon_timer_irq_test.c](sw/device/tests/aon_timer_irq_test.c)
- [sw/device/tests/chip_power_idle_load_test.c](sw/device/tests/chip_power_idle_load_test.c)
- [sw/device/tests/chip_power_sleep_load_test.c](sw/device/tests/chip_power_sleep_load_test.c)
- [sw/device/tests/clkmgr_off_peri_test.c](sw/device/tests/clkmgr_off_peri_test.c)
- [sw/device/tests/clkmgr_off_trans_impl.c](sw/device/tests/clkmgr_off_trans_impl.c)
- [sw/device/tests/edn_auto_mode.c](sw/device/tests/edn_auto_mode.c)
- [sw/device/tests/edn_kat.c](sw/device/tests/edn_kat.c)
- [sw/device/tests/edn_sw_mode.c](sw/device/tests/edn_sw_mode.c)
- [sw/device/tests/gpio_smoketest.c](sw/device/tests/gpio_smoketest.c)
- [sw/device/tests/ottf_console_with_gpio_tx_indicator_test.c](sw/device/tests/ottf_console_with_gpio_tx_indicator_test.c)
- [sw/device/tests/power_virus_systemtest.c](sw/device/tests/power_virus_systemtest.c)
- [sw/device/tests/rstmgr_alert_info_test.c](sw/device/tests/rstmgr_alert_info_test.c)
- [sw/device/tests/rv_core_ibex_mcounteren_writable_test.c](sw/device/tests/rv_core_ibex_mcounteren_writable_test.c)
- [sw/device/tests/rv_core_ibex_mem_test.c](sw/device/tests/rv_core_ibex_mem_test.c)
- [sw/device/tests/sim_dv/BUILD](sw/device/tests/sim_dv/BUILD)
- [sw/device/tests/sim_dv/gpio_test.c](sw/device/tests/sim_dv/gpio_test.c)
- [sw/device/tests/sim_dv/spi_host_tx_rx_test.c](sw/device/tests/sim_dv/spi_host_tx_rx_test.c)
- [sw/device/tests/sim_dv/spi_passthrough_test.c](sw/device/tests/sim_dv/spi_passthrough_test.c)
- [sw/device/tests/sival/BUILD](sw/device/tests/sival/BUILD)
- [sw/device/tests/sram_ctrl_subword_access_test.c](sw/device/tests/sram_ctrl_subword_access_test.c)
- [sw/host/opentitanlib/src/console/spi.rs](sw/host/opentitanlib/src/console/spi.rs)
- [sw/host/tests/chip/ottf_console_with_gpio_tx_indicator/BUILD](sw/host/tests/chip/ottf_console_with_gpio_tx_indicator/BUILD)
- [sw/host/tests/chip/ottf_console_with_gpio_tx_indicator/src/main.rs](sw/host/tests/chip/ottf_console_with_gpio_tx_indicator/src/main.rs)

</details>



## Purpose and Scope

This document details the OpenTitan Test Framework (OTTF) and the on-device test infrastructure (`sw/device/lib/testing/test_framework`), which provides comprehensive runtime support for building and executing on-device tests across simulation (`sim_dv`, `sim_verilator`), FPGA (`fpga_cw310`, `fpga_cw340`), and physical silicon platforms. 

The scope covers:
- The `opentitan_test` Bazel macro and its parameters (`rules/opentitan/defs.bzl`)
- The OTTF entry point, execution flow, and startup libraries (`sw/device/lib/testing/test_framework:ottf_main`, `ottf_start`)
- Console subsystems supporting UART and SPI device interfaces (`ottf_console`, `ottf_console_uart`, `ottf_console_spi`)
- Interrupt service routines (`ottf_isrs`), alert handling (`ottf_alerts`), and test configuration (`ottf_test_config`)
- Test organization across simulation targets (`sim_dv`) and silicon validation suites (`sival`)

Sources:  
- `sw/device/lib/testing/test_framework/BUILD:29-236()`  
- `rules/opentitan/defs.bzl:289-391()`  

---

## Overview of the Device Testing Framework

The device testing framework coordinates test definitions, execution environment routing, artifact transformation, and target execution.

```mermaid
graph TB
    subgraph "Test_Definition"
        TEST_SRC["aes_smoketest.c"]
        OTTF_MAIN["ottf_main.c"]
        TEST_UTILS["aes_testutils.c"]
    end
    
    subgraph "Build_System"
        OPENTITAN_TEST["opentitan_test()"]
        EXEC_ENV["EARLGREY_TEST_ENVS"]
        PARAMS["fpga_params() / verilator_params()"]
    end
    
    subgraph "Execution_Environments"
        SIM_DV["sim_dv"]
        SIM_VERILATOR["sim_verilator"]
        FPGA_CW310["fpga_cw310_test_rom"]
    end
    
    TEST_SRC --> OPENTITAN_TEST
    OTTF_MAIN --> OPENTITAN_TEST
    TEST_UTILS --> OPENTITAN_TEST
    EXEC_ENV --> OPENTITAN_TEST
    PARAMS --> OPENTITAN_TEST
    
    OPENTITAN_TEST --> SIM_DV
    OPENTITAN_TEST --> SIM_VERILATOR
    OPENTITAN_TEST --> FPGA_CW310
```
Sources:  
- `sw/device/tests/BUILD:63-234()`  
- `rules/opentitan/defs.bzl:118-145()`  

---

## The OTTF (OpenTitan Test Framework) Implementation

The OTTF is a lightweight C runtime framework that initializes hardware state, sets up console I/O, configures interrupt handlers, and executes the user-defined `test_main()` function.

### Core Architecture and Execution Flow

```mermaid
graph TD
    RESET["DeviceReset"] --> CRT["ottf_start.S"]
    CRT --> MAIN["ottf_main()"]
    MAIN --> INIT_CONSOLE["ottf_console_init()"]
    INIT_CONSOLE --> INIT_ISRS["ottf_isrs_init()"]
    INIT_ISRS --> USER_TEST["test_main()"]
    USER_TEST --> REPORT_STATUS["ottf_report_test_status()"]
    REPORT_STATUS --> WFI["WFI_Loop"]
```
Sources:  
- `sw/device/lib/testing/test_framework/ottf_console.c:40-84()`  
- `sw/device/lib/testing/test_framework/BUILD:167-236()`  

### Console Subsystem over UART and SPI

The console abstraction (`ottf_console.h`) provides a unified sink interface used by logging and `ujson` command dispatchers. Depending on test configuration (`kOttfTestConfig`), the console initializes either a primary UART or a SPI device interface (`ottf_console_spi.c`).

- **UART Console**: Configured via `ottf_console_configure_uart()` [sw/device/lib/testing/test_framework/ottf_console.c:55()] using primary UART registers (`dt_uart_primary_reg_block`). Optional flow control is managed via `ottf_console_uart_flow_control_enable()` [sw/device/lib/testing/test_framework/ottf_console.c:58()].
- **SPI Device Console**: Configured via `ottf_console_configure_spi_device()` [sw/device/lib/testing/test_framework/ottf_console.c:64()] utilizing the SPI device flash buffer for data transmission. Framing headers include magic numbers (`kSpiDeviceFrameMagicNumber = 0xa5a5beef`) [sw/device/lib/testing/test_framework/ottf_console_spi.c:31()] to synchronize data transfer with host-side tools like `opentitantool`.

Sources:  
- `sw/device/lib/testing/test_framework/ottf_console.c:40-96()`  
- `sw/device/lib/testing/test_framework/ottf_console_spi.c:23-42()`  

### Interrupt Service Routines (ISRs) and Alerts

- **ISRs (`ottf_isrs.c`)**: Defines exception and interrupt vectors, hooking into the RISC-V PLIC (Platform-Level Interrupt Controller) via `dif_rv_plic` [sw/device/lib/testing/test_framework/BUILD:187()].
- **Alerts (`ottf_alerts.c`)**: Integrates with the alert handler IP (`dif_alert_handler`) to capture hardware security alerts, classifying them and routing them to test failure handlers or panic loops.

Sources:  
- `sw/device/lib/testing/test_framework/ottf_isrs.c`  
- `sw/device/lib/testing/test_framework/BUILD:167-198()`  

### Linker Scripts

The OTTF utilizes specialized linker scripts (`ottf_common.ld`, `ottf_silicon_owner_a.ld`, etc.) defined under `sw/device/lib/testing/test_framework/` to segment memory regions into creator slots, owner slots, static critical sections, and coverage zones.

Sources:  
- `sw/device/lib/testing/test_framework/BUILD:62-138()`  

---

## Test Definition Through `opentitan_test` Bazel Macro

The `opentitan_test` macro encapsulates compilation, linking, signing, and execution environment expansion for device tests.

### Key Parameters

| Parameter | Type | Description |
| --- | --- | --- |
| `name` | String | Target name for the test binary and execution wrapper. |
| `srcs` | List | Source files containing `test_main()`. |
| `exec_env` | Dictionary | Mapping of execution environments (e.g., `EARLGREY_TEST_ENVS`) to platform-specific overrides. |
| `deps` | List | Bazel dependencies, including `//sw/device/lib/testing/test_framework:ottf_main`. |
| `kind` | String | Special execution stage kind, such as `"rom"` for tests executing within the ROM boot stage. |
| `linker_script` | Target | Custom linker script target if standard OTTF scripts are not used. |

Sources:  
- `sw/device/tests/BUILD:66-87()`  
- `rules/opentitan/defs.bzl:289-391()`  

---

## Test Organization: Simulation DV (`sim_dv`) and Silicon Validation (`sival`)

Tests are organized into distinct directories based on target execution capabilities:

- **Simulation DV (`sw/device/tests/sim_dv/`)**: Tests that rely on DV-specific backdoors, DPI-C models, or memory initialization hooks (e.g., `i2c_host_tx_rx_test.c`, `flash_init_test.c`) [sw/device/tests/sim_dv/BUILD:9-102()].
- **Silicon Validation (`sw/device/tests/sival/`)**: Tests structured into validation tiers (`sv1`, `sv2`, `sv3`) targeting physical FPGA boards and silicon production environments.

Sources:  
- `sw/device/tests/sim_dv/BUILD:1-187()`  
- `hw/top_earlgrey/data/chip_testplan.hjson:18-22()`  

---

# Code Entity Mapping Diagrams

### OTTF Initialization and Console Routing

```mermaid
graph TD
    ENTRY["ottf_main()"] --> INIT["ottf_console_init()"]
    INIT --> CHECK_TYPE{"kOttfTestConfig.console.type"}
    CHECK_TYPE -->|kOttfConsoleUart| UART["ottf_console_configure_uart()"]
    CHECK_TYPE -->|kOttfConsoleSpiDevice| SPI["ottf_console_configure_spi_device()"]
    CHECK_TYPE -->|default| NULL["ottf_console_configure_null()"]
    UART --> SINK["base_set_stdout()"]
    SPI --> SINK
```
Sources:  
- `sw/device/lib/testing/test_framework/ottf_console.c:40-84()`  

### Bazel Test Macro and Execution Environment Integration

```mermaid
graph LR
    MACRO["opentitan_test()"] --> DICT["EARLGREY_TEST_ENVS"]
    DICT --> SIMDV["//hw/top_earlgrey:sim_dv"]
    DICT --> VERILATOR["//hw/top_earlgrey:sim_verilator"]
    DICT --> CW310["//hw/top_earlgrey:fpga_cw310_test_rom"]
    SIMDV --> RUNNER["dvsim.py"]
    VERILATOR --> VBIN["sim_verilator binary"]
    CW310 --> TOOL["opentitantool"]
```
Sources:  
- `sw/device/tests/BUILD:66-111()`  
- `rules/opentitan/defs.bzl:118-145()`  

---

# References

- `sw/device/tests/BUILD` — Test target definitions and `opentitan_test` instantiations  
- `sw/device/lib/testing/test_framework/BUILD` — OTTF library targets, linker scripts, and ISR modules  
- `sw/device/lib/testing/test_framework/ottf_console.c` — Console initialization and buffer routing  
- `sw/device/lib/testing/test_framework/ottf_console_spi.c` — SPI device console packet framing  
- `rules/opentitan/defs.bzl` — Macro definitions and environment collections (`EARLGREY_TEST_ENVS`)

---

# Page: Penetration Testing Framework

# Penetration Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/tests/penetrationtests/README.md](sw/device/tests/penetrationtests/README.md)
- [sw/device/tests/penetrationtests/firmware/fi/BUILD](sw/device/tests/penetrationtests/firmware/fi/BUILD)
- [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c](sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.h](sw/device/tests/penetrationtests/firmware/fi/crypto_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/lc_ctrl_fi.c](sw/device/tests/penetrationtests/firmware/fi/lc_ctrl_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/BUILD](sw/device/tests/penetrationtests/firmware/fi/otbn/BUILD)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_bne.s](sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_bne.s)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_dmem_write.s](sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_dmem_write.s)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_pc.s](sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_pc.s)
- [sw/device/tests/penetrationtests/firmware/fi/otbn_fi.c](sw/device/tests/penetrationtests/firmware/fi/otbn_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/otbn_fi.h](sw/device/tests/penetrationtests/firmware/fi/otbn_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/otp_fi.c](sw/device/tests/penetrationtests/firmware/fi/otp_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/rng_fi.c](sw/device/tests/penetrationtests/firmware/fi/rng_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/rng_fi.h](sw/device/tests/penetrationtests/firmware/fi/rng_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/rom_fi.c](sw/device/tests/penetrationtests/firmware/fi/rom_fi.c)
- [sw/device/tests/penetrationtests/firmware/lib/BUILD](sw/device/tests/penetrationtests/firmware/lib/BUILD)
- [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c](sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c)
- [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.h](sw/device/tests/penetrationtests/firmware/lib/pentest_lib.h)
- [sw/device/tests/penetrationtests/firmware/sca/edn_sca.c](sw/device/tests/penetrationtests/firmware/sca/edn_sca.c)
- [sw/device/tests/penetrationtests/json/crypto_fi_commands.h](sw/device/tests/penetrationtests/json/crypto_fi_commands.h)
- [sw/device/tests/penetrationtests/json/otbn_fi_commands.h](sw/device/tests/penetrationtests/json/otbn_fi_commands.h)
- [sw/device/tests/penetrationtests/json/rng_fi_commands.c](sw/device/tests/penetrationtests/json/rng_fi_commands.c)
- [sw/device/tests/penetrationtests/json/rng_fi_commands.h](sw/device/tests/penetrationtests/json/rng_fi_commands.h)
- [sw/host/penetrationtests/python/fi/communication/fi_crypto_commands.py](sw/host/penetrationtests/python/fi/communication/fi_crypto_commands.py)
- [sw/host/penetrationtests/python/fi/host_scripts/fi_crypto_functions.py](sw/host/penetrationtests/python/fi/host_scripts/fi_crypto_functions.py)
- [sw/host/penetrationtests/python/fi/test_scripts/fi_crypto_python_test.py](sw/host/penetrationtests/python/fi/test_scripts/fi_crypto_python_test.py)

</details>



This page provides a high-level overview of the fault injection (FI) and side-channel analysis (SCA) penetration testing framework in OpenTitan. The framework spans device-side firmware, shared utilities (`pentest_lib`), a `ujson` command dispatch protocol, and host-side Python automation scripts and gold response files.

For detailed device-side firmware implementations, device modules (`ibex_fi`, `crypto_fi`, `rng_fi`, `otp_fi`, `rom_fi`, `lc_ctrl_fi`, `otbn_fi`, AES/OTBN/KMAC/HMAC SCA, and `cryptolib` implementations), trigger and alert handling, and `ujson` command dispatching, see [Fault Injection and SCA Firmware](#4.5.1).

For host-side Python tooling, target abstractions, hyperdebug control, GDB-based fault testing, test execution scripts, gold response JSON vectors, and Bazel test macros (`pentest.bzl`), see [Host-Side Pentest Tooling](#4.5.2).

Sources: [sw/device/tests/penetrationtests/firmware/lib/BUILD:1-79](), [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c:1-45]()

---

## Overview

OpenTitan's penetration testing framework is designed to evaluate the hardware and firmware resistance against physical attacks:

- **Fault Injection (FI):** Deliberately exposing security-sensitive operations—such as conditional branches, register file operations, cryptographic transforms, and OTP/ROM accesses—to precise environmental disturbances (e.g., voltage or laser glitches) during a tightly bounded trigger window.
- **Side-Channel Analysis (SCA):** Capturing power or electromagnetic emissions during cryptographic and sensitive operations using synchronized triggers to perform differential power analysis (DPA) or electromagnetic analysis (EMA).

Communication between the host testing environment and the target device takes place over UART using the `ujson` serialization protocol, coordinating test vectors, trigger modes, and diagnostic output verification.

Sources: [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.h:100-143](), [sw/host/penetrationtests/python/fi/test_scripts/fi_crypto_python_test.py:1-20]()

---

## Directory Structure

The penetration testing source tree is partitioned into device firmware components and host-side orchestration tools:

```
sw/device/tests/penetrationtests/
  firmware/
    fi/                    # FI target modules (ibex_fi, crypto_fi, rng_fi, etc.)
    sca/                   # SCA target modules (aes_sca, hmac_sca, otbn_sca, etc.)
    lib/                   # Shared device utilities (pentest_lib.c / .h)
  json/                    # ujson command and response struct definitions
sw/host/penetrationtests/
  python/
    fi/                    # Host Python FI framework (communication, host_scripts, test_scripts)
    sca/                   # Host Python SCA framework
  testvectors/data/        # Gold response JSON files (fi_ibex.json, sca_aes.json, etc.)
```

Sources: [sw/device/tests/penetrationtests/firmware/lib/BUILD:1-79](), [sw/device/tests/penetrationtests/json/crypto_fi_commands.h:1-38]()

---

## System Architecture

The end-to-end architecture bridges host-side Python test scripts with device-side C firmware routines via serialized `ujson` commands over UART.

**Pentest Framework — End-to-End Architecture**

```mermaid
flowchart TD
    subgraph "Host (Python Space)"
        TS["fi_crypto_python_test.py\n(bazel test entry)"]
        HS["fi_crypto_functions.py\n(host_scripts)"]
        CC["fi_crypto_commands.py\n(communication)"]
        GR["fi_crypto.json\n(gold responses)"]
        TS --> HS
        HS --> CC
        HS --> GR
    end

    subgraph "Transport Layer"
        UART["UART (ujson protocol)"]
    end

    subgraph "Device Firmware (C Space)"
        DISP["ujson Command Dispatcher\n(ujson_ottf)"]
        LIB["pentest_lib\n(pentest_lib.c / pentest_lib.h)"]
        subgraph "Target Modules"
            CRYPTO_FI["crypto_fi.c\n(handle_crypto_fi_aes)"]
            IBEX_FI["ibex_fi.c\n(handle_ibex_fi_char_register_file)"]
            AES_SCA["aes_sca.c\n(handle_aes_sca_aes_cipher)"]
        end
    end

    CC -- "JSON commands" --> UART
    UART --> DISP
    DISP --> CRYPTO_FI
    DISP --> IBEX_FI
    DISP --> AES_SCA
    CRYPTO_FI --> LIB
    IBEX_FI --> LIB
    AES_SCA --> LIB
    DISP -- "JSON responses" --> UART
    UART --> CC
```

Sources: [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c:1-40](), [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c:105-115](), [sw/host/penetrationtests/python/fi/test_scripts/fi_crypto_python_test.py:1-15]()

---

## Framework Sub-Topics

The penetration testing framework is divided into two primary sub-topics covered in depth by the child pages:

1. **[Fault Injection and SCA Firmware](#4.5.1):** Device-side C modules (`ibex_fi`, `crypto_fi`, `rng_fi`, `otp_fi`, `rom_fi`, `lc_ctrl_fi`, `otbn_fi`, and cryptographic SCA/FI implementations), shared utilities in `pentest_lib`, trigger configuration, alert monitoring, and `ujson` command handlers.
2. **[Host-Side Pentest Tooling](#4.5.2):** Python automation framework, target abstraction layers, HyperDebug and ChipWhisperer transport integrations, GDB-based fault testing scripts, test execution runners, and gold response vector validation.

Sources: [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.h:1-330](), [sw/host/penetrationtests/python/fi/test_scripts/fi_crypto_python_test.py:1-25]()

---

# Page: Fault Injection and SCA Firmware

# Fault Injection and SCA Firmware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/lib/dif/dif_alert_handler_unittest.cc](sw/device/lib/dif/dif_alert_handler_unittest.cc)
- [sw/device/lib/dif/dif_rv_plic_unittest.cc](sw/device/lib/dif/dif_rv_plic_unittest.cc)
- [sw/device/sca/lib/prng.c](sw/device/sca/lib/prng.c)
- [sw/device/sca/lib/prng.h](sw/device/sca/lib/prng.h)
- [sw/device/tests/penetrationtests/README.md](sw/device/tests/penetrationtests/README.md)
- [sw/device/tests/penetrationtests/firmware/fi/BUILD](sw/device/tests/penetrationtests/firmware/fi/BUILD)
- [sw/device/tests/penetrationtests/firmware/fi/alert_fi.c](sw/device/tests/penetrationtests/firmware/fi/alert_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/alert_fi.h](sw/device/tests/penetrationtests/firmware/fi/alert_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c](sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.h](sw/device/tests/penetrationtests/firmware/fi/crypto_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.h](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.h)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.c](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.c)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.h](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.h)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym.c](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym.c)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym.h](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym.h)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.c](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.c)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.h](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.h)
- [sw/device/tests/penetrationtests/firmware/fi/ibex_fi.c](sw/device/tests/penetrationtests/firmware/fi/ibex_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/ibex_fi.h](sw/device/tests/penetrationtests/firmware/fi/ibex_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/lc_ctrl_fi.c](sw/device/tests/penetrationtests/firmware/fi/lc_ctrl_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/BUILD](sw/device/tests/penetrationtests/firmware/fi/otbn/BUILD)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_bne.s](sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_bne.s)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_dmem_write.s](sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_dmem_write.s)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_pc.s](sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_pc.s)
- [sw/device/tests/penetrationtests/firmware/fi/otbn_fi.c](sw/device/tests/penetrationtests/firmware/fi/otbn_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/otbn_fi.h](sw/device/tests/penetrationtests/firmware/fi/otbn_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/otp_fi.c](sw/device/tests/penetrationtests/firmware/fi/otp_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/rng_fi.c](sw/device/tests/penetrationtests/firmware/fi/rng_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/rng_fi.h](sw/device/tests/penetrationtests/firmware/fi/rng_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/rom_fi.c](sw/device/tests/penetrationtests/firmware/fi/rom_fi.c)
- [sw/device/tests/penetrationtests/firmware/lib/BUILD](sw/device/tests/penetrationtests/firmware/lib/BUILD)
- [sw/device/tests/penetrationtests/firmware/lib/cryptolib_asym.h](sw/device/tests/penetrationtests/firmware/lib/cryptolib_asym.h)
- [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c](sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c)
- [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.h](sw/device/tests/penetrationtests/firmware/lib/pentest_lib.h)
- [sw/device/tests/penetrationtests/firmware/sca/BUILD](sw/device/tests/penetrationtests/firmware/sca/BUILD)
- [sw/device/tests/penetrationtests/firmware/sca/aes_sca.c](sw/device/tests/penetrationtests/firmware/sca/aes_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/aes_sca.h](sw/device/tests/penetrationtests/firmware/sca/aes_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym.c](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym.c)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym.h](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym.h)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.c](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.c)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.h](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.h)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym.c](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym.c)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym.h](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym.h)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym_impl.c](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym_impl.c)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym_impl.h](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym_impl.h)
- [sw/device/tests/penetrationtests/firmware/sca/ecc256_keygen_sca.c](sw/device/tests/penetrationtests/firmware/sca/ecc256_keygen_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/ecc256_keygen_sca.h](sw/device/tests/penetrationtests/firmware/sca/ecc256_keygen_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/edn_sca.c](sw/device/tests/penetrationtests/firmware/sca/edn_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/hkdf_otbn_sca.c](sw/device/tests/penetrationtests/firmware/sca/hkdf_otbn_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/hkdf_otbn_sca.h](sw/device/tests/penetrationtests/firmware/sca/hkdf_otbn_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/hmac_sca.c](sw/device/tests/penetrationtests/firmware/sca/hmac_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/ibex_sca.c](sw/device/tests/penetrationtests/firmware/sca/ibex_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/ibex_sca.h](sw/device/tests/penetrationtests/firmware/sca/ibex_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/kmac_sca.c](sw/device/tests/penetrationtests/firmware/sca/kmac_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/otbn/BUILD](sw/device/tests/penetrationtests/firmware/sca/otbn/BUILD)
- [sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_insn_combi_ops.s](sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_insn_combi_ops.s)
- [sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_key_sideload_sca.s](sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_key_sideload_sca.s)
- [sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_mai_sca.s](sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_mai_sca.s)
- [sw/device/tests/penetrationtests/firmware/sca/otbn_sca.c](sw/device/tests/penetrationtests/firmware/sca/otbn_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/otbn_sca.h](sw/device/tests/penetrationtests/firmware/sca/otbn_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/sha2_otbn_sca.c](sw/device/tests/penetrationtests/firmware/sca/sha2_otbn_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/sha2_otbn_sca.h](sw/device/tests/penetrationtests/firmware/sca/sha2_otbn_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/sha3_sca.c](sw/device/tests/penetrationtests/firmware/sca/sha3_sca.c)
- [sw/device/tests/penetrationtests/json/aes_sca_commands.h](sw/device/tests/penetrationtests/json/aes_sca_commands.h)
- [sw/device/tests/penetrationtests/json/alert_fi_commands.c](sw/device/tests/penetrationtests/json/alert_fi_commands.c)
- [sw/device/tests/penetrationtests/json/alert_fi_commands.h](sw/device/tests/penetrationtests/json/alert_fi_commands.h)
- [sw/device/tests/penetrationtests/json/crypto_fi_commands.h](sw/device/tests/penetrationtests/json/crypto_fi_commands.h)
- [sw/device/tests/penetrationtests/json/cryptolib_fi_asym_commands.h](sw/device/tests/penetrationtests/json/cryptolib_fi_asym_commands.h)
- [sw/device/tests/penetrationtests/json/cryptolib_fi_sym_commands.h](sw/device/tests/penetrationtests/json/cryptolib_fi_sym_commands.h)
- [sw/device/tests/penetrationtests/json/cryptolib_sca_asym_commands.h](sw/device/tests/penetrationtests/json/cryptolib_sca_asym_commands.h)
- [sw/device/tests/penetrationtests/json/cryptolib_sca_sym_commands.h](sw/device/tests/penetrationtests/json/cryptolib_sca_sym_commands.h)
- [sw/device/tests/penetrationtests/json/ibex_fi_commands.h](sw/device/tests/penetrationtests/json/ibex_fi_commands.h)
- [sw/device/tests/penetrationtests/json/ibex_sca_commands.h](sw/device/tests/penetrationtests/json/ibex_sca_commands.h)
- [sw/device/tests/penetrationtests/json/otbn_fi_commands.h](sw/device/tests/penetrationtests/json/otbn_fi_commands.h)
- [sw/device/tests/penetrationtests/json/otbn_sca_commands.h](sw/device/tests/penetrationtests/json/otbn_sca_commands.h)
- [sw/device/tests/penetrationtests/json/pentest_lib_commands.h](sw/device/tests/penetrationtests/json/pentest_lib_commands.h)
- [sw/device/tests/penetrationtests/json/rng_fi_commands.c](sw/device/tests/penetrationtests/json/rng_fi_commands.c)
- [sw/device/tests/penetrationtests/json/rng_fi_commands.h](sw/device/tests/penetrationtests/json/rng_fi_commands.h)
- [sw/host/penetrationtests/python/fi/communication/fi_crypto_commands.py](sw/host/penetrationtests/python/fi/communication/fi_crypto_commands.py)
- [sw/host/penetrationtests/python/fi/host_scripts/fi_crypto_functions.py](sw/host/penetrationtests/python/fi/host_scripts/fi_crypto_functions.py)
- [sw/host/penetrationtests/python/fi/test_scripts/fi_crypto_python_test.py](sw/host/penetrationtests/python/fi/test_scripts/fi_crypto_python_test.py)
- [sw/host/penetrationtests/python/sca/communication/sca_otbn_commands.py](sw/host/penetrationtests/python/sca/communication/sca_otbn_commands.py)
- [sw/host/penetrationtests/python/sca/host_scripts/sca_otbn_functions.py](sw/host/penetrationtests/python/sca/host_scripts/sca_otbn_functions.py)
- [sw/host/penetrationtests/python/sca/test_scripts/sca_otbn_python_test.py](sw/host/penetrationtests/python/sca/test_scripts/sca_otbn_python_test.py)
- [sw/host/penetrationtests/python/util/common_library.py](sw/host/penetrationtests/python/util/common_library.py)
- [sw/host/penetrationtests/testvectors/data/fi_asym_cryptolib.json](sw/host/penetrationtests/testvectors/data/fi_asym_cryptolib.json)
- [sw/host/penetrationtests/testvectors/data/fi_crypto.json](sw/host/penetrationtests/testvectors/data/fi_crypto.json)
- [sw/host/penetrationtests/testvectors/data/fi_ibex.json](sw/host/penetrationtests/testvectors/data/fi_ibex.json)
- [sw/host/penetrationtests/testvectors/data/fi_lc_ctrl.json](sw/host/penetrationtests/testvectors/data/fi_lc_ctrl.json)
- [sw/host/penetrationtests/testvectors/data/fi_otbn.json](sw/host/penetrationtests/testvectors/data/fi_otbn.json)
- [sw/host/penetrationtests/testvectors/data/fi_otp.json](sw/host/penetrationtests/testvectors/data/fi_otp.json)
- [sw/host/penetrationtests/testvectors/data/fi_rng.json](sw/host/penetrationtests/testvectors/data/fi_rng.json)
- [sw/host/penetrationtests/testvectors/data/fi_rom.json](sw/host/penetrationtests/testvectors/data/fi_rom.json)
- [sw/host/penetrationtests/testvectors/data/fi_sym_cryptolib.json](sw/host/penetrationtests/testvectors/data/fi_sym_cryptolib.json)
- [sw/host/penetrationtests/testvectors/data/sca_asym_cryptolib.json](sw/host/penetrationtests/testvectors/data/sca_asym_cryptolib.json)
- [sw/host/penetrationtests/testvectors/data/sca_sym_cryptolib.json](sw/host/penetrationtests/testvectors/data/sca_sym_cryptolib.json)
- [sw/host/penetrationtests/ujson_lib/src/sca_ibex_commands.rs](sw/host/penetrationtests/ujson_lib/src/sca_ibex_commands.rs)
- [sw/host/tests/penetrationtests/sca_ibex/BUILD](sw/host/tests/penetrationtests/sca_ibex/BUILD)

</details>



## Purpose and Scope

This page documents the device-side firmware architecture for Fault Injection (FI) and Side-Channel Analysis (SCA) penetration testing within OpenTitan. The penetration testing framework (`sw/device/tests/penetrationtests/`) provides specialized firmware modules running on target devices (such as the ChipWhisperer CW310/CW340 boards or Verilator simulation) to evaluate hardware robustness against active fault injection and passive side-channel leakage. 

The scope covers device-side FI modules (`ibex_fi`, `crypto_fi`, `rng_fi`, `otp_fi`), SCA modules (`aes_sca`, `otbn_sca`, `kmac_sca`, `sha3_sca`, `hmac_sca`), core penetration utility functions (`pentest_lib`), hardware trigger and alert management, and `ujson`-based command dispatch structures.

---

## 1. Penetration Testing Firmware Organization

The penetration testing firmware is structured as a collection of modular C libraries (`cc_library` targets in Bazel) linked into test binaries that communicate with host-side orchestration scripts via UART using the `ujson` serialization library.

The firmware codebase is divided into two primary operational categories:
1. **Fault Injection (`fi/`)**: Exercises processor core hardening, peripheral error detection, memory protection, and cryptographic primitive failure domains under active glitching conditions.
2. **Side-Channel Analysis (`sca/`)**: Measures power or electromagnetic emissions during cryptographic operations (AES, OTBN, KMAC, SHA-3, HMAC) by using precise hardware triggers and noise-reduction routines (such as putting Ibex to sleep).

Sources:
- `sw/device/tests/penetrationtests/firmware/fi/BUILD` [sw/device/tests/penetrationtests/firmware/fi/BUILD:1-181]()
- `sw/device/tests/penetrationtests/firmware/sca/BUILD` [sw/device/tests/penetrationtests/firmware/sca/BUILD:1-35]()

---

## 2. `pentest_lib` Utilities, Trigger, and Alert Handling

The `pentest_lib` library (`sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c`) provides shared utilities for configuring triggers, managing low-noise sleep states, clearing and monitoring alert handlers, and checking sensor controller outputs [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c:1-41]().

### Trigger Management and Noise Reduction
To capture clean side-channel traces or inject faults at precise clock cycles, the firmware controls hardware trigger lines routed through the pinmux and chiplevel interconnect [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c:68-74](). Functions such as `pentest_set_trigger_high()` and `pentest_set_trigger_low()` assert or deassert the trigger GPIO. Furthermore, `pentest_call_and_sleep()` puts the Ibex processor into a low-power wait state (`wfi` or clock gating) during cryptographic accelerator execution to minimize CPU-induced power noise.

### Alert and Sensor Monitoring
Penetration tests frequently trigger hardware countermeasures (e.g., integrity checks, voltage/glitch sensors). `pentest_lib` interfaces with the alert handler (`dif_alert_handler_t`) and sensor controller (`dif_sensor_ctrl_t`) to clear registered alerts, monitor local alerts, and capture recoverable or fatal AST (Analog Sensor Top) alerts before returning test execution summaries to the host [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:36-73]().

```mermaid
graph TD
    subg1 ["Natural Language Space"]
    NL1 ["Set Capture Trigger High"] --> NL2 ["Put Ibex Core to Sleep"] --> NL3 ["Execute Crypto Accelerator"] --> NL4 ["Set Trigger Low & Read Alerts"]

    subg2 ["Code Entity Space"]
    CE1 ["pentest_set_trigger_high()"] --> CE2 ["pentest_call_and_sleep()"] --> CE3 ["dif_aes_trigger() / otcrypto_aes()"] --> CE4 ["pentest_get_triggered_alerts()"]

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    NL4 -.-> CE4

    style subg1 fill:none,stroke:none
    style subg2 fill:none,stroke:none
```
*Figure 1: Bridging Natural Language test steps to `pentest_lib` and DIF code entities [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c:1-100]().*

Sources:
- `sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c` [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c:1-197]()

---

## 3. Device-Side Fault Injection Modules

Device-side FI firmware modules test specific hardware boundaries against voltage glitches, laser stimulation, or clock manipulation:

* **`ibex_fi`**: Tests Ibex CPU hardening features, register file integrity, branch prediction safety checks (`beq`, `bne`, `bge`), CSR read/write access controls, address translation, and memory load/store loops [sw/device/tests/penetrationtests/firmware/fi/ibex_fi.c:113-142](). It uses inline assembly blocks and specialized loop structures to expose single-cycle instruction skip vulnerabilities or register corruption.
* **`crypto_fi`**: Targets hardware cryptographic accelerators (`aes`, `hmac`, `kmac`) by injecting faults during data loading, processing, or status polling phases [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c:1-31]().
* **`otp_fi` and `rng_fi`**: Target the One-Time Programmable (OTP) memory controller access privileges and the entropy distribution network (EDN/CSRNG) pipeline stability.
* **`otbn_fi`**: Exercises the OpenTitan Big Number Accelerator under fault conditions, verifying secure wiping and status register locks.

Sources:
- `sw/device/tests/penetrationtests/firmware/fi/ibex_fi.c` [sw/device/tests/penetrationtests/firmware/fi/ibex_fi.c:1-174]()
- `sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c` [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c:1-31]()
- `sw/device/tests/penetrationtests/json/ibex_fi_commands.h` [sw/device/tests/penetrationtests/json/ibex_fi_commands.h:20-72]()

---

## 4. Device-Side Side-Channel Analysis (SCA) Modules

SCA firmware modules perform repetitive cryptographic operations while synchronizing power or EM scope captures via hardware triggers:

* **`aes_sca`**: Configures the AES accelerator in manual or automatic trigger modes, handles key masking (including turning off masking via fixed seed injection for unmasked evaluation) [sw/device/tests/penetrationtests/firmware/sca/aes_sca.c:99-107](), and executes batch encryptions [sw/device/tests/penetrationtests/firmware/sca/aes_sca.c:48-57]().
* **`otbn_sca`**: Executes elliptic curve point multiplication and RSA/P-256 key generation routines on OTBN while capturing leakage traces [sw/device/tests/penetrationtests/firmware/sca/ecc256_keygen_sca.c:143-162]().
* **`kmac_sca`, `sha3_sca`, `hmac_sca`**: Stream data chunks through Keccak and SHA-2/HMAC hashing cores to evaluate message transition leakage.
* **`edn_sca`**: Analyzes entropy distribution network operations and DRBG reseed cycles.

Sources:
- `sw/device/tests/penetrationtests/firmware/sca/aes_sca.c` [sw/device/tests/penetrationtests/firmware/sca/aes_sca.c:1-185]()
- `sw/device/tests/penetrationtests/firmware/sca/BUILD` [sw/device/tests/penetrationtests/firmware/sca/BUILD:1-35]()

---

## 5. Cryptographic Library (Cryptolib) FI and SCA Wrappers

In addition to direct hardware IP wrappers, the penetration framework incorporates wrappers around the high-level cryptographic library (`otcrypto` / cryptolib) implemented in `sw/device/lib/crypto/` [sw/device/tests/penetrationtests/firmware/fi/BUILD:53-56]().

These modules test software-hardware co-design implementations:
* **`cryptolib_fi_sym.c` / `cryptolib_fi_sym_impl.c`**: Symmetric algorithm FI wrappers (AES modes, DRBG generate) [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.c:34-184]().
* **`cryptolib_fi_asym.c` / `cryptolib_fi_asym_impl.c`**: Asymmetric algorithm FI wrappers (RSA encryption, signing, verification using `otcrypto_rsa_encrypt`, `otcrypto_rsa_decrypt`) [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.c:42-176]().
* **`cryptolib_sca_sym.c` / `cryptolib_sca_asym.c`**: Corresponding side-channel wrappers that apply key blinding, share splitting (`hardened_memshred`, `hardened_xor`), and trigger placement around high-level cryptographic API calls [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym_impl.c:28-162]().

Sources:
- `sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.c` [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.c:1-176]()
- `sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.c` [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.c:1-184]()
- `sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.c` [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.c:1-181]()

---

## 6. ujson Command Dispatch and Host-Device Interaction

Host-side scripts (written in Python/Rust) communicate with the device firmware using `ujson` over UART. Commands, test inputs, and expected outputs are defined using declarative ujson header macros (e.g., `IBEXFI_SUBCOMMAND`, `IBEXFI_TEST_RESULT`) [sw/device/tests/penetrationtests/json/ibex_fi_commands.h:20-80]().

### Command Dispatch Flow
1. Host sends a JSON-serialized command packet over UART (e.g., specifying an RSA encryption test vector with `trigger: 1`) [sw/host/penetrationtests/testvectors/data/fi_asym_cryptolib.json:20-21]().
2. Firmware deserializes the payload using `ujson_deserialize_*_in_t` [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:27-29]().
3. Firmware clears alert registers, configures triggers, and executes the implementation function (`cryptolib_fi_rsa_enc_impl`) [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:36-52]().
4. Firmware collects post-execution metrics including `err_status`, alert handler logs, and sensor states [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:59-72]().
5. Firmware serializes the output struct using `RESP_OK(ujson_serialize_*_out_t, ...)` and transmits it back to the host [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:75-76]().

```mermaid
graph TD
    subg1 ["Natural Language Space"]
    NL1 ["Host Sends JSON Test Vector"] --> NL2 ["Device Deserializes Command"] --> NL3 ["Execute Target Operation"] --> NL4 ["Serialize Results & Send to Host"]

    subg2 ["Code Entity Space"]
    CE1 ["opentitantool / Host Python Framework"] --> CE2 ["ujson_deserialize_cryptolib_fi_asym_rsa_enc_in_t()"] --> CE3 ["cryptolib_fi_rsa_enc_impl()"] --> CE4 ["RESP_OK(ujson_serialize_cryptolib_fi_asym_rsa_enc_out_t, ...)"]

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    NL4 -.-> CE4

    style subg1 fill:none,stroke:none
    style subg2 fill:none,stroke:none
```
*Figure 2: ujson command dispatch and response serialization flow [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:27-76]().*

Sources:
- `sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c` [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:1-1629]()
- `sw/device/tests/penetrationtests/json/ibex_fi_commands.h` [sw/device/tests/penetrationtests/json/ibex_fi_commands.h:1-203]()
- `sw/host/penetrationtests/testvectors/data/fi_asym_cryptolib.json` [sw/host/penetrationtests/testvectors/data/fi_asym_cryptolib.json:1-22]()

---

# Page: Host-Side Pentest Tooling

# Host-Side Pentest Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/tests/penetrationtests/BUILD](sw/device/tests/penetrationtests/BUILD)
- [sw/device/tests/penetrationtests/firmware/BUILD](sw/device/tests/penetrationtests/firmware/BUILD)
- [sw/device/tests/penetrationtests/firmware/firmware_fi.c](sw/device/tests/penetrationtests/firmware/firmware_fi.c)
- [sw/device/tests/penetrationtests/firmware/firmware_fi_otbn.c](sw/device/tests/penetrationtests/firmware/firmware_fi_otbn.c)
- [sw/device/tests/penetrationtests/firmware/firmware_gdb.c](sw/device/tests/penetrationtests/firmware/firmware_gdb.c)
- [sw/device/tests/penetrationtests/firmware/firmware_sca.c](sw/device/tests/penetrationtests/firmware/firmware_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/rng_sca.h](sw/device/tests/penetrationtests/firmware/sca/rng_sca.h)
- [sw/device/tests/penetrationtests/firmware/testdata/BUILD](sw/device/tests/penetrationtests/firmware/testdata/BUILD)
- [sw/device/tests/penetrationtests/json/BUILD](sw/device/tests/penetrationtests/json/BUILD)
- [sw/device/tests/penetrationtests/json/commands.h](sw/device/tests/penetrationtests/json/commands.h)
- [sw/device/tests/penetrationtests/json/sha3_sca_commands.h](sw/device/tests/penetrationtests/json/sha3_sca_commands.h)
- [sw/device/tests/penetrationtests/pentest.bzl](sw/device/tests/penetrationtests/pentest.bzl)
- [sw/host/penetrationtests/python/fi/BUILD](sw/host/penetrationtests/python/fi/BUILD)
- [sw/host/penetrationtests/python/fi/gdb_testing/fi_asym_cryptolib_python_gdb_test.py](sw/host/penetrationtests/python/fi/gdb_testing/fi_asym_cryptolib_python_gdb_test.py)
- [sw/host/penetrationtests/python/fi/gdb_testing/fi_rom_ext_imm_skip_python_gdb_test.py](sw/host/penetrationtests/python/fi/gdb_testing/fi_rom_ext_imm_skip_python_gdb_test.py)
- [sw/host/penetrationtests/python/fi/gdb_testing/fi_rom_ext_python_gdb_test.py](sw/host/penetrationtests/python/fi/gdb_testing/fi_rom_ext_python_gdb_test.py)
- [sw/host/penetrationtests/python/fi/gdb_testing/fi_rom_ext_rollback_python_gdb_test.py](sw/host/penetrationtests/python/fi/gdb_testing/fi_rom_ext_rollback_python_gdb_test.py)
- [sw/host/penetrationtests/python/fi/gdb_testing/fi_rom_python_gdb_test.py](sw/host/penetrationtests/python/fi/gdb_testing/fi_rom_python_gdb_test.py)
- [sw/host/penetrationtests/python/fi/gdb_testing/fi_rom_rollback_python_gdb_test.py](sw/host/penetrationtests/python/fi/gdb_testing/fi_rom_rollback_python_gdb_test.py)
- [sw/host/penetrationtests/python/fi/gdb_testing/fi_sym_cryptolib_python_gdb_test.py](sw/host/penetrationtests/python/fi/gdb_testing/fi_sym_cryptolib_python_gdb_test.py)
- [sw/host/penetrationtests/python/fi/gdb_testing/fi_unit_gdb_python_gdb_test.py](sw/host/penetrationtests/python/fi/gdb_testing/fi_unit_gdb_python_gdb_test.py)
- [sw/host/penetrationtests/python/fi/test_scripts/fi_unit_gdb_python_test.py](sw/host/penetrationtests/python/fi/test_scripts/fi_unit_gdb_python_test.py)
- [sw/host/penetrationtests/python/sca/BUILD](sw/host/penetrationtests/python/sca/BUILD)
- [sw/host/penetrationtests/python/sca/host_scripts/sca_aes_functions.py](sw/host/penetrationtests/python/sca/host_scripts/sca_aes_functions.py)
- [sw/host/penetrationtests/python/sca/test_scripts/sca_aes_python_test.py](sw/host/penetrationtests/python/sca/test_scripts/sca_aes_python_test.py)
- [sw/host/penetrationtests/python/sca/test_scripts/sca_hmac_python_test.py](sw/host/penetrationtests/python/sca/test_scripts/sca_hmac_python_test.py)
- [sw/host/penetrationtests/python/util/gdb_controller.py](sw/host/penetrationtests/python/util/gdb_controller.py)
- [sw/host/penetrationtests/python/util/hyperdebug.py](sw/host/penetrationtests/python/util/hyperdebug.py)
- [sw/host/penetrationtests/python/util/targets.py](sw/host/penetrationtests/python/util/targets.py)
- [sw/host/penetrationtests/python/util/utils.py](sw/host/penetrationtests/python/util/utils.py)
- [sw/host/penetrationtests/testvectors/data/BUILD](sw/host/penetrationtests/testvectors/data/BUILD)
- [sw/host/penetrationtests/ujson_lib/BUILD](sw/host/penetrationtests/ujson_lib/BUILD)
- [sw/host/penetrationtests/ujson_lib/src/fi_crypto_commands.rs](sw/host/penetrationtests/ujson_lib/src/fi_crypto_commands.rs)
- [sw/host/penetrationtests/ujson_lib/src/lib.rs](sw/host/penetrationtests/ujson_lib/src/lib.rs)
- [sw/host/penetrationtests/ujson_lib/src/sca_sha3_commands.rs](sw/host/penetrationtests/ujson_lib/src/sca_sha3_commands.rs)
- [sw/host/tests/penetrationtests/fi_crypto/BUILD](sw/host/tests/penetrationtests/fi_crypto/BUILD)
- [sw/host/tests/penetrationtests/fi_crypto/src/main.rs](sw/host/tests/penetrationtests/fi_crypto/src/main.rs)
- [sw/host/tests/penetrationtests/fi_ibex/src/main.rs](sw/host/tests/penetrationtests/fi_ibex/src/main.rs)
- [sw/host/tests/penetrationtests/sca_sha3/BUILD](sw/host/tests/penetrationtests/sca_sha3/BUILD)

</details>



## Purpose and Scope

Section 4.5.2 covers the host-side infrastructure for OpenTitan's physical security penetration testing (pentest) framework. This encompasses the Python orchestration framework, target hardware abstraction via HyperDebug, GDB-based fault injection campaigns, test scripts, gold-response JSON test vectors, and the Bazel build macros defined in `pentest.bzl`. The framework communicates with target firmware via `ujson` commands over UART, controlling execution, injecting faults (via clock/voltage glitches or GDB instruction skips), and analyzing system resilience against Side-Channel Analysis (SCA) and Fault Injection (FI).

Sources: `sw/device/tests/penetrationtests/pentest.bzl` [sw/device/tests/penetrationtests/pentest.bzl:1-5](), `sw/host/penetrationtests/python/util/targets.py` [sw/host/penetrationtests/python/util/targets.py:1-11]()

---

## 1. Target Abstraction and HyperDebug Control

The host-side framework abstracts physical and emulated targets using the `TargetConfig` dataclass and the `Target` class [sw/host/penetrationtests/python/util/targets.py:12-37](). The target layer initializes communication interfaces, manages bitstream programming, controls memory backdoor loading, and handles target bootstrapping via `opentitantool`.

When configured with a `hyperdebug` interface type, `Target` instantiates the `HyperDebug` controller class, which coordinates with `opentitantool` to program FPGA bitstreams, write ROM/OTP memories via JTAG backdoors, and flash test binaries [sw/host/penetrationtests/python/util/targets.py:51-68](), [sw/host/penetrationtests/python/util/hyperdebug.py:16-66]().

```mermaid
classDiagram
    class TargetConfig {
        +str target_type
        +str fw_bin
        +str interface_type
        +int pll_frequency
        +str bitstream
        +str rom_vmem
        +str otp_vmem
        +bool force_program_bitstream
        +str port
    }
    class Target {
        +TargetConfig target_cfg
        +HyperDebug target
        +Serial com_interface
        +__init__(target_cfg: TargetConfig)
        +initialize_target(print_output: bool)
        +clear_bitstream(delay: int)
        +reset_target(reset_delay: float)
        +write(data: bytes)
        +read_response() str
    }
    class HyperDebug {
        +str opentitantool
        +str fw_bin
        +str bitstream
        +initialize_target(print_output: bool)
        +clear_bitstream(delay: int, print_output: bool)
        +program_bitstream(bitstream: str, force: bool)
        +program_memories(rom_vmem: str, otp_vmem: str, openocd_bin: str, openocd_cfg: str)
        +flash_target(firmware: str, boot_delay: int)
    }

    TargetConfig --> Target : "configures"
    Target --> HyperDebug : "instantiates when interface_type == 'hyperdebug'"
```

*Diagram 1: Target Abstraction Code Entities (`TargetConfig`, `Target`, `HyperDebug`)*

Sources: `sw/host/penetrationtests/python/util/targets.py` [sw/host/penetrationtests/python/util/targets.py:12-70](), `sw/host/penetrationtests/python/util/hyperdebug.py` [sw/host/penetrationtests/python/util/hyperdebug.py:16-66]()

---

## 2. GDB-Based Fault Testing Framework

For precise fault injection and instruction-skip testing on Ibex cores, the framework integrates `GDBController` [sw/host/penetrationtests/python/util/gdb_controller.py]() alongside Python test controllers such as `fi_asym_cryptolib_python_gdb_test.py` and `fi_sym_cryptolib_python_gdb_test.py` [sw/host/penetrationtests/python/fi/gdb_testing/fi_asym_cryptolib_python_gdb_test.py:10-17](), [sw/host/penetrationtests/python/fi/gdb_testing/fi_sym_cryptolib_python_gdb_test.py:10-18]().

The test flow establishes an OpenOCD JTAG session, locates function markers in the ELF binary via `DisParser`, sets program counter (PC) trace ranges, and executes fault campaigns by skipping instructions or injecting faults upon reaching specific execution markers (`PENTEST_MARKER_*`) [sw/host/penetrationtests/python/fi/gdb_testing/fi_asym_cryptolib_python_gdb_test.py:170-196]().

```mermaid
sequenceDiagram
    participant TestScript as "AsymCryptolibFiSim"
    participant TargetDev as "Target"
    participant GDBCtrl as "GDBController"
    participant OpenOCD as "OpenOCD"

    TestScript->>TargetDev: initialize_target()
    TestScript->>TargetDev: trigger_testos_init()
    TestScript->>GDBCtrl: GDBController(gdb_path, gdb_port, elf_file)
    GDBCtrl->>OpenOCD: Connect to GDB port 3333
    TestScript->>GDBCtrl: setup_pc_trace(pc_trace_file, start_addr, stop_addr)
    TestScript->>GDBCtrl: send_command("c")
    TestScript->>TargetDev: symfi.handle_p384_sign(...)
    Note over TargetDev,GDBCtrl: Target hits execution marker and triggers fault
    GDBCtrl->>TestScript: Read output / detect exception handler (ottf_exception_handler)
    alt Unresponsive / Lockup
        TestScript->>TargetDev: reset_target_and_gdb()
    end
```

*Diagram 2: GDB Fault Injection Control Flow (`AsymCryptolibFiSim`, `GDBController`, `Target`)*

Sources: `sw/host/penetrationtests/python/fi/gdb_testing/fi_asym_cryptolib_python_gdb_test.py` [sw/host/penetrationtests/python/fi/gdb_testing/fi_asym_cryptolib_python_gdb_test.py:10-197](), `sw/host/penetrationtests/python/fi/gdb_testing/fi_sym_cryptolib_python_gdb_test.py` [sw/host/penetrationtests/python/fi/gdb_testing/fi_sym_cryptolib_python_gdb_test.py:10-197]()

---

## 3. Test Scripts and Gold Response JSON Vectors

Host-side test scripts under `sw/host/penetrationtests/python/fi/` coordinate test execution against golden response vectors [sw/host/penetrationtests/python/fi/BUILD:9-167](). These binaries rely on `opentitantool` and structured JSON test vectors stored in `sw/host/penetrationtests/testvectors/data/` [sw/host/penetrationtests/testvectors/data/BUILD:7-95]().

| Build Target | Script Source | Associated Test Vectors | Purpose |
| :--- | :--- | :--- | :--- |
| `fi_ibex_python_test` | `test_scripts/fi_ibex_python_test.py` | `//sw/host/penetrationtests/testvectors/data:fi_ibex` | Ibex core fault injection validation |
| `fi_crypto_python_test` | `test_scripts/fi_crypto_python_test.py` | `//sw/host/penetrationtests/testvectors/data:fi_crypto` | Cryptographic accelerator fault injection |
| `fi_otbn_python_test` | `test_scripts/fi_otbn_python_test.py` | `//sw/host/penetrationtests/testvectors/data:fi_otbn` | OTBN coprocessor fault injection |
| `fi_otp_python_test` | `test_scripts/fi_otp_python_test.py` | `//sw/host/penetrationtests/testvectors/data:fi_otp` | OTP controller fault injection |
| `fi_rom_python_test` | `test_scripts/fi_rom_python_test.py` | `//sw/host/penetrationtests/testvectors/data:fi_rom` | ROM execution fault injection |

Sources: `sw/host/penetrationtests/python/fi/BUILD` [sw/host/penetrationtests/python/fi/BUILD:9-149](), `sw/host/penetrationtests/testvectors/data/BUILD` [sw/host/penetrationtests/testvectors/data/BUILD:7-95]()

---

## 4. Bazel Test Macros and Build Framework (`pentest.bzl`)

The Bazel build extension `sw/device/tests/penetrationtests/pentest.bzl` defines convenience macros such as `pentest_fi`, `pentest_fi_ibex`, `pentest_fi_otbn`, and `pentest_sca` [sw/device/tests/penetrationtests/BUILD:5-220](), [sw/device/tests/penetrationtests/pentest.bzl:1-31](). These macros configure execution environments (`PENTEST_EXEC_ENVS`, `GDB_EXEC_ENVS`) targeting physical CW340 FPGA boards, Verilator simulations, and silicon targets [sw/device/tests/penetrationtests/pentest.bzl:17-31]().

```python
# Example execution environment mapping from sw/device/tests/penetrationtests/pentest.bzl
PENTEST_EXEC_ENVS = {
    "//hw/top_earlgrey:fpga_cw340_sival_rom_ext": "fpga_cw340",
    "//hw/top_earlgrey:fpga_cw340_rom_ext": "fpga_cw340",
    "//hw/top_earlgrey:sim_verilator": "verilator",
} | EARLGREY_SILICON_OWNER_ROM_EXT_ENVS
```

Firmware dependencies for fault injection and side-channel analysis are bundled via lists such as `FIRMWARE_DEPS_FI`, `FIRMWARE_DEPS_SCA`, and `FIRMWARE_DEPS_CRYPTOLIB_FI_ASYM`, ensuring all required `ujson` communication command modules and test harnesses are linked into the device binary [sw/device/tests/penetrationtests/pentest.bzl:33-172]().

Sources: `sw/device/tests/penetrationtests/pentest.bzl` [sw/device/tests/penetrationtests/pentest.bzl:1-172](), `sw/device/tests/penetrationtests/BUILD` [sw/device/tests/penetrationtests/BUILD:1-220]()

---

# Page: Manufacturing and Provisioning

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

# Page: Manufacturing Library and OTP Configuration

# Manufacturing Library and OTP Configuration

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
- [sw/device/silicon_creator/manuf/data/manuf_testplan.hjson](sw/device/silicon_creator/manuf/data/manuf_testplan.hjson)
- [sw/device/silicon_creator/manuf/lib/BUILD](sw/device/silicon_creator/manuf/lib/BUILD)
- [sw/device/silicon_creator/manuf/lib/ast_program.c](sw/device/silicon_creator/manuf/lib/ast_program.c)
- [sw/device/silicon_creator/manuf/lib/ast_program_functest.c](sw/device/silicon_creator/manuf/lib/ast_program_functest.c)
- [sw/device/silicon_creator/manuf/lib/individualize.c](sw/device/silicon_creator/manuf/lib/individualize.c)
- [sw/device/silicon_creator/manuf/lib/individualize.h](sw/device/silicon_creator/manuf/lib/individualize.h)
- [sw/device/silicon_creator/manuf/lib/individualize_functest.c](sw/device/silicon_creator/manuf/lib/individualize_functest.c)
- [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c](sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c)
- [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.h](sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.h)
- [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg_functest.c](sw/device/silicon_creator/manuf/lib/individualize_sw_cfg_functest.c)
- [sw/device/silicon_creator/manuf/lib/personalize.c](sw/device/silicon_creator/manuf/lib/personalize.c)
- [sw/device/silicon_creator/manuf/lib/personalize.h](sw/device/silicon_creator/manuf/lib/personalize.h)
- [sw/device/silicon_creator/manuf/lib/personalize_functest.c](sw/device/silicon_creator/manuf/lib/personalize_functest.c)
- [sw/device/silicon_creator/manuf/lib/util.c](sw/device/silicon_creator/manuf/lib/util.c)
- [sw/device/silicon_creator/manuf/lib/util.h](sw/device/silicon_creator/manuf/lib/util.h)
- [sw/device/silicon_creator/manuf/tests/BUILD](sw/device/silicon_creator/manuf/tests/BUILD)
- [sw/device/silicon_creator/rom/doc/sigverify.md](sw/device/silicon_creator/rom/doc/sigverify.md)
- [sw/device/silicon_creator/rom/sigverify_otp_keys.c](sw/device/silicon_creator/rom/sigverify_otp_keys.c)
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
- [util/design/data/otp_ctrl_img.c.tpl](util/design/data/otp_ctrl_img.c.tpl)

</details>



This document describes the manufacturing library that provisions OpenTitan OTP (One-Time Programmable) memory partitions during device manufacturing. The library provides functions to configure and lock various OTP partitions that establish device identity, security policies, and hardware/software configuration.

For information about the broader provisioning infrastructure including certificate generation and lifecycle transitions, see [Provisioning Infrastructure](#5.2). For lifecycle state management, see [Device Lifecycle Management](#5.3).

**Scope**: This page covers the C library implementation for OTP configuration (`individualize_sw_cfg.c`), partition locking mechanisms, OTP image generation infrastructure, and associated test framework. It does not cover host-side provisioning orchestration or certificate management.

---

## OTP Partitions and Manufacturing Stages

OpenTitan's OTP memory is divided into partitions that are configured incrementally through manufacturing stages. Each stage adds configuration to additional partitions, building upon previous stages.

### Manufacturing Stage Definitions

| Stage | Description | Partitions Configured |
|-------|-------------|----------------------|
| **MANUF_EMPTY** | Virgin device, only lifecycle partition set | None (LC only) |
| **MANUF_INITIALIZED** | Test unlock/lock tokens provisioned | `SECRET0` |
| **MANUF_INDIVIDUALIZED** | Software configuration and hardware features set | `SECRET0`, `HW_CFG0`, `CREATOR_SW_CFG`, `OWNER_SW_CFG` |
| **MANUF_PERSONALIZED** | Root keys and RMA token provisioned | All SECRET partitions configured |

**Lifecycle State Constraints**

| Lifecycle State | Allowed Manufacturing Stages |
|----------------|------------------------------|
| `RAW` | `MANUF_EMPTY` |
| `TEST_UNLOCKED0` | `MANUF_EMPTY`, `MANUF_INITIALIZED` |
| `TEST_UNLOCKED{1-7}` | `MANUF_INITIALIZED`, `MANUF_INDIVIDUALIZED` |
| `TEST_LOCKED{0-7}` | `MANUF_INITIALIZED` |
| `DEV`, `PROD`, `PROD_END` | `MANUF_INDIVIDUALIZED`, `MANUF_PERSONALIZED` |

Sources: [sw/device/silicon_creator/manuf/README.md:17-68]()

---

## Manufacturing Library Architecture

The manufacturing library is implemented in `sw/device/silicon_creator/manuf/lib/` and provides functions to configure, lock, and verify OTP partitions.

### Core Library Components

```mermaid
graph TB
    subgraph "API Layer"
        individualize_sw_cfg_h["individualize_sw_cfg.h<br/>Public API"]
    end
    
    subgraph "Implementation Layer"
        individualize_sw_cfg_c["individualize_sw_cfg.c<br/>Partition Configuration"]
        util_c["util.c<br/>Hash & Token Utilities"]
        otp_fields_c["otp_fields.c<br/>Field Definitions"]
        flash_info_fields_c["flash_info_field.c<br/>Flash Info Access"]
    end
    
    subgraph "Data Layer"
        otp_img_types_h["otp_img_types.h<br/>otp_kv_t structures"]
        kOtpKvCreatorSwCfg["kOtpKvCreatorSwCfg[]<br/>Generated from SKU"]
        kOtpKvOwnerSwCfg["kOtpKvOwnerSwCfg[]<br/>Generated from SKU"]
    end
    
    subgraph "Hardware Interface"
        dif_otp_ctrl["dif_otp_ctrl<br/>OTP Controller DIF"]
        dif_flash_ctrl["dif_flash_ctrl<br/>Flash Controller DIF"]
    end
    
    individualize_sw_cfg_h --> individualize_sw_cfg_c
    individualize_sw_cfg_c --> util_c
    individualize_sw_cfg_c --> otp_fields_c
    individualize_sw_cfg_c --> flash_info_fields_c
    individualize_sw_cfg_c --> otp_img_types_h
    otp_img_types_h --> kOtpKvCreatorSwCfg
    otp_img_types_h --> kOtpKvOwnerSwCfg
    individualize_sw_cfg_c --> dif_otp_ctrl
    individualize_sw_cfg_c --> dif_flash_ctrl
```

**Key Library Functions to OTP Partition Mapping**

```mermaid
graph LR
    subgraph "CREATOR_SW_CFG Functions"
        manuf_individualize_device_creator_sw_cfg["manuf_individualize_device_creator_sw_cfg()"]
        manuf_individualize_device_creator_sw_cfg_lock["manuf_individualize_device_creator_sw_cfg_lock()"]
        manuf_individualize_device_creator_sw_cfg_check["manuf_individualize_device_creator_sw_cfg_check()"]
    end
    
    subgraph "OWNER_SW_CFG Functions"
        manuf_individualize_device_owner_sw_cfg["manuf_individualize_device_owner_sw_cfg()"]
        manuf_individualize_device_owner_sw_cfg_lock["manuf_individualize_device_owner_sw_cfg_lock()"]
        manuf_individualize_device_owner_sw_cfg_check["manuf_individualize_device_owner_sw_cfg_check()"]
    end
    
    subgraph "ROT_CREATOR_AUTH Functions"
        manuf_individualize_device_rot_creator_auth_codesign["manuf_individualize_device_rot_creator_auth_codesign()"]
        manuf_individualize_device_rot_creator_auth_state["manuf_individualize_device_rot_creator_auth_state()"]
    end
    
    subgraph "Field-Level Functions"
        manuf_individualize_device_field_cfg["manuf_individualize_device_field_cfg()<br/>field_offset parameter"]
    end
    
    subgraph "OTP Partitions"
        CREATOR_SW_CFG["CREATOR_SW_CFG<br/>ROM config, AST, features"]
        OWNER_SW_CFG["OWNER_SW_CFG<br/>Alert config, bootstrap"]
        ROT_CREATOR_AUTH_CODESIGN["ROT_CREATOR_AUTH_CODESIGN<br/>Public keys"]
        ROT_CREATOR_AUTH_STATE["ROT_CREATOR_AUTH_STATE<br/>Key validity"]
    end
    
    manuf_individualize_device_creator_sw_cfg --> CREATOR_SW_CFG
    manuf_individualize_device_creator_sw_cfg_lock --> CREATOR_SW_CFG
    manuf_individualize_device_creator_sw_cfg_check --> CREATOR_SW_CFG
    
    manuf_individualize_device_owner_sw_cfg --> OWNER_SW_CFG
    manuf_individualize_device_owner_sw_cfg_lock --> OWNER_SW_CFG
    manuf_individualize_device_owner_sw_cfg_check --> OWNER_SW_CFG
    
    manuf_individualize_device_rot_creator_auth_codesign --> ROT_CREATOR_AUTH_CODESIGN
    manuf_individualize_device_rot_creator_auth_state --> ROT_CREATOR_AUTH_STATE
    
    manuf_individualize_device_field_cfg --> CREATOR_SW_CFG
    manuf_individualize_device_field_cfg --> OWNER_SW_CFG
```

Sources: [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.h:1-217](), [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c:1-390]()

---

## OTP Configuration Process

### Configuration Workflow

```mermaid
sequenceDiagram
    participant Test as "Test Program"
    participant API as "individualize_sw_cfg API"
    participant otp_img_write as "otp_img_write()"
    participant OTP as "OTP Controller"
    participant Flash as "Flash Info Pages"
    
    Note over Test,Flash: Stage 1: Configure CREATOR_SW_CFG
    Test->>API: manuf_individualize_device_creator_sw_cfg()
    API->>otp_img_write: Write kOtpKvCreatorSwCfg[]
    otp_img_write->>OTP: dai_write32/64() for each field
    Note over otp_img_write: Skips: FLASH_DATA_DEFAULT_CFG,<br/>MANUF_STATE, IMMUTABLE_ROM_EXT_EN,<br/>ROM_BOOTSTRAP_DIS, AST_CFG
    API->>Flash: Read AST config from flash info page 0
    API->>OTP: Write AST_CFG fields
    API->>Flash: Erase AST config from flash
    
    Test->>API: manuf_individualize_device_field_cfg(<br/>FLASH_DATA_DEFAULT_CFG_OFFSET)
    API->>OTP: dai_write32() for field
    
    Test->>API: manuf_individualize_device_creator_sw_cfg_lock()
    API->>API: manuf_util_hash_otp_partition()
    API->>OTP: otp_ctrl_testutils_lock_partition()
    Note over OTP: Partition locked with<br/>64-bit digest
    
    Note over Test,OTP: Stage 2: Configure OWNER_SW_CFG
    Test->>API: manuf_individualize_device_owner_sw_cfg()
    API->>otp_img_write: Write kOtpKvOwnerSwCfg[]
    Note over otp_img_write: Skips: ROM_BOOTSTRAP_DIS
    
    Test->>API: manuf_individualize_device_field_cfg(<br/>ROM_BOOTSTRAP_DIS_OFFSET)
    API->>OTP: dai_write32() for field
    
    Test->>API: manuf_individualize_device_owner_sw_cfg_lock()
    API->>OTP: Lock partition with digest
    
    Note over Test,OTP: Stage 3: Configure ROT_CREATOR_AUTH partitions
    Test->>API: manuf_individualize_device_rot_creator_auth_codesign()
    API->>OTP: Write and lock partition
    
    Test->>API: manuf_individualize_device_rot_creator_auth_state()
    API->>OTP: Write and lock partition
```

### OTP Write Function

The `otp_img_write()` function is the core writer that processes arrays of `otp_kv_t` structures:

```c
// otp_kv_t structure defines key-value pairs for OTP
typedef struct otp_kv {
    uint32_t offset;        // Offset within partition
    otp_val_type_t type;    // kOptValTypeUint32Buff or kOptValTypeUint64Buff
    size_t num_values;      // Number of values to write
    union {
        const uint32_t *value32;
        const uint64_t *value64;
    };
} otp_kv_t;
```

The function iterates through the array and writes each field, explicitly skipping certain fields that require special handling:

- **`FLASH_DATA_DEFAULT_CFG`**: Must be set after `SECRET1` provisioning completes
- **`MANUF_STATE`**: Provisioned at end of personalization to bind firmware
- **`IMMUTABLE_ROM_EXT_EN`**: Enabled after personalization firmware completes
- **`ROM_BOOTSTRAP_DIS`**: Disabled after all bootstrap operations complete
- **`AST_CFG`**: Handled separately via flash info page extraction

Sources: [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c:47-108]()

### Field-Level Configuration

The `manuf_individualize_device_field_cfg()` function provisions individual fields after bulk partition writes:

```c
status_t manuf_individualize_device_field_cfg(
    const dif_otp_ctrl_t *otp_ctrl,
    uint32_t field_offset);
```

**Supported Field Offsets**:
- `OTP_CTRL_PARAM_OWNER_SW_CFG_ROM_BOOTSTRAP_DIS_OFFSET`
- `OTP_CTRL_PARAM_CREATOR_SW_CFG_FLASH_DATA_DEFAULT_CFG_OFFSET`
- `OTP_CTRL_PARAM_CREATOR_SW_CFG_IMMUTABLE_ROM_EXT_EN_OFFSET`
- `OTP_CTRL_PARAM_CREATOR_SW_CFG_MANUF_STATE_OFFSET`

Sources: [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c:250-290]()

---

## Partition Locking Mechanism

### SHA256 Digest-Based Locking

Software-configurable OTP partitions (`CREATOR_SW_CFG`, `OWNER_SW_CFG`, `ROT_CREATOR_AUTH_*`) are locked by writing a 64-bit digest value computed from partition contents.

```mermaid
graph TB
    subgraph "Partition Lock Process"
        A["Read OTP Partition Contents"] --> B["Compute SHA256 Digest"]
        B --> C["Extract Least Significant 64 bits"]
        C --> D["Write to Partition Digest Register"]
        D --> E["Partition Locked - Writes Rejected"]
    end
    
    subgraph "lock_otp_partition() Implementation"
        F["manuf_util_hash_otp_partition()"] --> G["otcrypto_sha2_256()"]
        G --> H["Byte swap digest words<br/>digest[6], digest[7]"]
        H --> I["otp_ctrl_testutils_lock_partition()"]
    end
    
    A --> F
    I --> D
```

**Implementation Details**:

The `lock_otp_partition()` function performs the following steps:

1. Computes SHA256 hash of partition contents (excluding AST_CFG for `CREATOR_SW_CFG`)
2. Extracts the least significant 64 bits of the 256-bit digest
3. Byte-swaps the digest (cryptolib produces big-endian format)
4. Writes the 64-bit value to the partition's digest register

```c
static status_t lock_otp_partition(
    const dif_otp_ctrl_t *otp_ctrl,
    dif_otp_ctrl_partition_t partition) {
    
    uint32_t digest[kSha256DigestWords];  // 8 words = 256 bits
    otcrypto_word32_buf_t otp_partition_digest = {
        .len = ARRAYSIZE(digest),
        .data = digest,
    };
    
    TRY(manuf_util_hash_otp_partition(otp_ctrl, partition, 
                                       otp_partition_digest));
    
    // Get least significant 64 bits (words 6 and 7)
    uint64_t partition_digest_lowest_64bits = __builtin_bswap32(digest[6]);
    partition_digest_lowest_64bits = 
        (partition_digest_lowest_64bits << 32) | __builtin_bswap32(digest[7]);
    
    TRY(otp_ctrl_testutils_lock_partition(
        otp_ctrl, partition, partition_digest_lowest_64bits));
    
    return OK_STATUS();
}
```

**Special Handling for CREATOR_SW_CFG**:

The `CREATOR_SW_CFG` partition hash explicitly excludes the `AST_CFG` field to ensure consistent digest values across devices with different AST calibration data. This allows the same OTP measurement to be used in attestation manifests during personalization.

Sources: [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c:150-185](), [sw/device/silicon_creator/manuf/lib/util.c:71-155]()

---

## AST Configuration Handling

The Analog Sensor Top (AST) calibration data requires special handling because it varies per-chip and is initially stored in flash info pages before being transferred to OTP.

### AST Configuration Flow

```mermaid
sequenceDiagram
    participant Tester as "Manufacturing Tester"
    participant Flash as "Flash Info Page 0"
    participant SRAM as "SRAM Buffer"
    participant API as "manuf_individualize_device_ast_cfg()"
    participant OTP as "OTP CREATOR_SW_CFG"
    
    Note over Tester,Flash: Pre-provisioning: Write AST data
    Tester->>Flash: Write AST calibration to<br/>kFlashInfoFieldAstCalibrationData
    
    Note over API,OTP: During CREATOR_SW_CFG provisioning
    API->>Flash: Enable read/write/erase permissions
    API->>Flash: Read entire page into buffer
    Flash->>SRAM: flash_info_page_buf[2048 words]
    
    loop For each AST word
        SRAM->>API: Extract AST config word
        API->>OTP: Write to AST_CFG offset
        API->>SRAM: Overwrite with 0xFFFFFFFF
    end
    
    API->>Flash: Erase entire page
    API->>Flash: Write modified buffer back
    Note over Flash: AST data erased from flash
```

**Implementation**:

The `manuf_individualize_device_ast_cfg()` function:

1. Reads flash info page 0 (2048 bytes) into RAM buffer
2. Extracts AST configuration data from offset `kFlashInfoFieldAstCalibrationData.byte_offset`
3. Writes each word to OTP at `OTP_CTRL_PARAM_CREATOR_SW_CFG_AST_CFG_OFFSET + i * sizeof(uint32_t)`
4. Overwrites AST data in buffer with `0xFFFFFFFF`
5. Erases flash info page 0
6. Writes modified buffer back to flash (AST data removed)

**Size and Offset Definitions**:

```c
enum {
    kValidAstCfgOtpAddrLow = OTP_CTRL_PARAM_CREATOR_SW_CFG_AST_CFG_OFFSET,
    kInvalidAstCfgOtpAddrHigh = 
        kValidAstCfgOtpAddrLow + OTP_CTRL_PARAM_CREATOR_SW_CFG_AST_CFG_SIZE,
};

// From flash_info_fields.h
extern const size_t kFlashInfoAstCalibrationDataSizeIn32BitWords;
extern const flash_info_field_t kFlashInfoFieldAstCalibrationData;
```

Sources: [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c:24-30](), [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c:185-246]()

---

## Build System Integration

### SKU-Specific OTP Image Generation

The manufacturing library supports multiple device SKUs through build-time generation of OTP configuration arrays. Each SKU has its own set of `kOtpKv*` arrays.

```mermaid
graph TB
    subgraph "Build Infrastructure"
        EARLGREY_OTP_CFGS["EARLGREY_OTP_CFGS<br/>Dictionary in provisioning_inputs.bzl"]
        individualize_sw_cfg_gen["individualize_sw_cfg_gen.py<br/>Code generator"]
    end
    
    subgraph "Generated Libraries per SKU"
        individualize_sw_cfg_base["individualize_sw_cfg<br/>Base implementation"]
        individualize_sw_cfg_sival["individualize_sw_cfg_sival<br/>SKU: sival"]
        individualize_sw_cfg_emulation["individualize_sw_cfg_emulation<br/>SKU: emulation"]
        individualize_sw_cfg_prodc["individualize_sw_cfg_prodc<br/>SKU: prodc"]
    end
    
    subgraph "Generated C Code"
        kOtpKvCreatorSwCfg_sival["kOtpKvCreatorSwCfg[]<br/>CREATOR_SW_CFG values"]
        kOtpKvOwnerSwCfg_sival["kOtpKvOwnerSwCfg[]<br/>OWNER_SW_CFG values"]
        kOtpKvRotAuth_sival["kOtpKvRotCreatorAuth*[]<br/>Auth partition values"]
    end
    
    EARLGREY_OTP_CFGS --> individualize_sw_cfg_gen
    individualize_sw_cfg_gen --> individualize_sw_cfg_sival
    individualize_sw_cfg_gen --> individualize_sw_cfg_emulation
    individualize_sw_cfg_gen --> individualize_sw_cfg_prodc
    
    individualize_sw_cfg_sival --> kOtpKvCreatorSwCfg_sival
    individualize_sw_cfg_sival --> kOtpKvOwnerSwCfg_sival
    individualize_sw_cfg_sival --> kOtpKvRotAuth_sival
    
    individualize_sw_cfg_base --> individualize_sw_cfg_sival
    individualize_sw_cfg_base --> individualize_sw_cfg_emulation
    individualize_sw_cfg_base --> individualize_sw_cfg_prodc
```

**BUILD File Generation**:

```python
# From sw/device/silicon_creator/manuf/lib/BUILD
[
    cc_library(
        name = "individualize_sw_cfg_{}".format(cfg),
        deps = [
            ":individualize_sw_cfg",
            "{}".format(target),
        ],
    )
    for cfg, target in EARLGREY_OTP_CFGS.items()
]
```

This generates libraries like:
- `individualize_sw_cfg_sival`
- `individualize_sw_cfg_emulation`
- `individualize_sw_cfg_prodc`

Each library links the base `individualize_sw_cfg` implementation with SKU-specific OTP configuration data.

Sources: [sw/device/silicon_creator/manuf/lib/BUILD:200-210]()

### SRAM Program Support

Manufacturing operations often require loading small programs into SRAM via JTAG for operations in lifecycle states where ROM execution is disabled.

```mermaid
graph TB
    subgraph "SRAM Program Linker Configuration"
        sram_program_ld["sram_program.ld<br/>Custom linker script"]
        sram_start_S["sram_start.S<br/>Entry point assembly"]
        sram_start_h["sram_start.h<br/>Public declarations"]
    end
    
    subgraph "Build Rules"
        ld_library["ld_library()<br/>non_page_aligned_segments=True"]
        opentitan_binary["opentitan_binary()<br/>kind='ram'"]
    end
    
    subgraph "SRAM Program Example"
        sram_device_info_flash_wr["sram_cp_provision<br/>CP provisioning in SRAM"]
        sram_ft_individualize["sram_ft_individualize<br/>FT individualization in SRAM"]
        sram_exec_test["sram_program_crc<br/>SRAM CRC check programs"]
    end
    
    sram_program_ld --> ld_library
    sram_start_S --> sram_start_h
    ld_library --> opentitan_binary
    sram_start_h --> opentitan_binary
    
    opentitan_binary --> sram_device_info_flash_wr
    opentitan_binary --> sram_ft_individualize
    opentitan_binary --> sram_exec_test
```

**Linker Script Configuration**:

The `sram_program_linker_script` uses `non_page_aligned_segments = True` to avoid page alignment since SRAM programs are not loaded at the beginning of SRAM and ELF segment headers could overwrite SRAM content [sw/device/silicon_creator/manuf/lib/BUILD:20-32]().

**Entry Point**:

SRAM programs use custom entry points (`sram_start.S` or `sram_start_no_ast_init.S`) that:
- Initialize entropy sources (CSRNG, EDN, Entropy Src)
- Optionally initialize AST
- Set up C runtime
- Call main program

Sources: [sw/device/silicon_creator/manuf/lib/BUILD:20-71]()

---

## Testing Infrastructure

### Functional Test Pattern

Each manufacturing library function has a corresponding functional test that validates the provisioning flow across different execution environments (DV simulation, FPGA, Silicon).

```mermaid
graph TB
    subgraph "Test Program Flow"
        peripheral_init["peripheral_handles_init()<br/>Initialize OTP & Flash DIFs"]
        entropy_init["entropy_complex_init()<br/>Initialize RNG"]
        creator_check["manuf_individualize_device_creator_sw_cfg_check()"]
        creator_provision["Provision CREATOR_SW_CFG"]
        owner_provision["Provision OWNER_SW_CFG"]
        rot_provision["Provision ROT_CREATOR_AUTH partitions"]
        verify_digests["check_otp_sw_cfg_digest()"]
    end
    
    subgraph "Check Functions"
        creator_locked["dif_otp_ctrl_is_digest_computed()"]
        owner_locked["dif_otp_ctrl_is_digest_computed()"]
    end
    
    peripheral_init --> entropy_init
    entropy_init --> creator_check
    
    creator_check -->|Not Locked| creator_provision
    creator_provision -->|abort()| Reset
    Reset -->|Bootstrap Again| creator_check
    
    creator_check -->|Locked| owner_provision
    owner_provision -->|sw_reset()| creator_check
    
    creator_check --> rot_provision
    rot_provision -->|sw_reset()| creator_check
    
    creator_check -->|All Locked| verify_digests
    verify_digests --> Test_Pass
```

**Test Execution Pattern**:

The `individualize_sw_cfg_functest` demonstrates the canonical pattern:

1. **Check if already provisioned**: Call `*_check()` functions
2. **Provision if needed**: Write partition data and lock
3. **Trigger reset**: Some operations require reset to take effect
4. **Re-run after reset**: Test continues from checkpoint
5. **Final verification**: Compute and verify digests

Sources: [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg_functest.c:1-248]()

### Test OTP Images

Manufacturing tests use specific OTP images that reflect device state at various manufacturing stages:

| OTP Image | Lifecycle State | Use Case |
|-----------|----------------|----------|
| `otp_img_test_unlocked0` | TEST_UNLOCKED0 | Initial unlock, no SECRET0 |
| `otp_img_test_unlocked1` | TEST_UNLOCKED1 | SECRET0 configured |
| `otp_img_rom_exec_disabled_test_unlocked*` | TEST_UNLOCKED* | ROM disabled, SRAM programs only |
| `otp_img_sram_exec_en_test_unlocked*` | TEST_UNLOCKED* | HW_CFG1 EN_SRAM_IFETCH enabled |

**FPGA Test Parameters**:

```python
fpga = fpga_params(
    changes_otp = True,  # Test modifies OTP
    otp = "//hw/top_earlgrey/data/otp:img_test_unlocked1",
    tags = ["manuf"],
    test_cmd = "--bootstrap={firmware}",
    test_harness = "//sw/host/tests/manuf/individualize_sw_cfg_functest",
)
```

Sources: [sw/device/silicon_creator/manuf/lib/BUILD:145-172](), [sw/device/silicon_creator/manuf/tests/BUILD:160-238]()

### Manufacturing Test Plan

The `manuf_testplan.hjson` defines testpoints for each manufacturing stage with clear requirements:

```json
{
  "name": "manuf_ft_sku_individualization_preop",
  "desc": "Configure device fuses before switching to operational lc_state",
  "otp_mutate": true,
  "lc_states": ["TEST_UNLOCKED"],
  "bazel": []
}
```

**Key Test Categories**:

1. **Lifecycle Transitions**: `manuf_cp_unlock_raw`, `manuf_scrap`, `manuf_cp_test_lock`
2. **SRAM Program Execution**: `manuf_cp_ast_test_execution`, `manuf_sram_program_crc`
3. **Flash Operations**: `manuf_cp_device_info_flash_wr`
4. **OTP Configuration**: `individualize_sw_cfg_functest`, `personalize_functest`

Sources: [sw/device/silicon_creator/manuf/data/manuf_testplan.hjson:1-534]()

---

## Utility Functions

### Lifecycle Token Hashing

Lifecycle unlock/lock tokens must be hashed with cSHAKE128 before writing to OTP:

```c
status_t manuf_util_hash_lc_transition_token(
    const uint32_t *raw_token,
    size_t token_size_bytes,
    uint64_t *hashed_token);
```

The function applies the cSHAKE128 algorithm with:
- Function name: `""` (empty string)
- Customization string: `"LC_CTRL"`

This matches the hardware's one-way function used to compare provisioned token values.

Sources: [sw/device/silicon_creator/manuf/lib/util.c:32-69](), [sw/device/silicon_creator/manuf/lib/util.h:14-33]()

### OTP Partition Hashing

The `manuf_util_hash_otp_partition()` function computes SHA256 digests for software-configurable partitions:

**Supported Partitions**:
- `kDifOtpCtrlPartitionVendorTest`
- `kDifOtpCtrlPartitionCreatorSwCfg` (excludes AST_CFG field)
- `kDifOtpCtrlPartitionOwnerSwCfg`
- `kDifOtpCtrlPartitionRotCreatorAuthCodesign`
- `kDifOtpCtrlPartitionRotCreatorAuthState`

For `CREATOR_SW_CFG`, the hash explicitly excludes the `AST_CFG` field (which must be at the start of the partition) to ensure consistent digests across devices with different AST calibration data.

Sources: [sw/device/silicon_creator/manuf/lib/util.c:71-155]()

---

## Integration with Provisioning Flow

The manufacturing library functions are called by higher-level provisioning firmware during the Factory Test (FT) stage:

```mermaid
sequenceDiagram
    participant Host as "Host Orchestrator"
    participant Device as "FT Program on Device"
    participant Library as "individualize_sw_cfg Library"
    participant OTP as "OTP Controller"
    
    Host->>Device: Bootstrap FT individualization program
    Device->>Library: manuf_individualize_device_creator_sw_cfg()
    Library->>OTP: Write CREATOR_SW_CFG partition
    Device->>Library: manuf_individualize_device_field_cfg()
    Library->>OTP: Write FLASH_DATA_DEFAULT_CFG
    Device->>Library: manuf_individualize_device_creator_sw_cfg_lock()
    Library->>OTP: Lock with SHA256 digest
    Device->>Device: Trigger software reset
    
    Host->>Device: Bootstrap again after reset
    Device->>Library: manuf_individualize_device_owner_sw_cfg()
    Library->>OTP: Write OWNER_SW_CFG partition
    Device->>Library: manuf_individualize_device_owner_sw_cfg_lock()
    Library->>OTP: Lock with SHA256 digest
    
    Device->>Host: Send UJSON response with status
```

For details on the complete provisioning workflow including certificate generation and DICE key derivation, see [Provisioning Infrastructure](#5.2).

Sources: [sw/device/silicon_creator/manuf/base/ft_personalize.c:1-1309]()

### `sram_cp_provision` for CP Stage

The `sram_cp_provision` binary is a RAM-based program executed during the Chip Probe (CP) stage of manufacturing. Its primary role is to provision initial device-specific data into OTP and flash info pages.

The `sram_cp_provision` binary is built using the `opentitan_binary` Bazel rule with `kind = "ram"` and a specific linker script `//sw/device/silicon_creator/manuf/lib:sram_program_linker_script`. It includes dependencies on various DIFs (e.g., `dif_flash_ctrl`, `dif_lc_ctrl`, `dif_otp_ctrl`) and manufacturing libraries (`individualize`, `otp_fields`, `flash_info_fields`) [sw/device/silicon_creator/manuf/base/BUILD:46-82]().

The `sram_cp_provision.c` source file contains the logic for this stage. It initializes peripherals, configures GPIOs for ATE indicators, and then performs the provisioning of the wafer authentication secret, test unlock token hash, and test exit token hash to the OTP `SECRET0` partition, along with the CP device ID to flash info page 0.

The host-side orchestrator (`ot_dut.py`) invokes the `cp` host tool, which in turn loads and executes `sram_cp_provision` on the DUT, passing provisioning parameters [sw/host/provisioning/orchestrator/src/ot_dut.py:107-158]().

Sources:
- [sw/device/silicon_creator/manuf/base/BUILD:46-82]()
- [sw/host/provisioning/orchestrator/src/ot_dut.py:107-158]()

### `sram_ft_individualize` for FT Individualization

The `sram_ft_individualize` binary is another RAM-based program, executed during the Factory Test (FT) individualization stage. This stage focuses on programming the OTP `CreatorSwCfg`, `OwnerSwCfg`, `HwCfg`, and `RotCreatorAuth` partitions.

Similar to `sram_cp_provision`, `sram_ft_individualize` is built as a RAM binary using `opentitan_binary` and `sram_program_linker_script`. It depends on `individualize_sw_cfg` and SKU-specific `ft_device_id` libraries [sw/device/silicon_creator/manuf/base/BUILD:158-191]().

The `sram_ft_individualize.c` source file contains the main logic. It initializes peripherals, configures ATE GPIO indicators, and then calls the `provision()` function, which orchestrates writing the `CreatorSwCfg`, `OwnerSwCfg`, `HwCfg`, and `RotCreatorAuth` partitions using `individualize_sw_cfg` library functions. It also handles patching the AST configuration value if present in flash info page 0 [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c:63-171]().

The host-side `ft_lib` (`run_sram_ft_individualize` function) loads and executes this SRAM program and sends `ManufFtIndividualizeData` to the device via UJSON [sw/host/provisioning/ft_lib/src/lib.rs:83-148]().

Sources:
- [sw/device/silicon_creator/manuf/base/BUILD:158-191]()
- [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c:63-171]()
- [sw/host/provisioning/ft_lib/src/lib.rs:83-148]()

### `ft_personalize` for Certificate Generation and Storage

The `ft_personalize` binary is executed during the FT personalization stage. Its main tasks are to generate DICE certificates (UDS, CDI_0, CDI_1), derive ownership keys, and store these certificates and other personalization data in flash info pages.

The `ft_personalize.c` source file contains the logic for this stage, interacting with DIFs, the key manager, HMAC, and KMAC to:
1. Derive DICE keys using the Key Manager.
2. Generate UDS, CDI_0, and CDI_1 certificates supporting both X.509 and CWT formats.
3. Store generated certificates and other data into flash info pages.
4. Set the `MANUF_STATE` and `IMMUTABLE_ROM_EXT_EN` OTP fields, and disable ROM bootstrap [sw/device/silicon_creator/manuf/base/ft_personalize.c:1-1309]().

The host-side `ft_lib` (`run_ft_personalize` function) orchestrates this process, sending `ManufCertgenInputs` and receiving the personalization blob [sw/host/provisioning/ft_lib/src/lib.rs:220-270]().

Sources:
- [sw/device/silicon_creator/manuf/base/ft_personalize.c:1-1309]()
- [sw/host/provisioning/ft_lib/src/lib.rs:220-270]()

### `individualize_sw_cfg` Library Functions

The `individualize_sw_cfg` library (`sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c`) provides core routines for programming and locking software-configurable OTP partitions:
- `manuf_individualize_device_creator_sw_cfg()`: Writes the `CREATOR_SW_CFG` partition.
- `manuf_individualize_device_owner_sw_cfg()`: Writes the `OWNER_SW_CFG` partition.
- `manuf_individualize_device_rot_creator_auth_codesign()`: Writes the `ROT_CREATOR_AUTH_CODESIGN` partition.
- `manuf_individualize_device_rot_creator_auth_state()`: Writes the `ROT_CREATOR_AUTH_STATE` partition.
- `manuf_individualize_device_creator_sw_cfg_lock()`: Locks the `CREATOR_SW_CFG` partition.
- `manuf_individualize_device_owner_sw_cfg_lock()`: Locks the `OWNER_SW_CFG` partition.
- `manuf_individualize_device_field_cfg()`: Writes specific OTP fields.

These functions utilize `otp_img_write()` to iterate through SKU-generated `otp_kv_t` arrays and handle special cases like AST configuration and digest-based locking [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c:37-390]().

Sources:
- [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.c:37-390]()
- [sw/device/silicon_creator/manuf/lib/individualize_sw_cfg.h:1-217]()

### SKU-Specific `provisioning_inputs.bzl` Configurations

The `provisioning_inputs.bzl` file defines SKU-specific configurations driving the build process for manufacturing firmware, containing `EARLGREY_SKUS` and `EARLGREY_OTP_CFGS`.

`EARLGREY_OTP_CFGS` maps SKU identifiers (e.g., "sv00", "em00") to Bazel targets providing OTP constant definitions [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl:14-17]().

`EARLGREY_SKUS` configures options for each variant (e.g., "emulation", "emulation_dice_cwt", "emulation_tpm"), specifying OTP targets, CA data, DICE libraries, extensions, ownership libraries, ROM_EXT, owner firmware binaries, and keys [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl:22-91]().

Sources:
- [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl:14-17]()
- [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl:22-91]()

---

# Page: Provisioning Infrastructure

# Provisioning Infrastructure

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

The Provisioning Infrastructure implements the Factory Test (FT) stage of the OpenTitan manufacturing flow [sw/host/provisioning/orchestrator/README.md:1-70](). This system provisions device-specific secrets, generates DICE attestation certificates, and transitions devices from test states to production mission modes. The infrastructure orchestrates communication between host tools and device firmware to:

- Configure OTP partitions (`HW_CFG`, `OWNER_SW_CFG`, `CREATOR_SW_CFG`, `ROT_CREATOR_AUTH_*`) [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c:169-171]()
- Generate and endorse DICE certificates (`UDS`, `CDI_0`, `CDI_1`) [sw/host/provisioning/ft_lib/src/lib.rs:307-504]()
- Provision attestation key seeds to flash info pages [sw/device/silicon_creator/manuf/base/ft_personalize.c:311-360]()
- Transition devices through lifecycle states (`TEST_UNLOCKED` → `DEV`/`PROD`) [sw/host/provisioning/ft_lib/src/lib.rs:45-81]()
- Write endorsed certificates to flash info pages [sw/device/silicon_creator/manuf/base/ft_personalize.c:311-360]()

For information about the earlier Chip Provisioning (CP) stage, see [Manufacturing Library and OTP Configuration](#5.1). For lifecycle state management details, see [Device Lifecycle Management](#5.3).

Sources: [sw/host/provisioning/orchestrator/README.md:1-70](), [sw/host/provisioning/ft_lib/src/lib.rs:1-665]()

---

## High-Level Provisioning Flow

The following diagram bridges natural language provisioning steps to their concrete code entities (`sram_cp_provision`, `ft_lib::run_sram_ft_individualize`, `ft_personalize.c`, etc.):

```mermaid
graph TB
    subgraph "CPStage[CP Stage]"
        CP_START["RAWState[RAW State]"]
        CP_UNLOCK["test_unlock[test_unlock()]"]
        CP_SRAM["sram_cp_provision[sram_cp_provision.c]"]
        CP_END["TestUnlocked1[TEST_UNLOCKED1]"]
    end
    
    subgraph "FTStage[FT Stage]"
        FT_INDIVID["run_sram_ft_individualize[ft_lib::run_sram_ft_individualize]"]
        FT_EXIT["test_exit[ft_lib::test_exit()]"]
        FT_PERSO["run_ft_personalize[ft_lib::run_ft_personalize]"]
        FT_BOOT["check_slot_b_boot_up[ft_lib::check_slot_b_boot_up]"]
    end
    
    subgraph "IndividualizationDetails[Individualization Details]"
        INDIVID_OTP["ConfigureOtp[Configure OTP Partitions]"]
        INDIVID_FLASH["PatchAst[Patch AST Config Value]"]
    end
    
    subgraph "PersonalizationDetails[Personalization Details]"
        PERSO_SECRETS["ProvisionSecrets[Provision Secrets & Seeds]"]
        PERSO_CERTS["GenerateCerts[otbn_boot_cert_ecc_p256_keygen]"]
        PERSO_ENDORSE["EndorseCerts[parse_and_endorse_x509_cert]"]
        PERSO_WRITE["WriteCerts[write_cert_to_flash_info_page]"]
    end
    
    CP_START --> CP_UNLOCK
    CP_UNLOCK --> CP_SRAM
    CP_SRAM --> CP_END
    
    CP_END --> FT_INDIVID
    FT_INDIVID --> INDIVID_OTP
    FT_INDIVID --> INDIVID_FLASH
    INDIVID_OTP --> FT_EXIT
    INDIVID_FLASH --> FT_EXIT
    
    FT_EXIT --> FT_PERSO
    FT_PERSO --> PERSO_SECRETS
    PERSO_SECRETS --> PERSO_CERTS
    PERSO_CERTS --> PERSO_ENDORSE
    PERSO_ENDORSE --> PERSO_WRITE
    PERSO_WRITE --> FT_BOOT
```

Sources: [sw/host/provisioning/ft/src/main.rs:19-35](), [sw/host/provisioning/orchestrator/src/orchestrator.py:179-196]()

---

## Host-Side Orchestrator Architecture

The orchestrator coordinates the provisioning flow across multiple stages and manages device state via python modules (`orchestrator.py`, `ot_dut.py`, `sku_config.py`, `device_id.py`):

```mermaid
graph TB
    subgraph "OrchestratorEntry[Orchestrator Entry Point]"
        MAIN["orchestrationMain[orchestrator.py::main]"]
        ARGS["ArgumentParser[ArgumentParser CLI Flags]"]
        SKU_CFG["SkuConfigInit[sku_config.py::SkuConfig]"]
        DEVICE_ID["DeviceIdInit[device_id.py::DeviceId]"]
    end
    
    subgraph "OtDutClass[OtDut Class ot_dut.py]"
        DUT_INIT["OtDutInit[OtDut.__init__]"]
        RUN_CP["RunCp[OtDut.run_cp]"]
        RUN_FT["RunFt[OtDut.run_ft]"]
        EXTRACT_JSON["ExtractJson[OtDut._extract_json_data]"]
    end
    
    subgraph "CPStageExec[CP Stage Execution]"
        CP_HOST["CpHostBin[sw/host/provisioning/cp/cp]"]
        CP_DEV["CpDeviceElf[sram_cp_provision.elf]"]
        CP_DATA["ChipProbeData[CHIP_PROBE_DATA]"]
    end
    
    subgraph "FTStageExec[FT Stage Execution]"
        FT_HOST["FtHostBin[sw/host/provisioning/ft/ft_{sku}]"]
        FT_INDIVID["FtIndividElf[sram_ft_individualize.elf]"]
        FT_PERSO["FtPersoBin[ft_personalize binary]"]
        FT_DATA["ProvisioningData[PROVISIONING_DATA]"]
    end
    
    subgraph "DatabaseStorage[Database Storage]"
        DB["SqliteDb[db.py::DB]"]
        DEVICE_RECORD["DeviceRecord[db.DeviceRecord.upsert]"]
    end
    
    MAIN --> ARGS
    ARGS --> SKU_CFG
    ARGS --> DEVICE_ID
    SKU_CFG --> DUT_INIT
    DEVICE_ID --> DUT_INIT
    
    DUT_INIT --> RUN_CP
    RUN_CP --> CP_HOST
    CP_HOST --> CP_DEV
    CP_DEV --> CP_DATA
    CP_DATA --> EXTRACT_JSON
    EXTRACT_JSON --> DEVICE_ID
    
    RUN_CP --> RUN_FT
    RUN_FT --> FT_HOST
    FT_HOST --> FT_INDIVID
    FT_HOST --> FT_PERSO
    FT_PERSO --> FT_DATA
    FT_DATA --> EXTRACT_JSON
    
    RUN_FT --> DEVICE_RECORD
    DEVICE_RECORD --> DB
```

Sources: [sw/host/provisioning/orchestrator/src/orchestrator.py:62-207](), [sw/host/provisioning/orchestrator/src/ot_dut.py:54-196]()

---

## FT Stage Rust Library (ft_lib)

The `ft_lib` crate provides the core FT provisioning functions invoked by the host binary [sw/host/provisioning/ft_lib/src/lib.rs:45-148]().

```mermaid
graph TB
    subgraph "FtLibApi[ft_lib.rs Public API]"
        TEST_UNLOCK["TestUnlock[test_unlock]"]
        RUN_SRAM_FT["RunSramFt[run_sram_ft_individualize]"]
        TEST_EXIT["TestExit[test_exit]"]
        RUN_FT_PERSO["RunFtPerso[run_ft_personalize]"]
        CHECK_BOOT["CheckBoot[check_slot_b_boot_up]"]
    end
    
    subgraph "JtagOps[JTAG Operations]"
        JTAG_CONNECT["JtagConnect[jtag_params.create]"]
        LC_STATE["LcStateRead[jtag.read_lc_ctrl_reg]"]
        LC_TRIGGER["LcTransition[trigger_lc_transition]"]
        SRAM_LOAD["SramLoad[SramProgramParams.load_and_execute]"]
    end
    
    subgraph "SpiConsole[SPI Console Communication]"
        SPI_WAIT["UartConsoleWait[UartConsole::wait_for]"]
        UJSON_SEND["UjsonSend[ManufFtIndividualizeData::send]"]
        UJSON_RECV["UjsonRecv[PersoBlob::recv]"]
    end
    
    subgraph "CertProcessing[Certificate Processing]"
        PROCESS_CERTS["ProvisionCerts[provision_certificates]"]
        GET_OBJ_HDR["GetObjHdr[get_obj_header]"]
        GET_CERT["GetCert[get_cert]"]
        ENDORSE["EndorseCert[parse_and_endorse_x509_cert]"]
        VALIDATE["ValidateCert[validate_cert_chain]"]
    end
    
    TEST_UNLOCK --> JTAG_CONNECT
    TEST_UNLOCK --> LC_STATE
    TEST_UNLOCK --> LC_TRIGGER
    
    RUN_SRAM_FT --> JTAG_CONNECT
    RUN_SRAM_FT --> SRAM_LOAD
    RUN_SRAM_FT --> SPI_WAIT
    RUN_SRAM_FT --> UJSON_SEND
    
    TEST_EXIT --> JTAG_CONNECT
    TEST_EXIT --> LC_TRIGGER
    
    RUN_FT_PERSO --> SPI_WAIT
    RUN_FT_PERSO --> UJSON_SEND
    RUN_FT_PERSO --> UJSON_RECV
    RUN_FT_PERSO --> PROCESS_CERTS
    
    PROCESS_CERTS --> GET_OBJ_HDR
    PROCESS_CERTS --> GET_CERT
    PROCESS_CERTS --> ENDORSE
    PROCESS_CERTS --> VALIDATE
    
    CHECK_BOOT --> SPI_WAIT
```

Sources: [sw/host/provisioning/ft_lib/src/lib.rs:45-148](), [sw/host/provisioning/ft/src/main.rs:109-193]()

---

## Device-Side FT Firmware Components

### SRAM Individualization Program

The `sram_ft_individualize` program configures OTP partitions while running from SRAM [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c:32-171]():

```mermaid
graph TB
    subgraph "SramIndividEntry[sram_ft_individualize.c Entry]"
        TEST_MAIN["TestMain[test_main]"]
        PERIPH_INIT["PeriphInit[peripheral_handles_init]"]
        PROVISION["Provision[provision]"]
    end
    
    subgraph "AstPatch[AST Patching]"
        PATCH_AST["PatchAst[patch_ast_config_value]"]
        READ_FLASH["ReadFlash[nvm_info_field_read]"]
        WRITE_AST["WriteAst[abs_mmio_write32]"]
    end
    
    subgraph "UjsonExchange[UJSON Data Exchange]"
        WAIT_DATA["WaitData[UartConsole::wait_for]"]
        RECV_DATA["RecvData[ujson_deserialize]"]
        GPIO_READY["GpioReady[dif_gpio_write]"]
    end
    
    TEST_MAIN --> PERIPH_INIT
    TEST_MAIN --> PROVISION
    
    PROVISION --> WAIT_DATA
    WAIT_DATA --> GPIO_READY
    GPIO_READY --> RECV_DATA
    
    RECV_DATA --> PATCH_AST
    PATCH_AST --> READ_FLASH
    READ_FLASH --> WRITE_AST
```

Sources: [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c:32-171]()

---

### FT Personalization Firmware

The `ft_personalize` program runs from flash and generates DICE certificates [sw/device/silicon_creator/manuf/base/ft_personalize.c:31-62](). It manages key manager states, invokes OTBN routines for UDS/CDI generation, and exports TBS certificates over ujson to the host [sw/device/silicon_creator/manuf/base/ft_personalize.c:467-591]().

Sources: [sw/device/silicon_creator/manuf/base/ft_personalize.c:31-62]()

---

## UJSON Communication Protocol

Communication between host and device uses UJSON (micro-JSON) over the SPI console interface [sw/device/lib/testing/json/provisioning_data.h:46-153]().

| Structure | Location | Fields |
|-----------|----------|--------|
| `ManufFtIndividualizeData` | [sw/device/lib/testing/json/provisioning_data.h:108-115]() | `ft_device_id[4]` |
| `ManufCertgenInputs` | [sw/device/lib/testing/json/provisioning_data.h:120-132]() | `dice_auth_key_key_id[20]`, `ext_auth_key_key_id[20]`, `blob_version` |
| `PersoBlob` | [sw/device/lib/testing/json/provisioning_data.h:146-153]() | `num_objs`, `next_free`, `body[5120]` |
| `LcTokenHash` | [sw/device/lib/testing/json/provisioning_data.h:101-106]() | `hash[2]` (128-bit) |

Sources: [sw/device/lib/testing/json/provisioning_data.h:46-153](), [sw/host/provisioning/ft_lib/src/lib.rs:118-148]()

---

## Certificate Generation and Endorsement Flow

The certificate generation process involves device-side key generation, host-side endorsement, and verification [sw/host/provisioning/ft_lib/src/lib.rs:307-504]().

```mermaid
sequenceDiagram
    participant Device as Device (ft_personalize)
    participant OTBN as OTBN Boot Services
    participant KeyMgr as Key Manager HW
    participant Host as Host (ft_lib)
    participant CA as Certificate Authority
    
    Device->>OTBN: otbn_boot_app_load()
    Device->>KeyMgr: sc_keymgr_advance_state()
    Device->>OTBN: otbn_boot_cert_ecc_p256_keygen(kDiceKeyUds)
    OTBN-->>Device: UDS public key
    Device->>Device: dice_uds_tbs_cert_build()
    Device->>Device: perso_tlv_push_cert_to_perso_blob("UDS")
    Device->>Host: ujson_serialize_perso_blob_t()
    Host->>CA: parse_and_endorse_x509_cert()
    CA-->>Host: Endorsed certificate
    Host->>Device: PersoBlob::send()
    Device->>Device: write_cert_to_flash_info_page()
```

Sources: [sw/host/provisioning/ft_lib/src/lib.rs:307-504]()

---

## Perso TLV Object Format

Certificates and other data are exchanged using a custom Length-Type-Value (LTV) format [sw/device/silicon_creator/manuf/base/perso_tlv_data.h:34-76]().

```c
typedef enum perso_tlv_object_type {
  kPersoObjectTypeX509Tbs = 0,
  kPersoObjectTypeX509Cert = 1,
  kPersoObjectTypeDevSeed = 2,
  kPersoObjectTypeCwtCert = 3,
  kPersoObjectTypeWasTbsHmac = 4,
  kPersoObjectTypeDeviceId = 5,
  kPersoObjectTypeGenericSeed = 6,
  kPersoObjectTypePersoSha256Hash = 7,
  kPersoObjectTypeBlobVersion = 15,
} perso_tlv_object_type_t;
```

Sources: [sw/device/silicon_creator/manuf/base/perso_tlv_data.h:34-76]()

---

## SKU Configuration System

The provisioning infrastructure supports multiple SKU configurations defined via HJSON and Bazel parameters [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl:14-91]().

| SKU | OTP Config | DICE Format | Additional Certs | Target LC State |
|-----|-----------|-------------|------------------|-----------------|
| `emulation` | emulation | X.509 | None | prod |
| `emulation_dice_cwt` | emulation | CWT | None | prod |
| `emulation_tpm` | emulation | X.509 | TPM EK | prod |

Sources: [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl:14-91](), [sw/host/provisioning/orchestrator/src/sku_config.py:19-137]()

---

## FT Personalization Extension Mechanism

The personalization firmware supports SKU-specific extensions for provisioning additional certificates via extension hooks [sw/device/silicon_creator/manuf/base/ft_personalize.c:50-59]().

Sources: [sw/device/silicon_creator/manuf/base/ft_personalize.c:50-59]()

---

## Database Schema

The provisioning infrastructure maintains a SQLite database (`db.py`) for tracking provisioned devices and recording metadata [sw/host/provisioning/orchestrator/tests/BUILD:22-28]().

Sources: [sw/host/provisioning/orchestrator/tests/BUILD:22-28]()

---

## Testing Infrastructure

End-to-end test scripts under `sw/host/provisioning/orchestrator/tests/` exercise provisioning flows on target FPGA setups (`cw340`) [sw/host/provisioning/orchestrator/tests/BUILD:70-151]().

Sources: [sw/host/provisioning/orchestrator/tests/BUILD:70-151]()

---

## Key File Locations

### Host-Side Components

| Component | Path | Purpose |
|-----------|------|---------|
| Orchestrator | [sw/host/provisioning/orchestrator/src/orchestrator.py]() | Main entry point |
| DUT Interface | [sw/host/provisioning/orchestrator/src/ot_dut.py]() | Device communication |
| FT Library | [sw/host/provisioning/ft_lib/src/lib.rs]() | Core FT functions |
| FT Host Binary | [sw/host/provisioning/ft/src/main.rs]() | FT stage host program |
| SKU Config | [sw/host/provisioning/orchestrator/src/sku_config.py]() | SKU loading |
| Device ID | [sw/host/provisioning/orchestrator/src/device_id.py]() | Device ID computation |

### Device-Side Components

| Component | Path | Purpose |
|-----------|------|---------|
| FT Personalize | [sw/device/silicon_creator/manuf/base/ft_personalize.c]() | Certificate generation |
| FT Individualize | [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c]() | OTP configuration |
| Perso TLV Data | [sw/device/silicon_creator/manuf/base/perso_tlv_data.h]() | LTV object handling |
| UJSON Definitions | [sw/device/lib/testing/json/provisioning_data.h]() | Data structures |

### Configuration Files

| Component | Path | Purpose |
|-----------|------|---------|
| SKU Inputs | [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl]() | Bazel SKU definitions |
| Build Rules | [sw/device/silicon_creator/manuf/base/BUILD]() | FT binary targets |

Sources: [sw/host/provisioning/orchestrator/README.md:1-70](), [sw/device/silicon_creator/manuf/base/provisioning_inputs.bzl:1-103]()

---

# Page: Device Lifecycle Management

# Device Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/kmac_app_agent/kmac_app_if.sv](hw/dv/sv/kmac_app_agent/kmac_app_if.sv)
- [hw/ip/lc_ctrl/data/lc_ctrl.hjson](hw/ip/lc_ctrl/data/lc_ctrl.hjson)
- [hw/ip/lc_ctrl/doc/interfaces.md](hw/ip/lc_ctrl/doc/interfaces.md)
- [hw/ip/lc_ctrl/doc/lc_ctrl_function_signals_table.md](hw/ip/lc_ctrl/doc/lc_ctrl_function_signals_table.md)
- [hw/ip/lc_ctrl/doc/registers.md](hw/ip/lc_ctrl/doc/registers.md)
- [hw/ip/lc_ctrl/doc/theory_of_operation.md](hw/ip/lc_ctrl/doc/theory_of_operation.md)
- [hw/ip/lc_ctrl/dv/env/lc_ctrl_env_pkg.sv](hw/ip/lc_ctrl/dv/env/lc_ctrl_env_pkg.sv)
- [hw/ip/lc_ctrl/dv/env/lc_ctrl_if.sv](hw/ip/lc_ctrl/dv/env/lc_ctrl_if.sv)
- [hw/ip/lc_ctrl/dv/lc_ctrl_sim.core](hw/ip/lc_ctrl/dv/lc_ctrl_sim.core)
- [hw/ip/lc_ctrl/dv/sva/lc_ctrl_bind.sv](hw/ip/lc_ctrl/dv/sva/lc_ctrl_bind.sv)
- [hw/ip/lc_ctrl/dv/tb.sv](hw/ip/lc_ctrl/dv/tb.sv)
- [hw/ip/lc_ctrl/rtl/lc_ctrl.sv](hw/ip/lc_ctrl/rtl/lc_ctrl.sv)
- [hw/ip/lc_ctrl/rtl/lc_ctrl_fsm.sv](hw/ip/lc_ctrl/rtl/lc_ctrl_fsm.sv)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg](hw/ip_templates/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_dai_fsm.svg](hw/ip_templates/otp_ctrl/doc/otp_ctrl_dai_fsm.svg)
- [hw/ip_templates/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg](hw/ip_templates/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg)
- [hw/ip_templates/otp_ctrl/doc/programmers_guide.md](hw/ip_templates/otp_ctrl/doc/programmers_guide.md)
- [hw/ip_templates/otp_ctrl/doc/theory_of_operation.md](hw/ip_templates/otp_ctrl/doc/theory_of_operation.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_dai_fsm.svg](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_dai_fsm.svg)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/otp_ctrl_unbuf_part_fsm.svg)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/programmers_guide.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/programmers_guide.md)
- [hw/top_darjeeling/ip_autogen/otp_ctrl/doc/theory_of_operation.md](hw/top_darjeeling/ip_autogen/otp_ctrl/doc/theory_of_operation.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/otp_ctrl_buf_part_fsm.svg)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/programmers_guide.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/programmers_guide.md)
- [hw/top_earlgrey/ip_autogen/otp_ctrl/doc/theory_of_operation.md](hw/top_earlgrey/ip_autogen/otp_ctrl/doc/theory_of_operation.md)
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

This document describes the device lifecycle states in OpenTitan and the mechanisms for transitioning between them. The lifecycle controller enforces a progressive security model where devices move from manufacturing states (with test access) to mission modes (with restricted access). This page covers:

- Lifecycle state definitions (`TEST_LOCKED`, `TEST_UNLOCKED`, `DEV`, `PROD`, `PROD_END`, `RMA`) and their security properties
- State transition mechanisms using JTAG and token-based validation
- Parameterization via `target_mission_mode_lc_state` and handling of RMA unlock tokens
- Gating of debug and provisioning capabilities by lifecycle state
- Code architecture for lifecycle control on host and device

For details on OTP configuration during manufacturing, see [Manufacturing Library and OTP Configuration](#5.1). For the provisioning infrastructure that orchestrates these transitions, see [Provisioning Infrastructure](#5.2).

Sources: [sw/host/provisioning/ft/src/main.rs:79-82](), [sw/host/provisioning/ft_lib/src/lib.rs:150-155]()

## Lifecycle States Overview

OpenTitan devices progress through a series of lifecycle states that control access to debug features, ROM execution, and other security-critical functions. Each state is encoded redundantly in OTP to prevent glitches from causing unauthorized transitions.

### State Categories

| State Category | States | Purpose | Security Level |
|---------------|--------|---------|----------------|
| **Virgin** | RAW | Initial state after fabrication | No security |
| **Test Locked** | TEST_LOCKED0-6 | Intermediate manufacturing states requiring unlock | Partial restrictions |
| **Test Unlocked** | TEST_UNLOCKED0-7 | Manufacturing states with debug access | Test access enabled |
| **Mission Mode** | DEV, PROD, PROD_END | Operational states for deployed devices | Production security |
| **Return** | RMA | Service and return path | Controlled debug access |
| **Scrap** | SCRAP | Permanently disabled | Fully locked |

Sources: [sw/device/silicon_creator/manuf/base/BUILD:1-62]()

### State Characteristics

```mermaid
graph TB
    RAW["RAW"]
    TL["TEST_LOCKED*"]
    TU["TEST_UNLOCKED*"]
    DEV["DEV"]
    PROD["PROD / PROD_END"]
    RMA["RMA"]
    SCRAP["SCRAP"]
    
    RAW -->|"RAW_UNLOCK"| TL
    TL -->|"TEST_UNLOCK"| TU
    TU -->|"TEST_EXIT"| DEV
    TU -->|"TEST_EXIT"| PROD
    DEV -->|"RMA_UNLOCK"| RMA
    PROD -->|"RMA_UNLOCK"| RMA
    
    RAW -.->|"SCRAP"| SCRAP
    TL -.->|"SCRAP"| SCRAP
    TU -.->|"SCRAP"| SCRAP
    DEV -.->|"SCRAP"| SCRAP
    PROD -.->|"SCRAP"| SCRAP
    RMA -.->|"SCRAP"| SCRAP
```

**Lifecycle State Transition Diagram**

Sources: [sw/host/provisioning/ft_lib/src/lib.rs:45-81](), [sw/host/provisioning/ft_lib/src/lib.rs:150-176]()

### TEST_LOCKED vs TEST_UNLOCKED States

The lifecycle controller provides multiple `TEST_LOCKED` and `TEST_UNLOCKED` states to support multi-stage manufacturing flows:

- **TEST_LOCKED states**: Used as intermediate checkpoints in manufacturing. Device requires a test unlock token to proceed. ROM execution may be disabled.
- **TEST_UNLOCKED states**: Allow full debug access via JTAG. SRAM execution and flash programming are enabled. DFT (Design For Test) features are available.

The numeric suffix (0-7 for UNLOCKED, 0-6 for LOCKED) allows manufacturers to implement multiple sub-stages with different test operations at each stage.

Sources: [sw/device/silicon_creator/manuf/base/BUILD:25-44]()

## State Transition Mechanisms and Tokens

### Transition Tokens

Lifecycle transitions are authorized using 128-bit tokens that are hashed and compared against values stored in OTP:

| Token Type | Hash Function | OTP Partition | Purpose |
|-----------|---------------|---------------|---------|
| RAW_UNLOCK | cSHAKE128 | SECRET0 | RAW → TEST_UNLOCKED0 |
| TEST_UNLOCK | cSHAKE128 | SECRET0 | TEST_LOCKED → TEST_UNLOCKED |
| TEST_EXIT | cSHAKE128 | SECRET0 | TEST_UNLOCKED → DEV/PROD |
| RMA_UNLOCK | cSHAKE128 | SECRET2 | DEV/PROD → RMA |

Token hashes are provisioned during manufacturing and stored in write-once OTP memory. The raw tokens are never stored on the device.

Sources: [sw/device/lib/testing/json/provisioning_data.h:46-56](), [sw/host/provisioning/ft_lib/src/lib.rs:45-81]()

### RMA Unlock Token Handling

During the FT stage, host-side provisioning (`ft/main.rs`) generates or receives the `rma_unlock_token`, encrypts it using an RSA token encryption public key (`token_encrypt_key_der_file`), and encodes it into the provisioning response structure (`PersonalizeResponse.rma_unlock_token`). This ensures that deployed devices can later be returned to RMA mode securely under authorized supervision.

Sources: [sw/host/provisioning/ft/src/main.rs:173-183]()

### Target Mission Mode Lifecycle State (`target_mission_mode_lc_state`)

When executing individualization and test exit (`test_exit`), the target operational mission mode state is parameterized via `target_mission_mode_lc_state` (parsed as a `DifLcCtrlState`) [sw/host/provisioning/ft/src/main.rs:79-82](). This parameter dictates whether the device exits test unlock into `DEV`, `PROD`, or `PROD_END`.

Sources: [sw/host/provisioning/ft/src/main.rs:79-82](), [sw/host/provisioning/ft_lib/src/lib.rs:150-176]()

### JTAG Control Interface

Lifecycle transitions are initiated via the LC TAP (Lifecycle Test Access Port), separate from the RISC-V TAP used for CPU debugging:

```mermaid
graph LR
    subgraph "Host Tools"
        OTT["opentitantool"]
        OPENOCD["OpenOCD"]
    end
    
    subgraph "Transport"
        JTAG_IF["JTAG Interface"]
    end
    
    subgraph "Device TAPs"
        LC_TAP["LcTap"]
        RISCV_TAP["RiscvTap"]
    end
    
    subgraph "Pinmux"
        PINMUX["PINMUX_TAP_*"]
    end
    
    OTT --> JTAG_IF
    OPENOCD --> JTAG_IF
    JTAG_IF --> PINMUX
    PINMUX -->|"Strap config"| LC_TAP
    PINMUX -->|"Strap config"| RISCV_TAP
    
    LC_TAP --> LC_CTRL["lc_ctrl"]
    RISCV_TAP --> IBEX["Ibex CPU"]
```

**JTAG Interface Architecture for Lifecycle Control**

TAP selection is controlled via strapping pins during reset (`PINMUX_TAP_LC` and `PINMUX_TAP_RISCV`).

Sources: [sw/host/provisioning/ft_lib/src/lib.rs:50-79](), [sw/host/provisioning/ft_lib/src/lib.rs:141-147]()

## Gating of Debug and Provisioning by Lifecycle

The lifecycle controller gates various hardware features, interfaces, and provisioning capabilities based on the current state:

- **CP Provisioning**: Restricted to `TEST_UNLOCKED0` where foundational secrets are programmed via SRAM programs like `sram_cp_provision.c` [sw/device/silicon_creator/manuf/base/BUILD:46-82]().
- **FT Individualization**: Operates in `TEST_UNLOCKED1-7` via `sram_ft_individualize.c` to program OTP configuration partitions (`CreatorSwCfg`, `OwnerSwCfg`, etc.) [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c:169-171]().
- **ROM Execution**: Gated off in `RAW`, `TEST_LOCKED*`, and `TEST_UNLOCKED*` states to prevent unauthorized flash boot until `test_exit` transitions the device to a mission mode (`DEV`, `PROD`, `PROD_END`) or individualization completes.
- **Debug and DFT**: Fully enabled in test unlocked states, restricted in mission modes (`PROD` disables CPU JTAG), and selectively re-enabled in `RMA`.

Sources: [sw/device/silicon_creator/manuf/base/BUILD:46-183](), [sw/host/provisioning/ft_lib/src/lib.rs:150-176]()

## Manufacturing Flow Lifecycle Progression

### CP Stage (Chip Provisioning)

The CP stage handles initial device provisioning in `TEST_UNLOCKED0`:

```mermaid
graph TB
    RAW["RAW state"] --> UNLOCK["test_unlock() -> TEST_UNLOCKED0"]
    UNLOCK --> SRAM["Load sram_cp_provision"]
    SRAM --> PROV["Program SECRET0 & wafer secret"]
    PROV --> LOCK["Transition to TEST_LOCKED0"]
```

**CP Stage Lifecycle Flow**

Sources: [sw/device/silicon_creator/manuf/base/BUILD:46-82](), [sw/host/provisioning/ft_lib/src/lib.rs:45-81]()

### FT Stage (Factory Test)

The FT stage handles individualization and personalization:

```mermaid
graph TB
    CHECK["Check LC State"] -->|TEST_LOCKED| UNLOCK["test_unlock() -> TEST_UNLOCKED*"]
    CHECK -->|TEST_UNLOCKED| INDIV["sram_ft_individualize"]
    UNLOCK --> INDIV
    INDIV --> EXIT["test_exit(target_mission_mode_lc_state)"]
    EXIT --> PERSO["ft_personalize (DEV/PROD)"]
```

**FT Stage Lifecycle Flow**

Sources: [sw/host/provisioning/ft_lib/src/lib.rs:84-176](), [sw/device/silicon_creator/manuf/base/ft_personalize.c:1-60]()

## Code Architecture for Lifecycle Management

### Host-Side Lifecycle Control

```mermaid
graph TB
    subgraph "Orchestration"
        ORCH["orchestrator.py"]
        MAIN["ft/main.rs"]
    end
    
    subgraph "Libraries"
        FTLIB["ft_lib/lib.rs"]
        LC_TRANS["test_utils/lc_transition.rs"]
    end
    
    ORCH --> MAIN
    MAIN --> FTLIB
    FTLIB --> LC_TRANS
```

**Host-Side Lifecycle Control Architecture**

Key functions:
- `test_unlock()`: Unlocks device from `TEST_LOCKED` to `TEST_UNLOCKED`. [sw/host/provisioning/ft_lib/src/lib.rs:45-81]()
- `test_exit()`: Transitions device from `TEST_UNLOCKED` to `target_mission_mode_lc_state`. [sw/host/provisioning/ft_lib/src/lib.rs:150-176]()
- `run_sram_ft_individualize()`: Executes SRAM individualization programs. [sw/host/provisioning/ft_lib/src/lib.rs:84-148]()

Sources: [sw/host/provisioning/ft_lib/src/lib.rs:45-176](), [sw/host/provisioning/orchestrator/src/orchestrator.py:179-196]()

### Device-Side Lifecycle Programs

Device programs check lifecycle states and ensure appropriate execution barriers:
- `sram_cp_provision.c`: Executed in `TEST_UNLOCKED0` during CP. [sw/device/silicon_creator/manuf/base/BUILD:46-82]()
- `sram_ft_individualize.c`: Executed in `TEST_UNLOCKED*` during FT. [sw/device/silicon_creator/manuf/base/sram_ft_individualize.c:169-171]()
- `ft_personalize.c`: Executed in mission mode (`DEV`, `PROD`) for certificate generation and DICE key derivation. [sw/device/silicon_creator/manuf/base/ft_personalize.c:1-70]()

Sources: [sw/device/silicon_creator/manuf/base/BUILD:46-183](), [sw/device/silicon_creator/manuf/base/ft_personalize.c:1-70]()

## Summary of Security Properties by State

| Feature | RAW | TEST_LOCKED | TEST_UNLOCKED | DEV | PROD | PROD_END | RMA | SCRAP |
|---------|-----|-------------|---------------|-----|------|----------|-----|-------|
| CPU JTAG | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ |
| LC TAP | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ |
| ROM Execution | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ | ✗ |
| SRAM Execution | ✓ | ✓ | ✓ | † | ✗ | ✗ | † | ✗ |
| Flash Bootstrap | ✗ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ |
| OTP Programming | ✓ | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ |

† Limited by `HW_CFG1.EN_SRAM_IFETCH` configuration.

Sources: [sw/host/provisioning/ft_lib/src/lib.rs:150-176](), [sw/device/silicon_creator/manuf/base/ft_personalize.c:40-70]()

---

# Page: Host Tools and Infrastructure

# Host Tools and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [doc/contributing/style_guides/c_cpp_coding_style.md](doc/contributing/style_guides/c_cpp_coding_style.md)
- [hw/bitstream/universal/BUILD](hw/bitstream/universal/BUILD)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv)
- [rules/host.bzl](rules/host.bzl)
- [rules/rv.bzl](rules/rv.bzl)
- [sw/host/hsmtool/BUILD](sw/host/hsmtool/BUILD)
- [sw/host/opentitanlib/BUILD](sw/host/opentitanlib/BUILD)
- [sw/host/opentitanlib/reexport.rs](sw/host/opentitanlib/reexport.rs)
- [sw/host/opentitanlib/src/app/config/mod.rs](sw/host/opentitanlib/src/app/config/mod.rs)
- [sw/host/opentitanlib/src/app/config/structs.rs](sw/host/opentitanlib/src/app/config/structs.rs)
- [sw/host/opentitanlib/src/app/mod.rs](sw/host/opentitanlib/src/app/mod.rs)
- [sw/host/opentitanlib/src/backend/mod.rs](sw/host/opentitanlib/src/backend/mod.rs)
- [sw/host/opentitanlib/src/io/fpga_backdoor.rs](sw/host/opentitanlib/src/io/fpga_backdoor.rs)
- [sw/host/opentitanlib/src/io/usb/desc.rs](sw/host/opentitanlib/src/io/usb/desc.rs)
- [sw/host/opentitanlib/src/io/usb/mod.rs](sw/host/opentitanlib/src/io/usb/mod.rs)
- [sw/host/opentitanlib/src/rescue/usbdfu.rs](sw/host/opentitanlib/src/rescue/usbdfu.rs)
- [sw/host/opentitanlib/src/test_utils/fpga_backdoor.rs](sw/host/opentitanlib/src/test_utils/fpga_backdoor.rs)
- [sw/host/opentitanlib/src/transport/common/usb.rs](sw/host/opentitanlib/src/transport/common/usb.rs)
- [sw/host/opentitanlib/src/transport/errors.rs](sw/host/opentitanlib/src/transport/errors.rs)
- [sw/host/opentitanlib/src/transport/mod.rs](sw/host/opentitanlib/src/transport/mod.rs)
- [sw/host/opentitanlib/src/util/fs.rs](sw/host/opentitanlib/src/util/fs.rs)
- [sw/host/opentitanlib/src/util/mod.rs](sw/host/opentitanlib/src/util/mod.rs)
- [sw/host/opentitanlib/src/util/regex.rs](sw/host/opentitanlib/src/util/regex.rs)
- [sw/host/opentitantool/src/command/fpga_backdoor.rs](sw/host/opentitantool/src/command/fpga_backdoor.rs)
- [sw/host/opentitantool/src/command/transport.rs](sw/host/opentitantool/src/command/transport.rs)
- [sw/host/ot_transports/chipwhisperer/config/opentitan_cw340.json5](sw/host/ot_transports/chipwhisperer/config/opentitan_cw340.json5)
- [sw/host/ot_transports/chipwhisperer/src/board.rs](sw/host/ot_transports/chipwhisperer/src/board.rs)
- [sw/host/ot_transports/chipwhisperer/src/lib.rs](sw/host/ot_transports/chipwhisperer/src/lib.rs)
- [sw/host/ot_transports/chipwhisperer/src/usb.rs](sw/host/ot_transports/chipwhisperer/src/usb.rs)
- [sw/host/ot_transports/dediprog/BUILD](sw/host/ot_transports/dediprog/BUILD)
- [sw/host/ot_transports/dediprog/config/dediprog.json5](sw/host/ot_transports/dediprog/config/dediprog.json5)
- [sw/host/ot_transports/dediprog/src/gpio.rs](sw/host/ot_transports/dediprog/src/gpio.rs)
- [sw/host/ot_transports/dediprog/src/lib.rs](sw/host/ot_transports/dediprog/src/lib.rs)
- [sw/host/ot_transports/ftdi/BUILD](sw/host/ot_transports/ftdi/BUILD)
- [sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5](sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5)
- [sw/host/ot_transports/ftdi/src/chip.rs](sw/host/ot_transports/ftdi/src/chip.rs)
- [sw/host/ot_transports/ftdi/src/gpio.rs](sw/host/ot_transports/ftdi/src/gpio.rs)
- [sw/host/ot_transports/ftdi/src/lib.rs](sw/host/ot_transports/ftdi/src/lib.rs)
- [sw/host/ot_transports/hyperdebug/config/hyperdebug_chipwhisperer.json5](sw/host/ot_transports/hyperdebug/config/hyperdebug_chipwhisperer.json5)
- [sw/host/ot_transports/hyperdebug/config/hyperdebug_cw340.json5](sw/host/ot_transports/hyperdebug/config/hyperdebug_cw340.json5)
- [sw/host/ot_transports/hyperdebug/config/hyperdebug_teacup.json5](sw/host/ot_transports/hyperdebug/config/hyperdebug_teacup.json5)
- [sw/host/ot_transports/hyperdebug/src/dfu.rs](sw/host/ot_transports/hyperdebug/src/dfu.rs)
- [sw/host/ot_transports/hyperdebug/src/gpio.rs](sw/host/ot_transports/hyperdebug/src/gpio.rs)
- [sw/host/ot_transports/hyperdebug/src/i2c.rs](sw/host/ot_transports/hyperdebug/src/i2c.rs)
- [sw/host/ot_transports/hyperdebug/src/lib.rs](sw/host/ot_transports/hyperdebug/src/lib.rs)
- [sw/host/ot_transports/hyperdebug/src/spi.rs](sw/host/ot_transports/hyperdebug/src/spi.rs)
- [sw/host/ot_transports/verilator/BUILD](sw/host/ot_transports/verilator/BUILD)
- [sw/host/ot_transports/verilator/config/opentitan_verilator.json5](sw/host/ot_transports/verilator/config/opentitan_verilator.json5)
- [sw/host/ot_transports/verilator/src/gpio.rs](sw/host/ot_transports/verilator/src/gpio.rs)
- [sw/host/ot_transports/verilator/src/lib.rs](sw/host/ot_transports/verilator/src/lib.rs)
- [sw/host/ot_transports/verilator/src/subprocess.rs](sw/host/ot_transports/verilator/src/subprocess.rs)
- [sw/host/ot_transports/verilator/src/transport.rs](sw/host/ot_transports/verilator/src/transport.rs)
- [third_party/cc/patches/BUILD](third_party/cc/patches/BUILD)
- [third_party/cc/patches/remove_gold.patch](third_party/cc/patches/remove_gold.patch)
- [third_party/rust/Cargo.lock](third_party/rust/Cargo.lock)
- [third_party/rust/Cargo.toml](third_party/rust/Cargo.toml)
- [toolchain/README.md](toolchain/README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the host-side tools, libraries, and transport layers used to interact with OpenTitan devices across simulation, FPGA, and silicon targets. The host infrastructure enables automated testing, firmware flashing, console logging, JTAG debugging, and provisioning.

As a parent page, this section introduces the primary host subsystems and links to detailed child pages:
- **[OpenTitan Library (opentitanlib)](#6.1)**: Core abstractions, transport capability models, configuration parsing, image handling, and RPC utilities [sw/host/opentitanlib/BUILD:55-207]().
- **[Transport Layer and Hardware Backends](#6.2)**: Concrete hardware drivers for HyperDebug, ChipWhisperer, FTDI, DediProg, and Verilator simulation [sw/host/ot_transports/hyperdebug/src/lib.rs:57-69]().
- **[Rust-based Host Tests and opentitantool](#6.3)**: CLI command dispatchers and host test executables integrated via Bazel `opentitan_test` rules [sw/host/opentitantool/src/command/fpga_backdoor.rs:23-39]().

```mermaid
graph TB
    subgraph "HostInfrastructure"
        CLI["opentitantool<br/>sw/host/opentitantool"]
        LIB["opentitanlib<br/>sw/host/opentitanlib"]
        TRANSPORTS["Transport Backends<br/>sw/host/ot_transports"]
    end

    CLI --> LIB
    LIB --> TRANSPORTS
```
Sources: [sw/host/opentitanlib/BUILD:55-207](), [sw/host/opentitantool/src/command/fpga_backdoor.rs:23-39]()

---

## 6.1 OpenTitan Library (`opentitanlib`)

The `opentitanlib` crate (`sw/host/opentitanlib`) serves as the foundational host library for OpenTitan interactions. It defines the central `Transport` trait and capability system (`Capability`), allowing upper-level applications to query and request features like UART, SPI, I2C, GPIO, and JTAG [sw/host/opentitanlib/src/transport/mod.rs:28-101](). 

Configuration management is driven by JSON5 files processed via `TransportWrapperBuilder`, mapping logical pin aliases and strappings to physical hardware interfaces [sw/host/opentitanlib/src/app/mod.rs:203-251](). For comprehensive details on `opentitanlib`, backend registration via `define_interface!`, image/manifest handling, and test utilities, see [OpenTitan Library (opentitanlib)](#6.1).

```mermaid
graph LR
    subgraph "opentitanlib::app"
        TW["TransportWrapper<br/>sw/host/opentitanlib/src/app/mod.rs"]
        CFG["config::*<br/>JSON5 Parser"]
    end
    subgraph "opentitanlib::transport"
        TR["Transport Trait<br/>sw/host/opentitanlib/src/transport/mod.rs"]
        CAP["Capability Flags<br/>sw/host/opentitanlib/src/transport/mod.rs"]
    end

    TW --> CFG
    TW --> TR
    TR --> CAP
```
Sources: [sw/host/opentitanlib/src/app/mod.rs:203-251](), [sw/host/opentitanlib/src/transport/mod.rs:28-101]()

---

## 6.2 Transport Layer and Hardware Backends

Concrete transport implementations bridge host software to physical or simulated targets. Supported backends include HyperDebug (STM32 Nucleo-based multi-interface board), ChipWhisperer (CW310/CW340 FPGA platforms), FTDI (FT4232HQ USB-to-serial/MPSSE bridges), DediProg (SPI flash programmers), and Verilator (Unix domain socket/FIFO simulation) [sw/host/ot_transports/hyperdebug/src/lib.rs:57-69]().

These backends implement interface traits for GPIO manipulation, SPI transactions, UART logging, and OpenOCD-integrated JTAG debugging [sw/host/opentitanlib/src/transport/mod.rs:109-145](). For detailed architecture, USB endpoint discovery, and bitbanging encoders, see [Transport Layer and Hardware Backends](#6.2).

```mermaid
graph TB
    subgraph "ot_transports"
        HD["Hyperdebug<br/>sw/host/ot_transports/hyperdebug"]
        CW["ChipWhisperer<br/>sw/host/ot_transports/chipwhisperer"]
        FTDI["Ftdi<br/>sw/host/ot_transports/ftdi"]
        VERI["Verilator<br/>sw/host/ot_transports/verilator"]
    end

    subgraph "opentitanlib::io"
        UART["Uart Trait"]
        SPI["Target Trait"]
        GPIO["GpioPin Trait"]
        JTAG["JtagChain Trait"]
    end

    HD --> UART
    HD --> SPI
    HD --> GPIO
    HD --> JTAG
    CW --> SPI
    CW --> GPIO
    FTDI --> SPI
    VERI --> UART
```
Sources: [sw/host/ot_transports/hyperdebug/src/lib.rs:57-69](), [sw/host/opentitanlib/src/transport/mod.rs:109-145]()

---

## 6.3 Rust-based Host Tests and `opentitantool`

The `opentitantool` utility provides command-line interfaces for image generation, transport management, console monitoring, rescue operations, and ownership transfers [sw/host/opentitantool/src/command/fpga_backdoor.rs:23-39](). 

In addition to the CLI, host-side test executables are written in Rust to execute chip-level integration tests (such as validating `rv_dm`, `uart`, `flash_ctrl`, and attestation flows) via Bazel `opentitan_test` rules. For detailed command listings, subcommand dispatch patterns, and test integration frameworks, see [Rust-based Host Tests and opentitantool](#6.3).

```mermaid
graph TB
    subgraph "opentitantool"
        CMD_DISPATCH["CommandDispatch Trait<br/>sw/host/opentitanlib/src/app/command.rs"]
        BKDR_CMD["InternalBackdoorCommand<br/>sw/host/opentitantool/src/command/fpga_backdoor.rs"]
    end

    subgraph "Host Tests"
        TEST_EXEC["Rust Host Test Binaries"]
        BAZEL_RULE["opentitan_test Bazel Macro"]
    end

    BKDR_CMD --> CMD_DISPATCH
    BAZEL_RULE --> TEST_EXEC
```
Sources: [sw/host/opentitantool/src/command/fpga_backdoor.rs:23-39](), [sw/host/opentitanlib/src/app/command.rs]()

---

# Page: OpenTitan Library (opentitanlib)

# OpenTitan Library (opentitanlib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [doc/contributing/style_guides/c_cpp_coding_style.md](doc/contributing/style_guides/c_cpp_coding_style.md)
- [hw/bitstream/universal/BUILD](hw/bitstream/universal/BUILD)
- [hw/top_darjeeling/BUILD](hw/top_darjeeling/BUILD)
- [hw/top_darjeeling/dv/verilator/BUILD](hw/top_darjeeling/dv/verilator/BUILD)
- [hw/top_darjeeling/dv/verilator/chip_sim_tb.cc](hw/top_darjeeling/dv/verilator/chip_sim_tb.cc)
- [hw/top_darjeeling/sw/BUILD](hw/top_darjeeling/sw/BUILD)
- [hw/top_darjeeling/sw/dt/BUILD](hw/top_darjeeling/sw/dt/BUILD)
- [hw/top_darjeeling/sw/dt/sim_dv.c](hw/top_darjeeling/sw/dt/sim_dv.c)
- [hw/top_earlgrey/BUILD](hw/top_earlgrey/BUILD)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv)
- [rules/host.bzl](rules/host.bzl)
- [rules/manifest.bzl](rules/manifest.bzl)
- [rules/opentitan/cc.bzl](rules/opentitan/cc.bzl)
- [rules/opentitan/exec_env.bzl](rules/opentitan/exec_env.bzl)
- [rules/opentitan/fpga.bzl](rules/opentitan/fpga.bzl)
- [rules/opentitan/legacy.bzl](rules/opentitan/legacy.bzl)
- [rules/opentitan/silicon.bzl](rules/opentitan/silicon.bzl)
- [rules/opentitan/sim_dv.bzl](rules/opentitan/sim_dv.bzl)
- [rules/opentitan/sim_verilator.bzl](rules/opentitan/sim_verilator.bzl)
- [rules/opentitan/transform.bzl](rules/opentitan/transform.bzl)
- [rules/rv.bzl](rules/rv.bzl)
- [sw/device/silicon_creator/lib/manifest.h](sw/device/silicon_creator/lib/manifest.h)
- [sw/device/silicon_creator/rom/e2e/BUILD](sw/device/silicon_creator/rom/e2e/BUILD)
- [sw/device/silicon_creator/rom/e2e/presigned_images/BUILD](sw/device/silicon_creator/rom/e2e/presigned_images/BUILD)
- [sw/device/tests/spi_device_ottf_console_test.c](sw/device/tests/spi_device_ottf_console_test.c)
- [sw/device/tests/uart_baud_rate_test.c](sw/device/tests/uart_baud_rate_test.c)
- [sw/device/tests/uart_loopback_test.c](sw/device/tests/uart_loopback_test.c)
- [sw/host/hsmtool/BUILD](sw/host/hsmtool/BUILD)
- [sw/host/opentitanlib/BUILD](sw/host/opentitanlib/BUILD)
- [sw/host/opentitanlib/reexport.rs](sw/host/opentitanlib/reexport.rs)
- [sw/host/opentitanlib/src/app/config/mod.rs](sw/host/opentitanlib/src/app/config/mod.rs)
- [sw/host/opentitanlib/src/backend/mod.rs](sw/host/opentitanlib/src/backend/mod.rs)
- [sw/host/opentitanlib/src/bootstrap/legacy_rescue.rs](sw/host/opentitanlib/src/bootstrap/legacy_rescue.rs)
- [sw/host/opentitanlib/src/image/image.rs](sw/host/opentitanlib/src/image/image.rs)
- [sw/host/opentitanlib/src/image/manifest.rs](sw/host/opentitanlib/src/image/manifest.rs)
- [sw/host/opentitanlib/src/image/manifest_def.rs](sw/host/opentitanlib/src/image/manifest_def.rs)
- [sw/host/opentitanlib/src/image/manifest_ext.rs](sw/host/opentitanlib/src/image/manifest_ext.rs)
- [sw/host/opentitanlib/src/io/console.rs](sw/host/opentitanlib/src/io/console.rs)
- [sw/host/opentitanlib/src/io/console/buf.rs](sw/host/opentitanlib/src/io/console/buf.rs)
- [sw/host/opentitanlib/src/io/console/coverage.rs](sw/host/opentitanlib/src/io/console/coverage.rs)
- [sw/host/opentitanlib/src/io/console/coverage_test.rs](sw/host/opentitanlib/src/io/console/coverage_test.rs)
- [sw/host/opentitanlib/src/io/console/ext.rs](sw/host/opentitanlib/src/io/console/ext.rs)
- [sw/host/opentitanlib/src/io/console/logged.rs](sw/host/opentitanlib/src/io/console/logged.rs)
- [sw/host/opentitanlib/src/io/middleware.rs](sw/host/opentitanlib/src/io/middleware.rs)
- [sw/host/opentitanlib/src/io/mod.rs](sw/host/opentitanlib/src/io/mod.rs)
- [sw/host/opentitanlib/src/io/uart/flow.rs](sw/host/opentitanlib/src/io/uart/flow.rs)
- [sw/host/opentitanlib/src/io/uart/mod.rs](sw/host/opentitanlib/src/io/uart/mod.rs)
- [sw/host/opentitanlib/src/io/uart/serial.rs](sw/host/opentitanlib/src/io/uart/serial.rs)
- [sw/host/opentitanlib/src/test_utils/rpc.rs](sw/host/opentitanlib/src/test_utils/rpc.rs)
- [sw/host/opentitanlib/src/transport/mod.rs](sw/host/opentitanlib/src/transport/mod.rs)
- [sw/host/opentitanlib/src/uart/console.rs](sw/host/opentitanlib/src/uart/console.rs)
- [sw/host/opentitanlib/src/util/file.rs](sw/host/opentitanlib/src/util/file.rs)
- [sw/host/opentitanlib/src/util/fs.rs](sw/host/opentitanlib/src/util/fs.rs)
- [sw/host/opentitanlib/src/util/mod.rs](sw/host/opentitanlib/src/util/mod.rs)
- [sw/host/opentitanlib/src/util/regex.rs](sw/host/opentitanlib/src/util/regex.rs)
- [sw/host/opentitanlib/testdata/image/manifest.hjson](sw/host/opentitanlib/testdata/image/manifest.hjson)
- [sw/host/opentitanlib/testdata/image/manifest_ext.hjson](sw/host/opentitanlib/testdata/image/manifest_ext.hjson)
- [sw/host/opentitanlib/testdata/image/manifest_missing.hjson](sw/host/opentitanlib/testdata/image/manifest_missing.hjson)
- [sw/host/opentitantool/src/command/bootstrap.rs](sw/host/opentitantool/src/command/bootstrap.rs)
- [sw/host/opentitantool/src/command/console.rs](sw/host/opentitantool/src/command/console.rs)
- [sw/host/opentitantool/src/command/fpga.rs](sw/host/opentitantool/src/command/fpga.rs)
- [sw/host/opentitantool/src/command/image.rs](sw/host/opentitantool/src/command/image.rs)
- [sw/host/opentitantool/src/command/transport.rs](sw/host/opentitantool/src/command/transport.rs)
- [sw/host/ot_transports/dediprog/BUILD](sw/host/ot_transports/dediprog/BUILD)
- [sw/host/ot_transports/dediprog/config/dediprog.json5](sw/host/ot_transports/dediprog/config/dediprog.json5)
- [sw/host/ot_transports/dediprog/src/gpio.rs](sw/host/ot_transports/dediprog/src/gpio.rs)
- [sw/host/ot_transports/ftdi/BUILD](sw/host/ot_transports/ftdi/BUILD)
- [sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5](sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5)
- [sw/host/ot_transports/ftdi/src/chip.rs](sw/host/ot_transports/ftdi/src/chip.rs)
- [sw/host/ot_transports/ftdi/src/gpio.rs](sw/host/ot_transports/ftdi/src/gpio.rs)
- [sw/host/ot_transports/ftdi/src/lib.rs](sw/host/ot_transports/ftdi/src/lib.rs)
- [sw/host/ot_transports/hyperdebug/src/uart.rs](sw/host/ot_transports/hyperdebug/src/uart.rs)
- [sw/host/ot_transports/verilator/BUILD](sw/host/ot_transports/verilator/BUILD)
- [sw/host/ot_transports/verilator/config/opentitan_verilator.json5](sw/host/ot_transports/verilator/config/opentitan_verilator.json5)
- [sw/host/ot_transports/verilator/src/gpio.rs](sw/host/ot_transports/verilator/src/gpio.rs)
- [sw/host/ot_transports/verilator/src/lib.rs](sw/host/ot_transports/verilator/src/lib.rs)
- [sw/host/ot_transports/verilator/src/subprocess.rs](sw/host/ot_transports/verilator/src/subprocess.rs)
- [sw/host/ot_transports/verilator/src/transport.rs](sw/host/ot_transports/verilator/src/transport.rs)
- [sw/host/tests/chip/power_virus/src/main.rs](sw/host/tests/chip/power_virus/src/main.rs)
- [sw/host/tests/chip/rv_core_ibex_epmp/src/main.rs](sw/host/tests/chip/rv_core_ibex_epmp/src/main.rs)
- [sw/host/tests/chip/spi_device_ottf_console/src/main.rs](sw/host/tests/chip/spi_device_ottf_console/src/main.rs)
- [sw/host/tests/chip/usb/usbdev_smoketest.rs](sw/host/tests/chip/usb/usbdev_smoketest.rs)
- [sw/host/tests/manuf/individualize_sw_cfg_functest/src/main.rs](sw/host/tests/manuf/individualize_sw_cfg_functest/src/main.rs)
- [sw/host/tests/manuf/manuf_cp_ast_test_execution/src/main.rs](sw/host/tests/manuf/manuf_cp_ast_test_execution/src/main.rs)
- [sw/host/tests/manuf/manuf_cp_device_info_flash_wr/src/main.rs](sw/host/tests/manuf/manuf_cp_device_info_flash_wr/src/main.rs)
- [sw/host/tests/manuf/personalize_functest/BUILD](sw/host/tests/manuf/personalize_functest/BUILD)
- [sw/host/tests/manuf/personalize_functest/src/main.rs](sw/host/tests/manuf/personalize_functest/src/main.rs)
- [sw/host/tests/rom/e2e_bootstrap_entry/src/main.rs](sw/host/tests/rom/e2e_bootstrap_entry/src/main.rs)
- [third_party/cc/patches/BUILD](third_party/cc/patches/BUILD)
- [third_party/cc/patches/remove_gold.patch](third_party/cc/patches/remove_gold.patch)
- [third_party/rust/Cargo.lock](third_party/rust/Cargo.lock)
- [third_party/rust/Cargo.toml](third_party/rust/Cargo.toml)
- [toolchain/README.md](toolchain/README.md)

</details>



## Purpose and Scope

The OpenTitan Library (`opentitanlib`) is a Rust-based host-side library located in `sw/host/opentitanlib` [sw/host/opentitanlib/BUILD:1-334]() that provides a unified, hardware-agnostic interface for interacting with OpenTitan devices. It abstracts communication protocols (UART, SPI, I2C, GPIO, JTAG) behind a common `Transport` trait defined in `sw/host/opentitanlib/src/transport/mod.rs` [sw/host/opentitanlib/src/transport/mod.rs:28-93](), allowing host tools and tests to work across multiple hardware backends (HyperDebug, ChipWhisperer, FTDI, Dediprog, Verilator) without platform-specific code.

For information about specific transport implementations, see [Transport Layer and Hardware Backends](#6.2). For command-line tools built on `opentitanlib`, see [Rust-based Host Tests and opentitantool](#6.3).

Sources: [sw/host/opentitanlib/BUILD:1-334](), [sw/host/opentitanlib/src/transport/mod.rs:28-93]()

---

## Core Architecture

The `opentitanlib` architecture follows a layered design: user-facing applications interact with a configuration-aware `TransportWrapper` (`sw/host/opentitanlib/src/app/mod.rs`) [sw/host/opentitanlib/src/app/mod.rs:203-251](), which wraps backend-specific `Transport` implementations (`sw/host/opentitanlib/src/transport/mod.rs`) [sw/host/opentitanlib/src/transport/mod.rs:94-168]() providing raw hardware I/O interfaces (`sw/host/opentitanlib/src/io/mod.rs`).

### Layer Relationships and Code Entities

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language & CLI Space"]
        OPENTITANTOOL["opentitantool CLI"]
        PROV_SCRIPTS["Provisioning Scripts"]
        TEST_HARNESS["Rust Host Tests"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (opentitanlib)"]
        WRAPPER["TransportWrapper<br/>(sw/host/opentitanlib/src/app/mod.rs)"]
        CONFIG_PROC["process_config_file()<br/>(sw/host/opentitanlib/src/app/config/mod.rs)"]
        TRANSPORT_TRAIT["trait Transport<br/>(sw/host/opentitanlib/src/transport/mod.rs)"]
        BACKENDS["Backend Modules<br/>(sw/host/opentitanlib/src/backend/mod.rs)"]
        IO_TRAITS["IO Traits: GpioPin, Uart, Target, Bus, JtagChain<br/>(sw/host/opentitanlib/src/io/)"]
    end

    OPENTITANTOOL -->|"invokes"| WRAPPER
    PROV_SCRIPTS -->|"invokes"| WRAPPER
    TEST_HARNESS -->|"invokes"| WRAPPER

    WRAPPER -->|"configures via"| CONFIG_PROC
    WRAPPER -->|"delegates to"| TRANSPORT_TRAIT
    BACKENDS -.->|"implements"| TRANSPORT_TRAIT
    TRANSPORT_TRAIT -->|"yields"| IO_TRAITS
```
Sources: [sw/host/opentitanlib/src/app/mod.rs:203-251](), [sw/host/opentitanlib/src/transport/mod.rs:94-168](), [sw/host/opentitanlib/src/backend/mod.rs:15-76]()

---

## Transport Trait and Capabilities System

The `Transport` trait defined in `sw/host/opentitanlib/src/transport/mod.rs` [sw/host/opentitanlib/src/transport/mod.rs:28-93]() defines the core interface that all hardware backends must implement. Each transport declares its capabilities through a bitflags-based `Capability` system, allowing runtime feature detection.

### Transport Trait and Capability Model

```mermaid
classDiagram
    class Transport {
        <<trait>>
        +capabilities() Result~Capabilities~
        +apply_default_configuration() Result
        +uart(instance: &str) Result~Rc~dyn Uart~~
        +spi(instance: &str) Result~Rc~dyn Target~~
        +i2c(instance: &str) Result~Rc~dyn Bus~~
        +gpio_pin(instance: &str) Result~Rc~dyn GpioPin~~
        +jtag(opts: &JtagParams) Result~Box~dyn JtagChain~~
    }
    
    class Capabilities {
        +capabilities: Capability
        +request(needed: Capability) NeededCapabilities
    }
    
    class Capability {
        <<bitflags>>
        UART
        SPI
        GPIO
        I2C
        JTAG
        USB
        EMULATOR
        FPGA_OPS
    }
    
    Transport --> Capabilities : returns
    Capabilities --> Capability : contains
```
Sources: [sw/host/opentitanlib/src/transport/mod.rs:28-168]()

Each transport declares capabilities in its implementation:

| Transport | Declared Capabilities | Code Reference |
|---|---|---|
| `ot_transport_hyperdebug` | `UART \| SPI \| GPIO \| I2C \| JTAG \| GPIO_MONITORING \| GPIO_BITBANGING \| USB` | `sw/host/ot_transports/hyperdebug` |
| `ot_transport_chipwhisperer` | `SPI \| GPIO \| UART \| UART_NONBLOCKING` | `sw/host/ot_transports/chipwhisperer` |
| `ot_transport_ftdi` | `SPI \| GPIO \| UART \| UART_NONBLOCKING` | `sw/host/ot_transports/ftdi` |
| `ot_transport_verilator` | `UART \| GPIO` | `sw/host/ot_transports/verilator` |

Sources: [sw/host/opentitanlib/src/transport/mod.rs:28-92]()

---

## Backend Plugin System (`define_interface`)

The backend system in `sw/host/opentitanlib/src/backend/mod.rs` [sw/host/opentitanlib/src/backend/mod.rs:15-76]() uses Rust's `inventory` crate to enable compile-time registration of transport implementations.

### Backend Registration and Creation Flow

```mermaid
graph TB
    subgraph RegistrationSpace ["Backend Registration (Code Entity Space)"]
        REG["define_interface!(name, BackendType)<br/>(sw/host/opentitanlib/src/backend/mod.rs)"]
        SUBMIT["inventory::submit!(InterfaceRegistration)"]
    end

    subgraph RuntimeDiscovery ["Runtime Resolution"]
        CREATE["backend::create(BackendOpts)<br/>(sw/host/opentitanlib/src/backend/mod.rs)"]
        ITER["inventory::iter::<InterfaceRegistration>()"]
        MATCH["Match interface name string"]
        BUILD["TransportWrapperBuilder::build()"]
    end

    REG --> SUBMIT
    SUBMIT --> ITER
    CREATE --> ITER
    ITER --> MATCH
    MATCH --> BUILD
```
Sources: [sw/host/opentitanlib/src/backend/mod.rs:15-76]()

The `define_interface!` macro registers transport factories. Backends supply CLI argument definitions via `clap::Args` and a creation function returning `Result<Box<dyn Transport>>`.

Sources: [sw/host/opentitanlib/src/backend/mod.rs:15-76]()

---

## JSON5 Configuration System

The configuration system processes JSON5 files specifying pin mappings, interface aliases, and strapping configurations (`sw/host/opentitanlib/src/app/config/mod.rs`) [sw/host/opentitanlib/src/app/config/mod.rs:25-43]().

### Configuration Processing

```mermaid
sequenceDiagram
    participant User
    participant Backend as backend::create()
    participant Builder as TransportWrapperBuilder
    participant Parser as serde_annotate
    
    User->>Backend: Provide --conf config.json5
    Backend->>Builder: new(interface, disable_dft)
    loop For each config file
        Backend->>Parser: from_str(&conf_data)
        Parser-->>Builder: ConfigurationFile
        Builder->>Builder: Merge pins, uarts, spi, i2c, strappings
    end
    Backend->>Builder: build(transport)
    Builder-->>Backend: TransportWrapper
```
Sources: [sw/host/opentitanlib/src/app/config/mod.rs:25-43](), [sw/host/opentitanlib/src/backend/mod.rs:158-187]()

The `ConfigurationFile` struct (`sw/host/opentitanlib/src/app/config/structs.rs`) parses pin configurations, uarts, spi, i2c, and strappings.

Sources: [sw/host/opentitanlib/src/app/config/structs.rs:1-195]()

---

## TransportWrapper and Builder Architecture

`TransportWrapper` (`sw/host/opentitanlib/src/app/mod.rs`) [sw/host/opentitanlib/src/app/mod.rs:203-251]() wraps a `Transport` implementation with name resolution and strapping application.

```mermaid
classDiagram
    class TransportWrapper {
        -transport: Rc~dyn Transport~
        -pin_map: HashMap~String, String~
        -pin_conf_map: HashMap~String, PinConfiguration~
        +capabilities() Result~Capabilities~
        +jtag(opts: &JtagParams) Result~Box~dyn JtagChain~~
        +spi(name: &str) Result~Rc~dyn Target~~
        +i2c(name: &str) Result~Rc~dyn Bus~~
        +uart(name: &str) Result~Rc~dyn Uart~~
        +gpio_pin(name: &str) Result~Rc~dyn GpioPin~~
        +reset(mode: ResetMode) Result
    }
    
    class TransportWrapperBuilder {
        -interface: String
        -pin_alias_map: HashMap~String, String~
        +add_configuration_file(file: ConfigurationFile) Result
        +build(transport: Box~dyn Transport~) Result~TransportWrapper~
    }
    
    TransportWrapperBuilder --> TransportWrapper : builds
```
Sources: [sw/host/opentitanlib/src/app/mod.rs:203-478]()

Sources: [sw/host/opentitanlib/src/app/mod.rs:203-478]()

---

## Interface Abstractions

Protocol traits isolate business logic from physical transports (`sw/host/opentitanlib/src/io/`) [sw/host/opentitanlib/src/io/mod.rs:1-16]().

| Interface Module | Trait | Purpose |
|---|---|---|
| `sw/host/opentitanlib/src/io/gpio.rs` | `GpioPin` | Digital I/O, read/write, pull modes |
| `sw/host/opentitanlib/src/io/uart/mod.rs` | `Uart` | Buffered serial communication |
| `sw/host/opentitanlib/src/io/spi.rs` | `Target` | SPI master transactions |
| `sw/host/opentitanlib/src/io/i2c.rs` | `Bus` | I2C master operations |
| `sw/host/opentitanlib/src/io/jtag.rs` | `JtagChain` | JTAG TAP access |

Sources: [sw/host/opentitanlib/src/io/gpio.rs:1-150](), [sw/host/opentitanlib/src/io/uart/mod.rs:1-140](), [sw/host/opentitanlib/src/io/spi.rs:1-250](), [sw/host/opentitanlib/src/io/i2c.rs:1-150](), [sw/host/opentitanlib/src/io/jtag.rs:1-150]()

---

## Image and Manifest Handling (`opentitanlib::image`)

`opentitanlib` provides robust tooling for parsing, assembling, and updating signed OpenTitan binaries and manifests (`sw/host/opentitanlib/src/image/`) [sw/host/opentitanlib/src/image/mod.rs:1-10]().

### Image Assembly Flow

```mermaid
graph TB
    subgraph ImageModule ["opentitanlib::image"]
        ASSEMBLER["ImageAssembler<br/>(sw/host/opentitanlib/src/image/image.rs)"]
        MANIFEST["Manifest & ManifestDef<br/>(sw/host/opentitanlib/src/image/manifest.rs)"]
        SIGN["Cryptographic Signatures (ECDSA, SPHINCS+, ML-DSA-87)<br/>(sw/host/opentitanlib/src/crypto/)"]
    end

    ASSEMBLER -->|"parses files/offsets"| MANIFEST
    MANIFEST -->|"attaches signatures"| SIGN
```
Sources: [sw/host/opentitanlib/src/image/image.rs:1-100](), [sw/host/opentitanlib/src/image/manifest.rs:1-150]()

Command-line utilities in `opentitantool` (`sw/host/opentitantool/src/command/image.rs`) use `ImageAssembler` to pack ROM_EXT and application binaries into flash/RRAM images.

Sources: [sw/host/opentitantool/src/command/image.rs:36-79]()

---

## Transport-Specific Features (`dispatch()`, `FpgaOps`, `ProxyOps`)

The `Transport::dispatch()` method (`sw/host/opentitanlib/src/transport/mod.rs`) [sw/host/opentitanlib/src/transport/mod.rs:152-154]() allows backends to accept custom actions via downcasting. Additionally, `FpgaOps` and `ProxyOps` support programming bitstreams and remote proxy connections.

Sources: [sw/host/opentitanlib/src/transport/mod.rs:152-191]()

---

## `test_utils` and RPC Utilities

The `test_utils` module (`sw/host/opentitanlib/src/test_utils/mod.rs`) [sw/host/opentitanlib/src/test_utils/mod.rs:1-62]() contains GPIO monitoring (`gpio_monitor.rs`), bitbanging (`bitbanging/`), and JSON RPC utilities (`test_utils/rpc.rs`) [sw/host/opentitanlib/src/test_utils/rpc.rs:1-147]() for host-to-device communication over UART.

Sources: [sw/host/opentitanlib/src/test_utils/mod.rs:1-62](), [sw/host/opentitanlib/src/test_utils/rpc.rs:1-147]()

---

## Summary

`opentitanlib` provides a robust host-side abstraction layer:
- **Transport Trait**: Protocol-agnostic hardware interface.
- **Backend Plugin System**: Compile-time registration via `inventory` and `define_interface!`.
- **JSON5 Configuration**: Flexible, hierarchical pin and interface mapping.
- **Image & Manifest Handling**: Cryptographic image assembly and signing support.
- **RPC & Test Utilities**: High-level test orchestration and device communication.

Sources: [sw/host/opentitanlib/BUILD:1-334](), [sw/host/opentitanlib/src/app/mod.rs:1-1365]()

---

# Page: Transport Layer and Hardware Backends

# Transport Layer and Hardware Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [doc/contributing/style_guides/c_cpp_coding_style.md](doc/contributing/style_guides/c_cpp_coding_style.md)
- [hw/bitstream/universal/BUILD](hw/bitstream/universal/BUILD)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv)
- [rules/host.bzl](rules/host.bzl)
- [rules/rv.bzl](rules/rv.bzl)
- [sw/host/hsmtool/BUILD](sw/host/hsmtool/BUILD)
- [sw/host/opentitanlib/BUILD](sw/host/opentitanlib/BUILD)
- [sw/host/opentitanlib/reexport.rs](sw/host/opentitanlib/reexport.rs)
- [sw/host/opentitanlib/src/app/config/mod.rs](sw/host/opentitanlib/src/app/config/mod.rs)
- [sw/host/opentitanlib/src/app/config/structs.rs](sw/host/opentitanlib/src/app/config/structs.rs)
- [sw/host/opentitanlib/src/app/mod.rs](sw/host/opentitanlib/src/app/mod.rs)
- [sw/host/opentitanlib/src/backend/mod.rs](sw/host/opentitanlib/src/backend/mod.rs)
- [sw/host/opentitanlib/src/io/fpga_backdoor.rs](sw/host/opentitanlib/src/io/fpga_backdoor.rs)
- [sw/host/opentitanlib/src/io/usb/desc.rs](sw/host/opentitanlib/src/io/usb/desc.rs)
- [sw/host/opentitanlib/src/io/usb/mod.rs](sw/host/opentitanlib/src/io/usb/mod.rs)
- [sw/host/opentitanlib/src/rescue/usbdfu.rs](sw/host/opentitanlib/src/rescue/usbdfu.rs)
- [sw/host/opentitanlib/src/test_utils/fpga_backdoor.rs](sw/host/opentitanlib/src/test_utils/fpga_backdoor.rs)
- [sw/host/opentitanlib/src/transport/common/usb.rs](sw/host/opentitanlib/src/transport/common/usb.rs)
- [sw/host/opentitanlib/src/transport/errors.rs](sw/host/opentitanlib/src/transport/errors.rs)
- [sw/host/opentitanlib/src/transport/mod.rs](sw/host/opentitanlib/src/transport/mod.rs)
- [sw/host/opentitanlib/src/util/fs.rs](sw/host/opentitanlib/src/util/fs.rs)
- [sw/host/opentitanlib/src/util/mod.rs](sw/host/opentitanlib/src/util/mod.rs)
- [sw/host/opentitanlib/src/util/regex.rs](sw/host/opentitanlib/src/util/regex.rs)
- [sw/host/opentitantool/src/command/fpga_backdoor.rs](sw/host/opentitantool/src/command/fpga_backdoor.rs)
- [sw/host/opentitantool/src/command/transport.rs](sw/host/opentitantool/src/command/transport.rs)
- [sw/host/ot_transports/chipwhisperer/config/opentitan_cw340.json5](sw/host/ot_transports/chipwhisperer/config/opentitan_cw340.json5)
- [sw/host/ot_transports/chipwhisperer/src/board.rs](sw/host/ot_transports/chipwhisperer/src/board.rs)
- [sw/host/ot_transports/chipwhisperer/src/lib.rs](sw/host/ot_transports/chipwhisperer/src/lib.rs)
- [sw/host/ot_transports/chipwhisperer/src/usb.rs](sw/host/ot_transports/chipwhisperer/src/usb.rs)
- [sw/host/ot_transports/dediprog/BUILD](sw/host/ot_transports/dediprog/BUILD)
- [sw/host/ot_transports/dediprog/config/dediprog.json5](sw/host/ot_transports/dediprog/config/dediprog.json5)
- [sw/host/ot_transports/dediprog/src/gpio.rs](sw/host/ot_transports/dediprog/src/gpio.rs)
- [sw/host/ot_transports/dediprog/src/lib.rs](sw/host/ot_transports/dediprog/src/lib.rs)
- [sw/host/ot_transports/ftdi/BUILD](sw/host/ot_transports/ftdi/BUILD)
- [sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5](sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5)
- [sw/host/ot_transports/ftdi/src/chip.rs](sw/host/ot_transports/ftdi/src/chip.rs)
- [sw/host/ot_transports/ftdi/src/gpio.rs](sw/host/ot_transports/ftdi/src/gpio.rs)
- [sw/host/ot_transports/ftdi/src/lib.rs](sw/host/ot_transports/ftdi/src/lib.rs)
- [sw/host/ot_transports/hyperdebug/config/hyperdebug_chipwhisperer.json5](sw/host/ot_transports/hyperdebug/config/hyperdebug_chipwhisperer.json5)
- [sw/host/ot_transports/hyperdebug/config/hyperdebug_cw340.json5](sw/host/ot_transports/hyperdebug/config/hyperdebug_cw340.json5)
- [sw/host/ot_transports/hyperdebug/config/hyperdebug_teacup.json5](sw/host/ot_transports/hyperdebug/config/hyperdebug_teacup.json5)
- [sw/host/ot_transports/hyperdebug/src/dfu.rs](sw/host/ot_transports/hyperdebug/src/dfu.rs)
- [sw/host/ot_transports/hyperdebug/src/gpio.rs](sw/host/ot_transports/hyperdebug/src/gpio.rs)
- [sw/host/ot_transports/hyperdebug/src/i2c.rs](sw/host/ot_transports/hyperdebug/src/i2c.rs)
- [sw/host/ot_transports/hyperdebug/src/lib.rs](sw/host/ot_transports/hyperdebug/src/lib.rs)
- [sw/host/ot_transports/hyperdebug/src/spi.rs](sw/host/ot_transports/hyperdebug/src/spi.rs)
- [sw/host/ot_transports/verilator/BUILD](sw/host/ot_transports/verilator/BUILD)
- [sw/host/ot_transports/verilator/config/opentitan_verilator.json5](sw/host/ot_transports/verilator/config/opentitan_verilator.json5)
- [sw/host/ot_transports/verilator/src/gpio.rs](sw/host/ot_transports/verilator/src/gpio.rs)
- [sw/host/ot_transports/verilator/src/lib.rs](sw/host/ot_transports/verilator/src/lib.rs)
- [sw/host/ot_transports/verilator/src/subprocess.rs](sw/host/ot_transports/verilator/src/subprocess.rs)
- [sw/host/ot_transports/verilator/src/transport.rs](sw/host/ot_transports/verilator/src/transport.rs)
- [third_party/cc/patches/BUILD](third_party/cc/patches/BUILD)
- [third_party/cc/patches/remove_gold.patch](third_party/cc/patches/remove_gold.patch)
- [third_party/rust/Cargo.lock](third_party/rust/Cargo.lock)
- [third_party/rust/Cargo.toml](third_party/rust/Cargo.toml)
- [toolchain/README.md](toolchain/README.md)

</details>



## Purpose and Scope

This page covers the concrete transport backend implementations in `opentitanlib` and the separate `ot_transports` crates. It describes the `Transport` trait abstraction, the backend registration mechanism, and the specific capabilities of each hardware backend: HyperDebug, ChipWhisperer, FTDI, DediProg, Verilator, Proxy, and TI50 Emulator.

For the higher-level `TransportWrapper` and the JSON5 configuration system that maps logical pin/bus names to physical ports, see [OpenTitan Library (opentitanlib)](#6.1). For Rust host tests that consume these transports, see [Rust-based Host Tests and opentitantool](#6.3).

---

## The `Transport` Trait

The `Transport` trait in [sw/host/opentitanlib/src/transport/mod.rs:98-174]() is the central abstraction. Every backend implements it and returns concrete interface objects on demand. The default implementation of every interface method returns `TransportError::InvalidInterface`, so backends only override what they support.

### Interface Methods

| Method | Return Type | Capability Flag |
|---|---|---|
| `uart(instance)` | `Rc<dyn Uart>` | `UART` |
| `spi(instance)` | `Rc<dyn Target>` | `SPI` |
| `i2c(instance)` | `Rc<dyn Bus>` | `I2C` |
| `gpio_pin(instance)` | `Rc<dyn GpioPin>` | `GPIO` |
| `gpio_monitoring()` | `Rc<dyn GpioMonitoring>` | `GPIO_MONITORING` |
| `gpio_bitbanging()` | `Rc<dyn GpioBitbanging>` | `GPIO_BITBANGING` |
| `jtag(opts)` | `Box<dyn JtagChain>` | `JTAG` |
| `emulator()` | `&dyn Emulator` | `EMULATOR` |
| `fpga_ops()` | `&dyn FpgaOps` | *(separate check)* |
| `proxy_ops()` | `&dyn ProxyOps` | `PROXY` |
| `dispatch(action)` | `Option<Box<dyn Serialize>>` | *(backend-specific)* |

### Capability Flags

The `Capability` bitfield ([sw/host/opentitanlib/src/transport/mod.rs:29-49]()) lets callers check support before calling an interface method. The pattern `capabilities().request(Capability::X).ok()?` is used throughout host tests to fail early with a clear message.

```
UART             = bit  0
SPI              = bit  1
GPIO             = bit  2
I2C              = bit  3
PROXY            = bit  4
EMULATOR         = bit  5
GPIO_MONITORING  = bit  6   // logic analyzer functionality
JTAG             = bit  7
UART_NONBLOCKING = bit  8
SPI_DUAL         = bit  9
SPI_QUAD         = bit 10
GPIO_BITBANGING  = bit 11
USB              = bit 12
```

**Diagram: `Transport` Trait and Key Interface Types**

```mermaid
classDiagram
    class Transport {
        <<trait>>
        +capabilities() Capabilities
        +uart(instance) Rc~dyn Uart~
        +spi(instance) Rc~dyn Target~
        +i2c(instance) Rc~dyn Bus~
        +gpio_pin(instance) Rc~dyn GpioPin~
        +gpio_monitoring() Rc~dyn GpioMonitoring~
        +gpio_bitbanging() Rc~dyn GpioBitbanging~
        +jtag(opts) Box~dyn JtagChain~
        +fpga_ops() dyn FpgaOps
        +proxy_ops() dyn ProxyOps
        +emulator() dyn Emulator
        +dispatch(action) Option~Box~dyn Serialize~~
        +relinquish_exclusive_access(callback)
    }
    class Capabilities {
        +capabilities Capability
        +request(needed) NeededCapabilities
        +add(extra) Capabilities
    }
    class FpgaOps {
        <<trait>>
        +load_bitstream(bitstream, progress)
        +clear_bitstream()
    }
    class ProxyOps {
        <<trait>>
        +provides_map() HashMap
        +bootstrap(options, payload)
        +apply_pin_strapping(name)
        +remove_pin_strapping(name)
        +apply_default_configuration_with_strap(name)
    }
    class EmptyTransport {
        +capabilities() NONE
    }
    Transport --> Capabilities
    Transport ..> FpgaOps
    Transport ..> ProxyOps
    EmptyTransport ..|> Transport
```
Sources: [sw/host/opentitanlib/src/transport/mod.rs:29-174]()

---

## Backend Registration System

All transport backends register themselves using the `define_interface!` macro, implemented in [sw/host/opentitanlib/src/backend/mod.rs](). The `inventory` crate collects registrations at link time.

### Registration Mechanism

Each transport crate calls `define_interface!` at crate scope, creating an `InterfaceRegistration` entry that holds the backend's name string, argument-augmentation function, and transport factory function. The `backend::create()` function iterates `inventory::iter::<InterfaceRegistration>` to find a matching `--interface` name.

**Diagram: Backend Registration and Transport Creation**

```mermaid
flowchart TD
    A["A1(\"define_interface!\")"] --> B["B1(\"InterfaceRegistration\")"]
    B --> C["C1(\"inventory::submit\")"]
    D["D1(\"backend::create\")"] --> E["E1(\"inventory::iter\")"]
    E --> F["F1(\"reg.name == args.interface\")"]
    F --> G["G1(\"reg.create_transport\")"]
    G --> H["H1(\"HyperDebugBackend::create_transport\")"]
    H --> I["I1(\"Box<dyn Transport>\")"]
    I --> J["J1(\"TransportWrapperBuilder::build\")"]
    J --> K["K1(\"TransportWrapper\")"]
```
Sources: [sw/host/opentitanlib/src/backend/mod.rs]()

### Registered Backends

The `opentitanlib` re-export crate forces linking of all transport crates via `extern crate` declarations. This ensures their `define_interface!` calls are collected by `inventory`.

| Crate | Interface Name | Hardware Target |
|---|---|---|
| `ot_transport_hyperdebug` | `"hyperdebug"` | HyperDebug USB debugger |
| `ot_transport_chipwhisperer` | `"cw310"`, `"cw340"` | ChipWhisperer FPGA boards |
| `ot_transport_ftdi` | `"ftdi"` | FTDI FT4232H USB-to-MPSSE |
| `ot_transport_dediprog` | `"dediprog"` | DediProg SF600 SPI programmer |
| `ot_transport_verilator` | `"verilator"` | Verilator RTL simulation |
| `ot_transport_proxy` | `"proxy"` | Remote proxy transport |
| `ot_transport_ti50emulator` | `"ti50emulator"` | TI50 chip emulator |
| *(built-in)* | `""` | `EmptyTransport` (no-op) |

Common CLI arguments are declared in `BackendOpts` [sw/host/opentitanlib/src/backend/mod.rs]():

| Argument | Purpose |
|---|---|
| `--interface` | Selects the backend by name |
| `--usb-vid`, `--usb-pid`, `--usb-serial` | USB device selection |
| `--conf` | One or more JSON5 config files |
| `--openocd-adapter-config` | Path to OpenOCD adapter file for external JTAG dongle |
| `--disable-dft-on-reset` | Disables DFT straps during reset (needed in TEST_UNLOCKED) |

Sources: [sw/host/opentitanlib/src/backend/mod.rs]()

---

## Backend Capability Matrix

| Backend | UART | SPI | GPIO | I2C | JTAG | GPIO_MON | FpgaOps | USB |
|---|---|---|---|---|---|---|---|---|
| HyperDebug | ✓ | ✓ (quad) | ✓ | ✓ | ✓ native | ✓ | — | ✓ |
| ChipWhisperer | ✓ | ✓ | ✓ | — | — | — | ✓ | — |
| FTDI | ✓ | ✓ | ✓ | — | — | — | — | — |
| DediProg | — | ✓ | ✓ | — | — | — | — | — |
| Verilator | ✓ | ✓ | ✓ | — | — | — | — | — |
| Proxy | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — | — |

Sources: [sw/host/opentitanlib/src/transport/mod.rs]()

---

## HyperDebug Backend

HyperDebug is a Google-developed USB debugger used primarily with the CW310 and CW340 FPGA evaluation boards. It is the most capable transport: it is the only backend that natively implements `Transport::jtag()` without requiring an external OpenOCD adapter. GPIO monitoring with logic-analyzer semantics and GPIO bitbanging are also natively supported.

The `TransportWrapper::jtag()` method [sw/host/opentitanlib/src/app/mod.rs]() checks `openocd_adapter_config` first. If none is set, it delegates to `self.transport.jtag(opts)`, which HyperDebug handles natively. All other transports require `--openocd-adapter-config` for JTAG.

The default configuration is bundled in the crate under `config/hyperdebug.json5` (applied when no `--conf` is given), with a CW310-specific variant at `config/hyperdebug_cw310.json5`.

The `Hyperdebug` struct [sw/host/ot_transports/hyperdebug/src/lib.rs:57-69]() implements the `Transport` trait. It discovers its capabilities by iterating through USB interfaces and their descriptors [sw/host/ot_transports/hyperdebug/src/lib.rs:188-200]().

### USB Interface Discovery

HyperDebug identifies its interfaces based on USB class, subclass, and protocol codes [sw/host/ot_transports/hyperdebug/src/lib.rs:145-153]():
- `USB_CLASS_VENDOR` (255)
- `USB_SUBCLASS_UART` (80) with `USB_PROTOCOL_UART` (1)
- `USB_SUBCLASS_SPI` (81) with `USB_PROTOCOL_SPI` (2)
- `USB_SUBCLASS_I2C` (82) with `USB_PROTOCOL_I2C` (1)

It also checks for CMSIS-DAP interfaces.

### GPIO Bitbanging

HyperDebug supports GPIO bitbanging via `HyperdebugGpioBitbanging`. This allows for precise, timed control of multiple GPIO pins, which is used by the bitbanging protocol encoders.

Sources: [sw/host/ot_transports/hyperdebug/src/lib.rs:57-200]()

---

## ChipWhisperer Backend

The ChipWhisperer backend targets the CW310 and CW340 FPGA evaluation boards. Its primary unique contribution is implementing `FpgaOps` for bitstream loading.

### `FpgaOps` Interface

Declared in [sw/host/opentitanlib/src/transport/mod.rs:177-181]():

- `load_bitstream(bitstream: &[u8], progress: &dyn ProgressIndicator)` — programs the FPGA
- `clear_bitstream()` — resets the FPGA to unconfigured state

The `ProgressIndicator` trait is used to report write progress. `StagedProgressBar` [sw/host/opentitanlib/src/app/mod.rs:49-115]() is the standard implementation used by `opentitantool`.

Sources: [sw/host/opentitanlib/src/transport/mod.rs:177-181](), [sw/host/opentitanlib/src/app/mod.rs:49-115]()

---

## FTDI Backend

The FTDI backend targets the FT4232H USB-to-MPSSE chip (vendor `0x0403`, product `0x6011`) which exposes four serial interfaces.

### Chip Abstraction

The `Chip` trait declares vendor/product IDs, baud rate, and which FTDI interfaces to open. The only concrete implementation is `Ft4232hq`, which opens interfaces A, B, and D.

### GPIO

The `Pin` struct implements `GpioPin`. Pin names follow the pattern `<interface>dbus<N>`, e.g., `adbus5` or `bdbus4`. The interface letter (`a`–`d`) selects the `ftdi::Interface`, and the suffix (`dbus0`–`dbus7`) selects the pin within that interface.

Pin mode determines the internal pin object type:
- `PinMode::Input` → `ftdi_embedded_hal::InputPin`
- `PinMode::PushPull` or `PinMode::OpenDrain` → `ftdi_embedded_hal::OutputPin`

Sources: [sw/host/opentitanlib/src/io/gpio.rs]()

---

## DediProg Backend

The DediProg backend targets the DediProg SF600 USB SPI flash programmer. It is used when direct SPI flash programming is needed without a general-purpose debugger.

### SPI Implementation

`DediprogSpi` sends flash operations as USB control transfers using vendor-defined commands. Three transfer paths exist:

| Operation Size | Mechanism | USB Command |
|---|---|---|
| ≤ 16 bytes (generic) | `write_control` + `read_control` | `Command::Transceive` |
| Flash read | `write_control` then USB bulk IN (512B chunks) | `Command::Read` |
| Flash write | `write_control` then USB bulk OUT (256B chunks) | `Command::Write` |

Sources: [sw/host/opentitanlib/src/io/spi.rs]()

---

## Verilator Backend

The Verilator backend interfaces with a running Verilator RTL simulation. Communication uses named pipes for GPIO and TCP sockets for UART.

### GPIO Communication Protocol

`GpioInner` [sw/host/ot_transports/verilator/src/gpio.rs]() exchanges GPIO state with the simulation's `gpiodpi` module through two named pipe files:

- **Read pipe**: Simulation writes a 33-byte ASCII frame every cycle: 32 characters (`'0'`, `'1'`, or `'X'`) representing pin states, followed by a newline. The host ORs these into a `u32` bitmask (`rval`).
- **Write pipe**: Host sends one ASCII command per pin change.

Write command encoding:

| Command | Condition |
|---|---|
| `h<N>\n` | `PushPull` + value `true` |
| `l<N>\n` | `PushPull` + value `false`, or `OpenDrain` low |
| `wh<N>\n` | `PullUp` (weak high) |
| `wl<N>\n` | `PullDown` or `None` (High-Z treated as weak low) |

**Diagram: Verilator GPIO Named Pipe Exchange**

```mermaid
sequenceDiagram
    participant Host as "VerilatorGpioPin::write()"
    participant WPipe as "write_pipe"
    participant Sim as "Verilator_gpiodpi"
    participant RPipe as "read_pipe"

    Host->>WPipe: "h5\n"
    WPipe->>Sim: "Drive pin 5 high"
    Sim->>RPipe: "01001010...0\n"
    Host->>RPipe: "GpioInner::read_pipe()"
    Host->>Host: "Extract bit 5"
```
Sources: [sw/host/ot_transports/verilator/src/gpio.rs]()

---

## OpenOCD JTAG Integration

JTAG is provided through one of two paths, selected by `TransportWrapper::jtag()`:

1. **Native backend JTAG** — HyperDebug implements `Transport::jtag()` directly. This path is taken when `--openocd-adapter-config` is not set.
2. **OpenOCD-based JTAG** — When `--openocd-adapter-config` is specified, `TransportWrapper` instantiates `OpenOcdJtagChain` regardless of the underlying transport. This allows any backend (including FTDI) to use JTAG via an external debug adapter such as an Olimex JTAG dongle.

### `OpenOcd` Server Management

`OpenOcd` manages an `openocd` child process and a TCP connection to its TCL RPC interface:

1. Spawns `openocd` with `-c "tcl_port 0; telnet_port disabled; gdb_port disabled; noinit;"` so the OS assigns a free port.
2. Waits up to 30 seconds for `"Info : Listening on port ([0-9]+) for tcl connections"` on stderr.
3. Connects a `TcpStream` with `TCP_NODELAY` enabled.
4. All TCL commands are sent as UTF-8 bytes terminated with `0x1A`; responses end with `0x1A`.

**Diagram: OpenOCD JTAG Initialization and TAP Connection**

```mermaid
sequenceDiagram
    participant TW as "TransportWrapper::jtag()"
    participant OJC as "OpenOcdJtagChain::new()"
    participant OCD as "OpenOcd::spawn()"
    participant Proc as "openocd_process"
    participant TCP as "TcpStream"

    TW->>OJC: "new(adapter_command, opts)"
    OJC->>OCD: "OpenOcd::spawn()"
    OCD->>Proc: "Command::new(openocd)"
    Proc-->>OCD: "Listening on port"
    OCD->>TCP: "TcpStream::connect()"
    OJC->>OCD: "execute(adapter_command)"
    OJC->>OCD: "execute('scan_chain')"
    OJC-->>TW: "Box<dyn Jtag>"
```
Sources: [sw/host/opentitanlib/src/debug/openocd.rs]()

---

## GPIO Monitoring

The `GpioMon` helper provides a high-level wrapper over `GpioMonitoring` for use in host tests:

- `GpioMon::start(transport, pins, dump_on_drop)` — begins monitoring
- `GpioMon::read(continue_monitoring)` — drains buffered `MonitoringEvent` records
- `GpioMon::dump_vcd()` — serializes captured events to VCD format

Sources: [sw/host/opentitanlib/src/test_utils/gpio_monitor.rs]()

---

## Bitbanging Protocol Encoders/Decoders

The `opentitanlib::test_utils::bitbanging` module provides Rust implementations for encoding and decoding common serial protocols (SPI, I2C, UART) into sequences of GPIO pin states.

Sources: [sw/host/opentitanlib/src/test_utils/bitbanging/mod.rs]()

---

## Proxy Transport

The `Proxy` backend is used when debugger hardware is on a different host from the test runner. It implements both `Transport` and `ProxyOps`.

Sources: [sw/host/opentitanlib/src/transport/mod.rs]()

---

## Architecture Summary

**Diagram: Backend Implementations and Interface Trait Hierarchy**

```mermaid
flowchart LR
    subgraph opentitanlib_base
        TW["TransportWrapper"]
        T["Transport"]
        GP["GpioPin"]
        SP["Target"]
        UA["Uart"]
        I2["Bus"]
        JT["JtagChain"]
    end

    subgraph ot_transport_hyperdebug
        HD["HyperDebug"]
        HDGP["HyperDebugGpioPin"]
        HDSPI["HyperDebugSpi"]
    end

    subgraph ot_transport_chipwhisperer
        CW["ChipWhisperer"]
    end

    subgraph ot_transport_ftdi
        FT["FtdiTransport"]
    end

    TW --> T
    T --> GP
    T --> SP
    T --> UA
    T --> I2
    T --> JT

    HD --> T
    HD --> HDGP
    HD --> HDSPI

    CW --> T
    FT --> T
```
Sources: [sw/host/opentitanlib/src/transport/mod.rs](), [sw/host/opentitanlib/reexport.rs]()

---

# Page: Rust-based Host Tests and opentitantool

# Rust-based Host Tests and opentitantool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/silicon_creator/lib/ownership/ownership.h](sw/device/silicon_creator/lib/ownership/ownership.h)
- [sw/device/silicon_creator/lib/ownership/ownership_unittest.cc](sw/device/silicon_creator/lib/ownership/ownership_unittest.cc)
- [sw/device/silicon_creator/rom_ext/e2e/ownership/BUILD](sw/device/silicon_creator/rom_ext/e2e/ownership/BUILD)
- [sw/device/silicon_creator/rom_ext/e2e/ownership/defs.bzl](sw/device/silicon_creator/rom_ext/e2e/ownership/defs.bzl)
- [sw/device/tests/spi_device_ottf_console_test.c](sw/device/tests/spi_device_ottf_console_test.c)
- [sw/device/tests/uart_baud_rate_test.c](sw/device/tests/uart_baud_rate_test.c)
- [sw/device/tests/uart_loopback_test.c](sw/device/tests/uart_loopback_test.c)
- [sw/host/opentitanlib/src/bootstrap/legacy_rescue.rs](sw/host/opentitanlib/src/bootstrap/legacy_rescue.rs)
- [sw/host/opentitanlib/src/chip/boot_svc.rs](sw/host/opentitanlib/src/chip/boot_svc.rs)
- [sw/host/opentitanlib/src/chip/helper.rs](sw/host/opentitanlib/src/chip/helper.rs)
- [sw/host/opentitanlib/src/crypto/ecdsa.rs](sw/host/opentitanlib/src/crypto/ecdsa.rs)
- [sw/host/opentitanlib/src/crypto/rsa.rs](sw/host/opentitanlib/src/crypto/rsa.rs)
- [sw/host/opentitanlib/src/crypto/spx.rs](sw/host/opentitanlib/src/crypto/spx.rs)
- [sw/host/opentitanlib/src/io/console.rs](sw/host/opentitanlib/src/io/console.rs)
- [sw/host/opentitanlib/src/io/console/buf.rs](sw/host/opentitanlib/src/io/console/buf.rs)
- [sw/host/opentitanlib/src/io/console/coverage.rs](sw/host/opentitanlib/src/io/console/coverage.rs)
- [sw/host/opentitanlib/src/io/console/coverage_test.rs](sw/host/opentitanlib/src/io/console/coverage_test.rs)
- [sw/host/opentitanlib/src/io/console/ext.rs](sw/host/opentitanlib/src/io/console/ext.rs)
- [sw/host/opentitanlib/src/io/console/logged.rs](sw/host/opentitanlib/src/io/console/logged.rs)
- [sw/host/opentitanlib/src/io/middleware.rs](sw/host/opentitanlib/src/io/middleware.rs)
- [sw/host/opentitanlib/src/io/mod.rs](sw/host/opentitanlib/src/io/mod.rs)
- [sw/host/opentitanlib/src/io/uart/flow.rs](sw/host/opentitanlib/src/io/uart/flow.rs)
- [sw/host/opentitanlib/src/io/uart/mod.rs](sw/host/opentitanlib/src/io/uart/mod.rs)
- [sw/host/opentitanlib/src/io/uart/serial.rs](sw/host/opentitanlib/src/io/uart/serial.rs)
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
- [sw/host/opentitanlib/src/test_utils/rpc.rs](sw/host/opentitanlib/src/test_utils/rpc.rs)
- [sw/host/opentitanlib/src/uart/console.rs](sw/host/opentitanlib/src/uart/console.rs)
- [sw/host/opentitanlib/util/BUILD](sw/host/opentitanlib/util/BUILD)
- [sw/host/opentitanlib/util/src/lib.rs](sw/host/opentitanlib/util/src/lib.rs)
- [sw/host/opentitantool/src/command/console.rs](sw/host/opentitantool/src/command/console.rs)
- [sw/host/opentitantool/src/command/fpga.rs](sw/host/opentitantool/src/command/fpga.rs)
- [sw/host/opentitantool/src/command/ownership.rs](sw/host/opentitantool/src/command/ownership.rs)
- [sw/host/opentitantool/src/command/rescue.rs](sw/host/opentitantool/src/command/rescue.rs)
- [sw/host/ot_transports/hyperdebug/src/uart.rs](sw/host/ot_transports/hyperdebug/src/uart.rs)
- [sw/host/tests/chip/power_virus/src/main.rs](sw/host/tests/chip/power_virus/src/main.rs)
- [sw/host/tests/chip/rv_core_ibex_epmp/src/main.rs](sw/host/tests/chip/rv_core_ibex_epmp/src/main.rs)
- [sw/host/tests/chip/spi_device_ottf_console/src/main.rs](sw/host/tests/chip/spi_device_ottf_console/src/main.rs)
- [sw/host/tests/chip/usb/usbdev_smoketest.rs](sw/host/tests/chip/usb/usbdev_smoketest.rs)
- [sw/host/tests/manuf/individualize_sw_cfg_functest/src/main.rs](sw/host/tests/manuf/individualize_sw_cfg_functest/src/main.rs)
- [sw/host/tests/manuf/manuf_cp_ast_test_execution/src/main.rs](sw/host/tests/manuf/manuf_cp_ast_test_execution/src/main.rs)
- [sw/host/tests/manuf/manuf_cp_device_info_flash_wr/src/main.rs](sw/host/tests/manuf/manuf_cp_device_info_flash_wr/src/main.rs)
- [sw/host/tests/manuf/personalize_functest/BUILD](sw/host/tests/manuf/personalize_functest/BUILD)
- [sw/host/tests/manuf/personalize_functest/src/main.rs](sw/host/tests/manuf/personalize_functest/src/main.rs)
- [sw/host/tests/ownership/BUILD](sw/host/tests/ownership/BUILD)
- [sw/host/tests/ownership/bl0_secver_persistence_test.rs](sw/host/tests/ownership/bl0_secver_persistence_test.rs)
- [sw/host/tests/ownership/flash_permission_test.rs](sw/host/tests/ownership/flash_permission_test.rs)
- [sw/host/tests/ownership/newversion_test.rs](sw/host/tests/ownership/newversion_test.rs)
- [sw/host/tests/ownership/rescue_limit_test.rs](sw/host/tests/ownership/rescue_limit_test.rs)
- [sw/host/tests/ownership/rescue_permission_test.rs](sw/host/tests/ownership/rescue_permission_test.rs)
- [sw/host/tests/ownership/transfer_lib.rs](sw/host/tests/ownership/transfer_lib.rs)
- [sw/host/tests/ownership/transfer_test.rs](sw/host/tests/ownership/transfer_test.rs)
- [sw/host/tests/rom/e2e_bootstrap_entry/src/main.rs](sw/host/tests/rom/e2e_bootstrap_entry/src/main.rs)

</details>



## Purpose and Scope

This page documents `opentitantool`, the primary host-side command-line utility for interacting with OpenTitan devices, and the Rust-based host test executables used for chip-level validation. These tools leverage `opentitanlib` transport primitives [sw/host/opentitanlib/src/app/TransportWrapper]() and are integrated into the test framework via the Bazel `opentitan_test` macro. The scope covers major `opentitantool` command subsystems (`console`, `rescue`, `ownership`, `image`, `transport`) and chip-level testsuites (including RISC-V Debug Module, UART, Flash Controller, and E2E ownership transfer/attestation).

Sources: [sw/host/opentitantool/src/command/console.rs:24-57](), [sw/host/opentitantool/src/command/rescue.rs:31-60](), [sw/host/opentitanlib/src/ownership/owner.rs:44-99]()

---

## Tool Architecture and opentitantool Command Subsystems

`opentitantool` is structured as a dispatch-based CLI application built on top of `opentitanlib`. It delegates commands to specific backend implementations and protocol handlers.

```mermaid
graph TB
    subgraph "CLI Entrypoint"
        CLI["opentitantool<br/>(CommandDispatch)"]
    end

    subgraph "Command Subsystems sw/host/opentitantool/src/command/"
        CMD_CONSOLE["Console<br/>(command::console::Console)"]
        CMD_RESCUE["Rescue<br/>(command::rescue::Firmware, GetBootLog)"]
        CMD_OWNERSHIP["Ownership<br/>(command::ownership)"]
        CMD_IMAGE["Image<br/>(Image manipulation)"]
        CMD_TRANSPORT["Transport<br/>(Backend selection)"]
    end

    subgraph "Core Library opentitanlib sw/host/opentitanlib/src/"
        TRANSPORT_WRAPPER["app::TransportWrapper<br/>(Transport abstraction)"]
        RESCUE_SERIAL["rescue::serial::RescueSerial<br/>(Xmodem & Serial Rescue)"]
        UART_CONSOLE["uart::console::UartConsole<br/>(Interactive/Async Console)"]
        OWNER_BLOCK["ownership::owner::OwnerBlock<br/>(TLV Owner Data Structures)"]
    end

    CLI --> CMD_CONSOLE
    CLI --> CMD_RESCUE
    CLI --> CMD_OWNERSHIP
    CLI --> CMD_IMAGE
    CLI --> CMD_TRANSPORT

    CMD_CONSOLE --> UART_CONSOLE
    CMD_RESCUE --> RESCUE_SERIAL
    CMD_OWNERSHIP --> OWNER_BLOCK

    UART_CONSOLE --> TRANSPORT_WRAPPER
    RESCUE_SERIAL --> TRANSPORT_WRAPPER
    OWNER_BLOCK --> TRANSPORT_WRAPPER
```

**opentitantool Architecture**

Sources: [sw/host/opentitantool/src/command/console.rs:24-113](), [sw/host/opentitantool/src/command/rescue.rs:31-150](), [sw/host/opentitanlib/src/uart/console.rs:12-40](), [sw/host/opentitanlib/src/rescue/serial.rs:20-52]()

### Console Subsystem

The `console` command manages interactive and automated serial communication with the device UART [sw/host/opentitantool/src/command/console.rs:24-57](). It initializes raw terminal modes, pipes inputs and outputs via `tokio`, handles `CTRL+C` and `CTRL+B` (serial break injection) [sw/host/opentitantool/src/command/console.rs:59-92](), and supports regex-based exit success or failure matching via `UartConsole` [sw/host/opentitanlib/src/uart/console.rs:12-40]().

Sources: [sw/host/opentitantool/src/command/console.rs:24-190](), [sw/host/opentitanlib/src/uart/console.rs:12-93]()

### Rescue Subsystem

The `rescue` subsystem communicates with the immutable ROM rescue mode over serial. It implements firmware slot updates via Xmodem transfers, boot log retrieval, device ID inspection, and boot service queries [sw/host/opentitantool/src/command/rescue.rs:31-188](), [sw/host/opentitanlib/src/rescue/serial.rs:54-184]().

Sources: [sw/host/opentitantool/src/command/rescue.rs:31-188](), [sw/host/opentitanlib/src/rescue/serial.rs:54-184]()

### Ownership Subsystem

The `ownership` subsystem manages device ownership states, ownership block creation, signing, transfer requests (`UnlockOwnership`, `OwnershipActivate`), and application key provisioning [sw/host/opentitanlib/src/ownership/owner.rs:44-99](), [sw/host/tests/ownership/transfer_lib.rs:38-148]().

Sources: [sw/host/opentitanlib/src/ownership/owner.rs:44-145](), [sw/host/tests/ownership/transfer_lib.rs:38-148]()

---

## Rust Host Test Executables and opentitan_test Integration

Chip-level tests are written as Rust executables (`src/main.rs`) and executed via the `opentitan_test` Bazel rule. They communicate with device firmware using remote procedure calls over UART (ujson serialization with CRC checks) [sw/host/opentitanlib/src/test_utils/rpc.rs:18-136]() or manipulate device state via JTAG and debug utilities.

```mermaid
graph TB
    subgraph "Bazel Build System"
        OPENTITAN_TEST["opentitan_test<br/>(rules/opentitan:defs.bzl)"]
        OPENTITAN_BINARY["opentitan_binary<br/>(Device Firmware / OTTF)"]
        HOST_TEST_BIN["Host Test Executable<br/>(transfer_test, flash_permission_test)"]
    end

    subgraph "Execution Environment"
        TRANSPORT["TransportWrapper<br/>(HyperDebug / CW340 / Verilator)"]
        DUT["Device Under Test<br/>(OTTF / ROM_EXT)"]
    end

    OPENTITAN_TEST --> HOST_TEST_BIN
    OPENTITAN_TEST --> OPENTITAN_BINARY
    HOST_TEST_BIN --> TRANSPORT
    TRANSPORT --> DUT
```

**Host Test Integration via opentitan_test**

Sources: [sw/device/silicon_creator/rom_ext/e2e/ownership/BUILD:10-72](), [sw/host/tests/ownership/transfer_test.rs:121-171]()

### Ownership Transfer E2E Tests

The ownership transfer test suite (`sw/host/tests/ownership/`) validates ownership handoffs, flash permissions, and update modes [sw/device/silicon_creator/rom_ext/e2e/ownership/BUILD:81-160](). 

- **`transfer_test.rs`**: Parses CLI parameters (`Opts`), acquires boot logs, performs ownership unlock requests via `RescueSerial`, and validates boot status across slots [sw/host/tests/ownership/transfer_test.rs:22-171]().
- **`transfer_lib.rs`**: Provides helper utilities for issuing `ownership_unlock`, `ownership_activate`, and device info queries [sw/host/tests/ownership/transfer_lib.rs:30-148]().
- **`flash_permission_test.rs`**: Inspects flash information and data region lock states before and after ownership transfer [sw/host/tests/ownership/flash_permission_test.rs:22-155]().

Sources: [sw/device/silicon_creator/rom_ext/e2e/ownership/BUILD:81-160](), [sw/host/tests/ownership/transfer_test.rs:22-171](), [sw/host/tests/ownership/transfer_lib.rs:30-148](), [sw/host/tests/ownership/flash_permission_test.rs:22-155]()

---

## Summary

`opentitantool` and Rust-based host tests provide comprehensive host-side automation for OpenTitan. `opentitantool` exposes robust utility commands for console monitoring, rescue flashing, and ownership management, while the `opentitan_test` framework seamlessly coordinates host executables and target device firmware across simulation, FPGA, and silicon execution environments.

Sources: [sw/host/opentitantool/src/command/console.rs:24-57](), [sw/host/opentitantool/src/command/rescue.rs:31-60](), [sw/device/silicon_creator/rom_ext/e2e/ownership/BUILD:60-72]()

---

# Page: CI/CD and Test Infrastructure

# CI/CD and Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-env/action.yml](.github/actions/prepare-env/action.yml)
- [.github/actions/prepare-nix/action.yml](.github/actions/prepare-nix/action.yml)
- [.github/actions/publish-bazel-test-results/action.yml](.github/actions/publish-bazel-test-results/action.yml)
- [.github/workflows/bitstream.yml](.github/workflows/bitstream.yml)
- [.github/workflows/cherrypick.yml](.github/workflows/cherrypick.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/fpga.yml](.github/workflows/fpga.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/nix-cache.yml](.github/workflows/nix-cache.yml)
- [.github/workflows/pr_change_check.yml](.github/workflows/pr_change_check.yml)
- [BUILD.bazel](BUILD.bazel)
- [ci/jobs/quick-lint.sh](ci/jobs/quick-lint.sh)
- [ci/jobs/slow-lint.sh](ci/jobs/slow-lint.sh)
- [ci/lint/lib.sh](ci/lint/lib.sh)
- [ci/lint/ruff-ci.toml](ci/lint/ruff-ci.toml)
- [ci/lint/run.sh](ci/lint/run.sh)
- [ci/scripts/exec-check.sh](ci/scripts/exec-check.sh)
- [ci/scripts/sanitize-xml.py](ci/scripts/sanitize-xml.py)
- [ci/scripts/slang-lint.sh](ci/scripts/slang-lint.sh)
- [ci/scripts/validate_testplans.sh](ci/scripts/validate_testplans.sh)
- [hw/tool_requirements.py](hw/tool_requirements.py)
- [third_party/README.md](third_party/README.md)
- [util/get_workspace_status.sh](util/get_workspace_status.sh)
- [util/sh/scripts/run-shellcheck.sh](util/sh/scripts/run-shellcheck.sh)

</details>



## Purpose and Scope

This document provides a high-level overview of the continuous integration, linting, bitstream caching, and test pipelines used in the OpenTitan project. The CI/CD infrastructure is designed to balance developer iteration speed with rigorous validation across multiple execution targets, including software simulators, Verilator models, and physical FPGA hardware (such as CW310 and CW340 boards).

For detailed technical explanations, implementation specifics, and runner configurations, refer to the following child pages:
- [GitHub Actions Workflows](#7.1)
- [Bitstream Management and Caching](#7.2)
- [FPGA Testing Pipeline](#7.3)

Sources: [.github/workflows/ci.yml:1-178](), [.github/workflows/nightly.yml:1-179]()

---

## CI/CD Workflow Architecture

The OpenTitan continuous integration system relies on GitHub Actions workflows (`.github/workflows/ci.yml` and `.github/workflows/nightly.yml`) supported by reusable composite actions (`.github/actions/prepare-env/action.yml`, `.github/actions/prepare-nix/action.yml`, and `.github/actions/publish-bazel-test-results/action.yml`). Pull requests run fast lint hygiene and code style checks (`quick_lint`), while merge queues and nightly schedules execute resource-intensive hardware builds and extensive test suites.

### CI Actions and Workflows Overview

```mermaid
graph TB
    subgraph "Workflow Space"
        CI_YML[".github/workflows/ci.yml"]
        NIGHTLY_YML[".github/workflows/nightly.yml"]
        FPGA_YML[".github/workflows/fpga.yml"]
        BITSTREAM_YML[".github/workflows/bitstream.yml"]
    end
    
    subgraph "Action Space"
        PREP_ENV[".github/actions/prepare-env/action.yml"]
        PREP_NIX[".github/actions/prepare-nix/action.yml"]
        PUBLISH_RES[".github/actions/publish-bazel-test-results/action.yml"]
    end
    
    CI_YML --> PREP_NIX
    CI_YML --> PREP_ENV
    NIGHTLY_YML --> FPGA_YML
    BITSTREAM_YML --> PREP_ENV
    FPGA_YML --> PUBLISH_RES
```

For details, see [GitHub Actions Workflows](#7.1).

Sources: [.github/workflows/ci.yml:1-178](), [.github/workflows/nightly.yml:1-179](), [.github/actions/prepare-env/action.yml:1-150](), [.github/actions/publish-bazel-test-results/action.yml:1-75]()

---

## Bitstream Management and Caching

Because FPGA synthesis with Vivado is computationally expensive and time-consuming, OpenTitan employs a centralized GCP bucket caching mechanism managed by `rules/scripts/bitstreams_workspace.py` and invoked via `.github/workflows/bitstream.yml`. The build strategy selector (`ci/scripts/get-bitstream-strategy.sh`) inspects git diffs to decide whether hardware-relevant files have changed. If no relevant changes are detected, a pre-compiled bitstream archive is fetched from the cache, bypassing hours of Vivado synthesis.

### Bitstream Strategy and Caching Pipeline

```mermaid
graph LR
    subgraph "Cache Logic"
        BITSTREAM_YAML[".github/workflows/bitstream.yml"]
        STRATEGY_SCRIPT["ci/scripts/get-bitstream-strategy.sh"]
        WORKSPACE_PY["rules/scripts/bitstreams_workspace.py"]
    end
    
    subgraph "Build Targets"
        VIVADO_BUILD["Vivado Synthesis"]
        GCS_BUCKET["GCS Bucket Cache"]
    end
    
    BITSTREAM_YAML --> STRATEGY_SCRIPT
    STRATEGY_SCRIPT -->|Check Diffs| WORKSPACE_PY
    WORKSPACE_PY -->|Cache Hit| GCS_BUCKET
    WORKSPACE_PY -->|Cache Miss| VIVADO_BUILD
```

For details, see [Bitstream Management and Caching](#7.2).

Sources: [.github/workflows/bitstream.yml:1-118](), [rules/scripts/bitstreams_workspace.py:1-63](), [ci/scripts/get-bitstream-strategy.sh:1-40]()

---

## FPGA Testing Pipeline

The FPGA testing pipeline is orchestrated by `.github/workflows/fpga.yml` and driven by helper scripts such as `ci/scripts/run-fpga-tests.sh` and `ci/scripts/run-bazel-test-query.sh`. Tests are selected using Bazel tag filters (`tag_filters`) corresponding to test suites like `cw310_test_rom`, `cw340_rom`, `cw340_sival`, and manufacturing tests. Interfacing with physical hardware boards relies heavily on `//sw/host/opentitantool` to handle device programming, console logging, and transport management.

### FPGA Test Execution Architecture

```mermaid
graph TB
    subgraph "Orchestration Space"
        FPGA_YML[".github/workflows/fpga.yml"]
        RUN_TESTS["ci/scripts/run-fpga-tests.sh"]
        QUERY_SCRIPT["ci/scripts/run-bazel-test-query.sh"]
    end
    
    subgraph "Execution & Reporting"
        OPENTITANTOOL["//sw/host/opentitantool"]
        PUBLISH_ACTION[".github/actions/publish-bazel-test-results/action.yml"]
    end
    
    FPGA_YML --> QUERY_SCRIPT
    FPGA_YML --> RUN_TESTS
    RUN_TESTS --> OPENTITANTOOL
    RUN_TESTS --> PUBLISH_ACTION
```

For details, see [FPGA Testing Pipeline](#7.3).

Sources: [.github/workflows/fpga.yml:1-171](), [ci/scripts/run-fpga-tests.sh:1-59](), [.github/actions/publish-bazel-test-results/action.yml:1-75]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-env/action.yml](.github/actions/prepare-env/action.yml)
- [.github/actions/prepare-nix/action.yml](.github/actions/prepare-nix/action.yml)
- [.github/actions/publish-bazel-test-results/action.yml](.github/actions/publish-bazel-test-results/action.yml)
- [.github/workflows/bitstream.yml](.github/workflows/bitstream.yml)
- [.github/workflows/cherrypick.yml](.github/workflows/cherrypick.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/fpga.yml](.github/workflows/fpga.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/nix-cache.yml](.github/workflows/nix-cache.yml)
- [.github/workflows/pr_change_check.yml](.github/workflows/pr_change_check.yml)
- [BUILD.bazel](BUILD.bazel)
- [ci/jobs/quick-lint.sh](ci/jobs/quick-lint.sh)
- [ci/jobs/slow-lint.sh](ci/jobs/slow-lint.sh)
- [ci/lint/lib.sh](ci/lint/lib.sh)
- [ci/lint/ruff-ci.toml](ci/lint/ruff-ci.toml)
- [ci/lint/run.sh](ci/lint/run.sh)
- [ci/scripts/exec-check.sh](ci/scripts/exec-check.sh)
- [ci/scripts/sanitize-xml.py](ci/scripts/sanitize-xml.py)
- [ci/scripts/slang-lint.sh](ci/scripts/slang-lint.sh)
- [ci/scripts/validate_testplans.sh](ci/scripts/validate_testplans.sh)
- [hw/tool_requirements.py](hw/tool_requirements.py)
- [third_party/README.md](third_party/README.md)
- [util/get_workspace_status.sh](util/get_workspace_status.sh)
- [util/sh/scripts/run-shellcheck.sh](util/sh/scripts/run-shellcheck.sh)

</details>



## Purpose and Scope

This page documents the GitHub Actions CI/CD configuration for OpenTitan, encompassing workflow YAML files under `.github/workflows/` `[.github/workflows/ci.yml:1-18]`, reusable composite actions under `.github/actions/` `[.github/actions/prepare-env/action.yml:1-33]`, and runner scripts under `ci/lint/` and `ci/scripts/` `[ci/lint/run.sh:1-33]`. It details trigger conditions, parallel lint job structures anchored by the categorized lint runner `[ci/lint/run.sh:6-33]`, test infrastructure execution via reusable workflows (`fpga.yml`, `bitstream.yml`), environment preparation (`prepare-env`), and test result publishing (`publish-bazel-test-results`).

---

## Workflow Files and Triggers

OpenTitan relies on several primary workflow files for continuous integration, nightly regressions, and auxiliary maintenance tasks.

| File | Trigger Conditions | Purpose |
|---|---|---|
| `.github/workflows/ci.yml` | `pull_request`, `push`, `merge_group` | Main CI pipeline, linting, simulation, and FPGA gating checks |
| `.github/workflows/nightly.yml` | Schedule cron (`01:00` UTC), `workflow_dispatch` | Extended nightly regressions and cryptographic stress suites |
| `.github/workflows/bitstream.yml` | `workflow_call` | Reusable FPGA bitstream build and caching workflow |
| `.github/workflows/fpga.yml` | `workflow_call` | Reusable FPGA test execution engine |
| `.github/workflows/cherrypick.yml` | `pull_request_target` (`closed`, `labeled`) | Automated backporting of merged pull requests |
| `.github/workflows/pr_change_check.yml` | `pull_request_target` | Verification of PR changes against structural `BLOCKFILE` policies |

Sources: `[.github/workflows/ci.yml:6-18]`, `[.github/workflows/nightly.yml:6-16]`, `[.github/workflows/bitstream.yml:5-8]`, `[.github/workflows/fpga.yml:5-8]`, `[.github/workflows/cherrypick.yml:6-9]`, `[.github/workflows/pr_change_check.yml:4-8]`

Concurrency rules are enforced across PRs to cancel outdated runs when new commits are pushed, using `${{ github.workflow }}-${{ github.ref }}` with `cancel-in-progress: true` for pull requests `[.github/workflows/ci.yml:24-27]`.

---

## Categorized Lint Architecture

Linting in OpenTitan is structured into independent, parallel categories defined in `ci/lint/run.sh` and mirrored as individual GitHub Actions jobs in `ci.yml` `[.github/workflows/ci.yml:34-177]`, `[ci/lint/run.sh:6-33]`. Developers can replicate exact CI checks locally by executing `nix run .#lint -- <category>` `[ci/lint/run.sh:6-7]`.

**Diagram: Lint Pipeline Code Entity Bridge**
```mermaid
flowchart TD
    subgraph "CI Workflow Space [.github/workflows/ci.yml]"
        LH["lint_hygiene"]
        LG["lint_gen"]
        LHW["lint_hw"]
        LS["lint_slang"]
        LB["lint_bazel"]
        QL["lint_quick"]
    end

    subgraph "Runner Script Space [ci/lint/run.sh]"
        CH["cat_hygiene()"]
        CG["cat_gen()"]
        CHW["cat_hw()"]
        CS["cat_slang()"]
        CBA["cat_bazel()"]
    end

    subgraph "Execution Scripts [ci/scripts/]"
        SH1["lint-commits.sh\npython-lint.sh\nmypy.sh"]
        SH2["check-generated.sh\ncheck-vendoring.sh"]
        SH3["Verible + Countermeasures"]
        SH4["Slang Elaboration"]
        SH5["Bazel Graph / Alerts"]
    end

    LH --> CH --> SH1
    LG --> CG --> SH2
    LHW --> CHW --> SH3
    LS --> CS --> SH4
    LB --> CBA --> SH5

    LH --> QL
    LG --> QL
    LHW --> QL
    LS --> QL
    LB --> QL
```
Sources: `[.github/workflows/ci.yml:50-161]`, `[ci/lint/run.sh:84-137]`, `[ci/scripts/exec-check.sh:1-1]`

### Lint Categories

1. **`lint_hygiene` (`cat_hygiene`)**: Performs text, metadata, and Python checks (e.g., commit messages, executable bits, ASCII compliance, ruff, mypy, testplan schemas) `[.github/workflows/ci.yml:50-64]`, `[ci/lint/run.sh:84-97]`.
2. **`lint_gen` (`cat_gen`)**: Verifies that generated and vendored files are clean and up to date relative to their sources `[.github/workflows/ci.yml:65-77]`, `[ci/lint/run.sh:102-122]`. In CI, `OT_DESTRUCTIVE=1` is passed to allow `check-generated.sh` to reset the tree `[ci/lint/run.sh:111-112]`.
3. **`lint_hw` (`cat_hw`)**: Executes per-top Verible and countermeasure verification across target architectures (`earlgrey`, `darjeeling`) `[.github/workflows/ci.yml:79-92]`, `[ci/lint/run.sh:43]`.
4. **`lint_slang` (`cat_slang`)**: Runs system verilog slang linting and elaboration per top `[.github/workflows/ci.yml:93-107]`, `[ci/lint/run.sh:20]`.
5. **`lint_sv_sweep`**: Performs a whole-tree Verible sweep over `.sv` and `.v` files not reached by per-top configs (advisory only, `continue-on-error: true`) `[.github/workflows/ci.yml:117-128]`.
6. **`lint_bazel` (`cat_bazel`)**: Validates Bazel graph hygiene, link checking, and alert classification across groups (`graph`, `alerts`) `[.github/workflows/ci.yml:139-161]`, `[ci/lint/run.sh:23-24]`.
7. **`quick_lint`**: An aggregator job depending on all other lint checks with `if: ${{ !cancelled() }}` to ensure a unified status check for branch protections `[.github/workflows/ci.yml:171-178]`.

Sources: `[.github/workflows/ci.yml:50-178]`, `[ci/lint/run.sh:6-122]`

---

## Reusable Composite Actions

OpenTitan defines composite actions under `.github/workflows/` and `.github/actions/` to standardize environment setup and result reporting.

### `prepare-env`

Path: `[.github/actions/prepare-env/action.yml:1-151]`

The `prepare-env` action configures system dependencies, Python environments using `uv`, Google Cloud authentication, and Bazel caching.

**Diagram: prepare-env Composite Action Execution Flow**
```mermaid
flowchart TD
    S1["Install apt packages\n(apt-requirements.txt)"] --> S2["Setup astral-sh/setup-uv\n(v0.7.14)"]
    S2 --> S3["Install Python 3.10 & create venv\n(~/.local/share/venv)"]
    S3 --> S4["Install Python dependencies\n(uv pip install --require-hashes)"]
    S4 --> S5{"install-verible == true?"}
    S5 -- Yes --> S6["Download & extract Verible tarball\n(chipsalliance/verible)"]
    S5 -- No --> S7{"Event != PR &&\nservice_account_json provided?"}
    S6 --> S7
    S7 -- Yes --> S8["google-github-actions/auth\nMove credentials out of workspace"]
    S8 --> S9["Configure ~/.bazelrc\n(Inject OSVersion & remote cache credentials)"]
    S7 -- No --> S9
    S9 --> S10["Install merge-junit v0.2.1\n(SHA256 verified)"]
```
Sources: `[.github/actions/prepare-env/action.yml:31-151]`

Key implementation aspects of `prepare-env`:
- **Python Management:** Utilizes `astral-sh/setup-uv` with requirement hashing pinned against `pyproject.toml` and `python-requirements.txt` `[.github/actions/prepare-env/action.yml:41-48]`.
- **GCP Authentication:** For non-PR events with credentials supplied, authenticates via service account JSON and moves credentials outside the workspace to prevent accidental leakages during bucket uploads `[.github/actions/prepare-env/action.yml:82-104]`.
- **Bazel Configuration:** Copies `ci/.bazelrc` to `~/.bazelrc`, injecting the host operating system version (`lsb_release -ds`) into `remote_default_exec_properties` to avoid cross-OS cache collisions `[.github/actions/prepare-env/action.yml:109-117]`.

Sources: `[.github/actions/prepare-env/action.yml:1-151]`

### `publish-bazel-test-results`

Path: `[.github/actions/publish-bazel-test-results/action.yml:1-76]`

Consolidates test outputs into a single report and publishes results to Google Cloud Storage and GitHub Actions summaries.

1. **Merge JUnit Reports:** Locates all `test.xml` files beneath `bazel-out/` and merges them via `merge-junit` `[.github/actions/publish-bazel-test-results/action.yml:28-37]`.
2. **Sanitize Reports:** Invokes `./ci/scripts/sanitize-xml.py` to strip invalid XML characters or non-UTF-8 sequences `[.github/actions/publish-bazel-test-results/action.yml:43-46]`.
3. **Host Attribution:** Injects runner metadata using `xmlstarlet` `[.github/actions/publish-bazel-test-results/action.yml:48-51]`.
4. **Publishing:** Uploads artifacts, pushes XML reports to `gs://opentitan-test-results/` if `upload-to-bucket` is enabled, and generates a summary via `mikepenz/action-junit-report` `[.github/actions/publish-bazel-test-results/action.yml:53-76]`.

Sources: `[.github/actions/publish-bazel-test-results/action.yml:1-76]`

---

## Build and Test Workflows (`fpga.yml`, `bitstream.yml`, `nightly.yml`)

### FPGA Bitstream and Test Integration

FPGA tests rely on pre-built or dynamically generated bitstreams. The reusable workflow `bitstream.yml` evaluates path-based build strategies using `ci/scripts/get-bitstream-strategy.sh` `[.github/workflows/bitstream.yml:36-53]`. If cached artifacts are available, it extracts them; otherwise, it invokes Vivado synthesis and implementation targets `[.github/workflows/bitstream.yml:54-86]`.

Test jobs (`fpga.yml`) configure tag filters, download bitstream artifacts, update HyperDebug firmware if required, query Bazel test targets via `ci/scripts/run-bazel-test-query.sh`, and execute tests using `ci/scripts/run-fpga-tests.sh` `[.github/workflows/fpga.yml:88-155]`.

Sources: `[.github/workflows/fpga.yml:1-172]`, `[.github/workflows/bitstream.yml:1-119]`

### Nightly Regressions (`nightly.yml`)

The nightly workflow runs scheduled regression suites at 01:00 UTC and supports manual dispatches `[.github/workflows/nightly.yml:6-16]`:
- **CW340 FPGA Test Suites:** Executes full test collections across Test ROM, ROM, ROM_EXT, and SiVal configurations with artifact uploading enabled and test result caching disabled (`cache_test_results: false`) `[.github/workflows/nightly.yml:35-120]`.
- **Slow OTBN Cryptographic Tests:** Runs extended cryptographic test targets under `//sw/otbn/crypto/...` with a 180-minute timeout `[.github/workflows/nightly.yml:121-144]`.
- **OTBN Panopticon Nightly:** Evaluates fault injection (FI) and side-channel analysis (TVLA) targets under `//sw/device/tests/penetrationtests/...` and `//sw/otbn/crypto/tests/fi/...` with a 300-minute timeout `[.github/workflows/nightly.yml:145-180]`.

Sources: `[.github/workflows/nightly.yml:1-180]`

---

## Script Helpers and Supporting Utilities

CI scripts under `ci/scripts/` provide robust encapsulation for complex shell operations.

| Script | Calling Workflow / Action | Purpose |
|---|---|---|
| `ci/scripts/run-fpga-tests.sh` | `fpga.yml` | Sets up FPGA interface environment and executes Bazel test targets via `--run_under=//ci/scripts:run_test` |
| `ci/scripts/run_test.sh` | Bazel `--run_under` wrapper | Wraps each test execution in GitHub Actions group folding markers (`::group::`) |
| `ci/scripts/get-bitstream-strategy.sh` | `bitstream.yml` | Determines whether to use cached bitstreams or run Vivado based on git diff paths |
| `ci/scripts/check-pr-changes-allowed.py` | `pr_change_check.yml` | Validates pull request modifications against `BLOCKFILE` rules |

Sources: `[ci/scripts/run-fpga-tests.sh:1-58]`, `[.github/workflows/fpga.yml:141-155]`, `[.github/workflows/bitstream.yml:36-53]`, `[.github/workflows/pr_change_check.yml:42-48]`

---
Sources: `[.github/workflows/ci.yml:1-647]`, `[.github/workflows/nightly.yml:1-180]`, `[.github/actions/prepare-env/action.yml:1-151]`, `[.github/actions/publish-bazel-test-results/action.yml:1-76]`, `[ci/lint/run.sh:1-137]`

---

# Page: Bitstream Management and Caching

# Bitstream Management and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [.github/workflows/monthly.yml](.github/workflows/monthly.yml)
- [ci/scripts/test-airgapped-build.sh](ci/scripts/test-airgapped-build.sh)
- [doc/contributing/bazel_notes.md](doc/contributing/bazel_notes.md)
- [doc/contributing/fpga/debugging_with_ila.md](doc/contributing/fpga/debugging_with_ila.md)
- [doc/contributing/fpga/get_a_board.md](doc/contributing/fpga/get_a_board.md)
- [doc/contributing/fpga/ref_manual_fpga.md](doc/contributing/fpga/ref_manual_fpga.md)
- [doc/contributing/sw/README.md](doc/contributing/sw/README.md)
- [doc/contributing/system_list.md](doc/contributing/system_list.md)
- [doc/getting_started/README.md](doc/getting_started/README.md)
- [doc/getting_started/build_sw.md](doc/getting_started/build_sw.md)
- [doc/getting_started/ci_fpga_bistream_archive_artifact.png](doc/getting_started/ci_fpga_bistream_archive_artifact.png)
- [doc/getting_started/cw340-bottom-lowres.webp](doc/getting_started/cw340-bottom-lowres.webp)
- [doc/getting_started/cw340-bottom.webp](doc/getting_started/cw340-bottom.webp)
- [doc/getting_started/cw340-top-lowres.webp](doc/getting_started/cw340-top-lowres.webp)
- [doc/getting_started/cw340-top.webp](doc/getting_started/cw340-top.webp)
- [doc/getting_started/hyperdebug_setup.webp](doc/getting_started/hyperdebug_setup.webp)
- [doc/getting_started/install_vivado/README.md](doc/getting_started/install_vivado/README.md)
- [doc/getting_started/setup_fpga.md](doc/getting_started/setup_fpga.md)
- [doc/getting_started/setup_verilator.md](doc/getting_started/setup_verilator.md)
- [doc/getting_started/using_openocd.md](doc/getting_started/using_openocd.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [hw/bitstream/BUILD](hw/bitstream/BUILD)
- [hw/bitstream/cw340/BUILD](hw/bitstream/cw340/BUILD)
- [hw/bitstream/vivado/BUILD](hw/bitstream/vivado/BUILD)
- [hw/ip/usbdev/doc/programmers_guide.md](hw/ip/usbdev/doc/programmers_guide.md)
- [hw/top_earlgrey/util/vivado_hook_synth_design_pre.tcl](hw/top_earlgrey/util/vivado_hook_synth_design_pre.tcl)
- [hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl](hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl)
- [hw/top_earlgrey/util/vivado_setup_hooks.tcl](hw/top_earlgrey/util/vivado_setup_hooks.tcl)
- [rules/bitstreams.bzl](rules/bitstreams.bzl)
- [rules/fusesoc.bzl](rules/fusesoc.bzl)
- [rules/nonhermetic.bzl](rules/nonhermetic.bzl)
- [rules/opentitan/static_library.bzl](rules/opentitan/static_library.bzl)
- [rules/scripts/bitstreams_workspace.py](rules/scripts/bitstreams_workspace.py)
- [rules/scripts/bitstreams_workspace_test.py](rules/scripts/bitstreams_workspace_test.py)
- [rules/tock.bzl](rules/tock.bzl)
- [rules/ujson.bzl](rules/ujson.bzl)
- [signing/tokens/BUILD](signing/tokens/BUILD)
- [sw/device/lib/dif/dif_rv_core_ibex.c](sw/device/lib/dif/dif_rv_core_ibex.c)
- [sw/device/silicon_creator/rom/doc/e2e_tests.md](sw/device/silicon_creator/rom/doc/e2e_tests.md)
- [sw/device/tests/doc/sival/README.md](sw/device/tests/doc/sival/README.md)
- [third_party/hsm/BUILD.opensc.bazel](third_party/hsm/BUILD.opensc.bazel)
- [third_party/rust/BUILD](third_party/rust/BUILD)
- [third_party/rust/extensions.bzl](third_party/rust/extensions.bzl)
- [third_party/tock/BUILD](third_party/tock/BUILD)
- [tool_data.json](tool_data.json)
- [util/prep-bazel-airgapped-build.sh](util/prep-bazel-airgapped-build.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

Synthesizing a complete OpenTitan FPGA bitstream using Xilinx Vivado from scratch is computationally expensive, taking upwards of four hours. To streamline developer iteration and continuous integration pipelines, OpenTitan implements a robust bitstream management and caching infrastructure. Pre-built bitstreams are published to a public Google Cloud Storage (GCS) bucket (`gs://opentitan-bitstreams/`) and integrated directly into the Bazel build system via the `@bitstreams` repository rule and the `bitstreams_workspace.py` cache manager [doc/getting_started/setup_fpga.md:35-38](), [rules/bitstreams.bzl:51-114]().

This page details the FPGA bitstream build workflow, Vivado compilation for boards such as the CW340, GCS bucket caching mechanisms, repository rule implementation, and how cached or locally synthesized bitstreams feed downstream FPGA test pipelines [doc/getting_started/setup_fpga.md:20-91](), [rules/bitstreams.bzl:5-49]().

Sources: [doc/getting_started/setup_fpga.md:20-91](), [rules/bitstreams.bzl:5-49]()

---

## Architecture and Data Flow

The bitstream management system bridges remote cloud storage with local Bazel workspaces. When a Bazel target depends on an FPGA bitstream, the `@bitstreams` repository rule (`_bitstreams_repo_impl`) invokes the Python script `rules/scripts/bitstreams_workspace.py` to inspect local cache states, validate or download remote archives, and generate Bazel build file targets [rules/bitstreams.bzl:51-83]().

```mermaid
graph TB
    subgraph "Code Entity Space: Remote & Local Storage"
        GCS["GCS Bucket<br/>gs://opentitan-bitstreams/"]
        LOCAL_CACHE["Local Cache Directory<br/>~/.cache/opentitan-bitstreams/cache/"]
        MANIFEST_JSON["manifest.json<br/>(Schema v2-3)"]
    end

    subgraph "Code Entity Space: Repository Rules & Scripts"
        BITSTREAMS_REPO["repository_rule: _bitstreams_repo_impl<br/>(rules/bitstreams.bzl)"]
        CACHE_MANAGER["class: BitstreamCache<br/>(rules/scripts/bitstreams_workspace.py)"]
        BAZEL_EXT["External Repository: @bitstreams<br/>(Generated BUILD.bazel)"]
    end

    subgraph "Code Entity Space: Build & FuseSoC Rules"
        FUSESOC_BUILD["rule: fusesoc_hash_and_build<br/>(rules/fusesoc.bzl)"]
        VIVADO_TARGET["Vivado Synth Target<br/>//hw/bitstream/vivado:fpga_cw340"]
    end

    GCS -->|"HTTP/HTTPS Download"| CACHE_MANAGER
    CACHE_MANAGER -->|"Populates"| LOCAL_CACHE
    LOCAL_CACHE -->|"Contains"| MANIFEST_JSON
    BITSTREAMS_REPO -->|"Executes"| CACHE_MANAGER
    CACHE_MANAGER -->|"Generates filegroups"| BAZEL_EXT
    BAZEL_EXT -->|"Supplies bitstream targets"| FUSESOC_BUILD
    VIVADO_TARGET -->|"Produces fresh bitstream & MMI"| FUSESOC_BUILD
```

Sources: [rules/bitstreams.bzl:51-144](), [rules/scripts/bitstreams_workspace.py:98-150]()

---

## Cache Storage Structure and Manifests

Remote bitstream archives and local caches follow a strict hierarchical structure. Each Git commit or build cycle publishes a gzipped tarball (`bitstream-{git-hash}.tar.gz`) containing a root `manifest.json` file and design-specific subdirectories [rules/bitstreams.bzl:18-36]().

### GCS and Local Directory Layout
- `gs://opentitan-bitstreams/master/bitstream-{git-hash}.tar.gz` [doc/getting_started/setup_fpga.md:37]()
- `gs://opentitan-bitstreams/master/latest.txt` [doc/getting_started/setup_fpga.md:53]()
- `~/.cache/opentitan-bitstreams/cache/{git-hash}/` [rules/scripts/bitstreams_workspace.py:150-153]()

### Manifest Schema and Fragment Rules
The `manifest.json` file adheres to schema versions 2 and 3, defining design attributes, build identifiers, and relative paths to bitstreams (`.bit`) and memory map information (`.mmi`) files [rules/scripts/bitstreams_workspace.py:24-37](), [rules/bitstreams.bzl:35-49](). 

Bazel exposes `bitstream_manifest_fragment` and `bitstreams_fragment_from_manifest` to split or merge individual design fragments, enabling mix-and-match caching workflows where unchanged bitstreams bypass recompilation [rules/bitstreams.bzl:39-49]().

Sources: [doc/getting_started/setup_fpga.md:35-53](), [rules/scripts/bitstreams_workspace.py:24-37](), [rules/bitstreams.bzl:39-49]()

---

## Vivado Bitstream Build Workflow

When local synthesis is required (e.g., to validate custom RTL modifications), Bazel delegates execution to FuseSoC via the `fusesoc_hash_and_build` rule defined in `rules/fusesoc.bzl` [doc/getting_started/setup_fpga.md:73-85](), [rules/fusesoc.bzl:152-176]().

```mermaid
graph TD
    subgraph "Code Entity Space: Build Invocation"
        BAZEL_CMD["bazel build //hw/bitstream/vivado:fpga_cw340"]
        BUILD_RULE["fusesoc_hash_and_build<br/>(rules/fusesoc.bzl)"]
        FUSESOC_EXE["executable: _fusesoc<br/>(//util:fusesoc_build)"]
    end

    subgraph "Code Entity Space: Vivado Execution Flow"
        VIVADO_SETUP["vivado_setup_hooks.tcl<br/>(-flatten_hierarchy full)"]
        SYNTH["Synthesis & Implementation<br/>(RuntimeOptimized / Quick)"]
        PRE_HOOK["vivado_hook_write_bitstream_pre.tcl<br/>(Timing checks & MMI generation)"]
        BITSTREAM_OUT["chip_earlgrey_cw340_0.1.bit<br/>memories.mmi"]
    end

    BAZEL_CMD --> BUILD_RULE
    BUILD_RULE --> FUSESOC_EXE
    FUSESOC_EXE --> VIVADO_SETUP
    VIVADO_SETUP --> SYNTH
    SYNTH --> PRE_HOOK
    PRE_HOOK --> BITSTREAM_OUT
```

### CW340 Optimized Synthesis Flow
The CW340 bitstream target is optimized for faster turnaround times via configuration scripts in `hw/top_earlgrey/util/vivado_setup_hooks.tcl` [doc/getting_started/setup_fpga.md:95-101]():
- Synthesis flattens the hierarchy (`-flatten_hierarchy full`) with timing-driven optimization disabled (`-no_timing_driven`) [doc/getting_started/setup_fpga.md:96]().
- `opt_design` employs the `RuntimeOptimized` directive [doc/getting_started/setup_fpga.md:97]().
- `place_design` utilizes the non-timing-driven `Quick` directive, and `phys_opt_design` is omitted [doc/getting_started/setup_fpga.md:98-99]().
- `route_design` executes with standard timing-driven parameters to ensure the final netlist meets timing constraints [doc/getting_started/setup_fpga.md:100]().
- Pre-bitstream hooks (`hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl`) verify timing slacks, run `phys_opt_design -directive AggressiveExplore` if minor violations occur, and generate memory map (`.mmi`) files [hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl:8-33, 133]().

Sources: [doc/getting_started/setup_fpga.md:73-107](), [rules/fusesoc.bzl:152-176](), [hw/bitstream/vivado/BUILD:41-66](), [hw/top_earlgrey/util/vivado_hook_write_bitstream_pre.tcl:8-133]()

---

## `bitstreams_workspace.py` Implementation & Cache Manager

The core management logic resides in `rules/scripts/bitstreams_workspace.py`, structured around the `BitstreamCache` class [rules/scripts/bitstreams_workspace.py:142-350]().

### Key Classes and Methods
- **`BitstreamCache.__init__(bucket_url, cachedir, latest_update, offline)`**: Initializes cache directory paths, manifest parsing schemas, and HTTP connection contexts [rules/scripts/bitstreams_workspace.py:144-159]().
- **`BitstreamCache.SslContext()`**: An `@lru_cache` decorated helper that provisions a reliable SSL verification context, falling back to system CA bundle paths (`CA_BUNDLE_PATHS`) if Python's hermetic runtime lacks default trust stores [rules/scripts/bitstreams_workspace.py:49-87]().
- **`bitstreams_repo` Repository Rule (`rules/bitstreams.bzl`)**: Reads environment variables like `BAZEL_BITSTREAMS_CACHE` and `BITSTREAM`, executes the cache manager Python script, and registers output filegroups [rules/bitstreams.bzl:51-83]().

Sources: [rules/scripts/bitstreams_workspace.py:49-160](), [rules/bitstreams.bzl:51-144]()

---

## Airgapped Builds and Caching Support

For offline or airgapped environments where external HTTPS requests to GCS are blocked, OpenTitan provides helper scripts to bundle and verify dependencies [util/prep-bazel-airgapped-build.sh:1-39]().

- **`util/prep-bazel-airgapped-build.sh`**: Prepares a local directory (`bazel-airgapped/`) containing Bazel binaries, offline vendor directories, and the latest bitstream cache archive extracted from system caches [util/prep-bazel-airgapped-build.sh:13-18, 120-145]().
- **`ci/scripts/test-airgapped-build.sh`**: Validates airgapped builds inside a restricted network namespace (`unshare -rnm`), invoking Bazel with `--repository_cache`, `--vendor_dir`, and `BITSTREAM="--offline latest"` flags [ci/scripts/test-airgapped-build.sh:27-42]().

Sources: [util/prep-bazel-airgapped-build.sh:1-155](), [ci/scripts/test-airgapped-build.sh:1-48]()

---

# Page: FPGA Testing Pipeline

# FPGA Testing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/prepare-env/action.yml](.github/actions/prepare-env/action.yml)
- [.github/actions/prepare-nix/action.yml](.github/actions/prepare-nix/action.yml)
- [.github/actions/publish-bazel-test-results/action.yml](.github/actions/publish-bazel-test-results/action.yml)
- [.github/workflows/bitstream.yml](.github/workflows/bitstream.yml)
- [.github/workflows/cherrypick.yml](.github/workflows/cherrypick.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/fpga.yml](.github/workflows/fpga.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/nix-cache.yml](.github/workflows/nix-cache.yml)
- [.github/workflows/pr_change_check.yml](.github/workflows/pr_change_check.yml)
- [BUILD.bazel](BUILD.bazel)
- [ci/jobs/quick-lint.sh](ci/jobs/quick-lint.sh)
- [ci/jobs/slow-lint.sh](ci/jobs/slow-lint.sh)
- [ci/lint/lib.sh](ci/lint/lib.sh)
- [ci/lint/ruff-ci.toml](ci/lint/ruff-ci.toml)
- [ci/lint/run.sh](ci/lint/run.sh)
- [ci/scripts/exec-check.sh](ci/scripts/exec-check.sh)
- [ci/scripts/sanitize-xml.py](ci/scripts/sanitize-xml.py)
- [ci/scripts/slang-lint.sh](ci/scripts/slang-lint.sh)
- [ci/scripts/validate_testplans.sh](ci/scripts/validate_testplans.sh)
- [hw/tool_requirements.py](hw/tool_requirements.py)
- [hw/top_earlgrey/data/chip_testplan.hjson](hw/top_earlgrey/data/chip_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_adc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson](hw/top_earlgrey/data/ip/chip_alert_handler_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_clkmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson](hw/top_earlgrey/data/ip/chip_kmac_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_lc_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_otp_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson](hw/top_earlgrey/data/ip/chip_rom_ctrl_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson](hw/top_earlgrey/data/ip/chip_rstmgr_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_core_ibex_testplan.hjson)
- [hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson](hw/top_earlgrey/data/ip/chip_rv_dm_testplan.hjson)
- [hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson](hw/top_earlgrey/dv/chip_manuf_ate_tests.hjson)
- [hw/top_earlgrey/dv/chip_sim_cfg.hjson](hw/top_earlgrey/dv/chip_sim_cfg.hjson)
- [hw/top_earlgrey/dv/env/chip_env.core](hw/top_earlgrey/dv/env/chip_env.core)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_base_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv](hw/top_earlgrey/dv/env/seq_lib/chip_vseq_list.sv)
- [sw/device/tests/BUILD](sw/device/tests/BUILD)
- [sw/device/tests/clkmgr_off_peri_test.c](sw/device/tests/clkmgr_off_peri_test.c)
- [sw/device/tests/clkmgr_off_trans_impl.c](sw/device/tests/clkmgr_off_trans_impl.c)
- [sw/device/tests/rv_core_ibex_mcounteren_writable_test.c](sw/device/tests/rv_core_ibex_mcounteren_writable_test.c)
- [sw/device/tests/sival/BUILD](sw/device/tests/sival/BUILD)
- [third_party/README.md](third_party/README.md)
- [util/get_workspace_status.sh](util/get_workspace_status.sh)
- [util/sh/scripts/run-shellcheck.sh](util/sh/scripts/run-shellcheck.sh)

</details>



## Purpose and Scope

This page documents the FPGA hardware test execution pipeline: how tests are selected by tag, dispatched to physical FPGA boards, validated for complete coverage, and reported. It covers the `fpga.yml` workflow, the `run-fpga-tests.sh` execution script, `opentitantool` integration, tag-based routing of test targets to CI jobs, test result publication, and the `verify_fpga_jobs` coverage check.

For how FPGA bitstreams are built and cached before these jobs run, see [Bitstream Management and Caching](#7.2). For how individual test targets declare FPGA execution environments and `fpga_params`, see [Execution Environments](#2.3). For the GitHub Actions CI pipeline that calls these jobs, see [GitHub Actions Workflows](#7.1).

---

## Pipeline Architecture

The FPGA pipeline sits downstream of the bitstream build step. Each bitstream is consumed by parallel test jobs per board, followed by a coverage gate job (`verify_fpga_jobs`).

**CI job dependency graph bridging natural language to code entities:**

```mermaid
flowchart LR
    subgraph "Bitstream Workflow [.github/workflows/bitstream.yml]"
        BS310["chip_earlgrey_cw310_hyperdebug"]
        BS340["chip_earlgrey_cw340"]
    end

    subgraph "CW310 FPGA Jobs [.github/workflows/fpga.yml]"
        TR310["execute_test_rom_fpga_tests_cw310"]
        R310["execute_rom_fpga_tests_cw310"]
        RE310["execute_rom_ext_fpga_tests_cw310"]
        SV310["execute_sival_fpga_tests_cw310"]
        SVRE310["execute_sival_rom_ext_fpga_tests_cw310"]
        MF310["execute_manuf_fpga_tests_cw310"]
    end

    subgraph "CW340 FPGA Jobs [.github/workflows/fpga.yml]"
        TR340["execute_test_rom_fpga_tests_cw340"]
        R340["execute_rom_fpga_tests_cw340"]
        RE340["execute_rom_ext_fpga_tests_cw340"]
        SV340["execute_sival_fpga_tests_cw340"]
        SVRE340["execute_sival_rom_ext_fpga_tests_cw340"]
        MF340["execute_manuf_fpga_tests_cw340"]
    end

    VFJ["verify_fpga_jobs [.github/workflows/ci.yml]"]

    BS310 --> TR310 & R310 & RE310 & SV310 & SVRE310 & MF310
    BS340 --> TR340 & R340 & RE340 & SV340 & SVRE340 & MF340
    TR310 & R310 & RE310 & SV310 & SVRE310 & MF310 --> VFJ
    TR340 & R340 & RE340 & SV340 & SVRE340 & MF340 --> VFJ
```

Sources: [.github/workflows/ci.yml:1-178](), [.github/workflows/bitstream.yml:1-118](), [.github/workflows/fpga.yml:1-171]()

---

## The `fpga.yml` Reusable Workflow

[.github/workflows/fpga.yml:1-171]() is declared as `workflow_call`, invoked by both `ci.yml` and `nightly.yml`. It runs on a self-hosted runner matched by `[ubuntu-22.04-fpga, "${{ inputs.board }}"]`.

### Inputs

| Input | Required | Default | Description |
|---|---|---|---|
| `job_name` | yes | — | Used for artifact and result naming |
| `bitstream` | yes | — | Name of the bitstream artifact to download |
| `board` | yes | — | Self-hosted runner label: `cw310` or `cw340` |
| `interface` | yes | — | Transport ID passed to `opentitantool`: `hyper310` or `cw340` |
| `tag_filters` | no | `""` | Bazel `--test_tag_filters` string |
| `targets` | no | `//... @manufacturer_test_hooks//...` | Bazel target(s) to look for tests in |
| `timeout` | no | `60` | Job timeout in minutes |
| `vivado_version` | no | `2021.1` | Vivado version to load |
| `cache_test_results` | no | `true` | Skip tests that previously passed and were cached by Bazel |
| `upload_to_bucket` | no | `false` | Whether to upload FPGA results to Google Cloud Bucket |
| `bucket_job_folder_name` | no | `fpga` | Google Cloud Bucket folder name for uploaded test results |
| `branch` | no | `github.ref` | Branch to checkout |
| `artifact` | no | `""` | Name of the artifact containing the target file |
| `target_file` | no | `""` | Name of the target file in the artifact |
| `add_default_filters` | no | `true` | Include additional test filters for "manual", "broken", "slow_test", and "skip_in_ci" tests. |

### Job Steps (Summary)

1.  **Checkout** the repository at `inputs.branch`. [.github/workflows/fpga.yml:83-87]()
2.  **Prepare environment** via `./.github/actions/prepare-env`. [.github/workflows/fpga.yml:88-91]()
3.  **Download bitstream** artifact via `./.github/actions/download-partial-build-bin` using `inputs.bitstream` as the job pattern. [.github/workflows/fpga.yml:92-96]()
4.  **Download job target file** if `inputs.artifact` is provided, otherwise **Create target list** using `inputs.tag_filters` and `inputs.targets` via `ci/scripts/run-bazel-test-query.sh`. [.github/workflows/fpga.yml:98-126]()
5.  **Upload target pattern file** as an artifact named `<job_name>-targets` (consumed by `verify_fpga_jobs`). [.github/workflows/fpga.yml:127-133]()
6.  **Update hyperdebug firmware** if the interface is `hyper310` or `cw340`. [.github/workflows/fpga.yml:134-140]()
7.  **Execute tests** by invoking `ci/scripts/run-fpga-tests.sh` with the interface name and the generated target pattern file. [.github/workflows/fpga.yml:141-156]()
8.  **Publish test results** via `./.github/actions/publish-bazel-test-results`. [.github/workflows/fpga.yml:157-171]()

Sources: [.github/workflows/fpga.yml:1-171]()

---

## The `run-fpga-tests.sh` Script and `opentitantool` Integration

The script `ci/scripts/run-fpga-tests.sh` executes on the physical FPGA runner. It coordinates with `opentitantool` to prepare the hardware, reset microcontrollers, and execute Bazel tests against the target bitstream.

**Execution flow and tool interaction:**

```mermaid
graph TD
    A["run-fpga-tests.sh"] --> B["Stage bitstreams in ~/.cache/opentitan-bitstreams/cache/ci_bitstreams"]
    B --> C["Export BITSTREAM=--offline --list ci_bitstreams"]
    C --> D["Register EXIT trap for opentitantool reset-sam3x"]
    D --> E["opentitantool fpga set-pll"]
    E --> F["opentitantool fpga clear-bitstream"]
    F --> G["opentitantool fpga get-sam3x-fw-version"]
    G --> H["bazelisk.sh test --target_pattern_file=<target_pattern_file>"]
    H --> I{Tests pass or fail?}
    I -->|Fail/Exit| J["Trigger EXIT trap: opentitantool fpga reset-sam3x"]
    I -->|Success| K["Complete"]
```

### Bitstream Staging
The script maps the interface argument to a source directory under `BIN_DIR`:
- `cw340` maps to `chip_earlgrey_cw340`.
- `hyper310` maps to `chip_earlgrey_cw310_hyperdebug`.
- `cw310` maps to `chip_earlgrey_cw310`.

Files are staged into the local cache directory so Bazel runs offline using `--offline --list ci_bitstreams`.

### SAM3U Reset Trap
The CW310 board utilizes a SAM3U microcontroller for USB-serial bridging. If a test crashes mid-execution, the microcontroller state must be recovered. An `EXIT` trap invokes `opentitantool fpga reset-sam3x`. For HyperDebug backends, this command fails safely and is ignored.

Sources: [.github/workflows/fpga.yml:141-156]()

---

## Test Tag System and Job Categories

Test targets are routed to FPGA jobs by Bazel tags. The `tag_filters` input maps directly to Bazel's `--test_tag_filters`. Comma-separated positive tags are OR'd; tags prefixed with `-` are exclusions.

### Job-to-Tag Mapping

| Job | Board | `tag_filters` |
|---|---|---|
| `execute_test_rom_fpga_tests_cw310` | CW310 | `cw310_test_rom` |
| `execute_rom_fpga_tests_cw310` | CW310 | `cw310_rom_with_fake_keys,cw310_rom_with_real_keys,-manuf` |
| `execute_rom_ext_fpga_tests_cw310` | CW310 | `cw310_rom_ext` |
| `execute_sival_fpga_tests_cw310` | CW310 | `cw310_sival,-manuf` |
| `execute_sival_rom_ext_fpga_tests_cw310` | CW310 | `cw310_sival_rom_ext` |
| `execute_manuf_fpga_tests_cw310` | CW310 | `manuf,-cw340` |
| `execute_test_rom_fpga_tests_cw340` | CW340 | `cw340_test_rom` |
| `execute_rom_fpga_tests_cw340` | CW340 | `cw340_rom_with_fake_keys,cw340_rom_with_real_keys,-manuf` |
| `execute_rom_ext_fpga_tests_cw340` | CW340 | `cw340_rom_ext` |
| `execute_sival_fpga_tests_cw340` | CW340 | `cw340_sival,-manuf` |
| `execute_sival_rom_ext_fpga_tests_cw340` | CW340 | `cw340_sival_rom_ext` |
| `execute_manuf_fpga_tests_cw340` | CW340 | `manuf,-cw310` |

Sources: [.github/workflows/nightly.yml:35-120]()

### Test Category Semantics

| Tag Prefix | Meaning |
|---|---|
| `*_test_rom` | Runs under `test_rom` (no verified boot, DEV/TEST lifecycle) |
| `*_rom_with_fake_keys` | Runs under production ROM with fake signing keys (RMA lifecycle) |
| `*_rom_with_real_keys` | Runs under production ROM with real signing keys |
| `*_rom_ext` | Exercises the ROM_EXT second-stage bootloader |
| `*_sival` | Silicon Validation: uses provisioned OTP / SiVal owner configuration |
| `*_sival_rom_ext` | SiVal tests that also require ROM_EXT to have been loaded |
| `manuf` | Manufacturing provisioning, individualization, and personalization tests |

### How Tags Reach Test Targets

Tags are assigned when the `opentitan_test` Bazel macro expands an execution environment. Each entry in `exec_env` references an environment target (e.g., `//hw/top_earlgrey:fpga_cw310_sival`), and the environment definition carries the corresponding tag [sw/device/tests/BUILD:66-111]().

**Tag routing from Bazel macro to CI job:**

```mermaid
flowchart TD
    MACRO["opentitan_test(name='aes_smoketest',\nexec_env=EARLGREY_TEST_ENVS) [sw/device/tests/BUILD]"]

    MACRO --> E1["//hw/top_earlgrey:fpga_cw310_rom_with_fake_keys\ntag: cw310_rom_with_fake_keys"]
    MACRO --> E2["//hw/top_earlgrey:fpga_cw310_sival\ntag: cw310_sival"]
    MACRO --> E3["//hw/top_earlgrey:fpga_cw310_sival_rom_ext\ntag: cw310_sival_rom_ext"]
    MACRO --> E4["//hw/top_earlgrey:fpga_cw340_rom_with_fake_keys\ntag: cw340_rom_with_fake_keys"]
    MACRO --> E5["//hw/top_earlgrey:fpga_cw340_sival\ntag: cw340_sival"]

    E1 --> J1["execute_rom_fpga_tests_cw310\n(tag_filters: cw310_rom_with_fake_keys,...)"]
    E2 --> J2["execute_sival_fpga_tests_cw310\n(tag_filters: cw310_sival,-manuf)"]
    E3 --> J3["execute_sival_rom_ext_fpga_tests_cw310\n(tag_filters: cw310_sival_rom_ext)"]
    E4 --> J4["execute_rom_fpga_tests_cw340\n(tag_filters: cw340_rom_with_fake_keys,...)"]
    E5 --> J5["execute_sival_fpga_tests_cw340\n(tag_filters: cw310_sival,-manuf)"]
```

Sources: [sw/device/tests/BUILD:66-111]()

---

## Test Result Publication

Test results generated during execution are formatted as JUnit XML files. The `publish-bazel-test-results` action processes these XML reports, merges them using `merge-junit`, and attaches them to the workflow run. If `upload_to_bucket: true` is configured (such as in nightly runs), the results are archived and uploaded to the designated Google Cloud Storage bucket folder (`bucket_job_folder_name`) [.github/workflows/nightly.yml:172-179]().

Sources: [.github/workflows/nightly.yml:172-179](), [.github/actions/prepare-env/action.yml:128-150]()

---

## The `verify_fpga_jobs` Coverage Check

A verification job runs after all FPGA test groups complete to ensure two core invariants:

1. **No Duplicate Test Runs:** Verifies that no test target is redundantly executed across multiple board or tag filters.
2. **No Missing Test Runs:** Queries Bazel to find all targets matching `fpga,-manual,-broken,-slow_test,-skip_in_ci` and checks that every single one appears in at least one job's target pattern file.

**Coverage check logic:**

```mermaid
flowchart TD
    DL["Download all execute_*-targets artifacts"] --> DUP["Check for duplicates across target_pattern_file.txt files"]
    DUP --> DUPFAIL{"Duplicates found?"}
    DUPFAIL -- "yes" --> FAIL1["FAIL: test ran in 2+ jobs"]
    DUPFAIL -- "no" --> QUERY["Bazel query:\nall tests tagged fpga,-manual,-broken,..."]
    QUERY --> DIFF["Compare set difference against executed tests"]
    DIFF --> MISSFAIL{"Missing tests?"}
    MISSFAIL -- "yes" --> FAIL2["FAIL: test not in any job"]
    MISSFAIL -- "no" --> PASS["PASS: full coverage"]
```

Sources: [.github/workflows/fpga.yml:127-133]()

---

## Nightly Pipeline and Test ROM/ROM_EXT/SiVal/Manufacturing Organization

The nightly workflow [.github/workflows/nightly.yml:1-179]() organizes tests across boards and execution profiles:
- **Test ROM Tests**: Runs tests against `test_rom` without secure boot verification.
- **ROM Tests**: Validates production ROM with fake or real keys.
- **ROM_EXT Tests**: Exercises the second-stage bootloader.
- **SiVal Tests**: Silicon Validation tests utilizing provisioned OTP and SiVal owner configurations.
- **Manufacturing Tests**: Specific provisioning, individualization, and personalization test hooks (`manuf` tag).

Sources: [.github/workflows/nightly.yml:35-120]()

---

# Page: Glossary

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