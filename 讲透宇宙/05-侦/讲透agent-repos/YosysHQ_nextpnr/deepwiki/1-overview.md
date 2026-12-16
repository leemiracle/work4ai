<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/nextpnr · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/build_himbaechel.sh](.github/ci/build_himbaechel.sh)
- [3rdparty/json11/LICENSE.txt](3rdparty/json11/LICENSE.txt)
- [3rdparty/json11/json11.cpp](3rdparty/json11/json11.cpp)
- [3rdparty/json11/json11.hpp](3rdparty/json11/json11.hpp)
- [README.md](README.md)
- [cmake/FindApycula.cmake](cmake/FindApycula.cmake)
- [common/kernel/command.cc](common/kernel/command.cc)
- [common/place/detail_place_cfg.h](common/place/detail_place_cfg.h)
- [common/place/detail_place_core.cc](common/place/detail_place_core.cc)
- [common/place/detail_place_core.h](common/place/detail_place_core.h)
- [common/place/parallel_refine.cc](common/place/parallel_refine.cc)
- [common/place/parallel_refine.h](common/place/parallel_refine.h)
- [common/place/place_common.cc](common/place/place_common.cc)
- [common/place/place_common.h](common/place/place_common.h)
- [common/place/placer1.cc](common/place/placer1.cc)
- [common/place/placer_heap.cc](common/place/placer_heap.cc)
- [common/place/placer_heap.h](common/place/placer_heap.h)
- [common/place/placer_static.cc](common/place/placer_static.cc)
- [docs/coding.md](docs/coding.md)
- [docs/faq.md](docs/faq.md)
- [ecp5/main.cc](ecp5/main.cc)
- [generic/main.cc](generic/main.cc)
- [generic/pack.cc](generic/pack.cc)
- [himbaechel/main.cc](himbaechel/main.cc)
- [ice40/main.cc](ice40/main.cc)
- [json/jsonwrite.cc](json/jsonwrite.cc)

</details>



This document provides an introduction to nextpnr, an open-source FPGA place and route tool designed to support multiple FPGA architectures. It explains the core concepts, architecture, and workflow of nextpnr, serving as a starting point for understanding the codebase. For more detailed information on specific components, refer to the other wiki pages.

## What is nextpnr?

nextpnr is a vendor-neutral, timing-driven, FPGA place and route tool that takes a synthesized netlist (typically from Yosys) and maps it to a specific FPGA architecture to produce a bitstream that can be loaded onto an FPGA device.

Distinguishing features of nextpnr include:
- Support for multiple FPGA architectures through a common API
- Timing-driven placement and routing
- Python API for scripting and extending functionality
- GUI for visualization and interactive design exploration
- Fully open-source implementation

Sources: [README.md:1-20](), [ice40/main.cc:1-26]()

## Supported Architectures

nextpnr supports several FPGA architectures through architecture-specific implementations:

| Architecture | Vendor | Device Families | Status |
|--------------|--------|-----------------|--------|
| iCE40 | Lattice | iCE40 (LP, HX, UP) | Stable |
| ECP5 | Lattice | ECP5, ECP5-5G | Stable |
| Nexus | Lattice | Nexus | Experimental |
| MachXO2 | Lattice | MachXO2 | Experimental |
| Mistral | Intel | Cyclone V | Experimental |
| Himbächel | Various | Gowin, Xilinx, NG-Ultra | Framework |
| Generic | N/A | User-defined | Framework |

Himbächel is a framework for building support for larger FPGA architectures that share common structures, with specific microarchitecture backends.

Sources: [README.md:7-16](), [README.md:143-161]()

## Design Flow

A typical nextpnr workflow involves the following steps:

```mermaid
flowchart LR
    synth["Synthesis (Yosys)"] -->|JSON| nextpnr
    constraints["Constraints (LPF/PCF)"] --> nextpnr

    subgraph nextpnr["nextpnr"]
        pack["Pack"] --> place["Place"]
        place --> route["Route"]
        route --> bitstream["Bitstream Generation"]
    end

    nextpnr -->|Bitstream| prog["FPGA Programming"]
```

1. **Input**: JSON netlist from a synthesis tool (typically Yosys) and constraint files
2. **Packing**: Groups cells from synthesis into device-specific cells
3. **Placement**: Assigns physical locations (BELs) to cells
4. **Routing**: Connects nets between cells using the available routing resources
5. **Bitstream Generation**: Generates a configuration file for the FPGA

Sources: [README.md:54-93](), [common/kernel/command.cc:584-696]()

## System Architecture

nextpnr is built around a central context object that holds the design, chip database, and settings. Architecture-specific code is implemented through the Architecture API.

```mermaid
classDiagram
    class Context {
        +ArchArgs archArgs
        +dict~IdString,CellInfo~ cells
        +dict~IdString,NetInfo~ nets
        +dict~IdString,PortInfo~ ports
        +settings
        +pack()
        +place()
        +route()
    }
    
    class Arch {
        +init()
        +getBelByLocation()
        +checkBelAvail()
        +bindBel()
        +checkPipAvail()
        +estimateDelay()
    }
    
    class CommandHandler {
        +parseOptions()
        +setupContext()
        +createContext()
        +executeMain()
        +exec()
    }
    
    Context --> Arch : implements
    CommandHandler --> Context : creates and manages
```

The `Context` class maintains the netlist information (cells and nets) and the state of the design. The `Arch` class, implemented differently for each supported architecture, provides specific functionality for working with a particular FPGA family. The `CommandHandler` parses command-line options and manages the overall execution flow.

