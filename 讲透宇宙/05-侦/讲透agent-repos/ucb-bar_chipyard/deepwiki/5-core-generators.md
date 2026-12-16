<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · page 5 Core Generators · fetched 2026-11-19 -->

# Core Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Chipyard-Basics/Chipyard-Components.rst](docs/Chipyard-Basics/Chipyard-Components.rst)
- [docs/Generators/CVA6.rst](docs/Generators/CVA6.rst)
- [docs/Generators/Ibex.rst](docs/Generators/Ibex.rst)
- [docs/Generators/Rocket-Chip-Generators.rst](docs/Generators/Rocket-Chip-Generators.rst)
- [docs/Generators/Rocket.rst](docs/Generators/Rocket.rst)
- [docs/Generators/Shuttle.rst](docs/Generators/Shuttle.rst)
- [docs/Generators/VexiiRiscv.rst](docs/Generators/VexiiRiscv.rst)
- [docs/Generators/fft.rst](docs/Generators/fft.rst)
- [docs/Generators/index.rst](docs/Generators/index.rst)

</details>



This page provides a high-level overview of the processor cores, vector units, accelerators, and uncore system components available in the Chipyard framework. Chipyard bundles source code for these generators under the `generators/` directory, elaborating and building them from source into software simulations, FPGA-accelerated simulations, and VLSI flows [docs/Generators/index.rst:3-15]().

As a parent page, this document summarizes the available hardware generators. For deep technical details, parameter configurations, and implementation specifics, refer to the individual child pages linked below.

```mermaid
graph TD
    subgraph "Core Generators (Generators/index.rst)"
        CoreSpace[""GeneratorsRoot [docs/Generators/index.rst:3-12]""] --> RocketTile[""RocketTile [docs/Generators/Rocket.rst:4-5]""]
        CoreSpace --> BoomTile[""BoomTile [docs/Generators/index.rst:23-23]""]
        CoreSpace --> ShuttleTile[""ShuttleTile [docs/Generators/Shuttle.rst:4-5]""]
        CoreSpace --> ThirdParty[""CVA6/Ibex/VexiiRiscv [docs/Chipyard-Basics/Chipyard-Components.rst:27-37]""]
    end

    subgraph "System & Accelerators"
        CoreSpace --> Gemmini[""Gemmini [docs/Chipyard-Basics/Chipyard-Components.rst:43-44]""]
        CoreSpace --> NoC[""Constellation [docs/Chipyard-Basics/Chipyard-Components.rst:49-50]""]
        CoreSpace --> Cache[""InclusiveCache [docs/Generators/Rocket-Chip-Generators.rst:10-10]""]
    end

    RocketTile & BoomTile & ShuttleTile & ThirdParty --> TLBus[""TileLinkBus [docs/Chipyard-Basics/Chipyard-Components.rst:62-64]""]
    Gemmini & NoC & Cache --> TLBus
```
Sources: [docs/Generators/index.rst:3-40](), [docs/Chipyard-Basics/Chipyard-Components.rst:9-64]()

---

## 5.1. BOOM Core

The Berkeley Out-of-Order Machine (BOOM) is a parameterizable superscalar out-of-order RISC-V core written in Chisel. It implements the RISC-V user, supervisor, and machine privilege levels, supporting aggressive speculative execution, advanced branch prediction, and multi-issue pipelines.

