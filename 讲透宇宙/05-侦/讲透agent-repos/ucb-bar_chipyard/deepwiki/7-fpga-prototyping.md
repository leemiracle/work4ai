<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · page 7 FPGA Prototyping · fetched 2026-11-19 -->

# FPGA Prototyping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Prototyping/General.rst](docs/Prototyping/General.rst)
- [docs/Prototyping/index.rst](docs/Prototyping/index.rst)
- [fpga/Makefile](fpga/Makefile)
- [fpga/src/main/scala/arty/Configs.scala](fpga/src/main/scala/arty/Configs.scala)
- [fpga/src/main/scala/arty/HarnessBinders.scala](fpga/src/main/scala/arty/HarnessBinders.scala)
- [fpga/src/main/scala/arty/IOBinders.scala](fpga/src/main/scala/arty/IOBinders.scala)
- [fpga/src/main/scala/arty/TestHarness.scala](fpga/src/main/scala/arty/TestHarness.scala)
- [fpga/src/main/scala/nexysvideo/Configs.scala](fpga/src/main/scala/nexysvideo/Configs.scala)
- [fpga/src/main/scala/nexysvideo/Harness.scala](fpga/src/main/scala/nexysvideo/Harness.scala)
- [fpga/src/main/scala/nexysvideo/HarnessBinders.scala](fpga/src/main/scala/nexysvideo/HarnessBinders.scala)
- [fpga/src/main/scala/vc707/Configs.scala](fpga/src/main/scala/vc707/Configs.scala)
- [fpga/src/main/scala/vcu118/Configs.scala](fpga/src/main/scala/vcu118/Configs.scala)
- [fpga/src/main/scala/vcu118/HarnessBinders.scala](fpga/src/main/scala/vcu118/HarnessBinders.scala)
- [fpga/src/main/scala/vcu118/TestHarness.scala](fpga/src/main/scala/vcu118/TestHarness.scala)

</details>



This page provides a high-level overview of prototyping Chipyard-generated SoC designs on physical FPGA hardware [docs/Prototyping/General.rst:7-8](). Chipyard utilizes the `fpga` top-level directory and the `fpga-shells` framework to bridge abstract system designs to real-world development boards such as the AMD/Xilinx VCU118, VC707, ZCU104, Genesys 2, Nexys Video, and Arty series [docs/Prototyping/index.rst:4-7](). 

```mermaid
graph TD
    subgraph "FPGABuildPipeline"
        Config["ChipyardSoCConfig"] --> Harness["FPGATestHarnessAndBinders"]
        Harness --> Makefile["fpga/Makefile"]
        Makefile --> Vivado["VivadoSynthesisTools"]
        Vivado --> Bitstream["BitstreamOutput"]
    end
```
Sources: [docs/Prototyping/General.rst:7-19](), [fpga/Makefile:1-31]()

## 7.1. FPGA Test Harnesses

Chipyard connects abstract SoC peripheral interfaces and core IOs to board-specific physical pins using specialized test harnesses and the Harness Binder system [fpga/src/main/scala/vcu118/TestHarness.scala:22-92](). Each board target defines custom configuration mixins that adjust clock frequencies, memory controllers (such as DDR4 or DDR3), UART, SPI SD-card boot interfaces, and JTAG debug connections [fpga/src/main/scala/vcu118/Configs.scala:43-66]().

For details, see [FPGA Test Harnesses](#7.1).
Sources: [fpga/src/main/scala/vcu118/TestHarness.scala:22-92](), [fpga/src/main/scala/vcu118/Configs.scala:43-66]()

## 7.2. FPGA Build Process

The FPGA compilation flow is orchestrated by `fpga/Makefile`, which integrates with `fpga-shells` and vendor EDA tools like Xilinx Vivado to produce FPGA programming bitstreams [fpga/Makefile:1-192](). The build process automates Chisel elaboration, Verilog source aggregation, batch TCL script execution, and target boot firmware generation such as `sdboot` for SD-card rootfs and kernel loading [fpga/src/main/scala/vcu118/Configs.scala:30-38]().

For details, see [FPGA Build Process](#7.2).
Sources: [fpga/Makefile:1-192](), [fpga/src/main/scala/vcu118/Configs.scala:30-38]()

---

