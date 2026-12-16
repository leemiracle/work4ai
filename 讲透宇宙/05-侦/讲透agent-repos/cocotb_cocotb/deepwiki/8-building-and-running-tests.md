<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 8 Building and Running Tests · fetched 2026-11-19 -->

# Building and Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [cocotb_build_libs.py](cocotb_build_libs.py)
- [docs/source/building.rst](docs/source/building.rst)
- [docs/source/custom_flows.rst](docs/source/custom_flows.rst)
- [docs/source/diagrams/svg/counter.svg](docs/source/diagrams/svg/counter.svg)
- [docs/source/diagrams/xml/counter.drawio](docs/source/diagrams/xml/counter.drawio)
- [docs/source/first_steps.rst](docs/source/first_steps.rst)
- [docs/source/newsfragments/5516.change.rst](docs/source/newsfragments/5516.change.rst)
- [docs/source/newsfragments/5516.removal.1.rst](docs/source/newsfragments/5516.removal.1.rst)
- [docs/source/newsfragments/5516.removal.rst](docs/source/newsfragments/5516.removal.rst)
- [docs/source/runner.rst](docs/source/runner.rst)
- [docs/source/simulator_support.rst](docs/source/simulator_support.rst)
- [examples/Makefile](examples/Makefile)
- [src/cocotb_tools/check_results.py](src/cocotb_tools/check_results.py)
- [src/cocotb_tools/combine_results.py](src/cocotb_tools/combine_results.py)
- [src/cocotb_tools/config.py](src/cocotb_tools/config.py)
- [src/cocotb_tools/makefiles/Makefile.inc](src/cocotb_tools/makefiles/Makefile.inc)
- [src/cocotb_tools/makefiles/simulators/Makefile.activehdl](src/cocotb_tools/makefiles/simulators/Makefile.activehdl)
- [src/cocotb_tools/makefiles/simulators/Makefile.cvc](src/cocotb_tools/makefiles/simulators/Makefile.cvc)
- [src/cocotb_tools/makefiles/simulators/Makefile.ghdl](src/cocotb_tools/makefiles/simulators/Makefile.ghdl)
- [src/cocotb_tools/makefiles/simulators/Makefile.icarus](src/cocotb_tools/makefiles/simulators/Makefile.icarus)
- [src/cocotb_tools/makefiles/simulators/Makefile.ius](src/cocotb_tools/makefiles/simulators/Makefile.ius)
- [src/cocotb_tools/makefiles/simulators/Makefile.nvc](src/cocotb_tools/makefiles/simulators/Makefile.nvc)
- [src/cocotb_tools/makefiles/simulators/Makefile.questa](src/cocotb_tools/makefiles/simulators/Makefile.questa)
- [src/cocotb_tools/makefiles/simulators/Makefile.riviera](src/cocotb_tools/makefiles/simulators/Makefile.riviera)
- [src/cocotb_tools/makefiles/simulators/Makefile.vcs](src/cocotb_tools/makefiles/simulators/Makefile.vcs)
- [src/cocotb_tools/makefiles/simulators/Makefile.verilator](src/cocotb_tools/makefiles/simulators/Makefile.verilator)
- [src/cocotb_tools/makefiles/simulators/Makefile.xcelium](src/cocotb_tools/makefiles/simulators/Makefile.xcelium)
- [src/cocotb_tools/runner.py](src/cocotb_tools/runner.py)
- [tests/test_cases/test_inertial_writes/Makefile](tests/test_cases/test_inertial_writes/Makefile)

</details>



This page provides an overview of how to build HDL designs and execute cocotb tests. Cocotb offers two primary build system interfaces: the traditional Makefile-based flow and the programmatic Python Runner API. Both approaches ultimately invoke the same simulator commands and test execution mechanisms to link the HDL simulator with the cocotb Python framework.

