<!-- source: DeepWiki mcp.deepwiki.com · repo ucb-bar/chipyard · page 8 VLSI Flow · fetched 2026-11-19 -->

# VLSI Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VLSI/ASAP7-Tutorial.rst](docs/VLSI/ASAP7-Tutorial.rst)
- [docs/VLSI/Advanced-Usage.rst](docs/VLSI/Advanced-Usage.rst)
- [docs/VLSI/Basic-Flow.rst](docs/VLSI/Basic-Flow.rst)
- [docs/VLSI/Building-A-Chip.rst](docs/VLSI/Building-A-Chip.rst)
- [docs/VLSI/Hammer.rst](docs/VLSI/Hammer.rst)
- [docs/VLSI/Sky130-Commercial-Tutorial.rst](docs/VLSI/Sky130-Commercial-Tutorial.rst)
- [docs/VLSI/Sky130-OpenROAD-Tutorial.rst](docs/VLSI/Sky130-OpenROAD-Tutorial.rst)
- [docs/VLSI/index.rst](docs/VLSI/index.rst)
- [docs/_static/images/vlsi-openroad-klayout-drc.png](docs/_static/images/vlsi-openroad-klayout-drc.png)
- [docs/_static/images/vlsi-openroad-par-tinyrocketconfig.png](docs/_static/images/vlsi-openroad-par-tinyrocketconfig.png)
- [scripts/upgrade-vlsi.sh](scripts/upgrade-vlsi.sh)
- [vlsi/Makefile](vlsi/Makefile)
- [vlsi/example-openroad.yml](vlsi/example-openroad.yml)
- [vlsi/example-tech.yml](vlsi/example-tech.yml)
- [vlsi/example-tools.yml](vlsi/example-tools.yml)
- [vlsi/power.mk](vlsi/power.mk)
- [vlsi/sim.mk](vlsi/sim.mk)

</details>



