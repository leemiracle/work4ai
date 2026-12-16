<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · extra page Detailed Placement · fetched 2026-11-19 -->

# Detailed Placement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dpl/CMakeLists.txt](src/dpl/CMakeLists.txt)
- [src/dpl/include/dpl/Opendp.h](src/dpl/include/dpl/Opendp.h)
- [src/dpl/src/CheckPlacement.cpp](src/dpl/src/CheckPlacement.cpp)
- [src/dpl/src/DecapPlacement.cpp](src/dpl/src/DecapPlacement.cpp)
- [src/dpl/src/FillerPlacement.cpp](src/dpl/src/FillerPlacement.cpp)
- [src/dpl/src/MakeOpendp.cpp](src/dpl/src/MakeOpendp.cpp)
- [src/dpl/src/Opendp.cpp](src/dpl/src/Opendp.cpp)
- [src/dpl/src/Opendp.i](src/dpl/src/Opendp.i)
- [src/dpl/src/Opendp.tcl](src/dpl/src/Opendp.tcl)
- [src/dpl/src/Place.cpp](src/dpl/src/Place.cpp)
- [src/dpl/src/dbToOpendp.cpp](src/dpl/src/dbToOpendp.cpp)
- [src/drt/CMakeLists.txt](src/drt/CMakeLists.txt)
- [src/grt/CMakeLists.txt](src/grt/CMakeLists.txt)
- [src/grt/include/grt/MakeGlobalRouter.h](src/grt/include/grt/MakeGlobalRouter.h)
- [src/grt/src/MakeGlobalRouter.cpp](src/grt/src/MakeGlobalRouter.cpp)

</details>



The detailed placement system in OpenROAD (`dpl`) performs legalization and optimization of cell positions after global placement. This system takes a globally placed design and ensures all instances are placed in legal locations on the placement grid while minimizing displacement and optimizing various objectives like wirelength and timing. The system also handles filler cell insertion, padding management, and design rule checking for placed instances.

