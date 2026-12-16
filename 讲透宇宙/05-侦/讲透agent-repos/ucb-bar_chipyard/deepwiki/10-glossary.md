<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [common.mk](common.mk)
- [docs/Chipyard-Basics/Development-Ecosystem.rst](docs/Chipyard-Basics/Development-Ecosystem.rst)
- [docs/Generators/Rocket-Chip.rst](docs/Generators/Rocket-Chip.rst)
- [docs/Tools/Chisel.rst](docs/Tools/Chisel.rst)
- [docs/Tools/FIRRTL.rst](docs/Tools/FIRRTL.rst)
- [docs/_static/css/custom.css](docs/_static/css/custom.css)
- [docs/index.rst](docs/index.rst)
- [docs/public/favicon/apple-touch-icon.png](docs/public/favicon/apple-touch-icon.png)
- [docs/public/favicon/favicon-96x96.png](docs/public/favicon/favicon-96x96.png)
- [docs/public/favicon/favicon.ico](docs/public/favicon/favicon.ico)
- [generators/chipyard/src/main/scala/DigitalTop.scala](generators/chipyard/src/main/scala/DigitalTop.scala)
- [generators/chipyard/src/main/scala/config/AbstractConfig.scala](generators/chipyard/src/main/scala/config/AbstractConfig.scala)
- [generators/chipyard/src/main/scala/config/ChipConfigs.scala](generators/chipyard/src/main/scala/config/ChipConfigs.scala)
- [generators/chipyard/src/main/scala/config/ChipletConfigs.scala](generators/chipyard/src/main/scala/config/ChipletConfigs.scala)
- [generators/chipyard/src/main/scala/config/PeripheralDeviceConfigs.scala](generators/chipyard/src/main/scala/config/PeripheralDeviceConfigs.scala)
- [generators/chipyard/src/main/scala/config/RocketConfigs.scala](generators/chipyard/src/main/scala/config/RocketConfigs.scala)
- [generators/chipyard/src/main/scala/example/FlatTestHarness.scala](generators/chipyard/src/main/scala/example/FlatTestHarness.scala)
- [generators/chipyard/src/main/scala/harness/HarnessBinders.scala](generators/chipyard/src/main/scala/harness/HarnessBinders.scala)
- [generators/chipyard/src/main/scala/harness/MultiHarnessBinders.scala](generators/chipyard/src/main/scala/harness/MultiHarnessBinders.scala)
- [sims/common-sim-flags.mk](sims/common-sim-flags.mk)
- [sims/vcs/Makefile](sims/vcs/Makefile)
- [sims/vcs/vcs.mk](sims/vcs/vcs.mk)
- [sims/verilator/Makefile](sims/verilator/Makefile)
- [sims/xcelium/Makefile](sims/xcelium/Makefile)
- [sims/xcelium/xcelium.mk](sims/xcelium/xcelium.mk)
- [variables.mk](variables.mk)
- [vlsi/Makefile](vlsi/Makefile)
- [vlsi/example-tech.yml](vlsi/example-tech.yml)
- [vlsi/example-tools.yml](vlsi/example-tools.yml)
- [vlsi/power.mk](vlsi/power.mk)
- [vlsi/sim.mk](vlsi/sim.mk)

</details>



This wiki page provides formal technical definitions, architectural context, and codebase pointers for key Chipyard-specific terms, jargon, abbreviations, and frameworks. It serves as a reference manual for understanding the interactions between Chisel, Rocket Chip, FireSim, Hammer, and supporting subprojects within the Chipyard repository.

---

## 1. Hardware Construction & Compilation Languages

### Chisel
An open-source Hardware Construction Language (HCL) embedded in Scala that modernizes hardware design and generation [README.md:17-18](). Chisel compiles into FIRRTL, enabling advanced parameterization, object-oriented hardware design, and functional generation of complex RTL.
- **Code Entity**: `chisel3._` [generators/chipyard/src/main/scala/DigitalTop.scala:3-3]()
- **Sources**: [README.md:17-18](), [generators/chipyard/src/main/scala/DigitalTop.scala:3-3]()

