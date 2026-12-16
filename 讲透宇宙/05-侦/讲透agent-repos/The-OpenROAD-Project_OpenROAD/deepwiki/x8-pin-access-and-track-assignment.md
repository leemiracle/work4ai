<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · extra page Pin Access and Track Assignment · fetched 2026-11-19 -->

# Pin Access and Track Assignment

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



This page documents the preparation stages that occur before detailed routing begins. Pin Access (PA) generates valid routing access points for circuit pins and selects optimal access patterns. Track Assignment establishes the routing grid structure by importing track patterns from the technology definition and making them available to the maze router.

These preparation stages occur after placement and before detailed routing, providing the detailed router with both connectivity information (access points) and the routing grid structure (track patterns).

For information about the broader routing flow, see [Routing](#4.4). For details about detailed routing that uses these structures, see [Detailed Routing](#4.4.2).

## System Overview

The preparation for detailed routing involves two main components:

1. **Pin Access (FlexPA)**: Analyzes pin geometries, generates candidate access points, filters them for design rule compliance, and selects optimal access patterns using dynamic programming
2. **Track Assignment**: Reads track patterns from the technology database and constructs the routing grid structure used by the maze router

```mermaid
graph TB
    subgraph "Input"
        PLACE["Placed Design"]
        LEF["LEF Pin Shapes"]
        TECH["Technology Rules"]
    end
    
    subgraph "FlexPA System"
        UNIQUE["UniqueInsts<br/>Instance Classification"]
        GENAP["Access Point Generation<br/>genAllAccessPoints()"]
        FILTER["DRC Filtering<br/>filterMultipleAPAccesses()"]
        PATTERN["Pattern Generation<br/>prepPattern()"]
        ROWOPT["Row Optimization<br/>genInstRowPattern()"]
    end
    
    subgraph "Output"
        APDATA["Pin Access Data<br/>frPinAccess"]
        PATTERNS["Access Patterns<br/>FlexPinAccessPattern"]
    end
    
    PLACE --> UNIQUE
    LEF --> GENAP
    TECH --> FILTER
    
    UNIQUE --> GENAP
    GENAP --> FILTER
    FILTER --> PATTERN
    PATTERN --> ROWOPT
    
    ROWOPT --> APDATA
    ROWOPT --> PATTERNS
    
    APDATA --> GR["Global Router"]
    PATTERNS --> DR["Detailed Router"]
```

Sources: [src/drt/src/pa/FlexPA.h:64-927](), [src/drt/src/pa/FlexPA.cpp:364-416]()

## Access Point Generation

The system generates access points by analyzing pin shapes and creating candidate locations where routing wires can legally connect. Access points are classified by cost using the `frAccessPointEnum` hierarchy.

### Access Point Types and Costs

| Type | Cost | Description |
|------|------|-------------|
| `OnGrid` | 0 | On routing tracks (preferred) |
| `HalfGrid` | 1 | Between tracks |
| `Center` | 2 | Pin center when insufficient on-grid points |
| `EncOpt` | 3 | Via-enclosed optimal positions |
| `NearbyGrid` | 4 | Near pin edge (worst case) |

```mermaid
graph TB
    subgraph "Pin Shape Analysis"
        PINSHAPE["Pin Shapes<br/>mergePinShapes()"]
        RECT["Rectangle Analysis<br/>genAPsFromRect()"]
        COORDS["Coordinate Generation<br/>genAPCosted()"]
    end
    
    subgraph "Access Point Creation"
        TRACK["Track-based Points<br/>genAPOnTrack()"]
        CENTER["Centered Points<br/>genAPCentered()"]
        ENCLOSED["Enclosed Points<br/>genAPEnclosedBoundary()"]
        NEARBY["Nearby Grid Points<br/>genAPCosted()"]
    end
    
    subgraph "Filtering"
        PLANAR["Planar Access Check<br/>filterPlanarAccess()"]
        VIA["Via Access Check<br/>filterViaAccess()"]
        DRC["DRC Validation<br/>isPlanarViolationFree()"]
    end
    
    PINSHAPE --> RECT
    RECT --> COORDS
    
    COORDS --> TRACK
    COORDS --> CENTER  
    COORDS --> ENCLOSED
    COORDS --> NEARBY
    
    TRACK --> PLANAR
    CENTER --> PLANAR
    ENCLOSED --> VIA
    NEARBY --> PLANAR
    
    PLANAR --> DRC
    VIA --> DRC
```

Sources: [src/drt/src/pa/FlexPA_acc_point.cpp:39-958](), [src/drt/src/pa/FlexPA.h:187-294]()

## Unique Instance Management

The `UniqueInsts` system groups instances into equivalence classes based on master cell, orientation, and track offset. This optimization reduces computation by analyzing only one representative instance per class.

```mermaid
graph LR
    subgraph "Instance Classification"
        MASTER["Master Cell Type"]
        ORIENT["Orientation<br/>dbOrientType"]
        TRACKS["Track Offset<br/>computeUniqueClass()"]
    end
    
    subgraph "Equivalence Classes"
        CLASS1["Class 1<br/>InstSet"]
        CLASS2["Class 2<br/>InstSet"] 
        CLASS3["Class 3<br/>InstSet"]
        UNIQUE["unique_<br/>Representative Instances"]
    end
    
    subgraph "Data Structures"
        INSTTOCLASS["inst_to_class_<br/>Instance → Class"]
        INSTTOUNIQUE["inst_to_unique_<br/>Instance → Representative"]
        UNIQUETOIDX["unique_to_idx_<br/>Representative → Index"]
    end
    
    MASTER --> CLASS1
    ORIENT --> CLASS2
    TRACKS --> CLASS3
    
    CLASS1 --> UNIQUE
    CLASS2 --> UNIQUE
    CLASS3 --> UNIQUE
    
    UNIQUE --> INSTTOCLASS
    UNIQUE --> INSTTOUNIQUE
    UNIQUE --> UNIQUETOIDX
```

Sources: [src/drt/src/pa/FlexPA_unique.h:25-173](), [src/drt/src/pa/FlexPA_unique.cpp:115-174]()

## Access Pattern Generation

Access patterns represent valid combinations of access points for all pins on an instance. The system uses dynamic programming to find optimal patterns that minimize design rule violations and routing conflicts.

### Dynamic Programming Framework

```mermaid
graph TB
    subgraph "DP Graph Structure"
        SOURCE["Source Node<br/>Virtual Start"]
        PIN1["Pin 1 Nodes<br/>FlexDPNode"]
        PIN2["Pin 2 Nodes<br/>FlexDPNode"]
        PINN["Pin N Nodes<br/>FlexDPNode"]
        SINK["Sink Node<br/>Virtual End"]
    end
    
    subgraph "Node Properties"
        NODECOST["Node Cost<br/>Access Point Cost"]
        PATHCOST["Path Cost<br/>Cumulative Cost"]
        PREVNODE["Previous Node<br/>Backtrack Pointer"]
    end
    
    subgraph "Edge Costs"
        DRCVIOL["DRC Violations<br/>getEdgeCost()"]
        CONFLICT["Usage Conflicts<br/>used_access_points"]
        BASELINE["Base AP Costs<br/>frAccessPointEnum"]
    end
    
    SOURCE --> PIN1
    PIN1 --> PIN2
    PIN2 --> PINN
    PINN --> SINK
    
    PIN1 --> NODECOST
    PIN2 --> PATHCOST
    PINN --> PREVNODE
    
    DRCVIOL --> PIN1
    CONFLICT --> PIN2
    BASELINE --> PINN
```

Sources: [src/drt/src/pa/FlexPA_acc_pattern.cpp:183-231](), [src/drt/src/pa/FlexPA.h:969-1001]()

## Row-Level Pattern Optimization

The system optimizes access patterns across rows of adjacent instances to minimize inter-instance conflicts using a second-level dynamic programming approach.

```mermaid
graph TB
    subgraph "Instance Row Processing"
        ROWS["Instance Rows<br/>computeInstRows()"]
        ADJACENT["Adjacent Instances<br/>getAdjacentInstancesCluster()"]
        ABUT["Abutment Check<br/>instancesAreAbuting()"]
    end
    
    subgraph "Row DP Optimization"
        INST1["Instance 1<br/>Pattern Options"]
        INST2["Instance 2<br/>Pattern Options"]
        INST3["Instance 3<br/>Pattern Options"]
        ROWSOURCE["Row Source<br/>Virtual Start"]
        ROWSINK["Row Sink<br/>Virtual End"]
    end
    
    subgraph "Conflict Resolution"
        BOUNDARY["Boundary AP<br/>setBoundaryAP()"]
        SPACING["Spacing Check<br/>addAccessPatternObj()"]
        GCCHECK["GC Validation<br/>genPatternsGC()"]
    end
    
    ROWS --> ADJACENT
    ADJACENT --> ABUT
    
    ROWSOURCE --> INST1
    INST1 --> INST2
    INST2 --> INST3
    INST3 --> ROWSINK
    
    INST1 --> BOUNDARY
    INST2 --> SPACING
    INST3 --> GCCHECK
```

Sources: [src/drt/src/pa/FlexPA_row_pattern.cpp:40-427](), [src/drt/src/pa/FlexPA.h:825-901]()

## Core Data Structures

### FlexPA Class Hierarchy

```mermaid
classDiagram
    class FlexPA {
        -frDesign* design_
        -UniqueInsts unique_insts_
        -unique_inst_patterns_
        +main() int
        +genAllAccessPoints()
        +prepPattern()
        +genInstAccessPoints()
    }
    
    class UniqueInsts {
        -vector~frInst*~ unique_
        -inst_to_unique_
        -inst_to_class_
        +addInst() bool
        +computeUniqueClass()
    }
    
    class FlexPinAccessPattern {
        -vector~frAccessPoint*~ pattern_
        -frAccessPoint* left_
        -frAccessPoint* right_
        -int cost_
        +getPattern()
        +updateCost()
    }
    
    class FlexDPNode {
        -int pathCost_
        -int nodeCost_
        -FlexDPNode* prev_node_
        -pair~int,int~ idx_
        +getPathCost()
        +setPrevNode()
    }
    
    FlexPA --> UniqueInsts
    FlexPA --> FlexPinAccessPattern
    FlexPinAccessPattern --> FlexDPNode
```

Sources: [src/drt/src/pa/FlexPA.h:64-1001](), [src/drt/src/pa/FlexPA_unique.h:25-173]()

### Access Point Data Model

```mermaid
classDiagram
    class frAccessPoint {
        -Point point_
        -frLayerNum layerNum_
        -vector~bool~ accesses_
        -vector~vector~frViaDef*~~ viaDefs_
        -frAccessPointEnum typeL_
        -frAccessPointEnum typeH_
        +hasAccess() bool
        +getViaDef() frViaDef*
        +getCost() frCost
    }
    
    class frPinAccess {
        -vector~unique_ptr~frAccessPoint~~ aps_
        -frPin* pin_
        +addAccessPoint()
        +getAccessPoint() frAccessPoint*
        +getNumAccessPoints() int
    }
    
    class frPin {
        -vector~unique_ptr~frPinAccess~~ pinAccesses_
        +addPinAccess()
        +getPinAccess() frPinAccess*
    }
    
    frPin --> frPinAccess
    frPinAccess --> frAccessPoint
```

Sources: [src/drt/src/db/obj/frAccess.h:20-246]()

## Track Assignment

Track assignment establishes the routing grid by importing track patterns from the technology LEF file and making them available to the detailed router's grid graph structure.

### Track Pattern Import

The `io::Parser::setTracks()` method reads track grids from OpenDB and converts them into `frTrackPattern` objects that define the routing grid structure.

Track Pattern Import Process:
```mermaid
graph TB
    subgraph "Input Sources"
        DBTECH["odb::dbBlock<br/>getTrackGrids()"]
        LEFTECH["Technology LEF<br/>Track Definitions"]
    end
    
    subgraph "Track Pattern Processing"
        PARSER["io::Parser<br/>setTracks()"]
        XPATTERN["X-direction Patterns<br/>getNumGridPatternsX()"]
        YPATTERN["Y-direction Patterns<br/>getNumGridPatternsY()"]
    end
    
    subgraph "Track Pattern Storage"
        TRACKPAT["frTrackPattern<br/>startCoord, numTracks, spacing"]
        BLOCKPAT["frBlock::trackPatterns_<br/>Indexed by layer"]
    end
    
    subgraph "Grid Graph Usage"
        GRIDGRAPH["FlexGridGraph<br/>xCoords_, yCoords_, zCoords_"]
        MAZEROUTER["Maze Router<br/>Grid-based search"]
    end
    
    DBTECH --> PARSER
    LEFTECH --> DBTECH
    
    PARSER --> XPATTERN
    PARSER --> YPATTERN
    
    XPATTERN --> TRACKPAT
    YPATTERN --> TRACKPAT
    
    TRACKPAT --> BLOCKPAT
    BLOCKPAT --> GRIDGRAPH
    GRIDGRAPH --> MAZEROUTER
```

Sources: [src/drt/src/io/io.cpp:77-123](), [src/drt/src/dr/FlexGridGraph.h:22-184]()

### Track Pattern Data Structure

Each `frTrackPattern` defines a set of parallel routing tracks on a single layer:

| Field | Type | Description |
|-------|------|-------------|
| `layerNum_` | `frLayerNum` | Routing layer for these tracks |
| `horizontal_` | `bool` | Track orientation (true = horizontal) |
| `startCoord_` | `frCoord` | First track coordinate |
| `numTracks_` | `int` | Number of parallel tracks |
| `trackSpacing_` | `frCoord` | Spacing between adjacent tracks |

The parser creates separate track patterns for horizontal and vertical tracks on each routing layer by iterating through X and Y grid patterns from the OpenDB track grid.

Sources: [src/drt/src/io/io.cpp:86-121](), [src/drt/src/db/obj/frTrackPattern.h]()

### Grid Graph Initialization

The `FlexGridGraph` uses track patterns to construct the maze routing graph with discrete grid points at track intersections:

```mermaid
graph TB
    subgraph "Track Pattern Processing"
        HPATTERNS["Horizontal Track Patterns<br/>Layer M1, M3, M5..."]
        VPATTERNS["Vertical Track Patterns<br/>Layer M2, M4, M6..."]
    end
    
    subgraph "Coordinate Generation"
        XCOORDS["xCoords_<br/>Sorted X coordinates"]
        YCOORDS["yCoords_<br/>Sorted Y coordinates"]
        ZCOORDS["zCoords_<br/>Layer numbers"]
    end
    
    subgraph "Grid Graph Structure"
        NODES["nodes_<br/>3D grid array"]
        GETIDX["getIdx(x, y, z)<br/>3D to 1D mapping"]
        GETPOINT["getPoint(x, y)<br/>Grid to coordinate"]
    end
    
    HPATTERNS --> YCOORDS
    VPATTERNS --> XCOORDS
    
    XCOORDS --> NODES
    YCOORDS --> NODES
    ZCOORDS --> NODES
    
    NODES --> GETIDX
    NODES --> GETPOINT
```

The grid graph stores routing nodes at every intersection of horizontal and vertical tracks, with edges connecting adjacent nodes for planar routing and via transitions.

Sources: [src/drt/src/dr/FlexGridGraph.h:44-184](), [src/drt/src/dr/FlexGridGraph.cpp]()

### On-Track and Off-Track Access Points

Pin access points are classified based on their alignment with the routing grid:

**On-Grid Access Points** (`frAccessPointEnum::OnGrid`):
- Located exactly on routing track intersections
- Lowest cost (0) for routing
- Generated by `genAPOnTrack()` method
- Preferred for minimal wirelength and DRC violations

**Half-Grid Access Points** (`frAccessPointEnum::HalfGrid`):
- Located between adjacent tracks
- Cost = 1
- Used when on-grid points are unavailable

**Off-Grid Access Points** (Center, NearbyGrid):
- Not aligned with routing tracks
- Higher costs (2-4)
- Require off-grid routing segments
- Used only when necessary

The track-based access point generation ensures that most routing connections can follow the regular routing grid, minimizing irregular wire segments.

Sources: [src/drt/src/pa/FlexPA_acc_point.cpp:39-186](), [src/drt/src/db/obj/frAccess.h:20-88]()

## Integration with Routing Flow

Pin access and track assignment integrate to provide the detailed router with both connectivity (access points) and routing structure (grid).

Detailed Routing Preparation Flow:
```mermaid
sequenceDiagram
    participant DB as "OpenDB"
    participant PARSER as "io::Parser"
    participant PA as "FlexPA"
    participant WORKER as "FlexDRWorker"
    participant GRID as "FlexGridGraph"
    
    DB->>PARSER: readDesign()
    PARSER->>PARSER: setTracks()<br/>Import track patterns
    PARSER->>DB: Store in frBlock
    
    DB->>PA: Placed instances
    PA->>PA: init()<br/>Setup tracks, vias
    PA->>PA: genAllAccessPoints()<br/>Use track positions
    PA->>PA: filterMultipleAPAccesses()
    PA->>PA: prepPattern()<br/>DP optimization
    PA->>DB: Store access patterns
    
    DB->>WORKER: Route region
    WORKER->>GRID: init()<br/>Build from track patterns
    GRID->>GRID: xCoords_, yCoords_ from tracks
    GRID->>GRID: nodes_ grid array
    WORKER->>WORKER: route_queue()<br/>Maze routing on grid
```

Sources: [src/drt/src/io/io.cpp:77-123](), [src/drt/src/pa/FlexPA.cpp:79-272](), [src/drt/src/dr/FlexDR_init.cpp]()

## Performance Optimizations

The system employs several optimizations to handle large designs efficiently:

- **Unique Instance Analysis**: Reduces work by analyzing representative instances only
- **Parallel Processing**: Multi-threaded access point generation and pattern optimization
- **Incremental Updates**: Support for adding/deleting instances dynamically
- **Distributed Computing**: Cloud-based processing for large instance rows

Sources: [src/drt/src/pa/FlexPA.cpp:102-141](), [src/drt/src/pa/FlexPA_row_pattern.cpp:126-223]()

---

