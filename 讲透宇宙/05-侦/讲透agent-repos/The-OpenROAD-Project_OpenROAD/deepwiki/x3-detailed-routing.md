<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · extra page Detailed Routing · fetched 2026-11-19 -->

# Detailed Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/drt/src/TritonRoute.cpp](src/drt/src/TritonRoute.cpp)
- [src/drt/src/TritonRoute.i](src/drt/src/TritonRoute.i)
- [src/drt/src/TritonRoute.tcl](src/drt/src/TritonRoute.tcl)
- [src/drt/src/db/tech/frConstraint.h](src/drt/src/db/tech/frConstraint.h)
- [src/drt/src/db/tech/frLayer.h](src/drt/src/db/tech/frLayer.h)
- [src/drt/src/db/tech/frTechObject.h](src/drt/src/db/tech/frTechObject.h)
- [src/drt/src/distributed/RoutingCallBack.h](src/drt/src/distributed/RoutingCallBack.h)
- [src/drt/src/distributed/RoutingJobDescription.h](src/drt/src/distributed/RoutingJobDescription.h)
- [src/drt/src/dr/FlexDR.cpp](src/drt/src/dr/FlexDR.cpp)
- [src/drt/src/dr/FlexDR.h](src/drt/src/dr/FlexDR.h)
- [src/drt/src/dr/FlexDR_end.cpp](src/drt/src/dr/FlexDR_end.cpp)
- [src/drt/src/dr/FlexDR_graphics.cpp](src/drt/src/dr/FlexDR_graphics.cpp)
- [src/drt/src/dr/FlexDR_init.cpp](src/drt/src/dr/FlexDR_init.cpp)
- [src/drt/src/dr/FlexDR_maze.cpp](src/drt/src/dr/FlexDR_maze.cpp)
- [src/drt/src/dr/FlexDR_rq.cpp](src/drt/src/dr/FlexDR_rq.cpp)
- [src/drt/src/dr/FlexGridGraph.cpp](src/drt/src/dr/FlexGridGraph.cpp)
- [src/drt/src/dr/FlexGridGraph.h](src/drt/src/dr/FlexGridGraph.h)
- [src/drt/src/dr/FlexGridGraph_maze.cpp](src/drt/src/dr/FlexGridGraph_maze.cpp)
- [src/drt/src/dr/FlexWavefront.h](src/drt/src/dr/FlexWavefront.h)
- [src/drt/src/frBaseTypes.h](src/drt/src/frBaseTypes.h)
- [src/drt/src/frRegionQuery.cpp](src/drt/src/frRegionQuery.cpp)
- [src/drt/src/gc/FlexGC.cpp](src/drt/src/gc/FlexGC.cpp)
- [src/drt/src/gc/FlexGC.h](src/drt/src/gc/FlexGC.h)
- [src/drt/src/gc/FlexGC_cut.cpp](src/drt/src/gc/FlexGC_cut.cpp)
- [src/drt/src/gc/FlexGC_eol.cpp](src/drt/src/gc/FlexGC_eol.cpp)
- [src/drt/src/gc/FlexGC_impl.h](src/drt/src/gc/FlexGC_impl.h)
- [src/drt/src/gc/FlexGC_inf.cpp](src/drt/src/gc/FlexGC_inf.cpp)
- [src/drt/src/gc/FlexGC_main.cpp](src/drt/src/gc/FlexGC_main.cpp)
- [src/drt/src/global.cpp](src/drt/src/global.cpp)
- [src/drt/src/global.h](src/drt/src/global.h)
- [src/drt/src/gr/FlexGR.h](src/drt/src/gr/FlexGR.h)
- [src/drt/src/gr/FlexGRCMap.h](src/drt/src/gr/FlexGRCMap.h)
- [src/drt/src/gr/FlexGRGridGraph.h](src/drt/src/gr/FlexGRGridGraph.h)
- [src/drt/src/gr/FlexGRGridGraph_maze.cpp](src/drt/src/gr/FlexGRGridGraph_maze.cpp)
- [src/drt/src/gr/FlexGRWavefront.h](src/drt/src/gr/FlexGRWavefront.h)
- [src/drt/src/gr/FlexGR_maze.cpp](src/drt/src/gr/FlexGR_maze.cpp)
- [src/drt/src/gr/FlexGR_rq.cpp](src/drt/src/gr/FlexGR_rq.cpp)
- [src/drt/src/io/io.cpp](src/drt/src/io/io.cpp)
- [src/drt/src/io/io.h](src/drt/src/io/io.h)
- [src/drt/src/io/io_parser_helper.cpp](src/drt/src/io/io_parser_helper.cpp)
- [src/drt/src/io/io_pin.cpp](src/drt/src/io/io_pin.cpp)
- [src/drt/src/rp/FlexRP.cpp](src/drt/src/rp/FlexRP.cpp)
- [src/drt/src/rp/FlexRP.h](src/drt/src/rp/FlexRP.h)
- [src/drt/src/rp/FlexRP_init.cpp](src/drt/src/rp/FlexRP_init.cpp)
- [src/drt/src/rp/FlexRP_prep.cpp](src/drt/src/rp/FlexRP_prep.cpp)
- [src/drt/src/ta/FlexTA.cpp](src/drt/src/ta/FlexTA.cpp)
- [src/drt/src/ta/FlexTA.h](src/drt/src/ta/FlexTA.h)
- [src/drt/src/ta/FlexTA_assign.cpp](src/drt/src/ta/FlexTA_assign.cpp)
- [src/drt/src/ta/FlexTA_end.cpp](src/drt/src/ta/FlexTA_end.cpp)
- [src/drt/src/ta/FlexTA_init.cpp](src/drt/src/ta/FlexTA_init.cpp)
- [src/drt/src/ta/FlexTA_rq.cpp](src/drt/src/ta/FlexTA_rq.cpp)
- [src/drt/test/fixture.cpp](src/drt/test/fixture.cpp)
- [src/drt/test/fixture.h](src/drt/test/fixture.h)
- [src/drt/test/gcTest.cpp](src/drt/test/gcTest.cpp)

