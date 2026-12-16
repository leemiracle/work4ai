<!-- source: DeepWiki mcp.deepwiki.com · repo sommer/veins · page 4 Advanced Features · fetched 2026-11-22 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [print-veins-version](print-veins-version)
- [src/veins/base/modules/BaseMacLayer.cc](src/veins/base/modules/BaseMacLayer.cc)
- [src/veins/base/modules/BaseMacLayer.h](src/veins/base/modules/BaseMacLayer.h)
- [src/veins/base/utils/FindModule.h](src/veins/base/utils/FindModule.h)
- [src/veins/modules/obstacle/Obstacle.cc](src/veins/modules/obstacle/Obstacle.cc)
- [src/veins/modules/obstacle/Obstacle.h](src/veins/modules/obstacle/Obstacle.h)
- [src/veins/modules/obstacle/ObstacleControl.cc](src/veins/modules/obstacle/ObstacleControl.cc)
- [src/veins/modules/obstacle/ObstacleControl.h](src/veins/modules/obstacle/ObstacleControl.h)
- [src/veins/modules/obstacle/ObstacleControl.ned](src/veins/modules/obstacle/ObstacleControl.ned)
- [src/veins/modules/utility/BBoxLookup.cc](src/veins/modules/utility/BBoxLookup.cc)
- [src/veins/modules/utility/BBoxLookup.h](src/veins/modules/utility/BBoxLookup.h)
- [src/veins/modules/world/annotations/AnnotationManager.cc](src/veins/modules/world/annotations/AnnotationManager.cc)
- [src/veins/modules/world/annotations/AnnotationManager.h](src/veins/modules/world/annotations/AnnotationManager.h)
- [src/veins/veins.h](src/veins/veins.h)
- [subprojects/veins_catch/configure](subprojects/veins_catch/configure)
- [subprojects/veins_inet/configure](subprojects/veins_inet/configure)
- [subprojects/veins_inet/print-veins_inet-version](subprojects/veins_inet/print-veins_inet-version)
- [subprojects/veins_inet/src/scripts/veins_inet_run.in.py](subprojects/veins_inet/src/scripts/veins_inet_run.in.py)
- [subprojects/veins_inet/src/veins_inet/veins_inet.h](subprojects/veins_inet/src/veins_inet/veins_inet.h)
- [subprojects/veins_inet3/configure](subprojects/veins_inet3/configure)
- [subprojects/veins_inet3/print-veins_inet-version](subprojects/veins_inet3/print-veins_inet-version)
- [subprojects/veins_inet3/src/veins_inet/veins_inet.h](subprojects/veins_inet3/src/veins_inet/veins_inet.h)
- [subprojects/veins_testsims/configure](subprojects/veins_testsims/configure)

</details>



This document covers the extended functionality available in Veins beyond the core communication and mobility systems. These advanced features include integration with the INET framework for full network protocol stacks, obstacle modeling for realistic signal propagation, and utility components that support simulation development and visualization.