BOOM is integrated into Chipyard as a drop-in replacement for in-order tiles, sharing the same TileLink memory interface and configuration infrastructure. For detailed parameterization, microarchitecture variations (e.g., Small, Medium, Large, Mega BOOM), and configuration classes, see [BOOM Core](#5.1).

Sources: [docs/Chipyard-Basics/Chipyard-Components.rst:19-22](), [docs/Generators/index.rst:23-23]()

---

## 5.2. Sodor, Shuttle & Third-Party Cores

Chipyard supports a variety of alternative and educational CPU architectures alongside Rocket and BOOM:

* **Shuttle Core**: A superscalar in-order RISC-V core supporting dual, three, or quad-issue execution, designed to demonstrate multi-issue pipeline trade-offs [docs/Generators/Shuttle.rst:1-10]().
* **Sodor Cores**: Educational Chisel-based RISC-V processors ranging from single-cycle to 5-stage pipelined and microcoded implementations [docs/Generators/index.rst:35-35]().
* **CVA6 Core**: A 6-stage in-order application core (formerly Ariane) written in SystemVerilog and integrated via a Chisel wrapper [docs/Generators/CVA6.rst:1-6]().
* **Ibex Core**: A low-power 32-bit embedded microcontroller core implementing RV32IMC, maintained by lowRISC [docs/Generators/Ibex.rst:1-6]().
* **VexiiRiscv Core**: A dual-issue in-order 64-bit RISC-V core implemented in SpinalHDL and integrated as a Tile [docs/Generators/VexiiRiscv.rst:1-8]().

For detailed integration guides, wrappers, and configuration examples, see [Sodor, Shuttle & Third-Party Cores](#5.2).

Sources: [docs/Chipyard-Basics/Chipyard-Components.rst:23-38](), [docs/Generators/Shuttle.rst:1-10](), [docs/Generators/Ibex.rst:1-16]()

---

## 5.3. Radiance System

The Radiance system provides an integrated ML-focused architecture built around specialized accelerator datapaths. Centered primarily on the **Gemmini** spatial accelerator generator, Radiance combines high-throughput matrix-multiply units with coherent memory hierarchies and customized control processors.

For details on hardware organization, software stacks, and configuration bindings for the Radiance ML platform, see [Radiance System](#5.3).

Sources: [docs/Chipyard-Basics/Chipyard-Components.rst:43-44](), [docs/Generators/index.rst:25-25]()

---

## 5.4. Vector Units & Accelerators

Chipyard hosts a rich collection of vector processing units and decoupled hardware accelerators that interface with processor cores via **RoCC** (Rocket Custom Coprocessor) or **MMIO** TileLink buses:

* **Vector Units**: Saturn and Ara vector extension generators implementing the RISC-V Vector (RVV) ISA [docs/Generators/index.rst:26-40]().
* **Accelerators**: Gemmini (matrix multiply), NVDLA (deep learning), Mempress, CompressAcc, and Caliptra-AES cryptographic accelerators [docs/Generators/index.rst:34-38]().
* **Signal Processing**: Parameterizable FFT generator for fixed-point transform pipelines [docs/Generators/fft.rst:1-18]().

```mermaid
graph TD
    subgraph "Accelerator Generators"
        RoCCInterface[""RoCCInterface [docs/Chipyard-Basics/Chipyard-Components.rst:43-44]""] --> Gemmini[""GemminiAccelerator [docs/Chipyard-Basics/Chipyard-Components.rst:43-44]""]
        MMIOBus[""TileLinkMMIO [docs/Generators/fft.rst:15-18]""] --> FFT[""FFTGenerator [docs/Generators/fft.rst:4-10]""]
        MMIOBus --> NVDLA[""NVDLALayout [docs/Generators/index.rst:34-34]""]
        RoCCInterface --> Saturn[""SaturnVectorUnit [docs/Generators/index.rst:26-26]""]
    end
    
    subgraph "Core Integration"
        RocketTile[""RocketTile [docs/Generators/Rocket.rst:4-5]""] --> RoCCInterface
        RocketTile --> MMIOBus
    end
```
Sources: [docs/Generators/fft.rst:1-18](), [docs/Chipyard-Basics/Chipyard-Components.rst:43-44]()

For complete integration and programming models, see [Vector Units & Accelerators](#5.4).

---

## 5.5. Uncore: Interconnect, Caches & Peripherals

The uncore subsystem ties processor tiles and accelerators together into a unified system-on-chip:

* **Rocket Chip Diplomacy & Buses**: Crossbars, arbiters, and TileLink interconnect fabrics [docs/Chipyard-Basics/Chipyard-Components.rst:62-64]().
* **Caches**: Inclusive last-level cache generator (`rocket-chip-inclusive-cache`) [docs/Generators/Rocket-Chip-Generators.rst:10-10]().
* **Interconnect NoC**: Constellation Network-on-Chip generator for scalable multi-tile architectures [docs/Chipyard-Basics/Chipyard-Components.rst:49-50]().
* **Peripherals & I/O**: `rocket-chip-blocks` (UART, SPI, I2C, PWM, GPIO, JTAG) and `testchipip` simulation utilities [docs/Chipyard-Basics/Chipyard-Components.rst:52-64](), [docs/Generators/Rocket-Chip-Generators.rst:16-17]().

For detailed bus topologies, cache tuning, and peripheral memory mapping, see [Uncore: Interconnect, Caches & Peripherals](#5.5).

Sources: [docs/Chipyard-Basics/Chipyard-Components.rst:49-64](), [docs/Generators/Rocket-Chip-Generators.rst:7-17]()

---

