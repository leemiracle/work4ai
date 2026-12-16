<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · page 4 Design Flow Stages · fetched 2026-11-19 -->

# Design Flow Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [include/ord/Design.h](include/ord/Design.h)
- [include/ord/OpenRoad.hh](include/ord/OpenRoad.hh)
- [include/ord/Timing.h](include/ord/Timing.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Design.cc](src/Design.cc)
- [src/Main.cc](src/Main.cc)
- [src/OpenRoad-py.i](src/OpenRoad-py.i)
- [src/OpenRoad.cc](src/OpenRoad.cc)
- [src/OpenRoad.i](src/OpenRoad.i)
- [src/OpenRoad.tcl](src/OpenRoad.tcl)
- [src/README.md](src/README.md)
- [src/Timing.cc](src/Timing.cc)
- [src/dbSta/CMakeLists.txt](src/dbSta/CMakeLists.txt)
- [src/dbSta/src/dbReadVerilog.tcl](src/dbSta/src/dbReadVerilog.tcl)
- [test/regression_tests.tcl](test/regression_tests.tcl)
- [test/timing_api.ok](test/timing_api.ok)
- [test/timing_api.py](test/timing_api.py)
- [test/timing_api_2.ok](test/timing_api_2.ok)
- [test/timing_api_2.py](test/timing_api_2.py)
- [test/timing_api_3.ok](test/timing_api_3.ok)
- [test/timing_api_3.py](test/timing_api_3.py)
- [test/timing_api_4.ok](test/timing_api_4.ok)
- [test/timing_api_4.py](test/timing_api_4.py)

</details>



This page provides an overview of the sequential design flow stages in OpenROAD that transform a synthesized netlist into a manufacturable GDSII layout. Each stage progressively refines the design database, adding physical implementation details while maintaining timing and design rule constraints.

