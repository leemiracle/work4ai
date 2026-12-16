<!-- source: DeepWiki mcp.deepwiki.com · repo recastnavigation/recastnavigation · page 6 RecastDemo Application · fetched 2026-11-12 -->

# RecastDemo Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- RecastDemo/Source/Sample_TileMesh.cpp
- RecastDemo/Source/main.cpp

</details>



RecastDemo is an interactive visualization and testing application that demonstrates all aspects of the Recast Navigation library. The application provides a complete environment for loading 3D geometry, generating navigation meshes, testing pathfinding queries, and visualizing the internal data structures used throughout the navigation mesh pipeline. It serves as both a learning tool for understanding the system and a practical tool for debugging and tuning navigation mesh parameters.

## Purpose and Capabilities

RecastDemo provides the following capabilities:

1. **Mesh Loading**: Load 3D geometry files in OBJ format or GSET (geometry set) format
2. **Sample Implementations**: Multiple sample types demonstrating different navigation mesh generation approaches
3. **Interactive Building**: Configure parameters and build navigation meshes interactively
4. **Debug Visualization**: Visualize intermediate data structures (voxels, regions, contours, etc.)
5. **Testing Tools**: Interactive tools for pathfinding, tile editing, obstacle management, and crowd simulation
6. **Camera Controls**: Navigate the 3D viewport using mouse and keyboard

The application uses SDL2 for windowing and input handling, OpenGL for 3D rendering, and a custom immediate-mode GUI (imgui) for the user interface.

## High-Level Architecture

**Application Structure**

```mermaid
graph TB
    subgraph "RecastDemo Application"
        Main[main.cpp<br/>Main Loop & SDL/OpenGL Setup]
        
        subgraph "Core Components"
            InputGeom[InputGeom<br/>Geometry Loading & Management]
            BuildContext[BuildContext<br/>Logging & Timing]
            Sample[Sample Base Class<br/>Virtual Interface]
        end
        
        subgraph "Sample Implementations"
            SoloMesh[Sample_SoloMesh<br/>Single Mesh Generation]
            TileMesh[Sample_TileMesh<br/>Tiled Mesh Generation]
            TempObst[Sample_TempObstacles<br/>Dynamic Obstacles]
        end
        
        subgraph "Interactive Tools"
            NavTest[NavMeshTesterTool<br/>Pathfinding Queries]
            TileTool[NavMeshTileTool<br/>Tile Build/Remove]
            CrowdTool[CrowdTool<br/>Multi-Agent Simulation]
            Other[OffMeshConnectionTool<br/>ConvexVolumeTool<br/>NavMeshPruneTool]
        end
        
        subgraph "Rendering & Debug"
            DebugDraw[DebugUtils<br/>Debug Drawing API]
            ImGui[imgui<br/>UI Rendering]
        end
    end
    
    Main --> InputGeom
    Main --> BuildContext
    Main --> Sample
    
    Sample --> SoloMesh
    Sample --> TileMesh
    Sample --> TempObst
    
    Sample --> NavTest
    Sample --> TileTool
    Sample --> CrowdTool
    Sample --> Other
    
    Sample --> DebugDraw
    Main --> ImGui
```

Sources: [RecastDemo/Source/main.cpp:71-197](), [RecastDemo/Source/main.cpp:59-68]()

## Component Overview

### Geometry Management

The `InputGeom` class handles loading and storing the input 3D geometry. It supports:
- Triangle mesh vertices and indices
- Off-mesh connections (custom links between areas)
- Convex volumes (areas with special properties)
- Chunky tri-mesh structures for efficient spatial queries

The geometry can be loaded from OBJ files or GSET files, which include additional metadata like build settings and custom area definitions.

Sources: [RecastDemo/Source/main.cpp:177-178](), [RecastDemo/Source/main.cpp:709-710]()

### Sample System

Samples are self-contained implementations demonstrating different navigation mesh generation approaches. Each sample:
- Inherits from the `Sample` base class
- Implements the full navigation mesh generation pipeline
- Provides UI for configuration parameters
- Handles rendering and debug visualization
- Manages one or more interactive tools