For information about the core Veins communication stack, see [Wireless Communication Stack](#3.2). For basic mobility management, see [Mobility Management](#3.3).

## INET Framework Integration

Veins provides two separate integration packages for the INET framework: `veins_inet` for INET 4.x and `veins_inet3` for INET 3.x. These integrations enable the use of full TCP/IP protocol stacks alongside Veins' specialized vehicular communication capabilities.

### Integration Architecture

```mermaid
graph TB
    subgraph "INET Integration Subprojects"
        INET4[veins_inet<br/>INET 4.x Integration]
        INET3[veins_inet3<br/>INET 3.x Integration]
    end
    
    subgraph "Configuration System"
        CONF4[configure<br/>veins_inet]
        CONF3[configure<br/>veins_inet3]
        VER4[print-veins_inet-version<br/>veins_inet]
        VER3[print-veins_inet-version<br/>veins_inet3]
    end
    
    subgraph "Core Dependencies"
        VEINS[Veins Core<br/>src/veins]
        INET_FW[INET Framework<br/>External Dependency]
        OMNET[OMNeT++<br/>Simulation Platform]
    end
    
    subgraph "Version Compatibility"
        INET4_VERSIONS["INET 4.2.0 - 4.5.4<br/>Supported Versions"]
        INET3_VERSIONS["INET 3.6.5 - 3.8.2<br/>Supported Versions"]
    end
    
    %% Configuration relationships
    CONF4 -->|"Configures Build"| INET4
    CONF3 -->|"Configures Build"| INET3
    VER4 -->|"Version Check"| INET4
    VER3 -->|"Version Check"| INET3
    
    %% Dependency relationships
    INET4 -->|"Links Against"| VEINS
    INET4 -->|"Links Against"| INET_FW
    INET3 -->|"Links Against"| VEINS
    INET3 -->|"Links Against"| INET_FW
    VEINS -->|"Built On"| OMNET
    INET_FW -->|"Built On"| OMNET
    
    %% Version constraints
    INET4 -.->|"Requires"| INET4_VERSIONS
    INET3 -.->|"Requires"| INET3_VERSIONS
    
    classDef integration fill:#e3f2fd
    classDef config fill:#f3e5f5
    classDef core fill:#e8f5e8
    classDef version fill:#fff3e0
    
    class INET4,INET3 integration
    class CONF4,CONF3,VER4,VER3 config
    class VEINS,INET_FW,OMNET core
    class INET4_VERSIONS,INET3_VERSIONS version
```

Sources: [subprojects/veins_inet/configure:1-166](), [subprojects/veins_inet3/configure:1-164](), [subprojects/veins_inet/src/veins_inet/veins_inet.h:1-55](), [subprojects/veins_inet3/src/veins_inet/veins_inet.h:1-55]()

### Configuration and Build System

The INET integration uses Python-based configuration scripts that automatically detect and validate dependencies:

| Component | INET 4.x Path | INET 3.x Path | Purpose |
|-----------|---------------|---------------|---------|
| Main Configuration | `subprojects/veins_inet/configure` | `subprojects/veins_inet3/configure` | Build system setup |
| Version Detection | `print-veins_inet-version` | `print-veins_inet-version` | Version compatibility checking |
| Run Scripts | `veins_inet_run.in.py` | N/A | Simulation execution |

The configuration system performs several critical validation steps:

```mermaid
flowchart TD
    START[configure] --> PARSE["Parse Command Line<br/>--with-veins --with-inet"]
    PARSE --> CHECK_VEINS["Check Veins Version<br/>print-veins-version"]
    CHECK_VEINS --> VEINS_OK{{"Veins 5.3.1<br/>Compatible?"}}
    VEINS_OK -->|No| VEINS_ERROR["Error: Version Mismatch"]
    VEINS_OK -->|Yes| CHECK_INET["Check INET Version<br/>Multiple Methods"]
    
    CHECK_INET --> INET_VERSION["Read Version File<br/>or Run Scripts"]
    INET_VERSION --> INET_OK{{"INET Version<br/>Compatible?"}}
    INET_OK -->|No| INET_ERROR["Warning: Unsupported Version"]
    INET_OK -->|Yes| BUILD_FLAGS["Generate Build Flags<br/>makemake_flags"]
    
    BUILD_FLAGS --> MAKEFILE["Generate Makefile<br/>opp_makemake"]
    MAKEFILE --> CONFIG_PY["Write config.py<br/>run_libs, run_neds"]
    CONFIG_PY --> DONE["Configuration Complete"]
    
    VEINS_ERROR --> FAIL[Exit with Error]
    INET_ERROR --> BUILD_FLAGS
    FAIL --> END[Process End]
    DONE --> END
```

Sources: [subprojects/veins_inet/configure:74-149](), [subprojects/veins_inet3/configure:74-147]()

### Version Compatibility Matrix

The integration supports specific version ranges with explicit compatibility checking:

| Integration | Supported INET Versions | Veins Requirement |
|-------------|-------------------------|-------------------|
| `veins_inet` | 4.2.0, 4.2.1-4.2.5, 4.2.8-4.2.10, 4.3.0-4.3.8, 4.4.0-4.4.2, 4.5.0-4.5.4 | 5.1+ |
| `veins_inet3` | 3.6.5-3.6.8, 3.7.0-3.7.1, 3.8.1-3.8.2 | 5.1+ |

Sources: [subprojects/veins_inet/configure:106](), [subprojects/veins_inet3/configure:106](), [subprojects/veins_inet/src/veins_inet/veins_inet.h:40-45](), [subprojects/veins_inet3/src/veins_inet/veins_inet.h:40-45]()

## Obstacle Modeling and Environmental Effects

Veins provides a comprehensive obstacle modeling system that simulates the impact of physical structures on radio wave propagation. This system enables realistic simulation of urban environments where buildings, terrain, and other obstacles affect communication.

### Obstacle System Architecture

```mermaid
graph TB
    subgraph "Obstacle Management"
        OC[ObstacleControl<br/>Central Manager]
        OBS[Obstacle<br/>Individual Obstacles]
        BBOX[BBoxLookup<br/>Spatial Index]
    end
    
    subgraph "Configuration and Data"
        XML[obstacles.xml<br/>Configuration]
        TYPES[Obstacle Types<br/>Attenuation Parameters]
        SHAPES[Polygon Shapes<br/>Coordinate Lists]
    end
    
    subgraph "Signal Processing Integration"
        ANALOGUE[AnalogueModels<br/>Signal Filtering]
        ATTEN[Attenuation Calculation<br/>Path Loss]
        CACHE[Result Cache<br/>Performance Optimization]
    end
    
    subgraph "Visualization Support"
        AM[AnnotationManager<br/>Visual Representation]
        TRACI[TraCI Integration<br/>SUMO Display]
    end
    
    %% Data flow
    XML -->|"Loads"| OC
    OC -->|"Creates"| OBS
    OC -->|"Manages"| BBOX
    OBS -->|"Defines"| TYPES
    OBS -->|"Contains"| SHAPES
    
    %% Processing flow
    OC -->|"Calculates"| ATTEN
    BBOX -->|"Optimizes"| ATTEN
    ATTEN -->|"Uses"| CACHE
    ATTEN -->|"Feeds"| ANALOGUE
    
    %% Visualization
    OC -->|"Displays"| AM
    AM -->|"Shows"| TRACI
    
    classDef management fill:#e3f2fd
    classDef config fill:#f3e5f5
    classDef processing fill:#e8f5e8
    classDef visual fill:#fff3e0
    
    class OC,OBS,BBOX management
    class XML,TYPES,SHAPES config
    class ANALOGUE,ATTEN,CACHE processing
    class AM,TRACI visual
```

Sources: [src/veins/modules/obstacle/ObstacleControl.h:43-125](), [src/veins/modules/obstacle/Obstacle.h:37-72](), [src/veins/modules/utility/BBoxLookup.h:46-85]()

### ObstacleControl Implementation

The `ObstacleControl` class serves as the central coordinator for obstacle management:

```mermaid
graph LR
    subgraph "ObstacleControl Core Methods"
        INIT[initialize<br/>Stage 1-2]
        ADD[addFromXml<br/>addFromTypeAndShape]
        CALC[calculateAttenuation<br/>Main Interface]
        INTERSECT[getIntersections<br/>Ray Tracing]
    end
    
    subgraph "Data Structures"
        OWNER[obstacleOwner<br/>unique_ptr vector]
        PERCUT[perCut<br/>Type Parameters]
        PERMETER[perMeter<br/>Type Parameters]
        CACHE_MAP[cacheEntries<br/>CacheKey -> double]
    end
    
    subgraph "Spatial Optimization"
        GRID[gridCellSize<br/>250m default]
        LOOKUP[bboxLookup<br/>BBoxLookup instance]
        DIRTY[isBboxLookupDirty<br/>Rebuild Flag]
    end
    
    %% Processing relationships
    INIT -->|"Sets up"| OWNER
    ADD -->|"Populates"| OWNER
    CALC -->|"Uses"| INTERSECT
    INTERSECT -->|"Queries"| LOOKUP
    CALC -->|"Caches in"| CACHE_MAP
    
    %% Data relationships
    OWNER -->|"Rebuilds"| LOOKUP
    GRID -->|"Configures"| LOOKUP
    DIRTY -->|"Triggers"| LOOKUP
    PERCUT -->|"Parameterizes"| CALC
    PERMETER -->|"Parameterizes"| CALC
```

Sources: [src/veins/modules/obstacle/ObstacleControl.h:100-111](), [src/veins/modules/obstacle/ObstacleControl.cc:52-89]()

### Spatial Indexing with BBoxLookup

The `BBoxLookup` class provides efficient spatial queries for large numbers of obstacles:

| Component | Data Structure | Purpose |
|-----------|----------------|---------|
| `bboxes` | `std::vector<Box>` | Contiguous bounding box storage |
| `obstacleLookup` | `std::vector<Obstacle*>` | Parallel obstacle pointer array |
| `bboxCells` | `std::vector<BBoxCell>` | Grid cell index structure |
| `cellSize` | `int` | Spatial grid resolution (default 250m) |

The spatial indexing algorithm divides the simulation area into a grid and assigns obstacles to cells based on their bounding boxes:

```mermaid
flowchart TD
    START[BBoxLookup Constructor] --> INIT["Initialize Grid<br/>numCols = scenarioX / cellSize<br/>numRows = scenarioY / cellSize"]
    INIT --> PHASE1["Phase 1: Build Proto-Cells<br/>std::vector<std::vector<Box>>"]
    
    PHASE1 --> BBOX_LOOP["For each Obstacle<br/>Calculate BBox"]
    BBOX_LOOP --> CELL_RANGE["Calculate Cell Range<br/>fromCol, toCol, fromRow, toRow"]
    CELL_RANGE --> ASSIGN["Assign to Cells<br/>protoCells[cellIndex].push_back(bbox)"]
    ASSIGN --> MORE_OBS{"More Obstacles?"}
    MORE_OBS -->|Yes| BBOX_LOOP
    MORE_OBS -->|No| PHASE2["Phase 2: Optimize Memory<br/>Contiguous Storage"]
    
    PHASE2 --> COPY["Copy to Final Vectors<br/>bboxes, obstacleLookup, bboxCells"]
    COPY --> DONE["Ready for Queries<br/>findOverlapping()"]
```

Sources: [src/veins/modules/utility/BBoxLookup.cc:93-159](), [src/veins/modules/utility/BBoxLookup.h:59-82]()

### Obstacle Configuration Format

Obstacles are defined in XML with type definitions and polygon shapes:

```xml
<obstacles>
    <type id="building" db-per-cut="9" db-per-meter="0.4" />
    <poly id="building#0" type="building" color="#F00" 
          shape="16,0 8,13.8564 -8,13.8564 -16,0 -8,-13.8564 8,-13.8564" />
</obstacles>
```

| Parameter | Description | Units |
|-----------|-------------|--------|
| `db-per-cut` | Attenuation per boundary crossing | dB |
| `db-per-meter` | Attenuation per meter inside obstacle | dB/m |
| `shape` | Polygon vertices as coordinate pairs | Simulation coordinates |

Sources: [src/veins/modules/obstacle/ObstacleControl.cc:104-146](), [src/veins/modules/obstacle/ObstacleControl.ned:32]()

## Utilities and Helper Components

Veins includes several utility components that support simulation development, module discovery, and visualization.

### Utility Components Architecture

```mermaid
graph TB
    subgraph "Module Discovery"
        FM[FindModule<br/>Template Class]
        AM_WRAP[AccessModuleWrap<br/>Cached Access]
        GET_SUB[getSubmodulesOfType<br/>Helper Function]
    end
    
    subgraph "Visualization System"
        ANNO_MGR[AnnotationManager<br/>Canvas Management]
        ANNO_TYPES[Annotation Types<br/>Point, Line, Polygon]
        GROUPS[Group Management<br/>Organized Display]
    end
    
    subgraph "Framework Integration"
        VEINS_H[veins.h<br/>Core Definitions]
        MAKE_UNIQUE[make_unique<br/>C++14 Compatibility]
        FIND_MODULE_PATH[findModuleByPath<br/>OMNeT++ Wrapper]
    end
    
    %% Usage relationships
    FM -->|"Implements"| AM_WRAP
    FM -->|"Used by"| GET_SUB
    ANNO_MGR -->|"Manages"| ANNO_TYPES
    ANNO_MGR -->|"Organizes"| GROUPS
    
    %% Framework support
    VEINS_H -->|"Provides"| MAKE_UNIQUE
    VEINS_H -->|"Provides"| FIND_MODULE_PATH
    FM -->|"Uses"| FIND_MODULE_PATH
    
    classDef discovery fill:#e3f2fd
    classDef visualization fill:#f3e5f5
    classDef framework fill:#e8f5e8
    
    class FM,AM_WRAP,GET_SUB discovery
    class ANNO_MGR,ANNO_TYPES,GROUPS visualization
    class VEINS_H,MAKE_UNIQUE,FIND_MODULE_PATH framework
```

Sources: [src/veins/base/utils/FindModule.h:37-171](), [src/veins/modules/world/annotations/AnnotationManager.h:39-185](), [src/veins/veins.h:67-117]()

### FindModule Template System

The `FindModule` template provides flexible module discovery capabilities:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `findSubModule(top)` | `T` | Find first matching submodule |
| `findSubModules(top)` | `std::vector<T>` | Find all matching submodules |
| `findGlobalModule()` | `T` | Find module in system module |
| `findHost(module)` | `cModule*` | Find host containing module |

The template supports both mutable and const pointer types, enabling safe access patterns:

```mermaid
flowchart TD
    START[Module Search Request] --> TYPE_CHECK["Template Type T<br/>Dynamic Cast Target"]
    TYPE_CHECK --> SEARCH_TYPE{"Search Type?"}
    
    SEARCH_TYPE -->|"findSubModule"| SUB_ITER["SubmoduleIterator<br/>Recursive Traversal"]
    SEARCH_TYPE -->|"findGlobalModule"| GLOBAL["getSystemModule()<br/>Top-level Search"]
    SEARCH_TYPE -->|"findHost"| HOST["Parent Traversal<br/>Until No Grandparent"]
    
    SUB_ITER --> CAST["dynamic_cast<T><br/>Type Validation"]
    GLOBAL --> SUB_ITER
    HOST --> PARENT_CHECK["Check Parent Chain<br/>Stop at Host Level"]
    
    CAST --> FOUND{"Match Found?"}
    FOUND -->|Yes| RETURN["Return Pointer"]
    FOUND -->|No| CONTINUE["Continue Search"]
    CONTINUE --> SUB_ITER
    PARENT_CHECK --> RETURN
    
    RETURN --> END[Result]
```

Sources: [src/veins/base/utils/FindModule.h:46-58](), [src/veins/base/utils/FindModule.h:86-121]()

### AnnotationManager Visualization

The `AnnotationManager` provides sophisticated visualization capabilities for both OMNeT++ GUI and SUMO integration:

| Annotation Type | GUI Representation | SUMO Representation |
|-----------------|--------------------|--------------------|
| `Point` | Text display | POI (Point of Interest) |
| `Line` | `cLineFigure` | TraCI Polygon |
| `Polygon` | `cPolygonFigure` | TraCI Polygon |

The annotation system supports grouping, scheduled erasure, and dynamic show/hide operations:

```mermaid
stateDiagram-v2
    [*] --> Created : drawPoint/Line/Polygon
    Created --> Visible : show()
    Created --> Hidden : par("draw") = false
    Visible --> Hidden : hide()
    Hidden --> Visible : show()
    Visible --> ScheduledErase : scheduleErase()
    Hidden --> ScheduledErase : scheduleErase()
    ScheduledErase --> [*] : Timer expires
    Visible --> [*] : erase()
    Hidden --> [*] : erase()
    
    note right of Created
        figure = nullptr
        traciPoiIds empty
    end note
    
    note right of Visible
        figure created
        TraCI objects added
    end note
```

Sources: [src/veins/modules/world/annotations/AnnotationManager.cc:202-412](), [src/veins/modules/world/annotations/AnnotationManager.h:43-139]()

---