The purpose of this page is to provide a high-level overview of implementing Chipyard designs in silicon using the Hammer framework. For detailed technical information, see the child pages:
- [Hammer Integration](#8.1) — covers `vlsi/Makefile`, `sim.mk`, `power.mk`, tool and technology configs, SRAM generation, and example-vlsi drivers.
- [VLSI Tutorials](#8.2) — covers tutorials for running the VLSI flow with Sky130 (OpenROAD and commercial tool flows) and ASAP7 PDKs, as well as advanced usage.

---

## VLSI Flow Overview

The VLSI flow in Chipyard enables users to take a design from RTL to GDSII for physical fabrication. The flow integrates the Hammer VLSI framework with the Chipyard SoC generator infrastructure to abstract tool and technology differences.

### High-Level VLSI Flow Architecture

```mermaid
graph TD
    subgraph "Chipyard Infrastructure"
        Chisel["Chisel RTL"]
        FIRRTL["FIRRTL IR"]
        Verilog["Verilog"]
        MacroCompiler["SRAM MacroCompiler"]
    end
    
    subgraph "Hammer Framework"
        HammerIR["Hammer IR"]
        TechPlugin["technology.sky130 / TECHNOLOGY_PLUGIN"]
        ToolPlugin["vlsi.core.synthesis_tool / vlsi.core.par_tool"]
    end
    
    subgraph "VLSI Flow Steps"
        Synthesis["make syn"]
        PlaceRoute["make par"]
        DRC["make drc"]
        LVS["make lvs"]
        PowerAnalysis["make power-par"]
        Simulation["make sim-par"]
    end
    
    Chisel --> FIRRTL
    FIRRTL --> Verilog
    Verilog --> MacroCompiler
    MacroCompiler --> HammerIR
    
    TechPlugin --> HammerIR
    ToolPlugin --> HammerIR
    
    HammerIR --> Synthesis
    Synthesis --> PlaceRoute
    PlaceRoute --> DRC
    PlaceRoute --> LVS
    PlaceRoute --> PowerAnalysis
    PlaceRoute --> Simulation
```

Sources: [vlsi/Makefile:1-178](), [docs/VLSI/Basic-Flow.rst:1-310](), [docs/VLSI/Hammer.rst:1-83]()

### VLSI Directory Structure

```mermaid
graph TD
    vlsi["vlsi/"]
    Makefile["Makefile"]
    simMk["sim.mk"]
    powerMk["power.mk"]
    entry["example-vlsi"]
    envYml["env.yml"]
    configYml["example-*.yml"]
    buildDir["build/"]
    genSrc["generated-src/"]
    
    vlsi --> Makefile
    vlsi --> simMk
    vlsi --> powerMk
    vlsi --> entry
    vlsi --> envYml
    vlsi --> configYml
    vlsi --> buildDir
    vlsi --> genSrc
    
    buildDir --> synDir["syn-rundir/"]
    buildDir --> parDir["par-rundir/"]
    buildDir --> drcDir["drc-rundir/"]
    buildDir --> lvsDir["lvs-rundir/"]
    buildDir --> simDir["sim-*-rundir/"]
    buildDir --> inputsYml["inputs.yml"]
    buildDir --> hammerD["hammer.d"]
```

Sources: [docs/VLSI/Sky130-OpenROAD-Tutorial.rst:8-44](), [docs/VLSI/Sky130-Commercial-Tutorial.rst:8-44](), [docs/VLSI/ASAP7-Tutorial.rst:8-48]()

---

## Setup and Configuration

Setting up the VLSI flow involves initializing the Hammer plugins via scripts, configuring environment variables (`env.yml`), and setting design parameters.

### Initialization & Configuration Files

To initialize the VLSI flow environment and clone required tech/tool plugins, run:

```shell
./scripts/init-vlsi.sh <tech_name> [<open_source_tool>]
```
For detailed steps on setting up configuration files (`env.yml`, technology IR files, tool configuration files, and design constraints), see [Hammer Integration](#8.1) and [VLSI Tutorials](#8.2).

Sources: [scripts/init-vlsi.sh:1-24](), [docs/VLSI/Sky130-OpenROAD-Tutorial.rst:45-67](), [docs/VLSI/Basic-Flow.rst:8-30]()

---

## Running the VLSI Flow

The underlying Make build system coordinates elaboration, memory generation, synthesis, place-and-route, signoff (DRC/LVS), simulation, and power analysis.

### Build and Implementation Targets

- **Buildfile Generation**: Elaborates Chisel into Verilog and creates Hammer configuration make targets:
  ```shell
  make buildfile CONFIG=<chipyard_config_name> tech_name=<tech_name> INPUT_CONFS="..."
  ```
  [docs/VLSI/Basic-Flow.rst:51-69]()

- **Synthesis**: Compiles RTL into a gate-level netlist:
  ```shell
  make syn CONFIG=<chipyard_config_name> tech_name=<tech_name>
  ```
  [docs/VLSI/ASAP7-Tutorial.rst:100-107]()

- **Place and Route**: Generates layout instances and routing:
  ```shell
  make par CONFIG=<chipyard_config_name> tech_name=<tech_name>
  ```
  [docs/VLSI/ASAP7-Tutorial.rst:108-127]()

- **DRC & LVS**: Signoff checks for layout rules and netlist equivalence:
  ```shell
  make drc CONFIG=<chipyard_config_name> tech_name=<tech_name>
  make lvs CONFIG=<chipyard_config_name> tech_name=<tech_name>
  ```
  [docs/VLSI/ASAP7-Tutorial.rst:128-139]()

- **Simulation & Power**: Hierarchical or top-level gate-level simulations and power estimation:
  ```shell
  make sim-par CONFIG=<chipyard_config_name> BINARY=<path/to/binary>
  make power-par CONFIG=<chipyard_config_name> BINARY=<path/to/binary>
  ```
  [vlsi/sim.mk:1-154](), [vlsi/power.mk:1-82](), [docs/VLSI/Advanced-Usage.rst:74-109]()

Sources: [vlsi/Makefile:1-177](), [vlsi/sim.mk:1-167](), [vlsi/power.mk:1-82](), [docs/VLSI/Advanced-Usage.rst:1-127]()

---