The demo includes three primary samples:
- **Sample_SoloMesh**: Generates a single contiguous navigation mesh
- **Sample_TileMesh**: Generates a tiled navigation mesh for large worlds
- **Sample_TempObstacles**: Demonstrates dynamic obstacle management using DetourTileCache

Details on sample implementations are covered in [Sample Implementations](#6.2).

Sources: [RecastDemo/Source/main.cpp:59-68](), [RecastDemo/Source/Sample_TileMesh.cpp:177-208]()

### Interactive Tools

Tools provide interactive functionality for testing and manipulating navigation meshes. Each tool:
- Inherits from the `SampleTool` base class
- Responds to mouse clicks in the 3D viewport
- Provides UI controls for configuration
- Renders debug visualization
- Works with the currently active sample

Available tools include pathfinding testing, tile editing, off-mesh connection creation, convex volume definition, and crowd simulation. Tools are detailed in [Interactive Tools](#6.3).

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:74-175](), [RecastDemo/Source/Sample_TileMesh.cpp:300-337]()

## Application Flow

**Typical Usage Workflow**

```mermaid
sequenceDiagram
    participant User
    participant Main as main.cpp
    participant Sample as Sample Instance
    participant Geom as InputGeom
    participant Recast as Recast Library
    participant Detour as Detour Library
    participant Tool as Interactive Tool
    
    User->>Main: Select Sample Type
    Main->>Sample: Create Sample Instance
    User->>Main: Load Mesh File
    Main->>Geom: Load OBJ/GSET
    Geom-->>Main: Return InputGeom
    Main->>Sample: handleMeshChanged(geom)
    
    User->>Main: Configure Settings
    Main->>Sample: handleSettings()
    
    User->>Main: Click "Build"
    Main->>Sample: handleBuild()
    Sample->>Recast: Voxelization Pipeline
    Recast-->>Sample: rcPolyMesh/rcPolyMeshDetail
    Sample->>Detour: dtCreateNavMeshData()
    Detour-->>Sample: Navigation Mesh Data
    Sample->>Detour: dtNavMesh::addTile()
    
    User->>Main: Select Tool
    Main->>Tool: Create Tool Instance
    Tool->>Sample: Access NavMesh/NavQuery
    
    User->>Main: Click in Viewport
    Main->>Tool: handleClick(start, end, shift)
    Tool->>Detour: Query/Modify NavMesh
    Tool->>Main: Update Visualization
```

Sources: [RecastDemo/Source/main.cpp:197-929](), [RecastDemo/Source/main.cpp:590-636]()

## User Interface Layout

The application window consists of several panels:

| Panel | Location | Purpose |
|-------|----------|---------|
| 3D Viewport | Center | Main visualization area for geometry and navigation mesh |
| Properties | Right | Sample selection, mesh loading, build settings, and build button |
| Tools | Left | Tool selection and tool-specific controls |
| Log | Bottom | Build log and error messages |

The UI supports:
- Sample selection dropdown
- Mesh file browser
- Parameter sliders and checkboxes
- Build/save/load buttons
- Debug visualization mode selection
- Tool activation toggles

Sources: [RecastDemo/Source/main.cpp:539-620](), [RecastDemo/Source/main.cpp:884-902]()

## Debug Visualization

A key feature of RecastDemo is its ability to visualize the intermediate data structures from the navigation mesh generation pipeline. This includes:

**Recast Pipeline Stages:**
- Voxelized heightfield (`rcHeightfield`)
- Compact heightfield (`rcCompactHeightfield`)
- Distance field and regions
- Contour sets (raw and simplified)
- Polygon mesh (`rcPolyMesh`)
- Detail mesh (`rcPolyMeshDetail`)

**Detour Runtime Data:**
- Final navigation mesh polygons
- BVTree structure
- Portal connections between tiles
- Pathfinding search nodes
- Disabled polygons

Each visualization mode can be toggled from the Properties panel, allowing you to step through the generation process and understand how each stage transforms the data.

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:339-419](), [RecastDemo/Source/Sample_TileMesh.cpp:421-547]()

