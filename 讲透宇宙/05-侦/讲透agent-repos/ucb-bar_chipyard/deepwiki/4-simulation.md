<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · page 4 Simulation · fetched 2026-11-19 -->

# Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common.mk](common.mk)
- [docs/Chipyard-Basics/Initial-Repo-Setup.rst](docs/Chipyard-Basics/Initial-Repo-Setup.rst)
- [docs/Simulation/FPGA-Accelerated-Simulation.rst](docs/Simulation/FPGA-Accelerated-Simulation.rst)
- [docs/Simulation/Software-RTL-Simulation.rst](docs/Simulation/Software-RTL-Simulation.rst)
- [docs/conf.py](docs/conf.py)
- [sims/common-sim-flags.mk](sims/common-sim-flags.mk)
- [sims/vcs/Makefile](sims/vcs/Makefile)
- [sims/vcs/vcs.mk](sims/vcs/vcs.mk)
- [sims/verilator/Makefile](sims/verilator/Makefile)
- [sims/xcelium/Makefile](sims/xcelium/Makefile)
- [sims/xcelium/xcelium.mk](sims/xcelium/xcelium.mk)
- [variables.mk](variables.mk)

</details>



## Purpose and Scope

This document provides a high-level overview of the simulation options available within the Chipyard framework. Simulation is a fundamental phase of hardware verification, allowing developers to execute software workloads, run unit tests, and evaluate custom SoC configurations before committing designs to silicon or FPGAs. Chipyard integrates multiple simulation paradigms ranging from software-based cycle-approximate RTL simulators to FPGA-accelerated execution and instruction-set co-simulation.

The simulation infrastructure coordinates build systems (`variables.mk`, `common.mk`), target elaboration stages, and test harnesses. The primary simulation paths available in Chipyard include software RTL simulation (`sims/verilator`, `sims/vcs`, `sims/xcelium`), FPGA-accelerated execution via FireSim (`sims/firesim`), architectural co-simulation with Spike, and software workload execution using FireMarshal or the `tests/` directory.

```mermaid
graph TD
    SimTop["Chipyard Simulation Framework"] --> SW["Software RTL Simulation\nsims/verilator/Makefile\nsims/vcs/Makefile"]
    SimTop --> HW["FPGA-Accelerated Simulation\nsims/firesim"]
    SimTop --> CoSim["Spike Co-Simulation\nSpikeTile / SpikeConfigs"]
    SimTop --> Workloads["Software & Bare-metal Workloads\ntests/ & software/"]

    SW --> Verilator["Verilator Simulator\nsims/verilator/"]
    SW --> VCS["Synopsys VCS Simulator\nsims/vcs/"]
    SW --> Xcelium["Cadence Xcelium\nsims/xcelium/"]

    HW --> FireChip["FireChip Bridges\ngenerators/firechip/"]
    HW --> TargetCfgs["Target Configs\nTargetConfigs.scala"]
```
Sources: [common.mk:34-91](), [variables.mk:45-55](), [sims/verilator/Makefile:1-39]()

---

## Software RTL Simulation

Software RTL simulation compiles elaborated Verilog/SystemVerilog collateral into an executable simulator using open-source or commercial tools. Chipyard provides standard makefiles and driver integration for Verilator, Synopsys VCS, and Cadence Xcelium. These simulators execute RISC-V ELF binaries via the `run-binary` and test-suite targets defined in `common.mk` and simulator-specific makefiles.

Waveform generation (`USE_FST`, `USE_VPD`), thread parallelization (`VERILATOR_THREADS`), and runtime preprocessor options (`SIM_PREPROC_DEFINES` in `sims/common-sim-flags.mk`) allow developers to balance simulation throughput against diagnostic visibility. 

For details, run-binary targets, waveform configuration, and test suites, see [Software RTL Simulation](#4.1).

Sources: [common.mk:63-91](), [sims/verilator/Makefile:75-168](), [sims/common-sim-flags.mk:1-42]()

---

## FireSim

For cycle-accurate, large-scale hardware simulation at speeds orders of magnitude faster than software RTL, Chipyard integrates FireSim as a submodule library (`sims/firesim`). FireSim leverages FPGA resources—such as Amazon EC2 F2 instances or local FPGA boards—to execute target SoC designs with high performance.

Target designs in Chipyard are adapted for FireSim using specialized configuration fragments (such as `WithFireSimConfigTweaks` and `WithDefaultFireSimBridges` in `generators/firechip/chip/src/main/scala/TargetConfigs.scala`) that replace simulation-only harnesses with FPGA-compatible Bridge modules, enabling host-target communication, memory models, and networking.

For build recipes, `firesim-staging` configurations, and setup guides, see [FireSim](#4.2).

Sources: [docs/Simulation/FPGA-Accelerated-Simulation.rst:1-85](), [generators/firechip/chip/src/main/scala/TargetConfigs.scala:1-66]()

---

## Spike & Architectural Checkpoints

Chipyard supports instruction-accurate architectural co-simulation and checkpointing via integration with the Spike RISC-V ISA simulator. The `SpikeTile` and associated C++ runtime drivers (`spiketile.cc`, `SpikeConfigs`) enable lock-step execution or functional validation alongside RTL simulators. Additionally, architectural checkpoints can be generated and restored using `LOADARCH` variables in simulation makefiles, allowing complex operating systems or workloads to fast-forward past boot sequences.

For implementation details on `SpikeTile`, `spiketile.cc`, and checkpoint restore mechanisms, see [Spike & Architectural Checkpoints](#4.3).

Sources: [variables.mk:45-55](), [sims/common-sim-flags.mk:1-42]()

---

## Bare-metal Tests & Software Workloads

To verify hardware functionality, Chipyard provides multiple tiers of software tests and workloads. The top-level `tests/` directory contains C programs built with a CMake flow using `libgloss-htif` for minimal system calls. For complex operating systems and linux-based environments, Chipyard integrates FireMarshal, baremetal-ide, Zephyr, and standard benchmark suites under the `software/` directory.

For instructions on compiling custom bare-metal programs, using FireMarshal, and managing benchmark suites, see [Bare-metal Tests & Software Workloads](#4.4).

Sources: [docs/Simulation/Software-RTL-Simulation.rst:82-101]()

---