### FIRRTL (Flexible Intermediate Representation for RTL)
An intermediate representation compiler infrastructure and language designed specifically for digital hardware. Chisel code lowers into FIRRTL, which undergoes optimization and transformation passes before being translated into Verilog or lowering targets.
- **Sources**: [README.md:78-78]()

### firtool
The primary MLIR-based FIRRTL compiler binary provided by the CIRCT (MLIR-based CIRCT compiler infrastructure) project. It replaces the legacy Scala-based `firrtl` compiler, lowering FIRRTL directly into synthesizable Verilog, memory configuration files, and annotation JSONs.
- **Code Entity**: `FIRTOOL_BIN` [variables.mk:30-30]()
- **Sources**: [common.mk:19-32](), [variables.mk:30-30]()

---

## 2. Configuration & SoC Generation Frameworks

### CDE (Configurable Design Ecosystem)
The configuration library (`org.chipsalliance.cde.config`) used by Rocket Chip and Chipyard to parameterize hardware designs. CDE allows hierarchical, modular modification of SoC parameters using Scala `Config` classes combined via sequence concatenation (`++`).
- **Code Entity**: `org.chipsalliance.cde.config.Config` [generators/chipyard/src/main/scala/config/RocketConfigs.scala:3-3]()
- **Sources**: [generators/chipyard/src/main/scala/config/RocketConfigs.scala:1-14]()

### Diplomacy
A parameter negotiation and address-map allocation framework built into Rocket Chip. Diplomacy enables decoupled hardware components (LazyModules) to dynamically negotiate bus widths, protocols, clock domains, and memory-mapped address ranges at elaboration time before hardware generation.
- **Code Entity**: `freechips.rocketchip.diplomacy.LazyModule` [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:9-9]()
- **Sources**: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:9-9]()

### TileLink
An open-source, cache-coherent, on-chip interconnect standard defined by Rocket Chip. TileLink supports multiple conformance levels (TL-UL for Uncached Lightweight, TL-UH for Uncached Header, and TL-C for Cached) to facilitate high-throughput communication between tiles, buses, memory controllers, and MMIO peripherals.
- **Sources**: [README.md:17-19]()

---

## 3. Interface & Harness Abstractions

### IOBinder
A mechanism in Chipyard that maps digital IO bundles from the core system (`DigitalTop`) to top-level ASIC or FPGA ports (`ChipTop`), automatically instantiating physical pad cells (`IOCells`) when targeting silicon or punch-through ports when targeting emulation.
- **Code Entity**: `chipyard.iobinders` [generators/chipyard/src/main/scala/config/AbstractConfig.scala:44-67]()
- **Sources**: [generators/chipyard/src/main/scala/config/AbstractConfig.scala:40-68]()

### HarnessBinder
A mechanism in Chipyard that inspects top-level IO ports and instantiates appropriate simulation drivers, memory models, or interface adapters (e.g., `SimDRAM`, `UARTAdapter`) inside the test harness (`TestHarness`).
- **Code Entity**: `chipyard.harness.HarnessBinders` [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:30-30]()
- **Sources**: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:30-42]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SoCBusBundle"] --> B["IOBinder"]
        B --> C["ChipTopPort"]
        C --> D["HarnessBinder"]
        D --> E["TestHarnessSimModel"]
    end
    subgraph "CodeEntitySpace"
        F["DigitalTop"] --> G["IOBinders"]
        G --> H["ChipTop"]
        H --> I["HarnessBinders"]
        I --> J["TestHarness"]
    end
    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
*Sources: [generators/chipyard/src/main/scala/DigitalTop.scala:16-46](), [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:30-42]() *