## Test Case Support

RecastDemo supports loading predefined test cases from the TestCases folder. A test case defines:
- The sample type to use
- The geometry file to load
- Build settings
- Expected pathfinding results

This feature enables automated testing and regression verification. Test cases are loaded and executed programmatically, with results compared against expected values.

Sources: [RecastDemo/Source/main.cpp:763-880]()

## Related Documentation

For detailed information about specific aspects of the RecastDemo application:
- [Application Architecture](#6.1) - Main loop, input handling, rendering pipeline
- [Sample Implementations](#6.2) - Detailed documentation of each sample type
- [Interactive Tools](#6.3) - Documentation of all available tools and their usage

For information about the core libraries demonstrated by this application:
- [Recast: Navigation Mesh Generation](#2) - The build-time mesh generation pipeline
- [Detour: Pathfinding and Navigation](#3) - The runtime pathfinding system
- [DetourCrowd: Agent Management and Simulation](#4) - Multi-agent crowd simulation
- [DetourTileCache: Dynamic Tile Management](#5) - Dynamic obstacle support

## Sample Implementations

The demo application includes multiple sample implementations that demonstrate different aspects of the navigation system. Each sample provides a specific configuration and use case for navigation mesh generation and pathfinding.

### Sample Types

| Sample Name | Description | Key Features |
|-------------|-------------|--------------|
| SoloMesh | Single contiguous navigation mesh | Demonstrates basic navmesh generation |
| TileMesh | Tiled navigation mesh construction | Shows dynamic loading/unloading of navmesh tiles |
| TempObstacles | Handling dynamic obstacles | Demonstrates adding/removing obstacles at runtime |
| Debug | Debugging visualization | Shows internal data structures and algorithm steps |

The sample implementation structure follows a common base class pattern:

```mermaid
classDiagram
    class Sample {
        <<abstract>>
        +setContext()
        +handleSettings()
        +handleBuild()
        +handleMeshChanged()
        +handleRender()
        +handleRenderOverlay()
        +handleTools()
        +handleClick()
        +handleUpdate()
    }
    
    class Sample_SoloMesh {
        -m_solid: rcHeightfield*
        -m_chf: rcCompactHeightfield*
        -m_pmesh: rcPolyMesh*
        -m_dmesh: rcPolyMeshDetail*
        +handleBuild()
        +handleSettings()
    }
    
    class Sample_TileMesh {
        -m_maxTiles: int
        -m_maxPolysPerTile: int
        -m_tileSize: float
        +buildTile()
        +buildAllTiles()
        +removeTile()
        +removeAllTiles()
    }
    
    class Sample_TempObstacles {
        -m_tileCache: dtTileCache*
        +addObstacle()
        +removeObstacle()
        +clearAllObstacles()
    }
    
    Sample <|-- Sample_SoloMesh
    Sample <|-- Sample_TileMesh
    Sample <|-- Sample_TempObstacles
```

Sources: [RecastDemo/Source/main.cpp:59-62](), [RecastDemo/Source/Sample_TileMesh.cpp:177-208]()

## Sample_TileMesh

The `Sample_TileMesh` sample demonstrates navigation mesh generation using a tiled approach. This approach is particularly useful for large environments, as it allows for:

1. Partial rebuilding of the navigation mesh
2. Lower memory usage through streaming
3. Improved build performance through better parallelism potential

The tiled approach divides the navigation area into a grid of fixed-size tiles, each of which can be built, loaded, and unloaded independently.

```mermaid
flowchart TB
    A["Input Geometry"] --> B["Calculate Grid Size"]
    B --> C["Determine Tile Count"]
    C --> D["Create NavMesh\n(dtNavMesh)"]
    D --> E["Process Individual Tiles"]
    
    E --> F["Build Tile Mesh"]
    F --> G["Generate NavMesh Data"]
    G --> H["Add Tile to NavMesh"]
    
    I["NavMeshTileTool"] --> J["buildTile()"]
    I --> K["buildAllTiles()"]
    I --> L["removeTile()"]
    I --> M["removeAllTiles()"]
    
    J --> F
    K --> E
    L --> N["Remove Tile from NavMesh"]
    M --> O["Clear All Tiles"]
```

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:646-664](), [RecastDemo/Source/Sample_TileMesh.cpp:724-791]()

### Tile Processing

Each tile is processed through the same navigation mesh generation pipeline as a solo mesh, but with some additional considerations for tile boundaries. The process involves:

1. Computing the tile boundaries based on the global bounds
2. Expanding the area slightly to ensure proper connection with adjacent tiles
3. Rasterizing only the geometry that intersects with the expanded tile area
4. Building a navigation mesh for just that tile
5. Adding the tile to the main navigation mesh

The key functions for tile operations are:

```
buildTile(const float* pos) - Build a single tile at the specified position
buildAllTiles() - Build all tiles in the navigation mesh bounds
removeTile(const float* pos) - Remove a tile at the specified position
removeAllTiles() - Remove all tiles from the navigation mesh
```

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:794-1172](), [RecastDemo/Source/Sample_TileMesh.cpp:646-698]()

## Navigation Mesh Testing Tools

The demo application includes several specialized tools for testing and modifying navigation meshes. These tools extend the `SampleTool` base class and provide interactive functionality within the demo environment.

### Available Testing Tools

```mermaid
classDiagram
    class SampleTool {
        <<abstract>>
        +init(Sample*)
        +type()
        +reset()
        +handleMenu()
        +handleClick()
        +handleRender()
        +handleRenderOverlay()
    }
    
    class NavMeshTesterTool {
        -m_navMesh: dtNavMesh*
        -m_navQuery: dtNavMeshQuery*
        +handleClick()
        +findPath()
        +randomPoint()
    }
    
    class NavMeshTileTool {
        -m_sample: Sample_TileMesh*
        -m_hitPos: float[3]
        +handleClick()
    }
    
    class NavMeshPruneTool {
        -m_flags: unsigned short
        +handleClick()
        +removePoly()
    }
    
    class OffMeshConnectionTool {
        -m_startPos: float[3]
        -m_endPos: float[3]
        +handleClick()
        +addConnection()
    }
    
    class ConvexVolumeTool {
        -m_polyPoints: float[MAX_PTS*3]
        -m_areaType: int
        +handleClick()
        +addVolume()
    }
    
    class CrowdTool {
        -m_crowd: dtCrowd*
        -m_targetPos: float[3]
        +handleClick()
        +addAgent()
        +removeAgent()
    }
    
    SampleTool <|-- NavMeshTesterTool
    SampleTool <|-- NavMeshTileTool
    SampleTool <|-- NavMeshPruneTool
    SampleTool <|-- OffMeshConnectionTool
    SampleTool <|-- ConvexVolumeTool
    SampleTool <|-- CrowdTool
```

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:74-175](), [RecastDemo/Source/Sample_TileMesh.cpp:300-327]()

### Tool Functionality

Each tool provides specific functionality for working with navigation meshes:

1. **NavMeshTesterTool** - Test pathfinding between points on the navigation mesh
2. **NavMeshTileTool** - Create or remove individual tiles in a tiled navigation mesh
3. **NavMeshPruneTool** - Remove specific polygons from the navigation mesh
4. **OffMeshConnectionTool** - Create special connections between distant parts of the mesh
5. **ConvexVolumeTool** - Define custom areas with specific properties (like water or doors)
6. **CrowdTool** - Place and control multiple agents navigating the environment

The tools are selected through the demo application's UI and interact with the current sample to perform their functions:

```mermaid
sequenceDiagram
    participant User
    participant DemoApp as "Demo Application"
    participant Tool as "Testing Tool"
    participant Sample as "Sample Implementation"
    participant NavMesh as "Navigation Mesh"
    
    User->>DemoApp: Select Tool
    DemoApp->>Tool: Create Tool Instance
    DemoApp->>Tool: init(sample)
    User->>DemoApp: Click in 3D View
    DemoApp->>Tool: handleClick(start, end, shift)
    Tool->>Sample: Access Navigation Mesh
    Tool->>NavMesh: Modify/Query
    NavMesh-->>Tool: Results
    Tool-->>DemoApp: Update Visualization
    DemoApp-->>User: Display Results
```

Sources: [RecastDemo/Source/main.cpp:504-528](), [RecastDemo/Source/Sample_TileMesh.cpp:115-126]()

## NavMeshTileTool Details

The `NavMeshTileTool`, used in the `Sample_TileMesh` implementation, provides functionality for working with individual tiles in a tiled navigation mesh. This tool allows you to:

1. Build a specific tile by clicking on its location
2. Remove a specific tile by shift-clicking on its location
3. Build all tiles at once
4. Remove all tiles at once

The tool provides visual feedback by drawing a marker at the clicked position and displaying the tile coordinates (tx, ty) as an overlay.

When a tile is built, the demo displays:
- Build time in milliseconds
- Triangle count in the processed geometry
- Memory usage in kilobytes

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:74-175](), [RecastDemo/Source/Sample_TileMesh.cpp:549-560]()

## Debug Visualization

One of the key features of the demo application is its ability to visualize the internal data structures used in the navigation mesh generation process. This helps in understanding and debugging issues with navigation mesh generation.

### Visualization Modes

The demo supports multiple visualization modes, each showing different aspects of the navigation mesh generation process:

| Mode | Description |
|------|-------------|
| Input Mesh | The original 3D geometry |
| Navmesh | The final navigation mesh |
| Navmesh Invis | Navigation mesh with transparency |
| Navmesh Trans | Semi-transparent navigation mesh |
| Navmesh BVTree | Bounding volume hierarchy for the navigation mesh |
| Navmesh Nodes | Search nodes from a pathfinding query |
| Navmesh Portals | Portal edges between polygons |
| Voxels | Voxelized representation of the geometry |
| Walkable Voxels | Voxels that are determined to be walkable |
| Compact | Compact heightfield representation |
| Compact Distance | Distance field within the compact heightfield |
| Compact Regions | Region identifiers in the compact heightfield |
| Region Connections | Connections between regions |
| Raw Contours | Unmodified contours extracted from regions |
| Both Contours | Raw and simplified contours |
| Contours | Simplified contours |
| Poly Mesh | Polygon mesh without detail |
| Poly Mesh Detail | Final detailed polygon mesh |

Sources: [RecastDemo/Source/Sample_TileMesh.cpp:339-419](), [RecastDemo/Source/Sample_TileMesh.cpp:421-547]()

## Running the Demo Application

The demo application provides a comprehensive user interface for working with all aspects of the navigation mesh generation and pathfinding system. The interface includes:

1. A 3D view for visualizing and interacting with the navigation mesh
2. A properties panel for configuring settings
3. A tools panel for selecting and using testing tools
4. A log panel for displaying output messages
5. Dropdown menus for selecting samples and input meshes

The application flow typically involves:

1. Loading a 3D mesh from the "Meshes" folder
2. Selecting a sample implementation (SoloMesh, TileMesh, etc.)
3. Configuring generation parameters
4. Building the navigation mesh
5. Using the testing tools to interact with the mesh
6. Visualizing the results using different debug modes

Sources: [RecastDemo/Source/main.cpp:197-929]()

## Integration with Test Cases

The demo application also supports loading and running predefined test cases stored in the "TestCases" folder. These test cases define:

1. The sample implementation to use
2. The input geometry to load
3. Specific tests to run on the generated navigation mesh

This feature allows for automated testing of the navigation system with predefined scenarios, helping to identify issues and verify correct behavior.

Sources: [RecastDemo/Source/main.cpp:763-880]()

---

The demo and testing tools provide a powerful environment for working with the RecastNavigation library, allowing you to visualize, test, and debug all aspects of the navigation mesh generation and pathfinding system. Through the combination of sample implementations, specialized tools, and comprehensive visualization options, you can gain a deep understanding of how the system works and how to configure it for your specific needs.

---

