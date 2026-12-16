<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/nextpnr · page 2 Core Components · fetched 2026-11-19 -->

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