### PRCI (Power, Reset, Clock, Interrupt)
The clock generation, distribution, and reset management subsystem in Chipyard. It handles asynchronous clock domain crossings, PLL configurations, clock gating, and reset synchronization across the SoC (`HasChipyardPRCI`).
- **Code Entity**: `chipyard.clocking.HasChipyardPRCI` [generators/chipyard/src/main/scala/DigitalTop.scala:35-35]()
- **Sources**: [generators/chipyard/src/main/scala/DigitalTop.scala:35-35]()

### RoCC (Rocket Custom Coprocessor)
A standardized decoupled coprocessor interface for Rocket Chip and BOOM cores that allows tightly-coupled custom accelerators to share the core's register file, load/store queue, and memory subsystem.
- **Sources**: [README.md:17-20]()

---

## 4. Chip-to-Chip & Host Communication

### SerialTL (Serial TileLink)
A serialization protocol and physical layer wrapper (`testchipip.serdes.SerialTL`) that serializes TileLink requests and responses over narrow physical links. It enables multi-chip communication, chiplet topologies, and off-chip memory access.
- **Code Entity**: `testchipip.serdes.SerialTL` [generators/chipyard/src/main/scala/config/AbstractConfig.scala:74-79]()
- **Sources**: [generators/chipyard/src/main/scala/config/AbstractConfig.scala:74-79]()

### TSI (Test Serial Interface)
A simple host-to-target communication protocol used to load binaries into simulated or emulated physical memory, control execution, and inspect core states via a serial link (often layered over SerialTL or UART).
- **Code Entity**: `testchipip.tsi.TSI` [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:17-17]()
- **Sources**: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:17-17]()

### CTC (Chipyard Test Controller / Chip-to-Chip)
An auxiliary link interface (`testchipip.ctc.CTCBridgeIO`) that provides control and status channels for multi-chip bringup and inter-chip communication bridges.
- **Code Entity**: `testchipip.ctc.CTCBridgeIO` [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:24-24]()
- **Sources**: [generators/chipyard/src/main/scala/harness/HarnessBinders.scala:24-24]()

---

## 5. ASIC & Tapeout Tooling

### Hammer (Highly Agile Metadata-based Electronic Research)
An open-source ASIC implementation framework integrated into Chipyard (`vlsi/`) that abstracts physical design tools (synthesis, place-and-route, signoff) using Python-based metadata and YAML configurations.
- **Code Entity**: `HAMMER_EXEC` [vlsi/Makefile:41-43]()
- **Sources**: [vlsi/Makefile:41-43]()

### MacroCompiler
An automated tool chain component located in `tools/tapeout` that processes extracted SRAM memory blackboxes (`.mems.hjson`) from generated SoC designs and matches them against technology-specific SRAM generator libraries or cache compilers.
- **Code Entity**: `TOP_MACROCOMPILER_MODE` [vlsi/Makefile:32-34]()
- **Sources**: [vlsi/Makefile:31-36]()

---

## 6. Simulation & Workload Frameworks

### FireMarshal
An automated workload generation and management framework designed for FireSim and software RTL simulations. It builds rootfs images, Linux kernels, and bare-metal disk images for RISC-V targets.
- **Sources**: [README.md:80-80]()

### FireChip
The integration layer (`generators/firechip`) within Chipyard that wraps Chipyard SoC top-level designs into FireSim-compatible target models, hooking up MIDAS bridges (such as TracerV, UART bridges, and block device bridges).
- **Sources**: [common.mk:119-122]()

### Golden Gate
The FireSim compiler infrastructure (MIDAS) that takes target RTL annotated with bridge interfaces and transforms it into a decoupled, FPGA-accelerated simulator design that executes orders of magnitude faster than software simulators.
- **Sources**: [README.md:73-73]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TargetRTLWithBridges"] --> B["GoldenGateCompiler"]
        B --> C["FPGABuildRecipe"]
        C --> D["FireSimHardwareSimulator"]
    end
    subgraph "CodeEntitySpace"
        E["DigitalTop"] --> F["FireChipBridges"]
        F --> G["sims/firesim"]
        G --> H["FireSimDriver"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Sources: [common.mk:119-122](), [README.md:70-75]() *