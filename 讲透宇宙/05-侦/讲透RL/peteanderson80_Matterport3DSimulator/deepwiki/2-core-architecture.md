<!-- source: DeepWiki mcp.deepwiki.com · repo peteanderson80/Matterport3DSimulator · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/MatterSim.hpp](include/MatterSim.hpp)
- [src/lib/MatterSim.cpp](src/lib/MatterSim.cpp)

</details>



This document explains the high-level architecture of the Matterport3D Simulator, focusing on the core components and their interactions. It covers the simulator engine, navigation system, rendering pipeline, and state management. For Python integration details, see [Python Integration](#3), and for Room-to-Room (R2R) navigation implementation, see [Room-to-Room (R2R) Navigation](#4).

## Overview of Core Components

The Matterport3D Simulator consists of several key components that work together to provide a navigable, visually realistic 3D environment.

```mermaid
graph TD
    subgraph "Core Components"
        Simulator["Simulator Class\nMain simulation controller"]
        NavGraph["Navigation Graph\nScene connectivity manager"]
        RenderPipeline["Rendering Pipeline\nImage generation"]
        StateManagement["State Management\nSimState & Viewpoint"]
    end
    
    Simulator --> NavGraph
    Simulator --> RenderPipeline
    Simulator --> StateManagement
    NavGraph --> DataLoader["Texture Cache\nLoads skybox & depth images"]
    StateManagement --> Viewpoints["Viewpoints\nNavigable locations"]
    
    subgraph "External Resources"
        MatterportData["Matterport3D Dataset\nSkybox images & depth maps"]
        ConnectivityJSON["Connectivity JSONs\nScene topology data"]
    end
    
    MatterportData --> DataLoader
    ConnectivityJSON --> NavGraph
    
    subgraph "Interfaces"
        CPlusPlusAPI["C++ API"]
        PythonBindings["Python Bindings"]
    end
    
    Simulator --> CPlusPlusAPI
    CPlusPlusAPI --> PythonBindings
```

Sources: [include/MatterSim.hpp:98-294](), [src/lib/MatterSim.cpp:55-79]()

## Simulator Class

The `Simulator` class serves as the primary interface to the simulation environment. It manages all aspects of the simulation, including environment initialization, state management, and action execution.

### Key Responsibilities

- Initializing and configuring the simulation environment
- Managing episode lifecycle (starting new episodes, executing actions)
- Maintaining the simulation state
- Rendering the 3D environment
- Providing access to navigable locations

### Key Methods

```mermaid
classDiagram
    class Simulator {
        -vector~SimStatePtr~ states
        -bool initialized
        -bool renderingEnabled
        -string datasetPath
        -string navGraphPath
        +initialize()
        +newEpisode(scanId, viewpointId, heading, elevation)
        +newRandomEpisode(scanId)
        +makeAction(index, heading, elevation)
        +getState()
        +close()
        -populateNavigable()
        -renderScene()
    }
```

Sources: [include/MatterSim.hpp:98-294](), [src/lib/MatterSim.cpp:55-79]()

## State Management

The simulator maintains its state through two main structures: `SimState` and `Viewpoint`.

### SimState

`SimState` encapsulates the current state of a simulator instance, including:

- Current scan and viewpoint
- Camera orientation (heading and elevation)
- RGB and depth images from current viewpoint
- List of navigable locations

### Viewpoint

`Viewpoint` represents a navigable location in the 3D environment with:

- Unique identifier and position
- Relative heading, elevation, and distance from current viewpoint

```mermaid
classDiagram
    class SimState {
        +string scanId
        +unsigned int step
        +cv::Mat rgb
        +cv::Mat depth
        +ViewpointPtr location
        +double heading
        +double elevation
        +unsigned int viewIndex
        +vector~ViewpointPtr~ navigableLocations
    }
    
    class Viewpoint {
        +string viewpointId
        +unsigned int ix
        +double x, y, z
        +double rel_heading
        +double rel_elevation
        +double rel_distance
    }
    
    SimState "1" --> "1" Viewpoint: current location
    SimState "1" --> "*" Viewpoint: navigable locations
```

Sources: [include/MatterSim.hpp:34-90]()

## Navigation Graph

The `NavGraph` component manages the connectivity between viewpoints in a scene. It provides:

1. Scene topology as a graph of connected viewpoints
2. Access to camera positions and rotations for each viewpoint
3. Texture management for skybox and depth images

The navigation graph is loaded from JSON files that define the connectivity between viewpoints in each scene. These files are typically stored in the `navGraphPath` directory.

```mermaid
graph TD
    NavGraph["NavGraph\nSingleton"]
    ConnectivityJSON["Connectivity JSONs\n(scanId_connectivity.json)"]
    SkyboxImages["Skybox Images\n(matterport_skybox_images)"]
    TextureCache["Texture Cache"]
    
    ConnectivityJSON --> NavGraph
    SkyboxImages --> TextureCache
    NavGraph --> TextureCache
    
    subgraph "Methods"
        GetInstance["getInstance()"]
        GetAdjacent["adjacentViewpointIndices()"]
        GetPosition["cameraPosition()"]
        GetRotation["cameraRotation()"]
        GetTextures["cubemapTextures()"]
    end
    
    GetInstance --> NavGraph
    NavGraph --> GetAdjacent
    NavGraph --> GetPosition
    NavGraph --> GetRotation
    NavGraph --> GetTextures
```

Sources: [include/MatterSim.hpp:30](), [src/lib/MatterSim.cpp:342-343](), [src/lib/MatterSim.cpp:409-415]()

## Rendering Pipeline

The rendering pipeline is responsible for generating RGB and depth images from the current viewpoint. It uses OpenGL (or variants like OSMesa or EGL) to render cubemap textures onto a virtual camera.

### Rendering Process

1. Configure the camera (position, rotation, projection matrix)
2. Bind the appropriate cubemap texture (RGB or depth)
3. Render the scene to an off-screen framebuffer
4. Read the rendered image back to CPU memory

```mermaid
flowchart TD
    Setup["Setup Rendering Context\n(OpenGL/OSMesa/EGL)"]
    LoadTexture["Load Cubemap Texture\nfrom NavGraph"]
    ConfigCamera["Configure Camera\n(View & Projection matrices)"]
    Render["Render Scene\n(Draw cube with cubemap texture)"]
    ReadBack["Read Rendered Image\nto SimState.rgb/depth"]
    
    Setup --> LoadTexture
    LoadTexture --> ConfigCamera
    ConfigCamera --> Render
    Render --> ReadBack
    
    subgraph "GPU Memory"
        CubemapTexture["Cubemap Texture\n(RGB or Depth)"]
        Framebuffer["Framebuffer"]
    end
    
    LoadTexture --> CubemapTexture
    CubemapTexture --> Render
    Render --> Framebuffer
    Framebuffer --> ReadBack
```

Sources: [src/lib/MatterSim.cpp:450-499]()

## Simulator Lifecycle

### Initialization

1. Configure the simulator (paths, resolution, etc.)
2. Call `initialize()` to set up the rendering context and allocate resources
3. NavGraph is instantiated with the specified paths

### Episode Execution

1. Start a new episode with `newEpisode()` or `newRandomEpisode()`
2. Get current state with `getState()`
3. Make actions with `makeAction()`
4. Repeat steps 2-3 until episode completion
5. Close the simulator with `close()`

```mermaid
sequenceDiagram
    participant App as Application
    participant Sim as Simulator
    participant Nav as NavGraph
    participant Render as Rendering Pipeline
    
    App->>Sim: set configuration (paths, resolution, etc.)
    App->>Sim: initialize()
    Sim->>Render: set up rendering context
    
    App->>Sim: newEpisode(scanId, viewpointId, ...)
    Sim->>Nav: getInstance(navGraphPath, datasetPath, ...)
    Nav-->>Sim: NavGraph instance
    Sim->>Nav: index(scanId, viewpointId)
    Nav-->>Sim: viewpoint index
    Sim->>Sim: populateNavigable()
    Sim->>Render: renderScene()
    
    loop Episode execution
        App->>Sim: getState()
        Sim-->>App: vector<SimStatePtr>
        App->>Sim: makeAction(index, heading, elevation)
        Sim->>Sim: update location and orientation
        Sim->>Sim: populateNavigable()
        Sim->>Render: renderScene()
    end
    
    App->>Sim: close()
    Sim->>Render: release resources
```

Sources: [src/lib/MatterSim.cpp:160-330](), [src/lib/MatterSim.cpp:399-444](), [src/lib/MatterSim.cpp:501-542]()

## Batch Processing

The simulator supports batch processing of multiple environments simultaneously. This is useful for parallel training of RL agents.

- Each environment has its own `SimState`
- Actions are applied to all environments in the batch
- Rendering is performed sequentially for each environment

| Configuration Method | Description |
|---------------------|-------------|
| `setBatchSize(size)` | Set number of environments in the batch |
| `setCacheSize(size)` | Set size of texture cache (should be larger than batch size) |

Sources: [include/MatterSim.hpp:170-177](), [src/lib/MatterSim.cpp:142-152](), [src/lib/MatterSim.cpp:161-165]()

## Rendering Configuration

The simulator supports multiple rendering backends:

1. **Normal OpenGL** - Uses a window context (for development)
2. **OSMesa** - Off-screen Mesa rendering (for headless servers)
3. **EGL** - EGL rendering backend (alternative headless rendering)

| Configuration Method | Description |
|---------------------|-------------|
| `setRenderingEnabled(bool)` | Enable/disable rendering |
| `setCameraResolution(width, height)` | Set resolution of rendered images |
| `setCameraVFOV(vfov)` | Set vertical field of view |
| `setDepthEnabled(bool)` | Enable/disable depth rendering |

Sources: [src/lib/MatterSim.cpp:166-176](), [src/lib/MatterSim.cpp:177-211](), [src/lib/MatterSim.cpp:212-217]()

## Navigation Configuration

The simulator provides options to customize the navigation experience:

| Configuration Method | Description |
|---------------------|-------------|
| `setDiscretizedViewingAngles(bool)` | Enable/disable 30-degree angle increments |
| `setRestrictedNavigation(bool)` | Limit navigation to viewpoints in field of view |
| `setElevationLimits(min, max)` | Set min/max camera elevation |

Sources: [include/MatterSim.hpp:118-140](), [src/lib/MatterSim.cpp:108-128]()

---