For detailed information on specific build systems, see [Makefile Build System](#8.1) and [Python Runner](#8.2).

## Build System Overview

Cocotb provides two distinct interfaces for building HDL designs and running tests:

1.  **Makefile System**: Traditional build tool integration using Make variables and simulator-specific Makefiles.
2.  **Python Runner**: Programmatic Python API for building and testing, useful for `pytest` integration and automated CI workflows.

Title: Build Flow Architecture
```mermaid
graph TB
    subgraph "Makefile Flow [docs/source/building.rst]"
        MK_USER["User Makefile"]
        MK_VARS["Set Variables<br/>SIM, TOPLEVEL,<br/>VERILOG_SOURCES, etc."]
        MK_INCLUDE["include Makefile.sim"]
    end
    
    subgraph "Python Runner Flow [src/cocotb_tools/runner.py]"
        PY_IMPORT["from cocotb_tools.runner<br/>import get_runner"]
        PY_RUNNER["runner = get_runner(sim)"]
        PY_BUILD["runner.build(sources=...)"]
        PY_TEST["runner.test(test_module=...)"]
    end
    
    subgraph "Common Execution [src/cocotb_tools/runner.py]"
        COMPILE["HDL Compilation"]
        ENV_SETUP["Environment Setup<br/>COCOTB_TEST_MODULES<br/>COCOTB_RESULTS_FILE"]
        SIM_RUN["Simulator Execution<br/>(vsim/vvp/xrun/etc)"]
        TEST_EXEC["Test Discovery and Execution"]
        RESULTS["Generate results.xml"]
    end
    
    MK_USER --> MK_VARS
    MK_VARS --> MK_INCLUDE
    MK_INCLUDE --> COMPILE
    
    PY_IMPORT --> PY_RUNNER
    PY_RUNNER --> PY_BUILD
    PY_BUILD --> COMPILE
    PY_TEST --> ENV_SETUP
    
    COMPILE --> ENV_SETUP
    ENV_SETUP --> SIM_RUN
    SIM_RUN --> TEST_EXEC
    TEST_EXEC --> RESULTS
```
Sources: [src/cocotb_tools/runner.py:210-250](), [docs/source/building.rst:7-13]()

## HDL Compilation and Elaboration

Both build systems follow a common pattern for HDL compilation. The compilation step produces intermediate files specific to each simulator (e.g., `sim.vvp` for Icarus, or a C++ model for Verilator).

| Simulator | Compilation Command/Output | Elaboration Required |
|-----------|-------------------|---------------------|
| Icarus Verilog | `iverilog` -> `sim.vvp` | No [src/cocotb_tools/makefiles/simulators/Makefile.icarus:50-52]() |
| Verilator | `verilator` -> C++ Executable | No (compiled to executable) [src/cocotb_tools/makefiles/simulators/Makefile.verilator:60-65]() |
| Questa/ModelSim | `vlog`/`vcom` -> Work library | Yes (`vopt`) [docs/source/custom_flows.rst:113-137]() |
| Xcelium | `xrun` | Yes (often single-step) [docs/source/custom_flows.rst:140-163]() |
| VCS | `vcs` -> `simv` | Yes [src/cocotb_tools/makefiles/simulators/Makefile.vcs:49-54]() |
| GHDL | `ghdl -a` | No [docs/source/custom_flows.rst:165-171]() |
| NVC | `nvc -a` | Yes (`--elaborate`) [docs/source/custom_flows.rst:173-183]() |

Sources: [src/cocotb_tools/runner.py:210-235](), [docs/source/custom_flows.rst:24-190]()

## Test Execution and Result Reporting

Once HDL compilation completes, both build systems execute tests using the same underlying mechanism. The simulator loads cocotb's GPI libraries (VPI, VHPI, or FLI) which initialize the Python interpreter and execute the test modules.

Title: Bridging Python to Simulator Space
```mermaid
sequenceDiagram
    participant Runner as "Runner/Makefile [src/cocotb_tools/runner.py]"
    participant Env as "OS Environment [src/cocotb_tools/config.py]"
    participant Sim as "HDL Simulator [src/cocotb_tools/runner.py]"
    participant GPI as "libgpi [cocotb_build_libs.py]"
    participant PyGPI as "PyGPI Bridge [src/cocotb_tools/config.py]"
    
    Runner->>Env: Set COCOTB_TEST_MODULES
    Runner->>Env: Set GPI_USERS (libpython path)
    Runner->>Sim: Launch Process
    Sim->>GPI: Load Simulator Interface (VPI/VHPI/FLI)
    GPI->>PyGPI: pygpi_entry_point()
    PyGPI->>Runner: Execute @cocotb.test
    Runner->>Runner: Generate results.xml
```
Sources: [src/cocotb_tools/config.py:112-115](), [src/cocotb_tools/makefiles/Makefile.inc:106-122](), [src/cocotb_tools/runner.py:467-495]()

## Configuration Through Environment Variables

Cocotb is heavily configured via environment variables. These can be set manually in a shell, via a `Makefile`, or programmatically in the `Runner`.

**Essential Environment Variables**
*   `COCOTB_TEST_MODULES`: Comma-separated list of Python modules to search for tests [src/cocotb_tools/config.py:76-76]().
*   `COCOTB_TOPLEVEL`: The instance in the HDL hierarchy to use as the DUT [src/cocotb_tools/config.py:63-63]().
*   `TOPLEVEL_LANG`: The language of the toplevel (`verilog` or `vhdl`) [docs/source/building.rst:57-62]().
*   `COCOTB_RESULTS_FILE`: The filename for xUnit XML results (default: `results.xml`) [src/cocotb_tools/config.py:79-79]().

**Simulator Control Variables**
*   `GUI`: Set to `1` to enable simulator GUI mode [docs/source/building.rst:38-41]().
*   `WAVES`: Set to `1` to enable wave traces [docs/source/building.rst:52-55]().
*   `COCOTB_RANDOM_SEED`: Seed for the internal random number generator [src/cocotb_tools/config.py:64-64]().

Sources: [src/cocotb_tools/config.py:57-109](), [docs/source/building.rst:38-154]()

## The `cocotb-config` Utility

The `cocotb-config` script (implemented in `src/cocotb_tools/config.py`) is the central source of truth for locating cocotb assets. It is used by Makefiles and custom build flows to find the correct shared libraries.

*   `--makefiles`: Returns the path to the cocotb Makefile directory [src/cocotb_tools/config.py:185-188]().
*   `--lib-name-path <interface> <simulator>`: Returns the absolute path to a specific interface library (e.g., `libcocotbvpi_icarus.so`) [src/cocotb_tools/config.py:118-172]().
*   `--python-bin`: Returns the path to the Python executable associated with the cocotb installation [src/cocotb_tools/config.py:190-193]().
*   `--libpython`: Locates the `libpython` shared library required by the GPI [src/cocotb_tools/config.py:200-201]().

Sources: [src/cocotb_tools/config.py:118-210]()

## Platform-Specific Build Considerations

Cocotb's C++ libraries (GPI and simulator interfaces) are built using `cocotb_build_libs.py`. The build process varies significantly by platform:

*   **Windows (NT)**: Uses side-by-side (sxs) assembly manifests and application configurations to manage DLL dependencies [cocotb_build_libs.py:53-142](). It supports both `msvc` and `mingw` compilers [cocotb_build_libs.py:211-218]().
*   **Linux/macOS**: Uses standard shared object (`.so`) or dynamic library (`.dylib`) extensions [cocotb_build_libs.py:199-207]().
*   **Inertial Writes**: Some simulators (GHDL, NVC, Verilator) have `COCOTB_TRUST_INERTIAL_WRITES` enabled by default to improve performance [src/cocotb_tools/makefiles/Makefile.inc:141-147]().

Sources: [cocotb_build_libs.py:1-220](), [src/cocotb_tools/makefiles/Makefile.inc:141-147]()

---