Sources: [common/kernel/command.cc:69-232](), [common/kernel/command.cc:427-575]()

## Core Components

### Design Model

The design is represented by cells (instances of logic elements) connected by nets:

```mermaid
classDiagram
    class CellInfo {
        +IdString name
        +IdString type
        +dict~IdString,PortInfo~ ports
        +BelId bel
        +dict~IdString,Property~ attrs
        +dict~IdString,Property~ params
    }
    
    class NetInfo {
        +IdString name
        +PortRef driver
        +PortRefVector users
        +dict~WireId,PipVector~ wires
    }
    
    class PortInfo {
        +IdString name
        +NetInfo* net
        +PortType type
    }
    
    CellInfo --> PortInfo : has ports
    NetInfo --> CellInfo : connects cells
    PortInfo --> NetInfo : references
```

**Cells** represent instances of logic elements (LUTs, FFs, etc.) that have ports and can be placed on BELs.
**Nets** connect a driver port to one or more user (sink) ports.
**Ports** are the connection points of cells, defined as either inputs or outputs.

Sources: [docs/faq.md:9-17]()

### Architecture Database

The architecture database describes the physical resources of the FPGA:

```mermaid
classDiagram
    class Bel {
        +IdString name
        +IdString type
        +Loc location
    }
    
    class Wire {
        +IdString name
    }
    
    class Pip {
        +IdString name
        +WireId srcWire
        +WireId dstWire
        +delay_t delay
    }
    
    class BelPin {
        +IdString name
        +WireId wire
        +PortType type
    }
    
    Bel --> BelPin : has pins
    BelPin --> Wire : connects to
    Pip --> Wire : connects
```

**Bels** (Basic Elements) are the physical resources of the FPGA (LUTs, FFs, etc.) on which cells are placed.
**Wires** are physical connections on the FPGA.
**Pips** (Programmable Interconnect Points) are configurable connections between wires.

Sources: [docs/faq.md:19-26]()

## Command-Line Interface

The `CommandHandler` class processes command-line arguments and manages the overall execution flow. Each architecture has its own derived handler (`Ice40CommandHandler`, `ECP5CommandHandler`, etc.) that adds architecture-specific options.

Key command-line options:

| Option | Description |
|--------|-------------|
| --json | JSON design file to ingest |
| --pcf/--lpf | Pin constraint file(s) |
| --asc/--textcfg | Output bitstream file |
| --freq | Target frequency in MHz |
| --gui | Launch graphical user interface |
| --placer | Specify placer algorithm |
| --router | Specify router algorithm |

Sources: [common/kernel/command.cc:312-415](), [ice40/main.cc:47-86](), [ecp5/main.cc:47-90]()

## Placement System

nextpnr includes multiple placement algorithms:

1. **HeAP (Analytical Placer)**:
   - Based on the HeAP (Heterogeneous Analytical Placement) algorithm
   - Uses a quadratic solver to find optimal cell positions
   - Supports timing-driven placement

2. **Simulated Annealing**:
   - Traditional placement approach
   - Iteratively improves placement through random moves

3. **Static Placer**:
   - Uses force-directed placement techniques
   - Good for large designs with regular structures

The placement process involves:
1. Initial placement (random or based on constraints)
2. Iterative refinement to reduce wirelength and meet timing
3. Legalization to ensure valid placement

Sources: [common/place/placer_heap.cc:50-387](), [common/place/placer1.cc:51-199](), [common/place/placer_static.cc:242-562]()

## Routing System

The routing process connects nets using the available routing resources. Key components:

1. **Router1/Router2**: Different routing algorithms with different trade-offs
2. **Global Router**: Handles the routing of global networks like clocks
3. **Detailed Router**: Routes individual connections between logic cells

Routing is timing-driven, with delay estimates influencing routing decisions to meet timing constraints.

Sources: [docs/faq.md:47-62]()

## Building and Extending nextpnr

nextpnr uses CMake as its build system. Key build options:

| Option | Description |
|--------|-------------|
| -DARCH=xxx | Architecture to build (ice40, ecp5, nexus, generic, himbaechel) |
| -DBUILD_GUI=ON | Enable GUI support |
| -DBUILD_PYTHON=ON | Enable Python API |
| -DICESTORM_INSTALL_PREFIX=xxx | Path to IceStorm installation |
| -DTRELLIS_INSTALL_PREFIX=xxx | Path to Trellis installation |
| -DOXIDE_INSTALL_PREFIX=xxx | Path to Oxide installation |

Multiple architectures can be built with `-DARCH="ice40;ecp5"`.

Sources: [README.md:62-195]()

## Extending with New Architectures

New architectures are implemented by creating a new architecture-specific class that implements the Architecture API. The primary requirements are:

1. Implement architecture database access methods (getBels, getWires, getPips)
2. Implement delay estimation (estimateDelay)
3. Define constraints on resource availability (checkBelAvail, checkPipAvail)
4. Provide bitstream generation capability

Sources: [docs/faq.md:39-131](), [docs/coding.md:13-131]()

## Summary

nextpnr is a flexible, extensible FPGA place and route tool that supports multiple architectures through a common API. Its modular design allows for different placement and routing algorithms, while the architecture-specific implementations provide support for various FPGA families. The tool integrates into an open-source FPGA design flow, typically with Yosys for synthesis and architecture-specific tools for bitstream generation.

---

