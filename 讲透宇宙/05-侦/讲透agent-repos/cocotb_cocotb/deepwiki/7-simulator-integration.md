<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 7 Simulator Integration · fetched 2026-11-19 -->

# Simulator Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cocotb_build_libs.py](cocotb_build_libs.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/custom_flows.rst](docs/source/custom_flows.rst)
- [docs/source/library_reference_c.rst](docs/source/library_reference_c.rst)
- [docs/source/newsfragments/5207.change.rst](docs/source/newsfragments/5207.change.rst)
- [docs/source/newsfragments/5516.change.rst](docs/source/newsfragments/5516.change.rst)
- [docs/source/newsfragments/5516.removal.1.rst](docs/source/newsfragments/5516.removal.1.rst)
- [docs/source/newsfragments/5516.removal.rst](docs/source/newsfragments/5516.removal.rst)
- [docs/source/simulator_support.rst](docs/source/simulator_support.rst)
- [src/cocotb/share/include/gpi.h](src/cocotb/share/include/gpi.h)
- [src/cocotb/share/lib/gpi/GpiCbHdl.cpp](src/cocotb/share/lib/gpi/GpiCbHdl.cpp)
- [src/cocotb/share/lib/gpi/GpiCommon.cpp](src/cocotb/share/lib/gpi/GpiCommon.cpp)
- [src/cocotb/share/lib/gpi/dynload.cpp](src/cocotb/share/lib/gpi/dynload.cpp)
- [src/cocotb_tools/config.py](src/cocotb_tools/config.py)
- [src/cocotb_tools/runner.py](src/cocotb_tools/runner.py)

</details>



## Purpose and Scope

This page explains how cocotb interfaces with HDL simulators to enable Python-based testbenches. It covers the multi-layer architecture that bridges Python code to simulator internals through standardized procedural interfaces.

