<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/nextpnr · page 6 Developer Guide · fetched 2026-11-19 -->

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

