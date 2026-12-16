<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 6 Target-Specific Synthesis · fetched 2026-11-19 -->

# Target-Specific Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [passes/techmap/extract_counter.cc](passes/techmap/extract_counter.cc)
- [passes/techmap/nlutmap.cc](passes/techmap/nlutmap.cc)
- [passes/techmap/shregmap.cc](passes/techmap/shregmap.cc)
- [techlibs/achronix/synth_achronix.cc](techlibs/achronix/synth_achronix.cc)
- [techlibs/anlogic/synth_anlogic.cc](techlibs/anlogic/synth_anlogic.cc)
- [techlibs/coolrunner2/synth_coolrunner2.cc](techlibs/coolrunner2/synth_coolrunner2.cc)
- [techlibs/easic/synth_easic.cc](techlibs/easic/synth_easic.cc)
- [techlibs/greenpak4/Makefile.inc](techlibs/greenpak4/Makefile.inc)
- [techlibs/greenpak4/cells_blackbox.v](techlibs/greenpak4/cells_blackbox.v)
- [techlibs/greenpak4/cells_map.v](techlibs/greenpak4/cells_map.v)
- [techlibs/greenpak4/cells_sim.v](techlibs/greenpak4/cells_sim.v)
- [techlibs/greenpak4/cells_sim_ams.v](techlibs/greenpak4/cells_sim_ams.v)
- [techlibs/greenpak4/cells_sim_digital.v](techlibs/greenpak4/cells_sim_digital.v)
- [techlibs/greenpak4/cells_sim_wip.v](techlibs/greenpak4/cells_sim_wip.v)
- [techlibs/greenpak4/gp_dff.lib](techlibs/greenpak4/gp_dff.lib)
- [techlibs/greenpak4/synth_greenpak4.cc](techlibs/greenpak4/synth_greenpak4.cc)
- [techlibs/ice40/Makefile.inc](techlibs/ice40/Makefile.inc)
- [techlibs/ice40/abc9_model.v](techlibs/ice40/abc9_model.v)
- [techlibs/ice40/arith_map.v](techlibs/ice40/arith_map.v)
- [techlibs/ice40/cells_map.v](techlibs/ice40/cells_map.v)
- [techlibs/ice40/cells_sim.v](techlibs/ice40/cells_sim.v)
- [techlibs/ice40/ff_map.v](techlibs/ice40/ff_map.v)
- [techlibs/ice40/ice40_opt.cc](techlibs/ice40/ice40_opt.cc)
- [techlibs/ice40/ice40_wrapcarry.cc](techlibs/ice40/ice40_wrapcarry.cc)
- [techlibs/ice40/synth_ice40.cc](techlibs/ice40/synth_ice40.cc)
- [techlibs/intel/synth_intel.cc](techlibs/intel/synth_intel.cc)
- [techlibs/sf2/synth_sf2.cc](techlibs/sf2/synth_sf2.cc)
- [techlibs/xilinx/Makefile.inc](techlibs/xilinx/Makefile.inc)
- [techlibs/xilinx/cells_map.v](techlibs/xilinx/cells_map.v)
- [techlibs/xilinx/ff_map.v](techlibs/xilinx/ff_map.v)
- [techlibs/xilinx/mux_map.v](techlibs/xilinx/mux_map.v)
- [techlibs/xilinx/synth_xilinx.cc](techlibs/xilinx/synth_xilinx.cc)

</details>