For information about global placement that precedes detailed placement, see [Global Placement](#4.2.1). For information about clock tree synthesis that typically follows detailed placement, see [Clock Tree Synthesis](#4.3).

## System Architecture

The detailed placement system is built around the `Opendp` class and several supporting infrastructure components:

```mermaid
graph TB
    subgraph "Detailed Placement Core"
        Opendp["Opendp<br/>Main Controller"]
        Grid["Grid<br/>Placement Grid Management"]
        Network["Network<br/>Netlist Representation"]
        Architecture["Architecture<br/>Row & Site Information"]
    end
    
    subgraph "Algorithms & Optimization"
        Place["Place.cpp<br/>Core Placement Logic"]
        CheckPlacement["CheckPlacement.cpp<br/>Legality Verification"]
        FillerPlacement["FillerPlacement.cpp<br/>Gap Filling"]
        DecapPlacement["DecapPlacement.cpp<br/>Decap Insertion"]
    end
    
    subgraph "Infrastructure & Data"
        Padding["Padding<br/>Cell Spacing Management"]
        PlacementDRC["PlacementDRC<br/>Design Rule Checking"]
        Objects["Node, Master, Group<br/>Core Data Objects"]
        Grid_Objects["Pixel, GridPt, DbuPt<br/>Grid Data Structures"]
    end
    
    subgraph "External Interfaces"
        OpenDB[("OpenDB Database<br/>odb::dbBlock, odb::dbInst")]
        TCL_API["TCL Commands<br/>detailed_placement, filler_placement"]
    end
    
    Opendp --> Grid
    Opendp --> Network
    Opendp --> Architecture
    Opendp --> Padding
    Opendp --> PlacementDRC
    
    Place --> Grid
    Place --> Network
    CheckPlacement --> Grid
    FillerPlacement --> Grid
    DecapPlacement --> Grid
    
    Grid --> Grid_Objects
    Network --> Objects
    Architecture --> Objects
    
    Opendp --> OpenDB
    TCL_API --> Opendp
    
    style Opendp fill:#e1f5fe
    style Grid fill:#f3e5f5
    style Network fill:#f3e5f5
```

**Sources:** [src/dpl/include/dpl/Opendp.h:85-357](), [src/dpl/src/Opendp.cpp:1-502](), [src/dpl/src/Place.cpp:1-1467]()

## Core Components

### Opendp Controller

The `Opendp` class serves as the main orchestrator for detailed placement operations. It manages the overall flow from database import through final legalization:

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `detailedPlacement()` | Main entry point for detailed placement | [src/dpl/src/Opendp.cpp:91-137]() |
| `importDb()` | Import design from OpenDB database | [src/dpl/src/dbToOpendp.cpp:35-48]() |
| `initGrid()` | Initialize placement grid structure | [src/dpl/src/Opendp.cpp:249-253]() |
| `place()` | Core placement algorithm | [src/dpl/src/Place.cpp:286-330]() |
| `checkPlacement()` | Verify placement legality | [src/dpl/src/CheckPlacement.cpp:27-138]() |

**Sources:** [src/dpl/include/dpl/Opendp.h:85-357](), [src/dpl/src/Opendp.cpp:42-502]()

### Grid Management

The `Grid` class manages the 2D placement grid that discretizes the placement area into sites where cells can be legally placed:

```mermaid
graph LR
    subgraph "Grid Structure"
        Grid_Class["Grid"]
        Pixel["Pixel<br/>{cell, util, is_valid, sites}"]
        GridPt["GridPt<br/>{GridX x, GridY y}"]
        DbuPt["DbuPt<br/>{DbuX x, DbuY y}"]
    end
    
    subgraph "Grid Operations"
        gridPixel["gridPixel(x, y)<br/>Access pixel at coordinates"]
        visitCellPixels["visitCellPixels()<br/>Iterate over cell footprint"]
        gridCovering["gridCovering()<br/>Get grid rectangle for cell"]
        legalGridPt["legalGridPt()<br/>Snap to legal grid position"]
    end
    
    Grid_Class --> Pixel
    Grid_Class --> GridPt
    Grid_Class --> DbuPt
    Grid_Class --> gridPixel
    Grid_Class --> visitCellPixels
    Grid_Class --> gridCovering
    Grid_Class --> legalGridPt
    
    Pixel --> Node["Node*<br/>Placed cell reference"]
```

**Sources:** [src/dpl/src/infrastructure/Grid.cpp](), [src/dpl/include/dpl/Opendp.h:330]()

### Network Representation

The `Network` class provides an abstraction layer over the OpenDB netlist, organizing instances and nets for placement operations:

```mermaid
graph TB
    Network["Network"]
    Node["Node<br/>Instance wrapper"]
    Master["Master<br/>Cell master wrapper"]
    Edge["Edge<br/>Net connection"]
    
    Network --> Node
    Network --> Master
    Network --> Edge
    
    Node --> dbInst["odb::dbInst<br/>Database instance"]
    Master --> dbMaster["odb::dbMaster<br/>Database master"]
    Edge --> dbNet["odb::dbNet<br/>Database net"]
    
    subgraph "Node Types"
        CELL["CELL<br/>Standard cell"]
        BLOCK["BLOCK<br/>Macro/blockage"]
        TERM["TERM<br/>Pin/terminal"]
    end
    
    Node --> CELL
    Node --> BLOCK
    Node --> TERM
```

**Sources:** [src/dpl/src/infrastructure/network.cxx](), [src/dpl/src/dbToOpendp.cpp:100-156]()

## Detailed Placement Flow

The detailed placement process follows a structured sequence of operations:

```mermaid
flowchart TD
    Start([Start]) --> ImportDB["importDb()<br/>Load design from OpenDB"]
    ImportDB --> AdjustOrient["adjustNodesOrient()<br/>Set initial orientations"]
    AdjustOrient --> InitGrid["initGrid()<br/>Create placement grid"]
    InitGrid --> SetFixed["setFixedGridCells()<br/>Mark fixed cell positions"]
    
    SetFixed --> HasRegions{Regions defined?}
    HasRegions -->|Yes| PlaceGroups["placeGroups()<br/>Handle constrained regions"]
    HasRegions -->|No| MainPlace["place()<br/>Main placement loop"]
    PlaceGroups --> MainPlace
    
    MainPlace --> MultiRow["Place multi-row cells first"]
    MultiRow --> SingleRow["Place single-row cells"]
    SingleRow --> UpdateDB["updateDbInstLocations()<br/>Write back to database"]
    UpdateDB --> CheckLegal["checkPlacement()<br/>Verify legality"]
    CheckLegal --> End([End])
    
    subgraph "Core Placement Algorithms"
        MapMove["mapMove()<br/>Find nearest legal site"]
        ShiftMove["shiftMove()<br/>Move nearby cells if needed"]
        RefineMove["refineMove()<br/>Local optimization"]
        SwapCells["swapCells()<br/>Cell swapping"]
    end
    
    MainPlace --> MapMove
    MapMove --> ShiftMove
    ShiftMove --> RefineMove
    RefineMove --> SwapCells
```

**Sources:** [src/dpl/src/Place.cpp:49-72](), [src/dpl/src/Place.cpp:286-330](), [src/dpl/src/Opendp.cpp:91-137]()

### Cell Placement Strategies

The system employs different strategies based on cell characteristics and placement constraints:

```mermaid
graph TB
    subgraph "Placement Decision Tree"
        CheckCell["Cell to place"]
        IsMultiRow{Multi-row cell?}
        IsInGroup{In constraint group?}
        IsFixed{Fixed cell?}
        
        CheckCell --> IsFixed
        IsFixed -->|Yes| SkipCell["Skip placement"]
        IsFixed -->|No| IsMultiRow
        IsMultiRow -->|Yes| MultiRowPlace["Multi-row placement<br/>Priority handling"]
        IsMultiRow -->|No| IsInGroup
        IsInGroup -->|Yes| GroupPlace["Group-constrained placement<br/>brickPlace1/brickPlace2"]
        IsInGroup -->|No| StandardPlace["Standard placement<br/>mapMove + shiftMove"]
    end
    
    subgraph "Search Algorithms"
        SearchNearestSite["searchNearestSite()<br/>Diamond search pattern"]
        CanBePlaced["canBePlaced()<br/>Check site availability"]
        CheckPixels["checkPixels()<br/>Verify footprint fits"]
        CheckRegionOverlap["checkRegionOverlap()<br/>Constraint compliance"]
    end
    
    StandardPlace --> SearchNearestSite
    GroupPlace --> SearchNearestSite
    MultiRowPlace --> SearchNearestSite
    SearchNearestSite --> CanBePlaced
    CanBePlaced --> CheckPixels
    CheckPixels --> CheckRegionOverlap
```

**Sources:** [src/dpl/src/Place.cpp:286-330](), [src/dpl/src/Place.cpp:686-778](), [src/dpl/src/Place.cpp:787-814]()

## Key Algorithms

### Site Search Algorithm

The `searchNearestSite()` function implements a diamond search pattern to find the closest legal placement site:

```mermaid
graph TB
    Start["Start at target position"]
    InitQueue["Initialize priority queue<br/>with center point"]
    
    Start --> InitQueue
    InitQueue --> PopQueue["Pop closest unvisited point"]
    PopQueue --> CheckLegal{"canBePlaced()?"}
    CheckLegal -->|Yes| Found["Return legal site"]
    CheckLegal -->|No| AddNeighbors["Add 4-connected neighbors<br/>to priority queue"]
    AddNeighbors --> QueueEmpty{"Queue empty?"}
    QueueEmpty -->|No| PopQueue
    QueueEmpty -->|Yes| NotFound["No legal site found"]
    
    subgraph "Displacement Constraints"
        MaxDispX["max_displacement_x_<br/>Maximum X movement"]
        MaxDispY["max_displacement_y_<br/>Maximum Y movement"]
        GroupBounds["Group boundary<br/>constraints"]
    end
    
    CheckLegal --> MaxDispX
    CheckLegal --> MaxDispY
    CheckLegal --> GroupBounds
```

**Sources:** [src/dpl/src/Place.cpp:686-778](), [src/dpl/src/Place.cpp:787-814]()

### Legality Checking

The placement legality verification involves multiple checks across different constraint types:

| Check Type | Function | Purpose |
|------------|----------|---------|
| Site Alignment | `checkInRows()` | Verify cell aligns with row sites |
| Overlap Detection | `checkOverlap()` | Detect cell-to-cell overlaps |
| Padding Compliance | `checkPadding()` | Verify spacing requirements |
| Region Constraints | `checkRegionPlacement()` | Validate group/region placement |
| Design Rules | `checkDRC()` | Technology-specific rule checking |

**Sources:** [src/dpl/src/CheckPlacement.cpp:27-138](), [src/dpl/src/CheckPlacement.cpp:324-354]()

## Integration Points

### OpenDB Interface

The detailed placement system integrates tightly with the OpenDB database through several key interfaces:

```mermaid
graph LR
    subgraph "OpenDB Entities"
        dbBlock["odb::dbBlock<br/>Design container"]
        dbInst["odb::dbInst<br/>Instance data"]
        dbMaster["odb::dbMaster<br/>Cell master"]
        dbRow["odb::dbRow<br/>Placement row"]
        dbRegion["odb::dbRegion<br/>Constraint region"]
    end
    
    subgraph "DPL Internal Objects"
        Node_Internal["Node<br/>Instance wrapper"]
        Master_Internal["Master<br/>Master wrapper"]
        Architecture_Internal["Architecture<br/>Row data"]
        Group_Internal["Group<br/>Region wrapper"]
    end
    
    dbInst --> Node_Internal
    dbMaster --> Master_Internal
    dbRow --> Architecture_Internal
    dbRegion --> Group_Internal
    
    subgraph "Data Flow"
        Import["importDb()<br/>DB → DPL objects"]
        Export["updateDbInstLocations()<br/>DPL → DB update"]
    end
    
    dbBlock --> Import
    Export --> dbInst
```

**Sources:** [src/dpl/src/dbToOpendp.cpp:35-48](), [src/dpl/src/Opendp.cpp:139-157]()

### Command Interface

The system exposes its functionality through TCL commands that provide user-friendly access to detailed placement operations:

| Command | Function | Purpose |
|---------|----------|---------|
| `detailed_placement` | `detailed_placement_cmd()` | Run detailed placement |
| `check_placement` | `check_placement_cmd()` | Verify placement legality |
| `filler_placement` | `filler_placement_cmd()` | Insert filler cells |
| `set_placement_padding` | `set_padding_*()` | Configure cell padding |
| `optimize_mirroring` | `optimize_mirroring_cmd()` | Optimize cell orientations |

**Sources:** [src/dpl/src/Opendp.tcl:9-55](), [src/dpl/src/Opendp.i:20-118]()

---

