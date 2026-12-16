<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · extra page Antenna Repair · fetched 2026-11-19 -->

# Antenna Repair

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ant/README.md](src/ant/README.md)
- [src/ant/include/ant/AntennaChecker.hh](src/ant/include/ant/AntennaChecker.hh)
- [src/ant/include/ant/MakeAntennaChecker.hh](src/ant/include/ant/MakeAntennaChecker.hh)
- [src/ant/src/AntennaChecker.cc](src/ant/src/AntennaChecker.cc)
- [src/ant/src/AntennaChecker.i](src/ant/src/AntennaChecker.i)
- [src/ant/src/AntennaChecker.tcl](src/ant/src/AntennaChecker.tcl)
- [src/ant/src/CMakeLists.txt](src/ant/src/CMakeLists.txt)
- [src/ant/src/MakeAntennaChecker.cc](src/ant/src/MakeAntennaChecker.cc)
- [src/ant/src/PinType.hh](src/ant/src/PinType.hh)
- [src/ant/src/Polygon.cc](src/ant/src/Polygon.cc)
- [src/ant/src/Polygon.hh](src/ant/src/Polygon.hh)
- [src/ant/src/WireBuilder.cc](src/ant/src/WireBuilder.cc)
- [src/ant/src/WireBuilder.hh](src/ant/src/WireBuilder.hh)
- [src/ant/test/check_grt1.tcl](src/ant/test/check_grt1.tcl)
- [src/cts/include/cts/MakeTritoncts.h](src/cts/include/cts/MakeTritoncts.h)
- [src/cts/src/MakeTritoncts.cpp](src/cts/src/MakeTritoncts.cpp)
- [src/grt/include/grt/GRoute.h](src/grt/include/grt/GRoute.h)
- [src/grt/include/grt/GlobalRouter.h](src/grt/include/grt/GlobalRouter.h)
- [src/grt/include/grt/RoutePt.h](src/grt/include/grt/RoutePt.h)
- [src/grt/src/GlobalRouter.cpp](src/grt/src/GlobalRouter.cpp)
- [src/grt/src/GlobalRouter.i](src/grt/src/GlobalRouter.i)
- [src/grt/src/GlobalRouter.tcl](src/grt/src/GlobalRouter.tcl)
- [src/grt/src/Grid.cpp](src/grt/src/Grid.cpp)
- [src/grt/src/Grid.h](src/grt/src/Grid.h)
- [src/grt/src/Net.cpp](src/grt/src/Net.cpp)
- [src/grt/src/Net.h](src/grt/src/Net.h)
- [src/grt/src/Pin.cpp](src/grt/src/Pin.cpp)
- [src/grt/src/Pin.h](src/grt/src/Pin.h)
- [src/grt/src/RepairAntennas.cpp](src/grt/src/RepairAntennas.cpp)
- [src/grt/src/RepairAntennas.h](src/grt/src/RepairAntennas.h)
- [src/grt/src/RoutingTracks.h](src/grt/src/RoutingTracks.h)
- [src/grt/src/fastroute/include/DataType.h](src/grt/src/fastroute/include/DataType.h)
- [src/grt/src/fastroute/include/FastRoute.h](src/grt/src/fastroute/include/FastRoute.h)
- [src/grt/src/fastroute/include/Graph2D.h](src/grt/src/fastroute/include/Graph2D.h)
- [src/grt/src/fastroute/src/FastRoute.cpp](src/grt/src/fastroute/src/FastRoute.cpp)
- [src/grt/src/fastroute/src/RSMT.cpp](src/grt/src/fastroute/src/RSMT.cpp)
- [src/grt/src/fastroute/src/RipUp.cpp](src/grt/src/fastroute/src/RipUp.cpp)
- [src/grt/src/fastroute/src/graph2d.cpp](src/grt/src/fastroute/src/graph2d.cpp)
- [src/grt/src/fastroute/src/maze.cpp](src/grt/src/fastroute/src/maze.cpp)
- [src/grt/src/fastroute/src/maze3D.cpp](src/grt/src/fastroute/src/maze3D.cpp)
- [src/grt/src/fastroute/src/route.cpp](src/grt/src/fastroute/src/route.cpp)
- [src/grt/src/fastroute/src/utility.cpp](src/grt/src/fastroute/src/utility.cpp)

