<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · page 1 OpenTitan Overview · fetched 2026-11-19 -->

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