Target-specific synthesis in Yosys is the final stage of the RTL synthesis process that transforms optimized designs into technology-specific implementations for particular FPGA and ASIC architectures. While the [Technology Mapping](#5) process converts generic gates into abstract technology primitives, target-specific synthesis applies vendor-specific optimizations and maps to actual device primitives.

## Overview of Target-Specific Synthesis

Target-specific synthesis commands in Yosys (e.g., `synth_xilinx`, `synth_ice40`, `synth_intel`) orchestrate a sequence of transformation passes tailored to specific architectures. These commands ensure that designs are optimized for the target's unique features, such as Carry Chains, DSP blocks, and specialized Memory primitives.

```mermaid
flowchart TD
    RTLIL["RTLIL Representation"]
    TechMap["Technology Mapping"]
    TargetSynth["Target-Specific Synthesis"]
    Output["Output Files (EDIF/BLIF/JSON/VQM)"]
    
    RTLIL --> TechMap
    TechMap --> TargetSynth
    TargetSynth --> Output
    
    subgraph Targets["Target-Specific Synthesis Commands"]
        XilinxSynth["synth_xilinx<br>Xilinx FPGAs"]
        iCE40Synth["synth_ice40<br>Lattice iCE40"]
        IntelSynth["synth_intel<br>Intel FPGAs"]
        GP4Synth["synth_greenpak4<br>Silego GreenPAK4"]
    end
    
    TargetSynth --- Targets
```

Sources: [techlibs/xilinx/synth_xilinx.cc:29-143](), [techlibs/ice40/synth_ice40.cc:28-124](), [techlibs/intel/synth_intel.cc:29-88](), [techlibs/greenpak4/synth_greenpak4.cc:28-68]()

## Synthesis Command Architecture

All target-specific synthesis commands are implemented as subclasses of the `ScriptPass` class. This allows them to define a "recipe" of other Yosys passes to execute in a specific order.

```mermaid
classDiagram
    class ScriptPass {
        <<interface>>
        +script()
        +execute()
    }
    class SynthXilinxPass {
        +family: string
        +script() override
    }
    class SynthIce40Pass {
        +device_opt: string
        +script() override
    }
    class SynthIntelPass {
        +family_opt: string
        +script() override
    }
    class SynthGreenPAK4Pass {
        +part: string
        +script() override
    }
    ScriptPass <|-- SynthXilinxPass
    ScriptPass <|-- SynthIce40Pass
    ScriptPass <|-- SynthIntelPass
    ScriptPass <|-- SynthGreenPAK4Pass
```

Sources: [techlibs/xilinx/synth_xilinx.cc:29-31](), [techlibs/ice40/synth_ice40.cc:28-30](), [techlibs/intel/synth_intel.cc:29-30](), [techlibs/greenpak4/synth_greenpak4.cc:28-30]()

## Supported Target Families

### Xilinx FPGAs
The `synth_xilinx` command targets Xilinx devices from Spartan 3 through UltraScale+. It handles complex mapping for DSP48 slices, SRL16E/SRLC32E shift registers, and various Block RAM configurations. For details, see [Xilinx FPGAs](#6.1).

*   **Families:** `xc7` (default), `xcu`, `xcup`, `xc6s`, `xc5v`, etc. [techlibs/xilinx/synth_xilinx.cc:55-70]()
*   **Key Features:** Wide LUT muxing (MUXF7/8/9), Carry4 mapping, and URAM inference for UltraScale+. [techlibs/xilinx/synth_xilinx.cc:95-115]()

### Lattice iCE40
The `synth_ice40` command provides a mature flow for Lattice iCE40 FPGAs, supporting the HX, LP, and UltraPlus (U) series. For details, see [Lattice iCE40](#6.2).

*   **Key Passes:** `ice40_opt` for architecture-specific logic reduction [techlibs/ice40/ice40_opt.cc:204-205](), `ice40_wrapcarry` for carry chain handling [techlibs/ice40/Makefile.inc:23]().
*   **Resources:** SB_LUT4, SB_CARRY, SB_RAM40_4K, and SB_SPRAM256KA. [techlibs/ice40/synth_ice40.cc:80-94]()

### Lattice ECP5
The `synth_ecp5` flow (and related `synth_lattice` for MachXO2/Nexus) maps to Lattice's mid-range FPGA architectures. For details, see [Lattice ECP5](#6.3).

### Other FPGA and ASIC Targets
Yosys supports a vast array of other targets through specialized `synth_*` commands. For details, see [Other FPGA and ASIC Targets](#6.4).

| Target | Command | Key Primitives / Features |
| :--- | :--- | :--- |
| **Intel (Altera)** | `synth_intel` | MAX10, Cyclone IV/10LP. [techlibs/intel/synth_intel.cc:40-45]() |
| **GreenPAK4** | `synth_greenpak4` | `GP_LUT`, `GP_DFF`, `GP_SHREG`. [techlibs/greenpak4/synth_greenpak4.cc:181-191]() |
| **CoolRunner2** | `synth_coolrunner2` | CPLD macrocells. [techlibs/coolrunner2/synth_coolrunner2.cc:1]() |
| **Anlogic** | `synth_anlogic` | Eagle family FPGAs. [techlibs/anlogic/synth_anlogic.cc:1]() |

## Core Sub-systems for Target Synthesis

### Shift Register Mapping (`shregmap`)
Many FPGAs (Xilinx, GreenPAK4) have specialized hardware for shift registers. The `shregmap` pass identifies flip-flop chains and converts them to target primitives like `SRL16E` or `GP_SHREG`.
*   **Implementation:** [passes/techmap/shregmap.cc:95-110]()
*   **GreenPAK4 Example:** [passes/techmap/shregmap.cc:56-93]()

### Counter Extraction (`extract_counter`)
This pass identifies adder-based counters and maps them to specialized counter primitives if available on the target (e.g., GreenPAK4 `GP_DCMP`).
*   **Implementation:** [passes/techmap/extract_counter.cc:90-111]()
*   **Logic:** Analyzes `$alu` cells for increment/decrement patterns. [passes/techmap/extract_counter.cc:123-162]()

### Architecture-Specific Optimization
Targets often require a final cleanup pass to merge or simplify technology-specific cells. For example, `ice40_opt` simplifies `SB_CARRY` and `SB_LUT4` combinations that have constant inputs.
*   **Implementation:** [techlibs/ice40/ice40_opt.cc:36-156]()

## Target Techlibs Structure
Each target's support is located in `techlibs/<target>/` and typically includes:
1.  **Synthesis Script:** `synth_<target>.cc` (The main entry point).
2.  **Simulation Models:** `cells_sim.v` (Verilog models for functional simulation). [techlibs/ice40/cells_sim.v:1-121]()
3.  **Mapping Files:** `cells_map.v` (Techmap rules for converting RTLIL to primitives). [techlibs/xilinx/cells_map.v:21-30]()
4.  **Timing Models:** `abc9_model.v` (Used by the ABC9 timing-driven synthesis flow). [techlibs/xilinx/Makefile.inc:48]()

Sources: [techlibs/xilinx/Makefile.inc:1-65](), [techlibs/ice40/Makefile.inc:1-27](), [techlibs/greenpak4/Makefile.inc:1-10]()

---