</details>



This document describes the antenna violation detection and repair system in OpenROAD's global router. Antenna violations occur during IC manufacturing when charge accumulates on long metal wires during plasma etching, potentially damaging gate oxide of transistors. The repair system addresses these violations by inserting protective diode cells or creating routing jumpers (layer transitions) to break up long antenna paths.

For information about global routing itself, see [4.4.1](#4.4.1). For post-routing optimization including gate sizing, see [4.5.1](#4.5.1).

## Overview

The antenna repair system operates on either global routing guides or detailed routing results. It identifies violations where the ratio of accumulated metal area to gate area exceeds technology-defined thresholds, then repairs them using two complementary strategies:

1. **Diode Insertion**: Physical diode cells are placed near violated gates to provide a discharge path for accumulated charge
2. **Jumper Insertion**: Routing segments are moved to different metal layers, breaking the antenna path into smaller segments

The repair process is iterative, checking for violations and applying fixes until no violations remain or a maximum iteration count is reached.

## System Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        GR["GlobalRouter::repairAntennas()"]
    end
    
    subgraph "Repair Controller"
        RA["RepairAntennas"]
        CHECK["checkAntennaViolations()"]
        REPAIR["repairAntennas()"]
        JUMPER["jumperInsertion()"]
    end
    
    subgraph "External Dependencies"
        ARC["ant::AntennaChecker"]
        OPENDP["dpl::Opendp"]
        ODB["odb::dbDatabase"]
    end
    
    subgraph "Routing Updates"
        INCR["IncrementalGRoute"]
        GUIDES["saveGuides()"]
    end
    
    subgraph "Violation Data"
        VIOL["AntennaViolations<br/>map<dbNet*, vector<Violation>>"]
        VDATA["Violation<br/>gates, diode_count, routing_level"]
    end
    
    GR --> RA
    RA --> CHECK
    RA --> REPAIR
    RA --> JUMPER
    
    CHECK --> ARC
    CHECK --> VIOL
    VIOL --> VDATA
    
    REPAIR --> VIOL
    REPAIR --> OPENDP
    REPAIR --> ODB
    
    JUMPER --> GUIDES
    JUMPER --> INCR
    
    style RA fill:#e1f5ff,stroke:#333,stroke-width:3px
    style ARC fill:#ffe1f5,stroke:#333,stroke-width:2px
    style OPENDP fill:#ffe1f5,stroke:#333,stroke-width:2px
```

**Diagram: Antenna Repair System Components**

The `RepairAntennas` class coordinates between the antenna checker (which detects violations), the detailed placer (which legalizes diode placement), and the global router (which updates routing after repairs).

Sources: [src/grt/src/RepairAntennas.h:88-104](), [src/grt/src/GlobalRouter.cpp:446-546]()

## Core Classes and Data Structures

### RepairAntennas Class

The `RepairAntennas` class is the central coordinator for antenna violation repair. It maintains state across repair iterations and manages the interaction between violation detection, diode insertion, and routing updates.

| Member | Type | Purpose |
|--------|------|---------|
| `antenna_checker_` | `ant::AntennaChecker*` | Interface to OpenROAD's antenna rule checker |
| `opendp_` | `dpl::Opendp*` | Detailed placer for diode legalization |
| `antenna_violations_` | `AntennaViolations` | Current set of detected violations per net |
| `diode_insts_` | `vector<dbInst*>` | List of inserted diode instances |
| `routing_source_` | `RoutingSource` | Whether violations are from GRT or DRT |
| `unique_diode_index_` | `int` | Counter for unique diode instance naming |

Sources: [src/grt/src/RepairAntennas.h:88-177](), [src/grt/src/RepairAntennas.cpp:32-55]()

### Violation Structure

Violations are represented by the `ant::Violation` structure from the antenna checker module:

```mermaid
classDiagram
    class Violation {
        +vector~dbITerm*~ gates
        +int diode_count_per_gate
        +int routing_level
        +float par_value
        +float required_area
    }
    
    class AntennaViolations {
        map~dbNet*, vector~Violation~~
    }
    
    class RepairAntennas {
        -AntennaViolations antenna_violations_
        -RoutingSource routing_source_
        +checkAntennaViolations()
        +repairAntennas()
        +jumperInsertion()
    }
    
    AntennaViolations --> Violation
    RepairAntennas --> AntennaViolations
```

**Diagram: Antenna Violation Data Structure**

Each violation identifies the affected gates (`dbITerm`), the number of diodes needed per gate, and the routing layer where the violation occurs.

Sources: [src/grt/src/RepairAntennas.h:50-59](), [src/grt/src/RepairAntennas.cpp:57-112]()

## Repair Workflow

```mermaid
sequenceDiagram
    participant User
    participant GR as GlobalRouter
    participant RA as RepairAntennas
    participant AC as AntennaChecker
    participant OP as Opendp
    participant DB as dbDatabase
    
    User->>GR: repairAntennas(diode_mterm, iterations)
    
    loop for each iteration
        GR->>RA: checkAntennaViolations(nets, diode_mterm)
        RA->>AC: makeNetWiresFromGuides(nets)
        RA->>AC: getAntennaViolations(net)
        AC-->>RA: vector<Violation>
        
        alt violations found
            alt using global routing
                RA->>RA: jumperInsertion(routes, nets_with_jumpers)
                RA->>GR: saveGuides(nets_with_jumpers)
                RA->>RA: checkAntennaViolations(nets, diode_mterm)
            end
            
            RA->>RA: repairAntennas(diode_mterm)
            
            loop for each violation
                loop for each gate
                    RA->>DB: dbInst::create(diode_master)
                    RA->>RA: setDiodeLoc(diode_inst, gate)
                    RA->>DB: diode_iterm->connect(net)
                end
            end
            
            RA->>OP: detailedPlacement()
            RA->>GR: addDirtyNet(net)
            GR->>GR: updateDirtyRoutes()
        end
    end
    
    GR-->>User: total_diodes_count
```

**Diagram: Antenna Repair Sequence Flow**

The repair process alternates between violation checking and fixing. After detecting violations, it first attempts jumper insertion (for global routing), then inserts diodes, legalizes their placement, and updates routing.

Sources: [src/grt/src/GlobalRouter.cpp:446-546](), [src/grt/src/RepairAntennas.cpp:144-236]()

## Violation Detection

### Integration with AntennaChecker

The antenna checker module (`ant::AntennaChecker`) performs the actual violation detection based on technology antenna rules. The `RepairAntennas` class coordinates the checking process:

```mermaid
graph LR
    subgraph "Preparation"
        NETS["nets_to_repair<br/>vector<dbNet*>"]
        WIRE["makeNetWiresFromGuides()"]
        RULES["initAntennaRules()"]
    end
    
    subgraph "Parallel Checking"
        LOOP["OpenMP parallel loop"]
        CHECK["getAntennaViolations(net)"]
        CALC["Calculate PAR ratios<br/>Check against thresholds"]
    end
    
    subgraph "Results"
        VIOL["antenna_violations_<br/>per net"]
        GATES["Violated gates<br/>diode counts"]
    end
    
    NETS --> WIRE
    WIRE --> RULES
    RULES --> LOOP
    LOOP --> CHECK
    CHECK --> CALC
    CALC --> VIOL
    VIOL --> GATES
    
    style CHECK fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Diagram: Antenna Violation Detection Process**

The checking is parallelized using OpenMP, with each thread processing a subset of nets. The `AntennaChecker` calculates the Peak Antenna Ratio (PAR) for each gate by accumulating wire areas along routing paths.

Sources: [src/grt/src/RepairAntennas.cpp:57-131]()

### Routing Source Handling

The repair system handles two routing sources differently:

| Routing Source | Wire Construction | Violation Re-checking | Diode Placement |
|----------------|-------------------|----------------------|-----------------|
| Global Routing | Converts guides to wires | After jumper insertion | Allows jumper insertion first |
| Detailed Routing | Uses existing wires | Each iteration | Direct diode insertion only |

When working with global routing, temporary wire shapes are created from routing guides for violation checking, then destroyed afterward. For detailed routing, existing wire geometries are used directly.

Sources: [src/grt/src/RepairAntennas.cpp:76-92]()

## Diode Insertion Strategy

### Diode Selection and Validation

Before repair begins, the system identifies or validates the diode cell to use:

```cpp
// From GlobalRouter.cpp:461-476
if (diode_mterm == nullptr) {
  diode_mterm = repair_antennas_->findDiodeMTerm();
  if (diode_mterm == nullptr) {
    logger_->warn(GRT, 246, "No diode with LEF class CORE ANTENNACELL found.");
    return 0;
  }
}
if (repair_antennas_->diffArea(diode_mterm) == 0.0) {
  logger_->error(GRT, 244, "Diode {}/{} ANTENNADIFFAREA is zero.",
                 diode_mterm->getMaster()->getConstName(),
                 diode_mterm->getConstName());
}
```

The diode must have:
- LEF class `CORE ANTENNACELL`
- Non-zero `ANTENNADIFFAREA` property

Sources: [src/grt/src/GlobalRouter.cpp:461-476](), [src/grt/src/RepairAntennas.cpp:689-728]()

### Diode Placement Algorithm

```mermaid
graph TB
    subgraph "For each violation"
        VIOL["Violation<br/>gates + diode_count"]
    end
    
    subgraph "For each gate"
        GATE["dbITerm* gate"]
        LAYER["violation_layer"]
    end
    
    subgraph "Placement Decision"
        CREATE["dbInst::create(diode_master)"]
        DIR["place_vertically =<br/>(layer.direction == VERTICAL)"]
        LOC["setDiodeLoc(diode, gate, place_vertically)"]
    end
    
    subgraph "Location Calculation"
        INST["gate->getInst()"]
        BBOX["inst->getBBox()"]
        OFF["Calculate offset based on:<br/>- layer direction<br/>- site_width<br/>- diode width"]
        POS["Place at gate ± offset"]
    end
    
    subgraph "Validation"
        ROW["diodeInRow()?"]
        CORE["In core area?"]
        MACRO["Near macro pin?"]
        STATUS["Set FIRM or PLACED"]
    end
    
    subgraph "Connection"
        CONNECT["diode_iterm->connect(net)"]
        RTREE["Add to fixed_insts R-tree"]
    end
    
    VIOL --> GATE
    GATE --> LAYER
    LAYER --> CREATE
    CREATE --> DIR
    DIR --> LOC
    LOC --> INST
    INST --> BBOX
    BBOX --> OFF
    OFF --> POS
    POS --> ROW
    ROW --> CORE
    CORE --> MACRO
    MACRO --> STATUS
    STATUS --> CONNECT
    CONNECT --> RTREE
    
    style LOC fill:#e1f5ff,stroke:#333,stroke-width:2px
    style STATUS fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Diagram: Diode Instance Placement Process**

For each violated gate, diodes are placed adjacent to the gate based on the violation layer direction. Vertical layers place diodes horizontally offset; horizontal layers place them vertically offset.

Sources: [src/grt/src/RepairAntennas.cpp:245-294]()

### Placement Location Selection

The `setDiodeLoc` function determines the diode placement location:

```cpp
// From RepairAntennas.cpp:340-431
bool RepairAntennas::setDiodeLoc(odb::dbInst* diode_inst,
                                 odb::dbITerm* gate,
                                 int site_width,
                                 bool place_vertically,
                                 r_tree& fixed_insts)
{
  // Get gate instance location and bounding box
  odb::dbInst* sink_inst = gate->getInst();
  int diode_width = diode_inst->getBBox()->getDX();
  
  // Calculate placement offset
  int offset_x = 0, offset_y = 0;
  if (place_vertically) {
    offset_y = calculateVerticalOffset(...);
  } else {
    offset_x = calculateHorizontalOffset(...);
  }
  
  // Check for overlaps with fixed instances
  // Try alternative positions if overlap detected
  // Set instance location and orientation
}
```

The algorithm attempts multiple placement positions, checking for overlaps with existing fixed instances using an R-tree spatial index.

Sources: [src/grt/src/RepairAntennas.cpp:340-431]()

### Legalization

After all diodes are inserted, they are legalized using the detailed placer:

```cpp
// From RepairAntennas.cpp:238-243
void RepairAntennas::legalizePlacedCells()
{
  opendp_->detailedPlacement(0, 0, "");
  // After legalize placement, diodes and violated insts don't need to be FIRM
  setDiodesAndGatesPlacementStatus(odb::dbPlacementStatus::PLACED);
}
```

During legalization, diodes are marked as `FIRM` to prevent them from moving far from their intended positions. Gates being repaired are also marked `FIRM` to maintain antenna fix validity.

Sources: [src/grt/src/RepairAntennas.cpp:238-243](), [src/grt/src/RepairAntennas.cpp:330-337]()

## Jumper Insertion Strategy

Jumper insertion is an alternative repair strategy available when working with global routing. It breaks antenna paths by moving routing segments to different metal layers.

### Segment Graph Construction

```mermaid
graph TB
    subgraph "Input"
        GUIDES["Routing Guides<br/>per net"]
    end
    
    subgraph "Graph Building"
        SEGS["buildSegmentGraph()"]
        NODES["SegmentNode per guide"]
        ADJ["Build adjacency:<br/>overlapping guides<br/>on adjacent layers"]
    end
    
    subgraph "Analysis"
        BFS["BFS from pins"]
        GROUPS["Connected components"]
        VIOLATE["Identify violating<br/>components"]
    end
    
    subgraph "Repair"
        SELECT["Select jumper positions"]
        UPDATE["Update route layer"]
        SPLIT["Split segments"]
    end
    
    GUIDES --> SEGS
    SEGS --> NODES
    NODES --> ADJ
    ADJ --> BFS
    BFS --> GROUPS
    GROUPS --> VIOLATE
    VIOLATE --> SELECT
    SELECT --> UPDATE
    UPDATE --> SPLIT
    
    style SELECT fill:#e1f5ff,stroke:#333,stroke-width:3px
```

**Diagram: Jumper Insertion Segment Graph**

The algorithm builds a graph where nodes are routing segments (guides) and edges connect overlapping segments on adjacent layers. Connected components represent antenna accumulation regions.

Sources: [src/grt/src/RepairAntennas.cpp:500-686]()

### Jumper Selection Algorithm

The jumper insertion process identifies where to add layer transitions:

1. **Build segment graph** from routing guides, grouping overlapping guides on the same layer
2. **Identify connected components** using BFS from pin positions
3. **Calculate accumulated areas** for each component
4. **Select jumper positions** where layer transitions will break the antenna path most effectively
5. **Update routing** to use the new layer assignment

```cpp
// From RepairAntennas.cpp:563-610
void RepairAntennas::buildSegmentGraph(
    odb::dbNet* db_net,
    LayerToSegmentNodeVector& layer_to_nodes,
    int max_routing_layer)
{
  // Create SegmentNode for each guide
  for (auto* guide : db_net->getGuides()) {
    odb::dbTechLayer* layer = guide->getLayer();
    odb::Rect rect = guide->getBox();
    SegmentNode node(node_id++, segment_id, rect);
    layer_to_nodes[layer].push_back(node);
  }
  
  // Build adjacency between overlapping segments on adjacent layers
  for (int layer = min_layer; layer <= max_layer - 1; layer++) {
    for (auto& node : layer_to_nodes[layer]) {
      for (auto& upper_node : layer_to_nodes[layer + 1]) {
        if (rectsOverlap(node.rect, upper_node.rect)) {
          node.adjs.push_back({upper_layer, upper_node.node_id});
          upper_node.adjs.push_back({layer, node.node_id});
        }
      }
    }
  }
}
```

Sources: [src/grt/src/RepairAntennas.cpp:563-610]()

### Layer Assignment Update

When a jumper position is selected, the routing is updated to use a different layer:

```cpp
// From GlobalRouter.cpp:507-522 and RepairAntennas.cpp
// Jumper insertion modifies the routing layer assignment
repair_antennas_->jumperInsertion(routes_,
                                  grid_->getTileSize(),
                                  getMaxRoutingLayer(),
                                  nets_with_jumpers);

// This updates the FastRoute internal routing data structures
grouter_->updateFastRouteGridsLayer(init_x, init_y, final_x, final_y,
                                    layer_level, new_layer_level, db_net);

// And saves new guides to the database
saveGuides(nets_with_jumpers);
```

The `updateFastRouteGridsLayer` function modifies the layer assignment in the internal routing tree structures maintained by FastRoute.

Sources: [src/grt/src/GlobalRouter.cpp:507-522](), [src/grt/src/fastroute/src/FastRoute.cpp:910-946]()

## Iterative Repair Process

### Main Repair Loop

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> CheckViolations
    
    CheckViolations --> HasViolations: violations found
    CheckViolations --> Complete: no violations
    
    HasViolations --> JumperCheck: is global routing?
    JumperCheck --> InsertJumpers: yes
    JumperCheck --> InsertDiodes: no
    
    InsertJumpers --> RecheckAfterJumpers
    RecheckAfterJumpers --> InsertDiodes: still has violations
    RecheckAfterJumpers --> UpdateRouting: violations cleared
    
    InsertDiodes --> LegalizePlacement
    LegalizePlacement --> UpdateRouting
    UpdateRouting --> IncrementIteration
    
    IncrementIteration --> MaxIterations: itr < max_iterations
    IncrementIteration --> Complete: itr >= max_iterations
    
    MaxIterations --> CheckViolations
    Complete --> [*]
```

**Diagram: Iterative Antenna Repair State Machine**

The repair process continues until either all violations are resolved or the maximum iteration count is reached. Each iteration can insert jumpers (if using global routing) followed by diodes if needed.

Sources: [src/grt/src/GlobalRouter.cpp:492-542]()

### Iteration Control

The iteration logic ensures convergence and detects when repairs fail:

```cpp
// From GlobalRouter.cpp:478-542
int iterations = /* user specified or 1 for DRT */;
int itr = 0;
bool violations = true;

while (violations && itr < iterations) {
  // Check for violations
  violations = repair_antennas_->checkAntennaViolations(
      routes_, nets_to_repair, getMaxRoutingLayer(),
      diode_mterm, ratio_margin, num_threads);
  
  // Try jumper insertion for global routing
  if (!haveDetailedRoutes(nets_to_repair) 
      && repair_antennas_->hasNewViolations()) {
    repair_antennas_->jumperInsertion(...);
    // Recheck violations after jumper insertion
    violations = repair_antennas_->checkAntennaViolations(...);
  }
  
  // Insert diodes for remaining violations
  if (violations) {
    IncrementalGRoute incr_groute(this, block_);
    repair_antennas_->repairAntennas(diode_mterm);
    
    // Update routing for dirty nets
    incr_groute.updateRoutes();
    saveGuides(nets_to_repair);
  }
  
  repair_antennas_->clearViolations();
  itr++;
}
```

For detailed routing, only one iteration is performed since rerouting is expensive.

Sources: [src/grt/src/GlobalRouter.cpp:478-542]()

## Routing Integration

### Incremental Routing Update

After diode insertion, the global router updates routing for affected nets:

```mermaid
graph LR
    subgraph "Diode Insertion"
        INSERT["Insert diodes<br/>Connect to net"]
        DIRTY["addDirtyNet(net)"]
    end
    
    subgraph "Incremental Routing"
        INCR["IncrementalGRoute"]
        UPDATE["updateRoutes()"]
        REROUTE["Route dirty nets"]
    end
    
    subgraph "Guide Update"
        SAVE["saveGuides(nets)"]
        DB["Update dbNet guides"]
    end
    
    INSERT --> DIRTY
    DIRTY --> INCR
    INCR --> UPDATE
    UPDATE --> REROUTE
    REROUTE --> SAVE
    SAVE --> DB
    
    style UPDATE fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Diagram: Incremental Routing Update After Repair**

The `IncrementalGRoute` class temporarily enables database callbacks to track changes, routes the modified nets, and updates the routing guides in the database.

Sources: [src/grt/src/GlobalRouter.cpp:525-538](), [src/grt/include/grt/GlobalRouter.h:595-608]()

### Guide Persistence

After repair, routing guides are saved to the database:

```cpp
// From GlobalRouter.cpp:513-538
saveGuides(nets_with_jumpers);  // After jumper insertion
// or
saveGuides(nets_to_repair);     // After diode insertion and rerouting
```

The guides are stored as `dbGuide` objects associated with each `dbNet`, preserving the layer assignment and bounding boxes for detailed routing.

Sources: [src/grt/src/GlobalRouter.cpp:513-538]()

## Key Algorithms and Data Structures

### R-tree Spatial Index

The repair system uses a Boost.Geometry R-tree to efficiently detect overlaps between diode placements and existing fixed instances:

```cpp
// Type definitions from RepairAntennas.h
using point = bg::model::point<int, 2, bg::cs::cartesian>;
using box = bg::model::box<point>;
using value = std::pair<box, int>;
using r_tree = bgi::rtree<value, bgi::quadratic<16>>;
```

The R-tree is populated with all fixed instances and placement blockages, enabling O(log n) overlap queries during diode placement.

Sources: [src/grt/src/RepairAntennas.h:41-42](), [src/grt/src/RepairAntennas.cpp:296-328]()

### Violation Tracking

The `antenna_violations_` map maintains the current set of violations:

| Key | Value | Purpose |
|-----|-------|---------|
| `odb::dbNet*` | `vector<ant::Violation>` | Multiple violations can exist per net on different layers |

After each repair iteration, nets with zero violations are removed from the map. The `has_new_violations_` flag tracks whether new violations appeared (indicating new nets need repair).

Sources: [src/grt/src/RepairAntennas.h:50-59](), [src/grt/src/RepairAntennas.cpp:94-107]()

### Diode Instance Management

Inserted diodes are tracked in `diode_insts_` vector for status management:

```cpp
// From RepairAntennas.cpp:282-285
diode_iterm->connect(net);
diode_insts_.push_back(diode_inst);
```

This enables batch operations like updating placement status:

```cpp
void RepairAntennas::setDiodesAndGatesPlacementStatus(
    odb::dbPlacementStatus placement_status)
{
  for (auto const& violation : antenna_violations_) {
    for (int i = 0; i < violation.second.size(); i++) {
      for (odb::dbITerm* gate : violation.second[i].gates) {
        gate->getInst()->setPlacementStatus(placement_status);
      }
    }
  }
  for (odb::dbInst* diode : diode_insts_) {
    diode->setPlacementStatus(placement_status);
  }
}
```

Sources: [src/grt/src/RepairAntennas.cpp:330-347]()

## TCL Command Interface

The antenna repair functionality is exposed through a TCL command:

```tcl
repair_antennas diode_cell \
    [-iterations iterations] \
    [-ratio_margin ratio_margin]
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `diode_cell` | string | required | Master cell name with LEF class CORE ANTENNACELL |
| `-iterations` | int | 1 | Maximum repair iterations (1 recommended for DRT) |
| `-ratio_margin` | float | 0.0 | Safety margin added to antenna ratio thresholds |

Example usage:
```tcl
# After global routing
global_route
repair_antennas sky130_fd_sc_hd__diode_2 -iterations 3

# After detailed routing  
detailed_route
repair_antennas sky130_fd_sc_hd__diode_2 -iterations 1
```

Sources: [src/grt/src/GlobalRouter.tcl:242-280]()

## Performance Considerations

### Parallelization

Antenna violation checking is parallelized using OpenMP:

```cpp
// From RepairAntennas.cpp:83-88
omp_set_num_threads(num_threads);
#pragma omp parallel for schedule(dynamic)
for (int i = 0; i < nets_to_repair.size(); i++) {
  odb::dbNet* db_net = nets_to_repair[i];
  checkNetViolations(db_net, diode_mterm, ratio_margin);
}
```

The dynamic schedule ensures load balancing when nets have varying complexity.

Sources: [src/grt/src/RepairAntennas.cpp:83-88]()

### Iteration Limits

For detailed routing, only one iteration is recommended:

```cpp
// From GlobalRouter.cpp:485-490
if (haveDetailedRoutes(nets_to_repair) && iterations != 1) {
  logger_->warn(GRT, 121,
      "repair_antennas should perform only one iteration when the "
      "routing source is detailed routing.");
}
```

This is because detailed rerouting is expensive and typically converges in a single pass.

Sources: [src/grt/src/GlobalRouter.cpp:485-490]()

## Error Handling and Edge Cases

### Missing or Invalid Diode Cell

The system validates the diode cell before attempting repairs:

```cpp
// From GlobalRouter.cpp and RepairAntennas.cpp
if (diode_mterm == nullptr) {
  diode_mterm = repair_antennas_->findDiodeMTerm();
  if (diode_mterm == nullptr) {
    logger_->warn(GRT, 246, "No diode with LEF class CORE ANTENNACELL found.");
    return 0;
  }
}

if (repair_antennas_->diffArea(diode_mterm) == 0.0) {
  logger_->error(GRT, 244, "Diode {}/{} ANTENNADIFFAREA is zero.",
                 diode_mterm->getMaster()->getConstName(),
                 diode_mterm->getConstName());
}
```

Sources: [src/grt/src/GlobalRouter.cpp:461-476]()

### Illegal Diode Placement

When diodes cannot be placed legally (e.g., outside core area or overlapping with fixed instances), they are marked for detailed placement legalization:

```cpp
// From RepairAntennas.cpp:266-280
if (!legally_placed) {
  illegal_diode_placement_count_++;
}

const odb::Rect& core_area = block_->getCoreArea();
odb::dbInst* sink_inst = gate->getInst();
if (core_area.contains(inst_rect) && !sink_inst->getMaster()->isBlock()
    && legally_placed) {
  diode_inst->setPlacementStatus(odb::dbPlacementStatus::FIRM);
} else {
  diode_inst->setPlacementStatus(odb::dbPlacementStatus::PLACED);
}
```

Illegally placed diodes use `PLACED` status, allowing the detailed placer to move them to legal positions.

Sources: [src/grt/src/RepairAntennas.cpp:266-280]()

### Unfixable Violations

Some violations cannot be repaired by diode insertion:

```cpp
// From RepairAntennas.cpp:208-220
if (violation.diode_count_per_gate > 0) {
  // Insert diodes
} else {
  repair_failures = true;
}
```

This occurs when the required discharge area exceeds what diodes can provide, indicating a fundamental routing or technology issue.

Sources: [src/grt/src/RepairAntennas.cpp:194-220]()

## Metrics and Reporting

The repair system reports key metrics:

```cpp
// From GlobalRouter.cpp
logger_->info(GRT, 15, "Inserted {} diodes.", 
              repair_antennas_->getDiodesCount());
logger_->metric("antenna_diodes_count", total_diodes_count_);
```

The total diode count accumulates across all iterations and is reported both as a log message and as a metric for automated analysis.

Sources: [src/grt/src/GlobalRouter.cpp:528-544]()

---

