<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · page 3 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [build.sbt](build.sbt)
- [common.mk](common.mk)
- [project/plugins.sbt](project/plugins.sbt)
- [sims/common-sim-flags.mk](sims/common-sim-flags.mk)
- [sims/vcs/Makefile](sims/vcs/Makefile)
- [sims/vcs/vcs.mk](sims/vcs/vcs.mk)
- [sims/verilator/Makefile](sims/verilator/Makefile)
- [sims/xcelium/Makefile](sims/xcelium/Makefile)
- [sims/xcelium/xcelium.mk](sims/xcelium/xcelium.mk)
- [variables.mk](variables.mk)

</details>



This document provides a high-level overview of the Chipyard build system, which manages the compilation, elaboration, and simulation of hardware designs from Chisel/Scala source code to executable simulators. The build system coordinates SBT (Scala Build Tool), Makefiles, and external tools like `firtool` and simulator engines.

For detailed technical specifications, refer to the child pages:
- [SBT Configuration](#3.1) — Details of the SBT build configuration, subprojects, Chisel version selection, and assembly merge strategies.
- [Make-based Build Flow](#3.2) — Explanation of `common.mk`/`variables.mk`, elaboration targets, `firtool` lowering, filelists, and user-interface variables.
- [Elaboration Stage & Tapeout Tools](#3.3) — The `tools/` directory: `ChipyardStage` phases and the tapeout MacroCompiler / macro libraries.

---

## 1. Build System Architecture

The Chipyard build infrastructure couples Scala/Chisel project definitions with a comprehensive Makefile hierarchy. The build flow transforms high-level hardware generator descriptions into intermediate representations (FIRRTL), lowers them via `firtool` into Verilog, and compiles them alongside C++ testbenches into simulation executables.

```mermaid
graph TD
    subgraph "Build System Components"
        VariablesMk["variables.mk"]
        CommonMk["common.mk"]
        SimMakefiles["Simulator Makefiles\n(verilator/vcs/xcelium)"]
        BuildSBT["build.sbt"]
        
        VariablesMk --> CommonMk
        VariablesMk --> SimMakefiles
        CommonMk --> SimMakefiles
        BuildSBT --> |"defines projects"| CommonMk
    end
    
    subgraph "Build Stages"
        ChiselSources["Chisel/Scala Sources"]
        FIRRTL["FIRRTL IR"]
        Verilog["Verilog Collateral"]
        Simulator["Simulator Executable"]
        
        ChiselSources --> |"SBT / SBT Assembly"| FIRRTL
        FIRRTL --> |"firtool Lowering"| Verilog
        Verilog --> |"Verilator / VCS / Xrun"| Simulator
    end
    
    CommonMk --> |"orchestrates"| BuildStages
```

Sources: [variables.mk:1-44](), [common.mk:1-126](), [build.sbt:1-65]()

---

## 2. SBT Configuration

The Scala Build Tool (`sbt`) manages Chipyard's multi-project build definitions, dependencies, and compiler plugins in `build.sbt`. Chipyard aggregates core generators (Rocket Chip, BOOM, Shuttle, Sodor), interconnect fabric generators (Constellation), and verification collateral into a unified build environment.

For detailed information on subprojects, version selection (`USE_CHISEL7`), and assembly merge strategies, see [SBT Configuration](#3.1).

Sources: [build.sbt:1-187]()

---

## 3. Make-based Build Flow

The Makefile system—anchored by `variables.mk` and `common.mk`—defines user-facing compilation and simulation parameters (`MODEL`, `CONFIG`, `BINARY`, `TIMEOUT_CYCLES`), handles prerequisites, and drives simulator generation across backends such as Verilator, VCS, and Xcelium.

For detailed breakdowns of `common.mk`, elaboration rules, filelist generation, and compilation variables, see [Make-based Build Flow](#3.2).

Sources: [common.mk:1-126](), [variables.mk:1-143](), [sims/verilator/Makefile:1-78]()

---

## 4. Elaboration Stage & Tapeout Tools

The `tools/` directory houses elaboration machinery (such as `ChipyardStage` under `tools/stage`) that interfaces with Chisel and FIRRTL transforms, alongside tapeout infrastructure (`tools/tapeout`) containing memory macro compilers (`MacroCompiler`) and integration utilities.

For complete documentation on elaboration phases, aspect flows, and macro compilation, see [Elaboration Stage & Tapeout Tools](#3.3).

Sources: [.gitmodules:109-135]()

---