For information about the OpenROAD application architecture and tool orchestration, see [Architecture and Application Core](#1.1). For details about the central database that stores the evolving design state, see [OpenDB Database](#2).

## Purpose and Scope

The design flow stages represent the physical implementation phase of digital design, operating on a technology-mapped netlist to produce a complete physical layout. OpenROAD implements a "No-Human-In-Loop" (NHIL) autonomous flow while also supporting manual intervention at each stage through Tcl and Python APIs.

The flow consists of six major stages:

1. **Floorplanning** - Define chip boundaries, place IO pins, and establish power distribution
2. **Placement** - Position standard cells and macros on the floorplan
3. **Clock Tree Synthesis** - Build clock distribution networks
4. **Routing** - Create metal interconnections between components
5. **Design Optimization** - Repair timing, DRC, and antenna violations
6. **Finishing** - Add metal fill and perform final verification

Each stage reads and writes to the shared `odb::dbDatabase`, progressively transforming it from an unplaced netlist to a fully routed design ready for tape-out.

## Design Flow Overview

### Sequential Stage Progression

The design flow follows a structured sequence where each stage depends on the outputs of previous stages. The diagram below shows the high-level progression:

```mermaid
flowchart TD
    Input["Synthesized Netlist<br/>(Verilog + Liberty + LEF)"]
    
    subgraph Flow["OpenROAD Design Flow"]
        FP["Floorplanning<br/>ifp::InitFloorplan<br/>ppl::IOPlacer"]
        PL["Placement<br/>gpl::Replace<br/>dpl::Opendp"]
        CTS["Clock Tree Synthesis<br/>cts::TritonCTS"]
        RT["Routing<br/>grt::GlobalRouter<br/>drt::TritonRoute"]
        OPT["Optimization<br/>rsz::Resizer<br/>ant::AntennaChecker"]
        FIN["Finishing<br/>fin::Finale<br/>rcx::Ext"]
    end
    
    Output["GDSII Layout"]
    
    Input --> FP
    FP --> PL
    PL --> OPT
    OPT --> CTS
    CTS --> OPT
    OPT --> RT
    RT --> OPT
    OPT --> FIN
    FIN --> Output
    
    FP -.->|"reads/writes"| DB[(odb::dbDatabase)]
    PL -.->|"reads/writes"| DB
    CTS -.->|"reads/writes"| DB
    RT -.->|"reads/writes"| DB
    OPT -.->|"reads/writes"| DB
    FIN -.->|"reads/writes"| DB
    
    DB -.->|"timing analysis"| STA[sta::dbSta]
```

Sources: [README.md:127-195](), [src/README.md:112-162]()

### Database State Progression

The design database evolves through distinct states as it flows through each stage:

```mermaid
stateDiagram-v2
    [*] --> Unplaced: read_lef, read_def
    
    Unplaced --> Floorplanned: initialize_floorplan<br/>place_pins
    note right of Floorplanned
        dbBlock has die area,
        core area, rows,
        IO pin locations
    end note
    
    Floorplanned --> GloballyPlaced: global_placement
    note right of GloballyPlaced
        dbInst locations set,
        not legalized
    end note
    
    GloballyPlaced --> DetailedPlaced: detailed_placement
    note right of DetailedPlaced
        dbInst locations legal,
        aligned to rows
    end note
    
    DetailedPlaced --> CTSComplete: clock_tree_synthesis
    note right of CTSComplete
        Clock buffers inserted,
        clock nets routed
    end note
    
    CTSComplete --> GloballyRouted: global_route
    note right of GloballyRouted
        Routing guides created,
        congestion managed
    end note
    
    GloballyRouted --> DetailedRouted: detailed_route
    note right of DetailedRouted
        dbWire segments created,
        DRC clean
    end note
    
    DetailedRouted --> Finished: metal_fill
    DetailedRouted --> Finished: extract_parasitics
    
    Finished --> [*]: write_def, write_gds
```

Sources: [README.md:164-195](), [src/OpenRoad.tcl:1-644]()

## Tool Orchestration

### OpenRoad Application Core

The `ord::OpenRoad` singleton orchestrates all design flow tools. Each tool is instantiated once during application initialization and accesses the shared database:

```mermaid
graph TB
    subgraph "Application Layer"
        OR["ord::OpenRoad<br/>singleton instance"]
    end
    
    subgraph "Shared Services"
        DB["odb::dbDatabase<br/>shared state"]
        STA["sta::dbSta<br/>timing analysis"]
        LOG["utl::Logger<br/>reporting"]
        STT["stt::SteinerTreeBuilder<br/>routing estimation"]
        EST["est::EstimateParasitics<br/>RC calculation"]
    end
    
    subgraph "Flow Stage Tools"
        IFP["ifp::InitFloorplan"]
        PPL["ppl::IOPlacer"]
        GPL["gpl::Replace"]
        DPL["dpl::Opendp"]
        CTS_T["cts::TritonCTS"]
        GRT["grt::GlobalRouter"]
        DRT["drt::TritonRoute"]
        RSZ["rsz::Resizer"]
        ANT["ant::AntennaChecker"]
        FIN["fin::Finale"]
    end
    
    OR --> DB
    OR --> STA
    OR --> LOG
    
    IFP --> DB
    IFP --> LOG
    
    PPL --> DB
    PPL --> STA
    PPL --> STT
    
    GPL --> DB
    GPL --> STA
    GPL --> GRT
    
    DPL --> DB
    DPL --> LOG
    
    CTS_T --> DB
    CTS_T --> STA
    CTS_T --> STT
    CTS_T --> RSZ
    
    GRT --> DB
    GRT --> STA
    GRT --> STT
    GRT --> ANT
    
    DRT --> DB
    DRT --> STT
    
    RSZ --> DB
    RSZ --> STA
    RSZ --> GRT
    RSZ --> DPL
    RSZ --> EST
    
    ANT --> DB
    
    FIN --> DB
```

Sources: [src/OpenRoad.cc:186-310](), [include/ord/OpenRoad.hh:136-299]()

### Tool Initialization Sequence

All design flow tools are instantiated during the `OpenRoad::init()` method, establishing dependencies between tools:

```mermaid
sequenceDiagram
    participant Main
    participant OR as ord::OpenRoad
    participant DB as odb::dbDatabase
    participant STA as sta::dbSta
    
    Main->>OR: init(tcl_interp)
    OR->>DB: create()
    OR->>STA: new dbSta(db, logger)
    
    Note over OR: Create utility services
    OR->>OR: stt_builder = new SteinerTreeBuilder
    OR->>OR: estimate_parasitics = new EstimateParasitics
    
    Note over OR: Create flow tools in dependency order
    OR->>OR: ioPlacer = new IOPlacer(db, logger)
    OR->>OR: opendp = new Opendp(db, logger)
    OR->>OR: global_router = new GlobalRouter(..., opendp)
    OR->>OR: resizer = new Resizer(..., global_router, opendp)
    OR->>OR: tritonCts = new TritonCTS(..., resizer)
    OR->>OR: replace = new Replace(..., resizer, global_router)
    OR->>OR: detailed_router = new TritonRoute(...)
    OR->>OR: antenna_checker = new AntennaChecker(...)
    
    Note over OR: Initialize Tcl commands
    OR->>OR: initTcl() for each tool
```

Sources: [src/OpenRoad.cc:186-310]()

## Iterative Refinement

The design flow is not strictly sequential. Many stages involve iterative refinement where later stages feed back to earlier stages:

### Optimization Loops

The `rsz::Resizer` tool performs iterative optimization at multiple points in the flow:

| Stage | Resizer Operation | Purpose |
|-------|------------------|---------|
| Post-placement | `repair_design` | Fix max slew, max cap, max fanout violations |
| Post-CTS | `repair_timing -setup` | Meet setup timing by sizing/buffering |
| Post-routing | `repair_timing -hold` | Meet hold timing with delay buffers |
| Optional | `recover_power` | Reduce power by downsizing non-critical paths |

Sources: [README.md:172-195]()

### Feedback Dependencies

```mermaid
graph LR
    subgraph "Iterative Loops"
        GPL["Global Placement<br/>gpl::Replace"]
        RSZ1["Resizer<br/>repair_design"]
        CTS["Clock Tree Synthesis<br/>cts::TritonCTS"]
        RSZ2["Resizer<br/>repair_timing -setup"]
        GRT["Global Routing<br/>grt::GlobalRouter"]
        ANT["Antenna Checker<br/>ant::AntennaChecker"]
        RSZ3["Resizer<br/>repair_timing -hold"]
    end
    
    GPL --> RSZ1
    RSZ1 -.->|"resizes cells"| GPL
    
    RSZ1 --> CTS
    CTS --> RSZ2
    RSZ2 -.->|"resizes cells"| CTS
    
    RSZ2 --> GRT
    GRT --> ANT
    ANT -.->|"inserts diodes/jumpers"| GRT
    
    GRT --> RSZ3
    RSZ3 -.->|"inserts buffers"| GRT
```

Sources: [README.md:172-195](), [src/rsz/README.md]() (inferred from context)

## Command Interface

### Tcl Commands

The design flow is typically executed through Tcl commands. Each stage has dedicated commands:

| Flow Stage | Primary Commands | Defined In |
|------------|-----------------|------------|
| Floorplanning | `initialize_floorplan`, `auto_place_pins` | `ifp::initInitFloorplan()`, `ppl::initIoplacer()` |
| Placement | `global_placement`, `detailed_placement` | `gpl::initReplace()`, `dpl::initOpendp()` |
| CTS | `clock_tree_synthesis` | `cts::initTritonCts()` |
| Routing | `global_route`, `detailed_route` | `grt::initTcl()`, `drt::initTcl()` |
| Optimization | `repair_design`, `repair_timing` | `rsz::initResizer()` |
| Finishing | `filler_placement`, `metal_fill` | `fin::initFinale()` |

Sources: [src/OpenRoad.cc:261-297](), [src/OpenRoad.tcl:1-644]()

### Example Flow Script

A typical flow script demonstrates the stage ordering and command usage:

```tcl
# 1. Floorplanning
initialize_floorplan -die_area "0 0 100 100" -core_area "10 10 90 90"
auto_place_pins -layer metal3

# 2. Placement
global_placement
detailed_placement

# 3. Post-placement optimization
repair_design

# 4. Clock Tree Synthesis
clock_tree_synthesis -root_buf BUFX4 -buf_list BUFX4

# 5. Post-CTS optimization
repair_timing -setup

# 6. Routing
global_route
detailed_route

# 7. Post-routing optimization
repair_timing -hold

# 8. Finishing
metal_fill
extract_parasitics
```

Sources: [test/regression_tests.tcl:1-27](), [src/README.md:112-162]()

## Database Checkpointing

### Reading and Writing Design State

At any point in the flow, the database state can be saved and restored:

```mermaid
flowchart LR
    subgraph "Save Points"
        S1["Post-placement<br/>write_db placed.odb"]
        S2["Post-CTS<br/>write_db cts.odb"]
        S3["Post-routing<br/>write_db routed.odb"]
    end
    
    subgraph "Resume Points"
        R1["read_db placed.odb<br/>Skip to CTS"]
        R2["read_db cts.odb<br/>Skip to routing"]
        R3["read_db routed.odb<br/>Skip to finishing"]
    end
    
    S1 -.-> R1
    S2 -.-> R2
    S3 -.-> R3
```

The `.odb` file format is OpenDB's native binary format containing the complete design state including:
- Technology (LEF layers, vias, sites)
- Library cells (LEF macros)
- Design netlist (instances, nets, pins)
- Physical placement (instance locations, orientations)
- Routing (wire segments, vias)

Sources: [src/OpenRoad.cc:537-583](), [src/OpenRoad.tcl:239-266]()

### Database Access Pattern

All flow stages follow a consistent pattern of database access:

```mermaid
sequenceDiagram
    participant Tool as Flow Stage Tool
    participant DB as odb::dbDatabase
    participant Block as odb::dbBlock
    participant STA as sta::dbSta
    
    Tool->>DB: getChip()
    DB->>Tool: dbChip*
    Tool->>Tool: getBlock()
    Tool->>Block: query instances/nets
    
    Note over Tool: Perform stage algorithm
    
    Tool->>Block: modify instances/nets
    Tool->>STA: updateTiming()
    STA->>Block: read design data
    STA->>Tool: return timing metrics
    
    Tool->>Tool: iterate if needed
```

Sources: [src/OpenRoad.cc:1-749](), [include/ord/OpenRoad.hh:136-299]()

## Related Documentation

- For detailed floorplanning procedures including die initialization and pin placement, see [Floorplanning](#4.1)
- For two-phase placement algorithms (global and detailed), see [Placement](#4.2)
- For clock distribution network construction, see [Clock Tree Synthesis](#4.3)
- For global and detailed routing algorithms, see [Routing](#4.4)
- For timing repair and optimization techniques, see [Design Optimization](#4.5)
- For the application initialization and tool management, see [Architecture and Application Core](#1.1)
- For database schema and object model details, see [Database Schema and Core API](#2.1)

Sources: [README.md:1-368](), [src/README.md:1-642]()

---

