# Page: Overview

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

# Page: Architecture Support Overview

# Architecture Support Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/build_himbaechel.sh](.github/ci/build_himbaechel.sh)
- [README.md](README.md)
- [cmake/FindApycula.cmake](cmake/FindApycula.cmake)
- [common/kernel/relptr.h](common/kernel/relptr.h)
- [docs/coding.md](docs/coding.md)
- [docs/faq.md](docs/faq.md)
- [ecp5/arch.cc](ecp5/arch.cc)
- [ecp5/arch.h](ecp5/arch.h)
- [ecp5/arch_place.cc](ecp5/arch_place.cc)
- [ecp5/archdefs.h](ecp5/archdefs.h)
- [ecp5/bitstream.cc](ecp5/bitstream.cc)
- [ecp5/cells.cc](ecp5/cells.cc)
- [ecp5/cells.h](ecp5/cells.h)
- [ecp5/globals.cc](ecp5/globals.cc)
- [ecp5/globals.h](ecp5/globals.h)
- [ecp5/lpf.cc](ecp5/lpf.cc)
- [ecp5/pack.cc](ecp5/pack.cc)
- [generic/arch.cc](generic/arch.cc)
- [generic/arch.h](generic/arch.h)
- [generic/arch_pybindings.cc](generic/arch_pybindings.cc)
- [generic/archdefs.h](generic/archdefs.h)
- [gui/machxo2/mainwindow.cc](gui/machxo2/mainwindow.cc)
- [himbaechel/main.cc](himbaechel/main.cc)
- [himbaechel/uarch/gowin/constids.inc](himbaechel/uarch/gowin/constids.inc)
- [himbaechel/uarch/gowin/cst.cc](himbaechel/uarch/gowin/cst.cc)
- [himbaechel/uarch/gowin/globals.cc](himbaechel/uarch/gowin/globals.cc)
- [himbaechel/uarch/gowin/gowin.cc](himbaechel/uarch/gowin/gowin.cc)
- [himbaechel/uarch/gowin/gowin.h](himbaechel/uarch/gowin/gowin.h)
- [himbaechel/uarch/gowin/gowin_arch_gen.py](himbaechel/uarch/gowin/gowin_arch_gen.py)
- [himbaechel/uarch/gowin/gowin_utils.cc](himbaechel/uarch/gowin/gowin_utils.cc)
- [himbaechel/uarch/gowin/gowin_utils.h](himbaechel/uarch/gowin/gowin_utils.h)
- [himbaechel/uarch/gowin/pack.cc](himbaechel/uarch/gowin/pack.cc)
- [ice40/arch.cc](ice40/arch.cc)
- [ice40/arch.h](ice40/arch.h)
- [ice40/archdefs.h](ice40/archdefs.h)
- [machxo2/arch.cc](machxo2/arch.cc)
- [machxo2/arch.h](machxo2/arch.h)
- [machxo2/arch_place.cc](machxo2/arch_place.cc)
- [machxo2/archdefs.h](machxo2/archdefs.h)
- [machxo2/baseconfigs.cc](machxo2/baseconfigs.cc)
- [machxo2/bitstream.cc](machxo2/bitstream.cc)
- [machxo2/cells.cc](machxo2/cells.cc)
- [machxo2/cells.h](machxo2/cells.h)
- [machxo2/constids.inc](machxo2/constids.inc)
- [machxo2/facade_import.py](machxo2/facade_import.py)
- [machxo2/lpf.cc](machxo2/lpf.cc)
- [machxo2/machxo2_available.h.in](machxo2/machxo2_available.h.in)
- [machxo2/main.cc](machxo2/main.cc)
- [machxo2/pack.cc](machxo2/pack.cc)
- [mistral/arch.cc](mistral/arch.cc)
- [mistral/arch.h](mistral/arch.h)
- [mistral/archdefs.cc](mistral/archdefs.cc)
- [mistral/archdefs.h](mistral/archdefs.h)
- [mistral/bitstream.cc](mistral/bitstream.cc)
- [mistral/constids.inc](mistral/constids.inc)
- [mistral/delay.cc](mistral/delay.cc)
- [mistral/globals.cc](mistral/globals.cc)
- [mistral/io.cc](mistral/io.cc)
- [mistral/lab.cc](mistral/lab.cc)
- [mistral/m10k.cc](mistral/m10k.cc)
- [mistral/main.cc](mistral/main.cc)
- [mistral/pack.cc](mistral/pack.cc)
- [mistral/pins.cc](mistral/pins.cc)
- [mistral/qsf.cc](mistral/qsf.cc)
- [nexus/arch.cc](nexus/arch.cc)
- [nexus/arch.h](nexus/arch.h)
- [nexus/arch_place.cc](nexus/arch_place.cc)
- [nexus/archdefs.h](nexus/archdefs.h)
- [nexus/bba_version.inc](nexus/bba_version.inc)
- [nexus/constids.inc](nexus/constids.inc)
- [nexus/fasm.cc](nexus/fasm.cc)
- [nexus/global.cc](nexus/global.cc)
- [nexus/io.cc](nexus/io.cc)
- [nexus/main.cc](nexus/main.cc)
- [nexus/pack.cc](nexus/pack.cc)
- [nexus/pdc.cc](nexus/pdc.cc)
- [nexus/pins.cc](nexus/pins.cc)
- [nexus/post_place.cc](nexus/post_place.cc)

</details>



This page provides a comprehensive overview of the FPGA architecture support system in nextpnr. It explains the different FPGA families supported, how architecture implementations are structured in the codebase, and the mechanisms for integrating new architectures.

For information about specific architectures, see their respective pages: [ECP5 Architecture](#3.1), [iCE40 Architecture](#3.2), [Nexus Architecture](#3.3), [Himbaechel Architecture](#3.4), [MachXO2 Architecture](#3.5), and [Mistral Architecture](#3.6).

## Supported FPGA Architectures

nextpnr currently supports the following FPGA architectures:

| Architecture | Vendor | Status | Backend Project | Description |
|--------------|--------|--------|----------------|-------------|
| iCE40 | Lattice | Stable | Project IceStorm | Support for iCE40 LP/HX/UP/U series |
| ECP5 | Lattice | Stable | Project Trellis | Support for ECP5/ECP5-5G series |
| Nexus | Lattice | Stable | Project Oxide | Support for CrossLink-NX/Certus-NX series |
| MachXO2 | Lattice | Experimental | Project Trellis | Support for MachXO2 series |
| Himbaechel/Gowin | Gowin | Stable | Project Apicula | Support for LittleBee series |
| Himbaechel/NG-Ultra | NanoXplore | Stable | Project Beyond | Support for NG-Ultra FPGAs |
| Himbaechel/Xilinx | Xilinx | Experimental | | Support for Xilinx FPGAs |
| Mistral | Intel | Experimental | Mistral | Support for Cyclone V series |
| Generic | N/A | Experimental | N/A | User-defined architectures |

Sources: [README.md:8-17]()

## Architecture Support Hierarchy

nextpnr uses a pluggable architecture system with a well-defined hierarchy. All architecture implementations derive from a common `BaseArch` template class and provide architecture-specific implementations of a standard interface.

```mermaid
graph TD
    subgraph "Core Architecture"
        base["BaseArch<ArchRanges>"] --> ctx["Context"]
    end
    
    subgraph "Architecture Implementations"
        base --> ice40["Arch (iCE40)"]
        base --> ecp5["Arch (ECP5)"]
        base --> nexus["Arch (Nexus)"]
        base --> machxo2["Arch (MachXO2)"]
        base --> generic["Arch (Generic)"]
        base --> himbaechel["Arch (Himbächel)"]
    end
    
    subgraph "Himbächel Microarchitectures"
        himbaechel --> gowin["GowinImpl"]
        himbaechel --> xilinx["XilinxImpl"]
        himbaechel --> ngultra["NGUltraImpl"]
    end
    
    subgraph "Databases"
        ice40 -.-> ice40db["iCE40 ChipDB"]
        ecp5 -.-> ecp5db["ECP5 ChipDB"]
        nexus -.-> nexusdb["Nexus ChipDB"] 
        machxo2 -.-> machxo2db["MachXO2 ChipDB"]
        gowin -.-> gowindb["Gowin ChipDB"]
        ngultra -.-> ngultradb["NG-Ultra ChipDB"]
        xilinx -.-> xilinxdb["Xilinx ChipDB"]
    end
```

Sources: [ecp5/arch.cc:39-51](), [ice40/arch.cc:36-45](), [nexus/arch.cc:33-44](), [machxo2/arch.cc:36-47](), [generic/arch.cc:20-32](), [himbaechel/uarch/gowin/gowin.cc:20-47]()

## Architecture Implementation Structure

Each architecture implementation follows a common structure, centered around the `Arch` class which derives from `BaseArch<ArchRanges>`. This structure provides a consistent interface for working with different FPGA architectures.

```mermaid
classDiagram
    class BaseArch {
        +getBelByName()
        +getWireByName()
        +getPipByName()
        +place()
        +route()
    }
    
    class ArchRanges {
        +AllBelsRangeT
        +AllWiresRangeT
        +AllPipsRangeT
        +BelPinsRangeT
    }
    
    class Arch {
        -chip_info
        -package_info
        +Arch(ArchArgs)
        +place()
        +route()
        +getChipName()
    }
    
    BaseArch <|-- Arch
    Arch -- ArchRanges : uses
```

Core components in an architecture implementation:

1. **Bels** (Basic Elements): Logic elements like LUTs, FFs, DSPs, etc.
2. **Wires**: Routing resources in the FPGA fabric
3. **Pips** (Programmable Interconnect Points): Connections between wires
4. **Cells**: Logical instances placed onto Bels
5. **Nets**: Logical connections between cells

Sources: [ecp5/arch.h:92-141](), [ice40/arch.h:228-254](), [nexus/arch.h:53-135](), [generic/arch.h:46-68]()

## Architecture-Specific Data Structures

Each architecture implementation defines custom data structures to represent its FPGA family's specifics:

### iCE40

```
struct BelInfoPOD    // Bel information
struct WireInfoPOD   // Wire information with wire type enum
struct PipInfoPOD    // Pip information with delay data
struct PackageInfoPOD // Package pin information
struct ChipInfoPOD   // Overall chip information
```

### ECP5

```
struct BelWirePOD    // Bel-wire connection
struct BelInfoPOD    // Bel information
struct WireInfoPOD   // Wire information
struct PipInfoPOD    // Pip information with timing class
struct ChipInfoPOD   // Overall chip information
```

### Nexus

```
struct BelWirePOD     // Bel-wire connection
struct BelInfoPOD     // Bel information with relative location
struct LocWireInfoPOD // Wire information in a location
struct PipInfoPOD     // Pip information with flags
struct GridLocationPOD // Grid location information with flags
```

### Himbaechel/Gowin

```
struct TileExtraData  // Additional tile information
struct BottomIOCnd    // Bottom I/O configuration
struct SpineBel       // Spine-to-bel mapping
```

Sources: [ice40/arch.h:34-224](), [ecp5/arch.h:35-185](), [nexus/arch.h:54-394](), [himbaechel/uarch/gowin/gowin_arch_gen.py:128-188]()

## ChipDB System

The ChipDB system is central to nextpnr's architecture support. It stores FPGA architecture data in a compact binary format, which is loaded at runtime. Each architecture has a custom ChipDB generation process.

```mermaid
flowchart TD
    subgraph "ChipDB Generation Tools"
        ice40_py["ice40/chipdb.py"] --> ice40_bba["iCE40 BBA Files"]
        ecp5_py["ecp5/trellis_import.py"] --> ecp5_bba["ECP5 BBA Files"]
        nexus_cmd["prjoxide"] --> nexus_bba["Nexus BBA Files"]
        gowin_py["gowin_arch_gen.py"] --> gowin_bba["Gowin BBA Files"]
    end
    
    subgraph "Compilation Process"
        bba_files["BBA Files"] --> bbasm["bbasm Compiler"]
        bbasm --> chipdb["Binary ChipDB"]
    end
    
    subgraph "Runtime Loading"
        chipdb --> load["get_chipdb()"]
        load --> arch["Architecture Object"]
    end
    
    ice40_bba --> bba_files
    ecp5_bba --> bba_files
    nexus_bba --> bba_files
    gowin_bba --> bba_files
```

The ChipDB generation process typically includes:
1. Extracting FPGA data from vendor tools or documentation
2. Converting to intermediate Binary Blob Assembly (BBA) files
3. Compiling BBA files into binary ChipDB using bbasm
4. Loading the ChipDB at runtime in nextpnr

Sources: [ecp5/arch.cc:54-72](), [ice40/arch.cc:49-70](), [himbaechel/uarch/gowin/gowin_arch_gen.py:825-950]()

## Architecture API

The Architecture API defines the interface that all architecture implementations must provide. Key methods include:

```
// Bel-related methods
BelId getBelByName(IdStringList name)
IdStringList getBelName(BelId bel)
void bindBel(BelId bel, CellInfo *cell, PlaceStrength strength)
void unbindBel(BelId bel)
bool checkBelAvail(BelId bel)
BelId getBelByLocation(Loc loc)
IdString getBelType(BelId bel)

// Wire-related methods
WireId getWireByName(IdStringList name)
IdStringList getWireName(WireId wire)
void bindWire(WireId wire, NetInfo *net, PlaceStrength strength)
void unbindWire(WireId wire)
bool checkWireAvail(WireId wire)

// Pip-related methods
PipId getPipByName(IdStringList name)
IdStringList getPipName(PipId pip)
void bindPip(PipId pip, NetInfo *net, PlaceStrength strength)
void unbindPip(PipId pip)
bool checkPipAvail(PipId pip)

// Placement and routing methods
bool place()
bool route()
```

Sources: [ecp5/arch.h:520-940](), [ice40/arch.h:423-530]()

## Himbaechel Architecture Framework

The Himbaechel architecture is unique as it provides a framework for supporting multiple microarchitectures with similar characteristics through a plugin-style approach.

```mermaid
classDiagram
    class HimbaechelAPI {
        +init_database(Arch*)
        +init(Context*)
        +pack()
        +prePlace()
        +postPlace()
        +preRoute()
        +postRoute()
        +isBelLocationValid(BelId, bool)
        +getBelBucketForCellType(IdString)
        +isValidBelForCellType(IdString, BelId)
    }
    
    class GowinImpl {
        -chip_flags
        -bottom_io_cnd
        +init(Context*)
        +pack()
        +prePlace()
        +postPlace()
    }
    
    class NGUltraImpl {
        +init(Context*)
        +pack()
        +prePlace()
        +postPlace()
    }
    
    class XilinxImpl {
        +init(Context*)
        +pack()
        +prePlace()
        +postPlace()
    }
    
    HimbaechelAPI <|-- GowinImpl
    HimbaechelAPI <|-- NGUltraImpl
    HimbaechelAPI <|-- XilinxImpl
```

Each microarchitecture implements the Himbaechel API, allowing for architecture-specific details while sharing common infrastructural code.

Sources: [himbaechel/uarch/gowin/gowin.cc:22-47]()

## Generic Architecture

The Generic architecture provides a flexible framework for user-defined architectures. It allows users to:

1. Define custom FPGA architectures with arbitrary Bels, Wires, and Pips
2. Implement custom placement and routing algorithms
3. Experiment with new architectures without developing a complete backend

This is particularly useful for research, education, and prototyping new architectures.

Key features include:
- Methods to add custom Bels, Wires, and Pips programmatically
- Support for custom delay models
- Flexible cell and net placement

Sources: [generic/arch.cc:32-69](), [generic/arch.h:35-99]()

## Adding New Architecture Support

To add support for a new FPGA architecture in nextpnr, you need to:

1. Create a new directory for the architecture (e.g., `newarch/`)
2. Implement required classes and methods:
   - `Arch` class derived from `BaseArch<ArchRanges>`
   - `ArchRanges` with architecture-specific types
   - Architecture-specific data structures
   - ChipDB structures and loading logic
   - Placement and routing logic
3. Create ChipDB generation tools
4. Modify the CMake build system to include the new architecture

For architectures similar to existing ones, implementing a microarchitecture under the Himbaechel framework may be more efficient.

Sources: [README.md:143-173]()

## Build System Integration

Each architecture has its own build configuration and compilation process in the CMake system:

```mermaid
flowchart TD
    cmake[CMake Configuration] --> options[Build Options]
    options --> arch_opt[ARCH=...]
    options --> gui_opt[BUILD_GUI=...]
    options --> python_opt[BUILD_PYTHON=...]
    
    arch_opt --> ice40_build[Build nextpnr-ice40]
    arch_opt --> ecp5_build[Build nextpnr-ecp5]
    arch_opt --> nexus_build[Build nextpnr-nexus]
    arch_opt --> generic_build[Build nextpnr-generic]
    arch_opt --> himbaechel_build[Build nextpnr-himbaechel]
    
    ice40_build --> ice40_exe[nextpnr-ice40]
    ecp5_build --> ecp5_exe[nextpnr-ecp5]
    nexus_build --> nexus_exe[nextpnr-nexus]
    generic_build --> generic_exe[nextpnr-generic]
    himbaechel_build --> himbaechel_exe[nextpnr-himbaechel]
```

The build process includes:
1. Selecting the architecture(s) to build
2. Configuring architecture-specific dependencies
3. Compiling the core code and architecture-specific implementations
4. Linking with ChipDB data

Sources: [README.md:66-72](), [README.md:107-112](), [README.md:120-125]()

---

# Page: Design Flow and Usage

# Design Flow and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [common/kernel/arch_api.h](common/kernel/arch_api.h)
- [common/kernel/base_arch.h](common/kernel/base_arch.h)
- [common/route/router1.cc](common/route/router1.cc)
- [common/route/router2.cc](common/route/router2.cc)
- [docs/archapi.md](docs/archapi.md)
- [ecp5/constids.inc](ecp5/constids.inc)
- [ecp5/gfx.cc](ecp5/gfx.cc)
- [ecp5/gfx.h](ecp5/gfx.h)
- [ecp5/main.cc](ecp5/main.cc)
- [ecp5/trellis_import.py](ecp5/trellis_import.py)
- [generic/main.cc](generic/main.cc)
- [generic/pack.cc](generic/pack.cc)
- [ice40/chipdb.py](ice40/chipdb.py)
- [ice40/constids.inc](ice40/constids.inc)
- [ice40/gfx.cc](ice40/gfx.cc)
- [ice40/gfx.h](ice40/gfx.h)
- [ice40/main.cc](ice40/main.cc)
- [python/plot_congestion_by_coordinate.py](python/plot_congestion_by_coordinate.py)
- [python/plot_congestion_by_wiretype.py](python/plot_congestion_by_wiretype.py)

</details>



This page describes the typical workflow for using nextpnr, from input netlist to output bitstream. It explains the command-line interface, design flow steps, and architecture-specific considerations that users need to understand when implementing FPGA designs.

For information about specific architecture implementations, see [Architecture Implementations](#3).

## Overview of Design Flow

nextpnr is a place and route tool that fits into a complete FPGA design flow. It takes synthesized designs (typically from Yosys) and produces bitstreams that can be loaded onto an FPGA.

```mermaid
flowchart LR
    hdl["HDL Sources\n(Verilog/VHDL)"] --> synth["Synthesis\n(Yosys)"]
    synth -- "JSON Netlist" --> nextpnr["nextpnr\nPlace & Route"]
    constraints["Constraints\n(PCF/LPF)"] --> nextpnr
    nextpnr -- "Bitstream" --> prog["FPGA Programming\n(iceprog/openFPGALoader)"]
    
    subgraph "nextpnr internal flow"
        direction TB
        pack["Packing"] --> place["Placement"]
        place --> route["Routing"] 
        route --> bitgen["Bitstream Generation"]
    end
```

Sources: [ice40/main.cc:97-115](), [ecp5/main.cc:97-117]()

## Command Line Interface Structure

nextpnr uses architecture-specific executables with a common command handler framework. Each architecture implements its own command handler by inheriting from the base `CommandHandler` class.

```mermaid
classDiagram
    class CommandHandler {
        +exec()
        +createContext()
        +setupArchContext()
        +validate()
        +customAfterLoad()
        +customBitstream()
    }
    
    class ECP5CommandHandler {
        +getArchOptions()
        +createContext()
        +customAfterLoad()
        +customBitstream()
    }
    
    class Ice40CommandHandler {
        +getArchOptions()
        +createContext()
        +setupArchContext()
        +customAfterLoad()
        +customBitstream()  
    }
    
    CommandHandler <|-- ECP5CommandHandler
    CommandHandler <|-- Ice40CommandHandler
```

Sources: [ice40/main.cc:31-74](), [ecp5/main.cc:30-43](), [generic/main.cc:28-67]()

## Basic Usage

The general command-line usage for nextpnr follows this pattern:

```
nextpnr-<arch> --<device> --package <package> --json <netlist> --<constraint> <file> --<output> <file>
```

Where:
- `<arch>` is the target architecture (ice40, ecp5, etc.)
- `<device>` is the specific FPGA model
- `<package>` is the device package
- `<netlist>` is the JSON file from synthesis
- `<constraint>` is the constraint file type (pcf, lpf)
- `<output>` is the output file type (asc, textcfg)

### Common Command-Line Options

| Option | Description |
|--------|-------------|
| `--json <file>` | Input JSON netlist from synthesis |
| `--write <file>` | Write design to JSON file after processing |
| `--gui` | Start in GUI mode |
| `--verbose` | Verbose output |
| `--seed <int>` | Set random seed |
| `--freq <float>` | Target frequency for timing-driven optimization |

### Processing Options

| Option | Description |
|--------|-------------|
| `--run` | Run all design flow steps (default) |
| `--pack` | Run packing only |
| `--place` | Run placement only (implies packing) |
| `--route` | Run routing only (implies packing and placement) |

## Architecture-Specific Usage

### iCE40 Architecture

For iCE40 FPGAs, use `nextpnr-ice40` with these specific options:

| Option | Description |
|--------|-------------|
| `--hx1k`, `--hx8k`, `--up5k`, etc. | Set device type |
| `--package <pkg>` | Set device package (e.g., `ct256`, `sg48`) |
| `--pcf <file>` | PCF pin constraint file |
| `--asc <file>` | Output ASC bitstream file |
| `--promote-logic` | Enable promotion of logic signals to globals |
| `--no-promote-globals` | Disable automatic global promotion |

Example usage:

```bash
nextpnr-ice40 --hx8k --package ct256 --json design.json --pcf constraints.pcf --asc output.asc
```

Sources: [ice40/main.cc:48-86](), [ice40/main.cc:134-274]()

### ECP5 Architecture

For ECP5 FPGAs, use `nextpnr-ecp5` with these specific options:

| Option | Description |
|--------|-------------|
| `--25k`, `--45k`, `--85k`, etc. | Set device type |
| `--package <pkg>` | Set device package (e.g., `CABGA381`) |
| `--speed <grade>` | Set speed grade (6, 7, or 8) |
| `--lpf <file>` | LPF pin constraint file |
| `--textcfg <file>` | Output textual configuration |
| `--no-promote-globals` | Disable automatic global promotion |
| `--out-of-context` | For building pre-routed blocks |

Example usage:

```bash
nextpnr-ecp5 --85k --package CABGA381 --speed 8 --json design.json --lpf constraints.lpf --textcfg output.config
```

Sources: [ecp5/main.cc:47-89](), [ecp5/main.cc:134-248]()

## Detailed Design Flow

The design flow in nextpnr follows these main steps:

```mermaid
flowchart TD
    subgraph "Input Processing"
        json["JSON Netlist"] --> ctx["Create Context"]
        constraints["Constraints\n(PCF/LPF)"] --> ctx
    end
    
    subgraph "Core Processing"
        ctx --> pack["Packing"]
        pack --> place["Placement"]
        place --> route["Routing"]
    end
    
    subgraph "Output Generation" 
        route --> bitgen["Bitstream Generation"]
        bitgen --> asc["ASC (iCE40)"]
        bitgen --> textcfg["TextCfg (ECP5)"]
        bitgen --> other["Other Formats"]
    end
```

Sources: [ice40/main.cc:97-115](), [ecp5/main.cc:97-117](), [common/route/router1.cc](), [common/route/router2.cc]()

### 1. Input Files

#### JSON Netlist Format

The JSON netlist is produced by Yosys and contains:
- Cell instances and their types
- Net connections between cells
- Parameters and attributes

#### Constraint Files

Different architectures use different constraint formats:

- **iCE40:** PCF (Physical Constraint File)
  ```
  set_io led1 A3
  set_io clk C5
  set_frequency clk 12
  ```

- **ECP5:** LPF (Logical Pin File)
  ```
  LOCATE COMP "led1" SITE "A3";
  LOCATE COMP "clk" SITE "C5";
  FREQUENCY PORT "clk" 100.0 MHz;
  ```

Sources: [ice40/main.cc:97-106](), [ecp5/main.cc:264-291]()

### 2. Packing

Packing combines logic elements into physical device primitives:

- Combining LUTs and flip-flops into slices
- Packing carry chains
- Promoting global nets (clocks, resets, etc.)

Packing options include:
- `--promote-logic` - Promote logic signals to global routing (iCE40)
- `--no-promote-globals` - Disable automatic global promotion

Sources: [ice40/main.cc:265-268](), [ecp5/main.cc:255-258]()

### 3. Placement

Placement assigns physical locations to packed cells on the FPGA. nextpnr offers multiple placement algorithms:

- **Simulated Annealing (SA)** - Default placer that gradually optimizes placement through controlled randomization
- **Heap-based Analytical Placement (HeAP)** - Alternative placer that often produces better results for some designs

Placement options:
- `--placer heap` - Use analytical placer
- `--placer sa` - Use simulated annealing (default)
- `--seed <n>` - Set random seed for reproducible results

### 4. Routing

Routing connects placed cells according to the netlist. nextpnr provides two routing algorithms:

- **Router1** - Classic maze router (suitable for most designs)
- **Router2** - Connection-based router (better for congested designs)

Routing options:
- `--router router1` - Use the maze router (default)
- `--router router2` - Use the connection-based router

Sources: [common/route/router1.cc](), [common/route/router2.cc]()

### 5. Bitstream Generation

The final stage creates output files for programming the FPGA:

- **iCE40:** ASC format, later processed with `icepack` to create binary bitstream
  ```bash
  icepack output.asc output.bin
  ```

- **ECP5:** Textual configuration, later processed with `ecppack` to create binary bitstream
  ```bash
  ecppack output.config output.bit
  ```

Sources: [ice40/main.cc:108-114](), [ecp5/main.cc:113-116]()

## Device Options Reference

### iCE40 Device Family

```mermaid
flowchart TD
    ice40["nextpnr-ice40"] --> device["Device Type"]
    device --> lp["LP Series\n--lp384, --lp1k,\n--lp4k, --lp8k"]
    device --> hx["HX Series\n--hx1k, --hx4k, --hx8k"]
    device --> up["UP Series\n--up3k, --up5k"]
    device --> u["iCE5 Series\n--u1k, --u2k, --u4k"]
    
    ice40 --> package["Package\n--package"]
    package --> p1["tq144"]
    package --> p2["ct256"]
    package --> p3["sg48"]
    
    ice40 --> constraints["Constraints\n--pcf"]
    ice40 --> output["Output\n--asc"]
```

Sources: [ice40/main.cc:48-86](), [ice40/main.cc:134-158]()

### ECP5 Device Family

```mermaid
flowchart TD
    ecp5["nextpnr-ecp5"] --> device["Device Type"]
    device --> lfe5u["LFE5U Series\n--12k, --25k,\n--45k, --85k"]
    device --> lfe5um["LFE5UM Series\n--um-25k, --um-45k,\n--um-85k"]
    device --> lfe5um5g["LFE5UM5G Series\n--um5g-25k, --um5g-45k,\n--um5g-85k"]
    
    ecp5 --> package["Package\n--package"]
    package --> p1["CABGA381"]
    package --> p2["CABGA756"]
    
    ecp5 --> speed["Speed Grade\n--speed"]
    speed --> s6["6"]
    speed --> s7["7"]
    speed --> s8["8"]
    
    ecp5 --> constraints["Constraints\n--lpf"]
    ecp5 --> output["Output\n--textcfg"]
```

Sources: [ecp5/main.cc:47-89](), [ecp5/main.cc:134-182]()

## Advanced Usage

### GUI Mode

nextpnr includes a graphical interface for visualizing and debugging designs:

```bash
nextpnr-<arch> --gui --json design.json
```

The GUI allows:
- Viewing the placed and routed design
- Manual placement of cells
- Inspection of timing and congestion
- Interactive execution of the design flow

```mermaid
flowchart TD
    subgraph "GUI Components"
        main["BaseMainWindow"] --> design["DesignWidget\nCell Hierarchy"]
        main --> fpga["FPGAViewWidget\nPhysical Layout"]
        main --> python["PythonTab\nConsole"]
        design <--> fpga["Selection Sync"]
    end
```

Sources: [ice40/gfx.cc](), [ice40/gfx.h](), [ecp5/gfx.cc](), [ecp5/gfx.h]()

### Timing Constraints and Analysis

nextpnr performs timing analysis and optimization based on:
- Frequency constraints (from command line or constraint files)
- Automatic clock detection
- Critical path analysis

Timing constraints can be specified via:
- Command line: `--freq <MHz>`
- PCF: `set_frequency clk 12`
- LPF: `FREQUENCY PORT "clk" 100.0 MHz;`

### Using with Complete Design Flows

#### Example Complete iCE40 Flow:

```bash
# Synthesize with Yosys
yosys -p "synth_ice40 -top top -json design.json" design.v

# Place and route with nextpnr
nextpnr-ice40 --hx8k --package ct256 --json design.json --pcf pins.pcf --asc design.asc

# Generate binary bitstream
icepack design.asc design.bin

# Program FPGA
iceprog design.bin
```

#### Example Complete ECP5 Flow:

```bash
# Synthesize with Yosys
yosys -p "synth_ecp5 -top top -json design.json" design.v

# Place and route with nextpnr
nextpnr-ecp5 --85k --package CABGA381 --json design.json --lpf pins.lpf --textcfg design.config

# Generate binary bitstream
ecppack design.config design.bit

# Program FPGA
openFPGALoader -b orangecrab design.bit
```

Sources: [ice40/main.cc:97-115](), [ecp5/main.cc:97-117]()

## Internal Architecture

Under the hood, nextpnr uses architecture-specific implementations derived from a common API defined in [common/kernel/arch_api.h]() and [common/kernel/base_arch.h](). The architecture implementations provide:

- Chip database access
- Bel, wire, and pip definitions
- Placement and routing rules
- Timing models
- Bitstream generation

```mermaid
classDiagram
    class ArchAPI {
        +getBels()
        +getWires()
        +getPips()
        +getBelType()
        +getWireType()
        +checkBelAvail()
        +getRouteBoundingBox()
        +getDelayForPip()
    }
    
    class BaseArch {
        +getBelName()
        +getWireName()
        +getPipName()
        +getBelChecksum()
        +getWireChecksum()
        +bindWire()
        +unbindWire()
    }
    
    class Ice40Arch {
        +pack()
        +place()
        +route()
        +createBitstream()
    }
    
    class ECP5Arch {
        +pack()
        +place()
        +route()
        +createBitstream()
    }
    
    ArchAPI <|-- BaseArch
    BaseArch <|-- Ice40Arch
    BaseArch <|-- ECP5Arch
```

Sources: [common/kernel/arch_api.h](), [docs/archapi.md]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/json11/LICENSE.txt](3rdparty/json11/LICENSE.txt)
- [3rdparty/json11/json11.cpp](3rdparty/json11/json11.cpp)
- [3rdparty/json11/json11.hpp](3rdparty/json11/json11.hpp)
- [common/kernel/arch_api.h](common/kernel/arch_api.h)
- [common/kernel/base_arch.h](common/kernel/base_arch.h)
- [common/kernel/command.cc](common/kernel/command.cc)
- [common/kernel/context.cc](common/kernel/context.cc)
- [common/kernel/context.h](common/kernel/context.h)
- [common/kernel/nextpnr_types.h](common/kernel/nextpnr_types.h)
- [common/kernel/report.cc](common/kernel/report.cc)
- [common/kernel/sdc.cc](common/kernel/sdc.cc)
- [common/kernel/sdf.cc](common/kernel/sdf.cc)
- [common/kernel/timing.cc](common/kernel/timing.cc)
- [common/kernel/timing.h](common/kernel/timing.h)
- [common/kernel/timing_log.cc](common/kernel/timing_log.cc)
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
- [common/route/router1.cc](common/route/router1.cc)
- [common/route/router2.cc](common/route/router2.cc)
- [docs/archapi.md](docs/archapi.md)
- [python/plot_congestion_by_coordinate.py](python/plot_congestion_by_coordinate.py)
- [python/plot_congestion_by_wiretype.py](python/plot_congestion_by_wiretype.py)

</details>



This page provides an overview of the core internal components that make up the nextpnr FPGA place and route tool. These fundamental building blocks form the architecture of the system and facilitate the various stages of FPGA design processing, from netlist parsing to bitstream generation. For architecture-specific implementations, see [Architecture Implementations](#3).

## System Overview

nextpnr's core architecture consists of several key components that work together to process FPGA designs:

```mermaid
classDiagram
    class Context {
        +cells: dict~IdString, CellInfo~
        +nets: dict~IdString, NetInfo~
        +settings: dict~IdString, Property~
        +attributes
        +pack()
        +place()
        +route()
    }
    
    class BaseArch {
        +getBelType()
        +getWireType()
        +getPipType()
        +Default implementations
    }
    
    class ArchAPI {
        +getBelType()
        +getWireType()
        +getPipType()
        +Pure virtual API
    }
    
    class TimingAnalyser {
        +setup()
        +run()
        +get_criticality()
        +walk_forward()
        +walk_backward()
    }
    
    class PortInfo {
        +name: IdString
        +net: NetInfo*
        +type: PortType
    }
    
    class CellInfo {
        +name: IdString 
        +type: IdString
        +ports: dict~IdString, PortInfo~
        +params: dict~IdString, Property~
        +attrs: dict~IdString, Property~
        +bel: BelId
    }
    
    class NetInfo {
        +name: IdString
        +driver: PortRef
        +users: indexed_store~PortRef~
        +wires: dict~WireId, PipMap~
    }
    
    BaseArch --|> ArchAPI
    Arch --|> BaseArch
    Context *-- CellInfo: contains
    Context *-- NetInfo: contains
    Context *-- TimingAnalyser: uses
    Context --|> Arch: inherits
    CellInfo *-- PortInfo: contains
    NetInfo o-- PortRef: references
```

Sources: [common/kernel/nextpnr_types.h:162-184](), [common/kernel/nextpnr_types.h:312-368](), [common/kernel/context.h:31-37](), [common/kernel/base_arch.h:139-169](), [common/kernel/arch_api.h:36-47](), [common/kernel/timing.h:74-251]()

## Context

The `Context` class is the central data structure in nextpnr, containing the entire design and serving as the entry point for most operations. It inherits from the architecture-specific `Arch` class and provides methods for all major design processing steps.

```mermaid
classDiagram
    class Context {
        +cells: dict~IdString, CellInfo~
        +nets: dict~IdString, NetInfo~
        +regions: dict~IdString, Region~
        +settings: dict~IdString, Property~
        +attrs: dict~IdString, Property~
        +design_loaded: bool
        +verbose: bool
        +debug: bool
        +force: bool
        +timing_result: TimingResult
        +Arch-related methods
        +pack()
        +place()
        +route()
        +checksum()
        +getNetinfoSourceWire()
        +getNetinfoSinkWires()
        +getNetinfoRouteDelay()
        +read_sdc()
        +write_sdf()
    }
```

Key responsibilities of the Context class:
- Stores the design (cells, nets, regions)
- Provides access to architecture-specific functions
- Implements main design processing methods (pack, place, route)
- Manages timing analysis and constraints
- Handles settings and configuration

Sources: [common/kernel/context.h:31-39](), [common/kernel/context.cc:28-49](), [common/kernel/command.cc:427-569]()

## Design Model

The design model represents the logical structure of an FPGA design and consists of several key classes:

```mermaid
classDiagram
    class CellInfo {
        +name: IdString
        +type: IdString
        +hierpath: IdString
        +udata: int32_t
        +ports: dict~IdString, PortInfo~
        +attrs: dict~IdString, Property~
        +params: dict~IdString, Property~
        +bel: BelId
        +belStrength: PlaceStrength
        +cluster: ClusterId
        +region: Region*
        +connectPort()
        +disconnectPort()
    }
    
    class NetInfo {
        +name: IdString
        +hierpath: IdString
        +udata: int32_t
        +driver: PortRef
        +users: indexed_store~PortRef~
        +attrs: dict~IdString, Property~
        +constant_value: IdString
        +wires: dict~WireId, PipMap~
        +aliases: vector~IdString~
        +clkconstr: ClockConstraint*
        +region: Region*
    }
    
    class PortInfo {
        +name: IdString
        +net: NetInfo*
        +type: PortType
        +user_idx: store_index~PortRef~
    }
    
    class PortRef {
        +cell: CellInfo*
        +port: IdString
    }
    
    class TimingPortClass {
        <<enumeration>>
        TMG_CLOCK_INPUT
        TMG_GEN_CLOCK
        TMG_REGISTER_INPUT
        TMG_REGISTER_OUTPUT
        TMG_COMB_INPUT
        TMG_COMB_OUTPUT
        TMG_STARTPOINT
        TMG_ENDPOINT
        TMG_IGNORE
    }
    
    class DelayQuad {
        +rise: DelayPair
        +fall: DelayPair
        +minRiseDelay()
        +maxRiseDelay()
        +minFallDelay()
        +maxFallDelay()
        +minDelay()
        +maxDelay()
    }
    
    CellInfo *-- PortInfo
    NetInfo --> PortRef
    PortInfo --> NetInfo
    PortRef --> CellInfo
```

Key components of the design model:

- **CellInfo**: Represents a logical cell in the design (e.g., LUT, flip-flop, DSP block)
  - Contains ports, attributes, and parameters
  - Has placement information (bel, belStrength)
  - Can be part of a cluster or region

- **NetInfo**: Represents a logical connection between cell ports
  - Has a driver port and multiple user ports
  - Contains routing information (wires, pips)
  - Can have timing constraints

- **PortInfo**: Represents a port on a cell
  - Has a name, type (input, output, inout), and connected net

- **PortRef**: Reference to a cell port (used by NetInfo)
  - Contains a pointer to a cell and a port name

Sources: [common/kernel/nextpnr_types.h:162-184](), [common/kernel/nextpnr_types.h:186-214](), [common/kernel/nextpnr_types.h:312-368](), [common/kernel/nextpnr_types.h:74-101]()

## Architecture API and BaseArch

nextpnr supports multiple FPGA architectures through an extensible architecture API system. The architecture API defines the interface that each architecture must implement.

```mermaid
classDiagram
    class ArchAPI {
        <<interface>>
        +archId(): IdString
        +getChipName(): string
        +archArgs(): ArchArgsT
        +getGridDimX(): int
        +getGridDimY(): int
        +getBels(): AllBelsRangeT
        +getWires(): AllWiresRangeT
        +getPips(): AllPipsRangeT
        +getBelType(): IdString
        +getWireType(): IdString
        +getPipType(): IdString
        +Pure virtual methods
    }
    
    class BaseArch {
        +Default implementations
        +bindBel()
        +unbindBel()
        +checkBelAvail()
        +getBoundBelCell()
        +base_bel2cell: dict
        +base_wire2net: dict
        +base_pip2net: dict
    }
    
    class BaseArchRanges {
        +CellBelPinRangeT: array
        +BelAttrsRangeT: vector
        +WireAttrsRangeT: vector
        +PipAttrsRangeT: vector
        +AllGroupsRangeT: vector
        +GroupBelsRangeT: vector
        +GroupWiresRangeT: vector
        +GroupPipsRangeT: vector
        +GroupGroupsRangeT: vector
        +DecalGfxRangeT: vector
        +CellTypeRangeT: vector
        +BelBucketRangeT: vector
        +BucketBelRangeT: vector
    }
    
    class Arch {
        +Architecture-specific implementation
        +pack()
        +place()
        +route()
    }
    
    ArchAPI <|-- BaseArch : inherits
    BaseArch <|-- Arch : inherits
    BaseArch --> BaseArchRanges : uses
```

The Architecture API defines methods to:

1. **Access FPGA Elements**:
   - Get information about bels, wires, and pips
   - Query types and attributes of elements
   - Navigate the connectivity of the FPGA

2. **Manipulate Design Binding**:
   - Bind/unbind cells to bels
   - Bind/unbind nets to wires and pips
   - Check availability and conflicts

3. **Calculate Timing**:
   - Get delays for wires and pips
   - Calculate timing for cells
   - Provide timing class information for ports

4. **Design Flow Operations**:
   - Architecture-specific packing, placement, and routing
   - Bitstream generation

The `BaseArch` class provides default implementations for many of these methods, simplifying the creation of new architecture backends.

Sources: [common/kernel/arch_api.h:36-275](), [common/kernel/base_arch.h:117-366](), [docs/archapi.md:3-781]()

## Timing Analysis System

The timing analysis system calculates timing paths, delays, slack, and criticality for the design. This is crucial for timing-driven placement and routing.

```mermaid
flowchart TD
    subgraph "Timing Analysis Flow"
        init["init_ports()\nGet cell ports"] --> cell_delays["get_cell_delays()\nCache cell timing arcs"]
        cell_delays --> topo["topo_sort()\nBuild topological ordering"]
        topo --> domains["setup_port_domains()\nSetup clock domains"]
        domains --> identify["identify_related_domains()\nFind related clock domains"]
        identify --> reset["reset_times()\nInitialize timing values"]
        reset --> route_delays["get_route_delays()\nCalculate routing delays"]
        route_delays --> forward["walk_forward()\nPropagate arrival times"]
        forward --> backward["walk_backward()\nPropagate required times"]
        backward --> slack["compute_slack()\nCalculate slack"]
        slack --> crit["compute_criticality()\nCalculate criticality"]
        crit --> reports["build_*_report()\nGenerate reports"]
    end
```

The `TimingAnalyser` class is the core of the timing analysis system:

```mermaid
classDiagram
    class TimingAnalyser {
        -ctx: Context*
        -ports: dict~CellPortKey, PerPort~
        -domains: vector~PerDomain~
        -domain_pairs: vector~PerDomainPair~
        -topological_order: vector~CellPortKey~
        +setup()
        +run()
        +get_criticality()
        +get_setup_slack()
        -init_ports()
        -get_cell_delays()
        -get_route_delays()
        -topo_sort()
        -setup_port_domains()
        -identify_related_domains()
        -reset_times()
        -walk_forward()
        -walk_backward()
        -compute_slack()
        -compute_criticality()
    }
    
    class CellArc {
        +enum ArcType
        +type: ArcType
        +other_port: IdString
        +value: DelayQuad
        +edge: ClockEdge
    }
    
    class PerPort {
        +cell_port: CellPortKey
        +type: PortType
        +arrival: dict~domain_id_t, ArrivReqTime~
        +required: dict~domain_id_t, ArrivReqTime~
        +domain_pairs: dict~domain_id_t, PortDomainPairData~
        +cell_arcs: vector~CellArc~
        +route_delay: DelayPair
        +worst_crit: float
        +worst_setup_slack: delay_t
        +worst_hold_slack: delay_t
    }
    
    class CellPortKey {
        +cell: IdString
        +port: IdString
        +hash(): unsigned int
        +operator==()
        +operator!=()
        +operator<()
    }
    
    TimingAnalyser *-- PerPort
    PerPort *-- CellArc
    PerPort *-- CellPortKey
```

Key concepts in the timing analysis system:

1. **Cell Ports and Arcs**: 
   - CellPortKey uniquely identifies a port on a cell
   - CellArc represents timing arcs through cells (combinational, setup, hold, clock-to-q)

2. **Clock Domains and Domain Pairs**:
   - Identifies clock domains for each port
   - Analyzes relationships between domains

3. **Timing Calculation**:
   - Calculates arrival and required times through forward and backward propagation
   - Computes slack and criticality for timing-driven placement and routing

4. **Reporting**:
   - Generates detailed timing reports
   - Identifies critical paths and timing violations

Sources: [common/kernel/timing.h:27-252](), [common/kernel/timing.cc:32-887](), [common/kernel/timing_log.cc:29-433]()

## Core Processing Flow

nextpnr implements the standard FPGA design flow through several key processing stages:

```mermaid
flowchart TB
    json["JSON Netlist Input"] --> ctx["Context"]
    ctx --> pack["Packing"]
    pack --> place["Placement"]
    place --> route["Routing"]
    route --> bitgen["Bitstream Generation"]
    bitgen --> output["Output Files"]
    
    subgraph "Packing"
        pack_const["Pack Constants"] --> pack_lutff["Pack LUTs/FFs"]
        pack_lutff --> pack_carries["Pack Carries"]
        pack_carries --> pack_io["Pack IOs"]
        pack_io --> pack_ram["Pack RAM"]
        pack_ram --> pack_globals["Promote Globals"]
    end
    
    subgraph "Placement"
        placer_choice{"Placer Choice"} 
        placer_choice -- HeAP --> heap["Heap (Analytical) Placer"]
        placer_choice -- SA --> sa["Simulated Annealing"]
        placer_choice -- Static --> static["Static (Grid-based)"]
        heap --> timing["Timing-Driven Refinement"]
    end
    
    subgraph "Routing"
        router_choice{"Router Choice"} 
        router_choice -- router1 --> r1["Router1 (Basic)"]
        router_choice -- router2 --> r2["Router2 (Connection-based)"]
        r1 --> route_global["Route Global Nets"]
        r2 --> route_global
    end
```

### Packing

Packing combines basic netlist elements into more complex structures that map to FPGA resources:
- Merges LUTs and flip-flops into slices/CLBs
- Identifies and packs carry chains
- Handles special elements like RAM blocks and DSP blocks
- Architecture-specific logic to match the target FPGA's capabilities

### Placement

Multiple placement algorithms are available:
- **HeAP Placer**: An analytical placer based on quadratic optimization with spreading
- **Simulated Annealing**: A classical stochastic approach to placement
- **Static Placer**: A grid-based placement system

All placers support:
- Timing-driven optimization
- Constraint-aware placement
- Handling of macros and clusters

### Routing

Two main routing algorithms:
- **Router1**: A basic routing algorithm
- **Router2**: A more advanced connection-based router based on CRoute

Router features include:
- Timing-driven net prioritization
- Congestion management
- Handling of specialized routing resources

### Bitstream Generation

The final stage converts the placed and routed design to a bitstream:
- Architecture-specific bitstream generation
- Handles configuration of all FPGA elements

Sources: [common/place/placer_heap.cc:137-1141](), [common/place/placer1.cc:51-744](), [common/place/placer_static.cc:137-564](), [common/route/router1.cc:43-307](), [common/route/router2.cc:50-566](), [common/kernel/command.cc:583-690]()

## Component Interactions

To tie everything together, here's how the core components interact during design processing:

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant CTX as Context
    participant DM as Design Model
    participant ARCH as Architecture
    participant TMG as TimingAnalyser
    participant PLACE as Placer
    participant ROUTE as Router
    
    CLI->>CTX: Create Context
    CLI->>CTX: Load JSON Netlist
    Note over CTX,DM: Populate cells and nets
    CLI->>CTX: Configure settings
    CLI->>CTX: pack()
    CTX->>ARCH: Architecture-specific packing
    Note over CTX,DM: Update design model
    
    CLI->>CTX: place()
    CTX->>TMG: setup() timing analysis
    CTX->>PLACE: Create placer
    loop Placement Iterations
        PLACE->>DM: Update cell locations
        PLACE->>TMG: run() timing analysis
        TMG->>PLACE: Return criticality
    end
    
    CLI->>CTX: route()
    CTX->>ROUTE: Create router
    loop Routing Iterations
        ROUTE->>DM: Update net routing
        ROUTE->>TMG: run() timing analysis
        TMG->>ROUTE: Return criticality
    end
    
    CLI->>CTX: Generate bitstream
    CTX->>ARCH: Architecture-specific bitstream
```

This interaction flow shows how the command-line interface uses the Context to drive the design processing, which in turn uses the Architecture API, Timing Analysis, and Design Model components to transform a netlist into a placed and routed design ready for bitstream generation.

Sources: [common/kernel/command.cc:584-692](), [common/kernel/timing.cc:40-79](), [common/place/placer_heap.cc:183-317](), [common/route/router2.cc:793-951]()

## Configuration and Settings

The Context provides a settings system that configures various aspects of the design flow:

| Setting | Description | Default |
|---------|-------------|---------|
| `target_freq` | Target frequency in Hz | 12 MHz |
| `timing_driven` | Enable timing-driven placement/routing | true |
| `slack_redist_iter` | Timing slack redistribution frequency | 0 |
| `placer` | Placer algorithm selection | Arch-dependent |
| `router` | Router algorithm selection | Arch-dependent |
| `seed` | Random seed for deterministic runs | Random |
| `threads` | Number of threads for parallelizable operations | System-dependent |

These settings can be configured through command-line arguments or directly in the Context object.

Sources: [common/kernel/command.cc:427-578](), [common/kernel/command.cc:312-414]()

---

# Page: Context and Design Model

# Context and Design Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generic/arch.cc](generic/arch.cc)
- [generic/arch.h](generic/arch.h)
- [generic/arch_pybindings.cc](generic/arch_pybindings.cc)
- [generic/arch_pybindings.h](generic/arch_pybindings.h)
- [generic/archdefs.h](generic/archdefs.h)
- [generic/examples/write_fasm.py](generic/examples/write_fasm.py)
- [ice40/arch.cc](ice40/arch.cc)
- [ice40/arch.h](ice40/arch.h)
- [json/jsonwrite.cc](json/jsonwrite.cc)
- [python/dump_design.py](python/dump_design.py)

</details>



The Context and Design Model form the core data structures in nextpnr. Together, they represent FPGA designs and provide the foundation for all design manipulation operations. This page explains how these essential components work and how they relate to the architecture-specific implementations.

For information about how designs are manipulated through placement and routing algorithms, see [Placement System](#2.2) and [Routing System](#2.3).

## Core Design Representation

The Context class serves as the central hub of nextpnr, holding the entire design state and providing methods to manipulate it. The Design Model represents the logical elements of the design, including cells, nets, and timing constraints.

```mermaid
classDiagram
    class Context {
        +dict~IdString,CellInfo*~ cells
        +dict~IdString,NetInfo*~ nets
        +dict~IdString,PortInfo~ ports
        +dict~IdString,HierarchicalCell~ hierarchy
        +dict~IdString,Property~ attrs
        +dict~IdString,Property~ settings
        +pack()
        +place()
        +route()
        +checksum()
    }
    
    class CellInfo {
        +IdString name
        +IdString type
        +dict~IdString,PortInfo~ ports
        +dict~IdString,Property~ attrs
        +dict~IdString,Property~ params
        +BelId bel
        +ArchCellInfo *cell_info
    }
    
    class NetInfo {
        +IdString name
        +PortRef driver
        +vector~PortRef~ users
        +dict~WireId,PipMap~ wires
        +dict~IdString,Property~ attrs
    }
    
    class PortInfo {
        +IdString name
        +NetInfo *net
        +PortType type
        +int index
    }
    
    Context --> CellInfo : owns
    Context --> NetInfo : owns
    CellInfo --> PortInfo : contains
    NetInfo --> CellInfo : references
```

Sources: [generic/arch_pybindings.cc:56-62](generic/arch_pybindings.cc:56-62), [json/jsonwrite.cc:146-216](json/jsonwrite.cc:146-216), [python/dump_design.py:2-25](python/dump_design.py:2-25)

## Architecture Hierarchy

The Context class extends the architecture-specific implementation (Arch), which in turn extends BaseArch. This inheritance hierarchy gives Context access to all architecture-specific functionality.

```mermaid
classDiagram
    class BaseArch {
        #abstract methods for architecture API
    }
    
    class Arch {
        +ArchArgs args
        +getWireByName()
        +getBelByName()
        +getPipByName()
        +bindBel()
        +bindWire()
        +bindPip()
        +getCellDelay()
        +place()
        +route()
    }
    
    class Context {
        +cells
        +nets
        +ports
        +hierarchy
        +attrs
        +settings
        +pack()
        +place()
        +route()
        +checksum()
    }
    
    BaseArch <|-- Arch
    Arch <|-- Context
```

Sources: [generic/arch.h:163-402](generic/arch.h:163-402), [ice40/arch.h:397-879](ice40/arch.h:397-879), [generic/arch_pybindings.cc:56-62](generic/arch_pybindings.cc:56-62)

## Design Model Components

### Cells

Cells represent the logical elements of a design, such as LUTs, flip-flops, or more complex components like RAMs or DSPs. Each cell has a type, ports, parameters, and attributes.

```mermaid
classDiagram
    class CellInfo {
        +IdString name
        +IdString type
        +dict~IdString,PortInfo~ ports
        +dict~IdString,Property~ attrs
        +dict~IdString,Property~ params
        +BelId bel
        +PlaceStrength belStrength
        +ArchCellInfo *cell_info
    }
    
    class ArchCellInfo {
        +int user_group
        +bool is_slice
        +NetInfo* slice_clk
        +int flat_index
        +dict~IdString,vector~IdString~~ bel_pins
    }
    
    CellInfo --> ArchCellInfo : contains arch-specific info
    
    class PortInfo {
        +IdString name
        +NetInfo *net
        +PortType type
    }
    
    CellInfo --> PortInfo : has ports
```

Sources: [generic/archdefs.h:88-101](generic/archdefs.h:88-101), [python/dump_design.py:2-25](python/dump_design.py:2-25)

### Nets

Nets represent the connections between cells. Each net has a driver (output) and multiple users (inputs).

```mermaid
classDiagram
    class NetInfo {
        +IdString name
        +PortRef driver
        +vector~PortRef~ users
        +dict~WireId,PipMap~ wires
        +dict~IdString,Property~ attrs
        +ArchNetInfo *net_info
    }
    
    class PortRef {
        +CellInfo *cell
        +IdString port
        +delay_t budget
    }
    
    class PipMap {
        +PipId pip
        +PlaceStrength strength  
    }
    
    NetInfo --> PortRef : has driver
    NetInfo --> PortRef : has users
    NetInfo --> PipMap : has physical pips
```

Sources: [python/dump_design.py:2-25](python/dump_design.py:2-25), [json/jsonwrite.cc:202-215](json/jsonwrite.cc:202-215)

## Physical Architecture Objects

The architecture classes provide access to the physical elements of the FPGA through various ID types and methods to manipulate them.

```mermaid
classDiagram
    class BelId {
        +int32_t index
    }
    
    class WireId {
        +int32_t index
    }
    
    class PipId {
        +int32_t index
    }
    
    class Arch {
        +getBelByName()
        +getWireByName()
        +getPipByName()
        +getBelLocation()
        +getBelPinWire()
        +getPipSrcWire()
        +getPipDstWire()
        +bindBel()
        +unbindBel()
        +bindWire()
        +unbindWire()
        +bindPip()
        +unbindPip()
    }
    
    Arch --> BelId : manages
    Arch --> WireId : manages
    Arch --> PipId : manages
```

Sources: [generic/archdefs.h:31-65](generic/archdefs.h:31-65), [generic/arch.h:236-307](generic/arch.h:236-307), [ice40/arch.h:425-779](ice40/arch.h:425-779)

## Context and Architecture Interaction

The Context class provides the interface for design manipulation, while the architecture-specific implementations provide the functionality to map the logical design to physical elements.

```mermaid
flowchart TB
    subgraph "Context and Design Model"
        ctx["Context"]
        cells["Cells (CellInfo)"]
        nets["Nets (NetInfo)"]
        ports["Ports (PortInfo)"]
        attrs["Attributes"]
        
        ctx --> cells
        ctx --> nets
        ctx --> ports
        ctx --> attrs
    end
    
    subgraph "Architecture"
        arch["Arch"]
        bels["BELs"]
        wires["Wires"]
        pips["PIPs"]
        
        arch --> bels
        arch --> wires
        arch --> pips
    end
    
    ctx --> arch : extends
    
    cells -.-> bels : placed on
    nets -.-> wires : routed through
    nets -.-> pips : connected via
```

Sources: [ice40/arch.cc:93-134](ice40/arch.cc:93-134), [ice40/arch.cc:450-471](ice40/arch.cc:450-471), [generic/arch.cc:312-331](generic/arch.cc:312-331)

## Example Usage

### JSON Import/Export

The Context can be serialized to and from JSON format, which is the primary way to import designs into nextpnr and export them after processing.

```mermaid
flowchart LR
    json["JSON Design File"] <--> ctx["Context"]
```

Sources: [json/jsonwrite.cc:221-246](json/jsonwrite.cc:221-246)

### Python API Access

The Python bindings provide a way to access and manipulate the Context and Design Model from Python scripts.

```python
# Example: Iterating through cells in a design
for cell, cinfo in sorted(ctx.cells, key=lambda x: x.first):
    print("Cell {} : {}".format(cell, cinfo.type))
    for port, pinfo in sorted(cinfo.ports, key=lambda x: x.first):
        dir = (" <-- ", " --> ", " <-> ")[int(pinfo.type)]
        if pinfo.net is not None:
            print("\t{} {} {}".format(port, dir, pinfo.net.name))
```

Sources: [python/dump_design.py:2-25](python/dump_design.py:2-25), [generic/arch_pybindings.cc:56-186](generic/arch_pybindings.cc:56-186)

## Key Operations on the Context

The Context provides several key methods for processing the design:

| Method | Description |
|--------|-------------|
| `pack()` | Packs primitive cells into technology-specific cells (e.g., combines LUTs and FFs) |
| `place()` | Places packed cells onto physical BELs on the FPGA |
| `route()` | Routes nets through physical wires and PIPs |
| `checksum()` | Computes a checksum of the design state |

Sources: [generic/arch_pybindings.cc:58-62](generic/arch_pybindings.cc:58-62), [generic/arch.cc:595-655](generic/arch.cc:595-655), [ice40/arch.cc:644-742](ice40/arch.cc:644-742)

## Mapping Logical Design to Physical Architecture

The placement process maps logical cells to physical BELs, while the routing process maps logical nets to physical wires and PIPs.

```mermaid
flowchart TD
    subgraph "Logical Design"
        logCell["Logical Cell (CellInfo)"]
        logNet["Logical Net (NetInfo)"]
        logPort["Logical Port (PortInfo)"]
        
        logCell --> logPort
        logNet --> logPort
    end
    
    subgraph "Physical Architecture"
        physBel["Physical BEL (BelId)"]
        physWire["Physical Wire (WireId)"]
        physPip["Physical PIP (PipId)"]
        
        physBel --> physWire
        physWire --> physPip
        physPip --> physWire
    end
    
    logCell --> physBel : placement
    logNet --> physWire : routing
    logNet --> physPip : routing
```

Sources: [ice40/arch.cc:450-471](ice40/arch.cc:450-471), [ice40/arch.cc:615-654](ice40/arch.cc:615-654), [generic/arch.cc:312-331](generic/arch.cc:312-331), [generic/arch.cc:393-420](generic/arch.cc:393-420)

## Architecture-specific Extensions

Each architecture implementation extends the base model with additional information specific to that architecture.

```mermaid
classDiagram
    class BaseArch {
        #abstract methods
    }
    
    class Arch {
        +common implementation
    }
    
    class ICE40Arch {
        +chip_info
        +package_info
        +bel_carry
        +fast_part
    }
    
    class ECP5Arch {
        +chip_info
        +package_info
        +tileStatus
        +cellTypes
    }
    
    BaseArch <|-- Arch
    Arch <|-- ICE40Arch
    Arch <|-- ECP5Arch
```

Sources: [ice40/arch.h:397-402](ice40/arch.h:397-402), [ice40/arch.cc:93-134](ice40/arch.cc:93-134)

In summary, the Context and Design Model provide a unified representation of FPGA designs in nextpnr. The Context is the central hub for design manipulation, while the Design Model represents the logical elements of the design. The architecture-specific implementations provide the functionality to map the logical design to physical elements of the FPGA.

---

# Page: Placement System

# Placement System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/json11/LICENSE.txt](3rdparty/json11/LICENSE.txt)
- [3rdparty/json11/json11.cpp](3rdparty/json11/json11.cpp)
- [3rdparty/json11/json11.hpp](3rdparty/json11/json11.hpp)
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
- [ecp5/arch.cc](ecp5/arch.cc)
- [ecp5/arch.h](ecp5/arch.h)
- [ecp5/arch_place.cc](ecp5/arch_place.cc)
- [ecp5/archdefs.h](ecp5/archdefs.h)
- [ecp5/bitstream.cc](ecp5/bitstream.cc)
- [ecp5/cells.cc](ecp5/cells.cc)
- [ecp5/cells.h](ecp5/cells.h)
- [ecp5/globals.cc](ecp5/globals.cc)
- [ecp5/globals.h](ecp5/globals.h)
- [ecp5/lpf.cc](ecp5/lpf.cc)
- [ecp5/pack.cc](ecp5/pack.cc)
- [generic/arch.cc](generic/arch.cc)
- [generic/arch.h](generic/arch.h)
- [generic/arch_pybindings.cc](generic/arch_pybindings.cc)
- [generic/archdefs.h](generic/archdefs.h)
- [ice40/arch.cc](ice40/arch.cc)
- [ice40/arch.h](ice40/arch.h)
- [ice40/archdefs.h](ice40/archdefs.h)

</details>



The Placement System in nextpnr is responsible for determining the physical locations of logical cells on an FPGA. This system takes the packed netlist (where logical gates have been grouped into cells) and assigns each cell to a specific BEL (Basic Element of Logic) on the target FPGA architecture, optimizing for timing, wirelength, and other constraints.

For information about routing after placement is complete, see [Routing System](#2.3).

## Architecture of the Placement System

The placement system in nextpnr is designed to be modular, with support for multiple placement algorithms and different FPGA architectures.

```mermaid
graph TD
    subgraph "Input"
        Design["Design Model"] --> Placer["Placement System"]
        Constraints["Placement Constraints"] --> Placer
    end
    
    subgraph "Placement System"
        Placer --> PlacerSelection["Placer Selection"]
        PlacerSelection --> HeAP["HeAP Analytical Placer"]
        PlacerSelection --> SA["Simulated Annealing"]
        PlacerSelection --> Static["Static Placer"]
        
        HeAP --> Common["Common Placement Utilities"]
        SA --> Common
        Static --> Common
        
        Common --> Timing["Timing Analysis"]
        Common --> Legalization["Legalization"]
    end
    
    subgraph "Output"
        Placer --> PlacedDesign["Placed Design"]
    end
```

Sources: [ecp5/arch.cc:636-684](), [ice40/arch.cc:644-724]()

## Placement Algorithms

NextPNR supports several placement algorithms, each with different characteristics and strengths:

### HeAP (Analytical Placer)

The HeAP algorithm (Analytical Placement for Heterogeneous FPGAs) uses mathematical optimization techniques to find an efficient placement:

```mermaid
flowchart TD
    Start["Initial Placement"] --> SolveQP["Solve Quadratic Problem"]
    SolveQP --> Spread["Spreading"]
    Spread --> Legalize["Legalization"]
    Legalize --> Detail["Detailed Placement"]
    Detail --> Final["Final Placement"]
    
    WL["Wirelength Model"] --> SolveQP
    Timing["Timing Model"] --> SolveQP
    Timing --> Detail
```

Key characteristics:
- Uses quadratic programming for initial solution
- Spreading forces to reduce cell overlap
- Timing-driven optimization
- Handles heterogeneous FPGA resources efficiently
- Generally produces high-quality placements with good timing

Sources: [common/place/placer_heap.cc](), [common/place/placer_heap.h]()

### Simulated Annealing

The Simulated Annealing (SA) placer uses a probabilistic technique to find good placements:

```mermaid
flowchart TD
    Start["Initial Random Placement"] --> SA["Simulated Annealing Loop"]
    SA --> Move["Random Cell Move"]
    Move --> Evaluate["Evaluate Move Cost"]
    Evaluate --> Accept{"Accept Move?"}
    Accept -- "Yes (Cost Improved<br>or Probability)" --> Update["Update Placement"]
    Accept -- "No" --> Reject["Reject Move"]
    Update --> Cool["Decrease Temperature"]
    Reject --> Cool
    Cool --> Check{"Frozen?"}
    Check -- "No" --> Move
    Check -- "Yes" --> Final["Final Placement"]
```

Key characteristics:
- Based on metallurgical annealing process
- Can escape local minima in the solution space
- Gradually reduces "temperature" to settle on a solution
- Good balance between runtime and quality
- Highly configurable via temperature schedules and move strategies

Sources: [common/place/placer1.cc]()

### Static Placer

The Static Placer is a more deterministic approach designed for specific use cases:

```mermaid
flowchart TD
    Start["Group Cells by Type"] --> Region["Assign Regions"]
    Region --> PCell["Place Cells by Group"]
    PCell --> Refine["Refinement"]
    Refine --> Final["Final Placement"]
```

Key characteristics:
- Organizes cells into groups based on type
- Places groups in specific regions
- Performs local optimization within regions
- Well-suited for architectures with distinct resource areas
- Better predictability in placement results

Sources: [common/place/placer_static.cc]()

## Implementation Structure

### Architecture Interface

Each FPGA architecture in nextpnr implements a `place()` method that selects and configures the appropriate placer:

```mermaid
classDiagram
    class BaseArch {
        +bool place()* 
    }
    
    class Arch {
        +bool place()
        -select_placer()
        -configure_placer()
        -post_process_placement()
    }
    
    BaseArch <|-- Arch
    
    class PlacerHeapCfg {
        +double criticalityExponent
        +vector~IdString~ ioBufTypes
        +list~set~IdString~~ cellGroups
        +bool placeAllAtOnce
    }
    
    class Placer1Cfg {
        +double timingWeight
        +Placer1Effort effort
    }
    
    class PlacerStaticCfg {
        +vector~CellGroup~ cell_groups
        +int logic_groups
    }
    
    Arch --> PlacerHeapCfg : configures
    Arch --> Placer1Cfg : configures
    Arch --> PlacerStaticCfg : configures
```

Sources: [ecp5/arch.cc:636-684](), [ice40/arch.cc:644-724]()

### Placer Selection Process

The placer selection and configuration process works as follows:

1. The architecture-specific `place()` method checks the design settings for the desired placer
2. The method configures the selected placer with architecture-specific settings
3. The placer is executed on the design
4. Architecture-specific post-processing may be performed
5. The placement results are stored in the design context

Example from the ECP5 architecture:

```cpp
std::string placer = str_or_default(settings, id_placer, defaultPlacer);

if (placer == "heap") {
    PlacerHeapCfg cfg(getCtx());
    cfg.criticalityExponent = 4;
    cfg.ioBufTypes.insert(id_TRELLIS_IO);
    // ... additional configuration ...
    if (!placer_heap(getCtx(), cfg))
        return false;
} else if (placer == "static") {
    // ... static placer configuration ...
} else if (placer == "sa") {
    // ... simulated annealing configuration ...
}
```

Sources: [ecp5/arch.cc:636-660]()

## Core Data Structures and Mechanisms

### Cell-to-Bel Binding

During placement, cells are bound to BELs using the architecture's `bindBel` method:

```mermaid
graph TD
    Cell["CellInfo"] --> BindBel["bindBel(BelId, CellInfo*, PlaceStrength)"]
    BindBel --> UpdateCell["cell->bel = bel"]
    BindBel --> UpdateBelCell["bel_to_cell[bel.index] = cell"]
    BindBel --> UpdateUI["refreshUiBel(bel)"]
```

The binding process stores the relationship in both directions:
- The cell records which BEL it is placed on
- The architecture records which cell is placed at each BEL

Sources: [ecp5/arch.h:581-598](), [ice40/arch.h:450-470]()

### Legalization Process

Legalization ensures that cells are placed only in compatible BELs and that architectural constraints are satisfied:

1. Check if a BEL is available and compatible with the cell type
2. For cells in clusters or macros, ensure they maintain relative positions
3. Check architecture-specific constraints (e.g., control signals shared between slices)
4. Resolve conflicts by moving cells to alternative locations

Sources: [common/place/placer_heap.cc](), [common/place/placer_static.cc]()

## Architecture-Specific Considerations

Different architectures have their own placement requirements:

### ECP5

```mermaid
graph TD
    ECP5Place["ECP5 Placement"] --> CellGroups["Cell Grouping"]
    CellGroups --> DSP["DSP/Multiplier Blocks"]
    CellGroups --> LCComb["Logic Cells/Combinational"]
    CellGroups --> FF["Flip-Flops"]
    CellGroups --> RAM["RAM Blocks"]
    ECP5Place --> PostProcess["Post-Processing"]
    PostProcess --> RemapDSP["Remap DSP Blocks"]
```

Sources: [ecp5/arch.cc:636-684](), [ecp5/cells.cc]()

### ICE40

```mermaid
graph TD
    ICE40Place["ICE40 Placement"] --> CellGroups["Cell Grouping"]
    CellGroups --> LC["Logic Cells"]
    CellGroups --> IO["IO Buffers"]
    CellGroups --> RAM["RAM Blocks"]
    ICE40Place --> TimingOpt["Optional Timing Optimization"]
```

Sources: [ice40/arch.cc:644-724](), [ice40/cells.cc]()

## Configuration Options

Each placer algorithm has its own configuration options:

### HeAP Configuration

- `criticalityExponent`: Controls how much emphasis is placed on critical paths
- `ioBufTypes`: Specifies cell types that represent IO buffers
- `cellGroups`: Groups of cells that should be placed together
- `placeAllAtOnce`: Whether to place all cells in a single pass
- `beta`: Parameter controlling the spreading force

Sources: [ecp5/arch.cc:642-652](), [common/place/placer_heap.h]()

### Simulated Annealing Configuration

- `timingWeight`: Weight given to timing constraints vs. wirelength
- `effort`: Controls how many iterations the placer performs
- Various temperature schedule parameters

Sources: [common/place/placer1.cc]()

### Static Placer Configuration

- `cell_groups`: Defines groups of cells by type
- `logic_groups`: Controls the grouping of logic resources
- Various parameters controlling region dimensions and spacing

Sources: [ecp5/arch.cc:662-664](), [ice40/arch.cc:657-702]()

## Usage and Extension

### Command-Line Usage

The placer can be selected using the `--placer` command-line option:

```
nextpnr-ecp5 --placer heap [other options]
nextpnr-ice40 --placer sa [other options]
```

Sources: [common/kernel/command.cc]()

### Extending the Placement System

To add a new placement algorithm:

1. Create a new implementation in the `common/place` directory
2. Define an appropriate configuration structure
3. Update architecture-specific `place()` methods to support the new algorithm
4. Add appropriate command-line options and documentation

To support a new architecture:

1. Implement the architecture-specific `place()` method
2. Configure existing placers for the architecture
3. Implement any architecture-specific constraints or post-processing steps

Sources: [ecp5/arch.cc](), [ice40/arch.cc]()

---

# Page: Routing System

# Routing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/kernel/arch_api.h](common/kernel/arch_api.h)
- [common/kernel/base_arch.h](common/kernel/base_arch.h)
- [common/route/router1.cc](common/route/router1.cc)
- [common/route/router2.cc](common/route/router2.cc)
- [docs/archapi.md](docs/archapi.md)
- [ecp5/arch.cc](ecp5/arch.cc)
- [ecp5/arch.h](ecp5/arch.h)
- [ecp5/arch_place.cc](ecp5/arch_place.cc)
- [ecp5/archdefs.h](ecp5/archdefs.h)
- [ecp5/bitstream.cc](ecp5/bitstream.cc)
- [ecp5/cells.cc](ecp5/cells.cc)
- [ecp5/cells.h](ecp5/cells.h)
- [ecp5/globals.cc](ecp5/globals.cc)
- [ecp5/globals.h](ecp5/globals.h)
- [ecp5/lpf.cc](ecp5/lpf.cc)
- [ecp5/pack.cc](ecp5/pack.cc)
- [generic/arch.cc](generic/arch.cc)
- [generic/arch.h](generic/arch.h)
- [generic/arch_pybindings.cc](generic/arch_pybindings.cc)
- [generic/archdefs.h](generic/archdefs.h)
- [ice40/arch.cc](ice40/arch.cc)
- [ice40/arch.h](ice40/arch.h)
- [ice40/archdefs.h](ice40/archdefs.h)
- [python/plot_congestion_by_coordinate.py](python/plot_congestion_by_coordinate.py)
- [python/plot_congestion_by_wiretype.py](python/plot_congestion_by_wiretype.py)

</details>



This document explains the routing system in nextpnr, which is responsible for connecting logical nets in a circuit to physical wires and programmable interconnect points (PIPs) in an FPGA device. Routing follows the placement stage ([Placement System](#2.2)) and precedes bitstream generation. The routing system must establish all connections between design elements while satisfying electrical and timing constraints.

## Core Concepts

The routing system operates on several fundamental abstractions:

- **Nets**: Logical connections between cell pins in the design
- **Wires**: Physical routing resources in the FPGA fabric
- **PIPs (Programmable Interconnect Points)**: Configurable switches that connect wires
- **Routing Algorithms**: Methods to find feasible paths through the FPGA interconnect

### Data Structures

```mermaid
classDiagram
    class NetInfo {
        +IdString name
        +PortRef driver
        +std::vector<PortRef> users
        +dict<WireId, PipMap> wires
        +bind(wire, pip)
        +unbind(wire)
    }
    
    class WireId {
        +Location location
        +int32_t index
    }
    
    class PipId {
        +Location location
        +int32_t index
    }
    
    class PortRef {
        +CellInfo* cell
        +IdString port
    }
    
    class PipMap {
        +PipId pip
        +PlaceStrength strength
    }
    
    NetInfo *-- PortRef : "has driver/users"
    NetInfo *-- "dict" : "binds to wires"
    PipMap -- PipId : "refers to"
```

Sources: [ecp5/arch.h:487-502]()

## Router Pipeline

The routing process in nextpnr follows this general sequence:

```mermaid
flowchart TD
    subgraph "Pre-Routing"
        A["Design Net Analysis"] --> B["Global Net Routing"]
        B --> C["Router Selection"]
    end
    
    subgraph "Main Routing"
        C --> D["Router1 (Maze)"]
        C --> E["Router2 (Connection-based)"]
    end
    
    subgraph "Post-Routing"
        D --> F["Timing Verification"]
        E --> F
        F --> G["Clean-up"]
    end
```

Sources: [ecp5/arch.cc:686-709](), [ice40/arch.cc:644-742]()

### Router Selection

The main routing algorithm is selected based on user configuration:

```cpp
bool Arch::route()
{
    std::string router = str_or_default(settings, id_router, defaultRouter);
    bool result;
    if (router == "router1") {
        result = router1(getCtx(), Router1Cfg(getCtx()));
    } else if (router == "router2") {
        router2(getCtx(), Router2Cfg(getCtx()));
        result = true;
    }
    // ...
}
```

Sources: [ecp5/arch.cc:686-709](), [ice40/arch.cc:644-742]()

## Global Routing

Before the main routing process, global signals (primarily clocks) are routed using specialized resources. This is done in architecture-specific code:

```mermaid
flowchart LR
    subgraph "Global Routing Process"
        A["Identify Global Nets"] --> B["Find Driving Resources"]
        B --> C["Trace to Clock Buffers"]
        C --> D["Connect to Global Network"]
        D --> E["Route to Destinations"]
    end
```

In ECP5, this is handled by the `Ecp5GlobalRouter` class, which identifies clock nets and routes them through dedicated global clock resources using a specialized algorithm.

Sources: [ecp5/globals.cc:48-694]()

## Core Routing Algorithms

### Router1 (Maze Router)

Router1 is a traditional maze/wavefront router with additional features for congestion control and timing optimization:

```mermaid
flowchart TD
    A["Begin NetInfo Routing"] --> B["Initialize Priority Queue"]
    B --> C["Pop Best Wire from Queue"]
    C --> D{"Is Wire a Sink?"}
    D -- "Yes" --> E["Save Path"]
    D -- "No" --> F["Explore Downstream PIPs"]
    F --> G["Compute Cost of Each PIP"]
    G --> H["Add New Wires to Queue"]
    H --> C
    E --> I{"All Sinks Routed?"}
    I -- "Yes" --> J["Complete Net Routing"]
    I -- "No" --> B
    
    subgraph "Cost Factors"
        K["Base Wire Delay"]
        L["Congestion Penalty"]
        M["Historical Congestion"]
        N["Timing Criticality"]
    end
    
    G --- K
    G --- L
    G --- M
    G --- N
```

Router1 uses a congestion-aware A* search to find paths through the FPGA interconnect. It maintains a congestion history to discourage using heavily congested resources in future iterations.

Sources: [common/route/router1.cc:34-1458]()

### Router2 (Connection-based Router)

Router2 is based on the CRoute algorithm, which is a connection-based approach optimized for modern FPGAs:

```mermaid
flowchart TD
    A["Net Planning Phase"] --> B["Determine Per-Arc Bounding Boxes"]
    B --> C["Initialize Routing Tree"]
    C --> D["Explore Potential Connections"]
    D --> E["Select Best Connection"]
    E --> F["Add to Routing Tree"]
    F --> G{"Tree Complete?"}
    G -- "No" --> D
    G -- "Yes" --> H["Detailed Routing of Tree"]
    H --> I["Timing Analysis and Criticality Update"]
    I --> J{"Iteration Complete?"}
    J -- "No" --> A
    J -- "Yes" --> K["Finalize Routing"]
```

Router2 considers routing as a tree-building problem, adding connections iteratively while considering both congestion and timing. It features a two-phase approach: a planning phase that determines routing regions, and a detailed routing phase that implements specific connections.

Sources: [common/route/router2.cc:50-2384]()

## Routing-Architecture Interaction

The routing algorithms interact with architecture-specific code through a well-defined API:

```mermaid
classDiagram
    class ArchAPI {
        +getWires() ArchRanges::AllWiresRangeT
        +getPipsDownhill(WireId) ArchRanges::DownhillPipRangeT
        +getPipsUphill(WireId) ArchRanges::UphillPipRangeT
        +getPipSrcWire(PipId) WireId
        +getPipDstWire(PipId) WireId
        +getPipDelay(PipId) DelayQuad
        +getBoundWireNet(WireId) NetInfo*
        +checkWireAvail(WireId) bool
        +bindWire(WireId, NetInfo*, PlaceStrength) void
        +estimateDelay(WireId, WireId) delay_t
    }
    
    class BaseArch {
        <<implementation>>
    }
    
    class Arch {
        <<implementation>>
    }
    
    ArchAPI <|-- BaseArch
    BaseArch <|-- Arch
```

This architecture-specific API allows the generic routing algorithms to work with different FPGA architectures, each with their own interconnect structure.

Sources: [common/kernel/arch_api.h:40-160](), [ecp5/arch.h:447-565]()

## Architecture-Specific Routing

### ECP5 Routing Features

The ECP5 architecture implements specific routing methods:

1. **Delay Estimation**: `estimateDelay()` calculates expected signal delay based on Manhattan distance and FPGA speed grade

```cpp
delay_t Arch::estimateDelay(WireId src, WireId dst) const
{
    auto src_loc = est_location(src);
    std::pair<int, int> dst_loc;
    if (wire_loc_overrides.count(dst)) {
        dst_loc = wire_loc_overrides.at(dst);
    } else {
        dst_loc = est_location(dst);
    }

    int dx = abs(src_loc.first - dst_loc.first), dy = abs(src_loc.second - dst_loc.second);

    return (80 - 9 * args.speed) *
           (6 + std::max(dx - 5, 0) + std::max(dy - 5, 0) + 2 * (std::min(dx, 5) + std::min(dy, 5)));
}
```

2. **Routing Bounding Box**: Defines regions for routing exploration, helping to constrain search space

3. **LUT Permutation**: Special handling for swapping LUT inputs to reduce routing congestion

Sources: [ecp5/arch.cc:465-507](), [ecp5/arch.cc:508-557]()

### iCE40 Routing Features

The iCE40 architecture implements similar but simpler routing methods tailored to its more constrained routing fabric.

Sources: [ice40/arch.cc:585-612]()

## Router Configuration

Both routers have configurable parameters that control their behavior:

### Router1 Configuration

```cpp
struct Router1Cfg
{
    bool verbose = false;
    bool debug_ripup = false;
    bool fail_if_cannot_route = true;
    
    float timing_driven = true;
    float bb_margin_x = 3, bb_margin_y = 3;
    
    float hist_fac = 1.05;
    float hist_max_X = 20;
    
    int iter_count = 50;
    // ...
};
```

### Router2 Configuration

```cpp
struct Router2Cfg
{
    bool verbose = false;
    bool debug = false;
    bool timing_driven = true;
    bool heatmap = false;
    
    int bb_dc_expansion = 2;
    // ...
};
```

Sources: [common/route/router1.h:35-57](), [common/route/router2.h:40-70]()

## Congestion Management

Both routers implement congestion management techniques:

### Router1 Congestion Handling

Router1 uses a historical congestion map that assigns increasing penalties to resources that are repeatedly used across iterations, encouraging exploration of alternative paths.

```mermaid
flowchart TD
    A["Initial Routing"] --> B["Analyze Congestion"]
    B --> C["Update Historical Congestion Maps"]
    C --> D["Rip-up Congested Nets"]
    D --> E["Re-route with Updated Costs"]
    E --> F["Iteration Complete?"]
    F -- "No" --> B
    F -- "Yes" --> G["Final Routing"]
```

### Router2 Congestion Handling

Router2 uses a more sophisticated approach that balances resource usage across the chip, adapting connection selection strategies based on observed congestion patterns.

Sources: [common/route/router1.cc:312-430](), [common/route/router2.cc:1000-1200]()

## Timing-Driven Routing

Both routers support timing-driven routing, which prioritizes critical paths:

1. **Criticality Calculation**: Paths with lower slack are assigned higher criticality
2. **Cost Function**: The routing cost is modulated by the criticality of the connection
3. **Iterative Refinement**: After each routing iteration, timing analysis updates criticalities

```mermaid
flowchart LR
    A["Timing Analysis"] --> B["Calculate Path Delays"]
    B --> C["Determine Path Slack"]
    C --> D["Compute Criticality"]
    D --> E["Adjust Routing Costs"]
    E --> F["Route with Updated Costs"]
    F --> A
```

Sources: [common/route/router1.cc:220-280](), [common/route/router2.cc:800-950]()

## Conclusion

The nextpnr routing system provides a flexible and powerful framework for routing FPGA designs across different architectures. The two router implementations offer different tradeoffs in terms of routing quality, runtime, and memory usage. The architecture-specific code provides the necessary interfaces to adapt the generic routing algorithms to the specific constraints and features of each FPGA family.

For information about the packing system, see [Context and Design Model](#2.1). For information about the placement system, see [Placement System](#2.2). For architecture-specific details, see the respective architecture pages.

---

# Page: Timing Analysis

# Timing Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/kernel/context.cc](common/kernel/context.cc)
- [common/kernel/context.h](common/kernel/context.h)
- [common/kernel/nextpnr_types.h](common/kernel/nextpnr_types.h)
- [common/kernel/report.cc](common/kernel/report.cc)
- [common/kernel/sdc.cc](common/kernel/sdc.cc)
- [common/kernel/sdf.cc](common/kernel/sdf.cc)
- [common/kernel/timing.cc](common/kernel/timing.cc)
- [common/kernel/timing.h](common/kernel/timing.h)
- [common/kernel/timing_log.cc](common/kernel/timing_log.cc)
- [ecp5/arch.cc](ecp5/arch.cc)
- [ecp5/arch.h](ecp5/arch.h)
- [ecp5/arch_place.cc](ecp5/arch_place.cc)
- [ecp5/archdefs.h](ecp5/archdefs.h)
- [ecp5/bitstream.cc](ecp5/bitstream.cc)
- [ecp5/cells.cc](ecp5/cells.cc)
- [ecp5/cells.h](ecp5/cells.h)
- [ecp5/globals.cc](ecp5/globals.cc)
- [ecp5/globals.h](ecp5/globals.h)
- [ecp5/lpf.cc](ecp5/lpf.cc)
- [ecp5/pack.cc](ecp5/pack.cc)
- [generic/arch.cc](generic/arch.cc)
- [generic/arch.h](generic/arch.h)
- [generic/arch_pybindings.cc](generic/arch_pybindings.cc)
- [generic/archdefs.h](generic/archdefs.h)
- [ice40/arch.cc](ice40/arch.cc)
- [ice40/arch.h](ice40/arch.h)
- [ice40/archdefs.h](ice40/archdefs.h)

</details>



Timing Analysis in nextpnr is responsible for analyzing signal propagation delays through the design, calculating slack, identifying critical paths, and providing timing feedback to guide the placement and routing processes. This component ensures designs meet their timing requirements by determining whether signals travel through circuit paths within specified time constraints.

For information about setting clock constraints from external files, see [Clock Constraints and SDC](#6.5).

## Timing Analysis Architecture

The core of the timing analysis system is the `TimingAnalyser` class, which orchestrates the timing analysis process by working with both architecture-independent and architecture-specific components.

```mermaid
graph TD
    subgraph "Core Components"
        TA["TimingAnalyser"] --> Clock["Clock Domain Analysis"]
        TA --> Delay["Delay Calculation"]
        TA --> Path["Path Analysis"]
        TA --> Slack["Slack Computation"]
        
        Delay --> CellDelays["Cell Delays"]
        Delay --> RouteDelays["Route Delays"]
        
        Path --> Forward["Forward Propagation"]
        Path --> Backward["Backward Propagation"]
        
        Slack --> SetupSlack["Setup Slack"]
        Slack --> HoldSlack["Hold Slack"]
    end
    
    subgraph "Architecture Interface"
        Arch["Architecture API"] --> EstDelay["estimateDelay()"]
        Arch --> PredDelay["predictDelay()"]
        Arch --> CellDelay["getCellDelay()"]
        Arch --> PortClass["getPortTimingClass()"]
    end
    
    TA --> Arch
    TA --> Result["TimingResult"]
```

Sources: [common/kernel/timing.h:20-39](), [common/kernel/timing.cc:32-39]()

## Key Data Structures

The timing analyzer uses several key data structures to represent timing information:

### CellPortKey and TimingPort

```mermaid
classDiagram
    class CellPortKey {
        +IdString cell
        +IdString port
        +CellPortKey(IdString cell, IdString port)
        +CellPortKey(const PortRef &pr)
    }
    
    class TimingPort {
        +CellPortKey cell_port
        +PortType type
        +vector~CellArc~ cell_arcs
    }
    
    class CellArc {
        +enum ArcType {
            COMBINATIONAL
            SETUP
            HOLD
            CLK_TO_Q
            STARTPOINT
            ENDPOINT
        }
        +ArcType type
        +IdString other_port
        +DelayQuad delay
        +ClockEdge edge
    }
    
    TimingPort --> CellArc
    CellPortKey -- TimingPort
```

Each `TimingPort` represents a port with timing information. Cell arcs define timing relationships between ports including combinational paths, setup/hold requirements, and clock-to-output delays.

### Clock Domains

```mermaid
classDiagram
    class ClockDomainKey {
        +IdString clock
        +ClockEdge edge
        +bool is_async()
    }
    
    class TimingDomain {
        +ClockDomainKey domain
        +vector~IdString~ related_clocks
        +vector~PortInfo~ ports
    }
    
    ClockDomainKey -- TimingDomain
```

The analyzer identifies and manages clock domains to properly analyze timing within and between clock domains.

### Timing Results

```mermaid
classDiagram
    class TimingResult {
        +dict~NetId, NetCriticalPath~ net_paths
        +vector~CriticalPath~ crit_paths
        +SlackHistogram slack_histogram
    }
    
    class CriticalPath {
        +PathType path_type
        +delay_t path_delay
        +delay_t path_slack
        +ClockEvent clock_event
        +vector~PathElement~ elements
    }
    
    class PathElement {
        +ElementType type
        +NetInfo* net
        +CellInfo* cell
        +IdString port
        +delay_t delay
        +BelId bel
        +WireId wire
        +PipId pip
    }
    
    TimingResult -- CriticalPath
    CriticalPath --> PathElement
```

Timing analysis results include critical paths, net delays, and slack histograms.

Sources: [common/kernel/timing.h:28-175](), [common/kernel/timing.h:334-357]()

## Timing Analysis Process

The timing analysis process consists of several phases:

```mermaid
flowchart TD
    subgraph "Initialization"
        init["init_ports()"] --> cellDelay["get_cell_delays()"]
        cellDelay --> topo["topo_sort()"]
        topo --> domains["setup_port_domains()"]
        domains --> related["identify_related_domains()"]
    end
    
    subgraph "Analysis"
        related --> reset["reset_times()"]
        reset --> routeDelay["get_route_delays()"]
        routeDelay --> forward["walk_forward()"]
        forward --> backward["walk_backward()"]
        backward --> slack["compute_slack()"]
        slack --> criticality["compute_criticality()"]
    end
    
    subgraph "Reporting"
        criticality --> netTiming["build_detailed_net_timing_report()"]
        criticality --> histogram["build_slack_histogram_report()"]
        criticality --> critPaths["build_crit_path_reports()"]
    end
```

Sources: [common/kernel/timing.cc:40-79]()

### Initialization

During initialization, the analyzer:
1. Creates port structures for all cell ports in the design
2. Collects delay information for all cells by querying architecture-specific timing models
3. Topologically sorts the netlist to ensure cells are processed in the correct order
4. Identifies clock domains and their relationships

```cpp
void TimingAnalyser::init_ports()
{
    // Per cell port structures
    for (auto &cell : ctx->cells) {
        CellInfo *ci = cell.second.get();
        for (auto &port : ci->ports) {
            auto &data = ports[CellPortKey(ci->name, port.first)];
            data.type = port.second.type;
            data.cell_port = CellPortKey(ci->name, port.first);
        }
    }
}
```

Sources: [common/kernel/timing.cc:81-92](), [common/kernel/timing.cc:94-166](), [common/kernel/timing.cc:636-708]()

### Delay Calculation

The analyzer calculates cell and routing delays:

1. Cell delays are obtained from architecture-specific timing models
2. Routing delays are calculated based on the physical implementation

```mermaid
flowchart LR
    subgraph "Cell Delay Calculation"
        cellType["Check Cell Type"] --> portClass["Get Port Timing Class"]
        portClass --> lookupDelay["Look Up Cell Delay"]
    end
    
    subgraph "Route Delay Calculation"
        wireSrc["Get Source Wire"] --> wireDst["Get Destination Wire"]
        wireDst --> pips["Identify Pips in Path"]
        pips --> calcDelay["Calculate Total Delay"]
    end
```

Sources: [common/kernel/timing.cc:167-261](), [ecp5/arch.cc:855-905]()

### Arrival and Required Time Propagation

The core timing analysis consists of two main passes:

1. **Forward Propagation**: Arrival times are propagated from inputs and registers to outputs and register inputs
2. **Backward Propagation**: Required times are propagated backward from outputs and register inputs to inputs and registers

```mermaid
flowchart LR
    subgraph "Forward Analysis"
        startF["Start at Sources"] --> propF["Propagate Forward"]
        propF --> addDelay["Add Cell and Net Delays"]
        addDelay --> arrTime["Update Arrival Time"]
    end
    
    subgraph "Backward Analysis"
        startB["Start at Sinks"] --> propB["Propagate Backward"]
        propB --> subDelay["Subtract Cell and Net Delays"]
        subDelay --> reqTime["Update Required Time"]
    end
    
    subgraph "Slack Calculation"
        reqTime --> slack["Slack = Required - Arrival"]
        arrTime --> slack
    end
```

Sources: [common/kernel/timing.cc:263-419](), [common/kernel/timing.cc:421-507]()

### Criticality Calculation

After computing slack, the analyzer calculates criticality values to guide the placement and routing tools:

```cpp
void TimingAnalyser::compute_criticality()
{
    for (auto &port : ports) {
        auto &pd = port.second;
        for (auto &dp : pd.domain_paths) {
            auto domain_pair = dp.first;
            auto &path = dp.second;
            if (!path.setup.min_slack.valid)
                continue;
            path.setup.criticality = 0;
            if (!is_port_constrained(port.first))
                continue;
            delay_t worst_slack = max_slack_for_domain[domain_pair].setup;
            if (worst_slack < 0) {
                // Failing paths - criticality based on how bad the failure is
                path.setup.criticality = 1.0 - (path.setup.min_slack.value / worst_slack);
            } else if (path.setup.min_slack.value <= 0) {
                // Just-failing path
                path.setup.criticality = 1.0;
            } else {
                // Passing path
                delay_t wns_headroom = max_slack_for_domain[domain_pair].wns_weight * worst_slack;
                path.setup.criticality = 1.0 - (path.setup.min_slack.value / wns_headroom);
            }
            path.setup.criticality = std::max(0.0f, std::min(1.0f, path.setup.criticality));
        }
    }
}
```

Sources: [common/kernel/timing.cc:509-547]()

## Architecture-Specific Timing Models

Each FPGA architecture provides its own implementation of timing calculation functions:

| Function | Purpose |
|----------|---------|
| `estimateDelay()` | Estimates delay between wires |
| `predictDelay()` | Predicts delay between Bels |
| `getCellDelay()` | Gets delay through a cell |
| `getPortTimingClass()` | Gets the timing class of a port |

For example, in the ECP5 architecture:

```mermaid
flowchart TD
    subgraph "ECP5 Timing Models"
        estDelay["estimateDelay()"]
        predDelay["predictDelay()"]
        cellDelay["getCellDelay()"]
        portClass["getPortTimingClass()"]
    end
    
    subgraph "Implementation Details"
        estDelay --> wireLoc["Calculate Manhattan Distance"]
        wireLoc --> speedFactor["Apply Speed Grade Factor"]
        
        predDelay --> belLoc["Calculate Bel Distance"]
        belLoc --> speedFactor
        
        cellDelay --> typeLookup["Look Up Cell Type"]
        typeLookup --> delayTable["Query Timing Database"]
        
        portClass --> portType["Determine Port Type"]
        portType --> classReturn["Return TMG_REGISTER_INPUT/OUTPUT or TMG_COMB_INPUT/OUTPUT"]
    end
```

Sources: [ecp5/arch.cc:465-506](), [ecp5/arch.cc:559-584](), [ecp5/arch.cc:855-905](), [ecp5/arch.cc:908-1045](), [ice40/arch.cc:585-592]()

## Timing Reports and Output

The timing analyzer generates several types of reports:

### Critical Path Reports

Detailed breakdown of the most timing-critical paths:

```
Critical path report for domain 'posedge clk':
   Source:                 reg1_i/Q
   Destination:            reg2_i/D
   Delay:                  5.732 ns
   Slack:                 -0.732 ns (VIOLATED)

Path details:
   Name                    Type      Delay (ns)  Total (ns)
   reg1_i/CLK              clock        0.000      0.000
   reg1_i/Q                cell         0.450      0.450
   net_27                  net          2.351      2.801
   lut23_i/A               cell         0.000      2.801
   lut23_i/F               cell         0.389      3.190
   net_42                  net          2.179      5.369
   reg2_i/D                cell         0.000      5.369
   reg2_i setup time       constraint    0.363      5.732
```

### Slack Histogram

Distribution of slack values across all timing paths:

```
Setup slack histogram:
[-1.0, -0.5) ns: ■■■ (124 paths)
[-0.5,  0.0) ns: ■■■■ (187 paths)
[ 0.0,  0.5) ns: ■■■■■ (217 paths)
[ 0.5,  1.0) ns: ■■■■■■■ (302 paths)
[ 1.0,  2.0) ns: ■■■■■■■■■■■■■■■ (654 paths)
[ 2.0,  5.0) ns: ■■■■■■■■■■■■■■■■■■■■■ (875 paths)
```

### Detailed Net Timing

Detailed timing information for specific nets, including fanout and criticality.

Sources: [common/kernel/timing.cc:549-602](), [common/kernel/timing_log.cc:42-86](), [common/kernel/timing_log.cc:87-179]()

## Integration with Placement and Routing

Timing analysis results guide the placement and routing processes:

```mermaid
flowchart TD
    TimingAnalysis["Timing Analysis"] --> Criticality["Criticality Values"]
    
    subgraph "Placement"
        Criticality --> PlacerHeap["Placer Heap"]
        Criticality --> SA["Simulated Annealing"]
        PlacerHeap --> TDPlace["Timing-Driven Placement"]
        SA --> TDPlace
    end
    
    subgraph "Routing"
        Criticality --> Router1["Router1"]
        Criticality --> Router2["Router2"]
        Router1 --> TDRoute["Timing-Driven Routing"]
        Router2 --> TDRoute
    end
    
    TDPlace --> TimingAnalysis
    TDRoute --> TimingAnalysis
```

The `criticality` value computed for each path is used as a weight during placement and routing to prioritize optimization of timing-critical paths.

Sources: [ecp5/arch.cc:636-685](), [ecp5/arch.cc:686-709](), [ice40/arch.cc:717-725]()

## Clock Domain Analysis

The timing analyzer identifies clock domains and manages their relationships:

```mermaid
flowchart TD
    subgraph "Clock Domain Management"
        identifyClocks["Identify Clock Sources"] --> assignDomains["Assign Ports to Domains"]
        assignDomains --> relatedDomains["Identify Related Domains"]
        
        subgraph "Domain Types"
            sync["Synchronous Domains"] --> setup["Setup Checks"]
            sync --> hold["Hold Checks"]
            async["Asynchronous Domains"] --- falseP["False Paths"]
        end
        
        relatedDomains --> sync
        relatedDomains --> async
    end
```

Each port is assigned to a clock domain based on its clock source, and relationships between domains determine what timing checks are performed.

Sources: [common/kernel/timing.cc:636-708](), [common/kernel/timing.h:49-75]()

## Conclusion

The Timing Analysis engine in nextpnr provides a comprehensive framework for analyzing and optimizing design timing. It integrates with architecture-specific timing models to provide accurate delay estimates, calculates slack across all timing paths, identifies critical paths, and guides the placement and routing tools to optimize performance.

Sources: [common/kernel/timing.h](), [common/kernel/timing.cc](), [common/kernel/timing_log.cc]()

---

# Page: Architecture Implementations

# Architecture Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/kernel/relptr.h](common/kernel/relptr.h)
- [ecp5/arch.cc](ecp5/arch.cc)
- [ecp5/arch.h](ecp5/arch.h)
- [ecp5/arch_place.cc](ecp5/arch_place.cc)
- [ecp5/archdefs.h](ecp5/archdefs.h)
- [ecp5/bitstream.cc](ecp5/bitstream.cc)
- [ecp5/cells.cc](ecp5/cells.cc)
- [ecp5/cells.h](ecp5/cells.h)
- [ecp5/globals.cc](ecp5/globals.cc)
- [ecp5/globals.h](ecp5/globals.h)
- [ecp5/lpf.cc](ecp5/lpf.cc)
- [ecp5/pack.cc](ecp5/pack.cc)
- [generic/arch.cc](generic/arch.cc)
- [generic/arch.h](generic/arch.h)
- [generic/arch_pybindings.cc](generic/arch_pybindings.cc)
- [generic/archdefs.h](generic/archdefs.h)
- [gui/machxo2/mainwindow.cc](gui/machxo2/mainwindow.cc)
- [himbaechel/uarch/gowin/constids.inc](himbaechel/uarch/gowin/constids.inc)
- [himbaechel/uarch/gowin/cst.cc](himbaechel/uarch/gowin/cst.cc)
- [himbaechel/uarch/gowin/globals.cc](himbaechel/uarch/gowin/globals.cc)
- [himbaechel/uarch/gowin/gowin.cc](himbaechel/uarch/gowin/gowin.cc)
- [himbaechel/uarch/gowin/gowin.h](himbaechel/uarch/gowin/gowin.h)
- [himbaechel/uarch/gowin/gowin_arch_gen.py](himbaechel/uarch/gowin/gowin_arch_gen.py)
- [himbaechel/uarch/gowin/gowin_utils.cc](himbaechel/uarch/gowin/gowin_utils.cc)
- [himbaechel/uarch/gowin/gowin_utils.h](himbaechel/uarch/gowin/gowin_utils.h)
- [himbaechel/uarch/gowin/pack.cc](himbaechel/uarch/gowin/pack.cc)
- [ice40/arch.cc](ice40/arch.cc)
- [ice40/arch.h](ice40/arch.h)
- [ice40/archdefs.h](ice40/archdefs.h)
- [machxo2/arch.cc](machxo2/arch.cc)
- [machxo2/arch.h](machxo2/arch.h)
- [machxo2/arch_place.cc](machxo2/arch_place.cc)
- [machxo2/archdefs.h](machxo2/archdefs.h)
- [machxo2/baseconfigs.cc](machxo2/baseconfigs.cc)
- [machxo2/bitstream.cc](machxo2/bitstream.cc)
- [machxo2/cells.cc](machxo2/cells.cc)
- [machxo2/cells.h](machxo2/cells.h)
- [machxo2/constids.inc](machxo2/constids.inc)
- [machxo2/facade_import.py](machxo2/facade_import.py)
- [machxo2/lpf.cc](machxo2/lpf.cc)
- [machxo2/machxo2_available.h.in](machxo2/machxo2_available.h.in)
- [machxo2/main.cc](machxo2/main.cc)
- [machxo2/pack.cc](machxo2/pack.cc)
- [mistral/arch.cc](mistral/arch.cc)
- [mistral/arch.h](mistral/arch.h)
- [mistral/archdefs.cc](mistral/archdefs.cc)
- [mistral/archdefs.h](mistral/archdefs.h)
- [mistral/bitstream.cc](mistral/bitstream.cc)
- [mistral/constids.inc](mistral/constids.inc)
- [mistral/delay.cc](mistral/delay.cc)
- [mistral/globals.cc](mistral/globals.cc)
- [mistral/io.cc](mistral/io.cc)
- [mistral/lab.cc](mistral/lab.cc)
- [mistral/m10k.cc](mistral/m10k.cc)
- [mistral/main.cc](mistral/main.cc)
- [mistral/pack.cc](mistral/pack.cc)
- [mistral/pins.cc](mistral/pins.cc)
- [mistral/qsf.cc](mistral/qsf.cc)
- [nexus/arch.cc](nexus/arch.cc)
- [nexus/arch.h](nexus/arch.h)
- [nexus/arch_place.cc](nexus/arch_place.cc)
- [nexus/archdefs.h](nexus/archdefs.h)
- [nexus/bba_version.inc](nexus/bba_version.inc)
- [nexus/constids.inc](nexus/constids.inc)
- [nexus/fasm.cc](nexus/fasm.cc)
- [nexus/global.cc](nexus/global.cc)
- [nexus/io.cc](nexus/io.cc)
- [nexus/main.cc](nexus/main.cc)
- [nexus/pack.cc](nexus/pack.cc)
- [nexus/pdc.cc](nexus/pdc.cc)
- [nexus/pins.cc](nexus/pins.cc)
- [nexus/post_place.cc](nexus/post_place.cc)

</details>



This document explains how different FPGA architectures are implemented in nextpnr. It describes the framework for adding support for new FPGA families and how existing architectures are organized. For information about specific architecture details, see the respective architecture-specific pages like [ECP5 Architecture](#3.1), [iCE40 Architecture](#3.2), or [Nexus Architecture](#3.3).

## Architecture Class Structure

The nextpnr codebase uses a flexible approach to support different FPGA architectures. Each architecture implements the Architecture API defined by the base system, specializing it for the specific needs and capabilities of that FPGA family.

```mermaid
classDiagram
    class BaseArch {
        +init_cell_types()
        +init_bel_buckets()
        +getChipName()
        +archArgs()
        +place()
        +route()
        +createArch()
    }
    
    class ArchAPI {
        +getBelByName()
        +getWireByName()
        +getPipByName()
        +checkBelAvail()
        +getBoundBelCell()
        +estimateDelay()
    }
    
    class Arch_ICE40 {
        -chip_info: ChipInfoPOD*
        -package_info: PackageInfoPOD*
        -getChipName()
        +place()
        +route()
    }
    
    class Arch_ECP5 {
        -chip_info: ChipInfoPOD*
        -package_info: PackageInfoPOD*
        -speed_grade: SpeedGradePOD*
        +getChipName()
        +place()
        +route()
    }
    
    class Arch_Nexus {
        -chip_info: ChipInfoPOD*
        -speed_grade
        +getChipName()
        +place()
        +route()
    }
    
    class Arch_MachXO2 {
        -chip_info: ChipInfoPOD*
        -package_info: PackageInfoPOD*
        +getChipName()
        +place()
        +route()
    }
    
    class Arch_Himbaechel {
        -api: HimbaechelAPI*
        +getChipName()
        +place()
        +route()
    }
    
    ArchAPI <|-- BaseArch
    BaseArch <|-- Arch_ICE40
    BaseArch <|-- Arch_ECP5
    BaseArch <|-- Arch_Nexus
    BaseArch <|-- Arch_MachXO2
    BaseArch <|-- Arch_Himbaechel
    
    note for BaseArch "Common architecture interface"
    note for Arch_ICE40 "Lattice iCE40 implementation"
    note for Arch_ECP5 "Lattice ECP5 implementation"
    note for Arch_Nexus "Lattice Nexus implementation"
    note for Arch_MachXO2 "Lattice MachXO2 implementation"
    note for Arch_Himbaechel "Framework for multiple vendors"
```

Sources: [ecp5/arch.h:446-472](), [ice40/arch.h:397-429](), [nexus/arch.h:246-293](), [machxo2/arch.h:344-372]()

## ChipDB and Architecture Data

Each architecture implementation loads and uses its own chip database (ChipDB) that contains details about the FPGA's structure. The ChipDB includes information about bels, wires, pips, timing characteristics, and other architecture-specific details.

```mermaid
flowchart TD
    subgraph "ChipDB Generation"
        chipdb_py["Architecture-specific\nChipDB Generator"]
        bba_file["BBA Files"]
        bbasm["bbasm Compiler"]
        binary_db["Binary ChipDB"]
        
        chipdb_py --> bba_file
        bba_file --> bbasm
        bbasm --> binary_db
    end
    
    subgraph "Runtime Loading"
        binary_db --> get_chip_info["get_chip_info()"]
        get_chip_info --> arch_constructor["Arch Constructor"]
        arch_constructor --> loaded_chipdb["Loaded ChipDB\nPointers"]
    end
    
    subgraph "Resource Representation"
        loaded_chipdb --> bels["Bels\n(LUTs, FFs, etc.)"]
        loaded_chipdb --> wires["Wires\n(Routing Resources)"]
        loaded_chipdb --> pips["Pips\n(Interconnect Points)"]
        loaded_chipdb --> packages["Package Info\n(Pin Mappings)"]
        loaded_chipdb --> timing["Timing Info"]
    end
```

Sources: [ecp5/arch.cc:54-72](), [ice40/arch.cc:49-70](), [nexus/arch.cc:49-65]()

### Resource Data Structures

Each architecture implements similar data structures for FPGA resources but tailors them to the specific needs and organization of the target FPGA family:

| Resource | Purpose | Key Fields |
|----------|---------|------------|
| BelId | Identifies a basic element (LUT, FF, etc.) | location (x, y), index |
| WireId | Identifies a routing wire | location (x, y), index |
| PipId | Identifies a programmable interconnect point | location (x, y), index |
| BelPin | Identifies a pin on a bel | bel, pin |
| Location | Represents a position on the FPGA | x, y |

Sources: [ecp5/arch.h:186-229](), [ice40/arch.h:228-253](), [nexus/arch.h:303-365]()

## Supported Architectures

### ECP5 Architecture

The ECP5 implementation supports Lattice's ECP5 family, including variants like LFE5U, LFE5UM, and LFE5UM5G in various sizes (12K, 25K, 45K, 85K). It handles the specialized resources of the ECP5 architecture, such as its DSP blocks, block RAMs, and IO capabilities.

The ECP5 architecture implementation includes:
- Support for different package variants
- Handling of specialized resources
- Timing-driven placement and routing
- Support for DDR inputs/outputs
- Detailed slice and LUT packing

Sources: [ecp5/arch.h:447-466](), [ecp5/arch.cc:89-195]()

### iCE40 Architecture

The iCE40 implementation supports Lattice's iCE40 family, including LP/HX variants (1K, 4K, 8K), UP variants (3K, 5K), and the newer iCE5LP series (1K, 2K, 4K). The implementation is tailored to the simple grid-based architecture of the iCE40 chips.

Key features include:
- Support for SB_LUT4 and carry chains
- SB_RAM40 block RAM support
- SB_IO configuration for different IO standards
- Global buffer and clock network handling

Sources: [ice40/arch.h:397-429](), [ice40/arch.cc:93-167]()

### Nexus Architecture

The Nexus implementation supports Lattice's CrossLink-NX and Certus-NX devices (LIFCL architecture). This is a newer architecture with a more complex structure compared to older Lattice devices.

The Nexus architecture includes:
- Support for LIFCL series
- Advanced DSP block handling
- Memory configuration for different modes
- Global routing network with branches and spines
- Specialized IO with DDR and SERDES capabilities

Sources: [nexus/arch.h:246-293](), [nexus/arch.cc:48-64]()

### MachXO2 Architecture

The MachXO2 implementation supports Lattice's MachXO2 family, which is designed for embedded applications. It handles the specific capabilities of these devices, such as their flash memory and low-power modes.

Sources: [machxo2/arch.h:344-372](), [machxo2/arch.cc:51-113]()

### Mistral Architecture

The Mistral architecture implementation supports Intel's Cyclone V FPGAs. This is a newer addition to nextpnr and demonstrates the flexibility of the architecture API.

### Himbächel Architecture

The Himbächel architecture is unique in that it provides a framework for supporting multiple different vendors' FPGA architectures through "microarchitectures". This meta-architecture delegates to specific microarchitecture implementations for different vendor families.

Current microarchitectures include:
- Gowin
- Xilinx
- NG-Ultra

Himbächel uses a plugin-based approach where each microarchitecture implements a common API that Himbächel uses to perform place and route operations.

Source: [himbaechel/uarch/gowin/gowin.h:1-17](), [himbaechel/uarch/gowin/gowin.cc:22-60]()

## Architecture API Implementation

Each architecture must implement a common set of methods defined in the Architecture API. These methods enable nextpnr's core algorithms to work with the specific details of each FPGA family.

```mermaid
sequenceDiagram
    participant Core as "nextpnr Core"
    participant Arch as "Architecture Implementation"
    participant ChipDB as "Chip Database"
    
    Core->>Arch: create(ArchArgs)
    Arch->>ChipDB: load()
    ChipDB-->>Arch: chip_info, package_info
    
    Core->>Arch: place()
    activate Arch
    Arch->>Arch: pack_luts()
    Arch->>Arch: pack_ffs()
    Arch->>Arch: pack_io()
    Arch->>Core: placement result
    deactivate Arch
    
    Core->>Arch: route()
    activate Arch
    Arch->>Arch: route_globals()
    Arch->>Arch: route_nets()
    Arch->>Core: routing result
    deactivate Arch
    
    Core->>Arch: getBelsByTile(x,y)
    Arch-->>Core: BelRange
    
    Core->>Arch: getWiresByTile(x,y)
    Arch-->>Core: WireRange
    
    Core->>Arch: getPipsByTile(x,y)
    Arch-->>Core: PipRange
```

Key API methods that each architecture must implement include:

1. Resource queries
   - `getBelByName()` - Get a BelId from its name
   - `getWireByName()` - Get a WireId from its name
   - `getPipByName()` - Get a PipId from its name
   - `getBelsByTile()` - Get all Bels in a tile

2. Element binding
   - `bindBel()` - Bind a cell to a Bel
   - `unbindBel()` - Unbind a cell from a Bel
   - `bindWire()` - Bind a net to a Wire
   - `unbindWire()` - Unbind a net from a Wire

3. Timing analysis
   - `estimateDelay()` - Estimate delay between points
   - `predictDelay()` - Predict delay for placement
   - `getCellDelay()` - Get delay through a cell

4. Place and route
   - `place()` - Place cells onto Bels
   - `route()` - Route nets through Pips

Sources: [ecp5/arch.cc:636-709](), [ice40/arch.cc:636-742](), [nexus/arch.cc:1005-1038]()

## Packing Implementation

Each architecture provides specialized packing algorithms to map logical elements to the physical resources of the FPGA. This involves combining LUTs, flip-flops, and other elements into the basic tiles of the architecture.

```mermaid
flowchart TD
    netlist["Input Netlist\n(JSON Format)"] --> |load| ctx["Context"]
    ctx --> |pack| packer["Architecture Packer"]
    
    subgraph "Architecture Packing"
        packer --> pack_constants["Pack Constants"]
        packer --> pack_luts["Pack LUTs"]
        packer --> pack_ffs["Pack FFs"]
        packer --> pack_carries["Pack Carry Chains"]
        packer --> pack_io["Pack IO"]
        packer --> pack_rams["Pack RAMs"]
        packer --> promote_globals["Promote Globals"]
    end
    
    subgraph "Clustered Cells"
        pack_luts --> luts["LUT Cells"]
        pack_ffs --> ffs["FF Cells"]
        pack_luts --> lut5["LUT5+ Cells"]
        pack_carries --> carries["Carry Cells"]
        pack_io --> io["IO Cells"]
        pack_rams --> rams["RAM Cells"]
    end
```

The packing process typically involves:

1. Identifying cells that can be combined (e.g., LUTs and FFs that can share a slice)
2. Creating constraints to ensure these cells are placed together
3. Handling specialized resources (e.g., carry chains, RAMs, IOs)
4. Mapping logical cells to architecture-specific cells (e.g., `LUT4` to `TRELLIS_COMB`)

For example, in ECP5:
- `pack_luts()` converts logical LUTs to `TRELLIS_COMB` cells
- `pack_ffs()` pairs flip-flops with LUTs where possible
- `pack_io()` handles IO buffer insertion and configuration

Sources: [ecp5/pack.cc:117-126](), [ecp5/pack.cc:229-282](), [nexus/pack.cc:213-235]()

## Place and Route

Each architecture implements its own versions of the place and route algorithms, tailoring them to the specific constraints and capabilities of the FPGA family.

### Placement

The placement implementation typically builds on common algorithms like simulated annealing or heap-based analytical placement, but adds architecture-specific cost functions and constraints.

For example, in ECP5:
```cpp
bool Arch::place()
{
    std::string placer = str_or_default(settings, id_placer, defaultPlacer);

    if (placer == "heap") {
        PlacerHeapCfg cfg(getCtx());
        // ECP5-specific configuration
        cfg.criticalityExponent = 4;
        cfg.ioBufTypes.insert(id_TRELLIS_IO);
        // ...
        if (!placer_heap(getCtx(), cfg))
            return false;
    } else if (placer == "sa") {
        if (!placer1(getCtx(), Placer1Cfg(getCtx())))
            return false;
    } else {
        log_error("ECP5 architecture does not support placer '%s'\n", placer.c_str());
    }
    
    // Post-placement fixes
    remap_dsp_blocks();
    
    return true;
}
```

Sources: [ecp5/arch.cc:636-684](), [ice40/arch.cc:644-725](), [nexus/arch.cc:1005-1022]()

### Routing

The routing implementation handles architecture-specific routing resources and constraints. This typically involves:

1. Routing global networks first (e.g., clocks, resets)
2. Using one of several routing algorithms depending on the complexity
3. Handling architecture-specific routing constraints

For example:
```cpp
bool Arch::route()
{
    std::string router = str_or_default(settings, id_router, defaultRouter);
    
    // Architecture-specific pre-routing setup
    route_ecp5_globals(getCtx());
    
    if (router == "router1") {
        result = router1(getCtx(), Router1Cfg(getCtx()));
    } else if (router == "router2") {
        router2(getCtx(), Router2Cfg(getCtx()));
        result = true;
    } else {
        log_error("Architecture does not support router '%s'\n", router.c_str());
    }
    
    return result;
}
```

Sources: [ecp5/arch.cc:686-709](), [ice40/arch.cc:727-742](), [nexus/arch.cc:1024-1038]()

## Adding a New Architecture

To add a new architecture to nextpnr, you need to:

1. Create a new directory for your architecture
2. Implement the `Arch` class that inherits from `BaseArch<ArchRanges>`
3. Define the chip database format and create a generator
4. Implement all required methods of the Architecture API
5. Implement architecture-specific packing, placement, and routing optimizations
6. Add the new architecture to the build system

The most straightforward approach is to study an existing architecture implementation (like iCE40 which is relatively simple) and adapt it to your needs.

## Himbächel Multi-Vendor Architecture

Himbächel deserves special mention as it takes a different approach from the other architecture implementations. Rather than directly implementing the architecture API, it provides a framework for supporting multiple vendors' architectures through microarchitectures.

```mermaid
flowchart TD
    subgraph "Himbächel Architecture"
        himbaechel["Himbächel API"]
        
        himbaechel --> gowin["Gowin Microarchitecture"]
        himbaechel --> xilinx["Xilinx Microarchitecture"]
        himbaechel --> ng_ultra["NG-Ultra Microarchitecture"]
        
        gowin --> gowin_db["Gowin ChipDB"]
        xilinx --> xilinx_db["Xilinx ChipDB"]
        ng_ultra --> ng_ultra_db["NG-Ultra ChipDB"]
    end
    
    subgraph "nextpnr Core"
        core["Core Algorithms"]
        core <--> himbaechel
    end
```

The `HimbaechelAPI` defines methods that each microarchitecture must implement, and the Himbächel architecture delegates to the appropriate microarchitecture based on the target device.

Sources: [himbaechel/uarch/gowin/gowin.cc:22-37](), [himbaechel/uarch/gowin/gowin_arch_gen.py:16-42]()

## Conclusion

The architecture implementations in nextpnr provide a flexible framework for supporting different FPGA families. Each architecture implements a common API but tailors the implementation to the specific capabilities and constraints of the target FPGA family.

Adding support for a new architecture requires implementing this API and creating a chip database that describes the resources and connectivity of the target FPGA. The Himbächel meta-architecture provides an alternative approach for supporting multiple vendor architectures through a common interface.

---

# Page: ECP5 Architecture

# ECP5 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ecp5/arch.cc](ecp5/arch.cc)
- [ecp5/arch.h](ecp5/arch.h)
- [ecp5/arch_place.cc](ecp5/arch_place.cc)
- [ecp5/archdefs.h](ecp5/archdefs.h)
- [ecp5/bitstream.cc](ecp5/bitstream.cc)
- [ecp5/cells.cc](ecp5/cells.cc)
- [ecp5/cells.h](ecp5/cells.h)
- [ecp5/constids.inc](ecp5/constids.inc)
- [ecp5/gfx.cc](ecp5/gfx.cc)
- [ecp5/gfx.h](ecp5/gfx.h)
- [ecp5/globals.cc](ecp5/globals.cc)
- [ecp5/globals.h](ecp5/globals.h)
- [ecp5/lpf.cc](ecp5/lpf.cc)
- [ecp5/pack.cc](ecp5/pack.cc)
- [ecp5/trellis_import.py](ecp5/trellis_import.py)
- [ice40/archdefs.h](ice40/archdefs.h)

</details>



This page documents the implementation of the Lattice ECP5 FPGA architecture within the nextpnr framework. It covers the key components, data structures, and workflows specific to ECP5 support, including how the architecture is represented, how placement and routing works for this target, and the specialized features of the ECP5 family.

For information about other architectures, see [Ice40 Architecture](#3.2), [Nexus Architecture](#3.3), or [Himbaechel Architecture](#3.4).

## Architecture Overview

The Lattice ECP5 is a mid-range FPGA family implemented in nextpnr through the ECP5 architecture backend. The backend supports several variants of the ECP5 family with different package sizes and capabilities:

```mermaid
graph TD
    subgraph "ECP5 Architecture"
        ecp5[ECP5]
        
        subgraph "Variants"
            lfe5u["LFE5U (Basic)"]
            lfe5um["LFE5UM (Enhanced)"]
            lfe5um5g["LFE5UM5G (with SerDes)"]
        end
        
        subgraph "Device Sizes"
            size12F["12F"]
            size25F["25F"]
            size45F["45F"]
            size85F["85F"]
        end
        
        subgraph "Speed Grades"
            speed6["6 (Slowest)"]
            speed7["7"]
            speed8["8"]
            speed8_5g["8_5G (Fastest)"]
        end
        
        ecp5 --> lfe5u
        ecp5 --> lfe5um
        ecp5 --> lfe5um5g
        
        lfe5u --> size25F
        lfe5u --> size45F
        lfe5u --> size85F
        lfe5u --> size12F
        
        lfe5um --> size25F
        lfe5um --> size45F
        lfe5um --> size85F
        
        lfe5um5g --> size25F
        lfe5um5g --> size45F
        lfe5um5g --> size85F
        
        ecp5 --> speed6
        ecp5 --> speed7
        ecp5 --> speed8
        ecp5 --> speed8_5g
    end
```

Sources: [ecp5/arch.cc:166-211](), [ecp5/arch.h:395-418]()

## Core Architecture Components

### The Arch Class

The ECP5 architecture is implemented in the `Arch` class, which inherits from `BaseArch`. This class contains all the architecture-specific functionality required to place and route designs for the ECP5 FPGA.

```mermaid
classDiagram
    BaseArch <|-- Arch
    Arch o-- ChipInfoPOD
    Arch o-- PackageInfoPOD
    Arch o-- SpeedGradePOD
    
    class Arch {
        +ChipInfoPOD* chip_info
        +PackageInfoPOD* package_info
        +SpeedGradePOD* speed_grade
        +vector~LutPermRule~ lutperm_allowed
        +vector~TileStatus~ tile_status
        +ArchArgs args
        +BelId getBelByName()
        +WireId getWireByName()
        +PipId getPipByName()
        +bool place()
        +bool route()
    }
    
    class BaseArch {
        +dict~WireId, NetInfo*~ wire2net
        +dict~PipId, NetInfo*~ pip2net
        +virtual bool place()
        +virtual bool route()
    }
    
    class ChipInfoPOD {
        +int32_t width, height
        +int32_t num_tiles
        +LocationTypePOD* locations
        +GlobalInfoPOD* location_glbinfo
        +PackageInfoPOD* package_info
        +SpeedGradePOD* speed_grades
    }
```

Sources: [ecp5/arch.h:447-1064](), [ecp5/arch.cc:86-211]()

### ChipDB and Device Representation

The ECP5 backend relies on a chip database (ChipDB) that contains information about the chip's structure, including tiles, BELs, wires, PIPs, and timing information. This database is generated from Project Trellis data.

The FPGA is represented as a grid of tiles, with each tile containing various elements like:

- BELs (Basic Elements of Logic)
- Wires (connections between BELs)
- PIPs (Programmable Interconnect Points)

```mermaid
graph TD
    subgraph "ChipDB Structure"
        chipinfo["ChipInfoPOD"]
        loctypes["LocationTypePOD[]"]
        belinfo["BelInfoPOD[]"]
        wireinfo["WireInfoPOD[]"]
        pipinfo["PipInfoPOD[]"]
        package["PackageInfoPOD[]"]
        speedgrade["SpeedGradePOD[]"]
        
        chipinfo --> loctypes
        loctypes --> belinfo
        loctypes --> wireinfo
        loctypes --> pipinfo
        chipinfo --> package
        chipinfo --> speedgrade
    end
```

Sources: [ecp5/arch.h:35-184](), [ecp5/trellis_import.py:172-610]()

## Logic Resources

### Slices and Logic Elements

The ECP5 FPGA uses a slice-based architecture for its logic elements. Slices are organized into groups of four per tile, with each slice containing:

- LUTs (Look-Up Tables) for combinational logic
- FFs (Flip-Flops) for sequential logic
- Carry chains for arithmetic operations

```mermaid
graph TB
    subgraph "Logic Tile"
        subgraph "Slice 3"
            lut7["LUT (z=7)"] --- ff7["FF (z=7)"]
            lut6["LUT (z=6)"] --- ff6["FF (z=6)"]
        end
        
        subgraph "Slice 2"
            lut5["LUT (z=5)"] --- ff5["FF (z=5)"]
            lut4["LUT (z=4)"] --- ff4["FF (z=4)"]
            ramw["RAMW"]
        end
        
        subgraph "Slice 1"
            lut3["LUT (z=3)"] --- ff3["FF (z=3)"]
            lut2["LUT (z=2)"] --- ff2["FF (z=2)"]
        end
        
        subgraph "Slice 0"
            lut1["LUT (z=1)"] --- ff1["FF (z=1)"]
            lut0["LUT (z=0)"] --- ff0["FF (z=0)"]
        end
        
        carry["Carry Chain"] --- lut7
        carry --- lut6
        carry --- lut5
        carry --- lut4
        carry --- lut3
        carry --- lut2
        carry --- lut1
        carry --- lut0
    end
```

Sources: [ecp5/arch.h:472-496](), [ecp5/pack.cc:116-146](), [ecp5/arch_place.cc:36-135]()

### Cell Types and Representation

The primary cell types in the ECP5 architecture include:

| Cell Type | Description | BEL Type |
|-----------|-------------|----------|
| TRELLIS_COMB | Combinational logic (LUTs) | BEL_COMB |
| TRELLIS_FF | Flip-flops for sequential logic | BEL_FF |
| TRELLIS_RAMW | RAM write ports | BEL_RAMW |
| TRELLIS_IO | I/O cells | - |
| DP16KD | Block RAMs | - |
| MULT18X18D | 18x18 Multipliers | - |
| ALU54B | ALU blocks | - |
| DCCA | Clock buffers | - |
| EHXPLLL | PLLs | - |

Sources: [ecp5/cells.cc:20-238](), [ecp5/archdefs.h:157-216]()

## Placement and Routing

### Placement Process

The ECP5 architecture supports multiple placement algorithms:

1. **Heap Placer (default)**: A timing-driven placer that uses a priority queue
2. **Static Placer**: A placer specialized for structured designs
3. **Simulated Annealing Placer**: A general-purpose placer

The placement process includes specialized handling for:
- Cell packing (combining LUTs, FFs, etc. into slices)
- Timing-driven placement
- Constraints handling

```mermaid
flowchart TD
    start["Start Placement"] --> placer_choice{"Placer Choice"}
    
    placer_choice -- "heap (default)" --> heap["Heap Placer"]
    placer_choice -- "static" --> static["Static Placer"]
    placer_choice -- "sa" --> sa["Simulated Annealing"]
    
    heap --> timing["Timing-Driven Placement"]
    static --> timing
    sa --> timing
    
    timing --> finish["Placement Complete"]
    
    subgraph "Post-Placement"
        finish --> remap["Remap DSP Blocks"]
        remap --> update["Update Arch Info"]
    end
```

Sources: [ecp5/arch.cc:636-684](), [ecp5/pack.cc:115-507]()

### Routing Process

The ECP5 architecture supports two routing algorithms:

1. **Router1**: A baseline router
2. **Router2**: An improved, timing-driven router

The routing process includes specialized handling for:
- Global routing resources
- Clock networks
- Special routing rules for certain resource types

```mermaid
flowchart TD
    start["Start Routing"] --> setup["Setup Wire Locations"]
    setup --> globals["Route Global Networks"]
    globals --> router_choice{"Router Choice"}
    
    router_choice -- "router1" --> r1["Router1"]
    router_choice -- "router2 (default)" --> r2["Router2"]
    
    r1 --> finish["Routing Complete"]
    r2 --> finish
    
    finish --> update["Update Arch Info"]
```

Sources: [ecp5/arch.cc:686-709](), [ecp5/globals.cc:32-386]()

## Global Clock Networks

The ECP5 has a sophisticated global clock network that allows clock signals to be distributed across the chip with minimal skew. The architecture includes dedicated routing for clock signals via:

- DCC (Dynamic Clock Control) cells
- Global buffers
- Quadrant-specific clock networks (UL, UR, LL, LR)

```mermaid
graph TD
    subgraph "Global Clock Network"
        pclk["Clock Input Pin"] --> dcc["DCC (Clock Control)"]
        dcc --> global["Global Buffer"]
        
        global --> qlul["Quadrant UL"]
        global --> qlur["Quadrant UR"]
        global --> qlll["Quadrant LL"]
        global --> qllr["Quadrant LR"]
        
        qlul --> tiles1["Logic Tiles"]
        qlur --> tiles2["Logic Tiles"]
        qlll --> tiles3["Logic Tiles"]
        qllr --> tiles4["Logic Tiles"]
    end
```

Sources: [ecp5/globals.cc:48-386](), [ecp5/arch.h:116-136]()

## I/O Resources

The ECP5 has I/O cells at the periphery of the chip, which can be configured for various standards. The I/O cells are represented by the `TRELLIS_IO` cell type in nextpnr.

```mermaid
graph LR
    subgraph "I/O Cell"
        pin["Physical Pin"] <--> iobuf["TRELLIS_IO"]
        iobuf --> ibuf["Input Buffer"] --> in["To Logic"]
        out["From Logic"] --> obuf["Output Buffer"] --> iobuf
    end
```

Sources: [ecp5/cells.cc:88-101](), [ecp5/pack.cc:510-602](), [ecp5/bitstream.cc:181-274]()

## Memory and DSP Resources

### Block RAMs (DP16KD)

The ECP5 includes block RAMs (DP16KD) that can be used for storing data. These are dual-port RAMs with 16K bits of storage.

### DSP Blocks

The ECP5 includes DSP blocks (MULT18X18D for 18x18 multiplication and ALU54B for more complex arithmetic operations) that can be used for high-performance arithmetic.

```mermaid
graph TD
    subgraph "DSP Resources"
        subgraph "MULT18X18D"
            mult_a["A Input (18-bit)"]
            mult_b["B Input (18-bit)"]
            mult_p["P Output (36-bit)"]
            
            mult_a --> mult_core["Multiplier Core"]
            mult_b --> mult_core
            mult_core --> mult_p
        end
        
        subgraph "ALU54B"
            alu_a["A Input"]
            alu_b["B Input"]
            alu_c["C Input"]
            alu_op["Operation Select"]
            alu_z["Z Output"]
            
            alu_a --> alu_core["ALU Core"]
            alu_b --> alu_core
            alu_c --> alu_core
            alu_op --> alu_core
            alu_core --> alu_z
        end
    end
```

Sources: [ecp5/cells.cc:196-231](), [ecp5/bitstream.cc:313-403](), [ecp5/pack.cc:631-679]()

## Bitstream Generation

After placement and routing, nextpnr generates a configuration file for the ECP5 FPGA. This process:

1. Creates a base configuration for the specific chip variant
2. Configures each tile based on the placed cells and routed nets
3. Sets up special features (PLLs, DDR, etc.)
4. Outputs the final configuration file

The ECP5 supports multiple output formats, including ASCII configuration files (`.config`) and binary bitstreams (`.bit`).

```mermaid
flowchart TD
    start["Start Bitstream Generation"] --> base["Create Base Config"]
    base --> configure["Configure Each Tile"]
    configure --> special["Configure Special Features"]
    special --> output["Output Configuration File"]
    
    subgraph "Tile Configuration"
        configure --> logic["Configure Logic Tiles"]
        configure --> io["Configure I/O Tiles"]
        configure --> bram["Configure BRAM Tiles"]
        configure --> dsp["Configure DSP Tiles"]
        configure --> pll["Configure PLL Tiles"]
    end
```

Sources: [ecp5/bitstream.cc:37-1265]()

## Integration with Project Trellis

The ECP5 support in nextpnr is built upon the Project Trellis database, which documents the ECP5 architecture. The chip database is generated using the `trellis_import.py` script, which processes Project Trellis data to create a binary database that nextpnr can use.

```mermaid
flowchart LR
    subgraph "Database Generation"
        trellis["Project Trellis Database"] --> import["trellis_import.py"]
        import --> bba["BBA Files"]
        bba --> bbasm["bbasm Compiler"]
        bbasm --> chipdb["Binary ChipDB"]
    end
    
    chipdb --> nextpnr["nextpnr ECP5 Backend"]
```

Sources: [ecp5/trellis_import.py:13-800]()

## Architecture-Specific Data Structures

### BEL and Wire Representation

In the ECP5 architecture, BELs and wires are represented using structures that include location information and indices:

```mermaid
classDiagram
    class BelId {
        +Location location
        +int32_t index
    }
    
    class WireId {
        +Location location
        +int32_t index
    }
    
    class PipId {
        +Location location
        +int32_t index
    }
    
    class Location {
        +int16_t x
        +int16_t y
    }
    
    BelId o-- Location
    WireId o-- Location
    PipId o-- Location
```

Sources: [ecp5/archdefs.h:53-110]()

### Logic Tile Status

To optimize validation of placement rules, the ECP5 backend maintains a specialized data structure for tracking the status of logic tiles:

```mermaid
classDiagram
    class LogicTileStatus {
        +SliceStatus slices[4]
        +bool tile_valid
        +bool tile_dirty
        +CellInfo* cells[]
    }
    
    class SliceStatus {
        +bool valid
        +bool dirty
    }
    
    class TileStatus {
        +vector~CellInfo*~ boundcells
        +LogicTileStatus* lts
    }
    
    LogicTileStatus o-- SliceStatus
    TileStatus o-- LogicTileStatus
```

Sources: [ecp5/arch.h:472-496]()

## Cell Packing and Macro Creation

The ECP5 architecture includes sophisticated packing algorithms that combine basic cells into more complex structures:

1. LUT packing (creating complex LUTs from basic LUTs)
2. FF packing (combining FFs with LUTs)
3. Carry chain formation
4. RAM and DSP block configuration

These packing operations are essential for efficient utilization of the FPGA resources.

```mermaid
flowchart TD
    subgraph "Packing Process"
        netlist["Input Netlist"] --> pack_luts["Pack LUTs"]
        pack_luts --> pack_ffs["Pack FFs"]
        pack_ffs --> pack_carries["Pack Carry Chains"]
        pack_carries --> pack_io["Pack IO Cells"]
        pack_io --> pack_ram["Pack RAM Blocks"]
        pack_ram --> pack_dsp["Pack DSP Blocks"]
        pack_dsp --> promote["Promote Globals"]
    end
```

Sources: [ecp5/pack.cc:53-2000]()

## Conclusion

The ECP5 architecture implementation in nextpnr provides comprehensive support for the Lattice ECP5 FPGA family. It includes specialized algorithms for placement, routing, and bitstream generation, as well as detailed representation of the chip's resources. The architecture leverages data from Project Trellis to ensure accurate modeling of the FPGA's capabilities.

The architecture is designed to handle various design constraints and optimization goals, providing efficient and reliable placement and routing for ECP5-targeted designs.

---

# Page: iCE40 Architecture

# iCE40 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [ecp5/main.cc](ecp5/main.cc)
- [generic/arch.cc](generic/arch.cc)
- [generic/arch.h](generic/arch.h)
- [generic/arch_pybindings.cc](generic/arch_pybindings.cc)
- [generic/archdefs.h](generic/archdefs.h)
- [generic/main.cc](generic/main.cc)
- [generic/pack.cc](generic/pack.cc)
- [ice40/arch.cc](ice40/arch.cc)
- [ice40/arch.h](ice40/arch.h)
- [ice40/arch_place.cc](ice40/arch_place.cc)
- [ice40/bitstream.cc](ice40/bitstream.cc)
- [ice40/cells.cc](ice40/cells.cc)
- [ice40/cells.h](ice40/cells.h)
- [ice40/chipdb.py](ice40/chipdb.py)
- [ice40/constids.inc](ice40/constids.inc)
- [ice40/gfx.cc](ice40/gfx.cc)
- [ice40/gfx.h](ice40/gfx.h)
- [ice40/main.cc](ice40/main.cc)
- [ice40/pack.cc](ice40/pack.cc)

</details>



This page documents the iCE40 architecture implementation within nextpnr, the Next Generation Place and Route tool. The iCE40 architecture is one of several FPGA architectures supported by nextpnr, specifically targeting Lattice Semiconductor's iCE40 FPGA family. This documentation focuses on the internal structure and implementation details of the iCE40-specific code rather than general FPGA concepts.

For information about other architectures like ECP5, see [ECP5 Architecture](#3.1), or for Himbaechel, see [Himbaechel Architecture](#3.4).

## Architecture Overview

The iCE40 architecture provides support for various Lattice iCE40 device types and packages, including:

- iCE40LP384
- iCE40LP1K/HX1K
- iCE40LP4K/HX4K
- iCE40LP8K/HX8K
- iCE40UP3K/UP5K
- iCE5LP1K/2K/4K (U-series)

The architecture implementation consists of:

- FPGA resource representation (BELs, wires, PIPs)
- Device-specific packing algorithms
- Placement and routing algorithms customized for iCE40
- Bitstream generation for iCE40 devices

### iCE40 Architecture Class Structure

```mermaid
classDiagram
    class BaseArch {
        +virtual bool pack()
        +virtual bool place()
        +virtual bool route()
    }
    
    class Arch {
        -bool fast_part
        -const ChipInfoPOD* chip_info
        -const PackageInfoPOD* package_info
        -vector~bool~ bel_carry
        -vector~CellInfo*~ bel_to_cell
        -vector~NetInfo*~ wire_to_net
        -vector~NetInfo*~ pip_to_net
        +bool pack()
        +bool place()
        +bool route()
    }
    
    class ArchArgs {
        +enum ArchArgsTypes type
        +string package
    }
    
    class ChipInfoPOD {
        +int32_t width, height
        +uint32_t num_switches
        +RelSlice~BelInfoPOD~ bel_data
        +RelSlice~WireInfoPOD~ wire_data
        +RelSlice~PipInfoPOD~ pip_data
        +RelSlice~TileType~ tile_grid
        +RelPtr~BitstreamInfoPOD~ bits_info
    }
    
    BaseArch <|-- Arch
    Arch o-- ArchArgs
    Arch o-- ChipInfoPOD
```

Sources: [ice40/arch.h:396-836](), [ice40/arch.cc:92-133]()

## Core Data Structures

### ChipInfoPOD and Architecture Database

The `ChipInfoPOD` structure stores the complete description of an iCE40 device, loaded from a binary chip database (chipdb) file. This structure includes:

- Chip dimensions (width, height)
- BEL, wire, and PIP definitions
- Tile grid layout
- Bitstream generation information
- Package pin mappings
- Cell timing information

The chip database is generated using Python scripts (primarily `chipdb.py`) that process information from Project IceStorm's databases.

```mermaid
graph TD
    subgraph "Chip Database Generation"
        chipdb_py["ice40/chipdb.py"] -->|generates| bba["BBA Files"]
        bba -->|compiled by| bbasm["bbasm"]
        bbasm -->|produces| chipdb["Binary ChipDB"]
        chipdb -->|loaded by| Arch["Arch Constructor"]
    end
    
    subgraph "Runtime Structures"
        Arch -->|initializes| bel_data["bel_data (BELs)"]
        Arch -->|initializes| wire_data["wire_data (Wires)"]
        Arch -->|initializes| pip_data["pip_data (PIPs)"]
        Arch -->|initializes| tile_grid["tile_grid (Tiles)"]
    end
```

Sources: [ice40/arch.h:211-224](), [ice40/chipdb.py:1-100]()

### Device Types and Package Support

The iCE40 implementation provides support for different device variants through the `ArchArgs` structure. Each device has different characteristics including:

- Logic cell count (384, 1K, 4K, 8K)
- Family variants (LP - low power, HX - high performance, UP - ultra-low power)
- Different packages (e.g., tq144, ct256, sg48)

These device types are defined in the `ArchArgs::ArchArgsTypes` enum and are specified when creating a context:

```cpp
enum ArchArgsTypes {
    NONE, LP384, LP1K, LP4K, LP8K, HX1K, HX4K, HX8K, UP3K, UP5K, U1K, U2K, U4K
};
```

Sources: [ice40/arch.h:360-378](), [ice40/main.cc:48-74]()

## Core Implementation Features

### BELs, Wires, and PIPs

The iCE40 architecture represents FPGA resources using these key structures:

- **BELs (Basic Elements of Logic):** Physical elements like LUTs, FFs, RAMs
- **Wires:** Provide connections between BELs
- **PIPs (Programmable Interconnect Points):** Allow routing between wires

Each is represented with a simple index-based identifier:

```cpp
struct BelId { int32_t index; };
struct WireId { int32_t index; };
struct PipId { int32_t index; };
```

The Arch class includes comprehensive methods for querying and manipulating these resources.

Sources: [ice40/arch.h:228-261](), [ice40/arch.cc:440-634]()

### Cell Types Hierarchy

The iCE40 architecture supports various cell types that are packed into device primitives. The most important cell types include:

```mermaid
graph TD
    subgraph "Logic Cells"
        SB_LUT4["SB_LUT4"] -->|packs into| ICESTORM_LC["ICESTORM_LC"]
        SB_CARRY["SB_CARRY"] -->|packs into| ICESTORM_LC
        DFF["SB_DFF/DFFE/etc."] -->|packs into| ICESTORM_LC
    end
    
    subgraph "Memory Cells"
        RAM_CELLS["SB_RAM40_4K variants"] -->|packs into| ICESTORM_RAM["ICESTORM_RAM"]
    end
    
    subgraph "IO Cells"
        NEXTPNR_IO["$nextpnr_ibuf/obuf"] -->|packs into| SB_IO["SB_IO"]
        SB_GB_IO["SB_GB_IO"]
    end
    
    subgraph "Clock Cells"
        SB_GB["SB_GB"]
        PLL_CELLS["SB_PLL40 variants"] -->|packs into| ICESTORM_PLL["ICESTORM_PLL"]
    end
    
    subgraph "Other Cells"
        SB_WARMBOOT["SB_WARMBOOT"]
        ICESTORM_SPRAM["ICESTORM_SPRAM"]
        ICESTORM_DSP["ICESTORM_DSP"]
    end
```

Sources: [ice40/cells.h:33-96](), [ice40/pack.cc:33-129]()

### Packing Implementation

The packing process transforms a netlist with primitive cells into a packed netlist with device-specific cells. The packing steps include:

1. **Pack LUT-FFs:** Combines LUTs and flip-flops into `ICESTORM_LC` cells
2. **Pack Non-LUT FFs:** Packs standalone flip-flops
3. **Pack Carries:** Handles carry chains for arithmetic operations
4. **Pack RAM:** Prepares RAM blocks
5. **Pack IO:** Handles IO cell packing
6. **Promote Globals:** Identifies high-fanout nets that should use global routing resources

```mermaid
flowchart TB
    subgraph "Cell Input"
        SB_LUT4["SB_LUT4"]
        SB_DFF["SB_DFF variants"]
        SB_CARRY["SB_CARRY"]
        IO_BUF["$nextpnr_ibuf/obuf"]
    end
    
    subgraph "Packing Process"
        pack_luts["pack_lut_lutffs()"]
        pack_nonlut_ffs["pack_nonlut_ffs()"]
        pack_carries["pack_carries()"]
        pack_ram["pack_ram()"] 
        pack_io["pack_io()"]
        promote_globals["promote_globals()"]
    end
    
    subgraph "Packed Output"
        LC["ICESTORM_LC"]
        RAM["ICESTORM_RAM"] 
        IO["SB_IO"]
        GB["SB_GB"]
    end
    
    SB_LUT4 & SB_DFF --> pack_luts --> LC
    SB_DFF --> pack_nonlut_ffs --> LC
    SB_CARRY --> pack_carries --> LC
    pack_ram --> RAM
    IO_BUF --> pack_io --> IO
    promote_globals --> GB
```

Sources: [ice40/pack.cc:33-267]()

### Placement and Routing

The iCE40 architecture provides multiple options for placement and routing algorithms:

#### Placement

- **Heap Placer:** A timing-driven placer using a heap-based algorithm
- **SA Placer:** A simulated annealing-based placer
- **Static Placer:** A deterministic placer with predefined rules for cell placement

#### Routing

- **Router1:** The original routing algorithm
- **Router2:** An enhanced router with additional capabilities

The architecture also provides a timing optimization pass that can improve timing after placement.

Sources: [ice40/arch.cc:644-742](), [ice40/arch_place.cc:30-134]()

### Bitstream Generation

Bitstream generation creates an ASCII (.asc) file that configures the iCE40 FPGA. The process involves:

1. Setting configuration bits for each tile
2. Configuring routing switches
3. Setting up IO buffers
4. Handling special cells like PLLs and RAM
5. Writing the complete configuration in ASCII format

This .asc file is then processed by IceStorm tools to create the final binary bitstream.

Sources: [ice40/bitstream.cc:277-330]()

## Design Flow and Usage

### Command Line Interface

The iCE40 architecture can be used through the `nextpnr-ice40` command-line tool, which includes options for:

- Selecting device type (e.g., `--hx8k`, `--lp1k`)
- Specifying package (e.g., `--package ct256`)
- Providing input files (JSON netlist from Yosys)
- Setting constraints (PCF file)
- Controlling placement and routing options
- Specifying the output bitstream file

For example:
```
nextpnr-ice40 --hx8k --package ct256 --json design.json --pcf constraints.pcf --asc output.asc
```

Sources: [ice40/main.cc:46-87]()

### Complete Design Flow

The complete flow from RTL to bitstream involves:

```mermaid
flowchart TB
    rtl["Verilog RTL"]-->yosys["Yosys Synthesis"]
    yosys-->|design.json|nextpnr["nextpnr-ice40"]
    constraints["constraints.pcf"]-->nextpnr
    nextpnr-->|output.asc|icepack["IceStorm icepack"]
    icepack-->|output.bin|program["FPGA Programming"]
    
    subgraph "nextpnr-ice40 Internal Flow"
        direction TB
        read_json["Read JSON Netlist"]-->pack["Arch::pack()"]
        read_pcf["Read PCF Constraints"]-->pack
        pack-->place["Arch::place()"]
        place-->route["Arch::route()"]
        route-->write_asc["write_asc()"]
    end
```

Sources: [ice40/main.cc:97-127]()

## Timing Analysis

The iCE40 architecture includes a timing model that considers:

- Cell internal delays (extracted from vendor timing data)
- Interconnect delays (based on wire and PIP characteristics)
- Clock-to-Q and setup/hold timing for sequential elements

The architecture supports both fast and slow timing corners, which are selected based on the device type and settings.

Sources: [ice40/arch.cc:943-1108]()

## Summary

The iCE40 architecture implementation in nextpnr provides a complete solution for placing and routing designs targeted at Lattice's iCE40 FPGA family. The implementation is based on data from Project IceStorm and includes comprehensive support for all aspects of the design flow from netlist to bitstream.

Sources: [ice40/arch.h:20-149](), [ice40/arch.cc:21-50]()

---

# Page: Nexus Architecture

# Nexus Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nexus/arch.cc](nexus/arch.cc)
- [nexus/arch.h](nexus/arch.h)
- [nexus/arch_place.cc](nexus/arch_place.cc)
- [nexus/archdefs.h](nexus/archdefs.h)
- [nexus/bba_version.inc](nexus/bba_version.inc)
- [nexus/constids.inc](nexus/constids.inc)
- [nexus/fasm.cc](nexus/fasm.cc)
- [nexus/global.cc](nexus/global.cc)
- [nexus/io.cc](nexus/io.cc)
- [nexus/main.cc](nexus/main.cc)
- [nexus/pack.cc](nexus/pack.cc)
- [nexus/pdc.cc](nexus/pdc.cc)
- [nexus/pins.cc](nexus/pins.cc)
- [nexus/post_place.cc](nexus/post_place.cc)

</details>



This document describes the Nexus architecture implementation in the nextpnr place and route tool. The Nexus architecture targets Lattice Semiconductor's LIFCL family of FPGAs, also known as the Nexus platform. This architecture support was added to nextpnr to complement the prjoxide project, which provides the necessary bitstream documentation.

For information about other architectures supported by nextpnr, see [Architecture Support Overview](#1.1).

## Database Structure

The Nexus architecture uses a fully deduplicated database design to minimize memory usage while efficiently representing the FPGA fabric.

```mermaid
classDiagram
    class DatabasePOD {
        +version
        +family
        +ChipInfoPOD[] chips
        +LocTypePOD[] loctypes
        +SpeedGradePOD[] speed_grades
        +IdStringDBPOD ids
    }
    
    class ChipInfoPOD {
        +device_name
        +width
        +height
        +GridLocationPOD[] grid
        +GlobalInfoPOD globals
        +PadInfoPOD[] pads
        +PackageInfoPOD[] packages
    }
    
    class LocTypePOD {
        +BelInfoPOD[] bels
        +LocWireInfoPOD[] wires
        +PipInfoPOD[] pips
        +LocNeighourhoodPOD[] neighbourhoods
    }
    
    class GridLocationPOD {
        +loc_type
        +loc_flags
        +neighbourhood_type
        +PhysicalTileInfoPOD[] phys_tiles
    }
    
    DatabasePOD -- ChipInfoPOD : contains
    DatabasePOD -- LocTypePOD : contains
    ChipInfoPOD -- GridLocationPOD : contains
```

The database uses two main concepts:

1. **Locations** (x, y coordinates) on the grid
2. **Location types** (types of tiles) that define the resources at each location

Instead of storing the same information for each instance of a particular tile type, the database stores each unique tile type once and then references it from the grid. The key elements include:

- **BELs** (Basic Elements of Logic) with their pins and connections
- **Wires** within and between tiles
- **PIPs** (Programmable Interconnect Points) that connect wires
- **Neighborhoods** that define connections between tiles

This approach significantly reduces the database size while maintaining all necessary information.

Sources: [nexus/arch.h:35-52](), [nexus/arch.h:54-299]()

## Core Components

The Nexus architecture implementation consists of these main components:

```mermaid
graph TD
    subgraph "Core Classes"
        Arch["Arch"] --> BaseArch["BaseArch"]
        Arch --- ArchRanges["ArchRanges"]
        Arch -.-> BelId["BelId\nWireId\nPipId"]
    end
    
    subgraph "Database"
        Arch --> ChipDB["ChipDB (bba file)"]
        ChipDB --> ChipInfo["ChipInfoPOD"]
        ChipDB --> LocTypes["LocTypePOD"]
        ChipDB --> SpeedGrades["SpeedGradePOD"]
    end
    
    subgraph "Cell Configuration"
        Arch --> CellPinStyle["CellPinStyle Enum"]
        Arch --> CellPinMux["CellPinMux Enum"]
        Arch --> IOStyle["IOStyle Enum"]
    end
    
    subgraph "Design Processing"
        Arch --> Pack["NexusPacker"]
        Arch --> Place["Placement"]
        Arch --> Route["Routing"]
        Arch --> FASM["NexusFasmWriter"]
    end
```

The architecture operates through these key abstractions:

- **BelId**, **WireId**, and **PipId**: Identifiers for the basic FPGA elements
- **Iterators** (BelIterator, WireIterator, etc.): For traversing FPGA elements
- **Cell configuration** with enums for pin styles, muxes, and IO standards

The `Arch` class inherits from `BaseArch` and implements all the required methods for nextpnr's placement and routing algorithms to work with Nexus FPGAs.

Sources: [nexus/arch.h:480-883](), [nexus/arch.h:768-817](), [nexus/archdefs.h:48-187]()

## FPGA Resources

### Logic Tiles

The basic building blocks of Nexus FPGAs are logic tiles, which contain slices with LUTs and flip-flops.

```mermaid
graph TD
    subgraph "Logic Tile"
        SliceA["Slice A"] --- SliceB["Slice B"]
        SliceB --- SliceC["Slice C"]
        SliceC --- SliceD["Slice D"]
    end
    
    subgraph "Slice Details"
        LUT0["LUT0 (OXIDE_COMB)"] --- FF0["FF0 (OXIDE_FF)"]
        LUT1["LUT1 (OXIDE_COMB)"] --- FF1["FF1 (OXIDE_FF)"]
        RAMW["RAMW (Only in Slice C)"]
    end
    
    SliceA --> LUT0
    SliceC --> RAMW
```

Key components:

- **OXIDE_COMB**: 4-input LUTs that implement combinational logic functions
- **OXIDE_FF**: Flip-flops for sequential logic with control signals (CLK, CE, LSR)
- **RAMW**: RAM write port in Slice C for implementing distributed memory

The LUTs can also implement carry logic for arithmetic operations. Each slice typically has control signal sharing constraints (clock, CE, LSR).

Sources: [nexus/pack.cc:213-270](), [nexus/constids.inc:3-29](), [nexus/arch_place.cc:26-97]()

### IO Blocks

Nexus supports various IO standards through specialized IO blocks:

```mermaid
graph LR
    subgraph "IO Types"
        WR["Wide Range Bank"] --> SEIO33["SEIO33_CORE (3.3V)"]
        WR --> SEIO18WR["SEIO18 (1.8V WR)"]
        
        HP["High Performance Bank"] --> SEIO18HP["SEIO18_CORE (1.8V HP)"]
        HP --> DIFFIO18["DIFFIO18_CORE"]
    end
    
    subgraph "Standards"
        SEIO33 --> LVCMOS33["LVCMOS33"]
        SEIO33 --> LVCMOS25["LVCMOS25"]
        
        SEIO18HP --> LVCMOS18H["LVCMOS18H"]
        SEIO18HP --> LVCMOS15H["LVCMOS15H"]
        
        DIFFIO18 --> LVDS["LVDS"]
        DIFFIO18 --> MIPI["MIPI_DPHY"]
    end
```

The IO system features:

- **Wide Range (WR) banks**: Support various single-ended standards (LVCMOS33, LVCMOS25, etc.)
- **High Performance (HP) banks**: Support high-speed standards and differential signaling
- **Differential IO**: With dedicated resources for standards like LVDS and MIPI DPHY

Each IO cell has configuration options for standards, pull modes, slew rates, and other parameters.

Sources: [nexus/io.cc:26-68](), [nexus/fasm.cc:420-513](), [nexus/constids.inc:50-65]()

### Other Resources

Nexus FPGAs include additional specialized resources:

1. **Memory Blocks**:
   - **OXIDE_EBR**: Block RAM elements with configurable width/depth
   - **LRAM_CORE**: Larger RAM blocks

2. **DSP Blocks**:
   - **MULT9_CORE**, **MULT18_CORE**: Multiplier blocks
   - **ACC54_CORE**: Accumulator blocks for complex arithmetic

3. **Clock Resources**:
   - **DCC**: Dedicated clock drivers
   - **DCS**: Clock selection multiplexers
   - **PLL_CORE**: Phase-locked loops for clock generation and manipulation

4. **Other Elements**:
   - **OSC_CORE**: Internal oscillators
   - **DPHY_CORE**: MIPI DPHY interface blocks

Sources: [nexus/constids.inc:75-550](), [nexus/pins.cc:27-240]()

## Packing Implementation

The `NexusPacker` handles conversion of netlist elements into FPGA primitives. The packing flow follows these steps:

```mermaid
flowchart TD
    Netlist["Input JSON Netlist"] --> PackLUTs["Pack LUTs"]
    PackLUTs --> PackFFs["Pack FFs"]
    PackFFs --> PackIO["Pack IOs"]
    PackIO --> Constants["Pack Constants"]
    Constants --> Globals["Promote Globals"]
    Globals --> PlacedDesign["Placed Design"]
```

Key packing operations:

1. **LUT Packing**: Converts LUT4 cells to OXIDE_COMB with proper initialization
2. **FF Packing**: Converts FF cells to OXIDE_FF with control signals set up
3. **IO Packing**: Sets up IO buffers with correct standards based on constraints
4. **Constants Packing**: Handles constant drivers and pin configuration
5. **Global Promotion**: Identifies clock nets and promotes them to use global resources

The packer includes utilities for handling cell transformations, pin muxing, and connection creation, making it easier to implement the various packing rules.

Sources: [nexus/pack.cc:107-208](), [nexus/pack.cc:213-335](), [nexus/pack.cc:562-673](), [nexus/pack.cc:876-902]()

## IO Configuration

IO cells in Nexus have extensive configuration options:

| IO Type | Voltage | Bank Type | Differential | Description |
|---------|---------|-----------|--------------|-------------|
| LVCMOS33 | 3.3V | Wide Range | No | Standard 3.3V CMOS |
| LVCMOS25 | 2.5V | Wide Range | No | Standard 2.5V CMOS |
| LVCMOS18H | 1.8V | High Perf | No | High-performance 1.8V CMOS |
| LVCMOS15H | 1.5V | High Perf | No | High-performance 1.5V CMOS |
| LVDS | 1.8V | High Perf | Yes | Low-voltage differential signaling |
| MIPI_DPHY | 1.2V | High Perf | Yes | MIPI D-PHY standard |

Each IO cell supports:

- Direction configuration (input, output, or bidirectional)
- Pull-up/pull-down resistors
- Slew rate control
- Differential termination options

The IO types are classified into wide-range and high-performance banks, with different capabilities for each bank type. The architecture enforces placement restrictions to ensure IO cells are placed in compatible banks.

Sources: [nexus/io.cc:26-68](), [nexus/pack.cc:562-673]()

## Pin Configuration System

Nexus uses a sophisticated pin configuration system with several key enumerations:

### CellPinStyle

The `CellPinStyle` enum defines how cell pins behave, with options for:

- Tie-low/high capabilities (PINOPT_LO, PINOPT_HI)
- Inversion capability (PINOPT_INV)
- Default values when disconnected (PINDEF_0, PINDEF_1)
- Special behaviors like clock functions (PINGLB_CLK)

### CellPinMux

The `CellPinMux` enum specifies mux options for pins:

- PINMUX_SIG: Normal signal input
- PINMUX_0: Tied to logic 0
- PINMUX_1: Tied to logic 1
- PINMUX_INV: Signal input with inversion

These systems allow for flexible configuration of cell pins, enabling efficient resource utilization and design implementation.

Sources: [nexus/arch.h:770-827](), [nexus/pack.cc:333-478]()

## Global Routing

Global routing resources handle high-fanout signals like clocks:

```mermaid
graph TD
    ClkSrc["Clock Source"] --> DCS["DCS (Clock Selector)"]
    DCS --> DCC["DCC (Clock Conditioner)"]
    DCC --> GlobalNet["Global Network"]
    
    GlobalNet --> BranchA["Branch A"]
    GlobalNet --> BranchB["Branch B"]
    GlobalNet --> BranchC["Branch C"]
    
    BranchA --> FF1["FF CLK Inputs"]
    BranchB --> FF2["FF CLK Inputs"]
    BranchC --> MEM["Memory CLK Inputs"]
```

The global routing system features:

- **DCS (Dynamic Clock Selector)**: Selects between clock sources
- **DCC (Digital Clock Conditioner)**: Conditions clock signals
- **Global network**: Specialized low-skew routing for clock distribution
- **Branch structures**: For regional clock distribution

The Nexus architecture includes special handling for global signals, which receive priority during routing to ensure proper timing.

Sources: [nexus/global.cc:29-208](), [nexus/constids.inc:542-550]()

## FASM Generation

After placement and routing, the design is converted to FASM (FPGA Assembly) format:

```mermaid
flowchart TD
    Design["Placed & Routed Design"] --> FASM["FASM Writer"]
    FASM --> BelConfig["Write BEL Configuration"]
    FASM --> NetConfig["Write Net Routing"]
    FASM --> IOConfig["Write IO Configuration"]
    FASM --> GlobalConfig["Write Global Configuration"]
    BelConfig --> OutputFile["FASM Output File"]
    NetConfig --> OutputFile
    IOConfig --> OutputFile
    GlobalConfig --> OutputFile
    OutputFile --> prjoxide["prjoxide\n(External Tool)"]
    prjoxide --> Bitstream["Final Bitstream"]
```

The FASM generation process:

1. Writes configuration for all placed cells (LUTs, FFs, etc.)
2. Writes routing information for all nets
3. Configures IO cells with appropriate standards
4. Sets up global routing resources
5. Outputs a text file in FASM format

The FASM file is then processed by the external prjoxide tool to generate the final bitstream for programming the FPGA.

Sources: [nexus/fasm.cc:31-136](), [nexus/fasm.cc:218-230](), [nexus/main.cc:61-69]()

## Integration with prjoxide

The Nexus architecture in nextpnr works together with the prjoxide project:

1. **prjoxide**: Provides bitstream documentation and tools for Nexus FPGAs
2. **nextpnr-nexus**: Uses this documentation to implement place and route

The binary ChipDB used by nextpnr-nexus is generated from prjoxide data, creating a complete open-source flow for Nexus FPGA development.

Sources: [nexus/arch.cc:80-93](), [nexus/bba_version.inc:1-2]()

## Device Support

The Nexus architecture supports the LIFCL family of devices:

- LIFCL-17
- LIFCL-40
- LFD2NX family (shared architecture with LIFCL)

Each device can be specified with different speed grades (7-9) and packages.

Sources: [nexus/main.cc:45-58](), [nexus/arch.cc:47-68](), [nexus/arch.cc:202-229]()

---

# Page: Himbaechel Architecture

# Himbaechel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BBAsm.cmake](cmake/BBAsm.cmake)
- [common/kernel/relptr.h](common/kernel/relptr.h)
- [ecp5/CMakeLists.txt](ecp5/CMakeLists.txt)
- [himbaechel/CMakeLists.txt](himbaechel/CMakeLists.txt)
- [himbaechel/uarch/example/CMakeLists.txt](himbaechel/uarch/example/CMakeLists.txt)
- [himbaechel/uarch/gowin/CMakeLists.txt](himbaechel/uarch/gowin/CMakeLists.txt)
- [himbaechel/uarch/gowin/constids.inc](himbaechel/uarch/gowin/constids.inc)
- [himbaechel/uarch/gowin/cst.cc](himbaechel/uarch/gowin/cst.cc)
- [himbaechel/uarch/gowin/globals.cc](himbaechel/uarch/gowin/globals.cc)
- [himbaechel/uarch/gowin/gowin.cc](himbaechel/uarch/gowin/gowin.cc)
- [himbaechel/uarch/gowin/gowin.h](himbaechel/uarch/gowin/gowin.h)
- [himbaechel/uarch/gowin/gowin_arch_gen.py](himbaechel/uarch/gowin/gowin_arch_gen.py)
- [himbaechel/uarch/gowin/gowin_utils.cc](himbaechel/uarch/gowin/gowin_utils.cc)
- [himbaechel/uarch/gowin/gowin_utils.h](himbaechel/uarch/gowin/gowin_utils.h)
- [himbaechel/uarch/gowin/pack.cc](himbaechel/uarch/gowin/pack.cc)
- [himbaechel/uarch/ng-ultra/CMakeLists.txt](himbaechel/uarch/ng-ultra/CMakeLists.txt)
- [himbaechel/uarch/xilinx/CMakeLists.txt](himbaechel/uarch/xilinx/CMakeLists.txt)
- [ice40/CMakeLists.txt](ice40/CMakeLists.txt)
- [machxo2/CMakeLists.txt](machxo2/CMakeLists.txt)
- [nexus/CMakeLists.txt](nexus/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the Himbaechel architecture in nextpnr, a meta-architecture designed to support multiple FPGA vendor architectures through a unified framework. Himbaechel allows implementing support for new FPGA families with minimized code duplication by providing a common API while allowing vendor-specific implementations through its microarchitecture system. For information about specific microarchitectures, see [Gowin Microarchitecture](#3.4.1).

## Architecture Overview

Himbaechel is designed as a flexible architecture that can support multiple microarchitectures (specific FPGA vendor implementations) under a unified API. It consists of a core API, helper utilities, and vendor-specific microarchitecture implementations.

```mermaid
graph TD
    subgraph "Himbaechel Architecture"
        api["HimbaechelAPI<br>(Abstract Base Class)"]
        helpers["HimbaechelHelpers<br>(Common Utilities)"]
        
        subgraph "Microarchitectures"
            gowin["GowinImpl"]
            xilinx["XilinxImpl"]
            ngultra["NGUltraImpl"]
            gatemate["GatemateImpl"]
        end
        
        api --> gowin
        api --> xilinx
        api --> ngultra
        api --> gatemate
        
        helpers -.- gowin
        helpers -.- xilinx
        helpers -.- ngultra
        helpers -.- gatemate
    end
    
    gowin --> gowin_db["Gowin ChipDB"]
    xilinx --> xilinx_db["Xilinx ChipDB"]
    ngultra --> ngultra_db["NG-Ultra ChipDB"]
    gatemate --> gatemate_db["Gatemate ChipDB"]
    
    classDef architecture fill:#f9f,stroke:#333,stroke-width:1px
    classDef microarch fill:#ccf,stroke:#333,stroke-width:1px
    classDef chipdb fill:#cfc,stroke:#333,stroke-width:1px
    class api,helpers architecture
    class gowin,xilinx,ngultra,gatemate microarch
    class gowin_db,xilinx_db,ngultra_db,gatemate_db chipdb
```

Sources: [himbaechel/CMakeLists.txt:1-84](), [CMakeLists.txt:116-118]()

## Core Architecture Components

Himbaechel is organized around several key components that work together to provide FPGA support:

```mermaid
classDiagram
    class HimbaechelAPI {
        <<abstract>>
        +init_database(Arch*)
        +init(Context*)
        +pack()
        +prePlace()
        +postPlace()
        +preRoute()
        +postRoute()
        +checkPipAvail(PipId)
        +isValidBelForCellType(IdString, BelId)
        +getClusterPlacement(ClusterId, BelId, vector~pair~)
    }
    
    class HimbaechelArch {
        <<abstract>>
        +string name
        +match_device(string)
        +create(string, dict)
    }
    
    class HimbaechelHelpers {
        +Context* ctx
        +init(Context*)
        +get_net_or_empty(CellInfo*, IdString)
        +net_only_drives(Context*, NetInfo*, function, IdString)
    }
    
    class ImplementationClass {
        <<interface>>
        +init_database(Arch*)
        +init(Context*)
        +pack()
        +prePlace()
        +postPlace()
        +preRoute()
        +postRoute()
    }
    
    HimbaechelAPI <|-- ImplementationClass
    HimbaechelArch <|-- "VendorArchClass"
    ImplementationClass <|.. "VendorImplementation"
    "VendorArchClass" --> "VendorImplementation" : creates
    "VendorImplementation" --> HimbaechelHelpers : uses
```

Sources: [himbaechel/himbaechel_api.h](), [himbaechel/uarch/gowin/gowin.cc:22-105](), [himbaechel/himbaechel_helpers.h]()

### Microarchitecture API

Each microarchitecture must implement the `HimbaechelAPI` interface, which provides:

- Initialization methods: `init_database`, `init`
- Processing flow stages: `pack`, `prePlace`, `postPlace`, `preRoute`, `postRoute`
- Placement validation: `isBelLocationValid`, `isValidBelForCellType`
- Routing support: `checkPipAvail`
- Clustering support: `getClusterPlacement`, `isClusterStrict`

Sources: [himbaechel/uarch/gowin/gowin.cc:26-54](), [himbaechel/himbaechel_api.h]()

## Implementation Structure

### Registration System

Each microarchitecture registers itself with nextpnr through a registration system. The `HimbaechelArch` class serves as a factory that recognizes device strings and creates appropriate implementation objects.

```cpp
struct GowinArch : HimbaechelArch
{
    GowinArch() : HimbaechelArch("gowin") {};

    bool match_device(const std::string &device) override { return device.size() > 2 && device.substr(0, 2) == "GW"; }

    std::unique_ptr<HimbaechelAPI> create(const std::string &device,
                                          const dict<std::string, std::string> &args) override
    {
        return std::make_unique<GowinImpl>();
    }
} gowinArch;
```

Sources: [himbaechel/uarch/gowin/gowin.cc:107-119]()

### Microarchitecture Implementation

Each microarchitecture implements the core API methods. For example, the Gowin implementation:

```mermaid
classDiagram
    class GowinImpl {
        -HimbaechelHelpers h
        -GowinUtils gwu
        -IdString chip
        -IdString partno
        -std::set~BelId~ inactive_bels
        -dict~BelId, dsp_net_counters~ dsp_net_cnt
        +init_database(Arch*)
        +init(Context*)
        +pack()
        +prePlace()
        +postPlace()
        +preRoute()
        +postRoute()
        +isBelLocationValid(BelId, bool)
        +notifyBelChange(BelId, CellInfo*)
        +checkPipAvail(PipId)
        -adjust_dsp_pin_mapping()
        -place_constrained_hclk_cells()
        -slice_valid(int, int, int)
        -dsp_valid(Loc, IdString, bool)
    }
    
    class GowinUtils {
        +Context* ctx
        +init(Context*)
        +get_tile_class(int, int)
        +get_i3c_capable(int, int)
        +is_simple_io_bel(BelId)
        +is_global_pip(PipId)
        +is_segment_pip(PipId)
        +get_bottom_io_wire_a_net(int8_t)
        +create_aux_name(IdString, int, const char*)
    }
    
    class GowinPacker {
        +Context* ctx
        +HimbaechelHelpers h
        +GowinUtils gwu
        +pack_iobs()
        +pack_diff_iobs()
        +pack_mipi()
        +pack_i3c()
        +trim_nextpnr_iobs()
        -make_iob_nets(CellInfo&)
        -config_simple_io(CellInfo&)
    }
    
    GowinImpl --> GowinUtils : uses
    GowinImpl ..> GowinPacker : creates for packing
    GowinPacker --> GowinUtils : uses
```

Sources: [himbaechel/uarch/gowin/gowin.cc:22-105](), [himbaechel/uarch/gowin/gowin_utils.h:15-188](), [himbaechel/uarch/gowin/pack.cc:20-48]()

## Gowin Microarchitecture Example

As a detailed example, the Gowin microarchitecture demonstrates how vendor-specific support is implemented in Himbaechel:

### Cell Types and Constants

Gowin defines various cell types through constant identifiers:

```cpp
// Return true if a cell is a LUT
inline bool type_is_lut(IdString cell_type) { return cell_type.in(id_LUT1, id_LUT2, id_LUT3, id_LUT4); }
inline bool is_lut(const CellInfo *cell) { return type_is_lut(cell->type); }

// Return true if a cell is a DFF
inline bool type_is_dff(IdString cell_type)
{
    return cell_type.in(id_DFF, id_DFFE, id_DFFN, id_DFFNE, id_DFFS, id_DFFSE, /* ... */);
}

// IO types
inline bool type_is_io(IdString cell_type) { return cell_type.in(id_IBUF, id_OBUF, id_IOBUF, id_TBUF); }
inline bool is_io(const CellInfo *cell) { return type_is_io(cell->type); }
```

Sources: [himbaechel/uarch/gowin/gowin.h:9-102](), [himbaechel/uarch/gowin/constids.inc:1-30]()

### BEL Z-range Constants

The Gowin implementation defines Z-coordinates for different BEL types:

```cpp
namespace BelZ {
enum
{
    LUT0_Z = 0,
    LUT7_Z = 14,
    MUX20_Z = 16,
    MUX21_Z = 18,
    MUX23_Z = 22,
    MUX27_Z = 29,
    ALU0_Z = 30, // :35, 6 ALU
    RAMW_Z = 36, // RAM16SDP4
    
    IOBA_Z = 50,
    IOBB_Z = 51, // +IOBC...IOBL
    
    IOLOGICA_Z = 70,
    // ...and many more
};
}
```

Sources: [himbaechel/uarch/gowin/gowin.h:204-304](), [himbaechel/uarch/gowin/gowin_arch_gen.py:30-123]()

### Packing Implementation

The Gowin implementation includes specialized packing functions for various cell types:

```mermaid
graph TD
    subgraph "Gowin Packing Flow"
        pack["gowin_pack()"]
        
        subgraph "IO Packing"
            io["pack_iobs()"]
            diff_io["pack_diff_iobs()"]
            mipi["pack_mipi()"]
            i3c["pack_i3c()"]
        end
        
        subgraph "Logic Packing"
            lut["pack_luts()"]
            dff["pack_dffs()"]
            ssram["pack_ssram()"]
            bsram["pack_bsram()"]
        end
        
        subgraph "Special Function Packing"
            dsp["pack_dsp()"]
            pll["pack_plls()"]
            osc["pack_osc()"]
        end
        
        pack --> io
        pack --> diff_io
        pack --> mipi
        pack --> i3c
        pack --> lut
        pack --> dff
        pack --> ssram
        pack --> bsram
        pack --> dsp
        pack --> pll
        pack --> osc
    end
```

Sources: [himbaechel/uarch/gowin/pack.cc:34-850]()

## Build System

Himbaechel can be built in two modes controlled by the `HIMBAECHEL_SPLIT` option:

1. **Unified Mode** (default): A single `nextpnr-himbaechel` executable supporting all microarchitectures
2. **Split Mode**: Separate executables for each microarchitecture (`nextpnr-himbaechel-gowin`, etc.)

```mermaid
flowchart TD
    subgraph "Himbaechel Build System"
        cmake["CMake Configuration"]
        cmake --> split{"HIMBAECHEL_SPLIT?"}
        
        split -- "OFF (default)" --> unified["Single nextpnr-himbaechel"]
        split -- "ON" --> separate["Multiple nextpnr-himbaechel-*"]
        
        uarch["HIMBAECHEL_UARCH Selection"]
        uarch --> devices["Device Selection Per uArch"]
        
        devices --> chipdb["ChipDB Generation"]
        chipdb --> final["Final Binary Build"]
    end
```

Sources: [himbaechel/CMakeLists.txt:1-84](), [himbaechel/uarch/gowin/CMakeLists.txt:1-56]()

### ChipDB Generation

Each microarchitecture defines its own ChipDB generation process. For example, Gowin uses:

```cmake
add_bba_produce_command(
    TARGET  nextpnr-himbaechel-gowin-bba
    COMMAND ${apycula_Python3_EXECUTABLE}
        ${CMAKE_CURRENT_SOURCE_DIR}/gowin_arch_gen.py
        -d ${device}
        -o ${CMAKE_CURRENT_BINARY_DIR}/chipdb-${device}.bba.new
    OUTPUT
        ${CMAKE_CURRENT_BINARY_DIR}/chipdb-${device}.bba
    INPUTS
        ${CMAKE_CURRENT_SOURCE_DIR}/gowin_arch_gen.py
        ${CMAKE_CURRENT_SOURCE_DIR}/constids.inc
)
```

Sources: [himbaechel/uarch/gowin/CMakeLists.txt:36-55](), [cmake/BBAsm.cmake:24-102]()

## Microarchitecture Support

The Himbaechel architecture currently supports several microarchitectures:

| Microarchitecture | Description | Key Files | Devices |
|-------------------|-------------|-----------|---------|
| Gowin | Support for Gowin FPGAs | `himbaechel/uarch/gowin/` | GW1N-1, GW1NZ-1, GW1N-4, GW1N-9, GW1NS-4, GW2A-18 |
| Xilinx | Support for Xilinx FPGAs | `himbaechel/uarch/xilinx/` | Custom selected devices |
| NG-Ultra | Support for NG-Ultra FPGAs | `himbaechel/uarch/ng-ultra/` | ng-ultra |
| Gatemate | Support for Gatemate FPGAs | `himbaechel/uarch/gatemate/` | Not listed |

Sources: [himbaechel/CMakeLists.txt:67-82](), [himbaechel/uarch/gowin/CMakeLists.txt:23-28]()

## Adding a New Microarchitecture

To add a new microarchitecture to Himbaechel:

1. Create a new directory under `himbaechel/uarch/` for your microarchitecture
2. Create a class that extends `HimbaechelArch` to register your architecture
3. Implement the `HimbaechelAPI` interface for your microarchitecture
4. Create a chip database generator for your architecture
5. Add your microarchitecture to the build system
6. Register device types supported by your architecture

The example microarchitecture in `himbaechel/uarch/example/` provides a minimal template for new implementations.

Sources: [himbaechel/uarch/example/CMakeLists.txt:1-41](), [himbaechel/CMakeLists.txt:67-82]()

## Architecture Structure in Memory

The Himbaechel architecture uses a memory-efficient structure for storing chip data:

```mermaid
graph TD
    subgraph "Memory Layout"
        chipdb["ChipDB Binary"]
        chipdb --> relptrs["RelPtr/RelSlice Structures"]
        relptrs --> tiles["Tile Definitions"]
        relptrs --> bels["BEL Definitions"]
        relptrs --> wires["Wire Definitions"]
        relptrs --> pips["PIP Definitions"]
        relptrs --> extra["Architecture-specific Data"]
    end
```

The architecture uses `RelPtr` and `RelSlice` templates to efficiently store and access chip data:

```cpp
template <typename T> struct RelPtr
{
    int32_t offset;
    const T *get() const { return reinterpret_cast<const T *>(reinterpret_cast<const char *>(this) + offset); }
    // ...
};

template <typename T> struct RelSlice {
    int32_t offset;
    uint32_t length;
    const T *get() const { return reinterpret_cast<const T *>(reinterpret_cast<const char *>(this) + offset); }
    // ...
};
```

Sources: [common/kernel/relptr.h:30-72](), [himbaechel/uarch/gowin/gowin.h:107-199]()

## Global Resources and Special Features

Himbaechel provides specialized handling for global resources like clocks, as well as for vendor-specific special features. For example, Gowin implements special handling for:

1. Global clocks and routing
2. Differential I/O (LVDS, ELVDS)
3. MIPI interfaces
4. I3C interfaces
5. DSP blocks
6. HCLK distribution
7. Block RAM

The global router provides specialized routing algorithms for these resources:

```cpp
bool backwards_bfs_route(NetInfo *net, WireId src, WireId dst, int iter_limit, bool strict, Tfilt pip_filter,
                        std::vector<PipId> *path = nullptr)
{
    // Queue of wires to visit
    std::queue<WireId> visit;
    // Wire -> upstream pip
    dict<WireId, PipId> backtrace;
    
    // BFS implementation for specialized global routing
    // ...
}
```

Sources: [himbaechel/uarch/gowin/globals.cc:157-249](), [himbaechel/uarch/gowin/pack.cc:314-505]()

---

# Page: Gowin Microarchitecture

# Gowin Microarchitecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/kernel/relptr.h](common/kernel/relptr.h)
- [himbaechel/uarch/gowin/constids.inc](himbaechel/uarch/gowin/constids.inc)
- [himbaechel/uarch/gowin/cst.cc](himbaechel/uarch/gowin/cst.cc)
- [himbaechel/uarch/gowin/globals.cc](himbaechel/uarch/gowin/globals.cc)
- [himbaechel/uarch/gowin/gowin.cc](himbaechel/uarch/gowin/gowin.cc)
- [himbaechel/uarch/gowin/gowin.h](himbaechel/uarch/gowin/gowin.h)
- [himbaechel/uarch/gowin/gowin_arch_gen.py](himbaechel/uarch/gowin/gowin_arch_gen.py)
- [himbaechel/uarch/gowin/gowin_utils.cc](himbaechel/uarch/gowin/gowin_utils.cc)
- [himbaechel/uarch/gowin/gowin_utils.h](himbaechel/uarch/gowin/gowin_utils.h)
- [himbaechel/uarch/gowin/pack.cc](himbaechel/uarch/gowin/pack.cc)

</details>



This document details the Gowin FPGA microarchitecture implementation within nextpnr's Himbaechel architecture. It explains the structure, components, and specialized features that handle Gowin-specific FPGA resources like IO blocks, clocking, and DSP elements. For information about the overall Himbaechel architecture framework, see [Himbaechel Architecture](#3.4).

## 1. Overview and Architecture

The Gowin microarchitecture provides support for Gowin FPGA devices (GW1N/GW2A series) within nextpnr through the Himbaechel architecture framework. It implements device-specific packing, placement, routing, and timing analysis functionalities.

```mermaid
classDiagram
    class HimbaechelAPI {
        <<Interface>>
        +init_database(Arch*)
        +init(Context*)
        +pack()
        +prePlace()
        +postPlace()
        +preRoute()
        +postRoute()
    }

    class GowinImpl {
        -GowinUtils gwu
        -HimbaechelHelpers h
        -IdString chip
        -IdString partno
        +init_database(Arch*)
        +init(Context*)
        +pack()
        +prePlace()
        +postPlace()
        +preRoute()
        +postRoute()
        -adjust_dsp_pin_mapping()
        -place_constrained_hclk_cells()
        -create_passthrough_luts()
    }

    class GowinUtils {
        -Context* ctx
        +init(Context*)
        +get_tile_class()
        +get_pin_funcs()
        +is_simple_io_bel()
        +get_pair_iologic_bel()
        +has_SP32()
        +is_diff_io_supported()
        +is_global_pip()
    }
    
    class GowinPacker {
        -Context* ctx
        -HimbaechelHelpers h
        -GowinUtils gwu
        +pack_iobs()
        +pack_io_regs()
        +pack_i3c()
        +pack_mipi()
        +pack_diff_iobs()
    }

    GowinImpl --|> HimbaechelAPI
    GowinImpl *-- GowinUtils
    GowinPacker *-- GowinUtils
```

**Diagram: Gowin Microarchitecture Class Structure**

Sources: [himbaechel/uarch/gowin/gowin.cc:20-105](himbaechel/uarch/gowin/gowin.cc:20-105), [himbaechel/uarch/gowin/gowin_utils.h:15-188](himbaechel/uarch/gowin/gowin_utils.h:15-188), [himbaechel/uarch/gowin/pack.cc:19-26](himbaechel/uarch/gowin/pack.cc:19-26)

The implementation consists of several key components:

1. `GowinImpl`: Main implementation of the Gowin microarchitecture that inherits from `HimbaechelAPI`
2. `GowinUtils`: Utility functions for Gowin-specific operations and information lookup
3. `GowinPacker`: Handles packing of logic elements for Gowin devices
4. `GowinGlobalRouter`: Manages clock and global signals routing

## 2. Initialization and ChipDB

The Gowin microarchitecture requires device-specific information to operate. This information comes from the ChipDB, which is generated by the `gowin_arch_gen.py` script.

```mermaid
flowchart TD
    subgraph "ChipDB Generation"
        chipdb_py["gowin_arch_gen.py"] --> BBA["BBA Files"]
        apycula["apycula library"] --> chipdb_py
        BBA --> bbasm["bbasm Compiler"]
        bbasm --> chipdb["Binary ChipDB"]
    end

    subgraph "Initialization Flow"
        initdb["init_database()"] --> load["Load ChipDB"]
        load --> settings["Set architecture settings"]
        settings --> constids["Initialize constant IDs"]
        
        init["init()"] --> gwu_init["Initialize GowinUtils"]
        init --> package_info["Set package information"]
        init --> constraint["Process constraints"]
    end

    chipdb --> initdb
```

**Diagram: ChipDB Generation and Initialization**

Sources: [himbaechel/uarch/gowin/gowin.cc:120-161](himbaechel/uarch/gowin/gowin.cc:120-161), [himbaechel/uarch/gowin/gowin_arch_gen.py:1-30](himbaechel/uarch/gowin/gowin_arch_gen.py:1-30)

The ChipDB contains essential information about the FPGA architecture, including:

| Data Type | Description |
|-----------|-------------|
| Tiles | Grid of tiles making up the FPGA |
| Bels | Basic Elements (LUTs, FFs, IOBs, etc.) |
| Wires | Connections between elements |
| Pips | Programmable Interconnect Points |
| Timing | Delay information for timing analysis |
| Extra | Device-specific data (DSP, IO capabilities, etc.) |

The initialization process involves:

1. Loading the appropriate ChipDB based on the device family
2. Setting up package information and constraints
3. Initializing constants and utility objects

## 3. Device Support and Identification

The Gowin microarchitecture supports various Gowin FPGA families and packages.

```mermaid
flowchart LR
    subgraph "Device Identification"
        device_str["Device String
        (e.g., GW1N-9C)"] --> match["match_device()"]
        match --> family["Determine FPGA Family"]
        family --> constraints["Load Device Constraints"]
    end

    subgraph "Families"
        GW1N["GW1N Series"]
        GW1NS["GW1NS Series"]
        GW1NZ["GW1NZ Series"]
        GW2A["GW2A Series"]
    end

    family --> GW1N
    family --> GW1NS
    family --> GW1NZ
    family --> GW2A
```

**Diagram: Device Identification**

Sources: [himbaechel/uarch/gowin/gowin.cc:110-117](himbaechel/uarch/gowin/gowin.cc:110-117), [himbaechel/uarch/gowin/gowin.cc:122-154](himbaechel/uarch/gowin/gowin.cc:122-154)

Device support is implemented through:

1. Device pattern matching in `match_device()`
2. Family-specific ChipDB selection
3. Package and pin information extraction
4. Special handling for different device types (GW1N vs GW2A)

## 4. Resource Representation

The Gowin microarchitecture is structured to handle various resources found in Gowin FPGAs.

### 4.1 BEL Types and Zones

BELs are assigned to specific zones to organize the device's resources.

| BEL Type | Z-Range | Purpose |
|----------|---------|---------|
| LUTs | 0-14 | Lookup tables for implementing logic |
| ALUs | 30-35 | Arithmetic logic units |
| IO | 50-51 | Input/output blocks |
| IOLOGIC | 70-75 | IO Logic blocks (serialization/deserialization) |
| BSRAM | 100 | Block RAM |
| PLL | 275 | Phase-Locked Loops |
| DSP | 509-560 | Digital Signal Processing blocks |
| CLKDIV | 610-623 | Clock divider circuits |

Sources: [himbaechel/uarch/gowin/gowin.h:204-304](himbaechel/uarch/gowin/gowin.h:204-304), [himbaechel/uarch/gowin/gowin_arch_gen.py:30-124](himbaechel/uarch/gowin/gowin_arch_gen.py:30-124)

### 4.2 Special Resources

The Gowin architecture includes special-purpose resources that require dedicated handling:

1. **Clock Network**: Global buffers, clock dividers, and clock routing resources
2. **I/O Interfaces**: Regular IOs, differential IOs, MIPI, and I3C interfaces
3. **DSP Blocks**: Multipliers, adders, and ALUs
4. **Block RAMs**: Memory blocks with various configurations

Sources: [himbaechel/uarch/gowin/gowin.h:10-102](himbaechel/uarch/gowin/gowin.h:10-102)

## 5. Packing Process

The packing phase transforms the logical design into physical elements that can be placed on the device.

```mermaid
flowchart TD
    subgraph "Packing Flow"
        start["gowin_pack()"] --> constraints["Apply constraints"]
        constraints --> iobs["Pack IOBs"]
        iobs --> io_regs["Pack IO registers"]
        iobs --> diff_io["Pack differential IOs"]
        iobs --> i3c["Pack I3C interfaces"]
        iobs --> mipi["Pack MIPI interfaces"]
        io_regs --> clock_resources["Pack clock resources"]
        clock_resources --> brams["Pack BRAMs"]
        brams --> luts["Pack LUTs"]
        luts --> dsp["Pack DSP elements"]
        dsp --> end["Finished Packing"]
    end
```

**Diagram: Packing Process Flow**

Sources: [himbaechel/uarch/gowin/pack.cc:233-234](himbaechel/uarch/gowin/pack.cc:233-234), [himbaechel/uarch/gowin/pack.cc:15-505](himbaechel/uarch/gowin/pack.cc:15-505)

Key packing operations include:

### 5.1 IO Packing

The Gowin architecture supports various IO types that require special handling:

1. **Standard IOs**: Input, output, and bidirectional buffers
2. **Differential IOs**: LVDS/ELVDS interfaces
3. **Special Interfaces**: I3C, MIPI

```mermaid
flowchart LR
    subgraph "IO Packing Process"
        trim["trim_nextpnr_iobs()"] --> locate["bind_io()"]
        locate --> bottom_io["config_bottom_row()"]
        locate --> simple_io["config_simple_io()"]
        locate --> make_nets["make_iob_nets()"]
    end

    subgraph "Specialized IO"
        direction LR
        diff_io["pack_diff_iobs()"]
        i3c_io["pack_i3c()"]
        mipi_io["pack_mipi()"]
    end
```

**Diagram: IO Packing Process**

Sources: [himbaechel/uarch/gowin/pack.cc:183-204](himbaechel/uarch/gowin/pack.cc:183-204), [himbaechel/uarch/gowin/pack.cc:507-534](himbaechel/uarch/gowin/pack.cc:507-534), [himbaechel/uarch/gowin/pack.cc:355-505](himbaechel/uarch/gowin/pack.cc:355-505), [himbaechel/uarch/gowin/pack.cc:314-350](himbaechel/uarch/gowin/pack.cc:314-350)

### 5.2 IOLOGIC Packing

IO Logic (IOLOGIC) elements handle register placement, serialization, and deserialization close to IO pins.

Key IOLOGIC types include:
- Output registers (ODDR, OSER4, OSER8, OSER10, OVIDEO)
- Input registers (IDDR, IDES4, IDES8, IDES10, IVIDEO)

The packing process links these elements to their associated IO pins and configures them accordingly.

Sources: [himbaechel/uarch/gowin/pack.cc:537-586](himbaechel/uarch/gowin/pack.cc:537-586), [himbaechel/uarch/gowin/pack.cc:614-749](himbaechel/uarch/gowin/pack.cc:614-749)

## 6. Placement and Routing

### 6.1 Placement

The placement phase positions the packed elements onto physical BELs on the device.

```mermaid
flowchart TD
    subgraph "Placement Process"
        prePlace["prePlace()"] --> constrained_hclk["place_constrained_hclk_cells()"]
        constrained_hclk --> cell_info["assign_cell_info()"]
        
        postPlace["postPlace()"] --> dsp_pin["adjust_dsp_pin_mapping()"]
        dsp_pin --> passthrough["create_passthrough_luts()"]
    end
```

**Diagram: Placement Process**

Sources: [himbaechel/uarch/gowin/gowin.cc:573-598](himbaechel/uarch/gowin/gowin.cc:573-598)

Special placement considerations:

1. **HCLK Cell Placement**: Clock dividers and related elements are placed to optimize clock network utilization
2. **DSP Pin Mapping**: Adjustment of control signals (CE, CLK, RESET) for DSP blocks
3. **Passthrough LUTs**: Creation of LUTs to optimize routing when needed

### 6.2 HCLK Placement

Gowin devices have special requirements for clock handling. The HCLK placement system manages:

1. Bipartite matching to assign clock resources optimally
2. Global clock routing
3. CLKDIV and CLKDIV2 placement

```mermaid
flowchart TD
    subgraph "HCLK Placement"
        start["place_constrained_hclk_cells()"] --> find_users["Find HCLK users"]
        find_users --> matching1["First bipartite matching (CLKDIV)"]
        matching1 --> matching2["Second bipartite matching (CLKDIV2 & Routing)"]
        matching2 --> apply["Apply placement decisions"]
        apply --> reserve["Reserve routing resources"]
    end
```

**Diagram: HCLK Placement Process**

Sources: [himbaechel/uarch/gowin/gowin.cc:290-570](himbaechel/uarch/gowin/gowin.cc:290-570)

### 6.3 Routing

Routing connects placed elements using the device's interconnect resources.

```mermaid
flowchart TD
    subgraph "Routing Process"
        preRoute["preRoute()"] --> globals["gowin_route_globals()"]
        
        postRoute["postRoute()"] --> verify["Verify connections"]
    end

    subgraph "Global Routing"
        direction LR
        route_globals["GowinGlobalRouter"] --> bfs["backwards_bfs_route()"]
        bfs --> segment["Route segments"]
        segment --> clock_spines["Route clock spines"]
    end
```

**Diagram: Routing Process**

Sources: [himbaechel/uarch/gowin/gowin.cc:600-602](himbaechel/uarch/gowin/gowin.cc:600-602), [himbaechel/uarch/gowin/globals.cc:34-569](himbaechel/uarch/gowin/globals.cc:34-569)

Key routing aspects:

1. **Global Clock Routing**: Special routing for clock networks
2. **Segment Routing**: Long-distance connections via segment resources
3. **PIP Filtering**: Logic to determine which PIPs are available for routing
4. **Special-Purpose Routing**: Handling of DQCE, DCS, and DHCEN connections

## 7. Constraint Handling

The Gowin architecture supports device constraints through CST files and SiP (System-in-Package) constraint handling.

```mermaid
flowchart LR
    subgraph "Constraint System"
        cst_file["CST File"] --> reader["GowinCstReader"]
        reader --> io_loc["IO_LOC constraints"]
        reader --> io_port["IO_PORT constraints"]
        reader --> inserts["INS_LOC constraints"]
        reader --> clock["CLOCK_LOC constraints"]
        reader --> hclk["HCLK constraints"]
        
        sip["SiP Package data"] --> sip_constraints["add_sip_constraints()"]
    end
```

**Diagram: Constraint Handling System**

Sources: [himbaechel/uarch/gowin/cst.cc:17-243](himbaechel/uarch/gowin/cst.cc:17-243)

The constraint system handles:

1. IO pin assignments
2. Clock resource assignments
3. Placement constraints for specific cells
4. Special attributes for IOs and other resources
5. Implicit constraints from SiP packages

## 8. Integration with Himbaechel

The Gowin microarchitecture integrates with the Himbaechel architecture framework through the `HimbaechelAPI` interface.

```mermaid
flowchart TD
    subgraph "Integration Points"
        deviceMatch["GowinArch::match_device()"] --> create["GowinArch::create()"]
        create --> gowinImpl["GowinImpl"]
        
        himbaechel["Himbaechel Architecture"] --> gowinArch["GowinArch"]
        gowinArch --> gowinImpl
    end

    subgraph "API Contract"
        direction LR
        init["init_database()/init()"]
        pack["pack()"]
        place["prePlace()/postPlace()"]
        route["preRoute()/postRoute()"]
    end

    gowinImpl --> init
    gowinImpl --> pack
    gowinImpl --> place
    gowinImpl --> route
```

**Diagram: Integration with Himbaechel Architecture**

Sources: [himbaechel/uarch/gowin/gowin.cc:107-119](himbaechel/uarch/gowin/gowin.cc:107-119)

Key integration aspects:

1. **Device Detection**: The `match_device()` function identifies Gowin devices
2. **API Implementation**: The `GowinImpl` class implements the `HimbaechelAPI` interface
3. **Architecture Registration**: The `GowinArch` class registers the Gowin microarchitecture with the Himbaechel framework
4. **Lifecycle Hooks**: Implementation of standard hooks (init, pack, place, route) for the architecture flow

## 9. Special Features and Optimizations

### 9.1 Bottom Row IO Handling

The bottom row of IOs on Gowin devices requires special configuration based on their usage.

```mermaid
flowchart LR
    subgraph "Bottom Row IO"
        io["IO Cell"] --> check["Is bottom row?"]
        check --> yes["config_bottom_row()"]
        yes --> normal["NORMAL condition"]
        yes --> ddr["DDR condition"]
    end
```

**Diagram: Bottom Row IO Configuration**

Sources: [himbaechel/uarch/gowin/pack.cc:71-100](himbaechel/uarch/gowin/pack.cc:71-100), [himbaechel/uarch/gowin/gowin.h:127-132](himbaechel/uarch/gowin/gowin.h:127-132)

### 9.2 DSP Chain Handling

DSP blocks can be chained together for complex operations. The DSP chain handling includes:

1. Control signal allocation (CE, CLK, RESET)
2. Chain detection and configuration
3. Mapping of DSP pins to physical connections

Sources: [himbaechel/uarch/gowin/gowin.cc:242-287](himbaechel/uarch/gowin/gowin.cc:242-287), [himbaechel/uarch/gowin/gowin_utils.h:82-94](himbaechel/uarch/gowin/gowin_utils.h:82-94)

## Conclusion

The Gowin microarchitecture provides comprehensive support for Gowin FPGAs within the nextpnr framework. Through its integration with the Himbaechel architecture, it implements device-specific packing, placement, and routing algorithms that handle the unique features of Gowin devices, including special IO types, DSP blocks, and clock networks.

---

# Page: MachXO2 Architecture

# MachXO2 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/machxo2/mainwindow.cc](gui/machxo2/mainwindow.cc)
- [machxo2/arch.cc](machxo2/arch.cc)
- [machxo2/arch.h](machxo2/arch.h)
- [machxo2/arch_place.cc](machxo2/arch_place.cc)
- [machxo2/archdefs.h](machxo2/archdefs.h)
- [machxo2/baseconfigs.cc](machxo2/baseconfigs.cc)
- [machxo2/bitstream.cc](machxo2/bitstream.cc)
- [machxo2/cells.cc](machxo2/cells.cc)
- [machxo2/cells.h](machxo2/cells.h)
- [machxo2/constids.inc](machxo2/constids.inc)
- [machxo2/facade_import.py](machxo2/facade_import.py)
- [machxo2/lpf.cc](machxo2/lpf.cc)
- [machxo2/machxo2_available.h.in](machxo2/machxo2_available.h.in)
- [machxo2/main.cc](machxo2/main.cc)
- [machxo2/pack.cc](machxo2/pack.cc)

</details>



This page documents the MachXO2 architecture implementation in nextpnr, which provides support for Lattice MachXO2 and MachXO3 FPGA families. It covers the architecture-specific data structures, algorithms, and features that enable place and route for these devices.

For information about other Lattice architectures supported in nextpnr, see [ECP5 Architecture](#3.1), [iCE40 Architecture](#3.2), and [Nexus Architecture](#3.3).

## Overview

The MachXO2 architecture implementation in nextpnr provides support for Lattice's MachXO2 and MachXO3 FPGA families. These devices are low-cost, non-volatile FPGAs with embedded flash memory that target applications requiring both FPGA functionality and configuration memory.

The implementation is based on the BaseArch template class and follows the architecture API pattern used by other device families in nextpnr. It leverages the Project Trellis database for device information and timing data.

Sources: [machxo2/arch.h:429-431](), [machxo2/arch.cc:36-47]()

## Architecture Components

### Device Structure

MachXO2 devices are organized as a grid of tiles, with each tile containing various elements such as logic cells, I/O cells, embedded memory blocks, and routing resources. The architecture implementation represents this structure using a coordinate system where each location is identified by an (x, y) pair.

```mermaid
graph TD
    subgraph "MachXO2 Device Structure"
        chip["ChipInfoPOD (Device Info)"] --> tiles["Tiles Array"]
        chip --> width["Width"]
        chip --> height["Height"]
        
        tiles --> tile1["Tile (0,0)"]
        tiles --> tile2["Tile (1,0)"]
        tiles --> tileN["Tile (x,y)"]
        
        tile1 --> bels1["BELs"]
        tile1 --> wires1["Wires"]
        tile1 --> pips1["PIPs"]
        
        bels1 --> bel1["BEL (SLICE, IO, etc.)"]
        wires1 --> wire1["Wire"]
        pips1 --> pip1["PIP (Connection)"]
    end
```

Sources: [machxo2/arch.h:174-188](), [machxo2/arch.cc:104-135]()

### Logic Resources

The primary logic resources in MachXO2 devices are:

1. **SLICE** - Contains LUTs, flip-flops, and carry logic
2. **I/O** - Input/output buffers
3. **EBR** - Embedded Block RAM
4. **PLL** - Phase-Locked Loops
5. **DCCA** - Clock distribution components

Each SLICE contains:
- 4 LUTs (Look-Up Tables)
- 4 Flip-Flops
- Carry chain logic
- RAM write port (for distributed RAM implementation)

```mermaid
graph TD
    subgraph "SLICE Structure"
        slice["SLICE"] --> lut0["LUT0 (TRELLIS_COMB)"]
        slice --> lut1["LUT1 (TRELLIS_COMB)"]
        slice --> ff0["FF0 (TRELLIS_FF)"]
        slice --> ff1["FF1 (TRELLIS_FF)"]
        slice --> ramw["RAMW (TRELLIS_RAMW)"]
        
        lut0 --> f0["F (Output)"]
        lut0 --> fco["FCO (Carry Out)"]
        lut0 --> ofx0["OFX (Mux Output)"]
        
        lut1 --> f1["F (Output)"]
        lut1 --> fci["FCI (Carry In)"]
        lut1 --> ofx1["OFX (Mux Output)"]
    end
```

Sources: [machxo2/arch.h:452-473](), [machxo2/cells.cc:28-121]()

### Routing Resources

The routing network consists of:

1. **Wires** - Signal conductors within and between tiles
2. **PIPs (Programmable Interconnect Points)** - Switches that connect wires
3. **Global networks** - Special routing resources for clocks and other high-fanout signals

```mermaid
flowchart LR
    subgraph "Routing Resources"
        wire1["Wire"] --> pip1["PIP"] --> wire2["Wire"]
        wire2 --> pip2["PIP"] --> wire3["Wire"]
        wire3 --> belpin["BEL Pin"]
    end
```

Sources: [machxo2/arch.h:84-110](), [machxo2/arch.cc:256-276](), [machxo2/arch.cc:367-406]()

## Implementation Details

### Core Data Structures

The MachXO2 architecture implementation is built around several key data structures:

1. **Arch** - The main architecture class that inherits from BaseArch
2. **ChipInfoPOD** - Contains device-specific information loaded from the chipdb
3. **TileStatus** - Tracks the state of each tile during placement and routing
4. **LogicTileStatus** - Specialized status tracking for logic tiles (SLICEs)

```mermaid
classDiagram
    class BaseArch {
        +getBels()
        +getWires()
        +getPips()
        +place()
        +route()
    }
    
    class Arch {
        -ChipInfoPOD* chip_info
        -PackageInfoPOD* package_info
        -SpeedGradePOD* speed_grade
        -std::vector~TileStatus~ tile_status
        +place()
        +route()
        +getBelByName()
        +getWireByName()
        +getPipByName()
    }
    
    class TileStatus {
        +std::vector~CellInfo*~ boundcells
        +LogicTileStatus* lts
    }
    
    class LogicTileStatus {
        +SliceStatus slices[4]
        +bool tile_valid
        +bool tile_dirty
        +std::array~CellInfo*~ cells
    }
    
    BaseArch <|-- Arch
    Arch o-- TileStatus
    TileStatus o-- LogicTileStatus
```

Sources: [machxo2/arch.h:429-496](), [machxo2/arch.cc:92-117]()

### Cell Types

The MachXO2 implementation defines several cell types to represent the different elements of the FPGA:

| Cell Type | Description | Corresponding Hardware |
|-----------|-------------|------------------------|
| TRELLIS_COMB | Combinational logic cell | LUT in SLICE |
| TRELLIS_FF | Flip-flop | FF in SLICE |
| TRELLIS_RAMW | RAM write port | RAM write logic in SLICE |
| TRELLIS_IO | I/O buffer | I/O pad |
| DP8KC | Block RAM | Embedded Block RAM |
| EHXPLLJ | PLL | Phase-Locked Loop |
| DCCA | Clock buffer | Clock distribution |

Sources: [machxo2/cells.h:32-47](), [machxo2/cells.cc:28-121]()

### Timing Model

The architecture implements a detailed timing model that accounts for:

1. Cell delays (LUT, FF, RAM, etc.)
2. Routing delays (wire and PIP delays)
3. Setup and hold times for sequential elements

The timing information is loaded from the chipdb and used during placement and routing to ensure timing constraints are met.

```mermaid
flowchart LR
    subgraph "Timing Model"
        cell1["Cell"] --> delay1["Cell Delay"] --> wire1["Wire"]
        wire1 --> delay2["PIP Delay"] --> wire2["Wire"]
        wire2 --> delay3["Cell Delay"] --> cell2["Cell"]
        
        clock["Clock"] --> setup["Setup Time"] --> data["Data Input"]
        data --> hold["Hold Time"] --> clock
    end
```

Sources: [machxo2/arch.cc:630-670](), [machxo2/arch.cc:708-796]()

## Placement and Routing

### Placement

The MachXO2 architecture supports two placement algorithms:

1. **Simulated Annealing (SA)** - A general-purpose placement algorithm
2. **Heap-based Analytical Placement (HeAP)** - A timing-driven placement algorithm

The placement process takes into account:
- Cell-to-BEL type compatibility
- Relative constraints between cells (e.g., carry chains)
- Timing constraints
- Special placement rules for SLICEs

```mermaid
flowchart TD
    subgraph "Placement Process"
        start["Start Placement"] --> choose["Choose Placer (SA or HeAP)"]
        choose --> init["Initialize Placement"]
        init --> place["Place Cells"]
        place --> check["Check Legality"]
        check --> finish["Finish Placement"]
    end
```

Sources: [machxo2/arch.cc:487-517](), [machxo2/arch_place.cc:36-114]()

### Routing

The MachXO2 architecture supports two routing algorithms:

1. **Router1** - A basic maze router
2. **Router2** - An advanced timing-driven router

The routing process includes:
- Global signal routing (clocks, resets)
- Net-by-net routing using available PIPs
- Timing-driven path selection
- LUT input permutation optimization

```mermaid
flowchart TD
    subgraph "Routing Process"
        start["Start Routing"] --> globals["Route Global Signals"]
        globals --> nets["Route Regular Nets"]
        nets --> timing["Timing Analysis"]
        timing --> optimize["Optimize Critical Paths"]
        optimize --> finish["Finish Routing"]
    end
```

Sources: [machxo2/arch.cc:519-543](), [machxo2/arch.h:817-844]()

## Bitstream Generation

After successful placement and routing, the MachXO2 architecture generates a bitstream configuration that can be loaded onto the FPGA. The bitstream generation process:

1. Creates a ChipConfig object representing the configured device
2. Processes all placed cells and their parameters
3. Processes all used PIPs (routing connections)
4. Generates the final bitstream in the required format

```mermaid
flowchart TD
    subgraph "Bitstream Generation"
        start["Start Bitstream Generation"] --> config["Create ChipConfig"]
        config --> cells["Process Placed Cells"]
        cells --> pips["Process Used PIPs"]
        pips --> output["Generate Output File"]
    end
```

Sources: [machxo2/bitstream.cc:52-347](), [machxo2/bitstream.cc:347-543]()

## Device Support

The MachXO2 architecture implementation supports various device variants from both the MachXO2 and MachXO3 families:

### MachXO2 Devices
- LCMXO2-256
- LCMXO2-640
- LCMXO2-1200
- LCMXO2-2000
- LCMXO2-4000
- LCMXO2-7000

### MachXO3 Devices
- LCMXO3-1300
- LCMXO3-2100
- LCMXO3-4300
- LCMXO3-6900
- LCMXO3-9400

Each device variant has different:
- Grid dimensions (width and height)
- Number of logic resources (SLICEs, I/Os, etc.)
- Available packages
- Speed grades

Sources: [machxo2/baseconfigs.cc:6-117](), [machxo2/arch.cc:161-182]()

## Integration with Project Trellis

The MachXO2 architecture implementation relies on Project Trellis for device information and bitstream generation. The integration includes:

1. Loading device data from chipdb files generated by Project Trellis
2. Using Trellis-format wire and PIP naming conventions
3. Generating Trellis-compatible bitstream configurations

```mermaid
flowchart LR
    subgraph "Project Trellis Integration"
        trellis["Project Trellis"] --> chipdb["ChipDB Files"]
        chipdb --> nextpnr["nextpnr-machxo2"]
        nextpnr --> bitstream["Trellis Bitstream"]
    end
```

Sources: [machxo2/facade_import.py:11-23](), [machxo2/bitstream.cc:59-139]()

## Command Line Interface

The MachXO2 architecture provides a command-line interface through the `nextpnr-machxo2` executable. Key command-line options include:

| Option | Description |
|--------|-------------|
| --device | Specify the target device (e.g., LCMXO2-1200HC-4SG32C) |
| --list-devices | List all supported device names |
| --textcfg | Output textual configuration in Trellis format |
| --lpf | Specify LPF pin constraint file(s) |
| --disable-router-lutperm | Disable LUT input permutation during routing |

Sources: [machxo2/main.cc:46-58](), [machxo2/main.cc:70-84]()

## Constraints Support

The MachXO2 architecture supports Lattice's LPF (Lattice Preference File) format for design constraints, including:

1. Pin location constraints
2. I/O standards and attributes
3. Timing constraints
4. System configuration settings

```mermaid
flowchart LR
    subgraph "Constraints Flow"
        lpf["LPF File"] --> parser["LPF Parser"]
        parser --> constraints["Design Constraints"]
        constraints --> placer["Placer"]
        constraints --> router["Router"]
    end
```

Sources: [machxo2/lpf.cc:42-100](), [machxo2/main.cc:87-114]()

## GUI Support

The MachXO2 architecture includes GUI support through the Qt-based nextpnr GUI. The GUI provides:

1. Device visualization
2. Design exploration
3. Interactive placement and routing
4. LPF constraint loading
5. Bitstream generation

Sources: [gui/machxo2/mainwindow.cc:35-47](), [gui/machxo2/mainwindow.cc:57-80]()

## Conclusion

The MachXO2 architecture implementation in nextpnr provides comprehensive support for Lattice MachXO2 and MachXO3 FPGA families. It includes all the necessary components for successful place and route, from device representation to bitstream generation, with support for various placement and routing algorithms, timing analysis, and constraint handling.

---

# Page: Mistral Architecture

# Mistral Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mistral/arch.cc](mistral/arch.cc)
- [mistral/arch.h](mistral/arch.h)
- [mistral/archdefs.cc](mistral/archdefs.cc)
- [mistral/archdefs.h](mistral/archdefs.h)
- [mistral/bitstream.cc](mistral/bitstream.cc)
- [mistral/constids.inc](mistral/constids.inc)
- [mistral/delay.cc](mistral/delay.cc)
- [mistral/globals.cc](mistral/globals.cc)
- [mistral/io.cc](mistral/io.cc)
- [mistral/lab.cc](mistral/lab.cc)
- [mistral/m10k.cc](mistral/m10k.cc)
- [mistral/main.cc](mistral/main.cc)
- [mistral/pack.cc](mistral/pack.cc)
- [mistral/pins.cc](mistral/pins.cc)
- [mistral/qsf.cc](mistral/qsf.cc)

</details>



This document details the Mistral architecture implementation in nextpnr, which provides support for Intel/Altera Cyclone V FPGAs. Mistral implements the architecture API of nextpnr specifically for these devices, enabling the import, packing, placement, routing, and bitstream generation processes for Cyclone V designs.

## 1. Architecture Overview

The Mistral architecture is built on top of a Cyclone V device model from the mistral namespace. It implements the NextPNR Architecture API while providing specific features and representations for Cyclone V FPGAs.

```mermaid
classDiagram
    BaseArch <|-- Arch
    Arch o-- "1" CycloneV : uses
    Arch *-- "many" LABInfo : contains
    Arch *-- "many" BelInfo : contains
    Arch *-- "many" WireInfo : contains
    
    class BaseArch {
        +bool pack()
        +bool place()
        +bool route()
        +getWires()
        +getBels()
        +getPips()
    }
    
    class Arch {
        -CycloneV* cyclonev
        -vector~LABInfo~ labs
        -dict~WireId, WireInfo~ wires
        -vector~vector~BelInfo~~ bels_by_tile
        -vector~BelId~ all_bels
        +bool pack()
        +bool place()
        +bool route()
        +build_bitstream()
    }
    
    class LABInfo {
        +bool is_mlab
        +array~ALMInfo, 10~ alms
        +array~WireId, 3~ clk_wires
        +array~WireId, 3~ ena_wires
        +array~WireId, 2~ aclr_wires
    }
    
    class BelInfo {
        +IdString name
        +IdString type
        +IdString bucket
        +CellInfo* bound
        +int block_index
        +dict~IdString, PinInfo~ pins
    }
    
    class WireInfo {
        +IdString name_override
        +vector~WireId~ wires_downhill
        +vector~WireId~ wires_uphill
        +vector~BelPin~ bel_pins
        +uint64_t flags
    }
```

Sources: [mistral/arch.h:34-578](), [mistral/arch.cc:34-513]()

### 1.1 Key Data Structures

Mistral uses several specialized data structures to represent the architectural elements of Cyclone V FPGAs:

| Data Structure | Purpose |
|----------------|---------|
| `BelId` | Represents a Basic Element (logic, memory, I/O) |
| `WireId` | Represents a wire in the routing network |
| `PipId` | Represents a Programmable Interconnect Point between wires |
| `LABInfo` | Contains information about a Logic Array Block |
| `ALMInfo` | Contains information about an Adaptive Logic Module |
| `BelInfo` | Contains information about a Bel instance |
| `WireInfo` | Contains information about a wire instance |

Sources: [mistral/archdefs.h:76-123](), [mistral/arch.h:40-162]()

## 2. FPGA Resource Implementation

### 2.1 LABs and ALMs

The Cyclone V architecture is based on Logic Array Blocks (LABs) containing Adaptive Logic Modules (ALMs). Each LAB contains 10 ALMs, and each ALM contains combinational logic (LUTs) and sequential logic (flip-flops).

```mermaid
graph TB
    subgraph "LAB/MLAB"
        direction TB
        clk["clk_wires[3]"] --- ena["ena_wires[3]"]
        ena --- aclr["aclr_wires[2]"]
        aclr --- sclr["sclr_wire"]
        sclr --- sload["sload_wire"]
        
        subgraph "ALM0"
            lut0a["lut_bels[0]"]
            lut0b["lut_bels[1]"]
            ff0a["ff_bels[0]"]
            ff0b["ff_bels[1]"]
            ff0c["ff_bels[2]"]
            ff0d["ff_bels[3]"]
        end
        
        subgraph "ALM9"
            lut9a["lut_bels[0]"]
            lut9b["lut_bels[1]"]
            ff9a["ff_bels[0]"]
            ff9b["ff_bels[1]"]
            ff9c["ff_bels[2]"]
            ff9d["ff_bels[3]"]
        end
        
        clk --> ALM0
        clk --> ALM9
        aclr --> ALM0
        aclr --> ALM9
        
        carry["carry_chain"] --> ALM0
        ALM0 --> ALM9
        ALM9 --> carry_out["carry_out"]
    end
```

Sources: [mistral/lab.cc:20-208](), [mistral/arch.h:40-58]()

The Mistral architecture supports various ALM configurations:

1. **Standard LUT mode**: Implements combinational logic using LUTs of different sizes (LUT2 to LUT6)
2. **Arithmetic mode**: Implements arithmetic functions with carry chains
3. **Memory mode**: When LABs are configured as MLABs (Memory LABs)

Each ALM contains two 6-input LUT structures and four flip-flops with flexible connectivity between them. The LABInfo and ALMInfo structures track configuration details and connectivity:

```cpp
struct ALMInfo {
    // Wires for connecting components
    std::array<WireId, 2> comb_out;      // Combinational outputs
    std::array<WireId, 2> sel_clk, sel_ena, sel_aclr, sel_ef;  // Control signal selectors
    std::array<WireId, 4> ff_in, ff_out; // Flip-flop connections
    
    // Pointers to bels
    std::array<BelId, 2> lut_bels;       // LUT bels
    std::array<BelId, 4> ff_bels;        // Flip-flop bels

    // Configuration state
    bool l6_mode = false;                // LUT6 extended mode
    bool carry_mode = false;             // Arithmetic mode
    
    // Control signal routing
    std::array<int, 2> clk_ena_idx, aclr_idx;
    
    // Routing resources tracking
    int unique_input_count = 0;
};
```

Sources: [mistral/arch.h:40-58](), [mistral/lab.cc:32-167]()

### 2.2 Memory Resources

Mistral implements two types of memory resources found in Cyclone V FPGAs:

1. **MLABs (Memory LABs)**: LABs configured as memory elements
   - Created by setting `is_mlab = true` in LABInfo
   - Implemented in the same structures as standard LABs

2. **M10K Blocks**: Dedicated 10Kb memory blocks
   - Distinct BEL type: `id_MISTRAL_M10K`
   - Support various memory configurations
   - Created in `create_m10k()` method

```mermaid
graph TB
    subgraph "Memory Implementation"
        subgraph "MLAB Configuration"
            LAB_is_mlab["LABInfo.is_mlab = true"] --> ALM_MLAB["ALM with MISTRAL_MCOMB bels"]
            ALM_MLAB --> LUTRAM["LUT-based RAM"]
        end
        
        subgraph "M10K Configuration"
            M10K["M10K BEL"] --> RAM["10Kb RAM block"]
            RAM --> addr["address lines (up to 13 bits)"]
            RAM --> data["data lines (1-40 bits)"]
            RAM --> control["clocks and control signals"]
        end
    end
```

Sources: [mistral/m10k.cc:24-53](), [mistral/lab.cc:169-208](), [mistral/pack.cc:385-500](), [mistral/bitstream.cc:122-177]()

### 2.3 I/O Resources

I/O resources provide the interface between the FPGA fabric and external signals. The Mistral architecture supports:

- Input buffers (IB)
- Output buffers (OB)
- Bidirectional buffers (IO)

I/O resources are created in the `create_gpio()` method:

```mermaid
graph LR
    subgraph "I/O Implementation"
        GPIO_PORT["GPIO port"] --> IO_BEL["MISTRAL_IO bel"]
        IO_BEL --> PAD["PAD (external connection)"]
        IO_BEL --> I["I (input to fabric)"]
        IO_BEL --> O["O (output from fabric)"]
        IO_BEL --> OE["OE (output enable)"]
    end
```

Sources: [mistral/io.cc:26-41](), [mistral/io.cc:43-61](), [mistral/pack.cc:254-285](), [mistral/bitstream.cc:88-112]()

### 2.4 Clock and Routing Resources

The Cyclone V FPGA includes specialized routing resources for clock signals and general connectivity.

#### 2.4.1 Clock Resources

Clock resources are implemented through:

- Clock buffers (`MISTRAL_CLKENA` or `MISTRAL_CLKBUF`)
- Global clock networks (created in `create_clkbuf()`)
- Control blocks (created in `create_control()`)

```mermaid
graph TB
    subgraph "Clock Distribution"
        CLK_SRC["Clock Source"] --> CLKBUF["MISTRAL_CLKENA bel"]
        CLKBUF --> GLOBAL["Global Clock Network"]
        GLOBAL --> LAB1["LAB Clock Input"]
        GLOBAL --> LAB2["LAB Clock Input"]
        GLOBAL --> LAB3["LAB Clock Input"]
    end
```

Sources: [mistral/globals.cc:28-43](), [mistral/globals.cc:65-210]()

#### 2.4.2 Routing Resources

The routing resources include various wire types:

| Wire Type | Description |
|-----------|-------------|
| H14 | Horizontal wire spanning 14 columns |
| H6 | Horizontal wire spanning 6 columns |
| H3 | Horizontal wire spanning 3 columns |
| V12 | Vertical wire spanning 12 rows |
| V4 | Vertical wire spanning 4 rows |
| V2 | Vertical wire spanning 2 rows |
| WM | Local wiring mesh |

The routing resources are modeled using `WireId` and `PipId` structures, which internally map to routing nodes (`rnode_t`) from the Cyclone V device model:

```mermaid
graph TB
    subgraph "Routing Network Model"
        WireId["WireId (node: rnode_t)"] --- WireInfo["WireInfo"]
        WireInfo --> Downhill["wires_downhill[]"]
        WireInfo --> Uphill["wires_uphill[]"]
        WireInfo --> BelPins["bel_pins[]"]
        
        PipId["PipId (src, dst: rnode_t)"] --> SrcWire["Source WireId"]
        PipId --> DstWire["Destination WireId"]
    end
```

Sources: [mistral/arch.h:94-162](), [mistral/archdefs.h:92-122](), [mistral/delay.cc:246-291]()

## 3. Design Flow Implementation

### 3.1 Packing

The packing phase combines basic logic elements into device-specific configurations. In Mistral, this includes:

1. Packing constants and inverters into cells
2. Constraining carry chains
3. Packing LUTRAMs
4. Configuring I/O cells
5. Setting up memory blocks

```mermaid
graph TB
    subgraph "Packing Process"
        JSON["JSON Netlist"] --> MistralPacker["MistralPacker"]
        MistralPacker --> init_constants["init_constant_nets()"]
        init_constants --> pack_constants["pack_constants()"]
        pack_constants --> prepare_io["prepare_io()"]
        prepare_io --> pack_io["pack_io()"]
        pack_io --> constrain_carries["constrain_carries()"]
        constrain_carries --> constrain_lutram["constrain_lutram()"]
        constrain_lutram --> setup_m10ks["setup_m10ks()"]
    end
```

Sources: [mistral/pack.cc:26-500](), [mistral/arch.cc:460-436]()

### 3.2 Placement

The placement phase assigns packed cells to physical locations on the FPGA. Mistral supports two placement algorithms:

1. **Heap Placer**: Timing-driven placer with specialized configuration for Mistral 
2. **Simulated Annealing (SA)**: Alternative placement algorithm

During placement, the architecture enforces legality constraints for ALMs and LABs:

```mermaid
graph TB
    subgraph "Placement Process"
        Arch_place["Arch::place()"] --> check_placer["Check placer setting"]
        check_placer --> placer_heap["placer_heap()"]
        check_placer --> placer_sa["placer1()"]
        placer_heap --> check_legality["isBelLocationValid()"]
        placer_sa --> check_legality
        check_legality --> is_alm_legal["is_alm_legal()"]
        check_legality --> check_lab_input_count["check_lab_input_count()"]
        check_legality --> is_lab_ctrlset_legal["is_lab_ctrlset_legal()"]
        check_legality --> check_mlab_groups["check_mlab_groups()"]
    end
```

Sources: [mistral/arch.cc:452-483](), [mistral/arch.cc:185-196](), [mistral/lab.cc:384-551]()

### 3.3 Routing

The routing phase connects placed cells using the available routing resources. Mistral's routing process includes:

1. LAB pre-routing preparation
2. Global signal routing
3. General routing using Router1 or Router2 algorithms

```mermaid
graph TB
    subgraph "Routing Process"
        Arch_route["Arch::route()"] --> lab_pre_route["lab_pre_route()"]
        lab_pre_route --> route_globals["route_globals()"]
        route_globals --> check_router["Check router setting"]
        check_router --> router1["router1()"]
        check_router --> router2["router2()"]
    end
```

Sources: [mistral/arch.cc:485-504](), [mistral/lab.cc:496-501](), [mistral/globals.cc:65-210]()

### 3.4 Bitstream Generation

The bitstream generation phase converts the placed and routed design into a configuration bitstream for the Cyclone V FPGA:

```mermaid
graph TB
    subgraph "Bitstream Generation"
        build_bitstream["build_bitstream()"] --> MistralBitgen["MistralBitgen"]
        MistralBitgen --> options["options()"]
        options --> write_routing["write_routing()"]
        write_routing --> write_cells["write_cells()"]
        write_cells --> write_io_cell["write_io_cell()"]
        write_cells --> write_clkbuf_cell["write_clkbuf_cell()"]
        write_cells --> write_m10k_cell["write_m10k_cell()"]
        write_cells --> write_labs["write_labs()"]
        write_labs --> write_alm["write_alm()"]
        write_labs --> write_ff_routing["write_ff_routing()"]
    end
```

Sources: [mistral/bitstream.cc:20-406](), [mistral/arch.cc:389-404]()

## 4. Integration with nextpnr

### 4.1 Command Line Interface

Mistral provides a command-line interface specific to Cyclone V devices:

```mermaid
graph TB
    subgraph "Command Line Interface"
        MistralCommandHandler["MistralCommandHandler"] --> getArchOptions["getArchOptions()"]
        getArchOptions --> device["--device (Cyclone V device)"]
        getArchOptions --> qsf["--qsf (constraints file)"]
        getArchOptions --> rbf["--rbf (bitstream output)"]
        getArchOptions --> compress_rbf["--compress-rbf (compression)"]
        
        MistralCommandHandler --> createContext["createContext()"]
        MistralCommandHandler --> customAfterLoad["customAfterLoad()"]
        MistralCommandHandler --> customBitstream["customBitstream()"]
    end
```

Sources: [mistral/main.cc:29-99](), [mistral/main.cc:45-54]()

### 4.2 Constraint Handling

Mistral supports Quartus-style constraints through QSF files:

| Constraint Type | Description |
|-----------------|-------------|
| `set_location_assignment` | Assigns a location to a pin or cell |
| `set_instance_assignment` | Configures properties of instances |
| `set_global_assignment` | Sets global project properties |

Sources: [mistral/qsf.cc:28-279](), [mistral/io.cc:56-61]()

### 4.3 Timing Analysis

Mistral includes a detailed timing model for Cyclone V devices:

```mermaid
graph LR
    subgraph "Timing Model Components"
        Cell_Delay["Cell Delays"] --> TimingPortClass["getPortTimingClass()"]
        Cell_Delay --> TimingClockingInfo["getPortClockingInfo()"]
        Cell_Delay --> getCellDelay["getCellDelay()"]
        
        Wire_Delay["Wire Delays"] --> getPipDelay["getPipDelay()"]
        Wire_Delay --> estimateDelay["estimateDelay()"]
        Wire_Delay --> predictDelay["predictDelay()"]
        
        Advanced_Delay["Advanced Timing"] --> getArcDelayOverride["getArcDelayOverride()"]
    end
```

Sources: [mistral/delay.cc:23-408]()

## 5. Conclusion

The Mistral architecture implementation provides comprehensive support for Intel/Altera Cyclone V FPGAs within the nextpnr framework. It handles all aspects of the FPGA design flow, from importing a netlist to generating a configuration bitstream, while implementing the various specialized resources found in these FPGAs.

Sources: [mistral/arch.h:34-578](), [mistral/arch.cc:34-513](), [mistral/lab.cc:20-583](), [mistral/bitstream.cc:20-406]()

---

# Page: GUI System

# GUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/base.qrc](gui/base.qrc)
- [gui/basewindow.cc](gui/basewindow.cc)
- [gui/basewindow.h](gui/basewindow.h)
- [gui/designwidget.cc](gui/designwidget.cc)
- [gui/designwidget.h](gui/designwidget.h)
- [gui/ecp5/mainwindow.cc](gui/ecp5/mainwindow.cc)
- [gui/ecp5/mainwindow.h](gui/ecp5/mainwindow.h)
- [gui/fpgaviewwidget.cc](gui/fpgaviewwidget.cc)
- [gui/fpgaviewwidget.h](gui/fpgaviewwidget.h)
- [gui/generic/mainwindow.cc](gui/generic/mainwindow.cc)
- [gui/generic/mainwindow.h](gui/generic/mainwindow.h)
- [gui/ice40/mainwindow.cc](gui/ice40/mainwindow.cc)
- [gui/ice40/mainwindow.h](gui/ice40/mainwindow.h)
- [gui/quadtree.h](gui/quadtree.h)
- [gui/resources/cross.png](gui/resources/cross.png)
- [gui/resources/save_svg.png](gui/resources/save_svg.png)
- [gui/treemodel.cc](gui/treemodel.cc)
- [gui/treemodel.h](gui/treemodel.h)

</details>



The nextpnr GUI system provides a graphical interface for interacting with FPGA designs, visualizing the physical layout of elements, and manipulating design properties. This document describes the architecture, components, and interaction patterns of the GUI system.

## Overview

The nextpnr GUI is built using Qt and provides an integrated environment for FPGA design, visualization, and analysis. It connects to the core design Context and provides multiple synchronized views into the design.

```mermaid
classDiagram
    class BaseMainWindow {
        -designview: DesignWidget
        -fpgaView: FPGAViewWidget
        -console: PythonTab
        -ctx: Context
        +open_json()
        +save_json()
        +pack()
        +place()
        +route()
    }
    
    class ArchMainWindow {
        +open_constraints()
        +save_bitstream()
    }
    
    class DesignWidget {
        -treeModel[6]: TreeModel
        -propertyEditor: QtTreePropertyBrowser
        +newContext()
        +updateTree()
        +onSelectionChanged()
    }
    
    class FPGAViewWidget {
        -lineShader: LineShader
        -quadTree: PickQuadTree
        +newContext()
        +onSelectedArchItem()
        +pickElement()
    }
    
    class Context {
        +cells
        +nets
        +attrs
        +settings
    }
    
    BaseMainWindow <|-- ArchMainWindow
    BaseMainWindow o-- DesignWidget
    BaseMainWindow o-- FPGAViewWidget
    BaseMainWindow o-- Context
    DesignWidget -- FPGAViewWidget : signals/slots
    FPGAViewWidget -- Context : renders
    DesignWidget -- Context : displays
```

Sources: [gui/basewindow.cc:43-124](), [gui/designwidget.cc:50-248](), [gui/fpgaviewwidget.cc:41-82](), [gui/ice40/mainwindow.cc:37-47]()

## Main Components

### 1. Main Window

The main window serves as the container for all GUI elements and provides the menu structure, toolbars, and status bar. It's implemented in two layers:

- **BaseMainWindow**: Provides common functionality for all architectures
- **Architecture-specific MainWindow**: Extends the base with architecture-specific features (e.g., ice40, ecp5)

The BaseMainWindow sets up the primary UI components:

```mermaid
graph TD
    subgraph "MainWindow Structure"
        MW["BaseMainWindow"] --> Splitter["QSplitter (horizontal)"]
        Splitter --> VSplitter["QSplitter (vertical)"]
        Splitter --> DW["DesignWidget"]
        VSplitter --> CTW["centralTabWidget"]
        VSplitter --> TW["tabWidget"]
        CTW --> FV["FPGAViewWidget (Device tab)"]
        TW --> PT["PythonTab (Console tab)"]
    end
```

Sources: [gui/basewindow.cc:57-89](), [gui/basewindow.cc:142-355](), [gui/ice40/mainwindow.cc:54-76]()

### 2. Design Widget

The Design Widget displays hierarchical tree views of design elements and their properties. It contains:

- Six tree views organized in tabs:
  - **Bels**: Basic logic elements (flip-flops, LUTs, etc.)
  - **Wires**: Connections between elements
  - **Pips**: Programmable interconnect points
  - **Cells**: Logical cells in the design
  - **Nets**: Logical nets connecting cells
  - **Groups**: Groups of related elements
  
- Property editor showing details of selected elements
- Navigation history with forward/backward buttons
- Search functionality

```mermaid
graph TD
    subgraph "DesignWidget Structure"
        DW["DesignWidget"] --> TVs["TabWidget"]
        DW --> PE["PropertyEditor"]
        DW --> SE["SearchEdit"]
        DW --> NB["Navigation Buttons"]
        
        TVs --> BT["Bels Tab"]
        TVs --> WT["Wires Tab"]
        TVs --> PT["Pips Tab"]
        TVs --> CT["Cells Tab"]
        TVs --> NT["Nets Tab"]
        TVs --> GT["Groups Tab"]
        
        BT --> BTM["TreeModel"]
        WT --> WTM["TreeModel"]
        PT --> PTM["TreeModel"]
        CT --> CTM["TreeModel"]
        NT --> NTM["TreeModel"]
        GT --> GTM["TreeModel"]
    end
```

Sources: [gui/designwidget.cc:50-133](), [gui/designwidget.cc:275-365](), [gui/treemodel.h:52-115]()

### 3. FPGA View Widget

The FPGA View Widget provides an OpenGL-based visualization of the FPGA layout. It:

- Renders the physical representation of FPGA elements
- Supports zooming, panning, and element selection
- Highlights selected and hovered elements
- Displays tooltips for hovered elements
- Uses a separate thread for rendering to maintain UI responsiveness

```mermaid
graph TD
    subgraph "FPGAViewWidget Architecture"
        FVW["FPGAViewWidget"] --> LS["LineShader"]
        FVW --> RR["RenderRunner (Thread)"]
        FVW --> RD["RendererData"]
        FVW --> RA["RendererArgs"]
        
        RR --> RL["renderLines()"]
        RL --> QT["QuadTree"]
        
        RD --> BBG["bbGlobal (Bounding Box)"]
        RD --> GSB["gfxByStyle (Render Data)"]
        RD --> QT["QuadTree (for picking)"]
        
        RA --> SD["selectedDecals"]
        RA --> HD["highlightedDecals[8]"]
        RA --> HvD["hoveredDecal"]
    end
```

Sources: [gui/fpgaviewwidget.cc:41-82](), [gui/fpgaviewwidget.cc:254-620](), [gui/fpgaviewwidget.h:224-308]()

### 4. Tree Model

The tree model provides a hierarchical representation of design elements. It supports:

- Lazy loading for efficient handling of large designs
- Search functionality
- Spatial organization of elements by coordinates
- Custom sorting of elements for easier navigation

```mermaid
classDiagram
    class Model {
        -root: Item*
        +loadData()
        +updateElements()
        +search()
    }
    
    class Item {
        -name: QString
        -parent: Item*
        -children: QList<Item*>
        +count()
        +type()
        +id()
    }
    
    class IdStringItem {
        -id_: IdStringList
        -type_: ElementType
    }
    
    class ElementXYRoot {
        -map_: ElementMap
        -managed_lists_: vector<ElementList>
    }
    
    class ElementList {
        -ctx_: Context*
        -map_: ElementMap*
        -managed_: dict<IdStringList, Item*>
        +fetchMore()
    }
    
    Model o-- "1" Item
    Item <|-- IdStringItem
    Item <|-- ElementXYRoot
    Item <|-- ElementList
    ElementXYRoot o-- "*" ElementList
```

Sources: [gui/treemodel.h:52-115](), [gui/treemodel.h:118-133](), [gui/treemodel.h:165-259](), [gui/treemodel.h:266-345]()

## Interaction Patterns

The GUI system is built around several key interaction patterns that coordinate updates between components.

### 1. Element Selection Flow

When a user selects an element in the design tree or clicks on the FPGA view, a series of signals and updates occur:

```mermaid
sequenceDiagram
    participant User
    participant DW as DesignWidget
    participant FVW as FPGAViewWidget
    
    User->>DW: Select element in tree
    DW->>DW: onSelectionChanged()
    DW->>DW: getDecals(type, id)
    DW->>FVW: selected(decals, keep)
    FVW->>FVW: onSelectedArchItem()
    FVW->>FVW: renderLines()
    
    User->>FVW: Click on element
    FVW->>FVW: mousePressEvent()
    FVW->>FVW: pickElement(x, y)
    alt element is BEL
        FVW->>DW: clickedBel(bel, ctrl)
        DW->>DW: onClickedBel(bel, ctrl) 
    else element is Wire
        FVW->>DW: clickedWire(wire, ctrl)
        DW->>DW: onClickedWire(wire, ctrl)
    else element is Pip
        FVW->>DW: clickedPip(pip, ctrl)
        DW->>DW: onClickedPip(pip, ctrl)
    end
    DW->>FVW: selected(decals, keep)
```

Sources: [gui/basewindow.cc:110-118](), [gui/designwidget.cc:579-838](), [gui/fpgaviewwidget.cc:715-752]()

### 2. Rendering and Display

The FPGA view uses a multi-threaded approach to render the FPGA layout efficiently:

```mermaid
sequenceDiagram
    participant UI as UI Thread
    participant RR as RenderRunner Thread
    participant GL as OpenGL

    UI->>UI: User action (select/zoom)
    UI->>RR: pokeRenderer()
    activate RR
    RR->>RR: renderLines()
    RR->>RR: collectDecals()
    RR->>RR: renderArchDecal()
    RR->>RR: populateQuadTree()
    RR->>UI: Update rendererData
    deactivate RR
    
    UI->>UI: paintGL() called by Qt
    UI->>GL: Set matrices
    UI->>GL: Draw grid
    UI->>GL: Draw elements by style
    UI->>GL: Draw highlighted elements
    UI->>GL: Draw selected elements
    UI->>GL: Draw hovered elements
```

Sources: [gui/fpgaviewwidget.cc:297-374](), [gui/fpgaviewwidget.cc:387-621](), [gui/fpgaviewwidget.cc:43-69]()

## Initialization and Data Flow

When a new design is loaded, the data flows through the system as follows:

```mermaid
graph TD
    subgraph "Design Loading"
        LJ["LoadJSON"] --> NC["newContext"]
        NC --> DCM["DesignWidget::newContext"]
        NC --> FCM["FPGAViewWidget::newContext"]
        NC --> PCM["PythonTab::newContext"]
        
        DCM --> LBM["Load BEL Model"]
        DCM --> LWM["Load Wire Model"]
        DCM --> LPM["Load PIP Model"]
        DCM --> LCM["Load Cell Model"]
        DCM --> LNM["Load Net Model"]
        
        FCM --> ZO["zoomOutbound()"]
        
        LBM --> UT["updateTree()"]
        LWM --> UT
        LPM --> UT
        LCM --> UT
        LNM --> UT
    end
```

Sources: [gui/basewindow.cc:364-380](), [gui/designwidget.cc:275-365](), [gui/fpgaviewwidget.cc:82-97]()

## Architecture-Specific Extensions

The GUI system is designed to be extensible for different FPGA architectures. Each architecture has its own MainWindow implementation that extends BaseMainWindow with architecture-specific features:

- **ice40**: Adds support for PCF constraint files and ASC bitstream generation
- **ecp5**: Adds support for LPF constraint files and bitstream configuration
- **generic**: Provides a simplified interface for the generic architecture

This extensibility allows the GUI to present architecture-specific tools and workflows while maintaining a consistent interface.

```mermaid
graph TD
    subgraph "Architecture Extensions"
        BMW["BaseMainWindow"] --> I40MW["ice40::MainWindow"]
        BMW --> E5MW["ecp5::MainWindow"]
        BMW --> GMW["generic::MainWindow"]
        
        I40MW --> PCF["PCF Support"]
        I40MW --> ASC["ASC Bitstream"]
        
        E5MW --> LPF["LPF Support"]
        E5MW --> BSCFG["Bitstream Config"]
    end
```

Sources: [gui/ice40/mainwindow.cc:37-180](), [gui/ecp5/mainwindow.cc:33-164](), [gui/generic/mainwindow.cc:29-52]()

## Implementation Details

### Signal and Slot Connections

The GUI components communicate through Qt's signal and slot mechanism:

```cpp
// Design view to FPGA view
connect(designview, &DesignWidget::selected, fpgaView, &FPGAViewWidget::onSelectedArchItem);
connect(designview, &DesignWidget::highlight, fpgaView, &FPGAViewWidget::onHighlightGroupChanged);
connect(designview, &DesignWidget::hover, fpgaView, &FPGAViewWidget::onHoverItemChanged);

// FPGA view to Design view
connect(fpgaView, &FPGAViewWidget::clickedBel, designview, &DesignWidget::onClickedBel);
connect(fpgaView, &FPGAViewWidget::clickedWire, designview, &DesignWidget::onClickedWire);
connect(fpgaView, &FPGAViewWidget::clickedPip, designview, &DesignWidget::onClickedPip);
```

Sources: [gui/basewindow.cc:110-118]()

### Element Selection and Property Display

When an element is selected, the DesignWidget updates the property editor to show its attributes:

```cpp
void DesignWidget::onSelectionChanged(int num, const QItemSelection &, const QItemSelection &)
{
    // Process selection and get selected element
    // ...
    
    // Update property editor based on element type
    if (type == ElementType::BEL) {
        // Display BEL properties
    } else if (type == ElementType::WIRE) {
        // Display Wire properties
    } else if (type == ElementType::PIP) {
        // Display PIP properties
    } else if (type == ElementType::NET) {
        // Display Net properties
    } else if (type == ElementType::CELL) {
        // Display Cell properties
    }
}
```

Sources: [gui/designwidget.cc:579-838]()

### OpenGL Rendering

The FPGAViewWidget uses OpenGL for rendering through a custom LineShader:

```cpp
void FPGAViewWidget::paintGL()
{
    // Setup OpenGL context
    // ...
    
    // Draw grid and elements
    lineShader_.draw(GraphicElement::STYLE_GRID, colors_.grid, thick1Px, matrix);
    lineShader_.draw(GraphicElement::STYLE_FRAME, colors_.frame, thick11Px, matrix);
    lineShader_.draw(GraphicElement::STYLE_INACTIVE, colors_.inactive, thick11Px, matrix);
    lineShader_.draw(GraphicElement::STYLE_ACTIVE, colors_.active, thick11Px, matrix);
    
    // Draw highlighted items
    for (int i = 0; i < 8; i++) {
        lineShader_.draw(style, colors_.highlight[i], thick11Px, matrix);
    }
    
    lineShader_.draw(GraphicElement::STYLE_SELECTED, colors_.selected, thick11Px, matrix);
    lineShader_.draw(GraphicElement::STYLE_HOVER, colors_.hovered, thick2Px, matrix);
}
```

Sources: [gui/fpgaviewwidget.cc:297-374]()

## Summary

The nextpnr GUI system provides a comprehensive interface for working with FPGA designs. It combines hierarchical tree views for design navigation, an OpenGL-based visual representation of the FPGA, and detailed property inspection capabilities. The system is designed to be extensible, with architecture-specific customizations built on a common foundation.

Key features include:
- Multiple synchronized views of the design
- Detailed property inspection
- Interactive selection and highlighting
- Architecture-specific extensions
- Efficient rendering of complex FPGA layouts

The combination of these features makes nextpnr a powerful tool for FPGA design exploration and development.

---

# Page: Main Window

# Main Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/base.qrc](gui/base.qrc)
- [gui/basewindow.cc](gui/basewindow.cc)
- [gui/basewindow.h](gui/basewindow.h)
- [gui/ecp5/mainwindow.cc](gui/ecp5/mainwindow.cc)
- [gui/ecp5/mainwindow.h](gui/ecp5/mainwindow.h)
- [gui/generic/mainwindow.cc](gui/generic/mainwindow.cc)
- [gui/generic/mainwindow.h](gui/generic/mainwindow.h)
- [gui/ice40/mainwindow.cc](gui/ice40/mainwindow.cc)
- [gui/ice40/mainwindow.h](gui/ice40/mainwindow.h)
- [gui/resources/cross.png](gui/resources/cross.png)
- [gui/resources/save_svg.png](gui/resources/save_svg.png)

</details>



The Main Window is the primary graphical user interface component in nextpnr, providing tools for visualizing and manipulating FPGA designs. This document describes the structure and functionality of the main window implementation, including both the common base functionality and architecture-specific extensions.

For information about the Design Widget that displays the netlist hierarchy, see [Design Widget](#4.2). For details on the FPGA View Widget that renders the physical FPGA layout, see [FPGA View Widget](#4.3).

## Overview

The nextpnr GUI main window provides a unified interface for interacting with FPGA designs across all supported architectures. It consists of a base implementation with core functionality, which is extended by architecture-specific implementations to provide features unique to each FPGA family.

The window is organized into several key areas:
- Main menu and toolbars for design operations
- Design view showing the netlist hierarchy
- FPGA view displaying the physical chip layout
- Python console for scripting and command input
- Status bar displaying progress information

```mermaid
classDiagram
    class BaseMainWindow {
        -std::unique_ptr<Context> ctx
        -TaskManager* task
        -DesignWidget* designview
        -FPGAViewWidget* fpgaView
        -PythonTab* console
        +BaseMainWindow(context, handler, parent)
        +createMenusAndBars()
        +open_json()
        +save_json()
        +pack()
        +place()
        +route()
    }
    
    class MainWindow_ICE40 {
        -QAction* actionLoadPCF
        -QAction* actionSaveAsc
        +new_proj()
        +open_pcf()
        +save_asc()
    }
    
    class MainWindow_ECP5 {
        -QAction* actionLoadLPF
        -QAction* actionSaveConfig
        +new_proj()
        +open_lpf()
        +save_config()
    }
    
    class MainWindow_Generic {
        +new_proj()
    }
    
    BaseMainWindow <|-- MainWindow_ICE40
    BaseMainWindow <|-- MainWindow_ECP5
    BaseMainWindow <|-- MainWindow_Generic
```

Sources: [gui/basewindow.h:44-138](), [gui/ice40/mainwindow.h:27-55](), [gui/ecp5/mainwindow.h:27-51](), [gui/generic/mainwindow.h:27-41]()

## Base Window Architecture

The `BaseMainWindow` class provides the foundation for all architecture-specific main windows. It implements the core UI layout, common actions, and connections between the different GUI components.

### Window Layout

The main window is divided into several key areas:

```mermaid
graph TD
    subgraph "Main Window Components"
        main["MainWindow"] --> menubar["Menu Bar"]
        main --> toolbars["Toolbars"]
        main --> centralWidget["Central Widget"]
        main --> statusBar["Status Bar"]
        
        centralWidget --> splitter_h["Horizontal Splitter"]
        splitter_h --> splitter_v["Vertical Splitter"]
        splitter_h --> designview["Design Widget"]
        
        splitter_v --> centralTabWidget["Central Tab Widget"]
        splitter_v --> tabWidget["Tab Widget"]
        
        centralTabWidget --> fpgaView["FPGA View Widget"]
        centralTabWidget --> otherTabs["Other Tabs (dynamically added)"]
        
        tabWidget --> console["Python Console"]
    end
```

Sources: [gui/basewindow.cc:57-89]()

### Menu and Toolbar Structure

The main window includes several menus and toolbars that provide access to different operations:

1. **File Menu**:
   - New Project
   - Open JSON
   - Save JSON
   - Exit

2. **Design Menu**:
   - Pack
   - Place
   - Route
   - Execute Python

3. **Architecture-specific Menu Items**:
   - Open constraint files (PCF for iCE40, LPF for ECP5)
   - Save bitstream files

4. **Toolbars**:
   - Main Action Bar (file operations, design operations)
   - Worker Control Toolbar (play, pause, stop)
   - Device View Toolbar (zoom, display options)

Sources: [gui/basewindow.cc:141-355]()

## Architecture-Specific Extensions

Each supported FPGA architecture extends the base window with specialized functionality:

### iCE40 Implementation

The iCE40 implementation adds:
- PCF (Physical Constraints File) loading
- ASC (ASCII bitstream) generation
- iCE40-specific chip selection in new project dialog

```mermaid
sequenceDiagram
    participant User
    participant MainWindow_ICE40
    participant Context
    
    User->>MainWindow_ICE40: new_proj()
    MainWindow_ICE40->>User: Select iCE40 variant
    User->>MainWindow_ICE40: Choose variant (LP/HX/UP)
    MainWindow_ICE40->>User: Select package
    User->>MainWindow_ICE40: Choose package
    MainWindow_ICE40->>Context: Create new Context with selected chip
    
    User->>MainWindow_ICE40: open_pcf()
    MainWindow_ICE40->>Context: apply_pcf()
    
    User->>MainWindow_ICE40: save_asc()
    MainWindow_ICE40->>Context: write_asc()
```

Sources: [gui/ice40/mainwindow.cc:37-180]()

### ECP5 Implementation

The ECP5 implementation adds:
- LPF (Lattice Preference File) loading
- Config (bitstream) generation
- ECP5-specific chip selection in new project dialog

Sources: [gui/ecp5/mainwindow.cc:33-164]()

### Generic Implementation

Used for architectures without specific requirements, providing minimal functionality.

Sources: [gui/generic/mainwindow.cc:29-51]()

## Main Window Components

### Task Management

The Main Window includes a task management system that handles long-running operations like packing, placing, and routing. This system provides control over these operations through play, pause, and stop actions.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Running: Start Task (pack/place/route)
    Running --> Paused: Pause
    Paused --> Running: Continue
    Running --> Idle: Task Completed
    Running --> Idle: Task Canceled
    Paused --> Idle: Cancel Task
```

Sources: [gui/basewindow.cc:92-99](), [gui/basewindow.cc:198-215](), [gui/basewindow.cc:487-505]()

### Signal Connections

The Main Window establishes numerous signal/slot connections between different components:

1. **Context Change Propagation**:
   - When a new design context is loaded, it's propagated to all components

2. **Design-to-FPGA View Connections**:
   - Selected items in the design view are highlighted in the FPGA view
   - Clicked items in the FPGA view are selected in the design view

3. **Task Management**:
   - Task status is reflected in UI state and logs

Sources: [gui/basewindow.cc:92-121]()

## Main Window Actions

### Design Workflow

The Main Window facilitates the typical FPGA design workflow:

```mermaid
graph LR
    subgraph "Design Flow Actions"
        loadJSON["Load JSON\n(actionLoadJSON)"] --> loadConstraints["Load Constraints\n(actionLoadPCF/LPF)"]
        loadConstraints --> pack["Pack\n(actionPack)"]
        pack --> place["Place\n(actionPlace)"]
        place --> route["Route\n(actionRoute)"]
        route --> saveBitstream["Save Bitstream\n(actionSaveAsc/Config)"]
    end
```

Sources: [gui/basewindow.cc:365-393](), [gui/basewindow.cc:453-485](), [gui/ice40/mainwindow.cc:148-165](), [gui/ecp5/mainwindow.cc:125-149]()

### View Controls

The Main Window provides various controls for adjusting the FPGA view display:

- Zoom in/out
- Zoom to selected element
- Zoom to outbound (show entire chip)
- Toggle display of BELs, wires, PIPs, and groups
- Take screenshots and record movies
- Save SVG view

Sources: [gui/basewindow.cc:217-277](), [gui/basewindow.cc:358-362](), [gui/basewindow.cc:395-450]()

### UI State Management

The Main Window manages the enabled/disabled state of actions based on the current design state:

- After loading a JSON, packing becomes available
- After packing, placement becomes available
- After placement, routing becomes available
- After routing, bitstream generation becomes available

Sources: [gui/basewindow.cc:509-534](), [gui/ice40/mainwindow.cc:168-179](), [gui/ecp5/mainwindow.cc:152-164]()

## Architecture-Specific Actions

Each architecture implementation adds specific actions related to its unique requirements:

| Architecture | Constraint Files | Bitstream Generation | Chip Types |
|--------------|------------------|---------------------|------------|
| iCE40        | PCF files        | ASC format          | LP/HX/UP variants |
| ECP5         | LPF files        | Config format       | LFE5U/LFE5UM/LFE5UM5G variants |
| Generic      | None             | None                | N/A |

Sources: [gui/ice40/mainwindow.cc:52-75](), [gui/ecp5/mainwindow.cc:54-76]()

## Implementation Details

### Resource Initialization

The Main Window initializes resources for icons and other UI elements:

```
Q_INIT_RESOURCE(base);     // Common resources
Q_INIT_RESOURCE(nextpnr);  // Architecture-specific resources
```

Sources: [gui/basewindow.cc:40-47](), [gui/ice40/mainwindow.cc:33-40](), [gui/ecp5/mainwindow.cc:29-36]()

### Context Change Handling

When a new context is created or loaded, the Main Window updates its title and propagates the change to all components:

```
Q_EMIT contextChanged(ctx.get());
```

Sources: [gui/basewindow.cc:101-104](), [gui/ice40/mainwindow.cc:142-145](), [gui/ecp5/mainwindow.cc:48-52]()

## Conclusion

The Main Window in nextpnr provides a flexible and extensible interface for working with FPGA designs across multiple architectures. Its architecture-specific extensions allow it to adapt to the unique requirements of different FPGA families while maintaining a consistent user experience.

---

# Page: Design Widget

# Design Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/designwidget.cc](gui/designwidget.cc)
- [gui/designwidget.h](gui/designwidget.h)
- [gui/fpgaviewwidget.cc](gui/fpgaviewwidget.cc)
- [gui/fpgaviewwidget.h](gui/fpgaviewwidget.h)
- [gui/quadtree.h](gui/quadtree.h)
- [gui/treemodel.cc](gui/treemodel.cc)
- [gui/treemodel.h](gui/treemodel.h)

</details>



The Design Widget is a critical component in nextpnr's GUI system that presents a hierarchical view of the FPGA design elements, allowing users to browse, search, and inspect BELs, wires, PIPs, cells, nets and groups. It serves as the primary interface for navigating the design structure and examining properties of design elements. For information about the visual representation of the FPGA layout, see [FPGA View Widget](#4.3).

## Component Overview

The Design Widget consists of a tabbed interface with multiple tree views, a search functionality, navigation history controls, and a property editor panel. It communicates with other GUI components, particularly the FPGA View Widget, to provide synchronized visualization and selection.

```mermaid
graph TD
    subgraph "Design Widget Structure"
        DW["DesignWidget"] --> Tabs["Tab Widget"]
        DW --> Search["Search Box"]
        DW --> NavHistory["Navigation History"]
        DW --> PropEditor["Property Editor"]
        
        Tabs --> BelTree["Bel Tree"]
        Tabs --> WireTree["Wire Tree"] 
        Tabs --> PipTree["Pip Tree"]
        Tabs --> CellTree["Cell Tree"]
        Tabs --> NetTree["Net Tree"]
        Tabs --> GroupTree["Group Tree"]
    end
    
    subgraph "External Components"
        Context["Context"]
        FPGAVW["FPGAViewWidget"]
    end
    
    Context -->|"Provides data"| DW
    DW -->|"selected(decals, keep)"| FPGAVW
    DW -->|"highlight(decals, group)"| FPGAVW
    DW -->|"hover(decal)"| FPGAVW
    FPGAVW -->|"clickedBel(id, keep)"| DW
    FPGAVW -->|"clickedWire(id, keep)"| DW
    FPGAVW -->|"clickedPip(id, keep)"| DW
```

Sources: [gui/designwidget.h:52-134](), [gui/designwidget.cc:50-249]()

## Class Structure

The Design Widget system consists of several interconnected classes:

```mermaid
classDiagram
    class DesignWidget {
        -Context* ctx
        -QTabWidget* tabWidget
        -TreeView* treeView[6]
        -TreeModel::Model* treeModel[6]
        -QtTreePropertyBrowser* propertyEditor
        -QLineEdit* searchEdit
        -history management
        -highlighting system
        +newContext(Context*)
        +updateTree()
        +onClickedBel/Wire/Pip()
    }
    
    class TreeView {
        +mouseMoveEvent()
        +leaveEvent()
        +hoverIndexChanged signal
    }
    
    class TreeModel::Model {
        -Item* root_
        +loadData()
        +updateElements()
        +nodeFromIndex()
        +indexFromNode()
        +nodeForId()
    }
    
    class TreeModel::Item {
        #QString name_
        #Item* parent_
        #QList<Item*> children_
        +id()
        +type()
        +canFetchMore()
        +fetchMore()
    }
    
    class TreeModel::IdStringItem {
        -IdStringList id_
        -ElementType type_
    }
    
    class TreeModel::ElementXYRoot~ElementT~ {
        -Context* ctx_
        -ElementMap map_
    }
    
    DesignWidget *-- "6" TreeView
    DesignWidget *-- "6" TreeModel::Model
    TreeModel::Model *-- TreeModel::Item
    TreeModel::Item <|-- TreeModel::IdStringItem
    TreeModel::Item <|-- TreeModel::ElementXYRoot
```

Sources: [gui/designwidget.h:36-134](), [gui/treemodel.h:30-387]()

## Tabbed Interface

The Design Widget organizes FPGA design elements into six tabs, each displaying a different category:

| Tab | Contents | Tree Structure |
|-----|----------|----------------|
| Bels | Basic logic elements | Organized by X/Y coordinates |
| Wires | Interconnection wires | Organized by X/Y coordinates |
| Pips | Programmable interconnect points | Organized by X/Y coordinates |
| Cells | Logical cells in the design | Flat list |
| Nets | Signal networks connecting cells | Flat list |
| Groups | Groups of related elements | Flat list |

Each tab uses a custom `TreeView` that extends `QTreeView` with hover capabilities, and a `TreeModel::Model` that represents the hierarchical data structure.

Sources: [gui/designwidget.cc:54-70](), [gui/designwidget.cc:275-366]()

## Tree Models and Lazy Loading

The Design Widget employs a sophisticated tree model system that efficiently handles large FPGA designs through lazy loading. This means that only the visible parts of the tree are loaded into memory, with additional elements loaded on demand as the user expands nodes.

The trees for BELs, wires, and PIPs are organized hierarchically by X and Y coordinates using `ElementXYRoot` and `ElementList` classes. Cells and nets are displayed as flat lists using the `IdList` class.

```mermaid
graph TD
    subgraph "BEL/Wire/PIP Tree Structure"
        Root["ElementXYRoot"] --> X1["X0"]
        Root --> X2["X1"]
        Root --> X3["..."]
        
        X1 --> Y1["Y0 (ElementList)"]
        X1 --> Y2["Y1 (ElementList)"]
        
        Y1 --> Elem1["Element (IdStringItem)"]
        Y1 --> Elem2["Element (IdStringItem)"]
    end
    
    subgraph "Cell/Net Tree Structure"
        IdRoot["IdList"] --> Cell1["Cell (IdStringItem)"]
        IdRoot --> Cell2["Cell (IdStringItem)"]
        IdRoot --> Cell3["Cell (IdStringItem)"]
    end
```

Sources: [gui/treemodel.h:118-345](), [gui/treemodel.cc:29-138](), [gui/designwidget.cc:289-366]()

## Property Editor

When an element is selected in any of the tree views, the Design Widget displays its properties in a property editor panel. The properties shown depend on the type of element:

1. **BEL Properties**: Name, type, availability, bound cell, conflicting cell, attributes, ports
2. **Wire Properties**: Name, type, availability, bound net, conflicting wire/net, attributes, delay, connected BEL pins, upstream/downstream PIPs
3. **PIP Properties**: Name, type, availability, bound net, conflicting wire/net, source/destination wires, attributes, delay
4. **Cell Properties**: Name, type, BEL assignment, BEL strength, ports, attributes, parameters
5. **Net Properties**: Name, driver cell/port, users, attributes, wires

Properties that reference other design elements (e.g., a cell's BEL or a wire's net) are clickable, allowing quick navigation between related elements.

Sources: [gui/designwidget.cc:401-838]()

## Navigation History

The Design Widget maintains a history of selected elements, allowing users to navigate backward and forward through their selection history. The navigation controls include:

- First: Jump to the first item in history
- Previous: Go to the previous item
- Next: Go to the next item
- Last: Jump to the last item in history
- Clear: Clear the navigation history

This feature helps users keep track of their path through the design exploration and quickly return to previously viewed elements.

Sources: [gui/designwidget.cc:91-175](), [gui/designwidget.cc:253-273]()

## Selection and Highlighting

The Design Widget supports several interaction modes:

1. **Selection**: When an element is selected in a tree view, it is highlighted in the FPGA View Widget
2. **Multi-selection**: Using Ctrl-click, multiple elements can be selected together
3. **Highlighting**: Elements can be assigned to up to 8 different highlight groups with distinct colors
4. **Hovering**: Hovering over an element in the tree shows a tooltip with basic information

The highlighting system is particularly useful for tracking related elements across the design, such as all wires in a net or all cells of a particular type.

```mermaid
sequenceDiagram
    participant User
    participant DW as "DesignWidget"
    participant Tree as "TreeView"
    participant FPGAVW as "FPGAViewWidget"
    
    User->>Tree: Select element
    Tree->>DW: selectionChanged()
    DW->>DW: getDecals(type, id)
    DW->>FPGAVW: selected(decals, keep)
    DW->>DW: addToHistory()
    DW->>DW: displayProperties()
    
    User->>Tree: Right-click element
    Tree->>DW: prepareMenuTree()
    User->>DW: Select highlight group
    DW->>DW: updateHighlightGroup()
    DW->>FPGAVW: highlight(decals, group)
```

Sources: [gui/designwidget.cc:578-597](), [gui/designwidget.cc:884-904]()

## Search Functionality

The Design Widget includes a search box that allows users to find elements by name. The search is performed within the currently active tab. When a search term is entered:

1. The tree model searches for items containing the search text
2. Matching items are collected in a list
3. The user can navigate through the search results
4. Selected results are automatically expanded and scrolled into view

The search functionality makes it easy to locate specific elements in large designs.

Sources: [gui/designwidget.cc:85-89](), [gui/treemodel.cc:237-248]()

## Integration with FPGA View Widget

The Design Widget and FPGA View Widget are tightly integrated through a bidirectional communication system:

1. When an element is selected in the Design Widget, it emits a `selected` signal with a list of DecalXY objects
2. The FPGA View Widget receives this signal and highlights the corresponding graphical elements
3. When an element is clicked in the FPGA View Widget, it calls methods like `onClickedBel` on the Design Widget
4. The Design Widget then selects the corresponding element in its tree view and displays its properties

This bidirectional communication ensures that the two views stay synchronized, providing a coherent user experience.

Sources: [gui/designwidget.cc:511-577](), [gui/fpgaviewwidget.cc:641-674]()

## Initialization and Context Management

The Design Widget is initialized with a `Context` object that contains all the design data:

1. The `newContext` method populates the tree models with data from the Context
2. BELs, wires, and PIPs are organized by X/Y coordinates
3. Cells and nets are displayed as flat lists
4. The `updateTree` method refreshes the trees when the design changes

This allows the Design Widget to reflect the current state of the design at all times.

Sources: [gui/designwidget.cc:275-400]()

## Implementation Details

The Design Widget is implemented using Qt's Model/View architecture:

- Uses custom `TreeView` derived from `QTreeView`
- Custom `TreeModel::Model` derived from `QAbstractItemModel`
- `QtTreePropertyBrowser` for the property editor
- Qt signals and slots for communication between components

The implementation makes extensive use of lazy loading and efficient data structures to handle large FPGA designs.

Sources: [gui/designwidget.cc:1-250](), [gui/treemodel.h:30-387]()

---

# Page: FPGA View Widget

# FPGA View Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/designwidget.cc](gui/designwidget.cc)
- [gui/designwidget.h](gui/designwidget.h)
- [gui/fpgaviewwidget.cc](gui/fpgaviewwidget.cc)
- [gui/fpgaviewwidget.h](gui/fpgaviewwidget.h)
- [gui/quadtree.h](gui/quadtree.h)
- [gui/treemodel.cc](gui/treemodel.cc)
- [gui/treemodel.h](gui/treemodel.h)

</details>



The FPGA View Widget is a graphical component responsible for rendering and providing interaction with the physical FPGA layout in nextpnr. It allows users to visualize and interact with FPGA elements such as BELs (Basic Elements), wires, PIPs (Programmable Interconnect Points), and groups. This document explains the architecture, implementation, and functionality of the FPGAViewWidget class.

For information about the broader GUI system, see [GUI System](#4), and for details about the related Design Widget, see [Design Widget](#4.2).

## Architecture and Position in the System

The FPGA View Widget is integrated into the GUI system of nextpnr and works closely with the Design Widget to provide a comprehensive visualization and interaction interface.

### Component Relationships

```mermaid
classDiagram
    class BaseMainWindow {
        -DesignWidget designview
        -FPGAViewWidget fpgaView
    }
    
    class DesignWidget {
        +onClickedBel(BelId, bool)
        +onClickedWire(WireId, bool)
        +onClickedPip(PipId, bool)
        +selected(vector~DecalXY~, bool)
        +highlight(vector~DecalXY~, int)
    }
    
    class FPGAViewWidget {
        +newContext(Context*)
        +onSelectedArchItem(vector~DecalXY~, bool)
        +onHighlightGroupChanged(vector~DecalXY~, int)
        +clickedBel(BelId, bool)
        +clickedWire(WireId, bool)
        +clickedPip(PipId, bool)
    }
    
    class Context {
        +getBelDecal(BelId)
        +getWireDecal(WireId)
        +getPipDecal(PipId)
        +getDecalGraphics(DecalId)
    }
    
    BaseMainWindow --> DesignWidget : contains
    BaseMainWindow --> FPGAViewWidget : contains
    DesignWidget -- FPGAViewWidget : bi-directional signals
    FPGAViewWidget --> Context : renders data from
    DesignWidget --> Context : gets data from
```

Sources: [gui/fpgaviewwidget.h:87-124](), [gui/designwidget.h:53-134]()

## Core Components of FPGAViewWidget

The FPGA View Widget consists of several key components that work together to provide its functionality:

### Class Structure

```mermaid
classDiagram
    class FPGAViewWidget {
        -Context* ctx_
        -LineShader lineShader_
        -QMatrix4x4 viewMove_
        -float zoom_
        -RendererArgs* rendererArgs_
        -RendererData* rendererData_
        -PeriodicRunner* renderRunner_
        -bool displayBel_, displayWire_, displayPip_, displayGroup_
        +newContext(Context*)
        +onSelectedArchItem(vector~DecalXY~, bool)
        +onHighlightGroupChanged(vector~DecalXY~, int)
        +pickElement(float, float)
        +renderLines()
    }
    
    class PickedElement {
        -ElementType type
        -BelId bel
        -WireId wire
        -PipId pip
        -GroupId group
        -float x, y
        +distance(Context*, float, float)
        +decal(Context*)
    }
    
    class RendererData {
        -LineShaderData gfxGrid
        -LineShaderData gfxByStyle[]
        -LineShaderData gfxSelected
        -LineShaderData gfxHovered
        -LineShaderData gfxHighlighted[]
        -PickQuadTree::BoundingBox bbGlobal
        -PickQuadTree* qt
    }
    
    class RendererArgs {
        -vector~DecalXY~ selectedDecals
        -vector~DecalXY~ highlightedDecals[]
        -DecalXY hoveredDecal
        -bool changed
        -bool gridChanged
        -bool zoomOutbound
        -string hintText
    }
    
    class PeriodicRunner {
        -QMutex mutex_
        -QWaitCondition condition_
        -function~void()~ target_
        -QTimer timer_
        +run()
        +poke()
    }
    
    class QuadTree {
        -QuadTreeNode root_
        +insert(BoundingBox, ElementT)
        +get(CoordinateT, CoordinateT)
    }
    
    FPGAViewWidget *-- PickedElement : uses for element selection
    FPGAViewWidget *-- RendererData : maintains rendering data
    FPGAViewWidget *-- RendererArgs : maintains rendering arguments
    FPGAViewWidget *-- PeriodicRunner : runs rendering thread
    RendererData *-- QuadTree : uses for element picking
```

Sources: [gui/fpgaviewwidget.h:87-309](), [gui/fpgaviewwidget.cc:41-80]()

## Rendering System

The FPGAViewWidget implements a custom OpenGL-based rendering system to visualize the FPGA layout efficiently.

### Rendering Process

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Render as "Renderer Thread"
    participant GL as "OpenGL Context"
    participant Context as "Context (FPGA Data)"
    
    Main->>Render: Start PeriodicRunner
    
    loop Every paint cycle
        Main->>GL: paintGL()
        GL->>GL: Clear buffers
        GL->>GL: Apply transformation
        GL->>GL: Draw grid
        GL->>GL: Draw architecture elements
        GL->>GL: Draw highlighted elements
        GL->>GL: Draw selected elements
        GL->>GL: Draw hovered elements
    end
    
    loop Every render update
        Render->>Context: Lock mutex
        Render->>Context: Get BEL/Wire/Pip data
        Context-->>Render: Provide decals
        Render->>Render: Render decals to LineShaderData
        Render->>Render: Update QuadTree for picking
        Render->>Main: Signal buffer update
    end
    
    Main->>GL: Mouse event
    Main->>Render: Update selection/hover state
    Render->>Main: Update rendering buffers
```

Sources: [gui/fpgaviewwidget.cc:297-374](), [gui/fpgaviewwidget.cc:387-621]()

The rendering system uses two main threads:
1. The main UI thread that handles OpenGL drawing and user interactions
2. A background renderer thread that prepares data for visualization

### Key Rendering Components:

1. **LineShader**: Handles drawing of lines and shapes using OpenGL.
2. **RendererData**: Contains all graphical data to be rendered.
3. **RendererArgs**: Contains parameters that control what and how to render.

Sources: [gui/fpgaviewwidget.h:241-292](), [gui/fpgaviewwidget.cc:104-113]()

## Element Visualization

The FPGA View Widget visualizes different types of FPGA elements, each with its own representation:

| Element Type | Description | Rendering |
|--------------|-------------|-----------|
| BEL | Basic Element Logic | Rendered as boxes or other shapes depending on architecture |
| Wire | Connection between elements | Rendered as lines |
| PIP | Programmable Interconnect Point | Rendered as arrows or connection points |
| Group | Logical grouping of elements | Rendered as outlined regions |

Elements can be displayed in different styles:
- Normal (inactive/active)
- Selected (when clicked by user)
- Highlighted (up to 8 different highlight groups)
- Hovered (when mouse is over an element)

Sources: [gui/fpgaviewwidget.cc:213-225](), [gui/fpgaviewwidget.cc:227-244]()

## Element Picking System

The widget uses a sophisticated picking system to detect which FPGA element the user has clicked on or hovered over.

### Picking Process

```mermaid
flowchart TD
    mouseEvent["Mouse Event\n(x,y coordinates)"] --> worldCoords["Convert to World Coordinates\nmouseToWorldCoordinates()"]
    worldCoords --> pickElement["pickElement(worldx, worldy)"]
    pickElement --> queryQuadTree["Query QuadTree\nfor elements at position"]
    queryQuadTree --> calculateDistance["Calculate distance to each element\nPickedElement::distance()"]
    calculateDistance --> findClosest["Find closest element"]
    findClosest --> handleElement["Handle selected element\n(click, highlight, etc.)"]
    
    subgraph "QuadTree Structure"
        root["Root Node"] --> nw["Northwest"]
        root --> ne["Northeast"]
        root --> sw["Southwest"] 
        root --> se["Southeast"]
        nw --> elementsNW["Elements"]
        ne --> elementsNE["Elements"]
        sw --> elementsSW["Elements"]
        se --> elementsSE["Elements"]
    end
```

Sources: [gui/fpgaviewwidget.cc:675-713](), [gui/fpgaviewwidget.cc:115-183](), [gui/quadtree.h:25-418]()

The picking system uses a QuadTree spatial data structure to efficiently find elements at a given position. This enables fast element selection even with complex FPGA layouts containing thousands of elements.

## Interaction Model

The FPGAViewWidget provides several ways for users to interact with the FPGA layout:

### Mouse Interactions

| Interaction | Action |
|-------------|--------|
| Left Click | Select an element |
| Left Click + Ctrl | Add to current selection |
| Left Click + Shift + Drag | Pan the view |
| Right Click/Middle Click + Drag | Pan the view |
| Mouse Wheel | Zoom in/out |
| Mouse Hover | Display tooltip with element information |

Sources: [gui/fpgaviewwidget.cc:715-822](), [gui/fpgaviewwidget.cc:865-911]()

### Element Selection and Highlighting

When an element is selected:
1. The element is highlighted in the FPGA view
2. A signal is emitted to notify other components (like DesignWidget)
3. Details about the element can be displayed in property panels

The widget supports up to 8 different highlight groups, allowing users to visually separate different sets of elements.

Sources: [gui/fpgaviewwidget.cc:641-671](), [gui/fpgaviewwidget.cc:579-611]()

## Integration with Design Widget

The FPGA View Widget and Design Widget are tightly integrated to provide a comprehensive interface for FPGA design exploration:

```mermaid
sequenceDiagram
    participant User
    participant DW as "DesignWidget"
    participant FV as "FPGAViewWidget"
    
    User->>DW: Select element in tree
    DW->>FV: onSelectedArchItem(decals, keep)
    FV->>FV: Update selected elements
    
    User->>FV: Click on FPGA element
    FV->>FV: pickElement()
    FV->>DW: clickedBel/Wire/Pip signal
    DW->>DW: Select corresponding tree item
    DW->>DW: Update property panel
```

Sources: [gui/designwidget.cc:512-577](), [gui/fpgaviewwidget.cc:641-653]()

Key interaction points:
1. **Selection Synchronization**: When an element is selected in either widget, the corresponding view is updated in the other widget.
2. **Highlighting**: The Design Widget can request the FPGA View Widget to highlight specific elements.
3. **Detailed Information**: When a user hovers over an element in the FPGA View, tooltip information is displayed.

## Implementation Details

### Coordinate Systems and Transformations

The widget handles multiple coordinate systems:
- Screen coordinates (pixels)
- OpenGL view coordinates
- FPGA world coordinates

Transformations between these coordinate systems are handled by methods like:
- `mouseToWorldCoordinates()`: Converts screen coordinates to world coordinates
- `mouseToWorldDimensions()`: Converts screen dimensions to world dimensions

Sources: [gui/fpgaviewwidget.cc:826-861]()

### Memory Management

The FPGAViewWidget uses smart pointers and RAII (Resource Acquisition Is Initialization) principles to manage memory:
- `std::unique_ptr` for owned objects
- Mutexes to protect shared data across threads
- Qt's parent-child relationship for Qt objects

Sources: [gui/fpgaviewwidget.h:241-292](), [gui/fpgaviewwidget.cc:41-80]()

### Movie Recording Capability

The widget supports recording a sequence of PNG images, which can be useful for documenting designs or creating animations:

- `movieStart()`: Begin recording frames
- `movieStop()`: End recording
- Options for frame skipping and avoiding duplicate frames

Sources: [gui/fpgaviewwidget.cc:623-639]()

## Customization Options

The FPGA View Widget provides several options for customizing the visualization:

1. **Element Filtering**: Users can show/hide specific types of elements (BELs, wires, PIPs, groups)
2. **Zooming**: Multiple zoom options (zoom in, zoom out, zoom to selection, zoom to fit all)
3. **Coloring**: Different elements use different colors for better visual distinction

Sources: [gui/fpgaviewwidget.cc:378-384](), [gui/fpgaviewwidget.cc:113-137]()

## Conclusion

The FPGA View Widget is a critical component of the nextpnr GUI system, providing an interactive visualization of the physical FPGA layout. Through efficient rendering techniques and intuitive interaction mechanisms, it enables users to explore and understand their FPGA designs visually, complementing the hierarchical view provided by the Design Widget.

The combination of OpenGL-based rendering, efficient spatial data structures for element picking, and tight integration with other GUI components results in a powerful visualization tool for FPGA design exploration.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/build_common.sh](.github/ci/build_common.sh)
- [.github/ci/build_ecp5.sh](.github/ci/build_ecp5.sh)
- [.github/ci/build_generic.sh](.github/ci/build_generic.sh)
- [.github/ci/build_ice40.sh](.github/ci/build_ice40.sh)
- [.github/ci/build_machxo2.sh](.github/ci/build_machxo2.sh)
- [.github/ci/build_mistral.sh](.github/ci/build_mistral.sh)
- [.github/ci/build_nexus.sh](.github/ci/build_nexus.sh)
- [.github/ci/build_rust.sh](.github/ci/build_rust.sh)
- [.github/workflows/arch_ci.yml](.github/workflows/arch_ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BBAsm.cmake](cmake/BBAsm.cmake)
- [docs/nexus.md](docs/nexus.md)
- [ecp5/CMakeLists.txt](ecp5/CMakeLists.txt)
- [himbaechel/CMakeLists.txt](himbaechel/CMakeLists.txt)
- [himbaechel/uarch/example/CMakeLists.txt](himbaechel/uarch/example/CMakeLists.txt)
- [himbaechel/uarch/gowin/CMakeLists.txt](himbaechel/uarch/gowin/CMakeLists.txt)
- [himbaechel/uarch/ng-ultra/CMakeLists.txt](himbaechel/uarch/ng-ultra/CMakeLists.txt)
- [himbaechel/uarch/xilinx/CMakeLists.txt](himbaechel/uarch/xilinx/CMakeLists.txt)
- [ice40/CMakeLists.txt](ice40/CMakeLists.txt)
- [ice40/smoketest/attosoc/smoketest.sh](ice40/smoketest/attosoc/smoketest.sh)
- [machxo2/CMakeLists.txt](machxo2/CMakeLists.txt)
- [nexus/CMakeLists.txt](nexus/CMakeLists.txt)

</details>



This document provides an overview of the nextpnr build system, explaining how it is configured, compiled, and how the various architecture implementations are integrated. For information about architecture-specific features, see [Architecture Implementations](#3).

## 1. Overview

The nextpnr build system is based on CMake and is designed to support multiple FPGA architecture backends while sharing common code. It handles the compilation of the core codebase, architecture-specific implementations, chip database generation, and packaging of final binaries.

```mermaid
flowchart TD
    subgraph "Build Configuration"
        cmake["CMake Configuration"]
        options["Build Options"]
        arch_select["Architecture Selection<br>-DARCH=..."]
        
        cmake --> options
        options --> arch_select
        options --> gui["GUI Support<br>-DBUILD_GUI=..."]
        options --> python["Python Bindings<br>-DBUILD_PYTHON=..."]
        options --> rust["Rust Integration<br>-DBUILD_RUST=..."]
        options --> static["Static Build<br>-DSTATIC_BUILD=..."]
        options --> tests["Build Tests<br>-DBUILD_TESTS=..."]
        options --> chipdb["External ChipDB<br>-DEXTERNAL_CHIPDB=..."]
    end

    subgraph "Build Targets"
        arch_select --> targets["Architecture-specific Targets"]
        targets --> ice40["nextpnr-ice40"]
        targets --> ecp5["nextpnr-ecp5"]
        targets --> nexus["nextpnr-nexus"]
        targets --> machxo2["nextpnr-machxo2"]
        targets --> mistral["nextpnr-mistral"]
        targets --> himbaechel["nextpnr-himbaechel"]
        targets --> generic["nextpnr-generic"]
    end

    subgraph "Dependencies"
        deps["External Dependencies"]
        deps --> boost["Boost"]
        deps --> eigen["Eigen3"]
        deps --> py["Python 3.5+"]
        deps --> qt["Qt5 (if GUI enabled)"]
        deps --> arch_deps["Architecture-specific Dependencies"]
        arch_deps --> icestorm["IceStorm (ice40)"]
        arch_deps --> trellis["Trellis (ecp5/machxo2)"]
        arch_deps --> oxide["Project Oxide (nexus)"]
        arch_deps --> apycula["Apycula (himbaechel-gowin)"]
    end

    cmake -.-> deps
```

Sources: [CMakeLists.txt:25-34](), [CMakeLists.txt:120-132]()

## 2. Build Configuration

### 2.1 Basic Setup

To build nextpnr, you need to:

1. Create a build directory (in-tree builds are not supported)
2. Run CMake with the desired configuration options
3. Build the desired targets

```bash
# Example build for ice40 architecture
cmake . -B build -DARCH=ice40
cmake --build build
```

The most important CMake options are:

| Option | Default | Description |
|--------|---------|-------------|
| `ARCH` | (None, Required) | Target architecture(s) to build |
| `BUILD_GUI` | OFF | Build graphical user interface |
| `BUILD_PYTHON` | ON | Build Python integration |
| `BUILD_TESTS` | OFF | Build test suite |
| `STATIC_BUILD` | OFF | Create static build |
| `EXTERNAL_CHIPDB` | OFF | Use external chip database binaries |

Sources: [CMakeLists.txt:25-34](), [CMakeLists.txt:120-132]()

### 2.2 Architecture Selection

The `ARCH` option must be provided and can be:
- A single architecture name (e.g., `ice40`, `ecp5`)
- `all` - build all stable architectures
- `all+alpha` - build all architectures including experimental ones
- A list of architectures to build

```bash
# Build just ice40
cmake . -B build -DARCH=ice40

# Build multiple architectures
cmake . -B build -DARCH="ice40;ecp5"

# Build all stable architectures
cmake . -B build -DARCH=all
```

Currently available architectures:

| Architecture | Status | Description |
|--------------|--------|-------------|
| `generic` | Stable | Generic architecture not tied to specific hardware |
| `ice40` | Stable | Lattice iCE40 FPGAs |
| `ecp5` | Stable | Lattice ECP5 FPGAs |
| `nexus` | Experimental | Lattice Nexus FPGAs |
| `machxo2` | Experimental | Lattice MachXO2 FPGAs |
| `mistral` | Experimental | Intel Cyclone V FPGAs |
| `himbaechel` | Experimental | Multi-vendor architecture framework |

Sources: [CMakeLists.txt:116-138]()

### 2.3 Device Selection

For each architecture, you can configure which specific device variants to include:

```bash
# Build ice40 with only specific devices
cmake . -B build -DARCH=ice40 -DICE40_DEVICES="1k;8k"

# Build ECP5 with specific devices
cmake . -B build -DARCH=ecp5 -DECP5_DEVICES="25k;85k"
```

Sources: [ice40/CMakeLists.txt:43-46](), [ecp5/CMakeLists.txt:37-40](), [nexus/CMakeLists.txt:30-32](), [machxo2/CMakeLists.txt:34-36](), [himbaechel/uarch/gowin/CMakeLists.txt:23-27]()

## 3. ChipDB Generation Process

A critical part of the nextpnr build process is the generation of chip databases (ChipDBs), which contain information about the FPGA architecture, including the available logic elements, routing resources, and timing data.

```mermaid
flowchart TD
    subgraph "ChipDB Generation Pipeline"
        direction LR
        
        source_data["Source Data<br>(Architecture-specific)"]
        python_script["Python Generator Script<br>(architecture/xxx_import.py)"]
        bba_files["BBA Files<br>(Binary Blob Assembly)"]
        bbasm["bbasm Compiler"]
        binary_chipdb["Binary ChipDB Files"]
        
        source_data --> python_script
        python_script --> bba_files
        bba_files --> bbasm
        bbasm --> binary_chipdb
    end
    
    subgraph "Embedding Methods"
        direction TB
        binary_chipdb --> embed_method{"Embedding Method<br>(BBASM_MODE)"}
        
        embed_method --> binary["binary<br>(separate file)"]
        embed_method --> embed["embed<br>(C++ variables)"]
        embed_method --> string["string<br>(C++ string literals)"]
        embed_method --> resource["resource<br>(Windows resources)"]
    end
    
    subgraph "Usage in nextpnr"
        direction TB
        binary --> extload["Load at runtime"]
        embed --> compiled["Compiled into executable"]
        string --> compiled
        resource --> compiled
        
        compiled --> nextpnr["nextpnr binary"]
        extload --> nextpnr
    end
```

Sources: [CMakeLists.txt:60-71](), [cmake/BBAsm.cmake:1-229](), [ice40/CMakeLists.txt:68-90](), [ecp5/CMakeLists.txt:47-72]()

### 3.1 BBA File Production

For each supported device:

1. Architecture-specific Python scripts generate Binary Blob Assembly (BBA) files
2. The BBA files contain a standardized representation of chip resources
3. The `bbasm` tool compiles these BBA files into the final ChipDB binary format

The process is managed through CMake functions:

- `add_bba_produce_command`: Generates BBA files from source data
- `add_bba_compile_command`: Compiles BBA files into binary or embedded formats

Sources: [cmake/BBAsm.cmake:24-102](), [cmake/BBAsm.cmake:104-229]()

### 3.2 ChipDB Embedding Modes

The `BBASM_MODE` setting determines how ChipDBs are included in nextpnr:

- `binary`: ChipDBs are stored as separate files, loaded at runtime
- `embed`: ChipDBs are embedded as C++ variables in generated code
- `string`: ChipDBs are embedded as string literals in C++ code
- `resource`: ChipDBs are embedded as Windows resources (Windows only)

The mode is selected based on platform and build options:

```mermaid
flowchart TD
    start["BBASM_MODE Selection"] --> ext{"EXTERNAL_CHIPDB?"}
    ext -->|"Yes"| binary["binary mode"]
    ext -->|"No"| hash{"Has Hash Embed?"}
    hash -->|"Yes"| embed["embed mode"]
    hash -->|"No"| win{"Windows?"}
    win -->|"Yes"| resource["resource mode"]
    win -->|"No"| string["string mode"]
```

Sources: [CMakeLists.txt:60-71](), [cmake/BBAsm.cmake:104-227]()

## 4. Multi-Architecture Build System

The nextpnr build system is designed to support multiple FPGA architectures through a modular approach.

```mermaid
flowchart LR
    subgraph "Core Components"
        kernel["nextpnr_kernel"]
        place["nextpnr_place"]
        route["nextpnr_route"]
        frontend["nextpnr_frontend"]
        json["nextpnr_json"]
    end
    
    subgraph "Architecture Support"
        add_arch["add_nextpnr_architecture()"]
        
        add_arch --> arch_defs["Architecture-Defs Library"]
        add_arch --> arch_core["Architecture-Core Library"]
        add_arch --> arch_chipdb["Architecture-ChipDB"]
        add_arch --> arch_exe["Architecture Executable"]
        add_arch --> arch_test["Architecture Tests"]
        
        arch_core --> kernel
        arch_core --> place
        arch_core --> route
        arch_core --> frontend
        arch_core --> json
    end
    
    subgraph "Architecture Implementation"
        for_each["foreach (family ${ARCH})"]
        for_each --> arch_cmake["Include architecture CMakeLists.txt"]
        arch_cmake --> arch_sources["Architecture Sources"]
        arch_sources --> add_arch
    end
```

Sources: [CMakeLists.txt:248-377](), [CMakeLists.txt:380-383]()

### 4.1 Architecture Function

The `add_nextpnr_architecture` function is the core of the multi-architecture support. It:

1. Creates the necessary library targets for an architecture
2. Sets up architecture-specific compile definitions
3. Links with common code components
4. Configures chip database generation
5. Creates the final executable target

This allows each architecture to be built as a separate executable (e.g., `nextpnr-ice40`, `nextpnr-ecp5`) while sharing common code.

Sources: [CMakeLists.txt:248-377]()

### 4.2 Himbächel Special Case

The Himbächel architecture is a special case that supports multiple "microarchitectures" (vendor-specific implementations). It can be built in two ways:

1. **Unified Mode**: One `nextpnr-himbaechel` executable supporting all configured microarchitectures
2. **Split Mode**: Separate executables for each microarchitecture (`nextpnr-himbaechel-gowin`, etc.)

```mermaid
flowchart TD
    himbaechel["himbaechel Architecture"]
    
    himbaechel --> split{"HIMBAECHEL_SPLIT?"}
    
    split -->|"Yes"| separate["Separate Executables"]
    separate --> gowin_exe["nextpnr-himbaechel-gowin"]
    separate --> xilinx_exe["nextpnr-himbaechel-xilinx"]
    separate --> ngultra_exe["nextpnr-himbaechel-ng-ultra"]
    
    split -->|"No"| unified["Unified Executable"]
    unified --> unified_exe["nextpnr-himbaechel"]
    unified_exe --> gowin_lib["himbaechel-gowin-chipdb"]
    unified_exe --> xilinx_lib["himbaechel-xilinx-chipdb"]
    unified_exe --> ngultra_lib["himbaechel-ng-ultra-chipdb"]
    
    subgraph "Microarchitectures"
        uarch_config["HIMBAECHEL_UARCH=..."]
        uarch_config --> uarch_list["all OR specific uarch"]
        uarch_list --> uarch_gowin["gowin"]
        uarch_list --> uarch_xilinx["xilinx"]
        uarch_list --> uarch_ngultra["ng-ultra"]
        uarch_list --> uarch_example["example"]
    end
    
    uarch_config --> himbaechel
```

Sources: [himbaechel/CMakeLists.txt:1-93](), [himbaechel/uarch/gowin/CMakeLists.txt:1-55](), [himbaechel/uarch/xilinx/CMakeLists.txt:1-56](), [himbaechel/uarch/ng-ultra/CMakeLists.txt:1-63]()

## 5. Build Dependencies

### 5.1 Common Dependencies

All nextpnr builds require:

- Boost (filesystem, program_options, iostreams, system, thread)
- Eigen3
- Python 3.5+ (if Python bindings are enabled)
- Qt5 (if GUI is enabled)

Sources: [CMakeLists.txt:171-186](), [CMakeLists.txt:198-207]()

### 5.2 Architecture-Specific Dependencies

Different architectures require specific external tools and databases:

| Architecture | Dependencies | CMake Module |
|--------------|--------------|-------------|
| `ice40` | Project IceStorm | FindIceStorm.cmake |
| `ecp5`, `machxo2` | Project Trellis | FindTrellis.cmake |
| `nexus` | Project Oxide | FindOxide.cmake |
| `himbaechel-gowin` | Apycula | FindApycula.cmake |
| `himbaechel-xilinx` | Project X-Ray DB | Manual path setting |
| `himbaechel-ng-ultra` | Project Beyond DB | Manual path setting |

Sources: [ice40/CMakeLists.txt:1-3](), [ecp5/CMakeLists.txt:1-3](), [nexus/CMakeLists.txt:1-3](), [himbaechel/uarch/gowin/CMakeLists.txt:1-3](), [himbaechel/uarch/xilinx/CMakeLists.txt:26-29](), [himbaechel/uarch/ng-ultra/CMakeLists.txt:25-29]()

## 6. CI/GitHub Actions Integration

The nextpnr CI system uses GitHub Actions to build and test the codebase for different architectures. The workflow is defined in `.github/workflows/arch_ci.yml`.

Each architecture has a dedicated build script (e.g., `build_ice40.sh`, `build_ecp5.sh`) that:

1. Installs required dependencies
2. Configures and builds nextpnr for the specific architecture
3. Runs architecture-specific tests

This ensures that all architecture backends remain functional during development.

Sources: [.github/workflows/arch_ci.yml:1-96](), [.github/ci/build_ice40.sh:1-28](), [.github/ci/build_ecp5.sh:1-24]()

## 7. Build Examples

### 7.1 Building for iCE40

```bash
# Clone the repository
git clone https://github.com/YosysHQ/nextpnr
cd nextpnr

# Install dependencies (Ubuntu example)
sudo apt-get install build-essential cmake python3-dev python3-pip \
    libboost-all-dev libeigen3-dev qt5-default

# Install IceStorm (required for ice40 support)
# Instructions: https://github.com/YosysHQ/icestorm

# Configure and build
cmake . -B build -DARCH=ice40 -DICESTORM_INSTALL_PREFIX=/usr/local
cmake --build build -j$(nproc)

# The executable will be in build/nextpnr-ice40
```

### 7.2 Building Multiple Architectures

```bash
# Configure and build for both ice40 and ecp5
cmake . -B build -DARCH="ice40;ecp5" \
    -DICESTORM_INSTALL_PREFIX=/usr/local \
    -DTRELLIS_INSTALL_PREFIX=/usr/local
cmake --build build -j$(nproc)

# The executables will be in build/nextpnr-ice40 and build/nextpnr-ecp5
```

### 7.3 Building Himbächel with Gowin Support

```bash
# Configure and build
cmake . -B build -DARCH=himbaechel -DHIMBAECHEL_UARCH=gowin \
    -DHIMBAECHEL_GOWIN_DEVICES="GW1N-1;GW1N-4" 
cmake --build build -j$(nproc)

# The executable will be in build/nextpnr-himbaechel
```

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BBAsm.cmake](cmake/BBAsm.cmake)
- [ecp5/CMakeLists.txt](ecp5/CMakeLists.txt)
- [himbaechel/CMakeLists.txt](himbaechel/CMakeLists.txt)
- [himbaechel/uarch/example/CMakeLists.txt](himbaechel/uarch/example/CMakeLists.txt)
- [himbaechel/uarch/gowin/CMakeLists.txt](himbaechel/uarch/gowin/CMakeLists.txt)
- [himbaechel/uarch/ng-ultra/CMakeLists.txt](himbaechel/uarch/ng-ultra/CMakeLists.txt)
- [himbaechel/uarch/xilinx/CMakeLists.txt](himbaechel/uarch/xilinx/CMakeLists.txt)
- [ice40/CMakeLists.txt](ice40/CMakeLists.txt)
- [machxo2/CMakeLists.txt](machxo2/CMakeLists.txt)
- [nexus/CMakeLists.txt](nexus/CMakeLists.txt)

</details>



This page documents the CMake build system used by nextpnr and how to configure it for different architectures and options. The build system handles the compilation of nextpnr's core components, architecture-specific implementations, and the generation of chip databases. For information about how the chip databases are generated, see [ChipDB Generation](#5.2).

## 1. Build System Overview

Nextpnr uses CMake as its build system to support cross-platform compilation and flexible configuration. The project requires out-of-tree builds and supports multiple FPGA architecture families, each with its own set of device-specific options.

```mermaid
flowchart TD
    subgraph "Build Configuration Flow"
        cmake[1. CMake Setup] --> options[2. Configure Build Options]
        options --> arch["3. Select Architecture(s)"]
        arch --> devices[4. Configure Devices]
        devices --> build[5. Build]
    end

    subgraph "Build Products"
        build --> executables["nextpnr-{architecture} Executables"]
        build --> chipdb["Chip Database Files"]
        build --> lib["Library Components"]
    end

    options --> |"BUILD_GUI=ON"| gui_deps["Qt5 Dependencies"]
    options --> |"BUILD_PYTHON=ON"| py_deps["Python Dependencies"]
    arch --> |"ARCH=ice40"| ice40_deps["IceStorm Dependencies"]
    arch --> |"ARCH=ecp5"| ecp5_deps["Trellis Dependencies"]
    arch --> |"ARCH=nexus"| nexus_deps["Oxide Dependencies"]
```

Sources: [CMakeLists.txt:1-6](), [CMakeLists.txt:120-138]()

## 2. Basic Configuration

The build system requires a modern version of CMake (3.25+) and supports numerous build options. The most common way to build nextpnr is:

```
mkdir build
cd build
cmake .. [options]
cmake --build .
```

### 2.1 Core Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_GUI` | OFF | Build the Qt-based graphical interface |
| `BUILD_PYTHON` | ON | Build Python API bindings |
| `BUILD_RUST` | OFF | Build Rust integration |
| `BUILD_TESTS` | OFF | Build test suite |
| `USE_OPENMP` | OFF | Use OpenMP to accelerate analytic placer |
| `STATIC_BUILD` | OFF | Create static build (no dynamic linking) |
| `EXTERNAL_CHIPDB` | OFF | Create build with pre-built chipdb binaries |
| `WERROR` | OFF | Treat compiler warnings as errors (used for CI) |
| `PROFILER` | OFF | Link against libprofiler |
| `USE_IPO` | ON | Use interprocedural optimization |
| `PROGRAM_PREFIX` | "" | Prefix for installed executables |

Sources: [CMakeLists.txt:25-36](), [CMakeLists.txt:46-59]()

### 2.2 Example Build Commands

Basic build for iCE40 architecture:
```
cmake .. -DARCH=ice40
```

Build with GUI support:
```
cmake .. -DARCH=ice40 -DBUILD_GUI=ON
```

Build all stable architectures with static linking:
```
cmake .. -DARCH=all -DSTATIC_BUILD=ON
```

Sources: [CMakeLists.txt:25-36](), [CMakeLists.txt:120-138]()

## 3. Architecture Configuration

The `ARCH` option specifies which architecture(s) to build. This is a mandatory option and must be specified.

### 3.1 Available Architectures

```mermaid
flowchart TD
    arch["ARCH Options"] --> all["all: Build stable architectures"]
    arch --> all_alpha["all+alpha: Build all architectures"]
    arch --> specific["specific: Build one architecture"]
    
    subgraph "Stable Architectures"
        generic["generic"]
        ice40["ice40"]
        ecp5["ecp5"]
    end
    
    subgraph "Experimental Architectures"
        nexus["nexus"]
        machxo2["machxo2"]
        mistral["mistral"]
        himbaechel["himbaechel"]
    end
    
    all --> generic
    all --> ice40
    all --> ecp5
    
    all_alpha --> generic
    all_alpha --> ice40
    all_alpha --> ecp5
    all_alpha --> nexus
    all_alpha --> machxo2
    all_alpha --> mistral
    all_alpha --> himbaechel
```

Sources: [CMakeLists.txt:116-138]()

### 3.2 Device Configuration

Each architecture has its own set of supported devices that can be configured:

#### 3.2.1 iCE40 Devices

```
-DICE40_DEVICES="1k 8k"
```

Available devices: 384, 1k, 5k, u4k, 8k

Sources: [ice40/CMakeLists.txt:43-51]()

#### 3.2.2 ECP5 Devices

```
-DECP5_DEVICES="25k 45k 85k"
```

Available devices: 25k, 45k, 85k

Sources: [ecp5/CMakeLists.txt:37-40]()

#### 3.2.3 Nexus Families

```
-DNEXUS_FAMILIES="LIFCL"
```

Available families: LIFCL

Sources: [nexus/CMakeLists.txt:29-32]()

#### 3.2.4 MachXO2 Devices

```
-DMACHXO2_DEVICES="1200 6900"
```

Available devices: 256X, 640X, 1200X, 2280X, 256, 640, 1200, 2000, 4000, 7000, etc.

Sources: [machxo2/CMakeLists.txt:33-36]()

#### 3.2.5 Himbaechel Configuration

Himbaechel requires additional configuration for microarchitectures:

```
-DHIMBAECHEL_UARCH="gowin"
-DHIMBAECHEL_SPLIT=ON
```

Available microarchitectures: example, gowin, xilinx, ng-ultra, gatemate

Sources: [himbaechel/CMakeLists.txt:67-93]()

For Gowin microarchitecture:
```
-DHIMBAECHEL_GOWIN_DEVICES="GW1N-1 GW1N-4"
```

Available devices: GW1N-1, GW1NZ-1, GW1N-4, GW1N-9, GW1N-9C, GW1NS-4, GW2A-18, GW2A-18C

Sources: [himbaechel/uarch/gowin/CMakeLists.txt:23-29]()

## 4. ChipDB Generation

The chip database (ChipDB) is a critical component that contains device-specific information required for place and route. The build system includes mechanisms for generating and compiling these databases.

```mermaid
flowchart LR
    subgraph "ChipDB Generation Process"
        direction TB
        py_script["Architecture-specific\nPython Script"] --> bba_file["BBA File\n(Binary Bitstream Architecture)"]
        bba_file --> bbasm["bbasm Compiler"]
        bbasm --> bin_file["Binary ChipDB File"]
    end

    subgraph "Script Examples"
        direction TB
        ice40_script["ice40/chipdb.py"]
        ecp5_script["ecp5/trellis_import.py"]
        nexus_cmd["prjoxide tool"]
        gowin_script["gowin_arch_gen.py"]
    end

    ice40_script --> py_script
    ecp5_script --> py_script
    nexus_cmd --> py_script
    gowin_script --> py_script
```

Sources: [cmake/BBAsm.cmake:24-102](), [ecp5/CMakeLists.txt:47-72](), [ice40/CMakeLists.txt:68-91]()

### 4.1 ChipDB Build Modes

The build system supports several modes for compiling chip databases:

| Mode | Description |
|------|-------------|
| `binary` | Creates binary files that are loaded at runtime |
| `resource` | Embeds the chipdb as a Windows resource |
| `embed` | Compiles the chipdb directly into the executable |
| `string` | Embeds the chipdb as a C++ string |

The default mode is selected based on platform and compiler capabilities.

Sources: [CMakeLists.txt:60-71](), [cmake/BBAsm.cmake:115-229]()

### 4.2 External ChipDB

For faster builds during development, you can use pre-built chip databases:

```
-DEXTERNAL_CHIPDB=ON -DEXTERNAL_CHIPDB_ROOT=/path/to/chipdb
```

The ChipDB files are expected to be located in `<EXTERNAL_CHIPDB_ROOT>/share/nextpnr/`.

Sources: [CMakeLists.txt:108-113]()

## 5. Advanced Configuration

### 5.1 Static Builds

The `STATIC_BUILD` option creates a statically linked build, which can be useful for creating portable executables:

```
-DSTATIC_BUILD=ON
```

When enabled, this option configures:
- Static linking of Boost libraries
- Static linking of Python libraries (if BUILD_PYTHON is enabled)
- Platform-specific static linking options

Sources: [CMakeLists.txt:89-106]()

### 5.2 Cross-Compilation

For cross-compilation, the build system needs to handle the generation of ChipDB files specially:

```
-DBBA_IMPORT=/path/to/bba-export.cmake
```

This specifies an export file from a native build that contains the necessary information for generating ChipDB files during cross-compilation.

Sources: [CMakeLists.txt:224-230]()

### 5.3 Architecture Build Process

The build system uses a custom function `add_nextpnr_architecture` to set up architecture-specific builds. This function handles:

1. Creating architecture-specific libraries
2. Linking dependencies
3. Setting up ChipDB generation
4. Creating executables
5. Configuring tests if enabled

Sources: [CMakeLists.txt:248-378]()

## 6. Building Multiple Architectures

Building multiple architectures can be done by specifying `all` or `all+alpha` for the ARCH option, or by listing specific architectures:

```
-DARCH="ice40;ecp5"
```

Each architecture will create a separate executable named `nextpnr-<architecture>`.

Sources: [CMakeLists.txt:120-138](), [CMakeLists.txt:380-383]()

## 7. Troubleshooting Build Issues

### 7.1 Common Build Problems

1. **Missing dependencies**: Ensure all required libraries are installed (Boost, Python, Qt5 if building GUI)
2. **In-tree build**: The build system requires out-of-tree builds. Create a separate build directory.
3. **Architecture-specific dependencies**: Each architecture has its own dependencies (e.g., IceStorm for ice40)

### 7.2 CMake Cache Variables

To view all configured CMake variables:

```
cmake -L
```

To clear the CMake cache and start fresh:

```
rm -rf CMakeCache.txt CMakeFiles/
```

---

# Page: ChipDB Generation

# ChipDB Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BBAsm.cmake](cmake/BBAsm.cmake)
- [ecp5/CMakeLists.txt](ecp5/CMakeLists.txt)
- [ecp5/constids.inc](ecp5/constids.inc)
- [ecp5/gfx.cc](ecp5/gfx.cc)
- [ecp5/gfx.h](ecp5/gfx.h)
- [ecp5/trellis_import.py](ecp5/trellis_import.py)
- [himbaechel/CMakeLists.txt](himbaechel/CMakeLists.txt)
- [himbaechel/uarch/example/CMakeLists.txt](himbaechel/uarch/example/CMakeLists.txt)
- [himbaechel/uarch/gowin/CMakeLists.txt](himbaechel/uarch/gowin/CMakeLists.txt)
- [himbaechel/uarch/ng-ultra/CMakeLists.txt](himbaechel/uarch/ng-ultra/CMakeLists.txt)
- [himbaechel/uarch/xilinx/CMakeLists.txt](himbaechel/uarch/xilinx/CMakeLists.txt)
- [ice40/CMakeLists.txt](ice40/CMakeLists.txt)
- [ice40/chipdb.py](ice40/chipdb.py)
- [ice40/constids.inc](ice40/constids.inc)
- [ice40/gfx.cc](ice40/gfx.cc)
- [ice40/gfx.h](ice40/gfx.h)
- [machxo2/CMakeLists.txt](machxo2/CMakeLists.txt)
- [nexus/CMakeLists.txt](nexus/CMakeLists.txt)

</details>



ChipDB (Chip Database) is a critical component of nextpnr that provides a comprehensive description of FPGA architecture resources, connectivity, and timing parameters in a binary format. This page explains how ChipDB files are generated for different FPGA architectures and how they're integrated into the nextpnr build system.

## Purpose and Scope

The ChipDB generation process transforms architecture-specific data (from vendor databases, reverse-engineered formats, or manually created descriptions) into an optimized binary format that nextpnr can efficiently use during place and route. This document covers:

- The ChipDB generation workflow
- Build system integration using CMake
- Architecture-specific chipdb generation methods
- BBA (Binary Blob Assembly) format and compilation

For information about how the ChipDB data is used during place and route, see other sections of the documentation that cover the [Context and Design Model](#2.1) and [Architecture Implementations](#3).

## ChipDB Generation Workflow

The generation of ChipDB files follows a two-stage process, first producing BBA (Binary Blob Assembly) files as an intermediate format, and then compiling them into the final binary representation.

```mermaid
flowchart TD
    subgraph "Architecture-Specific Sources"
        ice40_src["IceStorm Databases<br>(chipdb-*.txt)"]
        ecp5_src["Project Trellis<br>(ECP5 Database)"]
        nexus_src["prjoxide<br>(Nexus Database)"]
        gowin_src["Apycula<br>(Gowin Database)"]
        xray_src["Project X-Ray<br>(Xilinx Database)"]
    end

    subgraph "Architecture Python Scripts"
        ice40_py["ice40/chipdb.py"]
        ecp5_py["ecp5/trellis_import.py"]
        nexus_py["prjoxide bba-export"]
        gowin_py["gowin/gowin_arch_gen.py"]
        xilinx_py["xilinx/gen/xilinx_gen.py"]
    end

    subgraph "Intermediate BBA Files"
        ice40_bba["chipdb-*.bba<br>(iCE40)"]
        ecp5_bba["chipdb-*.bba<br>(ECP5)"]
        nexus_bba["chipdb-*.bba<br>(Nexus)"]
        gowin_bba["chipdb-*.bba<br>(Gowin)"]
        xilinx_bba["chipdb-*.bba<br>(Xilinx)"]
    end

    subgraph "Final ChipDB Binary Files"
        ice40_bin["ice40/chipdb-*.bin"]
        ecp5_bin["ecp5/chipdb-*.bin"]
        nexus_bin["nexus/chipdb-*.bin"]
        gowin_bin["himbaechel/gowin/chipdb-*.bin"]
        xilinx_bin["himbaechel/xilinx/chipdb-*.bin"]
    end

    ice40_src --> ice40_py
    ecp5_src --> ecp5_py
    nexus_src --> nexus_py
    gowin_src --> gowin_py
    xray_src --> xilinx_py

    ice40_py --> ice40_bba
    ecp5_py --> ecp5_bba
    nexus_py --> nexus_bba
    gowin_py --> gowin_bba
    xilinx_py --> xilinx_bba

    ice40_bba --> |"bbasm compile"| ice40_bin
    ecp5_bba --> |"bbasm compile"| ecp5_bin
    nexus_bba --> |"bbasm compile"| nexus_bin
    gowin_bba --> |"bbasm compile"| gowin_bin
    xilinx_bba --> |"bbasm compile"| xilinx_bin

    classDef archscript fill:#f9f,stroke:#333,stroke-width:1px
    class ice40_py,ecp5_py,nexus_py,gowin_py,xilinx_py archscript
```

Sources: [CMakeLists.txt:227-230](), [ice40/CMakeLists.txt:67-90](), [ecp5/CMakeLists.txt:47-72](), [nexus/CMakeLists.txt:39-57](), [himbaechel/uarch/gowin/CMakeLists.txt:36-55]()

## BBA (Binary Blob Assembly) Format

The BBA format is an intermediate text-based format that describes binary data with labels and references. It allows for a human-readable representation of the complex binary structures that make up the ChipDB.

```mermaid
flowchart LR
    subgraph "BBA File Structure"
        header["Header"]
        labels["Labels<br>(named sections)"]
        data["Binary Data<br>(integers, strings, etc)"]
        refs["References<br>(to other sections)"]
    end

    subgraph "bbasm Compilation Options"
        string["string<br>(C++ header)"]
        binary["binary<br>(standalone file)"]
        embed["embed<br>(embedded in exe)"]
        resource["resource<br>(Windows resource)"]
    end

    header --> bbasm
    labels --> bbasm
    data --> bbasm
    refs --> bbasm
    
    bbasm --> string
    bbasm --> binary
    bbasm --> embed
    bbasm --> resource
```

The bbasm compiler takes a BBA file and produces a binary ChipDB in one of several formats, controlled by the `BBASM_MODE` CMake variable:

| Mode | Description | Usage |
|------|-------------|-------|
| binary | Standalone binary file | External loading (with `EXTERNAL_CHIPDB`) |
| embed | C++ header with binary data | Embedded in executable (default) |
| string | C++ header with string | For platforms without binary embedding |
| resource | Windows resource file | For Windows-specific embedding |

Sources: [CMakeLists.txt:63-71](), [cmake/BBAsm.cmake:1-141]()

## Architecture-Specific ChipDB Generation

Each FPGA architecture in nextpnr has unique sources of data and generation methods, but they all follow the same general pattern.

### iCE40 ChipDB Generation

The iCE40 architecture uses a Python script that processes text files from the IceStorm project:

```mermaid
flowchart TD
    subgraph "Inputs"
        chipdb_txt["IceStorm chipdb-*.txt<br>(device description)"]
        constids["constids.inc<br>(ID definitions)"]
        gfx["gfx.h<br>(graphics IDs)"]
        timings["timings_*.txt<br>(timing data)"]
    end

    subgraph "Processing"
        chipdb_py["ice40/chipdb.py<br>- Parse tile types<br>- Map wires/pips<br>- Extract cell data<br>- Add timing info"]
    end

    subgraph "Outputs"
        bba["chipdb-*.bba<br>(one per device:<br>- 384, 1k, 5k, 8k, u4k)"]
    end

    chipdb_txt --> chipdb_py
    constids --> chipdb_py
    gfx --> chipdb_py
    timings --> chipdb_py
    chipdb_py --> bba
```

Sources: [ice40/CMakeLists.txt:67-90](), [ice40/chipdb.py:1-2006]()

### ECP5 ChipDB Generation

ECP5 uses a Python script that interfaces with the Project Trellis database:

```mermaid
flowchart TD
    subgraph "Inputs"
        trellis_db["Project Trellis Database<br>(from prjtrellis)"]
        constids["constids.inc<br>(ID definitions)"]
        gfx["gfx.h<br>(graphics IDs)"]
        timing_db["Timing Database<br>(JSON files)"]
    end

    subgraph "Processing"
        pytrellis["PyTrellis Library<br>(Python bindings)"]
        import_py["ecp5/trellis_import.py<br>- Access DB via PyTrellis<br>- Extract routing grid<br>- Map tiles and wires<br>- Process timing data"]
    end

    subgraph "Outputs"
        bba["chipdb-*.bba<br>(one per device:<br>- 25k, 45k, 85k)"]
    end

    trellis_db --> pytrellis
    pytrellis --> import_py
    constids --> import_py
    gfx --> import_py
    timing_db --> import_py
    import_py --> bba
```

Sources: [ecp5/CMakeLists.txt:47-72](), [ecp5/trellis_import.py:1-664]()

### Nexus ChipDB Generation

Nexus uses the prjoxide tool to directly generate BBA files:

```mermaid
flowchart TD
    subgraph "Inputs"
        oxide_db["Project Oxide Database<br>(from prjoxide)"]
        constids["constids.inc<br>(ID definitions)"]
    end

    subgraph "Processing"
        oxide_tool["prjoxide tool<br>(bba-export command)"]
    end

    subgraph "Outputs" 
        bba["chipdb-*.bba<br>(one per family:<br>- LIFCL)"]
    end

    oxide_db --> oxide_tool
    constids --> oxide_tool
    oxide_tool --> bba
```

Sources: [nexus/CMakeLists.txt:39-57]()

### Himbaechel Architecture with Multiple Microarchitectures

Himbaechel is a meta-architecture supporting multiple FPGA families ("microarchitectures"):

```mermaid
flowchart TD
    subgraph "Gowin"
        gowin_py["gowin_arch_gen.py"] --> gowin_bba["chipdb-*.bba<br>(Gowin devices)"]
        apycula["Apycula Database"] --> gowin_py
    end

    subgraph "Xilinx"
        xilinx_py["xilinx_gen.py"] --> xilinx_bba["chipdb-*.bba<br>(Xilinx devices)"]
        xray["Project X-Ray<br>Database"] --> xilinx_py
    end

    subgraph "NG-Ultra"
        ngultra_py["arch_gen.py"] --> ngultra_bba["chipdb-*.bba<br>(NG-Ultra devices)"]
        prjbeyond["Project Beyond<br>Database"] --> ngultra_py
    end

    gowin_bba --> himbaechel["himbaechel architecture"]
    xilinx_bba --> himbaechel
    ngultra_bba --> himbaechel
```

Sources: [himbaechel/CMakeLists.txt:1-79](), [himbaechel/uarch/gowin/CMakeLists.txt:36-55](), [himbaechel/uarch/xilinx/CMakeLists.txt:35-55](), [himbaechel/uarch/ng-ultra/CMakeLists.txt:43-61]()

## Integration with nextpnr Build System

The ChipDB generation process is integrated into the nextpnr build system using CMake. The main flow for building with ChipDB is:

```mermaid
flowchart TD
    subgraph "CMake Configuration"
        cmake_init["cmake . -B build<br>-DARCH=..."]
        cmake_vars["Configure Variables:<br>- ARCH (architecture)<br>- BBASM_MODE<br>- EXTERNAL_CHIPDB"]
    end

    subgraph "ChipDB Generation"
        bba_gen["Generate BBA Files<br>(architecture-specific scripts)"]
        bbasm["Compile BBA to Binary<br>(bbasm tool)"]
    end

    subgraph "nextpnr Build"
        archcore["Build Architecture Core<br>(nextpnr-*-core)"]
        exe["Build Executable<br>(nextpnr-*)"]
    end

    cmake_init --> cmake_vars
    cmake_vars --> bba_gen
    bba_gen --> bbasm
    bbasm --> |"embed chipdb"| exe
    archcore --> exe
```

The build system provides several important features for ChipDB handling:

1. **Architecture and device configuration**:
   - Select which architectures to build with `-DARCH=...`
   - Configure which specific devices to include (e.g., `-DECP5_DEVICES="25k 45k"`)

2. **ChipDB embedding options**:
   - `BBASM_MODE`: Controls how ChipDB is included in the build
   - `EXTERNAL_CHIPDB`: Use external ChipDB files instead of embedding

3. **BBA file import/export**:
   - `EXPORT_BBA_FILES`: Copy generated BBA files to a specified directory
   - `IMPORT_BBA_FILES`: Use pre-generated BBA files instead of generating them

Sources: [CMakeLists.txt:25-134](), [cmake/BBAsm.cmake:10-141]()

## Architecture Support via ChipDB

The following table summarizes the supported FPGA architectures in nextpnr and their ChipDB generation approaches:

| Architecture | Script | Source Database | Devices |
|--------------|--------|-----------------|---------|
| iCE40 | chipdb.py | IceStorm chipdb-*.txt | 384, 1k, 5k, 8k, u4k |
| ECP5 | trellis_import.py | Project Trellis | 25k, 45k, 85k |
| Nexus | prjoxide bba-export | Project Oxide | LIFCL |
| MachXO2 | facade_import.py | Project Trellis | 1200, 2000, 4000, etc. |
| Himbaechel/Gowin | gowin_arch_gen.py | Apycula | GW1N-1, GW1N-4, etc. |
| Himbaechel/Xilinx | xilinx_gen.py | Project X-Ray | User-specified |
| Himbaechel/NG-Ultra | arch_gen.py | Project Beyond | ng-ultra |

Sources: [CMakeLists.txt:116-138](), [ice40/CMakeLists.txt:43-46](), [ecp5/CMakeLists.txt:37-40](), [machxo2/CMakeLists.txt:32-36](), [himbaechel/uarch/gowin/CMakeLists.txt:23-28](), [nexus/CMakeLists.txt:29-32]()

## ChipDB Content and Structure

While the specific content varies by architecture, ChipDB files generally contain:

1. **Device metadata**:
   - Grid dimensions (width, height)
   - Available tiles/sites
   - Package information

2. **Routing resources**:
   - Wires and their properties
   - PIPs (Programmable Interconnect Points)
   - Switch matrix configurations

3. **Logic elements**:
   - BELs (Basic Elements of Logic)
   - Cell types and their parameters
   - Site and tile types

4. **Timing information**:
   - Cell delays
   - Interconnect delays
   - Setup/hold requirements

5. **Graphical information**:
   - Wire and tile visualization data
   - ID mappings for GUI display

The `constids.inc` file for each architecture defines the string-to-ID mappings for cell types, port names, and other identifiers used in the ChipDB.

Sources: [ice40/chipdb.py:496-1006](), [ecp5/trellis_import.py:446-663]()

## Conclusion

ChipDB generation is a crucial preprocessing step that makes the FPGA architecture details available to nextpnr in an efficient binary format. The generation process is tailored to each architecture but follows a common pattern of:

1. Processing architecture-specific data sources
2. Generating BBA intermediate files
3. Compiling BBA files to binary ChipDB files 
4. Integrating those files into the nextpnr build

This approach allows nextpnr to support multiple architectures while maintaining a consistent internal representation of FPGA resources.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/build_common.sh](.github/ci/build_common.sh)
- [.github/ci/build_ecp5.sh](.github/ci/build_ecp5.sh)
- [.github/ci/build_generic.sh](.github/ci/build_generic.sh)
- [.github/ci/build_ice40.sh](.github/ci/build_ice40.sh)
- [.github/ci/build_machxo2.sh](.github/ci/build_machxo2.sh)
- [.github/ci/build_mistral.sh](.github/ci/build_mistral.sh)
- [.github/ci/build_nexus.sh](.github/ci/build_nexus.sh)
- [.github/ci/build_rust.sh](.github/ci/build_rust.sh)
- [.github/workflows/arch_ci.yml](.github/workflows/arch_ci.yml)
- [common/kernel/arch_api.h](common/kernel/arch_api.h)
- [common/kernel/base_arch.h](common/kernel/base_arch.h)
- [common/route/router1.cc](common/route/router1.cc)
- [common/route/router2.cc](common/route/router2.cc)
- [docs/archapi.md](docs/archapi.md)
- [docs/nexus.md](docs/nexus.md)
- [generic/arch_pybindings.h](generic/arch_pybindings.h)
- [generic/examples/write_fasm.py](generic/examples/write_fasm.py)
- [ice40/smoketest/attosoc/smoketest.sh](ice40/smoketest/attosoc/smoketest.sh)
- [python/dump_design.py](python/dump_design.py)
- [python/plot_congestion_by_coordinate.py](python/plot_congestion_by_coordinate.py)
- [python/plot_congestion_by_wiretype.py](python/plot_congestion_by_wiretype.py)

</details>



This guide serves as a comprehensive resource for developers working on or extending the nextpnr FPGA place and route tool. It covers the codebase organization, architecture, and key interfaces that developers need to understand when modifying or extending nextpnr.

For more specific technical details, refer to these dedicated pages:
- For detailed information on implementing new architectures, see [Architecture API](#6.1)
- For Python scripting capabilities, see [Python Bindings](#6.2)
- For information about the testing system, see [Testing Framework](#6.3)

## Codebase Structure and Organization

Nextpnr's codebase is organized to support multiple FPGA architectures through a common API, allowing for architecture-specific implementations while sharing core algorithms.

```mermaid
graph TD
    subgraph "Core Components"
        ctx["Context"] --> base_arch["BaseArch"]
        base_arch --> arch_api["Architecture API"]
        ctx --> design["Design Model"]
        design --> cells["Cells"]
        design --> nets["Nets"]
        design --> timing["Timing Analysis"]
    end

    subgraph "Processing Algorithms"
        algorithms["Algorithms"] --> place["Placement"]
        algorithms --> route["Routing"]
        algorithms --> pack["Packing"]
    end

    subgraph "Frontends"
        frontends["Frontends"] --> cli["Command Line"]
        frontends --> gui["GUI"]
        frontends --> python["Python API"]
    end

    arch_api --> arch_impl["Architecture Implementations"]
    algorithms --> ctx
    frontends --> ctx
    
    classDef core fill:#f5f5f5,stroke:#333,stroke-width:1px
    class ctx,base_arch,arch_api,design,algorithms core
```

### Key Directories

- `common/`: Contains code shared across all architectures
  - `kernel/`: Core data structures like Context
  - `route/`: Routing algorithms implementation
  - `place/`: Placement algorithms
- `[arch]/`: Architecture-specific implementations (e.g., `ice40/`, `ecp5/`, `nexus/`)
- `gui/`: Qt-based GUI implementation
- `docs/`: Documentation including Architecture API docs
- `tests/`: Test cases organized by architecture
- `python/`: Python binding implementation

Sources: [.github/workflows/arch_ci.yml](), [docs/archapi.md]()

## Development Environment

### Building nextpnr

Nextpnr uses CMake as its build system. Each architecture has its own executable (e.g., `nextpnr-ice40`, `nextpnr-ecp5`).

Basic build process:

```bash
mkdir build
cd build
cmake .. -DARCH=<architecture>
make
```

Where `<architecture>` is one of: `ice40`, `ecp5`, `nexus`, `generic`, `machxo2`, `mistral`, or `himbaechel`.

Common CMake options:
- `-DARCH=...`: Specify target architecture(s)
- `-DBUILD_GUI=ON/OFF`: Enable/disable GUI (default: ON)
- `-DBUILD_PYTHON=ON/OFF`: Enable/disable Python API (default: ON)

Architecture-specific options may also be required. For example, for iCE40 you would need to specify `-DICESTORM_INSTALL_PREFIX=<path>`.

Sources: [.github/ci/build_generic.sh](), [.github/ci/build_ice40.sh](), [.github/ci/build_ecp5.sh]()

## Core Architecture

The nextpnr codebase is built around a core set of classes that implement a common API pattern.

```mermaid
classDiagram
    BaseCtx <|-- ArchAPI
    ArchAPI <|-- BaseArch
    BaseArch <|-- Arch
    
    class BaseCtx {
        +dict~IdString,unique_ptr~CellInfo~~ cells
        +dict~IdString,unique_ptr~NetInfo~~ nets
        +dict~IdString,Property~ attrs
    }
    
    class ArchAPI {
        +getBels() AllBelsRangeT
        +getWires() AllWiresRangeT
        +getPips() AllPipsRangeT
        +getChipName() string
        +pack() bool
        +place() bool
        +route() bool
    }
    
    class BaseArch {
        +dict~BelId,CellInfo*~ base_bel2cell
        +dict~WireId,NetInfo*~ base_wire2net
        +dict~PipId,NetInfo*~ base_pip2net
        +bindBel(BelId,CellInfo*,PlaceStrength)
        +unbindBel(BelId)
        +bindWire(WireId,NetInfo*,PlaceStrength)
        +unbindWire(WireId)
    }
```

### Context

The `Context` class is the central data structure that represents the entire design and device state. It contains:

- Cells (logical elements)
- Nets (connections between cells)
- Device resources (bels, wires, pips)
- Design constraints
- Settings and attributes

All architecture implementations extend `BaseCtx` through the `ArchAPI` interface defined in `common/kernel/arch_api.h`.

Sources: [common/kernel/arch_api.h](), [common/kernel/base_arch.h]()

### Architecture API

Each FPGA architecture in nextpnr must implement the Architecture API defined in `common/kernel/arch_api.h`. This API includes methods for:

- Querying and manipulating device resources (bels, wires, pips)
- Binding cells to physical locations
- Calculating timing delays
- Implementing design flow stages (pack, place, route)

Most architectures derive from `BaseArch` (defined in `common/kernel/base_arch.h`), which provides default implementations for many required methods.

Sources: [docs/archapi.md](), [common/kernel/arch_api.h](), [common/kernel/base_arch.h]()

## Design Flow

The standard design flow in nextpnr consists of several stages:

```mermaid
flowchart LR
    subgraph "Design Flow"
        json["JSON Netlist"] --> ctx["Context"]
        ctx --> pack["Packing"]
        pack --> place["Placement"]
        place --> route["Routing"]
        route --> bitgen["Bitstream Generation"]
    end
    
    subgraph "Placement Stage"
        place --> placer["Placer Choice"]
        placer --> sa["Simulated Annealing"]
        placer --> heap["HeAP Placer"]
        sa --> timing_driven["Timing-Driven"]
        heap --> timing_driven
    end
    
    subgraph "Routing Stage"
        route --> global_route["Route Globals"]
        route --> router_choice["Router Choice"]
        router_choice --> r1["Router1"]
        router_choice --> r2["Router2"]
    end
```

1. **Packing**: Group cells into primitives supported by the architecture
   - Architecture-specific implementation in the `pack()` method
   - Typically includes constant folding, LUT-FF packing, carry chains, etc.

2. **Placement**: Assign cells to physical bels on the FPGA
   - Multiple placement algorithms available (SA, HeAP)
   - Guided by timing and congestion metrics
   - Architecture constraints enforced via API methods

3. **Routing**: Connect cells using wires and pips
   - Two primary routing algorithms
   - Congestion-aware and timing-driven approaches
   - Architecture-specific methods provide routing resources

4. **Bitstream Generation**: Convert the placed and routed design to a bitstream
   - Highly architecture-specific
   - Usually implemented outside of nextpnr in companion tools

Sources: [common/route/router1.cc](), [common/route/router2.cc]()

## Router Implementation

Nextpnr includes two primary routing algorithms:

1. **Router1**: Basic A* router with ripup and retry
   - Defined in `common/route/router1.cc`
   - Uses priority queue based on timing criticality
   - Iterative congestion resolution

2. **Router2**: Advanced router based on the CRoute algorithm
   - Defined in `common/route/router2.cc`
   - Concurrent forward/backward exploration
   - Better handling of timing-critical paths
   - Support for multi-threaded routing

Both routers operate on the architecture-provided routing resources (wires and pips) obtained through the Architecture API.

```mermaid
flowchart TD
    subgraph "Router2 Dataflow"
        ctx["Context Data"] --> nets["Nets to Route"]
        nets --> arcs["Arcs (Source to Sink)"]
        arcs --> queue["Priority Queue"]
        queue --> route_arc["route_arc()"]
        route_arc --> bind["Bind/Unbind"]
        bind --> congestion["Update Congestion"]
        congestion --> timing["Update Timing"]
        timing --> queue
    end
    
    subgraph "Key Data Structures"
        NetInfo["NetInfo"] --> PortRef["PortRef (user)"]
        PortRef --> arc_key["arc_key"]
        QueuedWire["QueuedWire"] --> wire_score["WireScore"]
    end
```

Sources: [common/route/router1.cc](), [common/route/router2.cc]()

## Implementing a New Architecture

To add support for a new FPGA architecture, you need to implement the Architecture API. The basic steps are:

```mermaid
flowchart LR
    subgraph "Architecture Implementation Steps"
        types["Define types<br>in archdefs.h"]
        api["Implement ArchAPI<br>in arch.h"]
        chipdb["Create ChipDB<br>generator"]
        pack["Implement<br>packing"]
        place["Customize<br>placement"]
        route["Customize<br>routing"]
        bitstream["Implement<br>bitstream gen"]
    end
    
    types --> api
    api --> chipdb
    chipdb --> pack
    pack --> place
    place --> route
    route --> bitstream
```

1. Define architecture-specific types in `archdefs.h`
   - `BelId`, `WireId`, `PipId`, etc.
   - Delay type (`delay_t`)
   - Architecture-specific cell and net info

2. Implement the Architecture API in `arch.h`
   - Constructor taking architecture arguments
   - Methods to query and manipulate resources
   - Timing models for delay calculation
   - Design flow methods (pack, place, route)

3. Create a ChipDB generator
   - Parse vendor device database
   - Generate BBA (Binary Blob Archive) files
   - Compile with bbasm into binary ChipDB

4. Implement architecture-specific algorithms
   - Packing strategy
   - Placement constraints
   - Routing rules

For a complete guide to implementing a new architecture, see [Architecture API](#6.1).

Sources: [docs/archapi.md]()

## Python Integration

Nextpnr provides Python bindings that allow accessing and manipulating designs programmatically. These bindings are generated using SWIG and provide access to most of the C++ API.

Example Python script showing design inspection:

```python
# Access cells and their properties
for cell, cinfo in sorted(ctx.cells, key=lambda x: x.first):
    print("Cell {} : {}".format(cell, cinfo.type))
    print("\tPorts:")
    for port, pinfo in sorted(cinfo.ports, key=lambda x: x.first):
        dir = (" <-- ", " --> ", " <-> ")[int(pinfo.type)]
        if pinfo.net is not None:
            print("\t\t{} {} {}".format(port, dir, pinfo.net.name))
```

Key features available through Python:
- Design inspection and modification
- Custom design rule checks
- Design transformation scripts
- Integration with other tools
- Custom placement or routing strategies

For more information, see [Python Bindings](#6.2).

Sources: [python/dump_design.py](), [generic/arch_pybindings.h]()

## Testing and Debugging

### Testing Framework

Nextpnr has multiple levels of testing:

1. Architecture checks: Basic functionality tests
   ```bash
   ./nextpnr-ice40 --hx8k --test
   ```

2. Regression tests: Function-specific tests by architecture
   ```bash
   make -C tests/ice40/regressions
   ```

3. End-to-end tests: Complete design flow tests
   ```bash
   cd ice40/smoketest/attosoc && ./smoketest.sh
   ```

The continuous integration system runs these tests for all supported architectures on each pull request.

Sources: [.github/workflows/arch_ci.yml](), [ice40/smoketest/attosoc/smoketest.sh]()

### Debugging Techniques

- Use `ctx->debug` to enable verbose logging
- Use `log_*` functions for consistent logging:
  ```cpp
  log_info("Processing net %s\n", ctx->nameOf(net));
  log_warning("Timing constraint not met\n");
  log_error("Invalid configuration\n");
  ```
- Use the GUI to visualize designs and routing results
- Use Python scripts for custom analysis

### Visualization Tools

Nextpnr includes tools for visualizing routing congestion and other metrics:
- `python/plot_congestion_by_coordinate.py`: Creates heatmaps of routing congestion
- `python/plot_congestion_by_wiretype.py`: Analyzes congestion by wire types

Sources: [python/plot_congestion_by_coordinate.py](), [python/plot_congestion_by_wiretype.py]()

## Architecture Support

Nextpnr supports multiple FPGA architectures through the Architecture API. Currently supported architectures include:

| Architecture | Description | Vendor | Status |
|--------------|-------------|--------|--------|
| ice40        | iCE40 FPGAs | Lattice | Stable |
| ecp5         | ECP5 FPGAs  | Lattice | Stable |
| nexus        | Nexus FPGAs | Lattice | Stable |
| machxo2      | MachXO2 FPGAs | Lattice | Stable |
| mistral      | Cyclone V FPGAs | Intel | In development |
| himbaechel   | Meta-architecture | Various | In development |
| generic      | Architecture-independent | None | Reference |

Each architecture implementation is in its own directory and has specific build requirements.

Sources: [.github/workflows/arch_ci.yml]()

## Contributing

### Development Workflow

1. Fork the repository
2. Create a branch for your changes
3. Make your changes and add tests
4. Run tests to ensure everything works
5. Submit a pull request

### Continuous Integration

Nextpnr uses GitHub Actions for CI. The workflow in `.github/workflows/arch_ci.yml` tests all supported architectures automatically when a pull request is submitted.

Sources: [.github/workflows/arch_ci.yml]()

## GUI System

Nextpnr includes a Qt-based GUI for visualizing and interacting with designs.

```mermaid
classDiagram
    BaseMainWindow <|-- ArchMainWindow
    BaseMainWindow o-- DesignWidget
    BaseMainWindow o-- FPGAViewWidget
    BaseMainWindow o-- Context
    
    class BaseMainWindow {
        -DesignWidget designview
        -FPGAViewWidget fpgaView
        +open_json()
        +save_json()
        +pack()
        +place()
        +route()
    }
    
    class DesignWidget {
        -treeModel
        -propertyEditor
        +updateTree()
        +onSelectionChanged()
    }
    
    class FPGAViewWidget {
        -lineShader
        -quadTree
        +pickElement()
        +onSelectedArchItem()
    }
```

Key components:
- `BaseMainWindow`: Main application window with menus and actions
- `DesignWidget`: Tree view of the design hierarchy
- `FPGAViewWidget`: Interactive visualization of the FPGA layout
- Architecture-specific extensions through `ArchMainWindow`

The GUI is optional and can be disabled with `-DBUILD_GUI=OFF` during build configuration.

Sources: [diagrams provided in prompt]()

## Summary

This guide has provided an overview of the nextpnr codebase organization, architecture, and key interfaces for developers. For more detailed information, refer to the specialized guides on Architecture API, Python Bindings, and the Testing Framework.

The nextpnr design emphasizes:
1. A modular architecture with a clean separation between core algorithms and architecture-specific implementations
2. A comprehensive API for supporting different FPGA architectures
3. Multiple interfaces (CLI, GUI, Python) for different usage scenarios
4. A robust design flow from netlist to bitstream

---

# Page: Architecture API

# Architecture API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/kernel/arch_api.h](common/kernel/arch_api.h)
- [common/kernel/base_arch.h](common/kernel/base_arch.h)
- [common/route/router1.cc](common/route/router1.cc)
- [common/route/router2.cc](common/route/router2.cc)
- [docs/archapi.md](docs/archapi.md)
- [ecp5/arch.cc](ecp5/arch.cc)
- [ecp5/arch.h](ecp5/arch.h)
- [ecp5/arch_place.cc](ecp5/arch_place.cc)
- [ecp5/archdefs.h](ecp5/archdefs.h)
- [ecp5/bitstream.cc](ecp5/bitstream.cc)
- [ecp5/cells.cc](ecp5/cells.cc)
- [ecp5/cells.h](ecp5/cells.h)
- [ecp5/globals.cc](ecp5/globals.cc)
- [ecp5/globals.h](ecp5/globals.h)
- [ecp5/lpf.cc](ecp5/lpf.cc)
- [ecp5/pack.cc](ecp5/pack.cc)
- [generic/arch.cc](generic/arch.cc)
- [generic/arch.h](generic/arch.h)
- [generic/arch_pybindings.cc](generic/arch_pybindings.cc)
- [generic/archdefs.h](generic/archdefs.h)
- [ice40/arch.cc](ice40/arch.cc)
- [ice40/arch.h](ice40/arch.h)
- [ice40/archdefs.h](ice40/archdefs.h)
- [python/plot_congestion_by_coordinate.py](python/plot_congestion_by_coordinate.py)
- [python/plot_congestion_by_wiretype.py](python/plot_congestion_by_wiretype.py)

</details>



The Architecture API is the core interface that enables nextpnr to support multiple FPGA architectures within a consistent framework. It defines the contract between architecture-specific implementations and the shared placement and routing algorithms. This page documents the API structure, required components, and implementation patterns for developers who need to understand the existing architecture implementations or create new ones.

For information on specific architecture implementations like ECP5 or iCE40, see their respective wiki pages in section [3](#3).

## Overview of the Architecture API

The Architecture API provides a set of consistent methods and types that abstract FPGA resources (Bels, Wires, Pips) and their relationships, allowing the core algorithms of nextpnr to operate on different FPGA architectures without requiring architecture-specific code.

```mermaid
classDiagram
    Context <|-- ArchAPI
    ArchAPI <|-- BaseArch
    BaseArch <|-- ECP5Arch
    BaseArch <|-- iCE40Arch
    BaseArch <|-- GenericArch
    BaseArch <|-- OtherArchs
    
    class Context {
        +cells
        +nets
        +attrs
        +settings
    }
    
    class ArchAPI {
        <<interface>>
        +getBelByName()
        +getWireByName()
        +getPipByName()
        +getBelPins()
        +and many more...
    }
    
    class BaseArch {
        +default implementations
        +selectively override as needed
    }
    
    class ECP5Arch {
        +concrete implementations
    }
    
    class iCE40Arch {
        +concrete implementations
    }
    
    class GenericArch {
        +concrete implementations
    }
    
    note for ArchAPI "Pure virtual interface"
    note for BaseArch "Optional base with default implementations"
    note for ECP5Arch "Architecture-specific implementation"
```

Sources: [common/kernel/arch_api.h](), [common/kernel/base_arch.h](), [ecp5/arch.h](), [ice40/arch.h](), [generic/arch.h]()

## Core Components

At the heart of the Architecture API are several key components:

```mermaid
graph TD
    archapi["Architecture API"]
    basecomp["Key Base Components"]
    archclasses["Architecture Class Hierarchy"]
    ranges["Range Types"]
    archdefs["Architecture-Specific Types"]
    
    archapi --> basecomp
    archapi --> archclasses
    archapi --> ranges
    archapi --> archdefs
    
    basecomp --> belid["BelId (Bel Identifier)"]
    basecomp --> wireid["WireId (Wire Identifier)"]
    basecomp --> pipid["PipId (Pip Identifier)"]
    basecomp --> groupid["GroupId (Group Identifier)"]
    basecomp --> decalid["DecalId (Graphical Element)"]
    
    archclasses --> context["Context"]
    archclasses --> archapi_class["ArchAPI<ArchRanges>"]
    archclasses --> basearch["BaseArch<ArchRanges>"]
    archclasses --> arch["Concrete Arch Implementation"]
    
    context --> archapi_class
    archapi_class --> basearch
    basearch --> arch

    ranges --> archranges["ArchRanges"]
    ranges --> basearchranges["BaseArchRanges"]
    
    basearchranges --> archranges

    archdefs --> delay_t["delay_t"]
    archdefs --> bel_wire_pip["BelId, WireId, PipId"]
    archdefs --> archnetinfo["ArchNetInfo"]
    archdefs --> archcellinfo["ArchCellInfo"]
```

Sources: [ecp5/archdefs.h](), [ice40/archdefs.h](), [generic/archdefs.h](), [common/kernel/arch_api.h](), [common/kernel/base_arch.h]()

### Required Types

Every architecture implementation must define certain types in its `archdefs.h` file:

| Type | Purpose | Requirements |
|------|---------|--------------|
| `delay_t` | Data type for timing delays | Scalar type (integer or float) |
| `BelId` | Identifies a basic element of logic | Must define null value, ==, !=, <, and hash() |
| `WireId` | Identifies a wire/connection | Must define null value, ==, !=, <, and hash() |
| `PipId` | Identifies a programmable interconnect point | Must define null value, ==, !=, <, and hash() |
| `GroupId` | Identifies a group of elements | Must define null value, ==, !=, and hash() |
| `DecalId` | Identifies a graphical element | Must define null value, ==, !=, and hash() |
| `ArchNetInfo` | Architecture-specific net data | Can be empty struct if not needed |
| `ArchCellInfo` | Architecture-specific cell data | Can be empty struct if not needed |

Sources: [ecp5/archdefs.h:30-222](), [ice40/archdefs.h:30-170](), [docs/archapi.md:42-76]()

### ArchRanges

One of the key flexibility mechanisms in the Architecture API is the `ArchRanges` struct, which defines the return types for various iteration methods. This allows each architecture to use its own specialized container types.

Example from ECP5:

```cpp
struct ArchRanges : BaseArchRanges
{
    using ArchArgsT = ArchArgs;
    // Bels
    using AllBelsRangeT = BelRange;
    using TileBelsRangeT = BelRange;
    using BelPinsRangeT = std::vector<IdString>;
    // Wires
    using AllWiresRangeT = WireRange;
    using DownhillPipRangeT = PipRange;
    using UphillPipRangeT = PipRange;
    using WireBelPinRangeT = BelPinRange;
    // Pips
    using AllPipsRangeT = AllPipRange;
};
```

Sources: [ecp5/arch.h:431-445](), [ice40/arch.h:381-395](), [generic/arch.h:131-161](), [docs/archapi.md:9-32]()

## Inheritance Structure and Implementation Options

When implementing an architecture, developers have two main options:

1. Inherit from `ArchAPI<ArchRanges>` (pure virtual interface) and implement all required methods
2. Inherit from `BaseArch<ArchRanges>` (provides default implementations) and only override when needed

Most architecture implementations choose the second option, as it reduces the amount of code needed.

### Key Architecture API Methods

The Architecture API includes a large number of methods for querying and manipulating FPGA elements. Here are some of the most important categories:

```mermaid
graph TD
    subgraph "General Methods"
        general["General Architecture Methods"]
        general --> getChipName["getChipName()"]
        general --> archArgs["archArgs()"]
        general --> archArgsToId["archArgsToId()"]
        general --> getGridDimX["getGridDimX()"]
        general --> getGridDimY["getGridDimY()"]
    end
    
    subgraph "Bel Methods"
        bels["Bel Query and Manipulation"]
        bels --> getBelByName["getBelByName()"]
        bels --> getBelName["getBelName()"]
        bels --> getBelType["getBelType()"]
        bels --> getBelLocation["getBelLocation()"]
        bels --> getBelPins["getBelPins()"]
        bels --> getBels["getBels()"]
        bels --> getBelsByTile["getBelsByTile()"]
        bels --> checkBelAvail["checkBelAvail()"]
        bels --> bindBel["bindBel()"]
        bels --> unbindBel["unbindBel()"]
    end
    
    subgraph "Wire Methods"
        wires["Wire Query and Manipulation"]
        wires --> getWireByName["getWireByName()"]
        wires --> getWireName["getWireName()"]
        wires --> getWireType["getWireType()"]
        wires --> getWires["getWires()"]
        wires --> getWireDelay["getWireDelay()"]
        wires --> checkWireAvail["checkWireAvail()"]
        wires --> bindWire["bindWire()"]
        wires --> unbindWire["unbindWire()"]
    end
    
    subgraph "Pip Methods"
        pips["Pip Query and Manipulation"]
        pips --> getPipByName["getPipByName()"]
        pips --> getPipName["getPipName()"]
        pips --> getPipType["getPipType()"]
        pips --> getPips["getPips()"]
        pips --> getPipDelay["getPipDelay()"]
        pips --> checkPipAvail["checkPipAvail()"]
        pips --> bindPip["bindPip()"]
        pips --> unbindPip["unbindPip()"]
    end
```

Sources: [docs/archapi.md:86-591](), [common/kernel/arch_api.h]()

## Architecture Implementation File Structure

When implementing a new architecture, you'll typically need to create the following files:

1. `archdefs.h` - Defines the required types like `BelId`, `WireId`, etc.
2. `arch.h` - Declares the `Arch` class and its methods
3. `arch.cc` - Implements the `Arch` class methods
4. Additional support files for specific features (e.g., bitstream generation, cell mapping)

Here's a typical implementation pattern:

```mermaid
graph TD
    archdefs["archdefs.h"]
    archh["arch.h"]
    archcc["arch.cc"]
    support["Support Files"]
    
    archdefs --> archh
    archh --> archcc
    archcc --> support
    
    archdefs --> types["Required Types:
    - delay_t
    - BelId, WireId, PipId
    - GroupId, DecalId
    - ArchNetInfo, ArchCellInfo"]
    
    archh --> archranges["ArchRanges Definition"]
    archh --> archargs["ArchArgs Structure"]
    archh --> archclass["Arch Class Declaration"]
    
    archcc --> methods["Method Implementations:
    - getBelByName, getBelName
    - getWireByName, getWireName
    - getPipByName, getPipName
    - etc."]
```

Sources: [ecp5/archdefs.h](), [ecp5/arch.h](), [ecp5/arch.cc](), [ice40/archdefs.h](), [ice40/arch.h](), [ice40/arch.cc]()

## Data Structures and Resource Representation

Each architecture typically implements the following main data structures to represent FPGA resources:

```mermaid
graph TD
    beldata["Bel Data Structure"]
    wiredata["Wire Data Structure"]
    pipdata["Pip Data Structure"]
    groupdata["Group Data Structure"]
    
    beldata --> belid["BelId"]
    beldata --> belinfo["BelInfo/BelData"]
    beldata --> belname["Bel Name Mapping"]
    beldata --> belloc["Bel Location Mapping"]
    
    wiredata --> wireid["WireId"]
    wiredata --> wireinfo["WireInfo/WireData"]
    wiredata --> wirename["Wire Name Mapping"]
    
    pipdata --> pipid["PipId"]
    pipdata --> pipinfo["PipInfo/PipData"]
    pipdata --> pipname["Pip Name Mapping"]
    
    groupdata --> groupid["GroupId"]
    groupdata --> groupinfo["GroupInfo"]
    groupdata --> groupname["Group Name Mapping"]
```

For example, the ECP5 architecture defines structures like `BelInfoPOD`, `WireInfoPOD`, and `PipInfoPOD` to store information about these resources.

Sources: [ecp5/arch.h:35-87](), [ice40/arch.h:34-95](), [generic/arch.h:46-98]()

## Creating a New Architecture

To implement a new FPGA architecture in nextpnr, you should:

1. Define the required types in `archdefs.h`
2. Create an `ArchRanges` struct inheriting from `BaseArchRanges`
3. Implement the `Arch` class inheriting from `BaseArch<ArchRanges>`
4. Implement all required methods or override default implementations as needed
5. Create any additional supporting files needed for architecture-specific tasks

The `generic` architecture provides a good template for creating a new architecture, as it implements a simple version of all required methods.

## Architecture API and Core Algorithms

The Architecture API serves as the interface between architecture-specific code and the core placement and routing algorithms:

```mermaid
graph TD
    input["Input (JSON Netlist)"] --> ctx["Context"]
    ctx --> pack["Pack()"]
    ctx --> place["Place()"]
    ctx --> route["Route()"]
    
    pack --> arch["Architecture API"]
    place --> arch
    route --> arch
    
    arch --> bitstream["Bitstream Generation"]
    
    subgraph "Core Algorithms"
        pack
        place
        route
    end
    
    subgraph "Architecture Implementation"
        arch
        bitstream
    end
```

Sources: [ecp5/arch.cc:636-709](), [ice40/arch.cc:644-742](), [common/route/router1.cc](), [common/route/router2.cc]()

## Conclusion

The Architecture API is a flexible and powerful system that allows nextpnr to support multiple FPGA architectures through a common interface. By implementing this API, developers can add support for new FPGA architectures without modifying the core placement and routing algorithms.

Existing architecture implementations like ECP5 and iCE40 provide good examples of how to implement the API for real-world FPGA architectures, while the generic architecture provides a simpler example that can serve as a template for new implementations.

Sources: [docs/archapi.md](), [ecp5/arch.h](), [ecp5/arch.cc](), [ice40/arch.h](), [ice40/arch.cc](), [generic/arch.h](), [generic/arch.cc]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generic/arch_pybindings.h](generic/arch_pybindings.h)
- [generic/examples/write_fasm.py](generic/examples/write_fasm.py)
- [python/dump_design.py](python/dump_design.py)

</details>



This page documents the Python bindings in nextpnr, which allow users to access and manipulate nextpnr's functionality through Python scripts. Python bindings provide a powerful interface for automating design tasks, implementing custom algorithms, and extending nextpnr's capabilities. For information about the general architecture API, see [Architecture API](#6.1).

## Overview

The Python bindings in nextpnr expose the core functionality of the tool to Python, allowing users to:

- Access and navigate design data
- Control the design flow (packing, placement, routing)
- Implement custom algorithms 
- Generate specialized outputs
- Extend the tool without modifying C++ code

```mermaid
graph TD
    subgraph "nextpnr Core"
        ctx["Context"] --- design["Design Model"]
        design --- cells["Cells"]
        design --- nets["Nets"]
        design --- timing["Timing Analysis"]
    end
    
    subgraph "Python Bindings"
        py_wrapper["C++ Python Wrapper Layer"]
        py_api["Exposed Python API"]
        py_wrapper --- py_api
    end
    
    subgraph "Python Usage Methods"
        cli_script["Command Line Scripts"]
        gui_console["GUI Python Console"]
        custom_alg["Custom Algorithms"]
        output_gen["Output Generation"]
    end
    
    ctx --- py_wrapper
    py_api --- cli_script
    py_api --- gui_console
    py_api --- custom_alg
    py_api --- output_gen
```

Sources: [generic/arch_pybindings.h]()

## Building with Python Support

Python support in nextpnr is optional and must be specifically enabled during the build configuration.

### Build Configuration

To enable Python bindings, use the `BUILD_PYTHON` option with CMake:

```
cmake -DBUILD_PYTHON=ON [other options] ..
```

This will compile nextpnr with Python binding support for all the enabled architectures.

## Using Python with nextpnr

There are three main ways to use Python with nextpnr:

1. **Command-line scripting**: Running Python scripts that interact with nextpnr
2. **GUI Python console**: Using the interactive Python tab in the GUI
3. **Custom flow scripts**: Creating Python scripts that control the entire design flow

### Command-line Script Execution

Python scripts can be executed from the command line using the `--run` option:

```
nextpnr-<arch> --json design.json [other options] --run script.py
```

The script will have access to the global `ctx` variable, which is the main Context object representing the design.

Example from dump_design.py:

```
nextpnr-ice40 --json ice40/blinky.json --run python/dump_design.py
```

Sources: [python/dump_design.py:1-1]()

### GUI Python Console

The GUI includes a Python console tab that provides an interactive environment for executing Python commands. This allows for interactive exploration and manipulation of the design.

```mermaid
classDiagram
    class PythonTab {
        +executeCommand()
        +loadScript()
        +saveScript()
    }
    
    class BaseMainWindow {
        -PythonTab console
        +contextObject
    }
    
    BaseMainWindow o-- PythonTab : contains
    PythonTab --> "1" Context : accesses
    
    note for PythonTab "Interactive Python console\nin GUI environment"
```

Sources: [generic/arch_pybindings.h]()

## Python API Structure

The Python API exposes the nextpnr data model with a focus on the Context object, which serves as the entry point to access all design data.

```mermaid
classDiagram
    class Context {
        +dict cells
        +dict nets
        +dict attrs
        +dict settings
        +pack()
        +place()
        +route()
        +getBelByName()
        +getWireByName()
        +getPipByName()
    }
    
    class CellInfo {
        +str type
        +dict ports
        +dict attrs
        +dict params
        +BelId bel
    }
    
    class NetInfo {
        +str name
        +PortRef driver
        +list users
        +dict wires
    }
    
    class PortInfo {
        +str name
        +NetInfo net
        +int type
    }
    
    class BelId {
        +str toString()
    }
    
    class WireId {
        +str toString()
    }
    
    class PipId {
        +str toString()
    }
    
    Context --> CellInfo : contains
    Context --> NetInfo : contains
    CellInfo --> PortInfo : contains
    CellInfo --> BelId : placed at
    NetInfo --> WireId : routed via
    WireId --> PipId : connected by
```

Sources: [generic/arch_pybindings.h:31-106](), [python/dump_design.py:2-25]()

### Key Objects in the Python API

| Object | Description | Example Usage |
|--------|-------------|---------------|
| `Context` | Main entry point to all design data | `ctx.cells`, `ctx.pack()` |
| `CellInfo` | Represents a cell in the design | `cinfo.type`, `cinfo.ports` |
| `NetInfo` | Represents a net in the design | `ninfo.name`, `ninfo.driver` |
| `PortInfo` | Represents a port on a cell | `pinfo.type`, `pinfo.net` |
| `BelId` | Identifies a Bel in the device | `cell.bel`, `ctx.getBelByName()` |
| `WireId` | Identifies a wire in the device | `ctx.getWireByName()` |
| `PipId` | Identifies a programmable interconnect point | `ctx.getPipByName()` |

Sources: [generic/arch_pybindings.h:31-106](), [python/dump_design.py:2-25]()

## String Conversion for FPGA Elements

The Python bindings include converters that allow translating between Python strings and nextpnr's internal object IDs. This allows for convenient use of human-readable names in Python scripts.

```python
# Example usage (not shown in provided files but inferred)
bel = ctx.getBelByName("X2Y3/lut0")  # String to BelId
wire_name = ctx.getWireName(wire_id)  # WireId to string
```

The conversion system supports the following types:
- BelId
- WireId
- PipId
- BelPin

Sources: [generic/arch_pybindings.h:31-106]()

## Example Usage Patterns

### Iterating through Design Elements

```python
# Iterate through cells in design
for cell, cinfo in sorted(ctx.cells, key=lambda x: x.first):
    print("Cell {} : {}".format(cell, cinfo.type))
    
    # Access ports
    for port, pinfo in sorted(cinfo.ports, key=lambda x: x.first):
        # Check port direction
        dir = (" <-- ", " --> ", " <-> ")[int(pinfo.type)]
        
        # Access connected net
        if pinfo.net is not None:
            print("\t\t{} {} {}".format(port, dir, pinfo.net.name))
```

Sources: [python/dump_design.py:2-9]()

### Accessing Cell Properties

```python
# Access cell attributes
if len(cinfo.attrs) > 0:
    print("\tAttrs:")
    for attr, val in cinfo.attrs:
        print("\t\t{}: {}".format(attr, val))

# Access cell parameters
if len(cinfo.params) > 0:
    print("\tParams:")
    for param, val in cinfo.params:
        if val.isdigit():
            val = bin(int(val))[2:]
            val = "{}'b{}".format(len(val), val)
        print("\t\t{}: {}".format(param, val))
```

Sources: [python/dump_design.py:10-21]()

### Placement Access

```python
# Check if cell is placed
if cinfo.bel is not None:
    print("\tBel: {}".format(cinfo.bel))
```

Sources: [python/dump_design.py:23-24]()

## Advanced Example: FASM Output Generation

The Python bindings can be used for generating specialized output formats. The `write_fasm.py` example shows how to generate FPGA Assembly (FASM) output from a design:

```python
def write_fasm(ctx, paramCfg, f):
    # Iterate through nets and write PIP connections
    for nname, net in sorted(ctx.nets, key=lambda x: str(x[1].name)):
        print("# Net %s" % nname, file=f)
        for wire, pip in sorted(net.wires, key=lambda x: str(x[1])):
            if pip.pip is not None:
                print("%s" % pip.pip, file=f)
        print("", file=f)
    
    # Iterate through cells and write parameter configurations
    for cname, cell in sorted(ctx.cells, key=lambda x: str(x[1].name)):
        print("# Cell %s at %s" % (cname, cell.bel), file=f)
        for param, val in sorted(cell.params, key=lambda x: str(x)):
            # Custom parameter handling logic
            cfg = paramCfg[(cell.type, param)]
            if not cfg.write:
                continue
            # Output parameter in FASM format
            # (implementation details omitted)
        print("", file=f)
```

Sources: [generic/examples/write_fasm.py:28-51]()

## Integration with Design Flow

Python scripts can be integrated at various points in the nextpnr design flow:

```mermaid
flowchart TD
    load["Load JSON netlist"] --> prepack["Pre-pack (Python)"]
    prepack --> pack["Pack"]
    pack --> preplace["Pre-place (Python)"]
    preplace --> place["Place"]
    place --> preroute["Pre-route (Python)"]
    preroute --> route["Route"]
    route --> postroute["Post-route (Python)"]
    postroute --> output["Generate output files"]
    
    class prepack,preplace,preroute,postroute highlight
    
    style prepack fill:#f5f5f5,stroke:#333,stroke-width:1px
    style preplace fill:#f5f5f5,stroke:#333,stroke-width:1px
    style preroute fill:#f5f5f5,stroke:#333,stroke-width:1px
    style postroute fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Python scripts can be used at any of these stages to:
- Perform design analysis
- Apply custom algorithms
- Make design modifications
- Generate reports
- Create specialized outputs

## Summary

The Python bindings in nextpnr provide a powerful way to access and extend the tool's functionality. By enabling users to write Python scripts that interact with the internal data structures, nextpnr becomes highly customizable and adaptable to specific needs.

Key benefits include:
- Access to the complete design model
- Ability to automate repetitive tasks
- Extension points for custom algorithms
- Generation of specialized output formats
- Integration with other Python tools and libraries

Sources: [generic/arch_pybindings.h](), [python/dump_design.py](), [generic/examples/write_fasm.py]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/build_common.sh](.github/ci/build_common.sh)
- [.github/ci/build_ecp5.sh](.github/ci/build_ecp5.sh)
- [.github/ci/build_generic.sh](.github/ci/build_generic.sh)
- [.github/ci/build_ice40.sh](.github/ci/build_ice40.sh)
- [.github/ci/build_machxo2.sh](.github/ci/build_machxo2.sh)
- [.github/ci/build_mistral.sh](.github/ci/build_mistral.sh)
- [.github/ci/build_nexus.sh](.github/ci/build_nexus.sh)
- [.github/ci/build_rust.sh](.github/ci/build_rust.sh)
- [.github/workflows/arch_ci.yml](.github/workflows/arch_ci.yml)
- [docs/nexus.md](docs/nexus.md)
- [ice40/smoketest/attosoc/smoketest.sh](ice40/smoketest/attosoc/smoketest.sh)

</details>



This page documents the testing infrastructure and methodologies used in the nextpnr codebase. The testing framework consists of various test types, from simple architecture tests to comprehensive flow tests, which collectively ensure the reliability and correctness of nextpnr's functionality across all supported architectures.

## Testing Architecture Overview

nextpnr employs a multi-layered testing approach to verify functionality at different levels, from unit tests to complete flow tests that simulate real-world usage scenarios.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        direction TB
        archtest["Architecture Tests\n(--test flag)"] --> unit["Unit Tests"]
        unit --> smoke["Smoke Tests"]
        smoke --> regression["Regression Tests"]
        regression --> flow["Flow Tests"]
    end

    subgraph "CI System"
        direction TB
        ci["GitHub Actions CI"] --> archjob["Architecture-specific\nBuild Jobs"]
        archjob --> deps["Dependency Setup"]
        deps --> build["Build nextpnr"]
        build --> runtests["Run Tests"]
        runtests --> archcheck["Run Architecture Check"]
    end

    archtest -.- archcheck
    unit -.- runtests
    smoke -.- runtests
    regression -.- runtests
    flow -.- runtests
```

Sources: [.github/workflows/arch_ci.yml:1-97](), [.github/ci/build_ice40.sh:1-28](), [.github/ci/build_ecp5.sh:1-25]()

## CI Testing Infrastructure

nextpnr uses GitHub Actions to automate testing across all supported architectures. The CI workflow builds and tests each architecture separately, ensuring that changes don't break functionality for any specific architecture.

### Workflow Structure

```mermaid
classDiagram
    class "ArchCI" {
        +matrix(arch)
        +build_steps()
        +cache_dependencies()
        +run_tests()
    }

    class "Architecture" {
        +get_dependencies()
        +build_nextpnr()
        +run_tests()
        +run_archcheck()
    }

    "ArchCI" --> "Architecture" : runs for each
    
    class "ice40" {
        +build unit tests
        +run smoketest
        +run regressions
    }
    
    class "ecp5" {
        +run regressions
    }
    
    class "generic" {
        +run flow tests
    }
    
    "Architecture" <|-- "ice40"
    "Architecture" <|-- "ecp5"
    "Architecture" <|-- "generic"
    "Architecture" <|-- "nexus"
    "Architecture" <|-- "machxo2"
    "Architecture" <|-- "himbaechel"
    "Architecture" <|-- "mistral"
    "Architecture" <|-- "rust"
```

Sources: [.github/workflows/arch_ci.yml:7-97]()

The CI workflow runs for all architectures in parallel, with each architecture having its own set of test steps defined in architecture-specific build scripts.

### Architecture Test Matrix

| Architecture | Unit Tests | Smoke Tests | Regression Tests | Flow Tests | Architecture Check |
|--------------|------------|-------------|------------------|------------|-------------------|
| ice40        | ✓          | ✓           | ✓                | ✗          | ✓                 |
| ecp5         | ✗          | ✗           | ✓                | ✗          | ✓                 |
| generic      | ✗          | ✗           | ✗                | ✓          | ✓                 |
| nexus        | ✗          | ✗           | ✗                | ✗          | ✓                 |
| machxo2      | ✗          | ✗           | ✗                | ✗          | ✓                 |
| himbaechel   | ✗          | ✗           | ✗                | ✗          | ✓                 |
| mistral      | ✗          | ✗           | ✗                | ✗          | ✓                 |
| rust         | ✗          | ✗           | ✗                | ✓          | ✓                 |

Sources: [.github/ci/build_ice40.sh:14-27](), [.github/ci/build_ecp5.sh:7-24](), [.github/ci/build_generic.sh:7-25](), [.github/ci/build_nexus.sh:7-23](), [.github/ci/build_machxo2.sh:7-24](), [.github/ci/build_mistral.sh:14-30](), [.github/ci/build_rust.sh:7-26]()

## Architecture Testing

Architecture tests are the most basic tests that verify the core functionality of each architecture implementation. These are run using the `--test` flag with the architecture-specific nextpnr binary.

```mermaid
flowchart TD
    subgraph "Architecture Test Process"
        starttest["nextpnr-{arch} --device {device} --test"] --> checkdb["Load and verify ChipDB"]
        checkdb --> chipres["Check chip resources"]
        chipres --> beltest["Test BEL enumeration"]
        beltest --> wiretest["Test wire connectivity"]
        wiretest --> piptest["Test PIP connectivity"]
        piptest --> endtest["Test passed"]
    end
```

Sources: [.github/ci/build_ice40.sh:22-27](), [.github/ci/build_ecp5.sh:20-24](), [.github/ci/build_nexus.sh:19-23](), [.github/ci/build_machxo2.sh:19-24](), [.github/ci/build_mistral.sh:26-30](), [.github/ci/build_generic.sh:20-25](), [.github/ci/build_rust.sh:20-26]()

### Architecture Check Examples

Each architecture specifies test devices to ensure compatibility:

| Architecture | Test Device Command |
|--------------|---------------------|
| ice40        | `./nextpnr-ice40 --hx8k --package ct256 --test`<br>`./nextpnr-ice40 --up5k --package sg48 --test` |
| ecp5         | `./nextpnr-ecp5 --um5g-25k --package CABGA381 --test` |
| nexus        | `./nextpnr-nexus --device LIFCL-40-9BG400CES --test` |
| machxo2      | `./nextpnr-machxo2 --device LCMXO2-1200HC-4SG32C --test`<br>`./nextpnr-machxo2 --device LCMXO3LF-6900C-6BG256C --test` |
| mistral      | `./nextpnr-mistral --device 5CEBA2F17A7 --test` |
| generic      | `./nextpnr-generic --uarch example --test` |

Sources: [.github/ci/build_ice40.sh:22-27](), [.github/ci/build_ecp5.sh:20-24](), [.github/ci/build_nexus.sh:19-23](), [.github/ci/build_machxo2.sh:19-24](), [.github/ci/build_mistral.sh:26-30](), [.github/ci/build_generic.sh:20-25]()

## Unit Testing

The ice40 architecture has dedicated unit tests built with the `-DBUILD_TESTS=on` CMake option. These tests verify the core functionality of the architecture implementation.

```mermaid
flowchart TD
    subgraph "Unit Tests"
        cmakeconf["CMake\n-DBUILD_TESTS=on"] --> buildtest["Build\nnextpnr-ice40-test"]
        buildtest --> runtest["Run\nnextpnr-ice40-test"]
        runtest --> unitresult["Test Results"]
    end
```

Sources: [.github/ci/build_ice40.sh:10-12](), [.github/ci/build_ice40.sh:17-18]()

To run the unit tests:

1. Build nextpnr with unit tests enabled:
   ```
   cmake .. -DARCH=ice40 -DBUILD_TESTS=on
   make nextpnr-ice40-test
   ```

2. Run the test binary:
   ```
   ./nextpnr-ice40-test
   ```

## Smoke Testing

Smoke tests are simple end-to-end tests that verify a complete flow from synthesis to simulation. The ice40 architecture includes a smoke test for the "attosoc" design.

```mermaid
flowchart LR
    subgraph "Smoke Test Flow"
        direction TB
        yosys["Yosys Synthesis\n(attosoc.v → attosoc.json)"] --> npnr["nextpnr Place & Route\n(attosoc.json → attosoc.asc)"]
        npnr --> icetime["Timing Analysis\n(icetime)"]
        npnr --> icebox["Verilog Generation\n(icebox_vlog)"]
        icebox --> iverilog["Simulation\n(iverilog)"]
        iverilog --> vvp["Simulation Run\n(vvp)"]
        vvp --> diff["Output Verification\n(diff output.txt golden.txt)"]
    end
```

Sources: [ice40/smoketest/attosoc/smoketest.sh:1-10]()

The smoke test script performs the following steps:
1. Synthesizes the design using Yosys
2. Places and routes the design using nextpnr
3. Performs timing analysis with icetime
4. Converts the placed and routed design back to Verilog
5. Simulates the design and verifies the output against a golden reference

## Regression Testing

Regression tests ensure that changes don't break existing functionality. Both ice40 and ecp5 architectures have regression test suites.

```mermaid
flowchart TD
    subgraph "Regression Test Structure"
        regrdir["tests/{arch}/regressions/"] --> makefile["Makefile"]
        regrdir --> testcases["Test Cases Directories"]
        testcases --> designfiles["Design Files\n(.v, .json, .pcf)"]
        testcases --> goldenfiles["Golden Reference Files"]
        makefile --> regrtargets["Test Targets"]
        regrtargets --> runall["Run All Tests"]
        regrtargets --> runone["Run Single Test"]
    end
```

Sources: [.github/ci/build_ice40.sh:19](), [.github/ci/build_ecp5.sh:17]()

To run regression tests:
```
make -j $(nproc) -C tests/ice40/regressions NPNR=/path/to/nextpnr-ice40
make -j $(nproc) -C tests/ecp5/regressions NPNR=/path/to/nextpnr-ecp5
```

## Flow Testing

Flow tests verify the complete nextpnr flow for the generic architecture. These tests ensure that the core functionality works correctly without architecture-specific features.

```mermaid
flowchart TD
    subgraph "Flow Test Process"
        flowdir["tests/generic/flow/"] --> runscript["run.sh"]
        runscript --> setenv["Set NPNR Environment Variable"]
        setenv --> synth["Synthesize Test Design"]
        synth --> pnr["Run Place & Route"]
        pnr --> verify["Verify Results"]
    end
```

Sources: [.github/ci/build_generic.sh:15-18](), [.github/ci/build_rust.sh:15-18]()

To run flow tests:
```
export NPNR=/path/to/nextpnr-generic
cd tests/generic/flow
./run.sh
```

## Adding New Tests

When adding new features or fixing bugs, it's recommended to add corresponding tests to ensure the functionality works correctly and continues to work in the future.

### Test Structure Guidelines

```mermaid
flowchart TD
    subgraph "Test Creation Process"
        feature["New Feature or Bug Fix"] --> testtype["Determine Test Type"]
        testtype --> unitnew["Unit Test\n(if testing isolated function)"]
        testtype --> smokenew["Smoke Test\n(if testing end-to-end flow)"]
        testtype --> regrnew["Regression Test\n(if fixing a bug)"]
        unitnew --> implement["Implement Test"]
        smokenew --> implement
        regrnew --> implement
        implement --> ci["Ensure CI Runs Test"]
        ci --> document["Document Test Purpose"]
    end
```

### Test Coverage Recommendations

1. **Unit Tests**: Write unit tests for critical functions and algorithms
2. **Architecture Tests**: Ensure architecture tests cover all device variants
3. **Regression Tests**: Create regression tests for fixed bugs
4. **Flow Tests**: Test complete flows for common use cases

## Debugging Failed Tests

When a test fails, the following steps can help identify and fix the issue:

1. Check the CI log for the specific error message
2. Reproduce the failure locally using the same command
3. Debug using additional logging or a debugger
4. Fix the issue and verify that the test passes

## Conclusion

The nextpnr testing framework ensures that all supported architectures work correctly and maintain compatibility with designs. By running tests at multiple levels, from simple architecture checks to complete flow tests, nextpnr maintains a high level of quality and reliability.

For information about developing new architectures, see [Architecture API](#6.1).