</details>



## Purpose and Scope

This document describes **Detailed Routing** (TritonRoute/DRT), the final routing stage that produces manufacturing-correct metal routes and vias. Detailed routing takes global routing guides as input and generates actual wire geometries that satisfy all technology design rules (DRCs). The implementation is primarily contained in the `src/drt/` directory and is organized around an iterative search-and-repair framework with parallel worker-based execution.

For global routing that precedes this stage, see [4.4.1](#4.4.1). For track assignment (an intermediate optional stage), see [4.4.3](#4.4.3). For pin access point generation, see [4.4.3](#4.4.3).

**Sources**: [src/drt/src/TritonRoute.cpp:1-100](), [src/drt/src/dr/FlexDR.cpp:1-130]()

---

## High-Level Architecture

Detailed routing is orchestrated by the `TritonRoute` class, which coordinates multiple subsystems through an iterative flow. The architecture follows a controller-worker pattern where `FlexDR` manages the overall routing process and spawns multiple `FlexDRWorker` instances to route individual tiles in parallel.

```mermaid
graph TB
    subgraph "Entry Point"
        TR["TritonRoute<br/>(src/drt/src/TritonRoute.cpp)"]
    end
    
    subgraph "Routing Controller"
        FDR["FlexDR<br/>(src/drt/src/dr/FlexDR.cpp)"]
        Flow["FlexDRFlow<br/>State Machine"]
    end
    
    subgraph "Worker Pool"
        W1["FlexDRWorker<br/>Tile 1"]
        W2["FlexDRWorker<br/>Tile 2"]
        WN["FlexDRWorker<br/>Tile N"]
    end
    
    subgraph "Core Services"
        GG["FlexGridGraph<br/>Maze Routing Grid"]
        GC["FlexGC<br/>DRC Checker"]
        RQ["RegionQuery<br/>Spatial Index"]
    end
    
    subgraph "Database"
        ODB["OpenDB<br/>frDesign"]
        Parser["io::Parser<br/>I/O Handler"]
    end
    
    TR --> FDR
    FDR --> Flow
    FDR --> W1
    FDR --> W2
    FDR --> WN
    
    W1 --> GG
    W1 --> GC
    W1 --> RQ
    
    W2 --> GG
    W2 --> GC
    
    WN --> GG
    WN --> GC
    
    FDR --> Parser
    Parser --> ODB
    GC --> ODB
    
    style FDR fill:#f9f,stroke:#333
    style W1 fill:#bbf,stroke:#333
    style GG fill:#bfb,stroke:#333
    style GC fill:#bfb,stroke:#333
```

**Diagram**: Detailed Routing System Architecture

**Sources**: [src/drt/src/TritonRoute.cpp:68-90](), [src/drt/src/dr/FlexDR.cpp:109-130](), [src/drt/src/dr/FlexDR.h:79-212]()

---

## Core Components

### TritonRoute Main Controller

The `TritonRoute` class serves as the main entry point and orchestrator for the entire detailed routing flow. It manages the design database, coordinates sub-flows, and provides the TCL/Python API interface.

**Key Methods**:
- `detailed_route()`: Main entry point from TCL command
- `initDesign()`: Initialize design from OpenDB
- `initGuide()`: Process global routing guides
- `pa()`: Run pin access generation (FlexPA)
- `ta()`: Run track assignment (FlexTA) 
- `dr()`: Run detailed routing (FlexDR)

**Sources**: [src/drt/src/TritonRoute.cpp:68-90](), [src/drt/src/TritonRoute.tcl:1-50]()

### FlexDR - Detailed Routing Controller

`FlexDR` is the main controller class that manages the iterative detailed routing process. It divides the design into tiles, spawns workers for each tile, and coordinates multiple iterations of routing and DRC repair.

**Key Responsibilities**:
- Tile generation and work unit management
- Worker creation and parallelization
- Iteration control via `FlexDRFlow` state machine
- Violation tracking and reporting
- Distributed routing coordination (optional)

**Key Data Structures**:

```mermaid
classDiagram
    class FlexDR {
        -frDesign* design_
        -FlexDRViaData via_data_
        -FlexDRFlow* flow_state_machine_
        -int iter_
        -int numWorkUnits_
        +init()
        +main() int
        +searchRepair(SearchRepairArgs)
        +createWorker() FlexDRWorker
    }
    
    class SearchRepairArgs {
        +int size
        +int offset
        +int mazeEndIter
        +frUInt4 workerDRCCost
        +frUInt4 workerMarkerCost
        +RipUpMode ripupMode
        +bool followGuide
    }
    
    class FlexDRFlow {
        -State current_state_
        -bool last_iteration_effective_
        +determineNextFlow(context) State
        +getCurrentState() State
        +getFlowName() string
    }
    
    FlexDR --> SearchRepairArgs
    FlexDR --> FlexDRFlow
```

**Diagram**: FlexDR Class Structure

**Sources**: [src/drt/src/dr/FlexDR.h:79-212](), [src/drt/src/dr/FlexDR.cpp:109-130]()

### FlexDRWorker - Tile Routing Worker

Each `FlexDRWorker` instance is responsible for routing a specific rectangular tile of the design. Workers operate independently and in parallel, performing maze routing within their assigned region.

**Key Components**:

| Component | Purpose | File |
|-----------|---------|------|
| `routeBox_` | Routing tile boundary | FlexDR.h:340 |
| `extBox_` | Extended box for context | FlexDR.h:341 |
| `drcBox_` | DRC checking region | FlexDR.h:342 |
| `gridGraph_` | Maze routing grid | FlexDR.h:331 |
| `rq_` | Worker region query | FlexDR.h:332 |
| `nets_` | Nets to route in tile | FlexDR.h:421 |
| `markers_` | DRC violations | FlexDR.h:417 |

**Worker Flow**:

```mermaid
stateDiagram-v2
    [*] --> Init
    Init --> InitMarkers: Load previous violations
    InitMarkers --> CheckSkip: drIter > 0 && markers == 0
    CheckSkip --> Route: Continue
    CheckSkip --> Cleanup: Skip routing
    Route --> Maze: For each net
    Maze --> Maze: Route segments/vias
    Maze --> DRC: After routing
    DRC --> EndRoute: Check violations
    EndRoute --> Cleanup: Done
    Cleanup --> [*]: Return markers
```

**Diagram**: FlexDRWorker State Flow

**Sources**: [src/drt/src/dr/FlexDR.h:314-450](), [src/drt/src/dr/FlexDR.cpp:208-312]()

### FlexGridGraph - Maze Routing Grid

`FlexGridGraph` implements a 3D grid graph used for maze routing. Each grid point represents a potential routing location (x, y, layer), and edges represent valid routing moves between adjacent points.

**Grid Structure**:

```mermaid
graph LR
    subgraph "Grid Coordinates"
        X["xCoords_<br/>std::vector&lt;frCoord&gt;"]
        Y["yCoords_<br/>std::vector&lt;frCoord&gt;"]
        Z["zCoords_<br/>std::vector&lt;frLayerNum&gt;"]
    end
    
    subgraph "Node Storage"
        Nodes["nodes_<br/>std::vector&lt;Node&gt;"]
        Node["Node {<br/>isBlockedEast<br/>isBlockedNorth<br/>isBlockedUp<br/>hasGridCostEast<br/>hasGridCostNorth<br/>...}"]
    end
    
    subgraph "Cost Tracking"
        SrcCost["srcs_<br/>Pin sources"]
        DstCost["dsts_<br/>Pin targets"]
        PrevCost["prevDirs_<br/>Previous direction"]
    end
    
    X --> Nodes
    Y --> Nodes
    Z --> Nodes
    Nodes --> Node
    Node --> SrcCost
    Node --> DstCost
    Node --> PrevCost
```

**Diagram**: FlexGridGraph Data Structure

**Key Operations**:
- `getIdx(x, y, z)`: Convert coordinates to linear index
- `getMazeXIdx(coord)`, `getMazeYIdx(coord)`, `getMazeZIdx(lNum)`: Get grid indices
- `isBlocked(x, y, z, dir)`: Check if edge is blocked
- `addRouteShapeCostPlanar(idx)`, `addRouteShapeCostVia(idx)`: Update routing costs
- `getEdgeLength(x, y, z, dir)`: Get physical edge length

**Sources**: [src/drt/src/dr/FlexGridGraph.h:43-300](), [src/drt/src/dr/FlexGridGraph.cpp:1-100]()

### FlexGC - Design Rule Checker

`FlexGCWorker` performs comprehensive design rule checking (DRC) on the routed geometry. It detects spacing violations, minimum area violations, and other technology constraints.

**DRC Categories**:

| Rule Type | Constraint Class | Check Method |
|-----------|-----------------|--------------|
| Metal Spacing | `frSpacingConstraint` | `checkMetalSpacing_main()` |
| EOL Spacing | `frLef58SpacingEndOfLineConstraint` | `checkMetalSpacing_eol_main()` |
| Cut Spacing | `frCutSpacingConstraint` | `checkCutSpacing_main()` |
| Minimum Area | `frAreaConstraint` | `checkMetalShape_minArea()` |
| Minimum Width | `frMinWidthConstraint` | `checkMetalShape_minWidth()` |
| Via Enclosure | `frLef58EnclosureConstraint` | `checkMetalShape_lef58Enclosure()` |

**GC Worker Architecture**:

```mermaid
graph TB
    subgraph "Input"
        Shapes["gcShape objects<br/>from routing"]
        Nets["gcNet objects"]
    end
    
    subgraph "FlexGCWorker"
        Init["init()<br/>Build spatial indices"]
        Check["Impl::check()<br/>Run all DRC checks"]
        Report["reportDRC()<br/>Generate markers"]
    end
    
    subgraph "Checking Modules"
        MetalSpc["checkMetalSpacing_main()"]
        EOL["checkMetalSpacing_eol_main()"]
        CutSpc["checkCutSpacing_main()"]
        MinArea["checkMetalShape_minArea()"]
    end
    
    subgraph "Output"
        Markers["frMarker objects<br/>DRC violations"]
    end
    
    Shapes --> Init
    Nets --> Init
    Init --> Check
    Check --> MetalSpc
    Check --> EOL
    Check --> CutSpc
    Check --> MinArea
    MetalSpc --> Report
    EOL --> Report
    CutSpc --> Report
    MinArea --> Report
    Report --> Markers
```

**Diagram**: FlexGC Design Rule Checking Flow

**Sources**: [src/drt/src/gc/FlexGC_main.cpp:1-100](), [src/drt/src/gc/FlexGC_impl.h:1-50]()

### io::Parser - Database I/O Handler

The `io::Parser` class handles reading design data from OpenDB and writing routing results back. It converts between OpenDB representations and internal DRT data structures.

**Key Methods**:

| Method | Purpose |
|--------|---------|
| `readTechAndLibs(db)` | Load technology and standard cells |
| `readDesign(db)` | Load design netlist and routing |
| `setNets(block)` | Import net connectivity |
| `setVias(block)` | Import via definitions |
| `updateNetRouting(net, db_net)` | Read existing routing from OpenDB |
| `addNet(db_net)` | Create internal net representation |

**Wire Decoding Flow**:

The parser uses `odb::dbWireDecoder` to parse routing wires from OpenDB format:

```mermaid
sequenceDiagram
    participant Parser
    participant Decoder as odb::dbWireDecoder
    participant Net as frNet
    
    Parser->>Decoder: begin(wire)
    loop For each path segment
        Decoder->>Parser: PATH, LAYER
        Decoder->>Parser: POINT (begin)
        Decoder->>Parser: POINT (end)
        Parser->>Net: addShape(frPathSeg)
        Decoder->>Parser: VIA
        Parser->>Net: addVia(frVia)
    end
    Parser->>Decoder: END_DECODE
```

**Diagram**: Wire Parsing Sequence

**Sources**: [src/drt/src/io/io.cpp:55-100](), [src/drt/src/io/io.cpp:575-700]()

---

## Routing Flow

### Iteration Structure

Detailed routing uses an iterative search-and-repair approach controlled by the `FlexDRFlow` state machine. The flow adapts based on the number and type of violations remaining.

```mermaid
stateDiagram-v2
    [*] --> OPTIMIZATION
    
    OPTIMIZATION --> OPTIMIZATION: violations decreasing
    OPTIMIZATION --> STUBBORN: violations < 100 & stuck
    OPTIMIZATION --> GUIDES: violations not improving
    OPTIMIZATION --> SKIP: iterations exhausted
    
    STUBBORN --> STUBBORN: violations decreasing
    STUBBORN --> GUIDES: violations not improving
    STUBBORN --> SKIP: iterations exhausted
    
    GUIDES --> GUIDES: violations exist
    GUIDES --> SKIP: done
    
    SKIP --> [*]
    
    note right of OPTIMIZATION
        Default mode:
        - size=2 batches
        - ripup=ALL
        - followGuide=false
    end note
    
    note right of STUBBORN
        Focused tiles:
        - size=1 (single GCell)
        - target violation areas
        - ripup=NEARDRC
    end note
    
    note right of GUIDES
        Guide following:
        - followGuide=true
        - strict adherence
    end note
```

**Diagram**: FlexDRFlow State Machine

**Flow States**:

| State | Description | Tile Size | Ripup Mode |
|-------|-------------|-----------|------------|
| OPTIMIZATION | Normal routing with cost optimization | 2x2 GCells | ALL |
| STUBBORN | Target persistent violations in small tiles | 1x1 GCell | NEARDRC |
| GUIDES | Strict guide following mode | 2x2 GCells | ALL |
| SKIP | No more routing needed | - | - |

**Sources**: [src/drt/src/dr/FlexDR.cpp:213-252](), [src/drt/src/dr/FlexDR.h:214-252]()

### Single Iteration Execution

Each routing iteration processes the design in batches of tiles:

```mermaid
sequenceDiagram
    participant FlexDR
    participant Batch as Worker Batch
    participant Worker as FlexDRWorker
    participant GC as FlexGC
    
    FlexDR->>FlexDR: initGCell2BoundaryPin()
    loop For each batch
        FlexDR->>Batch: Create workers for tiles
        
        par Parallel routing
            Batch->>Worker: main(design)
            Worker->>Worker: init(design)
            Worker->>Worker: initNets()
            Worker->>Worker: initGridGraph()
            
            loop For each net
                Worker->>Worker: route_queue()
                Worker->>Worker: mazeNetInit()
                Worker->>Worker: routeNet()
            end
            
            Worker->>GC: check()
            GC-->>Worker: markers
            Worker->>Worker: end(design)
        end
        
        Batch-->>FlexDR: Completed workers
        FlexDR->>FlexDR: endWorkersBatch()
        FlexDR->>FlexDR: Update markers
    end
    
    FlexDR->>FlexDR: reportIterationViolations()
```

**Diagram**: Single Iteration Sequence

**Sources**: [src/drt/src/dr/FlexDR.cpp:707-728](), [src/drt/src/dr/FlexDR.cpp:208-312]()

### Worker Initialization

Before routing, each worker must initialize its local data structures:

**Initialization Steps**:

1. **Load existing routing** (`initNetObjs()`): Query design region for existing wires and vias
2. **Split geometry** (`initNetObjs_pathSeg()`): Divide routing into tile-local and external objects
3. **Build net list**: Determine which nets have pins or routing in this tile
4. **Initialize grid graph** (`initGridGraph()`): Set up maze routing grid with tracks
5. **Initialize markers** (`initMarkers()`): Load DRC violations from previous iteration
6. **Initialize costs** (`initMazeCost_()`): Set routing costs based on fixed shapes and blockages

**Sources**: [src/drt/src/dr/FlexDR_init.cpp:226-320](), [src/drt/src/dr/FlexDR_init.cpp:64-183]()

---

## Maze Routing Algorithm

### Grid Graph Representation

The maze routing operates on a 3D grid where:
- **X, Y dimensions**: Physical routing tracks on each layer
- **Z dimension**: Metal layers (routing layers only)
- **Edges**: Represent valid routing moves (horizontal, vertical, via up, via down)

**Grid Indexing**:

```cpp
// From FlexGridGraph.h
frMIdx getIdx(frMIdx xIdx, frMIdx yIdx, frMIdx zIdx) const {
    return (zIdx * yCoords_.size() + yIdx) * xCoords_.size() + xIdx;
}
```

**Cost Model**:

Each grid node and edge has associated costs:
- **Fixed shape cost**: Cost for routing near existing shapes (spacing constraints)
- **Route shape cost**: Cost for routing near other routed wires in this iteration
- **Marker cost**: High cost for areas with previous DRC violations
- **Via cost**: Cost penalty for using vias
- **Wrong-way cost**: Penalty for routing against preferred direction

**Sources**: [src/drt/src/dr/FlexGridGraph.h:150-200](), [src/drt/src/dr/FlexDR.h:82-94]()

### Path Search (A* Algorithm)

The router uses a modified A* search to find paths between pins:

```mermaid
graph TB
    subgraph "Wavefront Expansion"
        Start["Source pin<br/>FlexMazeIdx"]
        PQ["Priority Queue<br/>FlexWavefrontGrid"]
        Current["Current node"]
        Neighbors["Generate neighbors<br/>6 directions"]
        Cost["Calculate cost<br/>g + h"]
        Dest["Destination pin"]
    end
    
    Start --> PQ
    PQ --> Current
    Current --> Neighbors
    Neighbors --> Cost
    Cost -->|"Lower cost"| PQ
    Cost -->|"Reached"| Dest
    Current -->|"Not dest"| PQ
```

**Diagram**: A* Wavefront Search

**Search Process** (`FlexDRWorker::route_queue()`):

1. **Initialize sources**: Add all pin access points as sources
2. **Initialize destinations**: Mark target pins  
3. **Wavefront expansion**: 
   - Pop lowest-cost node from priority queue
   - For each of 6 directions (E, W, N, S, U, D):
     - Check if edge is blocked
     - Calculate path cost
     - Update if lower cost found
   - Add neighbors to queue
4. **Path reconstruction**: Backtrack from destination using `prevDirs_`

**Cost Calculation**:

```cpp
// Simplified from FlexDR_maze.cpp
frCost pathCost = 
    currentCost +                    // g: cost so far
    edgeLength +                     // physical wire length
    fixedShapeCost * FIXEDSHAPECOST + // spacing to fixed shapes
    routeShapeCost * ROUTESHAPECOST + // spacing to routed shapes  
    markerCost * MARKERCOST +        // previous violations
    viaCost * (isVia ? 1 : 0);       // via penalty

frCost heuristic = 
    manhattanDistance(current, dest); // h: estimated remaining

frCost totalCost = pathCost + heuristic;
```

**Sources**: [src/drt/src/dr/FlexDR_maze.cpp:1-100](), [src/drt/src/dr/FlexGridGraph_maze.cpp:1-50]()

### Rip-up and Reroute

When DRC violations occur, the router can rip up existing routing and reroute:

**Ripup Modes** (`RipUpMode` enum):

| Mode | Behavior |
|------|----------|
| `DRC` | Only rip up nets with DRC violations |
| `ALL` | Rip up all nets in the tile |
| `NEARDRC` | Rip up nets near DRC violations |
| `INCR` | Incremental mode, preserve initial routing |

**Ripup Process**:

1. **Mark nets for ripup**: Based on mode and markers
2. **Remove routing**: Delete pathsegs and vias from nets
3. **Update costs**: Remove route shape costs from grid
4. **Reroute**: Run maze routing again for affected nets

**Sources**: [src/drt/src/dr/FlexDR.cpp:196-208](), [src/drt/src/dr/FlexDR.h:358]()

---

## Design Rule Checking

### FlexGC Architecture

Design rule checking is performed by `FlexGCWorker` after routing. It builds spatial indices of all geometry and performs pairwise checks for violations.

```mermaid
graph TB
    subgraph "Geometry Collection"
        DR["Detailed routing<br/>shapes"]
        Fixed["Fixed shapes<br/>pins, blockages"]
        Polys["gcNet polygons<br/>per layer"]
    end
    
    subgraph "Spatial Indexing"
        RTree["RTree<br/>boost::geometry"]
        Edges["Polygon edges<br/>gcSegment"]
        Corners["Polygon corners<br/>gcCorner"]
    end
    
    subgraph "Rule Checking"
        MetalSpc["Metal spacing"]
        EOL["End-of-line"]
        MinArea["Minimum area"]
        CutSpc["Cut spacing"]
        Enclosure["Via enclosure"]
    end
    
    subgraph "Output"
        Markers["frMarker<br/>violations"]
    end
    
    DR --> Polys
    Fixed --> Polys
    Polys --> RTree
    Polys --> Edges
    Polys --> Corners
    
    RTree --> MetalSpc
    Edges --> EOL
    Corners --> EOL
    Polys --> MinArea
    RTree --> CutSpc
    RTree --> Enclosure
    
    MetalSpc --> Markers
    EOL --> Markers
    MinArea --> Markers
    CutSpc --> Markers
    Enclosure --> Markers
```

**Diagram**: FlexGC Architecture

**Sources**: [src/drt/src/gc/FlexGC_main.cpp:129-400](), [src/drt/src/gc/FlexGC_impl.h:1-100]()

### Constraint Classes

The DRC engine checks constraints defined in the technology:

```mermaid
classDiagram
    class frConstraint {
        <<abstract>>
        +typeId() frConstraintTypeEnum
        +report(logger)
    }
    
    class frSpacingConstraint {
        -frCoord minSpacing_
        +getMinSpacing()
    }
    
    class frLef58SpacingEndOfLineConstraint {
        -frCoord eolSpace_
        -frCoord eolWidth_
        -frCoord eolWithin_
        +getEolSpace()
    }
    
    class frAreaConstraint {
        -frUInt4 minArea_
        +getMinArea()
    }
    
    class frCutSpacingConstraint {
        -frCoord cutSpacing_
        -bool sameMask_
        +getCutSpacing()
    }
    
    class frLef58EnclosureConstraint {
        -frCoord overhang1_
        -frCoord overhang2_
        +getOverhang1()
    }
    
    frConstraint <|-- frSpacingConstraint
    frConstraint <|-- frLef58SpacingEndOfLineConstraint
    frConstraint <|-- frAreaConstraint
    frConstraint <|-- frCutSpacingConstraint
    frConstraint <|-- frLef58EnclosureConstraint
```

**Diagram**: Constraint Class Hierarchy

**Sources**: [src/drt/src/db/tech/frConstraint.h:51-250]()

### Metal Spacing Check

The most common DRC check verifies metal-to-metal spacing rules:

**Algorithm** (`checkMetalSpacing_main()`):

1. **Get max spacing**: Determine maximum spacing requirement for layer
2. **Query nearby shapes**: Use RTree to find shapes within max spacing distance
3. **For each shape pair**:
   - Check if same net (exemptions may apply)
   - Calculate actual spacing (parallel run length aware)
   - Get required spacing from table/constraint
   - If violation: create marker

**Parallel Run Length (PRL) Spacing**:

```
Shape 1: ========
         |||||||| <- PRL overlap
Shape 2: ========

Required spacing = f(width1, width2, PRL)
```

The spacing requirement increases with the parallel overlap length between shapes.

**Sources**: [src/drt/src/gc/FlexGC_main.cpp:129-155](), [src/drt/src/gc/FlexGC_main.cpp:249-327]()

---

## Data Flow Through Iteration

The following diagram shows how data flows through a single routing iteration:

```mermaid
flowchart TB
    subgraph "Input State"
        DB1["OpenDB<br/>Previous routing<br/>Markers"]
        Guides["Global routing<br/>guides"]
    end
    
    subgraph "FlexDR Initialization"
        Init["initFromTA()<br/>Load guides"]
        GCell["initGCell2BoundaryPin()<br/>Boundary analysis"]
        ViaData["init_halfViaEncArea()<br/>Via data"]
    end
    
    subgraph "Worker Creation"
        Batch["Create worker batch"]
        Args["SearchRepairArgs<br/>size, costs, mode"]
        Workers["FlexDRWorker[]<br/>One per tile"]
    end
    
    subgraph "Worker Routing"
        WInit["Worker::init()<br/>Load local geometry"]
        Grid["initGridGraph()<br/>Build maze grid"]
        Route["route_queue()<br/>Maze routing"]
        GC["Cleanup + GC check"]
    end
    
    subgraph "Batch Completion"
        End["Worker::end()<br/>Write back routes"]
        Merge["FlexDR::endWorkersBatch()<br/>Merge results"]
        Report["reportIterationViolations()"]
    end
    
    subgraph "Output State"
        DB2["OpenDB<br/>Updated routing"]
        Markers["frMarker[]<br/>New violations"]
    end
    
    DB1 --> Init
    Guides --> Init
    Init --> GCell
    GCell --> ViaData
    ViaData --> Batch
    Args --> Batch
    Batch --> Workers
    
    Workers --> WInit
    WInit --> Grid
    Grid --> Route
    Route --> GC
    GC --> End
    
    End --> Merge
    Merge --> Report
    Report --> DB2
    Report --> Markers
```

**Diagram**: Data Flow Through Routing Iteration

**Sources**: [src/drt/src/dr/FlexDR.cpp:461-523](), [src/drt/src/dr/FlexDR.cpp:707-809]()

---

## Worker Tile Organization

Workers operate on rectangular tiles that cover the design. Tiles can overlap at boundaries to ensure connectivity.

```mermaid
graph TB
    subgraph "Design Grid"
        G["GCell grid<br/>from global routing"]
    end
    
    subgraph "Worker Tiles - Size 2x2"
        T1["Worker 1<br/>routeBox: (0,0)-(2,2)<br/>extBox: (-1,-1)-(3,3)"]
        T2["Worker 2<br/>routeBox: (2,0)-(4,2)<br/>extBox: (1,-1)-(5,3)"]
        T3["Worker 3<br/>routeBox: (0,2)-(2,4)<br/>extBox: (-1,1)-(3,5)"]
        T4["Worker 4<br/>routeBox: (2,2)-(4,4)<br/>extBox: (1,1)-(5,5)"]
    end
    
    subgraph "Boxes"
        Route["routeBox:<br/>Area to route"]
        Ext["extBox:<br/>Extended for context<br/>(MTSAFEDIST)"]
        DRC["drcBox:<br/>DRC checking region<br/>(DRCSAFEDIST)"]
    end
    
    G --> T1
    G --> T2
    G --> T3
    G --> T4
    
    T1 --> Route
    T1 --> Ext
    T1 --> DRC
```

**Diagram**: Worker Tile Organization

**Tile Sizes**:
- **Normal mode**: 2x2 GCells (configurable via `SearchRepairArgs::size`)
- **Stubborn mode**: 1x1 GCell (focus on violations)

**Box Purposes**:
- `routeBox_`: Routing is performed within this area
- `extBox_`: Extended box for loading nearby routing context (avoids boundary artifacts)
- `drcBox_`: Region for DRC checking (extends beyond routing for complete checks)

**Sources**: [src/drt/src/dr/FlexDR.cpp:563-611](), [src/drt/src/dr/FlexDR.h:340-342]()

---

## Distributed Routing

TritonRoute supports distributed routing across multiple machines for large designs:

```mermaid
sequenceDiagram
    participant Master as Master Node
    participant Cloud as Cloud Balancer
    participant W1 as Worker Node 1
    participant W2 as Worker Node 2
    
    Master->>Cloud: sendGlobalsUpdates(router_cfg, via_data)
    Cloud->>W1: Broadcast globals
    Cloud->>W2: Broadcast globals
    
    loop For each worker batch
        Master->>Master: Create workers
        Master->>Master: Serialize workers
        
        par Send to cloud
            Master->>Cloud: Send worker 1 serialized
            Cloud->>W1: Route worker 1
            Master->>Cloud: Send worker 2 serialized
            Cloud->>W2: Route worker 2
        end
        
        par Execute routing
            W1->>W1: Deserialize worker
            W1->>W1: route_queue()
            W1->>W1: Serialize results
            W2->>W2: Deserialize worker
            W2->>W2: route_queue()
            W2->>W2: Serialize results
        end
        
        par Collect results
            W1->>Cloud: Return results
            Cloud->>Master: Worker 1 results
            W2->>Cloud: Return results
            Cloud->>Master: Worker 2 results
        end
        
        Master->>Master: Deserialize results
        Master->>Master: endWorkersBatch()
    end
```

**Diagram**: Distributed Routing Sequence

**Key Components**:
- **Serialization**: Workers and via data are serialized using Boost.Serialization
- **Cloud balancer**: `dst::Distributed` handles job distribution
- **Shared volume**: NFS-mounted directory for large data transfer
- **Version tracking**: Incremental updates to design state

**Methods**:
- `sendGlobalsUpdates()`: Broadcast initial configuration
- `sendDesignUpdates()`: Send design changes between iterations  
- `sendWorkers()`: Serialize and transmit worker batch
- `getWorkerResults()`: Receive routed results

**Sources**: [src/drt/src/dr/FlexDR.cpp:730-793](), [src/drt/src/TritonRoute.cpp:388-406]()

---

## Key Data Structures

### frNet Routing Representation

Each `frNet` stores its routing as a collection of shapes:

```mermaid
classDiagram
    class frNet {
        -std::vector~frShape*~ shapes_
        -std::vector~frVia*~ vias_
        -std::vector~frPatchWire*~ pwires_
        -std::vector~frInstTerm*~ instTerms_
        -std::vector~frBTerm*~ terms_
        +addShape(shape)
        +addVia(via)
        +getShapes()
        +getVias()
    }
    
    class frPathSeg {
        -odb::Point beginPt_
        -odb::Point endPt_
        -frLayerNum layerNum_
        -frSegStyle style_
        +getPoints()
        +getLayerNum()
        +getStyle()
    }
    
    class frVia {
        -frViaDef* viaDef_
        -odb::Point origin_
        +getViaDef()
        +getOrigin()
        +getLayer1BBox()
        +getLayer2BBox()
    }
    
    class frPatchWire {
        -odb::Point origin_
        -odb::Rect offsetBox_
        -frLayerNum layerNum_
        +getOrigin()
        +getOffsetBox()
    }
    
    frNet "1" --> "*" frPathSeg : shapes
    frNet "1" --> "*" frVia : vias
    frNet "1" --> "*" frPatchWire : pwires
```

**Diagram**: frNet Routing Data Structure

**Sources**: [src/drt/src/io/io.cpp:575-981]()

### FlexMazeIdx - Grid Coordinates

Grid coordinates are represented by `FlexMazeIdx`:

```cpp
class FlexMazeIdx {
    frMIdx x_;  // X grid index
    frMIdx y_;  // Y grid index  
    frMIdx z_;  // Layer index
};
```

Conversion between physical coordinates and grid indices:
- Physical → Grid: Binary search in `xCoords_`, `yCoords_`, `zCoords_` vectors
- Grid → Physical: Direct lookup in coordinate vectors

**Sources**: [src/drt/src/dr/FlexMazeTypes.h](), [src/drt/src/dr/FlexGridGraph.h:150-160]()

### Node Cost Structure

Each grid node stores routing costs as bit flags and counters:

```cpp
struct Node {
    // Blocked directions (cannot route)
    bool isBlockedEast  : 1;
    bool isBlockedNorth : 1;
    bool isBlockedUp    : 1;
    
    // Has routing cost in direction
    bool hasGridCostEast  : 1;
    bool hasGridCostNorth : 1;
    bool hasGridCostUp    : 1;
    
    // Special via at node
    bool hasSpecialVia : 1;
};
```

Additional cost arrays stored separately for memory efficiency:
- `routeShapeCostPlanar_`: Costs for routing near other wires (same iteration)
- `fixedShapeCostPlanar_`: Costs for routing near fixed shapes
- `markerCostPlanar_`: High cost for DRC violation areas

**Sources**: [src/drt/src/dr/FlexGridGraph.h:270-330]()

---

## Configuration Parameters

Key routing parameters in `RouterConfiguration`:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `ROUTESHAPECOST` | 5 | Cost for routing near other shapes |
| `MARKERCOST` | 15 | Cost for routing in DRC areas |
| `FIXEDSHAPECOST` | 15 | Cost for routing near fixed shapes |
| `MARKERDECAY` | 0.95 | Decay factor for marker costs per iteration |
| `MTSAFEDIST` | tech-dependent | Safe distance for multi-threading (spacing) |
| `DRCSAFEDIST` | tech-dependent | Safe distance for DRC checking |
| `MAX_THREADS` | system | Number of parallel workers |
| `VERBOSE` | 1 | Logging verbosity |

**Adaptive Parameters**:

The router adjusts parameters between iterations:
- Increase `ROUTESHAPECOST` if violations persist
- Adjust tile size based on congestion
- Switch ripup modes based on progress

**Sources**: [src/drt/src/global.h:1-100](), [src/drt/src/global.cpp:1-100]()

---

## Violation Reporting

After each iteration, violations are categorized and reported:

```mermaid
graph TB
    subgraph "Marker Collection"
        M["frMarker[]<br/>All violations"]
    end
    
    subgraph "Categorization"
        Type["Group by<br/>constraint type"]
        Layer["Group by<br/>layer"]
    end
    
    subgraph "Output"
        Table["Violation table<br/>Type × Layer"]
        DRC["DRC report file<br/>(optional)"]
        Log["Logger output"]
    end
    
    M --> Type
    M --> Layer
    Type --> Table
    Layer --> Table
    Table --> DRC
    Table --> Log
```

**Diagram**: Violation Reporting Flow

**Report Format**:

```
Viol/Layer   M1     M2     M3     M4     ...
Spacing      150    80     45     20
EOL          20     15     10     5
MinArea      5      3      2      1
```

**Methods**:
- `reportIterationViolations()`: Print summary after iteration
- `reportDRC()`: Write detailed DRC report to file

**Sources**: [src/drt/src/dr/FlexDR.cpp:648-705](), [src/drt/src/TritonRoute.cpp:690-715]()

---

## Summary

Detailed routing in OpenROAD (TritonRoute/DRT) implements a sophisticated iterative maze routing framework:

1. **Architecture**: Controller-worker pattern with `FlexDR` managing parallel `FlexDRWorker` instances
2. **Algorithm**: A* maze routing on a 3D grid graph with cost-based path optimization
3. **DRC Integration**: Comprehensive design rule checking via `FlexGC` after each routing iteration
4. **Iterative Refinement**: Adaptive flow through OPTIMIZATION → STUBBORN → GUIDES modes
5. **Scalability**: Tile-based parallelization with optional distributed routing support

The implementation balances routing quality, runtime performance, and DRC compliance through careful cost modeling, smart ripup strategies, and efficient spatial data structures.

**Primary Source Files**:
- Controller: [src/drt/src/dr/FlexDR.cpp](), [src/drt/src/dr/FlexDR.h]()
- Worker: [src/drt/src/dr/FlexDR_init.cpp](), [src/drt/src/dr/FlexDR_maze.cpp]()
- Grid Graph: [src/drt/src/dr/FlexGridGraph.cpp](), [src/drt/src/dr/FlexGridGraph.h]()
- DRC Checking: [src/drt/src/gc/FlexGC_main.cpp](), [src/drt/src/gc/FlexGC_impl.h]()
- Database I/O: [src/drt/src/io/io.cpp](), [src/drt/src/io/io.h]()
- Main Interface: [src/drt/src/TritonRoute.cpp](), [src/drt/src/TritonRoute.tcl]()

---

