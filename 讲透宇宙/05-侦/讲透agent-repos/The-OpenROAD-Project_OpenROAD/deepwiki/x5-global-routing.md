<!-- source: DeepWiki mcp.deepwiki.com · repo The-OpenROAD-Project/OpenROAD · extra page Global Routing · fetched 2026-11-19 -->

# Global Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



## Purpose and Scope

Global routing determines approximate routing paths for all nets in a design by dividing the die area into a coarse grid of routing tiles (GCells) and assigning nets to sequences of GCells. This produces routing guides that constrain subsequent detailed routing. The global router handles net decomposition, congestion analysis, layer assignment, and antenna violation repair.

For pin placement and I/O planning, see [IO Placement](#4.1.1). For detailed routing that follows the global routing guides, see [Detailed Routing](#4.4.2). For timing-driven optimizations that interact with routing, see [Resizer and Gate Sizing](#4.5.1).

**Sources:** [src/grt/README.md:1-6]()

## System Architecture

The global routing system consists of two main components: `GlobalRouter` acts as the orchestrator that interfaces with OpenDB and OpenSTA, while `FastRouteCore` implements the core routing algorithms.

```mermaid
graph TB
    subgraph "User Interface"
        TCL["TCL Commands<br/>global_route, repair_antennas"]
        PYTHON["Python API"]
    end
    
    subgraph "GlobalRouter Orchestrator"
        GR["GlobalRouter<br/>src/grt/include/grt/GlobalRouter.h"]
        GRID["Grid<br/>GCell Management"]
        NETMAP["db_net_map_<br/>Net* instances"]
    end
    
    subgraph "FastRoute Engine"
        FR["FastRouteCore<br/>src/fastroute/include/FastRoute.h"]
        FRNET["FrNet structures<br/>nets_ vector"]
        STTREE["sttrees_<br/>Steiner Trees"]
        GRAPH2D["Graph2D<br/>2D routing graph"]
    end
    
    subgraph "Database Layer"
        ODB["OpenDB<br/>Physical Data"]
        STA["OpenSTA<br/>Timing Data"]
    end
    
    subgraph "Support Modules"
        STT["SteinerTreeBuilder<br/>stt::"]
        ANT["AntennaChecker<br/>ant::"]
        REPAIR["RepairAntennas<br/>src/grt/src/RepairAntennas.cpp"]
    end
    
    TCL --> GR
    PYTHON --> GR
    
    GR --> ODB
    GR --> STA
    GR --> GRID
    GR --> NETMAP
    GR --> FR
    GR --> STT
    GR --> ANT
    GR --> REPAIR
    
    FR --> FRNET
    FR --> STTREE
    FR --> GRAPH2D
    
    NETMAP -.->|maps to| FRNET
    STT --> STTREE
    REPAIR --> ANT
    
    style GR fill:#e1f5ff
    style FR fill:#ffe1e1
    style ODB fill:#fff4e1
```

**Diagram: Global Router System Architecture**

The `GlobalRouter` class [src/grt/include/grt/GlobalRouter.h:114-563]() manages:
- Routing grid initialization via `Grid` [src/grt/src/GlobalRouter.cpp:623-640]()
- Net-to-FrNet mapping via `db_net_map_` [src/grt/include/grt/GlobalRouter.h:503]()
- Interaction with OpenDB and OpenSTA [src/grt/include/grt/GlobalRouter.h:542-543]()
- Guide generation and saving [src/grt/src/GlobalRouter.cpp:381-388]()

The `FastRouteCore` class [src/grt/src/fastroute/include/FastRoute.h:89-593]() implements:
- Maze routing algorithms [src/grt/src/fastroute/src/maze.cpp]()
- 3D layer assignment [src/grt/src/fastroute/src/maze3D.cpp]()
- Steiner tree management via `sttrees_` [src/grt/src/fastroute/include/FastRoute.h:603]()
- 2D routing graph via `Graph2D` [src/grt/src/fastroute/include/Graph2D.h:21-112]()

**Sources:** [src/grt/include/grt/GlobalRouter.h:114-563](), [src/grt/src/fastroute/include/FastRoute.h:89-593](), [src/grt/src/GlobalRouter.cpp:66-107]()

## Routing Grid and GCells

The routing area is divided into a uniform grid of rectangular tiles called GCells (Global Cells). Each GCell boundary edge has a capacity based on the number of routing tracks that cross it.

```mermaid
graph TB
    subgraph "Grid Initialization"
        INIT["initCoreGrid()<br/>src/grt/src/GlobalRouter.cpp:623"]
        INITGRID["initGrid()<br/>Creates Grid object"]
        FINDPITCH["findTrackPitches()<br/>Extracts track info"]
        SETCAP["setCapacities()<br/>Computes edge capacities"]
    end
    
    subgraph "Grid Data Structures"
        GRID["Grid Class<br/>grid_"]
        XGRID["x_grid_, y_grid_<br/>Grid dimensions"]
        TILESIZE["tile_size_<br/>GCell size in DBU"]
        GRIDAREA["grid_area_<br/>Die bounds"]
    end
    
    subgraph "Capacity Management"
        HEDGES["h_edges_3D_[layer][y][x]<br/>Horizontal edge capacity"]
        VEDGES["v_edges_3D_[layer][y][x]<br/>Vertical edge capacity"]
        CAP["cap: routing tracks<br/>usage: nets using edge"]
        GRAPH["Graph2D<br/>2D edge aggregation"]
    end
    
    subgraph "Track System"
        TRACKS["RoutingTracks<br/>Per-layer track info"]
        TRACKINIT["routing_tracks_<br/>Vector per layer"]
        TRACKPITCH["track_pitch<br/>Spacing between tracks"]
    end
    
    INIT --> INITGRID
    INIT --> FINDPITCH
    INIT --> SETCAP
    
    INITGRID --> GRID
    GRID --> XGRID
    GRID --> TILESIZE
    GRID --> GRIDAREA
    
    SETCAP --> HEDGES
    SETCAP --> VEDGES
    HEDGES --> CAP
    VEDGES --> CAP
    
    HEDGES --> GRAPH
    VEDGES --> GRAPH
    
    FINDPITCH --> TRACKS
    TRACKS --> TRACKINIT
    TRACKINIT --> TRACKPITCH
    
    style GRID fill:#e1f5ff
    style HEDGES fill:#ffe1e1
    style VEDGES fill:#ffe1e1
```

**Diagram: GCell Grid Structure**

### Grid Initialization

The grid is initialized by `initCoreGrid()` [src/grt/src/GlobalRouter.cpp:623-640]():
1. `initGrid()` creates the `Grid` object with die bounds and tile size
2. `findTrackPitches()` extracts routing track information per layer [src/grt/src/GlobalRouter.cpp:626]()
3. `setCapacities()` computes edge capacities based on tracks [src/grt/src/GlobalRouter.cpp:696-751]()

### Capacity Calculation

Edge capacity is computed by `computeGCellCapacity()` [src/grt/src/GlobalRouter.cpp:753-783]():
```
capacity = number of routing tracks that cross the GCell boundary
```

For each GCell edge at position `(x, y)`, the capacity depends on:
- Track initialization point: `track_init`
- Track pitch: `track_pitch`
- Total track count: `track_count`
- GCell boundaries: computed by `getGCellRect()` [src/grt/src/GlobalRouter.cpp:785-803]()

The tracks within the GCell boundary are counted: [src/grt/src/GlobalRouter.cpp:766-782]()
```cpp
first_track = (min_bound <= track_init) ? 0 : ((min_bound - track_init + track_pitch - 1) / track_pitch);
last_track = (max_bound < track_init) ? -1 : ((max_bound - track_init - 1) / track_pitch);
capacity = last_track - first_track + 1;
```

### 3D Edge Structures

Capacities are stored in 3D arrays indexed by `[layer][y][x]`:
- `h_edges_3D_`: Horizontal edges [src/grt/src/fastroute/include/FastRoute.h:626]()
- `v_edges_3D_`: Vertical edges [src/grt/src/fastroute/include/FastRoute.h:627]()

Each edge tracks:
- `cap`: Maximum capacity (number of tracks)
- `usage`: Current usage by routed nets
- `red`: Capacity reduction from obstructions
- `real_cap`: Original capacity before adjustments

**Sources:** [src/grt/src/GlobalRouter.cpp:623-803](), [src/grt/src/fastroute/include/FastRoute.h:626-627](), [src/grt/src/fastroute/src/FastRoute.cpp:367-399]()

## Routing Flow

The global routing process follows a sequential flow with iterative congestion refinement.

```mermaid
graph TB
    START["global_route()<br/>src/grt/src/GlobalRouter.cpp:301"]
    
    INIT["initFastRoute()<br/>Initialize routing structures"]
    INITLAYERS["initRoutingLayers()<br/>Setup layer info"]
    INITGRID["initCoreGrid()<br/>Create GCell grid"]
    SETCAP["setCapacities()<br/>Compute edge capacities"]
    ADJUST["applyAdjustments()<br/>Handle obstructions"]
    
    FINDNETS["findNets()<br/>Create Net objects"]
    INITNETLIST["initNetlist()<br/>Convert to FrNet"]
    
    ROUTE["findRouting()<br/>or cugr_->route()"]
    FASTRUN["fastroute_->run()<br/>Execute routing"]
    
    subgraph "Routing Algorithm"
        GENRSMT["gen_brk_RSMT()<br/>Generate Steiner trees"]
        ROUTE2D["mazeRouteMSMD()<br/>2D maze routing"]
        LAYER3D["layerAssignmentV4()<br/>Assign layers"]
        ROUTE3D["mazeRouteMSMDOrder3D()<br/>3D refinement"]
        FILLVIA["fillVIA()<br/>Add via stacks"]
    end
    
    ADDGUIDES["addRemainingGuides()<br/>Handle special nets"]
    MERGE["mergeSegments()<br/>Combine segments"]
    
    SAVEGUIDES["saveGuides()<br/>Write to database"]
    CONGESTION["saveCongestion()<br/>Update congestion"]
    
    START --> INIT
    INIT --> INITLAYERS
    INITLAYERS --> INITGRID
    INITGRID --> SETCAP
    SETCAP --> ADJUST
    
    INIT --> FINDNETS
    FINDNETS --> INITNETLIST
    
    INITNETLIST --> ROUTE
    ROUTE --> FASTRUN
    
    FASTRUN --> GENRSMT
    GENRSMT --> ROUTE2D
    ROUTE2D --> LAYER3D
    LAYER3D --> ROUTE3D
    ROUTE3D --> FILLVIA
    
    FASTRUN --> ADDGUIDES
    ADDGUIDES --> MERGE
    
    MERGE --> SAVEGUIDES
    MERGE --> CONGESTION
    
    style START fill:#e1f5ff
    style FASTRUN fill:#ffe1e1
```

**Diagram: Global Routing Flow**

### Initialization Phase

1. **Layer Setup**: `initRoutingLayers()` [src/grt/src/GlobalRouter.cpp:642-675]() validates layer directions and track grids
2. **Grid Creation**: `initCoreGrid()` [src/grt/src/GlobalRouter.cpp:623-640]() sets up the GCell grid
3. **Capacity Setup**: `setCapacities()` [src/grt/src/GlobalRouter.cpp:696-751]() computes edge capacities from routing tracks
4. **Adjustments**: `applyAdjustments()` [src/grt/src/GlobalRouter.cpp:177-193]() applies:
   - Obstruction adjustments via `computeObstructionsAdjustments()` [src/grt/src/GlobalRouter.cpp:180]()
   - User global adjustments via `computeUserGlobalAdjustments()` [src/grt/src/GlobalRouter.cpp:185]()
   - User layer adjustments via `computeUserLayerAdjustments()` [src/grt/src/GlobalRouter.cpp:186]()
   - Region adjustments via `computeRegionAdjustments()` [src/grt/src/GlobalRouter.cpp:188-192]()

### Net Preparation Phase

1. **Net Discovery**: `findNets()` creates `Net` objects from `dbNet` instances [src/grt/src/GlobalRouter.cpp:148-174]()
2. **Pin Processing**: For each net, pins are located on the grid:
   - `makeItermPins()` processes instance terminal pins
   - `makeBtermPins()` processes block terminal pins
   - `findPins()` maps pins to GCell positions [src/grt/src/GlobalRouter.cpp:386]()
3. **FastRoute Conversion**: `initNetlist()` converts `Net*` to `FrNet` for routing

### Core Routing Phase

The main routing is performed by `fastroute_->run()` [src/grt/src/fastroute/src/FastRoute.cpp:851-901](), which executes:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `gen_brk_RSMT()` | Generate Rectilinear Steiner Minimal Trees |
| 2 | `convertToMazeroute()` | Convert Steiner edges to maze routes |
| 3 | `mazeRouteMSMD()` | Multi-source multi-destination maze routing (2D) |
| 4 | `layerAssignmentV4()` | Assign routing layers to 2D paths |
| 5 | `mazeRouteMSMDOrder3D()` | Refine with 3D maze routing |
| 6 | `fillVIA()` | Insert via stacks to connect layers |

### Post-Processing Phase

1. **Guide Addition**: `addRemainingGuides()` [src/grt/src/GlobalRouter.cpp:555]() handles:
   - Local nets (fully within one GCell)
   - Pad pin connections
2. **Segment Merging**: `mergeSegments()` [src/grt/src/GlobalRouter.cpp:560]() combines collinear segments
3. **Guide Saving**: `saveGuides()` writes route guides to OpenDB [src/grt/src/GlobalRouter.cpp:387]()
4. **Congestion Reporting**: `saveCongestion()` updates congestion metrics [src/grt/src/GlobalRouter.cpp:198-202]()

**Sources:** [src/grt/src/GlobalRouter.cpp:301-406](), [src/grt/src/GlobalRouter.cpp:548-565](), [src/grt/src/fastroute/src/FastRoute.cpp:851-901]()

## Net Decomposition and Steiner Trees

Nets with multiple pins are decomposed into two-pin connections using Rectilinear Steiner Minimal Trees (RSMT).

```mermaid
graph TB
    subgraph "Net to FrNet Conversion"
        NET["Net*<br/>OpenDB wrapper"]
        PINS["Pin objects<br/>getNumPins()"]
        MAKEFR["makeFastrouteNet()<br/>Create FrNet"]
        FRNET["FrNet<br/>FastRoute net"]
    end
    
    subgraph "Steiner Tree Generation"
        FLUTEAPI["stt_builder_->makeSteinerTree()<br/>External library"]
        RSMT["Tree<br/>RSMT structure"]
        COPY["copyStTree()<br/>src/fastroute/src/RSMT.cpp:61"]
        STTREE["StTree<br/>sttrees_[netID]"]
    end
    
    subgraph "StTree Components"
        NODES["nodes vector<br/>TreeNode[2*pins-2]"]
        EDGES["edges vector<br/>TreeEdge[2*pins-3]"]
        ROUTE["Route per edge<br/>route.grids, route.routelen"]
    end
    
    subgraph "TreeNode"
        NODEPOS["x, y: GCell coords"]
        NODENBR["nbr[3]: neighbor indices<br/>edge[3]: edge indices"]
        NODESTATUS["status: 0=Steiner, 2=pin"]
    end
    
    subgraph "TreeEdge"
        EDGEN["n1, n2: node indices"]
        EDGELEN["len: Manhattan distance"]
        EDGEROUTE["route: GPoint3D grids"]
    end
    
    NET --> PINS
    PINS --> MAKEFR
    MAKEFR --> FRNET
    
    FRNET --> FLUTEAPI
    FLUTEAPI --> RSMT
    RSMT --> COPY
    COPY --> STTREE
    
    STTREE --> NODES
    STTREE --> EDGES
    EDGES --> ROUTE
    
    NODES --> NODEPOS
    NODES --> NODENBR
    NODES --> NODESTATUS
    
    EDGES --> EDGEN
    EDGES --> EDGELEN
    EDGES --> EDGEROUTE
    
    style STTREE fill:#e1f5ff
    style FRNET fill:#ffe1e1
```

**Diagram: Steiner Tree Decomposition**

### Steiner Tree Construction

The process converts a multi-pin net into a tree structure:

1. **Pin Extraction**: Pins are extracted from `Net` objects with positions mapped to GCell coordinates
2. **RSMT Generation**: `stt_builder_->makeSteinerTree()` generates an RSMT using external library (FLUTE/PD)
3. **Tree Copying**: `copyStTree()` [src/grt/src/fastroute/src/RSMT.cpp:61-144]() converts to internal format:
   - Creates `TreeNode` for each pin and Steiner point
   - Creates `TreeEdge` for each tree branch
   - Builds adjacency information (`nbr[]` and `edge[]` arrays)

### StTree Data Structure

Each `StTree` [src/grt/src/fastroute/include/DataType.h:258-294]() contains:

| Field | Type | Description |
|-------|------|-------------|
| `num_terminals` | `int` | Number of pins in the net |
| `nodes` | `std::vector<TreeNode>` | Pin nodes and Steiner points |
| `edges` | `std::vector<TreeEdge>` | Connections between nodes |
| `node_to_pin_idx` | `std::map` | Maps node index to pin index |

### TreeNode Structure

Each `TreeNode` [src/grt/src/fastroute/include/DataType.h:203-228]() represents a pin or Steiner point:
- `x, y`: GCell coordinates
- `nbr[3]`: Up to 3 neighbor node indices
- `edge[3]`: Edge indices connecting to neighbors
- `status`: 0 for Steiner point, 2 for pin
- `botL, topL`: Layer range for the node

### TreeEdge Structure

Each `TreeEdge` [src/grt/src/fastroute/include/DataType.h:230-256]() represents a two-pin connection:
- `n1, n2`: Indices of connected nodes
- `len`: Manhattan distance between nodes
- `route`: `Route` structure containing the actual path
  - `grids`: Vector of `GPoint3D` (x, y, layer) coordinates
  - `routelen`: Number of segments
  - `type`: `RouteType` (NoRoute, LRoute, ZRoute, MazeRoute)

**Sources:** [src/grt/src/fastroute/src/RSMT.cpp:61-144](), [src/grt/src/fastroute/include/DataType.h:203-294]()

## Maze Routing Algorithms

FastRoute employs maze routing algorithms to find paths through the GCell grid while respecting capacity constraints.

```mermaid
graph TB
    subgraph "2D Maze Routing"
        MAZE2D["mazeRouteMSMD()<br/>src/fastroute/src/maze.cpp"]
        CONVERT["convertToMazerouteNet()<br/>Initialize edge routes"]
        NETORDER["netpinOrderInc()<br/>Sort nets by priority"]
        
        subgraph "Per Net Routing"
            NEWROUTE["newrouteL()<br/>Initial L/Z routing"]
            RIPUP["newRipupCheck()<br/>Check overflow"]
            REROUTE["maze routing loop"]
        end
    end
    
    subgraph "2D Maze Data Structures"
        HEAP["src_heap, dest_heap<br/>Priority queues"]
        DIST["d1[y][x], d2[y][x]<br/>Distance arrays"]
        PARENT["parent_x1, parent_y1<br/>Traceback arrays"]
        INREGION["in_region_[y][x]<br/>Search bounds"]
    end
    
    subgraph "3D Layer Assignment"
        LAYER["layerAssignmentV4()<br/>src/fastroute/src/utility.cpp"]
        FIXEDGE["fixEdgeAssignment()<br/>Choose best layer"]
        LAYERGRID["layer_grid[layer][seg]<br/>Available capacity per layer"]
    end
    
    subgraph "3D Maze Routing"
        MAZE3D["mazeRouteMSMDOrder3D()<br/>src/fastroute/src/maze3D.cpp"]
        
        subgraph "3D Search"
            HEAP3D["src_heap_3D, dest_heap_3D<br/>3D priority queues"]
            DIST3D["d1_3D[l][y][x], d2_3D[l][y][x]<br/>3D distance arrays"]
            DIR3D["directions_3D[l][y][x]<br/>Direction: North/South/East/West/Up/Down"]
        end
    end
    
    MAZE2D --> CONVERT
    CONVERT --> NETORDER
    NETORDER --> NEWROUTE
    NEWROUTE --> RIPUP
    RIPUP --> REROUTE
    
    NEWROUTE --> HEAP
    NEWROUTE --> DIST
    NEWROUTE --> PARENT
    NEWROUTE --> INREGION
    
    MAZE2D --> LAYER
    LAYER --> FIXEDGE
    FIXEDGE --> LAYERGRID
    
    LAYER --> MAZE3D
    MAZE3D --> HEAP3D
    MAZE3D --> DIST3D
    MAZE3D --> DIR3D
    
    style MAZE2D fill:#e1f5ff
    style MAZE3D fill:#ffe1e1
```

**Diagram: Maze Routing Algorithm Structure**

### 2D Maze Routing (Pattern Routing)

The 2D phase routes nets in the GCell grid plane, ignoring layers initially. The main function is `mazeRouteMSMD()` [src/grt/src/fastroute/src/maze.cpp].

**Algorithm Overview:**

1. **Net Ordering**: `netpinOrderInc()` [src/grt/src/fastroute/src/utility.cpp:125-174]() sorts nets by:
   - NDR priority (NDR nets first)
   - Clock nets (when resistance-aware)
   - Resistance-aware flag
   - Worst negative slack
   - Wirelength per pin

2. **Initial Routing**: `newrouteL()` attempts simple L-routes or Z-routes [src/grt/src/fastroute/src/route.cpp:459]()

3. **Maze Routing Loop**: For nets with congestion, perform bidirectional maze search:
   - **Setup**: `setupHeap()` initializes source and destination heaps
   - **Expand**: Explore neighboring GCells using Dijkstra-style expansion
   - **Cost Function**: `getCost()` [src/grt/src/fastroute/src/maze.cpp] computes edge cost based on:
     - Current usage vs. capacity
     - Historical congestion
     - Via cost if changing layers
   - **Traceback**: When source and destination meet, reconstruct path using parent arrays

4. **Rip-up and Reroute**: If congestion remains:
   - `newRipupCheck()` identifies congested edges
   - `newRipup()` removes existing routes [src/grt/src/fastroute/src/RipUp.cpp:36-70]()
   - Re-route with updated costs

### 2D Data Structures

The 2D maze routing uses arrays indexed by `[y][x]`:

| Structure | Purpose |
|-----------|---------|
| `d1[y][x]` | Distance from source tree |
| `d2[y][x]` | Distance from destination tree |
| `parent_x1[y][x]`, `parent_y1[y][x]` | Parent pointers for traceback from source |
| `parent_x3[y][x]`, `parent_y3[y][x]` | Parent pointers for traceback from destination |
| `in_region_[y][x]` | Boolean indicating if GCell is in search region |

Priority queues store pointers to distance values, enabling efficient minimum extraction [src/grt/src/fastroute/src/maze.cpp:411-461]().

### Layer Assignment

After 2D routing, `layerAssignmentV4()` [src/grt/src/fastroute/src/utility.cpp:541]() assigns each 2D segment to a metal layer:

1. **Build Layer Grid**: For each segment, evaluate available capacity on each layer
2. **Choose Layer**: `fixEdgeAssignment()` [src/grt/src/fastroute/src/utility.cpp:455-481]() selects the layer with:
   - Matching direction (horizontal/vertical)
   - Maximum available capacity
   - Within the net's min/max layer range
3. **Update Structures**: Set `TreeEdge.route.grids[i].layer` for each grid point

### 3D Maze Routing (Refinement)

The 3D phase refines routes by searching in the layer dimension. The main function is `mazeRouteMSMDOrder3D()` [src/grt/src/fastroute/src/maze3D.cpp].

**Key Differences from 2D:**

- Search space is 3D: `[layer][y][x]`
- Distance arrays are 3D: `d1_3D[l][y][x]`, `d2_3D[l][y][x]`
- Direction tracking includes `Up` and `Down` for vias: `directions_3D[l][y][x]`
- Via cost is added when moving between layers
- Heap operations use 3D pointers: `std::vector<int*>` for `src_heap_3D` and `dest_heap_3D`

**3D Maze Expansion:**

From a GCell `(x, y, layer)`, the algorithm explores 6 neighbors:
- North: `(x, y+1, layer)`
- South: `(x, y-1, layer)`
- East: `(x+1, y, layer)`
- West: `(x-1, y, layer)`
- Up: `(x, y, layer+1)` - adds via cost
- Down: `(x, y, layer-1)` - adds via cost

The cost function `getMazeRouteCost3D()` [src/grt/src/fastroute/src/maze3D.cpp] considers:
- Edge capacity and usage on the target layer
- Via penalty for layer changes
- Resistance if resistance-aware routing is enabled

### Via Insertion

After 3D routing, `fillVIA()` [src/grt/src/fastroute/src/utility.cpp:176-341]() adds via stacks:
- At pin locations: vias from pin layer to routing layer
- At Steiner points: vias connecting edges on different layers
- Via stacks cover the full range: `botL` to `topL` for each node

**Sources:** [src/grt/src/fastroute/src/maze.cpp](), [src/grt/src/fastroute/src/maze3D.cpp](), [src/grt/src/fastroute/src/utility.cpp:176-481](), [src/grt/src/fastroute/src/RipUp.cpp:36-70]()

## Layer Assignment

Layer assignment determines which metal layer each route segment uses, respecting layer direction preferences and capacity constraints.

### Layer Assignment Process

The layer assignment process operates on 2D routes produced by the initial maze routing phase:

```mermaid
graph TB
    START["layerAssignmentV4()<br/>src/fastroute/src/utility.cpp:541"]
    
    PREPROCESS["preProcessTechLayers()<br/>Cache layer info"]
    NETORDER["netpinOrderInc()<br/>Order nets by priority"]
    
    subgraph "Per Net Processing"
        PERNETSTART["For each net in tree_order_pv_"]
        PEREDGE["For each edge in net"]
        
        subgraph "Per Segment"
            BUILDGRID["Build layer_grid[layer][segment]<br/>Evaluate capacity per layer"]
            FIXASSIGN["fixEdgeAssignment()<br/>Choose best layer"]
            ASSIGN["assignEdge()<br/>Set route.grids[].layer"]
            UPDATE["Update 3D usage<br/>incrementEdge3DUsage()"]
        end
    end
    
    POSTPROCESS["ConvertToFull3DType2()<br/>Expand via stacks"]
    
    START --> PREPROCESS
    PREPROCESS --> NETORDER
    NETORDER --> PERNETSTART
    PERNETSTART --> PEREDGE
    PEREDGE --> BUILDGRID
    BUILDGRID --> FIXASSIGN
    FIXASSIGN --> ASSIGN
    ASSIGN --> UPDATE
    UPDATE --> PEREDGE
    PERNETSTART --> POSTPROCESS
    
    style START fill:#e1f5ff
    style FIXASSIGN fill:#ffe1e1
```

**Diagram: Layer Assignment Flow**

### Layer Selection Criteria

For each 2D route segment, `fixEdgeAssignment()` [src/grt/src/fastroute/src/utility.cpp:455-481]() evaluates each candidate layer:

1. **Direction Match**: Layer direction must match segment orientation
   - Horizontal segments require horizontal layers
   - Vertical segments require vertical layers
   - Check via `layer_directions_[l]` [src/grt/src/fastroute/include/FastRoute.h:614]()

2. **Capacity Check**: Available resources = `cap - usage` on layer
   - Computed from `h_edges_3D_[k][y][x]` or `v_edges_3D_[k][y][x]`
   - Stored in `layer_grid[l][k]` for evaluation

3. **Net Layer Range**: Layer must be within `[net.min_layer, net.max_layer]`

4. **Best Fit Selection**: Choose layer with maximum available capacity that meets criteria

### Edge Assignment

Once a layer is selected, `assignEdge()` [src/grt/src/fastroute/src/utility.cpp:536]() updates the route:

1. **Set Layer**: For each grid point in `TreeEdge.route.grids[]`, set `layer` field
2. **Update Usage**: Call `incrementEdge3DUsage()` [src/grt/src/fastroute/src/FastRoute.cpp:788-805]() to:
   - Increment `h_edges_3D_[k][y][x].usage` or `v_edges_3D_[k][y][x].usage`
   - Account for edge cost multiplier if NDR or critical net

### Via Stack Expansion

After layer assignment, `ConvertToFull3DType2()` [src/grt/src/fastroute/src/utility.cpp:53-103]() expands route segments to include all intermediate layers when crossing vias:

**Example:** If a route goes from layer 2 to layer 5 at position `(x, y)`:
- Original: `[(x, y, 2), (x, y, 5)]`
- Expanded: `[(x, y, 2), (x, y, 3), (x, y, 4), (x, y, 5)]`

This ensures the via stack is properly represented for subsequent processing.

### Resistance-Aware Layer Assignment

When resistance-aware routing is enabled [src/grt/include/grt/GlobalRouter.h:514]():

1. **Net Prioritization**: Critical nets (negative slack) are routed first
2. **Layer Preference**: Lower resistance layers (typically lower metal layers) are preferred
3. **Resistance Calculation**: `getLayerResistance()` [src/grt/src/fastroute/src/utility.cpp:537]() computes:
   ```
   resistance = (layer_sheet_resistance * length) / wire_width
   ```
4. **Cost Adjustment**: Edge costs are modified based on resistance contribution

**Sources:** [src/grt/src/fastroute/src/utility.cpp:455-541](), [src/grt/src/fastroute/src/FastRoute.cpp:788-805](), [src/grt/src/fastroute/src/utility.cpp:53-103]()

## Congestion Management

The global router tracks and manages routing congestion through capacity adjustments, overflow detection, and iterative refinement.

### Congestion Data Structures

```mermaid
graph TB
    subgraph "Edge Capacity Tracking"
        EDGE3D["h_edges_3D[l][y][x]<br/>v_edges_3D[l][y][x]"]
        CAP["cap: Maximum capacity"]
        USAGE["usage: Current usage"]
        RED["red: Capacity reduction"]
        OVERFLOW["overflow = usage - cap"]
    end
    
    subgraph "2D Graph Aggregation"
        GRAPH2D["Graph2D<br/>src/fastroute/include/Graph2D.h"]
        HEDGE["h_edges_[x][y]"]
        VEDGE["v_edges_[x][y]"]
        AGGCAP["Aggregated across layers"]
        ESTUSAGE["est_usage: Estimated from Steiner"]
    end
    
    subgraph "Congestion Metrics"
        TOTALOF["total_overflow_<br/>Sum of all overflows"]
        HAS2D["has_2D_overflow_<br/>Flag for 2D congestion"]
        PERLAYER["cap_per_layer_<br/>usage_per_layer_<br/>overflow_per_layer_"]
    end
    
    subgraph "Database Updates"
        DBCONG["updateDbCongestion()<br/>src/grt/src/GlobalRouter.cpp:434"]
        ODBEDGE["odb::dbGCellGrid"]
        HEATMAP["heatmap_->update()<br/>GUI visualization"]
    end
    
    EDGE3D --> CAP
    EDGE3D --> USAGE
    EDGE3D --> RED
    CAP --> OVERFLOW
    USAGE --> OVERFLOW
    
    EDGE3D --> GRAPH2D
    GRAPH2D --> HEDGE
    GRAPH2D --> VEDGE
    HEDGE --> AGGCAP
    VEDGE --> AGGCAP
    GRAPH2D --> ESTUSAGE
    
    EDGE3D --> TOTALOF
    EDGE3D --> HAS2D
    EDGE3D --> PERLAYER
    
    TOTALOF --> DBCONG
    PERLAYER --> DBCONG
    DBCONG --> ODBEDGE
    DBCONG --> HEATMAP
    
    style EDGE3D fill:#e1f5ff
    style GRAPH2D fill:#ffe1e1
```

**Diagram: Congestion Tracking System**

### Overflow Calculation

For each GCell edge, overflow is computed as:
```
overflow = max(0, usage - capacity)
```

Total overflow across the design: `total_overflow_ = sum of all edge overflows` [src/grt/src/fastroute/include/FastRoute.h:53]()

### Capacity Adjustments

The router supports multiple types of capacity adjustments:

| Adjustment Type | Function | Purpose |
|-----------------|----------|---------|
| Global | `setAdjustment()` | Uniform reduction across all edges |
| Per-Layer | `addLayerAdjustment()` | Layer-specific capacity scaling |
| Per-Region | `addRegionAdjustment()` | Regional capacity reduction |
| Obstructions | `computeObstructionsAdjustments()` | Blockages from instances/macros |

Adjustments are applied via `addAdjustment()` [src/grt/src/fastroute/src/FastRoute.cpp:458-545]():

```cpp
// For horizontal edge at (x, y, layer)
int reduce = cap - reducedCap;
h_edges_3D_[k][y][x].cap = reducedCap;
h_edges_3D_[k][y][x].red += reduce;
graph2d_.addCapH(x, y, -reduce);
graph2d_.addRedH(x, y, reduce);
```

### Obstruction Handling

`computeObstructionsAdjustments()` [src/grt/src/GlobalRouter.cpp:180]() reduces capacity for edges blocked by:

1. **Macro Instances**: `findInstancesObstructions()` detects macro blockages
2. **Fixed Instances**: Instances with FIXED or LOCKED placement
3. **Routing Obstructions**: Special nets and blockages
4. **Placement Blockages**: Hard blockages from DEF

For each obstruction:
- Compute overlapping GCells
- Calculate blocked tracks: `track_reduce = ceil(blocked_distance / track_pitch)`
- Apply via `applyObstructionAdjustment()` [src/grt/src/GlobalRouter.cpp:363-366]()

### Iterative Congestion Refinement

The main routing loop performs congestion-driven iterations:

```mermaid
graph TB
    START["run()<br/>src/fastroute/src/FastRoute.cpp:851"]
    
    INIT["gen_brk_RSMT()<br/>Initial Steiner trees"]
    CONVERT["convertToMazeroute()<br/>2D routing"]
    
    LOOP["Iteration loop<br/>up to overflow_iterations_"]
    
    CHECK["getOverflow2Dmaze()<br/>Compute total overflow"]
    DECISION{"Overflow > 0?"}
    
    ADJUST["Adjust edge costs<br/>Based on congestion history"]
    RIPUP["Select nets to rip-up<br/>From congested edges"]
    REROUTE["mazeRouteMSMD()<br/>Re-route selected nets"]
    
    LAYER["layerAssignmentV4()<br/>Assign layers"]
    MAZE3D["mazeRouteMSMDOrder3D()<br/>3D refinement"]
    
    DONE["Return routes"]
    
    START --> INIT
    INIT --> CONVERT
    CONVERT --> LOOP
    
    LOOP --> CHECK
    CHECK --> DECISION
    DECISION -->|Yes| ADJUST
    DECISION -->|No| LAYER
    
    ADJUST --> RIPUP
    RIPUP --> REROUTE
    REROUTE --> LOOP
    
    LAYER --> MAZE3D
    MAZE3D --> DONE
    
    style LOOP fill:#e1f5ff
    style REROUTE fill:#ffe1e1
```

**Diagram: Congestion Refinement Loop**

The congestion refinement process:

1. **Overflow Detection**: `getOverflow2Dmaze()` computes total overflow
2. **Cost Adjustment**: Increase costs on congested edges using history-based weighting
3. **Net Selection**: Identify nets using congested edges
4. **Rip-up**: Remove routes of selected nets via `newRipup()` [src/grt/src/fastroute/src/RipUp.cpp:36-70]()
5. **Reroute**: Re-route nets with updated costs via `mazeRouteMSMD()`
6. **Iteration Control**: Repeat up to `overflow_iterations_` (default 50) or until no overflow

### Congestion Reporting

Congestion information is reported via:

1. **Console Output**: `reportCongestion()` prints overflow statistics [src/grt/src/GlobalRouter.cpp:374-376]()
2. **File Output**: `-congestion_report_file` saves per-iteration metrics
3. **Database Update**: `updateDbCongestion()` [src/grt/src/GlobalRouter.cpp:434-444]() writes:
   - Per-GCell congestion to `odb::dbGCellGrid`
   - Per-layer overflow statistics
4. **GUI Heatmap**: `heatmap_->update()` visualizes congestion [src/grt/src/GlobalRouter.cpp:443]()

**Sources:** [src/grt/src/fastroute/src/FastRoute.cpp:458-545](), [src/grt/src/GlobalRouter.cpp:434-444](), [src/grt/src/fastroute/src/maze.cpp](), [src/grt/src/GlobalRouter.cpp:180]()

## Guide Generation

Global routing produces routing guides that constrain detailed routing to specific regions.

### Guide Structure

A routing guide consists of:
- A rectangular region in the GCell grid
- A metal layer
- Association with a specific net

Guides are represented as:
```cpp
using Guides = std::vector<std::pair<int, odb::Rect>>;
// pair<layer, rectangle>
```

### Guide Generation Process

```mermaid
graph TB
    subgraph "Route to Guide Conversion"
        ROUTES["routes_<br/>NetRouteMap"]
        GSEGMENT["GSegment<br/>(init_x, init_y, init_layer)<br/>(final_x, final_y, final_layer)"]
        TORECT["globalRoutingToBox()<br/>Convert segment to rectangle"]
        RECT["odb::Rect<br/>Guide bounding box"]
    end
    
    subgraph "Guide Types"
        NORMAL["Normal Segments<br/>From maze routing"]
        LOCAL["Local Nets<br/>addGuidesForLocalNets()"]
        PADPIN["Pad Connections<br/>connectTopLevelPins()"]
        ANTENNA["Jumper Guides<br/>From antenna repair"]
    end
    
    subgraph "Guide Saving"
        SAVEGUIDES["saveGuides()<br/>src/grt/src/GlobalRouter.cpp:387"]
        CLEARDB["dbNet->clearGuides()"]
        CREATEGUIDE["dbGuide::create()"]
        ODBGUIDE["odb::dbGuide"]
    end
    
    subgraph "Guide Loading"
        LOADGUIDES["loadGuidesFromDB()<br/>Read existing guides"]
        READGUIDES["readGuides()<br/>From file"]
        COMPUTEGRID["computeGCellGridPatternFromGuides()<br/>Infer grid from guides"]
    end
    
    ROUTES --> GSEGMENT
    GSEGMENT --> TORECT
    TORECT --> RECT
    
    NORMAL --> ROUTES
    LOCAL --> ROUTES
    PADPIN --> ROUTES
    ANTENNA --> ROUTES
    
    RECT --> SAVEGUIDES
    SAVEGUIDES --> CLEARDB
    CLEARDB --> CREATEGUIDE
    CREATEGUIDE --> ODBGUIDE
    
    ODBGUIDE --> LOADGUIDES
    LOADGUIDES --> ROUTES
    READGUIDES --> ROUTES
    READGUIDES --> COMPUTEGRID
    
    style SAVEGUIDES fill:#e1f5ff
    style ODBGUIDE fill:#ffe1e1
```

**Diagram: Guide Generation and Storage**

### Converting Routes to Guides

The function `globalRoutingToBox()` [src/grt/src/GlobalRouter.cpp:273]() converts a `GSegment` to an `odb::Rect`:

1. **Segment Type Check**:
   - Wire segment (same layer): Rectangle spans from `(init_x, init_y)` to `(final_x, final_y)`
   - Via segment (different layers): Rectangle is a point at via location

2. **Coordinate Conversion**:
   - GCell coordinates to DBU (database units)
   - Add half tile size for centering
   - Apply grid origin offset

3. **Rectangle Construction**:
   ```cpp
   odb::Rect guide_box(
     init_x_dbu - half_tile,
     init_y_dbu - half_tile,
     final_x_dbu + half_tile,
     final_y_dbu + half_tile
   );
   ```

### Special Guide Cases

1. **Local Nets**: `addGuidesForLocalNets()` [src/grt/src/GlobalRouter.cpp:398-401]()
   - Nets entirely within one GCell
   - Single guide covering the GCell and pin layers

2. **Pad Pin Connections**: `connectTopLevelPins()` [src/grt/src/GlobalRouter.cpp:402]()
   - Connections from core to pad ring
   - Guides extend to die boundary

3. **Antenna Repair Jumpers**: From `RepairAntennas::jumperInsertion()`
   - Layer-changing segments to break antenna paths
   - Marked with `dbNet->setJumpers(true)`

### Saving Guides to Database

`saveGuides()` [src/grt/src/GlobalRouter.cpp:387]() writes guides to OpenDB:

1. **Clear Existing**: `db_net->clearGuides()` removes old guides
2. **Create Guides**: For each segment in the route:
   ```cpp
   odb::dbGuide* guide = odb::dbGuide::create(db_net, layer, guide_box);
   ```
3. **Via Handling**: For via segments, guides are created on both connecting layers

### Loading Guides

Guides can be loaded from:

1. **OpenDB**: `loadGuidesFromDB()` reads existing guides from database
   - Used for incremental routing
   - Preserves guides from previous runs

2. **File**: `readGuides()` reads guides from text file (e.g., `.guide` format)
   - Format: `net_name (x1 y1 x2 y2) layer`
   - Used for importing guides from external tools

3. **Grid Inference**: `computeGCellGridPatternFromGuides()` [src/grt/src/GlobalRouter.cpp:426]()
   - Analyzes guide rectangles to infer GCell grid
   - Used when starting from guides without explicit grid

### Guide Format

Written guides (via `-guide_file`) use the format:
```
net_name
(
  x1 y1 x2 y2 layer_name
  x1 y1 x2 y2 layer_name
  ...
)
```

Where coordinates are in microns and layer_name is the metal layer name.

**Sources:** [src/grt/src/GlobalRouter.cpp:273](), [src/grt/src/GlobalRouter.cpp:387](), [src/grt/src/GlobalRouter.cpp:398-402](), [src/grt/src/GlobalRouter.cpp:426]()

## Antenna Repair

Antenna violations occur during fabrication when metal wires accumulate charge that can damage gate oxides. The router provides antenna repair through diode insertion and jumper insertion.

### Antenna Violation Detection

```mermaid
graph TB
    subgraph "Violation Detection Flow"
        START["checkAntennaViolations()<br/>src/grt/src/RepairAntennas.cpp:57"]
        MAKEWIRES["makeNetWiresFromGuides()<br/>Create dbWire from guides"]
        INITRULES["initAntennaRules()<br/>Load antenna rules from Liberty"]
        
        PARALLEL["Parallel loop<br/>omp parallel for"]
        CHECKNET["checkNetViolations()<br/>Per net"]
        GETVIOLS["getAntennaViolations()<br/>From AntennaChecker"]
        
        VIOLS["antenna_violations_<br/>map<dbNet*, vector<Violation>>"]
    end
    
    subgraph "Violation Structure"
        VIOL["ant::Violation"]
        LAYER["routing_level: Layer with violation"]
        GATES["gates: vector<dbITerm*><br/>Gate pins with violations"]
        DIODES["diode_count_per_gate<br/>Required diodes per gate"]
    end
    
    subgraph "Routing Source"
        SOURCE["routing_source_"]
        GRSOURCE["GlobalRouting:<br/>Use routes_ from GRT"]
        DRSOURCE["DetailedRouting:<br/>Use dbWire from DRT"]
    end
    
    START --> MAKEWIRES
    MAKEWIRES --> INITRULES
    INITRULES --> PARALLEL
    
    PARALLEL --> CHECKNET
    CHECKNET --> GETVIOLS
    GETVIOLS --> VIOLS
    
    VIOLS --> VIOL
    VIOL --> LAYER
    VIOL --> GATES
    VIOL --> DIODES
    
    START --> SOURCE
    SOURCE --> GRSOURCE
    SOURCE --> DRSOURCE
    
    style START fill:#e1f5ff
    style VIOLS fill:#ffe1e1
```

**Diagram: Antenna Violation Detection**

The antenna checking process [src/grt/src/RepairAntennas.cpp:57-112]():

1. **Wire Creation**: `makeNetWiresFromGuides()` converts routing guides to `dbWire` objects
2. **Parallel Checking**: Multi-threaded violation detection using OpenMP
3. **Violation Collection**: `antenna_violations_` maps each net to its violations
4. **Source Awareness**: Checks if guides come from global or detailed routing

Each `ant::Violation` contains:
- `routing_level`: Metal layer where violation occurs
- `gates`: Gate pins that are violated
- `diode_count_per_gate`: Number of diodes needed per gate

### Diode Insertion

```mermaid
graph TB
    subgraph "Diode Insertion Process"
        REPAIR["repairAntennas()<br/>src/grt/src/RepairAntennas.cpp:144"]
        FINDDIODE["findDiodeMTerm()<br/>Find ANTENNACELL master"]
        FIXED["getFixedInstances()<br/>Build R-tree of obstacles"]
        
        LOOPNET["For each violated net"]
        LOOPVIOL["For each violation"]
        LOOPGATE["For each gate"]
        
        INSERT["insertDiode()<br/>Create and place diode"]
        CREATE["dbInst::create()<br/>ANTENNA_N instance"]
        SETLOC["setDiodeLoc()<br/>Place near gate"]
        CONNECT["diode_iterm->connect(net)"]
        
        LEGALIZE["legalizePlacedCells()<br/>opendp_->detailedPlacement()"]
    end
    
    subgraph "Placement Strategy"
        VIOLAYER["violation_layer<br/>Determines placement direction"]
        VERTICAL["Vertical layer:<br/>Place vertically from gate"]
        HORIZONTAL["Horizontal layer:<br/>Place horizontally from gate"]
        RTREE["R-tree search<br/>Find nearby obstacles"]
        SNAPROW["Snap to row<br/>diodeInRow() check"]
    end
    
    subgraph "Placement Status"
        LEGAL["Core area, not macro:<br/>FIRM placement"]
        ILLEGAL["Out of core or macro pin:<br/>PLACED (needs legalization)"]
    end
    
    REPAIR --> FINDDIODE
    REPAIR --> FIXED
    REPAIR --> LOOPNET
    
    LOOPNET --> LOOPVIOL
    LOOPVIOL --> LOOPGATE
    LOOPGATE --> INSERT
    
    INSERT --> CREATE
    CREATE --> SETLOC
    SETLOC --> CONNECT
    
    SETLOC --> VIOLAYER
    VIOLAYER --> VERTICAL
    VIOLAYER --> HORIZONTAL
    SETLOC --> RTREE
    SETLOC --> SNAPROW
    
    SNAPROW --> LEGAL
    SNAPROW --> ILLEGAL
    
    LOOPNET --> LEGALIZE
    
    style INSERT fill:#e1f5ff
    style LEGALIZE fill:#ffe1e1
```

**Diagram: Diode Insertion Strategy**

The diode insertion process [src/grt/src/RepairAntennas.cpp:144-236]():

1. **Diode Master Selection**:
   - Find `dbMTerm` with LEF class `CORE ANTENNACELL`
   - Verify `ANTENNADIFFAREA` is non-zero
   - Use user-specified diode if provided

2. **Placement Location**:
   - `setDiodeLoc()` [src/grt/src/RepairAntennas.cpp:245-261]() places diode near gate
   - Direction depends on violation layer:
     - Vertical layer: Place vertically from gate
     - Horizontal layer: Place horizontally from gate
   - Use R-tree to avoid overlapping fixed instances [src/grt/src/RepairAntennas.cpp:296-311]()

3. **Instance Creation**:
   ```cpp
   dbInst* diode_inst = dbInst::create(
     block_, 
     diode_master, 
     "ANTENNA_N"  // N is unique index
   );
   ```

4. **Connection**: Connect diode pin to violated net

5. **Legalization**: `opendp_->detailedPlacement()` legalizes all diodes [src/grt/src/RepairAntennas.cpp:238-243]()

6. **Route Update**: `addDirtyNet()` marks net for re-routing [src/grt/src/RepairAntennas.cpp:216]()

### Jumper Insertion

For violations that cannot be fixed with diodes, jumper insertion breaks the antenna path by layer jumping:

```mermaid
graph TB
    subgraph "Jumper Insertion"
        JUMPER["jumperInsertion()<br/>src/grt/src/RepairAntennas.cpp"]
        BUILDGRAPH["buildGraph()<br/>Create segment graph"]
        FINDPATH["findViolatedPath()<br/>BFS from gate to driver"]
        SELECTSEG["selectJumperSegment()<br/>Choose segment to jump"]
        UPDATELAYER["updateFastRouteGridsLayer()<br/>Change segment layer"]
    end
    
    subgraph "Segment Graph"
        NODES["SegmentNode<br/>Per route segment"]
        ADJS["adjacencies<br/>Connected segments per layer"]
        LAYERS["LayerToSegmentNodeVector<br/>Segments grouped by layer"]
    end
    
    subgraph "Path Analysis"
        BFS["BFS from gate"]
        VIOLAREAS["Violation areas<br/>Accumulated PAR per segment"]
        VIOLPATH["Violated path<br/>Segments from gate to driver"]
    end
    
    subgraph "Segment Selection"
        CRITERIA["Selection criteria:"]
        MAXPAR["Maximum PAR reduction"]
        MINAREA["Minimum segment area"]
        JUMPLAYER["Jump to higher layer"]
    end
    
    JUMPER --> BUILDGRAPH
    BUILDGRAPH --> NODES
    NODES --> ADJS
    NODES --> LAYERS
    
    BUILDGRAPH --> FINDPATH
    FINDPATH --> BFS
    BFS --> VIOLAREAS
    VIOLAREAS --> VIOLPATH
    
    VIOLPATH --> SELECTSEG
    SELECTSEG --> CRITERIA
    CRITERIA --> MAXPAR
    CRITERIA --> MINAREA
    CRITERIA --> JUMPLAYER
    
    SELECTSEG --> UPDATELAYER
    
    style JUMPER fill:#e1f5ff
    style UPDATELAYER fill:#ffe1e1
```

**Diagram: Jumper Insertion Process**

Jumper insertion [src/grt/src/RepairAntennas.cpp] when diodes are insufficient:

1. **Graph Construction**: `buildGraph()` creates a segment connectivity graph
   - Each route segment becomes a `SegmentNode`
   - Adjacencies track connections per layer
   - Grouped by layer for efficient searching

2. **Path Finding**: `findViolatedPath()` uses BFS to find antenna path
   - Start from violated gate
   - Track cumulative PAR (perimeter-to-area ratio)
   - Identify path segments contributing to violation

3. **Segment Selection**: `selectJumperSegment()` chooses segment to layer-jump
   - Maximize PAR reduction
   - Prefer smaller segments (less impact on routing)
   - Jump to higher metal layer (typically better)

4. **Layer Update**: `updateFastRouteGridsLayer()` [src/grt/src/fastroute/src/FastRoute.cpp:910-946]()
   - Updates `TreeEdge.route.grids[i].layer` for selected segment
   - Updates `updateRouteGridsLayer()` in FastRoute structures

5. **Re-routing**: Net is marked dirty and re-routed to implement jumper

### Iterative Repair

The repair process iterates until violations are resolved:

```cpp
while (violations && itr < iterations) {
  checkAntennaViolations();  // Detect violations
  
  if (grt_routing) {
    jumperInsertion();       // Try jumpers first
    checkAntennaViolations(); // Re-check after jumpers
  }
  
  if (violations) {
    repairAntennas();        // Insert diodes
    updateRoutes();          // Re-route dirty nets
  }
  
  itr++;
}
```

Multiple iterations allow fixing violations that emerge after initial repairs [src/grt/src/GlobalRouter.cpp:492-542]().

**Sources:** [src/grt/src/RepairAntennas.cpp:57-236](), [src/grt/src/GlobalRouter.cpp:446-546](), [src/grt/src/fastroute/src/FastRoute.cpp:910-946]()

## Incremental Routing

Incremental routing allows re-routing specific nets after design changes without re-routing the entire design.

### Incremental Routing Architecture

```mermaid
graph TB
    subgraph "Database Callbacks"
        DBCBK["GRouteDbCbk<br/>src/grt/include/grt/GlobalRouter.h:568"]
        INSTMOVE["inDbPostMoveInst()"]
        INSTSWAP["inDbInstSwapMasterAfter()"]
        NETCREATE["inDbNetCreate()<br/>inDbNetDestroy()"]
        NETMERGE["inDbNetPreMerge()"]
        ITERMDIS["inDbITermPreDisconnect()<br/>inDbITermPostConnect()"]
        APUPDATE["inDbITermPostSetAccessPoints()"]
    end
    
    subgraph "Dirty Net Tracking"
        DIRTYSET["dirty_nets_<br/>set<dbNet*>"]
        ADDDIRTY["addDirtyNet()<br/>Mark net for re-route"]
    end
    
    subgraph "Incremental Modes"
        START["start_incremental:<br/>Enable callbacks"]
        RUNNING["Incremental mode:<br/>Track changes"]
        END["end_incremental:<br/>Route dirty nets"]
    end
    
    subgraph "Update Process"
        UPDATE["updateDirtyRoutes()<br/>src/grt/src/GlobalRouter.cpp:445"]
        UPDATENETS["updateDirtyNets()<br/>Check pin positions"]
        CHECKPOS["pinPositionsChanged()"]
        REROUTE["findRouting()<br/>Re-route changed nets"]
        MERGE["mergeResults()<br/>Combine with existing"]
    end
    
    DBCBK --> INSTMOVE
    DBCBK --> INSTSWAP
    DBCBK --> NETCREATE
    DBCBK --> NETMERGE
    DBCBK --> ITERMDIS
    DBCBK --> APUPDATE
    
    INSTMOVE --> ADDDIRTY
    INSTSWAP --> ADDDIRTY
    NETCREATE --> ADDDIRTY
    NETMERGE --> ADDDIRTY
    ITERMDIS --> ADDDIRTY
    APUPDATE --> ADDDIRTY
    
    ADDDIRTY --> DIRTYSET
    
    START --> DBCBK
    DBCBK --> RUNNING
    RUNNING --> END
    
    END --> UPDATE
    UPDATE --> UPDATENETS
    UPDATENETS --> CHECKPOS
    CHECKPOS --> REROUTE
    REROUTE --> MERGE
    
    style DBCBK fill:#e1f5ff
    style UPDATE fill:#ffe1e1
```

**Diagram: Incremental Routing System**

### Incremental Routing Modes

Incremental routing operates in three phases controlled by flags to `global_route()`:

| Mode | Flag | Behavior |
|------|------|----------|
| Start | `-start_incremental` | Enable callbacks, initialize structures, no routing |
| Running | (implicit) | Track database changes via callbacks |
| End | `-end_incremental` | Route dirty nets, disable callbacks |

### Database Callback Monitoring

The `GRouteDbCbk` class [src/grt/include/grt/GlobalRouter.h:568-591]() monitors database changes:

**Instance Changes**:
- `inDbPostMoveInst()`: Marks all nets connected to moved instance as dirty [src/grt/src/GlobalRouter.cpp:571-573]()
- `inDbInstSwapMasterAfter()`: Marks nets when instance master changes [src/grt/src/GlobalRouter.cpp:575-577]()

**Net Changes**:
- `inDbNetCreate()`: Adds new net to dirty set [src/grt/src/GlobalRouter.cpp:579-581]()
- `inDbNetDestroy()`: Removes net from routing structures [src/grt/src/GlobalRouter.cpp:583-585]()
- `inDbNetPreMerge()`: Merges routing for combined nets [src/grt/src/GlobalRouter.cpp:587-595]()

**Pin Changes**:
- `inDbITermPreDisconnect()`: Marks net when pin disconnects [src/grt/src/GlobalRouter.cpp:597-602]()
- `inDbITermPostConnect()`: Marks net when pin connects [src/grt/src/GlobalRouter.cpp:604-609]()
- `inDbITermPostSetAccessPoints()`: Updates when pin access points change (from DRT) [src/grt/src/GlobalRouter.cpp:611-613]()

### Dirty Net Processing

When `end_incremental` is called, `updateDirtyRoutes()` [src/grt/src/GlobalRouter.cpp:445]() processes changed nets:

1. **Update Net Data**: `updateDirtyNets()` [src/grt/src/GlobalRouter.cpp:810-842]()
   - Destroy old pin positions
   - Create new pins: `makeItermPins()`, `makeBtermPins()`
   - Check if pin positions changed: `pinPositionsChanged()` [src/grt/src/GlobalRouter.cpp:348]()
   - Clear old routes: `routes_[db_net].clear()`, `db_net->clearGuides()`

2. **Position Change Detection**:
   ```cpp
   bool pinPositionsChanged(Net* net) {
     std::multiset<RoutePt> current_pos;
     for (Pin& pin : net->getPins()) {
       current_pos.insert(pin.getOnGridPosition());
     }
     return current_pos != net->getLastPinPositions();
   }
   ```

3. **Re-routing**: Only nets with changed pin positions are re-routed via `findRouting()`

4. **Result Merging**: `mergeResults()` combines new routes with unchanged routes

### IncrementalGRoute Helper

The `IncrementalGRoute` class [src/grt/include/grt/GlobalRouter.h:595-608]() provides RAII-style incremental routing:

```cpp
{
  IncrementalGRoute incr_groute(this, block_);
  // Database modifications here
  // Callbacks track changes
  incr_groute.updateRoutes();
  // Destructor disables callbacks
}
```

This pattern is used internally by:
- `repairAntennas()`: For diode insertion [src/grt/src/GlobalRouter.cpp:525-537]()
- Resizer integration: When gates are resized

### Local Net Optimization

Nets that remain fully within one GCell are marked as "local" and skip routing:
- Detected during net processing
- Single guide covers the entire GCell
- No maze routing needed
- Reduces routing runtime for dense designs

**Sources:** [src/grt/include/grt/GlobalRouter.h:568-608](), [src/grt/src/GlobalRouter.cpp:445-842](), [src/grt/src/GlobalRouter.cpp:810-842]()

---