For detailed information about the Generic Procedural Interface (GPI) C/C++ implementation, see [Generic Programming Interface (GPI)](#7.1). For simulator-specific configurations and limitations, see [Simulator Support](#7.2).

## Overview

cocotb uses a layered architecture to communicate between Python testbenches and HDL simulators. The integration stack consists of:

1.  **Python API Layer** - User-facing interfaces (`dut.signal.value`, triggers, handles).
2.  **PyGPI Extension** - Python C extension module (`cocotb.simulator`).
3.  **GPI Core** - C/C++ abstraction layer (`libgpi`, `libgpilog`, `libcocotbutils`).
4.  **Interface Libraries** - Simulator-specific implementations (`libcocotbvpi_*`, `libcocotbvhpi_*`, `libcocotbfli_*`).
5.  **Standard Interfaces** - IEEE VPI/VHPI or proprietary FLI.
6.  **Simulator** - The HDL simulator executable.

This layered design allows cocotb to support 10+ simulators with a single Python API.

**Sources**: [docs/source/library_reference_c.rst:1-56](), [src/cocotb_tools/config.py:118-173]()

## Integration Architecture

The following diagram bridges the high-level Python concepts to the underlying C++ entities and simulator interfaces.

**Integration Stack Mapping**
```mermaid
graph TB
    subgraph "Python_Space"
        User["User Test Code<br/>@cocotb.test"]
        HandleAPI["Handle API<br/>SimHandleBase"]
        TriggerAPI["Trigger API<br/>GPITrigger"]
    end
    
    subgraph "PyGPI_Bridge"
        SimModule["cocotb.simulator<br/>(C Extension)"]
        EntryPoint["pygpi_entry_point()"]
    end
    
    subgraph "GPI_Core_C_CPP"
        LibGPI["libgpi<br/>GpiCommon.cpp"]
        LibGPILog["libgpilog<br/>logging.hpp"]
        GpiHdl["GpiHdl Base Class"]
    end
    
    subgraph "Simulator_Interface_Libraries"
        VPI_Lib["libcocotbvpi_sim<br/>VpiImpl.cpp"]
        VHPI_Lib["libcocotbvhpi_sim<br/>VhpiImpl.cpp"]
        FLI_Lib["libcocotbfli_sim<br/>FliImpl.cpp"]
    end
    
    subgraph "HDL_Simulators"
        Icarus["Icarus Verilog<br/>(VPI)"]
        Verilator["Verilator<br/>(VPI)"]
        Questa["Siemens Questa<br/>(VPI/VHPI/FLI)"]
        GHDL["GHDL<br/>(VPI/VHPI)"]
    end
    
    User --> HandleAPI
    HandleAPI --> SimModule
    TriggerAPI --> SimModule
    
    SimModule --> EntryPoint
    SimModule --> LibGPI
    
    LibGPI --> GpiHdl
    LibGPI --> LibGPILog
    
    GpiHdl --> VPI_Lib
    GpiHdl --> VHPI_Lib
    GpiHdl --> FLI_Lib
    
    VPI_Lib --> Icarus
    VPI_Lib --> Verilator
    VHPI_Lib --> GHDL
    FLI_Lib --> Questa
```

**Sources**: [docs/source/library_reference_c.rst:1-11](), [src/cocotb/share/lib/gpi/GpiCommon.cpp:21-91](), [src/cocotb_tools/config.py:112-115](), [src/cocotb/share/lib/gpi/GpiCbHdl.cpp:49-51]()

## Standard Simulator Interfaces

cocotb interfaces with simulators through industry-standard procedural interfaces and one proprietary interface:

### VPI (Verilog Procedural Interface)
VPI is the IEEE 1364 standard for accessing Verilog simulation internals. It provides object iteration, signal value access, and callback registration.
**Used by**: Icarus Verilog, Verilator, Synopsys VCS, and Verilog portions of mixed-language designs. [docs/source/simulator_support.rst:19-206]()

### VHPI (VHDL Procedural Interface)
VHPI is the IEEE 1076 standard for accessing VHDL simulation internals. It provides hierarchy traversal and signal manipulation for VHDL.
**Used by**: GHDL, NVC, and VHDL portions of mixed-language designs. [docs/source/simulator_support.rst:248-283]()

### FLI (Foreign Language Interface)
FLI is a proprietary Siemens EDA interface. cocotb uses FLI for VHDL designs in Questa/ModelSim where VHPI has limitations or for improved performance. [docs/source/custom_flows.rst:113-137]()

**Sources**: [docs/source/simulator_support.rst:1-12](), [src/cocotb/share/include/gpi.h:10-32]()

## Library Architecture

cocotb's C/C++ libraries are organized in a modular structure. Interface libraries follow a naming pattern: `libcocotb<interface>_<simulator>`.

| Interface | Simulator | Library Name | Native Extension |
| :--- | :--- | :--- | :--- |
| VPI | Icarus | `libcocotbvpi_icarus` | `.so` / `.dll` |
| VPI | Verilator | `libcocotbvpi_verilator` | `.so` / `.dll` |
| VHPI | NVC | `libcocotbvhpi_nvc` | `.so` / `.dll` |
| FLI | Questa | `libcocotbfli_questa` | `.so` / `.dll` |

The library path is determined by `lib_name_path(interface, simulator)` in `src/cocotb_tools/config.py`.

**Library Component Hierarchy**
```mermaid
graph LR
    subgraph "Core_Runtime"
        gpi_h["gpi.h<br/>(C API)"]
        gpi_common["GpiCommon.cpp<br/>(Implementation)"]
        gpi_priv["gpi_priv.hpp<br/>(Internal Classes)"]
    end
    
    subgraph "Object_Handles"
        GpiObjHdl["GpiObjHdl<br/>(Signal/Module)"]
        GpiCbHdl["GpiCbHdl<br/>(Callbacks)"]
        GpiIterator["GpiIterator<br/>(Discovery)"]
    end
    
    subgraph "Simulator_Backends"
        VpiImpl["VpiImpl<br/>(Verilog)"]
        VhpiImpl["VhpiImpl<br/>(VHDL)"]
        FliImpl["FliImpl<br/>(Questa)"]
    end
    
    gpi_h --> gpi_common
    gpi_common --> GpiObjHdl
    gpi_common --> GpiCbHdl
    
    GpiObjHdl --> VpiImpl
    GpiObjHdl --> VhpiImpl
    GpiObjHdl --> FliImpl
```

**Sources**: [src/cocotb/share/include/gpi.h:57-83](), [src/cocotb/share/lib/gpi/GpiCommon.cpp:142-183](), [src/cocotb_tools/config.py:118-173](), [src/cocotb/share/lib/gpi/GpiCbHdl.cpp:10-44]()

## Initialization and Entry Points

### Simulator Loading Process
When a simulator starts, it loads the cocotb interface library (e.g., via `-pli` or `-loadvhpi`). The library then:
1.  Registers the GPI implementation via `gpi_register_impl`. [src/cocotb/share/lib/gpi/GpiCommon.cpp:79-91]()
2.  Loads the Python interpreter using the path provided by `COCOTB_PYTHON_BIN`. [docs/source/custom_flows.rst:16-22]()
3.  Initializes the `cocotb.simulator` module.
4.  Executes the entry point defined in `GPI_USERS`. [src/cocotb/share/lib/gpi/GpiCommon.cpp:185-214]()

### Key Environment Variables
| Variable | Purpose | Source |
| :--- | :--- | :--- |
| `GPI_USERS` | List of native libraries/functions to load after GPI init. | [docs/source/library_reference_c.rst:15-40]() |
| `GPI_EXTRA` | Extra libraries to load (e.g., for mixed-language). | [docs/source/library_reference_c.rst:41-63]() |
| `PYGPI_PYTHON_BIN` | Path to the Python binary used for the test. | [src/cocotb_tools/config.py:104]() |

**Sources**: [src/cocotb/share/lib/gpi/GpiCommon.cpp:142-214](), [docs/source/building.rst:57-70](), [src/cocotb_tools/config.py:50-109]()

## Handle System Integration

The handle system provides Python access to simulator objects through an opaque handle `gpi_sim_hdl`.

### Handle Operations and GPI Calls
Python handle operations map to specific GPI C functions:
*   **Discovery**: `gpi_get_root_handle` and `gpi_get_handle_by_name`. [src/cocotb/share/include/gpi.h:157-175]()
*   **Properties**: `gpi_get_objtype` (e.g., `GPI_MODULE`, `GPI_LOGIC_ARRAY`). [src/cocotb/share/include/gpi.h:194-225]()
*   **Iteration**: `gpi_iterate` to traverse hierarchy. [src/cocotb/share/include/gpi.h:59-82]()

**Sources**: [src/cocotb/share/include/gpi.h:45-83](), [src/cocotb/share/lib/gpi/GpiCbHdl.cpp:10-44]()

## Mixed-Language Simulation

For designs containing both Verilog and VHDL, cocotb can load multiple interface libraries.
*   The primary interface is loaded by the simulator directly.
*   Secondary interfaces are loaded via the `GPI_EXTRA` environment variable. [docs/source/library_reference_c.rst:41-63]()
*   `VHDL_GPI_INTERFACE` can explicitly set whether to use `vpi`, `vhpi`, or `fli` for VHDL components. [docs/source/building.rst:63-70]()

**Sources**: [docs/source/custom_flows.rst:64-137](), [src/cocotb_tools/runner.py:178-208]()

## Summary

The simulator integration layer is a robust C++ abstraction that shields the Python framework from the complexities of various HDL simulator APIs. By providing a unified `gpi.h` interface, cocotb ensures that testbenches remain portable across Icarus, Verilator, Questa, VCS, and other supported tools.

For detailed implementation of these layers, see:
- [Generic Programming Interface (GPI)](#7.1)
- [Simulator Support](#7.2)

---

