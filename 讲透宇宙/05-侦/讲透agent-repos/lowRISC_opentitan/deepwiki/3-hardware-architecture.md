<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · page 3 Hardware Architecture · fetched 2026-11-19 -->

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

