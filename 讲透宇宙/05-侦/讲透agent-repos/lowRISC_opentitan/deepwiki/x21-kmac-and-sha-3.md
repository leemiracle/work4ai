<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page KMAC and SHA-3 · fetched 2026-11-19 -->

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

