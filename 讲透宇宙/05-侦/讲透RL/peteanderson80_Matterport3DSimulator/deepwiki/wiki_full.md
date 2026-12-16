# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Matterport3D Simulator, an AI research platform designed for reinforcement learning from real panoramic images. It offers a comprehensive overview of the simulator's purpose, architecture, key components, and functionality.

The Matterport3D Simulator enables the development of AI agents that interact with real 3D environments using visual information (RGB-D images). It is primarily intended for research in deep reinforcement learning, at the intersection of computer vision, natural language processing, and robotics.

For detailed information about specific components, please refer to the corresponding wiki pages:
- For core architecture details, see [Core Architecture](#2)
- For Python integration information, see [Python Integration](#3)
- For Room-to-Room navigation task details, see [Room-to-Room (R2R) Navigation](#4)
- For build and deployment instructions, see [Building and Deployment](#5)

## Key Features

The Matterport3D Simulator provides the following key features:

- Dataset consisting of 90 different predominantly indoor environments
- Outputs RGB and depth images
- All images and depth maps are real, not synthetic (providing much more visual complexity)
- API for C++ and Python
- Customizable image resolution, camera parameters, etc.
- Supports off-screen rendering (both GPU and CPU based)
- Fast (Around 1000 fps RGB-D off-screen rendering at 640x480 resolution using a Titan X GPU)
- Unit tests for the rendering pipeline and agent's motions

Sources: [README.md:12-21]()

## System Architecture

Below is a high-level overview of the Matterport3D Simulator architecture:

```mermaid
graph TD
    subgraph "Core Components"
        SimulatorClass["Simulator Class"] --> NavGraph["NavGraph"]
        SimulatorClass --> SimState["SimState"]
        SimulatorClass --> RenderingPipeline["Rendering Pipeline"]
    end
    
    subgraph "Data"
        MP3DDataset["Matterport3D Dataset"] --> Skyboxes["Skybox Images"]
        MP3DDataset --> DepthMaps["Depth Images"]
        MP3DDataset --> ConnGraph["Connectivity Graphs"]
    end
    
    subgraph "Interfaces"
        CPPInterface["C++ API"] --> SimulatorClass
        PythonBindings["Python Bindings"] --> SimulatorClass
    end
    
    subgraph "Applications"
        R2RNavigation["Room-to-Room Navigation"] --> PythonBindings
        UserDemos["Interactive Demos"] --> CPPInterface
        UserDemos --> PythonBindings
    end
    
    NavGraph --> Skyboxes
    NavGraph --> DepthMaps
    NavGraph --> ConnGraph
```

Sources: [README.md:1-9](), [README.md:41-46]()

## Core Components

The Matterport3D Simulator consists of several core components that work together:

### Simulator Engine

The `Simulator` class serves as the primary interface to the simulator. It manages the current state, controls agent movement, and renders views. The simulator exposes methods for:
- Initializing the environment
- Starting new episodes
- Making actions (movement and camera control)
- Getting the current state (including rendered images)

### Navigation Graph

The `NavGraph` component maintains the connectivity information between different viewpoints in the environment. It loads and manages:
- 3D coordinates of viewpoints
- Connectivity between viewpoints
- Visual data (skybox images) for each viewpoint

### Rendering Pipeline

The rendering system supports multiple backends:
- OpenGL for interactive visualization
- EGL for off-screen GPU rendering
- OSMesa for off-screen CPU rendering

This flexibility allows the simulator to be used both for interactive demonstrations and efficient batch processing during agent training.

Sources: [README.md:109-116](), [README.md:207-220]()

## Agent-Environment Interaction

The interaction between agents and the Matterport3D environment follows this pattern:

```mermaid
sequenceDiagram
    participant Agent
    participant Simulator["Simulator Class"]
    participant NavGraph
    participant Renderer
    
    Agent->>Simulator: initialize()
    Simulator->>NavGraph: loadEnvironments()
    NavGraph->>Simulator: environmentsLoaded
    
    Agent->>Simulator: newEpisode(scanId, viewpointId, heading, elevation)
    Simulator->>NavGraph: getViewpoint(scanId, viewpointId)
    NavGraph->>Simulator: viewpointData
    Simulator->>Renderer: renderView(viewpoint, heading, elevation)
    Renderer->>Simulator: rgbAndDepthImages
    Simulator->>Agent: SimState (images, position, etc.)
    
    loop Interaction
        Agent->>Simulator: makeAction(locIdx, headingChange, elevationChange)
        Simulator->>NavGraph: getViewpoint(selectedLocation)
        NavGraph->>Simulator: viewpointData
        Simulator->>Renderer: renderView(viewpoint, heading, elevation)
        Renderer->>Simulator: rgbAndDepthImages
        Simulator->>Agent: SimState (images, position, etc.)
    end
```

Sources: [README.md:207-220](), [README.md:230-235]()

## Simulator API and State

The Matterport3D Simulator provides detailed state information through the `getState()` method, which returns information about the agent's current location, orientation, and observations. A simplified representation of the `SimState` structure is shown below:

```mermaid
classDiagram
    class SimState {
        +string scanId
        +int step
        +image rgb
        +image depth
        +Location location
        +float heading
        +float elevation
        +int viewIndex
        +List~Location~ navigableLocations
    }
    
    class Location {
        +string viewpointId
        +int ix
        +float x
        +float y
        +float z
        +float rel_heading
        +float rel_elevation
        +float rel_distance
    }
    
    SimState --> "1" Location: current location
    SimState --> "*" Location: navigable locations
```

Sources: [README.md:236-284]()

## Agent Actions

Agents in the simulator have three primary actions:

1. **Navigation**: Moving to connected viewpoints in the environment
2. **Rotation**: Changing the camera heading (turning left/right)
3. **Elevation**: Adjusting the camera elevation (looking up/down)

The `makeAction` method takes three parameters:
- `locIdx`: Index of the navigable location to move to (0 = stay in place)
- `headingChange`: Change in heading angle in radians
- `elevationChange`: Change in elevation angle in radians

Navigable locations are determined by the environment's connectivity graph and the agent's current field of view.

Sources: [README.md:230-235]()

## Dataset and Environments

The Matterport3D Simulator is based on the Matterport3D dataset, which includes:

| Feature | Description |
|---------|-------------|
| Environments | 90 different indoor spaces (homes, offices, churches, hotels) |
| Viewpoints | Between 8 and 349 per environment, ~2.25m apart |
| Visual Data | 360° RGB-D panoramas for each viewpoint |
| Coverage | Complete walkable floor plans of each environment |

The dataset provides real (not synthetic) RGB and depth images, offering high visual complexity for training embodied AI agents.

Sources: [README.md:41-42]()

## Room-to-Room (R2R) Navigation Task

The primary application built on top of the Matterport3D Simulator is the Room-to-Room (R2R) navigation task. This task requires an agent to:

1. Receive a natural language navigation instruction
2. Navigate through previously unseen environments to reach a goal location
3. Signal completion when the goal is reached

The R2R task includes training data, evaluation metrics, and baseline agent implementations. For more details, see [Room-to-Room (R2R) Navigation](#4).

Sources: [README.md:48-50]()

## Installation Overview

The recommended way to install the Matterport3D Simulator is using Docker. The high-level installation process involves:

1. Downloading the Matterport3D dataset
2. Building the Docker container
3. Building the simulator code
4. Preprocessing the dataset for faster loading

For detailed installation instructions, see [Building and Deployment](#5).

Sources: [README.md:52-54](), [README.md:89-116]()

---

# Page: Core Architecture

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

# Page: Simulator Class

# Simulator Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/MatterSim.hpp](include/MatterSim.hpp)
- [src/lib/MatterSim.cpp](src/lib/MatterSim.cpp)

</details>



## Overview

The Simulator class is the primary interface to the Matterport3D simulator environment. It allows systems to navigate through 3D environments reconstructed from Matterport scans, retrieve observations (RGB and depth images), and interact with the simulation. This class acts as a core component between the higher-level navigation tasks (like Room-to-Room navigation) and the lower-level rendering and navigation systems.

For information about the underlying navigation graph implementation, see [Navigation Graph](#2.2). For details on the rendering pipeline, see [Rendering Pipeline](#2.3).

## Class Structure and Relationships

```mermaid
classDiagram
    class "Simulator" {
        -bool initialized
        -std::vector~SimStatePtr~ states
        -int width, height
        -double vfov
        -bool renderingEnabled
        -bool discretizeViews
        -bool restrictedNavigation
        -string datasetPath
        -string navGraphPath
        +initialize()
        +newEpisode()
        +newRandomEpisode()
        +makeAction()
        +getState()
        +close()
    }
    
    class "SimState" {
        +string scanId
        +unsigned int step
        +cv::Mat rgb
        +cv::Mat depth
        +ViewpointPtr location
        +double heading
        +double elevation
        +vector~ViewpointPtr~ navigableLocations
    }
    
    class "Viewpoint" {
        +string viewpointId
        +unsigned int ix
        +double x, y, z
        +double rel_heading
        +double rel_elevation
        +double rel_distance
    }
    
    class "NavGraph" {
        -static NavGraph* instance
        +static getInstance()
        +index()
        +viewpoint()
        +cameraPosition()
        +cameraRotation()
        +adjacentViewpointIndices()
        +cubemapTextures()
    }
    
    Simulator "1" o-- "many" SimState : contains
    SimState "1" o-- "1" Viewpoint : current location
    SimState "1" o-- "many" Viewpoint : navigable locations
    Simulator --> NavGraph : uses
```

Sources: [include/MatterSim.hpp:98-294](), [src/lib/MatterSim.cpp:55-75]()

## Initialization and Configuration

The Simulator class provides a rich set of configuration options that must be set before calling `initialize()`. After initialization, most configuration options cannot be changed.

### Constructor and Default Values

```mermaid
graph TD
    constructor["Simulator()"] --> defaults["Set Default Values:
    width = 320
    height = 240
    vfov = 0.8
    minElevation = -0.94
    maxElevation = 0.94
    navGraphPath = './connectivity'
    datasetPath = './data/v1/scans/'
    renderingEnabled = true
    discretizeViews = false
    restrictedNavigation = true
    preloadImages = false
    renderDepth = false
    batchSize = 1
    cacheSize = 200
    randomSeed = 1"]
```

Sources: [src/lib/MatterSim.cpp:55-75]()

### Configuration Methods

| Method | Description | Default |
|--------|-------------|---------|
| `setDatasetPath(path)` | Set path to Matterport3D dataset | "./data/v1/scans/" |
| `setNavGraphPath(path)` | Set path to navigation graph files | "./connectivity" |
| `setRenderingEnabled(value)` | Enable/disable rendering | true |
| `setCameraResolution(width, height)` | Set camera resolution | 320×240 |
| `setCameraVFOV(vfov)` | Set camera vertical field of view (radians) | 0.8 |
| `setElevationLimits(min, max)` | Set camera elevation limits (radians) | -0.94, 0.94 |
| `setDiscretizedViewingAngles(value)` | Enable/disable 30° angle increments | false |
| `setRestrictedNavigation(value)` | Restrict movement to only visible viewpoints | true |
| `setPreloadingEnabled(value)` | Preload images from disk to memory | false |
| `setDepthEnabled(value)` | Enable depth image rendering | false |
| `setBatchSize(size)` | Number of environments to simulate in parallel | 1 |
| `setCacheSize(size)` | Maximum number of panoramas to cache | 200 |
| `setSeed(seed)` | Set random seed for episode initialization | 1 |

Sources: [include/MatterSim.hpp:106-182](), [src/lib/MatterSim.cpp:81-158]()

### Initialization Process

The `initialize()` method prepares the simulator for use by:

1. Creating SimState objects based on batch size
2. Setting up the rendering backend (OpenGL/OSMesa/EGL)
3. Creating shader programs and buffers
4. Initializing the navigation graph

```mermaid
flowchart TD
    initialize["initialize()"] --> checkInit["Already initialized?"]
    checkInit -- "No" --> createStates["Create SimState objects for batch size"]
    createStates --> setupRendering["Setup rendering context based on backend"]
    setupRendering --> createBuffers["Create vertex buffers and arrays"]
    createBuffers --> loadShaders["Load and compile shaders"]
    loadShaders --> setupProjection["Setup projection matrix"]
    setupProjection --> preload["Preload images if enabled"]
    preload --> markInitialized["Set initialized = true"]

    checkInit -- "Yes" --> return["Return (already initialized)"]
```

Sources: [src/lib/MatterSim.cpp:160-331]()

## Core Functionality

### Episode Management

The Simulator manages episodes, which are sequences of agent interactions with an environment. Episodes can be started with specific parameters or randomly initialized.

#### Starting a New Episode

```mermaid
sequenceDiagram
    participant Client
    participant Simulator
    participant NavGraph
    participant SimState
    
    Client->>Simulator: newEpisode(scanIds, viewpointIds, headings, elevations)
    activate Simulator
    
    Simulator->>Simulator: initialize() if needed
    Simulator->>Simulator: setHeadingElevation()
    
    Simulator->>NavGraph: getInstance()
    activate NavGraph
    NavGraph-->>Simulator: navGraph reference
    deactivate NavGraph
    
    loop For each state in batch
        Simulator->>SimState: Update scanId, step=0
        Simulator->>NavGraph: index(scanId, viewpointId)
        activate NavGraph
        NavGraph-->>Simulator: viewpoint index
        deactivate NavGraph
        
        Simulator->>NavGraph: cameraPosition(scanId, index)
        activate NavGraph
        NavGraph-->>Simulator: 3D position
        deactivate NavGraph
        
        Simulator->>SimState: Set location to new Viewpoint
    end
    
    Simulator->>Simulator: populateNavigable()
    Simulator->>Simulator: renderScene() if rendering enabled
    
    Simulator-->>Client: Return
    deactivate Simulator
```

Sources: [src/lib/MatterSim.cpp:399-429]()

#### Making an Action

The `makeAction()` method allows the agent to move to a new viewpoint and/or change its camera orientation:

```mermaid
flowchart TD
    makeAction["makeAction(indices, headings, elevations)"] --> checkInit["Check if initialized"]
    checkInit -- "Not initialized" --> throwError["Throw runtime error"]
    checkInit -- "Initialized" --> updateStates["Process each state in batch"]
    
    subgraph "For each state in batch"
        updateStates --> checkIndex["Check index validity"]
        checkIndex -- "Invalid" --> throwDomainError["Throw domain error"]
        checkIndex -- "Valid" --> updateLocation["Update location to chosen navigable location"]
        updateLocation --> incrementStep["Increment step counter"]
        incrementStep --> processHeading["Process heading change"]
        processHeading --> discretize["Discretize if needed"]
        discretize --> calculateNew["Calculate new heading/elevation"]
    end
    
    updateStates --> setHeadingElevation["Apply new heading/elevation"]
    setHeadingElevation --> populateNavigable["Update navigable locations"]
    populateNavigable --> render["Render scene if enabled"]
```

Sources: [src/lib/MatterSim.cpp:501-542]()

### State Management

The `getState()` method returns a vector of SimState objects, one for each environment in the batch. Each SimState contains:

- Environment identifier (`scanId`)
- Current step count
- RGB image (`rgb`) as OpenCV Mat (BGR order)
- Depth image (`depth`) as OpenCV Mat (if enabled)
- Current location (`location`) as ViewpointPtr
- Camera heading and elevation
- List of navigable locations (`navigableLocations`)

Sources: [include/MatterSim.hpp:68-90](), [src/lib/MatterSim.cpp:446-448]()

## Rendering Pipeline

The Simulator uses OpenGL (or variants like OSMesa/EGL for headless rendering) to render views from the environment:

```mermaid
flowchart TD
    renderScene["renderScene()"] --> increment["Increment frame counter"]
    increment --> loadNavGraph["Get NavGraph instance"]
    
    subgraph "For each state in batch"
        loadNavGraph --> getTextures["Get cubemap textures for location"]
        getTextures --> clearBuffer["Clear color buffer"]
        clearBuffer --> setupModel["Setup model matrix from position"]
        setupModel --> setupCamera["Setup camera from heading/elevation"]
        setupCamera --> renderRGB["Render RGB cubemap"]
        renderRGB --> readRGB["Read pixels to RGB Mat"]
        
        readRGB --> checkDepth{"Depth enabled?"}
        checkDepth -- "Yes" --> setupDepth["Set depth uniform"]
        setupDepth --> clearDepthBuffer["Clear color buffer"]
        setupDepth --> renderDepth["Render depth cubemap"]
        renderDepth --> readDepth["Read pixels to depth Mat"]
    end
```

Sources: [src/lib/MatterSim.cpp:450-499]()

## Navigation and View Handling

The Simulator provides methods to calculate navigable locations and handle view changes:

### Populate Navigable Locations

```mermaid
flowchart TD
    populateNavigable["populateNavigable()"] --> processStates["Process each state"]
    
    subgraph "For each state"
        processStates --> resetNavigable["Initialize navigable locations with current location"]
        resetNavigable --> getPosition["Get current position"]
        getPosition --> calcCameraDir["Calculate camera direction vector"]
        calcCameraDir --> getNavGraph["Get NavGraph instance"]
        
        getNavGraph --> getAdjacent["Get adjacent viewpoint indices"]
        
        subgraph "For each adjacent viewpoint"
            getAdjacent --> calcTargetDir["Calculate direction to target"]
            calcTargetDir --> calcRelDistance["Calculate relative distance"]
            calcRelDistance --> projectToXY["Project to XY plane"]
            projectToXY --> calcRelElevation["Calculate relative elevation"]
            calcRelElevation --> normalizeDir["Normalize target direction"]
            normalizeDir --> calcDotProduct["Calculate dot product with camera direction"]
            
            calcDotProduct --> checkVisible{"Is visible or unrestricted?"}
            checkVisible -- "Yes" --> getPosition2["Get target position"]
            getPosition2 --> calcRelHeading["Calculate relative heading"]
            calcRelHeading --> createViewpoint["Create Viewpoint object"]
            createViewpoint --> addToNavigable["Add to navigable locations"]
        end
        
        addToNavigable --> sortNavigable["Sort navigable locations by angular distance"]
        sortNavigable --> updateState["Update state's navigable locations"]
    end
```

Sources: [src/lib/MatterSim.cpp:333-364]()

### Heading and Elevation Control

```mermaid
flowchart TD
    setHeadingElevation["setHeadingElevation(headings, elevations)"] --> processStates["Process each state"]
    
    subgraph "For each state"
        processStates --> normalizeHeading["Normalize heading to [0, 2π]"]
        normalizeHeading --> checkDiscretize{"Discretize views?"}
        
        checkDiscretize -- "Yes" --> snapHeading["Snap heading to nearest 30° increment"]
        snapHeading --> snapElevation["Snap elevation to -30°, 0°, or 30°"]
        snapElevation --> updateViewIndex["Update viewIndex based on heading and elevation"]
        
        checkDiscretize -- "No" --> limitElevation["Apply elevation limits"]
    end
```

Sources: [src/lib/MatterSim.cpp:366-397]()

## Memory Management and Resource Handling

The Simulator class manages several types of resources:

- OpenGL objects (shaders, buffers, textures)
- Memory buffers for images
- Rendering contexts (OSMesa/EGL/OpenGL)

The `close()` method ensures proper cleanup of these resources:

```mermaid
flowchart TD
    close["close()"] --> checkInit{"Initialized?"}
    checkInit -- "No" --> return["Return"]
    checkInit -- "Yes" --> checkRender{"Rendering enabled?"}
    
    checkRender -- "Yes" --> deleteBuffers["Delete vertex and array buffers"]
    deleteBuffers --> detachShaders["Detach and delete shaders"]
    detachShaders --> deleteProgram["Delete GL program"]
    
    deleteProgram --> checkBackend{"Which rendering backend?"}
    checkBackend -- "OSMesa" --> freeBuffer["Free buffer memory"]
    freeBuffer --> destroyContext["Destroy OSMesa context"]
    
    checkBackend -- "EGL" --> terminateEGL["Terminate EGL display"]
    
    checkBackend -- "Regular OpenGL" --> destroyWindows["Destroy OpenCV windows"]
    
    destroyContext --> setUninit["Set initialized = false"]
    terminateEGL --> setUninit
    destroyWindows --> setUninit
```

Sources: [src/lib/MatterSim.cpp:544-570]()

## Timing and Benchmarking

The Simulator includes built-in timing capabilities to measure performance:

| Timer | Purpose |
|-------|---------|
| `preloadTimer` | Time spent preloading images from disk to CPU memory |
| `loadTimer` | Time spent loading textures from disk/CPU to GPU |
| `renderTimer` | Time spent rendering scenes |
| `gpuReadTimer` | Time spent reading rendered images from GPU to CPU |
| `processTimer` | Total processing time |
| `wallTimer` | Total wall clock time |

Methods:
- `resetTimers()` - Reset all timing measurements
- `timingInfo()` - Get formatted timing information as a string

Sources: [include/MatterSim.hpp:287-293](), [src/lib/MatterSim.cpp:572-597]()

## Usage Example

```mermaid
sequenceDiagram
    participant Client
    participant Simulator
    
    Client->>+Simulator: Create Simulator
    Client->>Simulator: setCameraResolution(640, 480)
    Client->>Simulator: setDepthEnabled(true)
    Client->>Simulator: initialize()
    
    Client->>Simulator: newEpisode(scanIds, viewpointIds, headings, elevations)
    
    loop Until episode end
        Client->>Simulator: getState()
        Simulator-->>Client: states
        Note over Client: Process state, decide action
        Client->>Simulator: makeAction(indices, headings, elevations)
    end
    
    Client->>Simulator: close()
    Client->>-Simulator: Destroy Simulator
```

Sources: [include/MatterSim.hpp:98-239]()

## Best Practices and Considerations

1. **Configuration Order**: All configuration methods must be called before `initialize()`
2. **Batch Processing**: For training neural networks, use a batch size greater than 1
3. **Memory Management**: When using large batches, ensure sufficient GPU memory is available
4. **Performance**: Enable preloading for faster execution during training at the cost of longer startup time
5. **Resource Cleanup**: Always call `close()` when done to release GPU resources

Sources: [src/lib/MatterSim.cpp:81-158](), [src/lib/MatterSim.cpp:544-570]()

---

# Page: Navigation Graph

# Navigation Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connectivity/5q7pvUzZiYa_connectivity.json](connectivity/5q7pvUzZiYa_connectivity.json)
- [connectivity/QUCTc6BB5sX_connectivity.json](connectivity/QUCTc6BB5sX_connectivity.json)
- [connectivity/UwV83HsGsw3_connectivity.json](connectivity/UwV83HsGsw3_connectivity.json)
- [connectivity/fzynW3qQPVF_connectivity.json](connectivity/fzynW3qQPVF_connectivity.json)
- [connectivity/kEZ7cmS4wCh_connectivity.json](connectivity/kEZ7cmS4wCh_connectivity.json)
- [connectivity/p5wJjkQkbXX_connectivity.json](connectivity/p5wJjkQkbXX_connectivity.json)
- [connectivity/pRbA3pwrgk9_connectivity.json](connectivity/pRbA3pwrgk9_connectivity.json)
- [include/NavGraph.hpp](include/NavGraph.hpp)
- [src/lib/NavGraph.cpp](src/lib/NavGraph.cpp)
- [src/lib/fragment.sh](src/lib/fragment.sh)
- [src/lib/vertex.sh](src/lib/vertex.sh)
- [src/test/python_test.py](src/test/python_test.py)

</details>



## Purpose and Scope

The Navigation Graph is a core component of the Matterport3D Simulator that manages scene connectivity and viewpoint data. It provides a representation of the navigable space within 3D environments, allowing agents to move between viewpoints while maintaining proper positioning and orientation. This document covers the implementation, structure, and functionality of the NavGraph component.

For information about the overall simulator architecture, see [Core Architecture](#2). For rendering specifics, see [Rendering Pipeline](#2.3).

## Overview

The Navigation Graph serves as the underlying data structure that defines how different viewpoints in a Matterport3D scan are connected. It's responsible for:

1. Loading and storing connectivity information from JSON files
2. Managing skybox/cubemap images and textures for each viewpoint
3. Providing navigational information, including adjacency between viewpoints
4. Caching textures to optimize GPU memory usage

```mermaid
graph TD
    subgraph "NavGraph Component"
        NG["NavGraph Singleton"] --> |contains| LOC["Location Objects"]
        NG --> |manages| TC["TextureCache"]
        LOC --> |has| CUBEMAP["Cubemap Textures"]
        LOC --> |has| CONN["Connectivity Data"]
    end
    
    subgraph "External Data"
        JSON["Connectivity JSONs"] --> |parsed into| NG
        SKYBOX["Skybox Images"] --> |loaded by| LOC
        DEPTH["Depth Images"] --> |optional| LOC
    end
    
    subgraph "Used By"
        SIM["Simulator Class"] --> |uses| NG
        SIM --> |queries adjacent viewpoints| NG
        SIM --> |gets textures from| NG
    end
```

Sources:
- [include/NavGraph.hpp:58-246]()
- [src/lib/NavGraph.cpp:145-186]()

## Architecture

### Singleton Design Pattern

The NavGraph is implemented as a singleton, ensuring there's only one instance throughout the application. This is essential since the graph contains large textures and data that should be loaded only once.

```mermaid
classDiagram
    class NavGraph {
        -constructor(navGraphPath, datasetPath, ...)
        -~NavGraph()
        +getInstance(navGraphPath, datasetPath, ...) NavGraph&
        +randomViewpoint(scanId) string
        +index(scanId, viewpointId) unsigned int
        +adjacentViewpointIndices(scanId, ix) vector~unsigned int~
        +cubemapTextures(scanId, ix) pair~GLuint, GLuint~
        -scanLocations map~string, vector~LocationPtr~~
        -generator default_random_engine
        -cache TextureCache
    }
    
    class "Client Code" {
        +uses NavGraph
    }
    
    "Client Code" --> NavGraph : "accesses via getInstance()"
```

Sources:
- [include/NavGraph.hpp:62-74]()
- [src/lib/NavGraph.cpp:199-204]()

### Location Class

Each viewpoint in the environment is represented by a `Location` object, which contains:

- A unique viewpointId
- Camera pose information (position and rotation matrices)
- Connectivity information to other viewpoints
- Cubemap images and textures for rendering the 3D environment

```mermaid
classDiagram
    class Location {
        +viewpointId string
        +included bool
        +rot glm::mat4
        +pos glm::vec3
        +unobstructed vector~bool~
        +cubemapTextures() pair~GLuint, GLuint~
        +deleteCubemapTextures()
        -loadCubemapImages()
        -loadCubemapTextures()
        -cubemap_texture GLuint
        -depth_texture GLuint
        -xpos, xneg, ypos, yneg, zpos, zneg cv::Mat
        -xposD, xnegD, yposD, ynegD, zposD, znegD cv::Mat
    }
```

Sources:
- [include/NavGraph.hpp:134-194]()
- [src/lib/NavGraph.cpp:15-41]()

### TextureCache

The NavGraph implements an LRU (Least Recently Used) cache to efficiently manage cubemap textures, as these can consume significant GPU memory.

```mermaid
classDiagram
    class TextureCache {
        +TextureCache(size)
        +add(loc)
        +removeEldest()
        -size unsigned int
        -cacheMap unordered_map
        -cacheList list
    }
    
    TextureCache --> "0..*" Location : "manages textures for"
```

Sources:
- [include/NavGraph.hpp:201-239]()
- [src/lib/NavGraph.cpp:272-282]()

## Data Loading and Management

### Connectivity JSONs

The navigation graph is loaded from JSON files that describe the connectivity between viewpoints in a scan. An example excerpt from a connectivity JSON:

```json
[
  {
    "image_id": "673dc1cbc22240da981a9cba0eea3f74",
    "pose": [0.975058, 0.0229158, -0.220764, -7.67108, 0.219956, ...],
    "included": true,
    "unobstructed": [false, false, false, ..., true, ...]
  },
  ...
]
```

Each entry in the JSON represents a viewpoint with:
- `image_id`: The unique identifier for the viewpoint
- `pose`: Camera pose as a 4x4 transformation matrix (row-major order)
- `included`: Whether this viewpoint is included in the navigable space
- `unobstructed`: Array of booleans indicating which other viewpoints are directly accessible

The NavGraph loads these files when initialized and constructs the internal representation of the navigable space.

Sources:
- [src/lib/NavGraph.cpp:145-186]()
- [connectivity/QUCTc6BB5sX_connectivity.json:1-244]()

### Skybox Management

For each viewpoint, the NavGraph manages skybox (cubemap) images and textures that represent the 360° view at that location. These include:

1. RGB images for visual rendering
2. Optional depth images for depth perception

```mermaid
flowchart TD
    subgraph "Location Object"
        LC["loadCubemapImages()"] --> |loads| CS["Cubemap CV::Mat images"]
        CS --> LT["loadCubemapTextures()"]
        LT --> |creates| GL["GL textures"]
    end
    
    subgraph "File System"
        SBOX["skybox_small.jpg"] --> |read by| LC
        DEPTH["skybox_depth_small.png"] --> |optional| LC
    end
    
    subgraph "Texture Usage"
        GL --> |accessed via| CT["cubemapTextures()"]
        CT --> |used by| SIM["Simulator rendering"]
    end
```

The cubemap consists of six faces (positive/negative X, Y, and Z), which are typically stored in a single image file per viewpoint.

Sources:
- [src/lib/NavGraph.cpp:44-73]()
- [src/lib/NavGraph.cpp:76-121]()

## Core Operations

### Navigation Operations

The NavGraph provides several operations for navigation:

1. **Random Viewpoint Selection**: Selecting a random included viewpoint from a scan
2. **Viewpoint Lookup**: Converting between viewpoint IDs and indices
3. **Adjacency Information**: Finding connected viewpoints from a given location

```cpp
// Get a random viewpoint in a scan
const std::string& randomViewpoint = navGraph.randomViewpoint(scanId);

// Convert viewpoint ID to index
unsigned int ix = navGraph.index(scanId, viewpointId);

// Get all adjacent viewpoint indices
std::vector<unsigned int> reachable = navGraph.adjacentViewpointIndices(scanId, ix);
```

Sources:
- [src/lib/NavGraph.cpp:207-219]()
- [src/lib/NavGraph.cpp:222-240]()
- [src/lib/NavGraph.cpp:257-269]()

### Texture Management

The NavGraph efficiently manages GPU textures using a combination of on-demand loading and caching:

1. **On-demand Loading**: Textures are loaded only when needed
2. **LRU Caching**: Recently used textures are kept in GPU memory
3. **Memory Management**: Least recently used textures are unloaded to prevent GPU memory overflow

```mermaid
sequenceDiagram
    participant Simulator
    participant NavGraph
    participant Location
    participant TextureCache
    
    Simulator->>NavGraph: cubemapTextures(scanId, ix)
    NavGraph->>Location: loc = scanLocations[scanId][ix]
    NavGraph->>Location: textures = loc->cubemapTextures()
    
    alt Textures already loaded
        Location-->>NavGraph: Return existing textures
    else Textures not loaded
        Location->>Location: loadCubemapImages() if needed
        Location->>Location: loadCubemapTextures()
        Location-->>NavGraph: Return new textures
    end
    
    NavGraph->>TextureCache: cache.add(loc)
    
    alt Cache full
        TextureCache->>TextureCache: removeEldest()
        TextureCache->>Location: loc->deleteCubemapTextures()
    end
    
    NavGraph-->>Simulator: Return textures
```

Sources:
- [include/NavGraph.hpp:201-239]()
- [src/lib/NavGraph.cpp:272-282]()

## Integration with Simulator

The NavGraph is a key component used by the Simulator class to:

1. Position the agent at specific viewpoints
2. Determine valid navigation actions by checking connectivity
3. Render the panoramic view at the current location

The typical workflow involves:

```mermaid
flowchart TD
    subgraph "Simulator Lifecycle"
        INIT["simulator.initialize()"] --> |loads| NG["NavGraph"]
        NG --> EP["simulator.newEpisode()"]
        EP --> |positions at| VP["specific viewpoint"]
        VP --> ACT["simulator.makeAction()"]
        ACT --> |checks valid moves via| ADJ["NavGraph.adjacentViewpointIndices()"]
        ACT --> |renders using| TEX["NavGraph.cubemapTextures()"]
    end
```

Sources:
- [src/test/python_test.py:11-26]()

## Connectivity Data Format

The connectivity data stored in JSON files defines the structure of the navigable space. Here's an explanation of the format:

| Field | Type | Description |
|-------|------|-------------|
| `image_id` | string | Unique identifier for the viewpoint |
| `pose` | float[16] | 4x4 camera transformation matrix in row-major order |
| `included` | boolean | Whether this viewpoint is included in the navigable space |
| `unobstructed` | boolean[] | Array indicating which other viewpoints are directly accessible |
| `height` | float | Height of the viewpoint relative to the scan's floor |

The `unobstructed` array is a crucial element - for each viewpoint, it contains a boolean for every other viewpoint in the scan, indicating whether direct navigation is possible between them.

Sources:
- [connectivity/QUCTc6BB5sX_connectivity.json:1-244]()
- [connectivity/5q7pvUzZiYa_connectivity.json:1-244]()

## Memory Management

Since the NavGraph potentially manages a large amount of data (both in system memory and GPU memory), it implements several strategies for efficient memory use:

1. **Lazy Loading**: Cubemap images are loaded only when needed, unless preload is specified
2. **Texture Caching**: Recently used textures are kept in GPU memory based on an LRU policy
3. **Resource Cleanup**: The destructor ensures all GPU textures are properly freed

```mermaid
flowchart LR
    subgraph "Memory Management"
        direction TB
        LAZY["Lazy Loading"] --> |reduces| MEM["System Memory Usage"]
        CACHE["LRU Texture Cache"] --> |optimizes| GPU["GPU Memory Usage"]
        CLEAN["Proper Cleanup"] --> |prevents| LEAK["Memory Leaks"]
    end
```

Sources:
- [include/NavGraph.hpp:83-86]()
- [src/lib/NavGraph.cpp:189-196]()

## Conclusion

The Navigation Graph is a foundational component of the Matterport3D Simulator that provides a structured representation of navigable space. It efficiently manages spatial connectivity and visual rendering data, enabling realistic navigation through 3D environments. Its singleton design, caching mechanisms, and memory management strategies make it a robust and efficient solution for large-scale 3D navigation simulations.

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [scripts/depth_to_skybox.py](scripts/depth_to_skybox.py)
- [scripts/downsize_skybox.py](scripts/downsize_skybox.py)
- [scripts/fill_depth.py](scripts/fill_depth.py)
- [src/lib/MatterSim.cpp](src/lib/MatterSim.cpp)

</details>



## Purpose and Scope

This document details the rendering system of the Matterport3D Simulator, covering skybox and depth image processing, various graphics backends (OpenGL, EGL, OSMesa), and how rendering is integrated with the navigation system. For information about how the navigation graph itself is structured, see [Navigation Graph](#2.2).

## Rendering Architecture Overview

The Matterport3D Simulator uses a cubemap-based rendering approach to display 360° panoramic views of 3D environments. The renderer takes preprocessed skybox images and depth maps, and renders them using OpenGL to provide realistic views from any viewpoint in the navigation graph.

```mermaid
flowchart TD
    subgraph "Rendering Pipeline"
        direction TB
        Init["initialize()"] --> SetupGL["Setup OpenGL Context"]
        SetupGL --> LoadShaders["Load Shaders"]
        LoadShaders --> CreateGeometry["Create Skybox Geometry"]
        CreateGeometry --> RenderScene["renderScene()"]
        
        RenderScene --> LoadTextures["Load Skybox Textures"]
        LoadTextures --> SetupCamera["Setup Camera Transform"]
        SetupCamera --> RenderRGB["Render RGB Skybox"]
        RenderRGB --> ReadPixels["Read Pixels to RGB Buffer"]
        
        ReadPixels --> DepthCheck{"renderDepth?"}
        DepthCheck -- "Yes" --> RenderDepth["Render Depth Skybox"]
        RenderDepth --> ReadDepthPixels["Read Pixels to Depth Buffer"]
        DepthCheck -- "No" --> Complete["Complete"]
        ReadDepthPixels --> Complete
    end
```

Sources: [src/lib/MatterSim.cpp:450-499](), [src/lib/MatterSim.cpp:160-331]()

## Graphics Backends

The simulator supports three rendering backends, selectable at compile time:

```mermaid
flowchart LR
    subgraph "Graphics Backends"
        direction TB
        Simulator["Simulator Class"]
        
        Simulator --> Backend{"Selected Backend"}
        
        Backend -- "Default" --> OpenGL["Standard OpenGL<br>Visual Debugging"]
        Backend -- "EGL_RENDERING" --> EGL["EGL Rendering<br>Headless GPU Acceleration"]
        Backend -- "OSMESA_RENDERING" --> OSMesa["OSMesa Rendering<br>CPU Software Rendering"]
        
        OpenGL --> GLContext["OpenGL Context/Window"]
        EGL --> FBO["Framebuffer Objects"]
        OSMesa --> Buffer["CPU Memory Buffer"]
    end
```

1. **Standard OpenGL** - Visual mode with an on-screen window, useful for debugging and development
2. **EGL Rendering** - Headless GPU acceleration, ideal for server environments with GPUs
3. **OSMesa Rendering** - CPU-based software rendering, useful for environments without GPUs

The backend selection is controlled through CMake options:
- `-DOSMESA_RENDERING=ON` for OSMesa mode
- `-DEGL_RENDERING=ON` for EGL mode

Sources: [CMakeLists.txt:4-6](), [src/lib/MatterSim.cpp:167-216]()

## Skybox Rendering

The simulator renders views using cubemap textures that represent 360° panoramic images. When a new view is requested, the renderer:

1. Loads the appropriate skybox textures for the current viewpoint
2. Sets up a camera transformation matrix based on the agent's heading and elevation
3. Renders the skybox cube with the cubemap texture
4. Captures the result into an RGB image buffer

```mermaid
flowchart TD
    subgraph "Skybox Rendering"
        direction TB
        Viewpoint["Viewpoint<br>(Position in NavGraph)"] --> Heading["Heading and Elevation"]
        Viewpoint --> Textures["Skybox Textures"]
        
        Heading --> ViewMatrix["View Matrix"]
        Textures --> CubeMap["OpenGL Cubemap"]
        
        ViewMatrix --> Render["Render Cube with Cubemap"]
        CubeMap --> Render
        
        Render --> RGB["RGB Image Buffer"]
    end
```

The skybox is represented as a cube with the camera at the center. The simulator uses preprocessed skybox images stored in six faces (front, back, left, right, up, down).

Sources: [src/lib/MatterSim.cpp:450-480](), [src/lib/MatterSim.cpp:10-52]()

## Depth Rendering

In addition to RGB images, the simulator can also render depth information, which is useful for navigation and computer vision tasks:

1. When depth rendering is enabled (`setDepthEnabled(true)`), the simulator renders a second pass
2. It uses depth skybox textures that contain Euclidean distance information
3. The shader converts these values to the appropriate format
4. The result is captured into a depth buffer as 16-bit values

```mermaid
flowchart TD
    subgraph "Depth Processing"
        direction TB
        DepthImages["Raw Depth Images"] --> Conversion["Convert Z to Euclidean Distance"]
        Conversion --> Projection["Project to Skybox Format"]
        Projection --> HoleFilling["Cross-Bilateral Filter<br>for Hole Filling"]
        HoleFilling --> DepthSkybox["Depth Skybox Images"]
        
        DepthSkybox --> Rendering["Depth Rendering"]
        Rendering --> DepthBuffer["16-bit Depth Buffer"]
    end
```

The preprocessing of depth images involves:
1. Converting depth from Z-distance to Euclidean distance
2. Projecting to skybox coordinates
3. Filling holes using a cross-bilateral filter

Sources: [src/lib/MatterSim.cpp:481-497](), [scripts/depth_to_skybox.py:79-143](), [scripts/fill_depth.py:22-63]()

## Shader System

The simulator uses two GLSL shaders:

1. **Vertex Shader**: Transforms the skybox cube vertices based on the ModelView and Projection matrices
2. **Fragment Shader**: Samples the cubemap texture to render the skybox or depth

Key shader uniforms include:
- `ModelViewMat`: Combined model and view transformation
- `ProjMat`: Projection matrix for perspective rendering
- `isDepth`: Flag indicating whether rendering RGB or depth

Sources: [src/lib/MatterSim.cpp:271-307]()

## Image Preprocessing

Before being used in the simulator, the skybox and depth images go through preprocessing:

1. **Skybox Downsizing**: Original 1024×1024 skybox images are downsized to 512×512 for faster loading and rendering
2. **Depth to Skybox Conversion**: Depth images are converted to the skybox format
3. **Depth Hole Filling**: Missing depth values are filled using a cross-bilateral filter that preserves depth edges

The following table summarizes the image formats:

| Image Type | Original Size | Processed Size | Format |
|------------|---------------|---------------|--------|
| RGB Skybox | 1024×1024×6   | 512×512×6     | JPEG   |
| Depth Skybox | N/A         | 512×512×6     | 16-bit PNG |

Sources: [scripts/downsize_skybox.py:27-44](), [scripts/depth_to_skybox.py:131-241]()

## Rendering in Simulator Lifecycle

The rendering process is integrated into the simulator's lifecycle:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Sim as "Simulator"
    participant Nav as "NavGraph"
    participant Render as "Rendering Pipeline"
    
    User->>Sim: initialize()
    Sim->>Render: Setup OpenGL Context
    
    User->>Sim: newEpisode(scanId, viewpointId, heading, elevation)
    Sim->>Nav: Get viewpoint data
    Sim->>Render: renderScene()
    Render-->>Sim: Update RGB/depth buffers
    
    User->>Sim: makeAction(index, heading, elevation)
    Sim->>Nav: Update location
    Sim->>Render: renderScene()
    Render-->>Sim: Update RGB/depth buffers
    
    User->>Sim: getState()
    Sim-->>User: Return SimState objects
```

Rendering is triggered during:
1. Initial episode setup (`newEpisode()`)
2. After agent actions (`makeAction()`)

Each render updates the RGB (and optionally depth) buffers in the SimState objects.

Sources: [src/lib/MatterSim.cpp:398-444](), [src/lib/MatterSim.cpp:501-542]()

## Performance Considerations

The simulator includes performance timing mechanisms to measure rendering efficiency:

- `loadTimer`: Time spent loading textures
- `renderTimer`: Time spent in rendering operations
- `gpuReadTimer`: Time spent reading data from GPU
- `processTimer`: Total time for processing a frame

These timings can be accessed through the `timingInfo()` method, which is useful for performance optimization and benchmarking.

Sources: [src/lib/MatterSim.cpp:580-597]()

---

# Page: Python Integration

# Python Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/driver/driver.py](src/driver/driver.py)
- [src/lib_python/MatterSimPython.cpp](src/lib_python/MatterSimPython.cpp)

</details>



This document describes the Python integration for the Matterport3D Simulator, which enables Python applications to interact with the simulator's C++ core. It explains how the C++ simulator is exposed to Python, the available Python interfaces, and how to use them in applications. For detailed information about the underlying C++ simulator, see [Core Architecture](#2) and [Simulator Class](#2.1).

## Architecture Overview

The Python integration allows Python code to interact with the Matterport3D Simulator's C++ core through bindings created with the pybind11 library. This approach provides Python developers with the performance benefits of the C++ implementation while allowing for the ease of use and rapid development that Python offers.

```mermaid
graph TD
    subgraph "C++ Core"
        CPPSim["Simulator (C++)"] --> CPPState["SimState (C++)"]
        CPPSim --> CPPView["Viewpoint (C++)"]
        CPPSim --> NavGraph["NavGraph (C++)"]
        CPPSim --> Render["Rendering Pipeline (C++)"]
    end

    subgraph "Python Bindings"
        Pybind11["pybind11"] --> SimBind["Simulator Binding"]
        Pybind11 --> StateBind["SimState Binding"]
        Pybind11 --> ViewBind["Viewpoint Binding"]
        Pybind11 --> CBFBind["Cross Bilateral Filter"]
    end

    subgraph "Python Interface"
        PySim["MatterSim.Simulator"] --> PyState["MatterSim.SimState"]
        PySim --> PyView["MatterSim.ViewPoint"]
        PySim --> PyCBF["MatterSim.cbf()"]
    end

    CPPSim --> Pybind11
    CPPState --> Pybind11
    CPPView --> Pybind11

    SimBind --> PySim
    StateBind --> PyState
    ViewBind --> PyView
    CBFBind --> PyCBF

    subgraph "Python Applications"
        Driver["driver.py"] --> PySim
        R2R["R2R Navigation"] --> PySim
    end
```

Sources: [src/lib_python/MatterSimPython.cpp](), [src/driver/driver.py]()

## Python Bindings Implementation

The Python bindings are implemented in [src/lib_python/MatterSimPython.cpp]() using pybind11, which creates a Python module named `MatterSim` that exposes the C++ simulator classes and functions to Python.

```mermaid
graph LR
    subgraph "MatterSimPython.cpp"
        ModuleDef["PYBIND11_MODULE(MatterSim, m)"]
        ViewpointClass["py::class_<Viewpoint>"]
        SimStateClass["py::class_<SimState>"]
        SimulatorClass["py::class_<Simulator>"]
        CBFFunction["m.def(\"cbf\", &mattersim::cbf)"]
    end

    ModuleDef --> ViewpointClass
    ModuleDef --> SimStateClass
    ModuleDef --> SimulatorClass
    ModuleDef --> CBFFunction

    subgraph "Python Import"
        Import["import MatterSim"]
        SimInit["sim = MatterSim.Simulator()"]
    end

    ViewpointClass --> Import
    SimStateClass --> Import
    SimulatorClass --> Import
    CBFFunction --> Import
    Import --> SimInit
```

Sources: [src/lib_python/MatterSimPython.cpp:29-93]()

The Python module exposes the following core components:

1. **Simulator Class**: The main interface for controlling the simulator
2. **SimState Class**: Represents the current state of the simulator
3. **ViewPoint Class**: Represents viewpoints in the navigation graph
4. **Cross Bilateral Filter (cbf) Function**: Utility for depth processing

## Exposed Classes and Methods

### Simulator Class

The `Simulator` class is the primary interface for controlling the simulator. It provides methods for initialization, episode management, and navigation.

| Method | Description |
|--------|-------------|
| `setDatasetPath(path)` | Sets the path to the Matterport3D dataset |
| `setNavGraphPath(path)` | Sets the path to the navigation graph data |
| `setRenderingEnabled(enabled)` | Enables or disables rendering |
| `setCameraResolution(width, height)` | Sets the camera resolution |
| `setCameraVFOV(vfov)` | Sets the vertical field of view |
| `setDepthEnabled(enabled)` | Enables or disables depth image generation |
| `setBatchSize(size)` | Sets the batch size for parallel processing |
| `setSeed(seed)` | Sets the random seed |
| `initialize()` | Initializes the simulator |
| `newEpisode(scanIds, viewpointIds, headings, elevations)` | Starts a new episode with specified parameters |
| `newRandomEpisode(scanIds)` | Starts a new episode with random viewpoints |
| `getState()` | Returns the current state |
| `makeAction(index, heading, elevation)` | Makes an action in the environment |
| `close()` | Closes the simulator |

Sources: [src/lib_python/MatterSimPython.cpp:70-92]()

### SimState Class

The `SimState` class represents the current state of the simulator. It includes properties for the current view, location, and navigation options.

| Property | Description |
|----------|-------------|
| `scanId` | ID of the current scan |
| `step` | Current step number in the episode |
| `rgb` | RGB image of the current view |
| `depth` | Depth image of the current view (if enabled) |
| `location` | Current location (Viewpoint) |
| `heading` | Current heading angle |
| `elevation` | Current elevation angle |
| `viewIndex` | Current view index |
| `navigableLocations` | List of locations that can be navigated to |

Sources: [src/lib_python/MatterSimPython.cpp:60-69]()

### ViewPoint Class

The `ViewPoint` class represents a location in the environment that can be navigated to.

| Property | Description |
|----------|-------------|
| `viewpointId` | Unique identifier of the viewpoint |
| `ix` | Index of the viewpoint |
| `x`, `y`, `z` | 3D coordinates of the viewpoint |
| `rel_heading` | Relative heading to the viewpoint |
| `rel_elevation` | Relative elevation to the viewpoint |
| `rel_distance` | Distance to the viewpoint |

Sources: [src/lib_python/MatterSimPython.cpp:31-39]()

### Cross Bilateral Filter

The module also exposes a `cbf` (Cross Bilateral Filter) function for depth image processing, which can be used to improve the quality of depth images.

Sources: [src/lib_python/MatterSimPython.cpp:10-23](), [src/lib_python/MatterSimPython.cpp:30]()

## Usage Example

Below is a simplified example of how to use the Python interface, based on the [src/driver/driver.py]() script:

```python
import MatterSim
import numpy as np

# Initialize the simulator
sim = MatterSim.Simulator()
sim.setCameraResolution(800, 600)
sim.setCameraVFOV(math.radians(60))
sim.setDepthEnabled(True)
sim.initialize()

# Start a new episode
sim.newRandomEpisode(['1LXtFkjw3qL'])  # Start with a specific scan ID

# Main interaction loop
while True:
    # Make an action (navigate or rotate)
    sim.makeAction([location_idx], [heading_change], [elevation_change])
    
    # Get the current state
    state = sim.getState()[0]
    
    # Access RGB and depth images
    rgb = np.array(state.rgb, copy=False)
    depth = np.array(state.depth, copy=False)
    
    # Access navigable locations
    locations = state.navigableLocations
    
    # Process and display images, handle user input, etc.
```

Key steps in using the simulator:

1. **Import the module**: `import MatterSim`
2. **Create a simulator instance**: `sim = MatterSim.Simulator()`
3. **Configure the simulator**: Set camera parameters, enable/disable features
4. **Initialize**: `sim.initialize()`
5. **Start an episode**: Use `newEpisode()` or `newRandomEpisode()`
6. **Interaction loop**: Make actions and get state updates

Sources: [src/driver/driver.py:1-74]()

## Integration with Task Environments

The Python interface serves as the foundation for higher-level task environments like the Room-to-Room (R2R) navigation task. These task environments build upon the basic simulator interface, adding task-specific functionality.

```mermaid
graph TD
    subgraph "Python Interface Layer"
        PySim["MatterSim.Simulator"]
        PyState["MatterSim.SimState"]
    end

    subgraph "Task Environment Layer"
        EnvBatch["EnvBatch"] --> PySim
        EnvBatch --> StateProcessing["State Processing"]
        R2RBatch["R2RBatch"] --> EnvBatch
        R2RBatch --> InstructionHandling["Instruction Handling"]
    end

    subgraph "Agent Layer"
        BaseAgent["BaseAgent"] --> R2RBatch
        Seq2SeqAgent["Seq2SeqAgent"] --> BaseAgent
        RandomAgent["RandomAgent"] --> BaseAgent
    end

    PySim --> PyState
    StateProcessing --> PyState
```

For detailed information about the R2R task implementation, see [Room-to-Room (R2R) Navigation](#4).

Sources: [src/driver/driver.py](), [src/lib_python/MatterSimPython.cpp]()

## Performance Considerations

The Python integration is designed to be efficient while providing ease of use. Key performance features include:

1. **Direct memory access**: The binding uses buffer protocol to avoid copying large data (like images) between C++ and Python
2. **Batch processing**: Multiple simulator instances can be run in parallel using the batch processing functionality
3. **Preloading**: Environment data can be preloaded to improve performance during runtime

When performance is critical, consider:
- Setting appropriate batch sizes
- Enabling preloading for frequently accessed environments
- Being mindful of image resolution settings

Sources: [src/lib_python/MatterSimPython.cpp:40-59]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [src/lib_python/MatterSimPython.cpp](src/lib_python/MatterSimPython.cpp)

</details>



This document details the Python bindings for the Matterport3D Simulator, which serve as the interface between the core C++ implementation and Python applications. These bindings enable Python code to access and control the simulator functionality while maintaining the performance benefits of the C++ implementation. For examples of how to use these bindings in Python code, see [Python Usage Examples](#3.2).

## Overview

The Python bindings provide a Python-native interface to the Matterport3D Simulator through the pybind11 library. They expose the core simulator classes, methods, and functionality to Python, allowing developers to integrate the simulator into Python applications and machine learning workflows.

```mermaid
graph TD
    subgraph "C++ Implementation"
        CppSim["Simulator C++ Class"]
        CppState["SimState C++ Class"]
        CppView["Viewpoint C++ Class"]
        CppCBF["Cross Bilateral Filter C++ Function"]
    end
    
    subgraph "Python Bindings Layer"
        PB["pybind11"]
        MatterSimPython["MatterSimPython.cpp"]
    end
    
    subgraph "Python Interface"
        PySim["MatterSim.Simulator"]
        PyState["MatterSim.SimState"]
        PyView["MatterSim.ViewPoint"]
        PyCBF["MatterSim.cbf()"]
    end
    
    CppSim --> MatterSimPython
    CppState --> MatterSimPython
    CppView --> MatterSimPython
    CppCBF --> MatterSimPython
    
    MatterSimPython --> PB
    PB --> PySim
    PB --> PyState
    PB --> PyView
    PB --> PyCBF
```

**Python Binding Architecture**

Sources: [src/lib_python/MatterSimPython.cpp:1-93]()

## Implementation Details

The Python bindings are implemented in `MatterSimPython.cpp` using pybind11, which is included as a Git submodule in the repository. The file creates a Python module called `MatterSim` that exposes the core classes and functions of the simulator.

### Module Structure

The Python module exposes the following components:

1. **Viewpoint Class** - Represents a navigable location in the environment
2. **SimState Class** - Contains the current state of the simulator
3. **Simulator Class** - Main class for controlling the simulator
4. **Cross Bilateral Filter Function** - Utility for depth image processing

```mermaid
classDiagram
    class MatterSim {
        <<Python Module>>
    }
    
    class Simulator {
        +setDatasetPath()
        +setNavGraphPath()
        +setRenderingEnabled()
        +setCameraResolution()
        +setCameraVFOV()
        +setElevationLimits()
        +setDiscretizedViewingAngles()
        +setRestrictedNavigation()
        +setPreloadingEnabled()
        +setDepthEnabled()
        +setBatchSize()
        +setCacheSize()
        +setSeed()
        +initialize()
        +newEpisode()
        +newRandomEpisode()
        +getState()
        +makeAction()
        +close()
        +resetTimers()
        +timingInfo()
    }
    
    class SimState {
        +scanId
        +step
        +rgb
        +depth
        +location
        +heading
        +elevation
        +viewIndex
        +navigableLocations
    }
    
    class ViewPoint {
        +viewpointId
        +ix
        +x
        +y
        +z
        +rel_heading
        +rel_elevation
        +rel_distance
    }
    
    MatterSim --> Simulator : contains
    MatterSim --> SimState : contains
    MatterSim --> ViewPoint : contains
    SimState --> ViewPoint : has
```

**Python Class Structure**

Sources: [src/lib_python/MatterSimPython.cpp:29-93]()

### Exposed Classes and Functions

#### ViewPoint Class

The `ViewPoint` class represents a navigable location in the environment, with properties such as position, orientation, and identifiers.

| Property | Type | Description |
|----------|------|-------------|
| viewpointId | string | Unique identifier for the viewpoint |
| ix | int | Index in the navigation graph |
| x | float | X coordinate in the 3D space |
| y | float | Y coordinate in the 3D space |
| z | float | Z coordinate in the 3D space |
| rel_heading | float | Relative heading to current position |
| rel_elevation | float | Relative elevation to current position |
| rel_distance | float | Distance from current position |

Sources: [src/lib_python/MatterSimPython.cpp:31-39]()

#### SimState Class

The `SimState` class encapsulates the current state of the simulator, including images, position, and available navigation options.

| Property | Type | Description |
|----------|------|-------------|
| scanId | string | ID of the current environment scan |
| step | int | Current step count in the episode |
| rgb | Mat | RGB image from the current viewpoint |
| depth | Mat | Depth image from the current viewpoint |
| location | ViewPoint | Current location in the environment |
| heading | float | Current heading angle |
| elevation | float | Current elevation angle |
| viewIndex | int | Index of the current view |
| navigableLocations | list[ViewPoint] | List of viewpoints reachable from current location |

Sources: [src/lib_python/MatterSimPython.cpp:60-69]()

#### Simulator Class

The `Simulator` class is the main interface for controlling the simulator. It provides methods for initialization, configuration, state management, and navigation.

| Method | Description |
|--------|-------------|
| setDatasetPath() | Sets the path to the Matterport3D dataset |
| setNavGraphPath() | Sets the path to navigation graph data |
| setRenderingEnabled() | Enables or disables rendering |
| setCameraResolution() | Sets the resolution of the camera |
| setCameraVFOV() | Sets the vertical field of view |
| setElevationLimits() | Sets the min/max elevation angles |
| setDiscretizedViewingAngles() | Sets discrete viewing angle options |
| setRestrictedNavigation() | Enables/disables navigation restrictions |
| setPreloadingEnabled() | Enables/disables preloading of data |
| setDepthEnabled() | Enables/disables depth image generation |
| setBatchSize() | Sets the batch size for processing |
| setCacheSize() | Sets the size of the texture cache |
| setSeed() | Sets random seed for episode generation |
| initialize() | Initializes the simulator |
| newEpisode() | Starts a new episode at a specific location |
| newRandomEpisode() | Starts a new episode at a random location |
| getState() | Returns the current state |
| makeAction() | Makes an action in the environment |
| close() | Closes the simulator |
| resetTimers() | Resets performance timing information |
| timingInfo() | Returns performance timing information |

Sources: [src/lib_python/MatterSimPython.cpp:70-92]()

#### Cross Bilateral Filter (cbf)

The module also exposes a `cbf` (Cross Bilateral Filter) function that implements a depth image processing algorithm. This function helps improve the quality of depth images by using color information to preserve edges.

Sources: [src/lib_python/MatterSimPython.cpp:10-23](), [src/lib_python/MatterSimPython.cpp:30]()

### OpenCV Mat Integration

The bindings include special handling for OpenCV `Mat` objects, enabling them to work with Python's buffer protocol. This allows seamless integration with NumPy arrays and other Python imaging libraries.

```mermaid
graph TD
    subgraph "C++ Side"
        CVMat["cv::Mat"]
    end
    
    subgraph "Python Binding"
        BufferProtocol["pybind11::buffer_protocol()"]
        BufferInfo["pybind11::buffer_info"]
    end
    
    subgraph "Python Side"
        NumpyArray["NumPy Array"]
        PyBuffer["Python Buffer"]
    end
    
    CVMat --> BufferProtocol
    BufferProtocol --> BufferInfo
    BufferInfo --> PyBuffer
    PyBuffer --> NumpyArray
```

**OpenCV Mat to Python Integration**

Sources: [src/lib_python/MatterSimPython.cpp:40-59]()

## Usage Flow

The typical usage flow for the Python bindings follows these steps:

1. Import the `MatterSim` module
2. Create a `Simulator` instance
3. Configure the simulator with desired settings
4. Initialize the simulator
5. Start a new episode
6. Repeatedly:
   - Get the current state
   - Process observations
   - Make actions
7. Close the simulator when done

```mermaid
sequenceDiagram
    participant PY as Python Code
    participant SM as MatterSim.Simulator
    participant SS as MatterSim.SimState
    
    PY->>SM: Create Simulator()
    PY->>SM: Configure (set* methods)
    PY->>SM: initialize()
    PY->>SM: newEpisode(scanId, viewpointId, heading)
    
    loop Navigation
        PY->>SM: getState()
        SM-->>PY: SimState
        Note over PY: Process observation
        PY->>SM: makeAction(index, heading, elevation)
    end
    
    PY->>SM: close()
```

**Simulator Usage Sequence**

Sources: [src/lib_python/MatterSimPython.cpp:70-92]()

## Integration with Higher-Level Components

The Python bindings serve as the foundation for higher-level components in the Matterport3D Simulator ecosystem, particularly for the Room-to-Room (R2R) navigation task. Components like `EnvBatch` and `R2RBatch` build on top of these bindings to provide task-specific functionality.

```mermaid
graph TD
    subgraph "Python Bindings"
        PySim["MatterSim.Simulator"]
    end
    
    subgraph "R2R Components"
        EnvBatch["EnvBatch"]
        R2RBatch["R2RBatch"]
        Agents["Navigation Agents"]
    end
    
    PySim --> EnvBatch
    EnvBatch --> R2RBatch
    R2RBatch --> Agents
```

**Integration with Higher-Level Components**

Sources: [src/lib_python/MatterSimPython.cpp:1-93]()

## Technical Implementation Notes

The Python bindings are implemented using pybind11, which allows for tight integration between C++ and Python. Key aspects of the implementation include:

- Smart pointer handling for memory management
- Buffer protocol implementation for image data
- Return value policies to control ownership transfer
- Type conversions between C++ and Python types

The bindings are built as part of the CMake build system and result in a Python extension module that can be imported into Python applications.

Sources: [src/lib_python/MatterSimPython.cpp:1-93](), [.gitmodules:1-4]()

---

# Page: Python Usage Examples

# Python Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/driver/driver.py](src/driver/driver.py)
- [src/driver/mattersim_main.cpp](src/driver/mattersim_main.cpp)

</details>



This document provides examples and explanations for using the Matterport3D Simulator through its Python interface. It serves as a practical companion to the [Python Bindings](#3.1) documentation, demonstrating how to initialize the simulator, navigate environments, and process simulator state data.

## Overview of Python API Usage

The Matterport3D Simulator exposes its functionality to Python through the `MatterSim` module, which provides access to the core simulator features. The typical usage pattern follows these steps:

```mermaid
flowchart TD
    A["1. Import MatterSim"] --> B["2. Create Simulator instance"]
    B --> C["3. Configure camera parameters"]
    C --> D["4. Initialize simulator"]
    D --> E["5. Create new episode"]
    E --> F["6. Main interaction loop"]
    F --> G["7. Make actions"]
    G --> H["8. Get & process state"]
    H --> F
```

Sources: [src/driver/driver.py:1-40]()

## Basic Setup and Initialization

To begin using the simulator in Python, you first need to import the `MatterSim` module and create a `Simulator` instance:

```python
import MatterSim

# Create simulator instance
sim = MatterSim.Simulator()
```

After creating the simulator instance, configure camera parameters before initialization:

```python
# Configure camera parameters
sim.setCameraResolution(WIDTH, HEIGHT)  # e.g., 800x600
sim.setCameraVFOV(VFOV)                 # Vertical field of view in radians
sim.setDepthEnabled(True/False)         # Enable/disable depth image generation
```

Once configured, initialize the simulator:

```python
sim.initialize()
```

Sources: [src/driver/driver.py:2-21](), [src/driver/mattersim_main.cpp:20-27]()

## Creating Episodes

After initialization, you can start a new episode in one of two ways:

1. **Random episode in a specific scan**:
   ```python
   sim.newRandomEpisode(['scanId'])  # e.g., ['1LXtFkjw3qL']
   ```

2. **Specific viewpoint in a specific scan**:
   ```python
   sim.newEpisode(
       scanIds,           # List of scan IDs, e.g., ['2t7WUuJeko7']
       viewpointIds,      # List of viewpoint IDs, e.g., ['1e6b606b44df4a6086c0f97e826d4d15']
       headings,          # List of initial heading angles in radians, e.g., [0]
       elevations         # List of initial elevation angles in radians, e.g., [0]
   )
   ```

Sources: [src/driver/driver.py:22-24](), [src/driver/mattersim_main.cpp:38]()

## Navigation and Interaction

The main interaction loop involves making actions and processing the resulting state:

```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant Sim as "MatterSim.Simulator"
    participant State as "SimState"
    
    loop Interaction Loop
        App->>Sim: makeAction(locationIndices, headings, elevations)
        Sim->>State: Update internal state
        Sim->>App: Return state list
        App->>App: Process state information
        App->>App: Decide next action
    end
```

The `makeAction` method takes three parameters:
- `locationIndices`: Indices into the navigableLocations list (0 means stay at current location)
- `headings`: Change in heading angle in radians
- `elevations`: Change in elevation angle in radians

All parameters are lists to support batch simulation of multiple agents.

Sources: [src/driver/driver.py:37-40](), [src/driver/mattersim_main.cpp:61-63]()

## Accessing Simulator State

After making an action, you can access the updated state using `getState()`:

```python
state = sim.getState()[0]  # Get first state in batch
```

The state object contains the following information:

```mermaid
classDiagram
    class "SimState" {
        +step: int
        +rgb: numpy.ndarray
        +depth: numpy.ndarray
        +location: Viewpoint
        +heading: float
        +elevation: float
        +navigableLocations: List[Viewpoint]
    }
    
    class "Viewpoint" {
        +viewpointId: string
        +x: float
        +y: float
        +z: float
        +rel_heading: float
        +rel_elevation: float
        +rel_distance: float
    }
    
    "SimState" --> "Viewpoint" : location
    "SimState" --> "Viewpoint" : navigableLocations[0..*]
```

Key state components:
- `state.rgb`: RGB image as numpy array (H×W×3)
- `state.depth`: Depth image as numpy array (H×W×1) if depth is enabled
- `state.navigableLocations`: List of viewpoints that can be navigated to
- `state.heading` and `state.elevation`: Current camera orientation

Sources: [src/driver/driver.py:42-44](), [src/driver/mattersim_main.cpp:43-52]()

## Example: Interactive Navigation Interface

The driver.py example implements an interactive navigation interface using OpenCV. Here's how it works:

1. **Initialization**:
   - Creates a simulator instance
   - Sets up camera parameters
   - Starts a random episode
   - Opens OpenCV windows for RGB and depth visualization

2. **Main loop**:
   - Makes actions based on user input
   - Gets the updated state
   - Renders navigable viewpoints on the RGB image
   - Handles keyboard input to allow user-controlled navigation

3. **User controls**:
   - Arrow keys (or WASD): Adjust heading and elevation
   - Number keys (1-9): Move to corresponding viewpoints shown in the RGB view
   - 'q': Quit the application

The example illustrates a complete navigation system with state visualization and user interaction:

```mermaid
flowchart TD
    A["Create simulator"] --> B["Initialize with\nparameters"]
    B --> C["Start random episode"]
    C --> D["Main Loop"]
    
    subgraph "Main Loop"
        D1["Make action\nbased on input"] --> D2["Get updated state"]
        D2 --> D3["Visualize RGB\nand depth images"]
        D3 --> D4["Draw navigable\nlocation markers"]
        D4 --> D5["Process keyboard\ninput"]
        D5 --> D1
    end
```

Sources: [src/driver/driver.py:14-74]()

## Working with RGB and Depth Images

The simulator provides RGB and depth images that can be processed using NumPy and OpenCV:

```python
# Access RGB image
rgb = np.array(state.rgb, copy=False)
# Display with OpenCV
cv2.imshow('RGB', rgb)

# Access depth image (if enabled)
depth = np.array(state.depth, copy=False)
# Display with OpenCV
cv2.imshow('Depth', depth)
```

The RGB image is in BGR format (OpenCV's default) and the depth image is a 16-bit single-channel image.

Sources: [src/driver/driver.py:44-55]()

## Navigating Between Viewpoints

The `navigableLocations` list in the state contains all viewpoints that can be navigated to from the current position. The first entry (index 0) is always the current location:

```python
# Get all navigable locations
locations = state.navigableLocations

# Move to a different viewpoint (location index > 0)
locationIdx = 1  # First navigable location (not current)
sim.makeAction([locationIdx], [0], [0])  # Move without changing orientation
```

Each viewpoint in `navigableLocations` contains:
- `viewpointId`: Unique identifier for the viewpoint
- `rel_heading`, `rel_elevation`: Relative orientation to the viewpoint
- `rel_distance`: Distance to the viewpoint

Sources: [src/driver/driver.py:45-51](), [src/driver/driver.py:63-66]()

## Adjusting Camera Orientation

Camera orientation can be changed by providing non-zero heading and elevation values to `makeAction`:

```python
# Rotate camera
headingChange = math.pi / 36  # 5 degrees
elevationChange = 0
sim.makeAction([0], [headingChange], [elevationChange])  # Stay in place but rotate
```

This allows for looking around the environment without changing the physical location.

Sources: [src/driver/driver.py:67-74](), [src/driver/mattersim_main.cpp:54-55]()

## Comparison with C++ Usage

The Python API closely mirrors the C++ API, with some syntactic differences:

| Operation | Python | C++ |
|-----------|--------|-----|
| Create instance | `sim = MatterSim.Simulator()` | `Simulator sim;` |
| Set camera | `sim.setCameraResolution(w, h)` | `sim.setCameraResolution(w, h);` |
| Get state | `state = sim.getState()[0]` | `SimStatePtr state = sim.getState().at(0);` |
| Access RGB | `rgb = np.array(state.rgb)` | `cv::Mat rgb = state->rgb;` |

The main difference is that Python handles batched simulation by returning lists, while C++ uses vectors of shared pointers.

Sources: [src/driver/driver.py:17-40](), [src/driver/mattersim_main.cpp:20-49]()

## Example Walkthrough: driver.py

The `driver.py` script provides a complete example of using the simulator in Python:

```mermaid
flowchart LR
    subgraph "Setup & Initialization"
        A1["Import MatterSim\nand dependencies"]
        A2["Configure camera\nparameters"]
        A3["Initialize simulator"]
        A4["Create new episode"]
    end
    
    subgraph "Main Loop"
        B1["sim.makeAction()"]
        B2["sim.getState()"]
        B3["Process RGB\nand depth images"]
        B4["Visualize navigable\nlocations"]
        B5["Handle keyboard\ninput"]
    end
    
    A1 --> A2 --> A3 --> A4 --> B1
    B1 --> B2 --> B3 --> B4 --> B5 --> B1
```

Key parts to understand:
1. **Lines 2-12**: Import dependencies and define constants
2. **Lines 14-15**: Create OpenCV windows for visualization
3. **Lines 17-21**: Set up the simulator with appropriate parameters
4. **Line 24**: Start a random episode
5. **Lines 36-74**: Main loop that handles navigation and visualization

Sources: [src/driver/driver.py:1-75]()

## Tips for Effective Usage

1. **Performance Considerations**:
   - Only enable depth images if needed (they require more processing)
   - Process batches of environments simultaneously for better throughput

2. **Error Handling**:
   - Check that scan IDs and viewpoint IDs are valid before using them
   - Handle potential exceptions from the simulator (e.g., invalid actions)

3. **Resource Management**:
   - The simulator resources are automatically cleaned up when the Python object is garbage collected
   - For explicit cleanup, you can call `sim.close()`

Sources: [src/driver/driver.py:20](), [src/driver/mattersim_main.cpp:69]()

---

# Page: Room-to-Room (R2R) Navigation

# Room-to-Room (R2R) Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/R2R/README.md](tasks/R2R/README.md)
- [tasks/R2R/agent.py](tasks/R2R/agent.py)
- [tasks/R2R/requirements.txt](tasks/R2R/requirements.txt)
- [tasks/R2R/utils.py](tasks/R2R/utils.py)

</details>



## Purpose and Scope

This document provides a technical overview of the Room-to-Room (R2R) navigation task implementation in the Matterport3D Simulator. R2R navigation is a benchmark task where an agent must navigate through 3D environments following natural language instructions. The document covers the data format, environment setup, agent implementations, and evaluation methods for the R2R task.

For information about the core simulator architecture, see [Core Architecture](#2), and for Python integration details, see [Python Integration](#3).

## System Architecture

The R2R Navigation task builds on top of the Matterport3D Simulator to create a language-guided navigation framework. The system consists of several interconnected components that handle data processing, environment management, agent implementation, and evaluation.

```mermaid
graph TD
    subgraph "R2R Navigation System"
        Data["R2R Data Format"] --> DataPrep["Data Preparation"]
        DataPrep --> EnvBatch["EnvBatch Class"]
        DataPrep --> R2RBatch["R2RBatch Class"]
        
        EnvBatch --> BaseAgent["BaseAgent"]
        R2RBatch --> BaseAgent
        
        BaseAgent --> SimpleAgents["Simple Agents<br>(Stop/Random/Shortest)"]
        BaseAgent --> Seq2SeqAgent["Seq2SeqAgent<br>(LSTM with Attention)"]
        
        SimpleAgents --> Eval["Evaluation<br>(Success Rate, Path Length)"]
        Seq2SeqAgent --> Train["Training Process"]
        Train --> Eval
    end
    
    subgraph "Simulator Integration"
        MatterSim["MatterSim Python Module"] --> EnvBatch
        NavGraph["Navigation Graphs"] --> EnvBatch
        ImgFeatures["Pre-computed Image Features"] --> EnvBatch
    end
```

**Diagram: R2R Navigation System Architecture**

Sources: [tasks/R2R/README.md:32-42](), [tasks/R2R/agent.py:20-58]()

## Data Format and Processing

### R2R Data Structure

The R2R task uses a specific JSON data format with the following structure:

```mermaid
classDiagram
    class R2RDataItem {
        float distance
        string scan
        int path_id
        string[] path
        float heading
        string[] instructions
    }
```

**Diagram: R2R Data Item Structure**

Where:
- `distance`: Length of the path in meters
- `scan`: Matterport scan ID
- `path_id`: Unique identifier for the path
- `path`: List of viewpoint IDs (start to goal)
- `heading`: Agent's initial heading in radians
- `instructions`: Three natural language strings describing how to navigate

Sources: [tasks/R2R/README.md:13-31]()

### Data Preparation

The R2R dataset is divided into four splits:
- `train`: Training data
- `val_seen`: Validation data from buildings seen during training
- `val_unseen`: Validation data from buildings not seen during training
- `test`: Test data from unseen buildings

Data can be downloaded using the provided script:

```
./tasks/R2R/data/download.sh
```

Navigation graphs are loaded for each scan using `load_nav_graphs()` function, which constructs a NetworkX graph representing the connectivity between viewpoints.

Sources: [tasks/R2R/README.md:4-31](), [tasks/R2R/utils.py:19-44]()

### Text Processing

The R2R system includes utilities for processing text instructions:

- `Tokenizer`: Splits and encodes sentences
- `build_vocab()`: Constructs a vocabulary from training instructions
- `read_vocab()/write_vocab()`: Save and load vocabularies

Text instructions are tokenized, reversed, and padded to a fixed length for model input.

Sources: [tasks/R2R/utils.py:56-131]()

## Environment Implementation

The R2R task environment integrates with the Matterport3D Simulator and adds functionality for language-guided navigation.

```mermaid
graph TD
    subgraph "R2R Environment Classes"
        MatterSim["MatterSim Python Module"] --> EnvBatch["EnvBatch Class"]
        EnvBatch --> R2RBatch["R2RBatch Class"]
        
        EnvBatch -- "manages" --> SimStates["Simulator States"]
        EnvBatch -- "loads" --> Features["Image Features"]
        
        R2RBatch -- "processes" --> Instructions["Language Instructions"]
        R2RBatch -- "computes" --> ShortestPaths["Shortest Paths (Teacher)"]
        
        NavGraphs["Navigation Graphs"] --> ShortestPaths
    end
```

**Diagram: R2R Environment Implementation**

The environment implementation has two main classes:
- `EnvBatch`: Wraps the simulator and manages batched environments
- `R2RBatch`: Extends EnvBatch with R2R-specific functionality like instruction processing

Key features:
- Pre-cached image features for efficiency
- Discretized heading/elevation for simplified action space
- Shortest path computation for supervised learning

Sources: [tasks/R2R/README.md:35]()

## Navigation Agents

The R2R task provides several agent implementations with different navigation strategies.

### Agent Hierarchy

```mermaid
classDiagram
    BaseAgent <|-- StopAgent
    BaseAgent <|-- RandomAgent
    BaseAgent <|-- ShortestAgent
    BaseAgent <|-- Seq2SeqAgent
    
    class BaseAgent {
        +env
        +results_path
        +results
        +losses
        +rollout()
        +test()
        +write_results()
    }
    
    class StopAgent {
        +rollout()
    }
    
    class RandomAgent {
        +steps[]
        +rollout()
    }
    
    class ShortestAgent {
        +rollout()
    }
    
    class Seq2SeqAgent {
        +encoder
        +decoder
        +episode_len
        +criterion
        +model_actions[]
        +env_actions[]
        +feedback_options[]
        +rollout()
        +train()
        +test()
        +save()
        +load()
    }
```

**Diagram: R2R Agent Class Hierarchy**

Sources: [tasks/R2R/agent.py:20-321]()

### Simple Agents

The R2R task includes three simple baselines:

1. **StopAgent**: Remains at the starting position without moving
   - Implementation: [tasks/R2R/agent.py:60-68]()

2. **RandomAgent**: Picks a random direction and tries to go straight for 5 viewpoints
   - Implementation: [tasks/R2R/agent.py:71-101]()

3. **ShortestAgent**: Always follows the shortest path to the goal (oracle navigation)
   - Implementation: [tasks/R2R/agent.py:104-125]()

Sources: [tasks/R2R/README.md:70-74](), [tasks/R2R/agent.py:60-125]()

### Seq2Seq Agent with Attention

The Seq2SeqAgent implements a learning-based approach using an encoder-decoder architecture with attention.

```mermaid
graph TD
    subgraph "Seq2SeqAgent Architecture"
        Input["Language Instructions"] --> Encoder["EncoderLSTM"]
        ImgFeatures["Image Features"] --> Decoder["AttnDecoderLSTM"]
        
        Encoder -- "context, hidden state, cell state" --> Decoder
        PrevAction["Previous Action"] --> Decoder
        
        Decoder --> ActionLogits["Action Probabilities"]
        ActionLogits --> ActionSelection["Action Selection<br>(teacher/argmax/sample)"]
        ActionSelection --> EnvAction["Environment Action"]
        
        EnvAction --> NextState["Next State"]
        NextState --> ImgFeatures
    end
```

**Diagram: Seq2SeqAgent Architecture**

Key components:
- `model_actions`: Action space for the model (left, right, up, down, forward, etc.)
- `env_actions`: Corresponding simulator actions
- `feedback_options`: Training modes (teacher, argmax, sample)
- Encoder-decoder model with attention mechanism
- Cross-entropy loss function for training

The agent's rollout process:
1. Reset the environment and initialize the LSTM state
2. For each step in the episode:
   - Extract image features
   - Forward through the decoder to get action logits
   - Select action based on the feedback mode
   - Update environment and record trajectory

Sources: [tasks/R2R/agent.py:128-321]()

## Training and Evaluation

### Training Process

The training process for the Seq2SeqAgent involves:

1. Initialize the encoder and decoder models
2. Define optimizers for both models
3. Set the feedback mode (typically 'teacher' for training)
4. For each iteration:
   - Reset encoder/decoder gradients
   - Perform a rollout through the environment
   - Calculate loss and backpropagate
   - Update model parameters

```python
agent.train(encoder_optimizer, decoder_optimizer, n_iters, feedback='teacher')
```

Sources: [tasks/R2R/agent.py:297-311]()

### Evaluation Metrics

The R2R task uses several metrics to evaluate agent performance:

| Metric | Description |
|--------|-------------|
| Navigation Error | Distance in meters between the agent's final position and the goal |
| Success Rate | Percentage of episodes where the agent stops within a threshold of the goal |
| SPL (Success weighted by Path Length) | Success weighted by the ratio of shortest path to actual path length |

```
python3 tasks/R2R/eval.py
```

Sources: [tasks/R2R/README.md:60-63]()

### Testing Procedure

Agents can be tested using different feedback strategies:

1. For simple agents, just call the test method:
   ```python
   agent.test()
   ```

2. For the Seq2SeqAgent, specify the feedback mode ('argmax' or 'sample'):
   ```python
   agent.test(use_dropout=False, feedback='argmax')
   ```

The test results are saved to a specified path for evaluation.

Sources: [tasks/R2R/agent.py:284-295]()

## Dependencies and Requirements

The R2R task has several dependencies, including:

- Python 3
- PyTorch (1.1.0)
- NetworkX (2.2)
- NumPy (1.13.3)
- Pandas (0.24.1)
- Other supporting libraries

These dependencies are listed in the requirements file and can be installed with:
```
pip3 install -r tasks/R2R/requirements.txt
```

Sources: [tasks/R2R/requirements.txt:1-16](), [tasks/R2R/README.md:43-48]()

## Integration with the Matterport3D Simulator

The R2R navigation task integrates with the Matterport3D Simulator through the Python bindings exposed by the simulator. For more information on the Python integration, see [Python Integration](#3) and [Python Bindings](#3.1).

For details on data preparation specifically for the R2R task, see [Data Preparation](#4.1).

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [connectivity/README.md](connectivity/README.md)
- [connectivity/scans.txt](connectivity/scans.txt)
- [img_features/.gitkeep](img_features/.gitkeep)
- [scripts/depth_to_skybox.py](scripts/depth_to_skybox.py)
- [scripts/downsize_skybox.py](scripts/downsize_skybox.py)
- [scripts/fill_depth.py](scripts/fill_depth.py)
- [scripts/precompute_img_features.py](scripts/precompute_img_features.py)
- [scripts/timer.py](scripts/timer.py)
- [tasks/R2R/data/download.sh](tasks/R2R/data/download.sh)

</details>



This document explains the data preparation process for the Matterport3D Simulator, specifically for the Room-to-Room (R2R) navigation task. It covers downloading the R2R dataset, processing environment data, extracting image features, and preparing connectivity information. For information about using the prepared data in navigation tasks, see [R2R Environment](#4.2).

## 1. Data Preparation Overview

The Matterport3D Simulator requires several data preparation steps before training navigation agents. This includes downloading the R2R dataset, processing environment scan data, precomputing image features, and setting up connectivity information.

```mermaid
flowchart TD
    subgraph "Data Preparation Pipeline"
        direction LR
        A["Download R2R Data"] --> B["Process Environment Scans"]
        B --> C["Extract Image Features"]
        B --> D["Prepare Connectivity Graphs"]
        C --> E["Ready for Training/Evaluation"]
        D --> E
    end
    
    subgraph "File Outputs"
        F["R2R JSON Files"] -.-> A
        G["Processed Skybox Images"] -.-> B
        H["Depth Information"] -.-> B
        I["Image Features (TSV)"] -.-> C
        J["Connectivity JSON Files"] -.-> D
    end
```

Sources: [tasks/R2R/data/download.sh](), [scripts/precompute_img_features.py]()

## 2. Downloading the R2R Dataset

The R2R dataset contains natural language instructions paired with navigation paths. Use the provided download script to retrieve the dataset:

```mermaid
flowchart LR
    subgraph "download.sh"
        A["R2R_train.json"] 
        B["R2R_val_seen.json"]
        C["R2R_val_unseen.json"]
        D["R2R_test.json"]
    end
    
    E["tasks/R2R/data/"] --- A
    E --- B
    E --- C
    E --- D
```

The script downloads four JSON files:
- `R2R_train.json`: Training data
- `R2R_val_seen.json`: Validation data from environments seen during training
- `R2R_val_unseen.json`: Validation data from unseen environments
- `R2R_test.json`: Test data for evaluation

### Download Command
```
cd tasks/R2R/data
./download.sh
```

Sources: [tasks/R2R/data/download.sh:1-6]()

## 3. Environment Data Processing

The Matterport3D environment requires processing several types of data, including skybox images and depth information. The repository provides scripts to handle this processing.

### 3.1 Skybox Image Downsizing

To improve performance, skybox images are downsized from 1024×1024 to 512×512 pixels using the `downsize_skybox.py` script.

```mermaid
flowchart TD
    A["Original Skybox Images (1024×1024)"] --> B["downsize_skybox.py"]
    B --> C["Downsized Skybox Images (512×512)"]
    B --> D["Merged Skybox Images"]
    
    subgraph "Processing Functions"
        E["downsizeWithMerge()"] -.-> B
        F["downsize()"] -.-> B
    end
```

The script provides two functions:
- `downsize()`: Processes each skybox image individually
- `downsizeWithMerge()`: Combines multiple skybox images into a single panoramic image

Sources: [scripts/downsize_skybox.py:1-72]()

### 3.2 Depth Information Processing

Depth information is processed to support depth output in the simulator. The `depth_to_skybox.py` script generates depth skyboxes based on undistorted depth images.

```mermaid
flowchart TD
    A["Undistorted Depth Images"] --> B["depth_to_skybox.py"]
    C["Camera Parameters"] --> B
    B --> D["Depth Skyboxes"]
    
    subgraph "Processing Steps"
        E["Load camera parameters"] --> F["Convert Z-depth to Euclidean"]
        F --> G["Warp and blend depth images"]
        G --> H["Optional: Fill holes with bilateral filter"]
        H --> I["Resize and save"]
    end
```

The script includes several key functions:
- `camera_parameters()`: Loads camera intrinsics and extrinsics
- `z_to_euclid()`: Converts Z-depth to Euclidean distance
- `fill_joint_bilateral_filter()`: Fills holes in depth images

Sources: [scripts/depth_to_skybox.py:1-249](), [scripts/fill_depth.py:1-70]()

## 4. Feature Extraction

Navigation agents use visual features extracted from environment images. The `precompute_img_features.py` script extracts these features using a ResNet-152 CNN.

```mermaid
flowchart LR
    subgraph "Feature Extraction Process"
        A["Load Simulator"] --> B["Setup ResNet-152 CNN"]
        B --> C["Process Viewpoints"]
        C --> D["Extract and Save Features"]
    end
    
    subgraph "Input & Output"
        E["Skybox Images"] --> A
        F["Viewpoint IDs"] --> C
        D --> G["Feature TSV File"]
    end
    
    subgraph "Implementation Details"
        H["36 discretized views per viewpoint"] -.-> C
        I["2048-dim feature vector per view"] -.-> D
        J["Features encoded in Base64"] -.-> G
    end
```

### 4.1 Feature Extraction Process

1. The script loads viewpoint IDs from connectivity graphs
2. For each viewpoint, it processes 36 discrete views (12 headings × 3 elevations)
3. Images are processed through ResNet-152 to extract 2048-dimensional feature vectors
4. Features are stored in a TSV file with Base64 encoding

### 4.2 Feature Configuration

The script uses these parameters:
- Image dimensions: 640×480 pixels
- Vertical field of view (VFOV): 60 degrees
- Feature size: 2048 dimensions
- Viewpoints per location: 36 (12 headings × 3 elevations)

Sources: [scripts/precompute_img_features.py:1-163]()

## 5. Connectivity Information

The connectivity graphs define navigable paths between viewpoints in each scan.

```mermaid
flowchart TD
    subgraph "Connectivity Graph Structure"
        A["Scan"] --> B["Viewpoint"]
        B --> C["image_id"]
        B --> D["pose"]
        B --> E["included"]
        B --> F["visible"]
        B --> G["unobstructed"]
        B --> H["height"]
    end
    
    I["connectivity/{scanId}_connectivity.json"] --> A
```

### 5.1 Connectivity Data Format

Each scan has a JSON file containing an array of viewpoints with the following fields:
- `image_id`: Matterport skybox prefix
- `pose`: 4×4 matrix transforming skyboxes to global coordinates
- `included`: Boolean indicating if the viewpoint is included in the simulator
- `visible`: Array of booleans indicating other viewpoints visible from this one
- `unobstructed`: Array of booleans indicating navigable transitions
- `height`: Estimated height above the floor

### 5.2 Scan IDs

The file `connectivity/scans.txt` contains a list of all scan IDs in the dataset (90 scans total).

Sources: [connectivity/README.md:1-26](), [connectivity/scans.txt:1-91]()

## 6. Complete Data Preparation Workflow

The complete data preparation workflow involves several steps that must be performed in order.

```mermaid
flowchart TD
    A["Step 1: Download R2R Dataset"] --> B["Step 2: Process Environment Scans"]
    B --> C["Step 3: Extract Image Features"]
    B --> D["Step 4: Verify Connectivity Information"]
    C --> E["Ready for Navigation Tasks"]
    D --> E
    
    subgraph "Command References"
        F["./tasks/R2R/data/download.sh"] -.-> A
        G["./scripts/downsize_skybox.py\n./scripts/depth_to_skybox.py"] -.-> B
        H["./scripts/precompute_img_features.py"] -.-> C
    end
```

### 6.1 File Structure After Preparation

After completing the data preparation process, your directory structure should include:

| Directory/File | Description |
|----------------|-------------|
| `tasks/R2R/data/*.json` | R2R dataset files |
| `data/v1/scans/*/matterport_skybox_images/` | Processed skybox images |
| `img_features/ResNet-152-imagenet.tsv` | Extracted image features |
| `connectivity/` | Connectivity graphs and scan list |

Sources: [.gitignore:1-16](), [img_features/.gitkeep]()

## 7. Troubleshooting

Common issues during data preparation include:
- Missing dependencies (Python packages, Caffe, MatterSim)
- Insufficient disk space for environment data
- GPU memory limitations during feature extraction

For most preprocessing scripts, you can adjust batch sizes and worker counts to match your hardware capabilities.

Sources: [scripts/precompute_img_features.py:31-33](), [scripts/depth_to_skybox.py:20-22]()

---

# Page: R2R Environment

# R2R Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [tasks/R2R/agent.py](tasks/R2R/agent.py)
- [tasks/R2R/env.py](tasks/R2R/env.py)
- [tasks/R2R/requirements.txt](tasks/R2R/requirements.txt)
- [tasks/R2R/utils.py](tasks/R2R/utils.py)

</details>



## Purpose and Scope

This document covers the Room-to-Room (R2R) Environment implementation, which provides a batched interface to the Matterport3D Simulator for the Room-to-Room navigation task. The R2R environment enables embodied agents to navigate through 3D environments following natural language instructions. This page focuses on the architecture, interfaces, and implementation details of the environment components.

For information about navigation agents that operate within this environment, see [Navigation Agents](#4.3). For details on data preparation for the R2R task, see [Data Preparation](#4.1).

## Architecture Overview

The R2R environment consists of two primary classes:
1. `EnvBatch`: A wrapper for batched MatterSim environments, handling simulator interaction
2. `R2RBatch`: A higher-level environment implementing the Room-to-Room navigation task

These classes work together to provide efficient batched execution of navigation episodes, load features, manage connectivity, and interface with navigation agents.

### R2R Environment System Architecture

```mermaid
graph TD
    subgraph "R2R Environment Components"
        R2RBatch["R2RBatch"] --> EnvBatch["EnvBatch"]
        EnvBatch --> SimInterface["MatterSim.Simulator"]
        R2RBatch --> NavGraphs["Navigation Graphs (NetworkX)"]
        R2RBatch --> DataLoader["Dataset Loader"]
    end
    
    subgraph "Data Sources"
        FeatureStore["Feature Store (.tsv)"] --> EnvBatch
        ConnFiles["Connectivity JSONs"] --> NavGraphs
        R2RJsonFiles["R2R_[split].json files"] --> DataLoader
    end
    
    subgraph "Agent Interface"
        Agent["Navigation Agent"] -->|"makeActions()"| R2RBatch
        R2RBatch -->|"observations"| Agent
    end
```

Sources: [tasks/R2R/env.py:104-227](), [tasks/R2R/utils.py:19-44](), [tasks/R2R/utils.py:47-53]()

## EnvBatch Class

The `EnvBatch` class wraps the MatterSim simulator to provide batched environment execution with precomputed image features.

### Initialization and Configuration

```mermaid
sequenceDiagram
    participant Client
    participant EnvBatch
    participant MatterSim
    participant FeatureStore
    
    Client->>EnvBatch: "__init__(feature_store, batch_size)"
    activate EnvBatch
    Note over EnvBatch: "Initialize feature dictionary"
    
    alt feature_store provided
        EnvBatch->>FeatureStore: "Load features from TSV"
        FeatureStore-->>EnvBatch: "Feature vectors (36x2048)"
    end
    
    EnvBatch->>MatterSim: "setRenderingEnabled(False)"
    EnvBatch->>MatterSim: "setDiscretizedViewingAngles(True)"
    EnvBatch->>MatterSim: "setBatchSize(batch_size)"
    EnvBatch->>MatterSim: "setCameraResolution(image_w, image_h)"
    EnvBatch->>MatterSim: "setCameraVFOV(math.radians(vfov))"
    EnvBatch->>MatterSim: "initialize()"
    deactivate EnvBatch
```

Sources: [tasks/R2R/env.py:19-50]()

### Key Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `newEpisodes` | `scanIds`, `viewpointIds`, `headings` | Starts new episodes in the simulator |
| `getStates` | None | Returns states augmented with precomputed features |
| `makeActions` | `actions` | Takes actions using full state-dependent interface |
| `makeSimpleActions` | `simple_indices` | Takes actions using simplified interface |

Sources: [tasks/R2R/env.py:52-101]()

### EnvBatch Action Space

The environment supports two action interfaces:

1. **Full action interface**: Each action is a tuple of `(index, heading, elevation)` where:
   - `index`: Index of the navigable location to move to (0 to stay in place)
   - `heading`: Change in heading in radians
   - `elevation`: Change in elevation in radians

2. **Simple action interface**: Integer indices for predefined actions:
   - `0`: Move forward
   - `1`: Turn left (30 degrees)
   - `2`: Turn right (30 degrees)
   - `3`: Look up (30 degrees)
   - `4`: Look down (30 degrees)

Sources: [tasks/R2R/env.py:70-101]()

## R2RBatch Class

The `R2RBatch` class implements the Room-to-Room navigation task on top of the `EnvBatch` class. It manages episodes, shortest path computation, and training supervision.

### Class Initialization

```mermaid
flowchart TD
    subgraph "R2RBatch.__init__()"
        Init["Initialize R2RBatch"] -->|"Create EnvBatch"| EnvInit["self.env = EnvBatch(feature_store, batch_size)"]
        EnvInit --> LoadData["Load dataset from splits"]
        LoadData --> ProcessInstr["Process instructions"]
        ProcessInstr --> LoadGraphs["self._load_nav_graphs()"]
        LoadGraphs --> ComputePaths["Compute all shortest paths"]
    end
    
    subgraph "Data Structures"
        NavGraphs["self.graphs (NetworkX)"]
        ShortPaths["self.paths (dict)"]
        Distances["self.distances (dict)"]
    end
    
    LoadGraphs --> NavGraphs
    ComputePaths --> ShortPaths
    ComputePaths --> Distances
```

Sources: [tasks/R2R/env.py:104-140]()

### Observation Structure

The observations returned by `R2RBatch._get_obs()` contain:

| Field | Type | Description |
|-------|------|-------------|
| `instr_id` | string | Unique instruction identifier |
| `scan` | string | Scan (environment) identifier |
| `viewpoint` | string | Current viewpoint identifier |
| `viewIndex` | int | Current view index (0-35) |
| `heading` | float | Current heading in radians |
| `elevation` | float | Current elevation in radians |
| `feature` | numpy.ndarray | Image feature vector (2048-dim) |
| `step` | int | Current step count |
| `navigableLocations` | list | List of navigable locations |
| `instructions` | string | Natural language instruction |
| `teacher` | tuple | Shortest path action (i, heading_change, elevation_change) |
| `instr_encoding` | numpy.ndarray | Tokenized instruction (if tokenizer provided) |

Sources: [tasks/R2R/env.py:194-213]()

### Navigation Graph System

The `R2RBatch` class loads navigation graphs for each scan to enable shortest path computation. The graphs represent the connectivity between viewpoints in the environment.

```mermaid
graph TD
    subgraph "Navigation Graph System"
        LoadNavGraphs["_load_nav_graphs()"] -->|"Load connectivity JSONs"| GraphStructure["self.graphs (NetworkX)"]
        GraphStructure -->|"Compute shortest paths"| PathDict["self.paths"]
        GraphStructure -->|"Compute distances"| DistDict["self.distances"]
    end
    
    subgraph "Usage"
        ShortestPath["_shortest_path_action()"] -->|"Uses paths to compute next action"| PathDict
    end
```

Sources: [tasks/R2R/env.py:131-140](), [tasks/R2R/env.py:157-192](), [tasks/R2R/utils.py:19-44]()

### Episode and Batch Management

The `R2RBatch` class manages batches of navigation episodes:

```mermaid
sequenceDiagram
    participant Agent
    participant R2RBatch
    participant EnvBatch
    
    Agent->>R2RBatch: "reset()"
    activate R2RBatch
    R2RBatch->>R2RBatch: "_next_minibatch()"
    Note over R2RBatch: "Load next batch of episodes"
    R2RBatch->>EnvBatch: "newEpisodes(scanIds, viewpointIds, headings)"
    EnvBatch-->>R2RBatch: 
    R2RBatch->>R2RBatch: "_get_obs()"
    R2RBatch-->>Agent: "observations"
    deactivate R2RBatch
    
    loop Until episode end
        Agent->>R2RBatch: "step(actions)"
        activate R2RBatch
        R2RBatch->>EnvBatch: "makeActions(actions)"
        EnvBatch-->>R2RBatch: 
        R2RBatch->>R2RBatch: "_get_obs()"
        R2RBatch-->>Agent: "observations"
        deactivate R2RBatch
    end
```

Sources: [tasks/R2R/env.py:142-227]()

## Teacher Supervision

The R2R environment includes a teacher supervision component that provides the shortest path action at each step. This is implemented in the `_shortest_path_action` method:

### Shortest Path Action Computation

```mermaid
flowchart TD
    Start["_shortest_path_action(state, goalViewpointId)"] --> CheckGoal{"state.location.viewpointId == goalViewpointId?"}
    
    CheckGoal -->|"Yes"| ReturnStay["Return (0,0,0) - stay in place"]
    CheckGoal -->|"No"| GetPath["Get shortest path to goal"]
    
    GetPath --> NextVP["Find next viewpoint in path"]
    NextVP --> CheckVisible{"Is next viewpoint\nvisible?"}
    
    CheckVisible -->|"Yes"| AlignView["Align view with next viewpoint"]
    CheckVisible -->|"No"| NeutralizeCamera["Neutralize camera elevation first"]
    
    AlignView --> CheckHeading{"Check relative heading"}
    CheckHeading -->|"heading > π/6"| TurnRight["Return (0,1,0) - Turn right"]
    CheckHeading -->|"heading < -π/6"| TurnLeft["Return (0,-1,0) - Turn left"]
    CheckHeading -->|"elevation > π/6\nviewIndex/12 < 2"| LookUp["Return (0,0,1) - Look up"]
    CheckHeading -->|"elevation < -π/6\nviewIndex/12 > 0"| LookDown["Return (0,0,-1) - Look down"]
    CheckHeading -->|"Otherwise"| MoveForward["Return (i,0,0) - Move to location i"]
```

Sources: [tasks/R2R/env.py:157-192]()

## Usage Example

Here's an example of how to use the R2R environment:

```python
# Initialize the environment with feature store and batch size
env = R2RBatch(
    feature_store="img_features/ResNet-152-imagenet.tsv", 
    batch_size=64, 
    splits=["train"],
    tokenizer=None
)

# Reset to get initial observations for a new batch of episodes
obs = env.reset()

# Example agent loop
for _ in range(max_steps):
    # Compute actions (dummy example - do nothing)
    actions = [(0, 0, 0)] * len(obs)  
    
    # Take actions and get new observations
    obs = env.step(actions)
    
    # Check if episodes are done and break if necessary
```

Sources: [tasks/R2R/env.py:215-227](), [tasks/R2R/agent.py:17-58]()

## Integration with Agents

The R2R environment is designed to interface with various agent implementations, which inherit from the `BaseAgent` class:

```mermaid
classDiagram
    class BaseAgent {
        +env: R2RBatch
        +results_path: string
        +results: dict
        +losses: list
        +__init__(env, results_path)
        +write_results()
        +rollout()
        +test()
    }
    
    class RandomAgent {
        +rollout()
    }
    
    class ShortestAgent {
        +rollout()
    }
    
    class Seq2SeqAgent {
        +encoder: EncoderLSTM
        +decoder: AttnDecoderLSTM
        +episode_len: int
        +feedback: string
        +rollout()
        +train()
        +test()
    }
    
    BaseAgent <|-- RandomAgent
    BaseAgent <|-- ShortestAgent
    BaseAgent <|-- Seq2SeqAgent
```

The agents use the environment's interface to receive observations and provide actions, orchestrating training or evaluation episodes.

Sources: [tasks/R2R/agent.py:20-58](), [tasks/R2R/agent.py:60-101](), [tasks/R2R/agent.py:104-125](), [tasks/R2R/agent.py:128-321]()

## Dependencies

The R2R Environment relies on several libraries:

| Library | Purpose |
|---------|---------|
| MatterSim | Underlying 3D simulator |
| NetworkX | Navigation graph representation and shortest path computation |
| NumPy | Numerical operations and array handling |
| PyTorch | Neural network operations (for agents) |

Sources: [tasks/R2R/requirements.txt:1-17](), [Dockerfile:5-31]()

## Summary

The R2R Environment provides a complete system for implementing and evaluating Room-to-Room navigation agents. It handles:

1. Batched simulation via the `EnvBatch` class
2. Navigation task specifics via the `R2RBatch` class
3. Precomputed feature management for efficiency
4. Shortest path computation for supervision
5. Standardized interface for agent integration

This environment forms the core platform for developing embodied agents that can follow natural language instructions in 3D environments.

---

# Page: Navigation Agents

# Navigation Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [tasks/R2R/agent.py](tasks/R2R/agent.py)
- [tasks/R2R/model.py](tasks/R2R/model.py)
- [tasks/R2R/plot.py](tasks/R2R/plot.py)
- [tasks/R2R/plots/.gitkeep](tasks/R2R/plots/.gitkeep)
- [tasks/R2R/plots/error.png](tasks/R2R/plots/error.png)
- [tasks/R2R/requirements.txt](tasks/R2R/requirements.txt)
- [tasks/R2R/utils.py](tasks/R2R/utils.py)

</details>



This document details the navigation agent implementations available in the Matterport3D Simulator, specifically for the Room-to-Room (R2R) navigation task. Navigation agents are responsible for executing visual navigation based on natural language instructions, moving through the environments represented in the simulator. For information about the R2R environment itself, see [R2R Environment](#4.2).

## 1. Agent Architecture Overview

Navigation agents in the Matterport3D Simulator follow a hierarchical architecture with a common base class that provides shared functionality. All agent implementations handle trajectory generation, result storage, and evaluation protocols.

```mermaid
classDiagram
    class "BaseAgent" {
        +__init__(env, results_path)
        +write_results()
        +rollout()
        +test()
        +get_agent(name)
    }
    class "StopAgent" {
        +rollout()
    }
    class "RandomAgent" {
        +rollout()
    }
    class "ShortestAgent" {
        +rollout()
    }
    class "Seq2SeqAgent" {
        +__init__(env, results_path, encoder, decoder)
        +_sort_batch()
        +_feature_variable()
        +_teacher_action()
        +rollout()
        +test()
        +train()
        +save()
        +load()
    }
    
    BaseAgent <|-- StopAgent
    BaseAgent <|-- RandomAgent
    BaseAgent <|-- ShortestAgent
    BaseAgent <|-- Seq2SeqAgent
```

Sources: [tasks/R2R/agent.py:20-321]()

## 2. Agent Base Class

The `BaseAgent` class provides common functionality for all agents:

- **Initialization**: Takes an environment instance and a path to save results
- **Results Writing**: Writes trajectory results to a JSON file
- **Rollout**: Abstract method that each agent must implement to generate trajectories
- **Testing**: Standard evaluation protocol for all agents
- **Agent Factory**: Static method to dynamically instantiate agents by name

Sources: [tasks/R2R/agent.py:20-58]()

## 3. Agent Types

The Matterport3D Simulator provides four different types of navigation agents, each with varying degrees of complexity and capabilities.

### 3.1 StopAgent

The `StopAgent` is the simplest agent that does not move at all. It stays at the starting viewpoint and immediately ends the episode.

```python
# Key implementation details
def rollout(self):
    traj = [{
        'instr_id': ob['instr_id'],
        'path': [(ob['viewpoint'], ob['heading'], ob['elevation'])]
    } for ob in self.env.reset()]
    return traj
```

Sources: [tasks/R2R/agent.py:60-68]()

### 3.2 RandomAgent

The `RandomAgent` implements a simple heuristic approach that:
1. Chooses a random direction by turning right a random number of steps
2. Attempts to go forward for five viewpoint steps
3. Stops after completing these steps

This agent provides a baseline for non-learned navigation.

```python
# Key implementation excerpt
self.steps = random.sample(range(-11,1), len(obs))
# Logic for random direction selection
if self.steps[i] < 0:
    actions.append((0, 1, 0))  # turn right (direction choosing)
    self.steps[i] += 1
elif len(ob['navigableLocations']) > 1:
    actions.append((1, 0, 0))  # go forward
    self.steps[i] += 1
```

Sources: [tasks/R2R/agent.py:71-101]()

### 3.3 ShortestAgent

The `ShortestAgent` always follows the shortest path to the goal using the teacher actions provided by the environment. This agent represents the upper bound of navigation performance and is used to evaluate the potential of other agents.

```python
# Key implementation excerpt
actions = [ob['teacher'] for ob in obs]
obs = self.env.step(actions)
```

Sources: [tasks/R2R/agent.py:104-125]()

### 3.4 Seq2SeqAgent

The `Seq2SeqAgent` is a learning-based agent that uses an encoder-decoder architecture with attention to predict actions based on natural language instructions and visual observations.

```mermaid
flowchart TB
    subgraph "Sequence-to-Sequence Navigation Agent"
        subgraph "Encoder"
            instr["Instruction Encoding"] --> EncoderLSTM
            EncoderLSTM --> ctx["Context Vector"]
            EncoderLSTM --> h_t["Hidden State"]
            EncoderLSTM --> c_t["Cell State"]
        end
        
        subgraph "Decoder"
            a_t["Previous Action"] --> emb["Action Embedding"]
            f_t["Image Features"] --> concat["Concatenate"]
            emb --> concat
            concat --> lstm["LSTM Cell"]
            h_t --> lstm
            c_t --> lstm
            lstm --> h_t_new["New Hidden State"]
            lstm --> c_t_new["New Cell State"]
            h_t_new --> attn["Attention Layer"]
            ctx --> attn
            attn --> h_tilde["Attended Hidden State"]
            h_tilde --> logit["Action Logits"]
            logit --> action["Action Selection"]
        end
        
        action -- "Step Environment" --> f_t
        h_t_new -- "Next Step" --> h_t
        c_t_new -- "Next Step" --> c_t
    end
```

The Seq2SeqAgent consists of:

1. **Encoder**: Encodes the navigation instruction into a context vector and initial decoder state
   - Implemented as `EncoderLSTM` in model.py
   - Embeds instruction tokens and processes them through a (optionally bidirectional) LSTM

2. **Decoder**: Takes the encoded instruction and visual features to predict actions
   - Implemented as `AttnDecoderLSTM` in model.py
   - Uses attention mechanism to focus on relevant parts of the instruction
   - Combines visual features with previous action
   - Outputs action logits for decision making

3. **Training Methods**:
   - Teacher forcing: Using ground truth actions during training
   - Student forcing (argmax): Using the model's own predictions
   - Sampling: Sampling actions from the model's distribution

4. **Action Space**:
   - Left, right, up, down, forward, stop

Sources: [tasks/R2R/agent.py:128-321](), [tasks/R2R/model.py:9-141]()

## 4. Model Components

The `Seq2SeqAgent` leverages several neural network components:

### 4.1 EncoderLSTM

The `EncoderLSTM` class encodes navigation instructions using:
- Word embeddings for instruction tokens
- LSTM processing (optionally bidirectional)
- Projection of final hidden state for decoder initialization

```python
# Key functionality 
class EncoderLSTM(nn.Module):
    def __init__(self, vocab_size, embedding_size, hidden_size, padding_idx, 
                 dropout_ratio, bidirectional=False, num_layers=1):
        # Initialize embedding layer, LSTM, and projection layer
        
    def forward(self, inputs, lengths):
        # Embed inputs, pack padded sequence, process through LSTM
        # Return context vector and initial decoder state
```

Sources: [tasks/R2R/model.py:9-65]()

### 4.2 SoftDotAttention

The `SoftDotAttention` class implements an attention mechanism that:
- Computes compatibility between decoder state and encoder outputs
- Applies softmax to get attention weights
- Creates a weighted context vector
- Combines context with current state

```python
# Key functionality
class SoftDotAttention(nn.Module):
    def forward(self, h, context, mask=None):
        # Compute attention weights and weighted context
        # Return combined representation
```

Sources: [tasks/R2R/model.py:68-104]()

### 4.3 AttnDecoderLSTM

The `AttnDecoderLSTM` class implements the decoder with attention that:
- Takes previous action, visual features, and previous states
- Processes them through an LSTM cell
- Applies attention over instruction context
- Produces logits for action prediction

```python
# Key functionality
class AttnDecoderLSTM(nn.Module):
    def forward(self, action, feature, h_0, c_0, ctx, ctx_mask=None):
        # Embed action, combine with visual features
        # Process through LSTM cell
        # Apply attention and generate action logits
```

Sources: [tasks/R2R/model.py:107-141]()

## 5. Agent-Environment Interaction

Navigation agents interact with the environment through a well-defined action space and observation space:

### 5.1 Action Space

The action space consists of the following discrete actions:
- (0, -1, 0): Turn left
- (0, 1, 0): Turn right
- (0, 0, 1): Look up
- (0, 0, -1): Look down
- (1, 0, 0): Move forward
- (0, 0, 0): Stop

Each tuple represents (forward, heading_change, elevation_change).

### 5.2 Observation Space

Agents receive observations from the environment containing:
- `viewpoint`: Current viewpoint identifier
- `heading`: Current heading angle
- `elevation`: Current elevation angle
- `feature`: Visual feature vector at the current viewpoint
- `navigableLocations`: List of navigable locations from current viewpoint
- `instr_id`: Instruction identifier
- `instr_encoding`: Encoded natural language instruction

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    
    Note over Agent,Environment: Agent-Environment Interaction Loop
    
    Agent->>Environment: reset()
    Environment->>Agent: observations
    
    loop Navigation Steps
        Agent->>Agent: Process observations
        Agent->>Agent: Select action
        Agent->>Environment: step(actions)
        Environment->>Agent: new observations
        Agent->>Agent: Update trajectory
    end
    
    Agent->>Agent: Write results
```

Sources: [tasks/R2R/agent.py:211-281]()

## 6. Training and Evaluation

### 6.1 Training

The `Seq2SeqAgent` can be trained using different feedback strategies:

- **Teacher Forcing**: Uses ground truth actions during training
  ```python
  a_t = target  # teacher forcing
  ```

- **Student Forcing (Argmax)**: Uses the agent's own predictions
  ```python
  _,a_t = logit.max(1)  # student forcing - argmax
  ```
  
- **Sampling**: Samples actions from the model's distribution
  ```python
  probs = F.softmax(logit, dim=1)
  m = D.Categorical(probs)
  a_t = m.sample()  # sampling an action from model
  ```

Training is performed using cross-entropy loss between predicted and teacher actions.

### 6.2 Evaluation

Agents are evaluated using the following metrics:

1. **Success Rate**: Percentage of episodes where the agent stops within a threshold distance of the goal
2. **Navigation Error**: Average distance between the agent's final position and the goal
3. **Success weighted by Path Length (SPL)**: Success rate normalized by the ratio of shortest path length to actual path length
4. **Trajectory Length**: Average length of the navigation path

Sources: [tasks/R2R/agent.py:284-310]()

## 7. Using Navigation Agents

### 7.1. Initialization

To use a navigation agent, instantiate the appropriate class with an environment and results path:

```python
# For non-learning agents
agent = RandomAgent(env, results_path)

# For learning-based agent
encoder = EncoderLSTM(...)
decoder = AttnDecoderLSTM(...)
agent = Seq2SeqAgent(env, results_path, encoder, decoder)
```

### 7.2. Training

To train a Seq2SeqAgent:

```python
# Initialize optimizers
encoder_optimizer = optim.Adam(encoder.parameters(), lr=learning_rate)
decoder_optimizer = optim.Adam(decoder.parameters(), lr=learning_rate)

# Train for n iterations with specified feedback
agent.train(encoder_optimizer, decoder_optimizer, n_iters=20000, feedback='teacher')
```

### 7.3. Evaluation

To evaluate an agent:

```python
# Non-learning agents
agent.test()

# Learning-based agent
agent.test(use_dropout=False, feedback='argmax')
```

Sources: [tasks/R2R/agent.py:284-320]()

## 8. Agent Implementation Details

The agent implementations are located in the file [tasks/R2R/agent.py]() with supporting model classes in [tasks/R2R/model.py](). The interaction between these components enables navigation agents to process instructions, observe the environment, and make navigation decisions.

Sources: [tasks/R2R/agent.py:1-321](), [tasks/R2R/model.py:1-142]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [tasks/R2R/eval.py](tasks/R2R/eval.py)
- [tasks/R2R/model.py](tasks/R2R/model.py)
- [tasks/R2R/plot.py](tasks/R2R/plot.py)
- [tasks/R2R/plots/.gitkeep](tasks/R2R/plots/.gitkeep)
- [tasks/R2R/plots/error.png](tasks/R2R/plots/error.png)
- [tasks/R2R/train.py](tasks/R2R/train.py)

</details>



This page documents the training and evaluation systems for navigation agents in the Room-to-Room (R2R) task within the Matterport3D Simulator. It explains how to train agent models, evaluate their performance, and analyze the results. For information about agent implementations, see [Navigation Agents](#4.3).

## 1. Training System Overview

The training system provides functionality to train various navigation agent models, particularly the Seq2Seq agent with encoder-decoder architecture, on the Room-to-Room navigation task. The system supports both training with validation monitoring and training for test submission.

### Training Workflow Diagram

```mermaid
graph TD
    subgraph "Training Pipeline"
        setup["setup()"] --> trainVal["train_val()"]
        setup --> testSubmission["test_submission()"]
        trainVal --> trainFunc["train(train_env, encoder, decoder, n_iters)"]
        testSubmission --> trainFunc
    end
    
    subgraph "Model Components"
        EncoderLSTM["EncoderLSTM Class"] --> encoder["encoder instance"]
        AttnDecoderLSTM["AttnDecoderLSTM Class"] --> decoder["decoder instance"]
        encoder --> trainFunc
        decoder --> trainFunc
    end
    
    subgraph "Training Loop"
        trainFunc --> agentTrain["agent.train()"]
        trainFunc --> agentTest["agent.test()"]
        agentTest --> writeResults["agent.write_results()"]
        writeResults --> evalScore["evaluator.score()"]
        
        agentTrain --> loopBack["Next Iteration"]
        loopBack --> trainFunc
    end
    
    subgraph "Data and Checkpoints"
        evalScore --> dataLog["data_log (metrics)"]
        trainFunc --> saveSnapshot["Save model snapshots"]
        dataLog --> saveCSV["Save metrics to CSV"]
    end
```

Sources: [tasks/R2R/train.py:25-102](), [tasks/R2R/train.py:140-159]()

### Training Configuration

The training system uses several configurable parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| batch_size | 100 | Batch size for training |
| max_episode_len | 20 | Maximum length of navigation episode |
| word_embedding_size | 256 | Size of word embeddings |
| action_embedding_size | 32 | Size of action embeddings |
| hidden_size | 512 | Hidden size of LSTM models |
| dropout_ratio | 0.5 | Dropout ratio for regularization |
| feedback_method | 'sample' | Feedback method ('teacher' or 'sample') |
| learning_rate | 0.0001 | Learning rate for Adam optimizer |
| weight_decay | 0.0005 | Weight decay for regularization |
| n_iters | 5000 or 20000 | Number of training iterations (5000 for teacher forcing, 20000 for sample forcing) |

Sources: [tasks/R2R/train.py:30-42]()

### Feedback Methods

The training system supports two feedback methods:

1. **Teacher Forcing** (`feedback_method = 'teacher'`): The agent learns from the optimal action at each step, which helps with early learning but may lead to exposure bias.

2. **Sample/Student Forcing** (`feedback_method = 'sample'`): The agent learns from actions it samples during training, which better matches inference conditions.

Sources: [tasks/R2R/train.py:39](), [tasks/R2R/train.py:49-50](), [tasks/R2R/train.py:75]()

## 2. Training Process

The training process consists of several key steps implemented in the `train.py` file.

### Environment and Model Setup

Before training begins, the environment and models must be set up:

```mermaid
graph TD
    subgraph "Environment Setup"
        readVocab["Read vocabulary"] --> tokenizer["Create Tokenizer"]
        tokenizer --> r2rBatch["Create R2RBatch"]
        r2rBatch --> features["Load image features"]
    end
    
    subgraph "Model Creation"
        vocabSize["Vocabulary size"] --> encoderLSTM["Create EncoderLSTM"]
        hiddenSize["Hidden size"] --> encoderLSTM
        dropoutRatio["Dropout ratio"] --> encoderLSTM
        
        actionSize["Action space size"] --> attnDecoderLSTM["Create AttnDecoderLSTM"]
        hiddenSize --> attnDecoderLSTM
        dropoutRatio --> attnDecoderLSTM
    end
    
    subgraph "Agent Creation"
        r2rBatch --> seq2seqAgent["Create Seq2SeqAgent"]
        encoderLSTM --> seq2seqAgent
        attnDecoderLSTM --> seq2seqAgent
        maxEpisodeLen["max_episode_len"] --> seq2seqAgent
    end
```

Sources: [tasks/R2R/train.py:144-148](), [tasks/R2R/train.py:154-158](), [tasks/R2R/train.py:48]()

### Training Loop

The main training loop is implemented in the `train()` function, which alternates between training and validation:

1. Initialize the agent, optimizers, and data logging structures
2. For each interval of iterations:
   - Train the agent using the specified feedback method
   - Validate on validation environments
   - Calculate metrics and log results
   - Save model snapshots

Sources: [tasks/R2R/train.py:45-102]()

### Training Modes

The system offers two training modes:

1. **`train_val()`**: Trains on the training set and validates on both seen and unseen validation splits.
   - Used to evaluate agent performance during development

2. **`test_submission()`**: Trains on combined training and validation sets for test submission.
   - Used for final model preparation for test set evaluation

Sources: [tasks/R2R/train.py:140-159](), [tasks/R2R/train.py:115-137]()

## 3. Evaluation Metrics

The evaluation system calculates several metrics to assess the performance of navigation agents.

### Metrics Overview

```mermaid
graph LR
    subgraph "Trajectory Metrics"
        navError["Navigation Error"] --> success["Success Rate"]
        trajectoryLength["Trajectory Length"] --> pathEfficiency["Path Efficiency"]
        shortestPath["Shortest Path Length"] --> pathEfficiency
        oracleError["Oracle Navigation Error"] --> oracleSuccess["Oracle Success Rate"]
        pathEfficiency --> spl["Success weighted by Path Length (SPL)"]
        success --> spl
    end
    
    subgraph "Score Calculation"
        agentTrajectory["Agent Trajectory"] --> navError
        agentTrajectory --> oracleError
        agentTrajectory --> trajectoryLength
        groundTruth["Ground Truth Path"] --> shortestPath
    end
```

Sources: [tasks/R2R/eval.py:47-72](), [tasks/R2R/eval.py:86-102]()

### Metric Definitions

| Metric | Description | Implementation |
|--------|-------------|----------------|
| Navigation Error | Distance (m) between agent's final position and goal | `self.scores['nav_errors'].append(self.distances[gt['scan']][final_position][goal])` |
| Oracle Error | Distance (m) between agent's closest position to goal and goal | `self.scores['oracle_errors'].append(self.distances[gt['scan']][nearest_position][goal])` |
| Success Rate | Percentage of episodes where final position is within 3m of goal | `float(num_successes)/float(len(self.scores['nav_errors']))` |
| Oracle Success Rate | Percentage of episodes where agent was within 3m of goal at any point | `float(oracle_successes)/float(len(self.scores['oracle_errors']))` |
| Trajectory Length | Total distance (m) traveled along the agent's path | Sum of distances between consecutive viewpoints |
| SPL | Success weighted by Path Length (measures path efficiency) | `sp/max(length,sp)` if successful, 0 otherwise |

Sources: [tasks/R2R/eval.py:86-102]()

## 4. Evaluation Process

The evaluation system is implemented in the `eval.py` file, which provides the `Evaluation` class and helper functions for evaluating agent performance.

### Evaluation Workflow

```mermaid
graph TD
    subgraph "Evaluation Process"
        loadDatasets["Load datasets"] --> initEval["Initialize Evaluation"]
        initEval --> computePaths["Compute all shortest paths"]
        
        agentTest["agent.test()"] --> writeResults["agent.write_results()"]
        writeResults --> evalScore["evaluator.score(outfile)"]
        
        evalScore --> scoreItem["For each trajectory: _score_item()"]
        scoreItem --> calculateMetrics["Calculate aggregate metrics"]
        calculateMetrics --> scoreSummary["Return score_summary"]
    end
    
    subgraph "Score Summary"
        scoreSummary --> avgLength["length: Average trajectory length"]
        scoreSummary --> avgNavError["nav_error: Average navigation error"]
        scoreSummary --> successRate["success_rate: Success rate"]
        scoreSummary --> oracleSuccessRate["oracle_success_rate: Oracle success rate"]
        scoreSummary --> spl["spl: Success weighted by Path Length"]
    end
```

Sources: [tasks/R2R/eval.py:17-36](), [tasks/R2R/eval.py:74-106]()

### Evaluating Agents

The system supports evaluating different agent types:

1. **Baseline Agents**:
   - `StopAgent`: Agent that stops immediately at starting position
   - `RandomAgent`: Agent that takes random actions
   - `ShortestAgent`: Agent that follows the shortest path to the goal

2. **Seq2Seq Agent**:
   - Various configurations (teacher vs. sample forcing)
   - Different iterations during training

The `eval_simple_agents()` and `eval_seq2seq()` functions demonstrate how to evaluate these agent types.

Sources: [tasks/R2R/eval.py:111-125](), [tasks/R2R/eval.py:127-138]()

### Evaluation for Different Splits

Agents are typically evaluated on different dataset splits:
- `train`: Training set (used for validation during training)
- `val_seen`: Validation set with environments seen during training
- `val_unseen`: Validation set with new environments not seen during training
- `test`: Test set for final evaluation (no ground truth available)

Sources: [tasks/R2R/eval.py:113](), [tasks/R2R/eval.py:134]()

## 5. Visualization and Analysis

The system provides visualization tools to analyze training progress and compare agent performance.

### Training Curves Visualization

The `plot_training_curves()` function visualizes:
- Loss values over training iterations
- Navigation error over training iterations
- Success rate over training iterations

```mermaid
graph TD
    subgraph "Training Visualization Pipeline"
        readCSV["Read CSV logs"] --> extractData["Extract metrics data"]
        extractData --> createPlots["Create plots for Loss, Nav Error, Success"]
        createPlots --> savePlot["Save to plot_dir/training.png"]
    end
    
    subgraph "Data Sources"
        teacherLog["seq2seq_teacher_imagenet_log.csv"] --> readCSV
        sampleLog["seq2seq_sample_imagenet_log.csv"] --> readCSV
    end
    
    subgraph "Plot Types"
        createPlots --> lossPlot["Loss Plot (train/val_seen/val_unseen)"]
        createPlots --> errorPlot["Navigation Error Plot (val_seen/val_unseen)"]
        createPlots --> successPlot["Success Rate Plot (val_seen/val_unseen)"]
    end
```

Sources: [tasks/R2R/plot.py:19-76]()

### Final Performance Visualization

The `plot_final_scores()` function creates histograms of navigation errors for different agent types, allowing for comparison of:
- Student-forcing agent
- Teacher-forcing agent
- Start locations baseline
- Random agent baseline

Sources: [tasks/R2R/plot.py:79-117]()

## 6. Running Training and Evaluation

### Training an Agent

To train an agent using the default configuration with student forcing:

```bash
python tasks/R2R/train.py
```

The default configuration trains with student forcing on the training set and validates on both seen and unseen validation splits.

Sources: [tasks/R2R/train.py:162-164]()

### Evaluating Simple Agents

To evaluate the performance of baseline agents (Stop, Random, Shortest):

```bash
python tasks/R2R/eval.py
```

This will evaluate baseline agents on train, val_seen, and val_unseen splits.

Sources: [tasks/R2R/eval.py:143]()

### Evaluating Seq2Seq Agents

To evaluate trained Seq2Seq models, uncomment the `eval_seq2seq()` call in `eval.py`:

```bash
# In eval.py
eval_simple_agents()
eval_seq2seq()  # Uncomment this line
```

This evaluates pre-trained models at specific iterations for both teacher and student forcing methods.

Sources: [tasks/R2R/eval.py:143-144]()

### Visualizing Results

To generate training curves and performance histograms:

```bash
python tasks/R2R/plot.py
```

This creates visualizations in the `tasks/R2R/plots/` directory.

Sources: [tasks/R2R/plot.py:121-122]()

## 7. Key Implementation Details

### Model Snapshots

Model snapshots are saved during training in the `tasks/R2R/snapshots/` directory with the format:
- Encoder: `{model_prefix}_{split_string}_enc_iter_{iter}`
- Decoder: `{model_prefix}_{split_string}_dec_iter_{iter}`

Sources: [tasks/R2R/train.py:99-102]()

### Results Format

Agent results are saved as JSON files in the `tasks/R2R/results/` directory with the format:
```json
[
  {
    "instr_id": "instruction_id",
    "trajectory": [
      [viewpoint_id, heading_radians, elevation_radians],
      ...
    ]
  },
  ...
]
```

Sources: [tasks/R2R/eval.py:18]()

### SPL Metric Implementation

The Success weighted by Path Length (SPL) metric is calculated for each episode as:
- If successful (navigation error < 3m): SPL = shortest_path_length / max(trajectory_length, shortest_path_length)
- If unsuccessful: SPL = 0

This rewards agents that successfully reach the goal using efficient paths.

Sources: [tasks/R2R/eval.py:90-95]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [Doxyfile](Doxyfile)
- [tasks/R2R/env.py](tasks/R2R/env.py)

</details>



This page provides detailed instructions for building and deploying the Matterport3D Simulator. It covers the CMake build system, rendering options, Docker container setup, and configuration details. For information about using the simulator once it's built, see [Python Integration](#3) and [Python Usage Examples](#3.2).

## 1. Build System Overview

The Matterport3D Simulator uses CMake as its build system. The project supports multiple rendering backends and can be configured for both desktop and headless (server) environments.

```mermaid
graph TD
    subgraph "Build System Components"
        CMake["CMake Build System"]
        RenderOpt["Rendering Options"]
        Deps["Dependencies"]
        Targets["Build Targets"]
    end

    subgraph "Rendering Backends"
        OpenGL["OpenGL + GLEW\n(Default, Desktop)"]
        EGL["EGL\n(Headless GPU)"]
        OSMesa["OSMesa\n(CPU Rendering)"]
    end

    subgraph "Build Targets"
        MatterSim["libMatterSim.so\n(Core C++ Library)"]
        PythonMod["MatterSimPython\n(Python Module)"]
        Tests["tests\n(Test Suite)"]
        Main["mattersim_main\n(C++ CLI)"]
    end

    CMake --> RenderOpt
    RenderOpt --> OpenGL
    RenderOpt --> EGL
    RenderOpt --> OSMesa
    CMake --> Deps
    CMake --> Targets
    Targets --> MatterSim
    Targets --> PythonMod
    Targets --> Tests
    Targets --> Main
```

Sources: [CMakeLists.txt:1-77]()

### 1.1 Dependencies

The simulator requires several dependencies:

| Dependency | Purpose | Required By |
|------------|---------|-------------|
| OpenCV | Image processing | Core simulator |
| jsoncpp | Parsing connectivity data | Navigation graph |
| OpenGL/GLEW | Default rendering backend | Desktop environments |
| EGL | Headless GPU rendering | Server environments |
| OSMesa | CPU-based rendering | Environments without GPUs |
| Python 3 | Python bindings | Python integration |
| pybind11 | C++/Python interface | Python bindings |
| CUDA + cuDNN | GPU acceleration | Docker environment |

Sources: [CMakeLists.txt:17-41](), [Dockerfile:5-16]()

## 2. Building from Source

### 2.1 Prerequisites

Before building, ensure you have the following installed:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y cmake libopencv-dev libjsoncpp-dev libglm-dev
# For OpenGL backend
sudo apt-get install -y libglew-dev
# For EGL backend
sudo apt-get install -y libepoxy-dev
# For OSMesa backend
sudo apt-get install -y libosmesa6-dev
```

For Python bindings:
```bash
sudo apt-get install -y python3-dev python3-pip
pip3 install numpy
```

Sources: [Dockerfile:21-22]()

### 2.2 CMake Configuration

The project provides three rendering backend options:

1. **OpenGL + GLEW (default)** - For desktop environments with a display
2. **EGL** - For headless GPU rendering (e.g., on servers)
3. **OSMesa** - For CPU-based rendering when no GPU is available

```mermaid
flowchart TD
    Start["Start Build"] --> Choice{"Choose Rendering Backend"}
    Choice -->|"Desktop\n(with display)"| OpenGL["OpenGL (Default)"]
    Choice -->|"Server\n(with GPU)"| EGL["EGL Rendering"]
    Choice -->|"Server\n(CPU only)"| OSMesa["OSMesa Rendering"]
    
    OpenGL --> Configure["cmake .."]
    EGL --> ConfigureEGL["cmake -DEGL_RENDERING=ON .."]
    OSMesa --> ConfigureOSM["cmake -DOSMESA_RENDERING=ON .."]
    
    Configure --> Build["make"]
    ConfigureEGL --> Build
    ConfigureOSM --> Build
    
    Build --> Install["make install (optional)"]
```

Sources: [CMakeLists.txt:4-41]()

### 2.3 Build Commands

Here are the basic commands to build the project:

```bash
# Clone the repository
git clone https://github.com/peteanderson80/Matterport3DSimulator.git
cd Matterport3DSimulator

# Create a build directory
mkdir build
cd build

# Configure CMake (choose one)
# Default (OpenGL)
cmake ..
# OR EGL (headless GPU)
cmake -DEGL_RENDERING=ON ..
# OR OSMesa (CPU rendering)
cmake -DOSMESA_RENDERING=ON ..

# Build
make

# The compiled library will be at:
# - libMatterSim.so (C++ library)
# - MatterSim.so (Python module)
```

Sources: [CMakeLists.txt:43-77]()

## 3. Docker Deployment

For convenience and environment consistency, the project provides a Docker configuration based on NVIDIA's CUDA image.

### 3.1 Docker Image Overview

```mermaid
graph TB
    subgraph "Docker Image Layers"
        Base["nvidia/cudagl:9.2-devel-ubuntu18.04\n(Base Image)"]
        CUDA["CUDA 9.2 + cuDNN 7.6.4"]
        Deps["System Dependencies\n(OpenCV, jsoncpp, etc.)"]
        Python["Python 3 + Libraries\n(torch, numpy, etc.)"]
        CMAKE["CMake 3.12.2"]
    end

    Base --> CUDA
    CUDA --> Deps
    Deps --> Python
    Python --> CMAKE
    
    subgraph "Runtime Configuration"
        PYTHONPATH["PYTHONPATH=/root/mount/Matterport3DSimulator/build"]
    end
```

Sources: [Dockerfile:1-32]()

### 3.2 Building and Running the Docker Container

```bash
# Build the Docker image
docker build -t matterport3d-simulator .

# Run the container with GPU support
docker run --runtime=nvidia -it --rm \
  -v /path/to/Matterport3DSimulator:/root/mount/Matterport3DSimulator \
  -v /path/to/matterport/data:/root/mount/matterport/data \
  matterport3d-simulator
```

Inside the container, you can build the simulator:

```bash
cd /root/mount/Matterport3DSimulator
mkdir -p build && cd build
# For headless rendering with GPU
cmake -DEGL_RENDERING=ON ..
# OR for CPU rendering
# cmake -DOSMESA_RENDERING=ON ..
make
```

Sources: [Dockerfile:31-32]()

## 4. Rendering Backends

The simulator supports three rendering backends, each suited for different environments:

| Backend | Option Flag | Use Case | Requirements |
|---------|-------------|----------|--------------|
| OpenGL + GLEW | (default) | Desktop development | Display, GPU |
| EGL | `-DEGL_RENDERING=ON` | Headless GPU rendering | NVIDIA GPU, no display needed |
| OSMesa | `-DOSMESA_RENDERING=ON` | CPU-only rendering | No GPU required |

```mermaid
graph TD
    subgraph "Rendering Backend Selection"
        Config["CMakeLists.txt\nConfiguration"]
        
        subgraph "OpenGL (Default)"
            OpenGL["OpenGL Libraries"]
            GLEW["GLEW"]
        end
        
        subgraph "EGL (Headless GPU)"
            EGLBackend["EGL Libraries"]
            Epoxy["libepoxy"]
        end
        
        subgraph "OSMesa (CPU)"
            OSMBackend["OSMesa Libraries"]
        end
    end

    Config -->|"Default"| OpenGL
    Config -->|"EGL_RENDERING=ON"| EGLBackend
    Config -->|"OSMESA_RENDERING=ON"| OSMBackend
    
    OpenGL --- GLEW
    EGLBackend --- Epoxy
```

Sources: [CMakeLists.txt:4-41]()

## 5. Python Integration

The Matterport3D Simulator builds Python bindings using pybind11, allowing you to use the simulator from Python.

### 5.1 Building Python Bindings

Python bindings are built automatically when you run `make`. The build system will:

1. Find your Python installation
2. Locate NumPy headers
3. Build the `MatterSim` Python module

After building, you can import the module in Python:

```python
import sys
sys.path.append('build')  # Add the build directory to the path
import MatterSim

# Initialize the simulator
sim = MatterSim.Simulator()
sim.setCameraResolution(640, 480)
sim.setCameraVFOV(math.radians(60))
sim.setRenderingEnabled(False)  # For headless operation
sim.initialize()
```

Sources: [CMakeLists.txt:57-77](), [tasks/R2R/env.py:1-50]()

## 6. Troubleshooting

### 6.1 Common Build Issues

1. **Missing dependencies**: Ensure all required packages are installed. The Docker file provides a good reference for required dependencies.

2. **Rendering backend issues**:
   - OpenGL issues: Typically related to display or GPU drivers
   - EGL issues: Ensure you have NVIDIA drivers installed
   - OSMesa issues: Verify OSMesa libraries are correctly installed

3. **Python binding issues**:
   - Verify Python 3 and NumPy are installed
   - Check that `PYTHONPATH` includes the build directory

Sources: [CMakeLists.txt:17-41](), [Dockerfile:21-31]()

### 6.2 Docker-Specific Issues

1. **NVIDIA GPU access**: Ensure you're using NVIDIA Container Toolkit (`nvidia-docker2` or `--gpus` flag in newer Docker versions).

2. **Volume mounting**: Proper path mapping is essential for accessing:
   - The source code repository
   - Matterport3D dataset files

3. **Environment variables**: The Docker container sets `PYTHONPATH` to include the build directory:
   ```
   PYTHONPATH=/root/mount/Matterport3DSimulator/build
   ```

Sources: [Dockerfile:31-32]()

## 7. Advanced Configuration

### 7.1 CMake Options

Beyond the rendering backends, other CMake configurations include:

| Option | Purpose | Default |
|--------|---------|---------|
| CMAKE_BUILD_TYPE | Build type (Release/Debug) | Release |
| OpenMP support | Enables parallel processing | Auto-detected |

Sources: [CMakeLists.txt:11-23]()

### 7.2 Documentation Generation

The repository includes a Doxyfile for generating code documentation:

```bash
# Install doxygen
sudo apt-get install doxygen

# Generate documentation
doxygen Doxyfile

# Documentation will be in ./doxygen/html/
```

Sources: [Doxyfile:1-35](), [Doxyfile:61-62]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Doxyfile](Doxyfile)

</details>



## Overview

The Matterport3D Simulator uses CMake as its build system to manage compilation across different platforms and configure various rendering options. This page documents the CMake configuration, build targets, dependencies, and rendering backends. For information about using Docker with the simulator, see [Docker Environment](#5.2).

The build system allows configuring different rendering backends (OpenGL, EGL, OSMesa) and builds the core simulation library, testing tools, and Python bindings.

Sources: [CMakeLists.txt:1-8]()

## Build System Architecture

The following diagram illustrates the high-level architecture of the build system and how it relates to the rest of the Matterport3D Simulator:

```mermaid
graph TD
    subgraph "Build System"
        CMakeConfig["CMake Configuration"] --> BuildTargets["Build Targets"]
        CMakeConfig --> RenderOptions["Rendering Options"]
        CMakeConfig --> Dependencies["Dependencies Management"]
        
        RenderOptions --> OpenGL["OpenGL + GLEW"]
        RenderOptions --> EGL["EGL + Epoxy"]
        RenderOptions --> OSMesa["OSMesa"]
        
        BuildTargets --> MatterSim["MatterSim Library"]
        BuildTargets --> MattersimMain["mattersim_main"]
        BuildTargets --> Tests["tests"]
        BuildTargets --> PythonBindings["MatterSimPython"]
    end
    
    subgraph "Dependencies"
        OpenCV["OpenCV"] --> MatterSim
        JsonCPP["JsonCPP"] --> MatterSim
        RenderBackend["Rendering Backend"] --> MatterSim
        PythonDep["Python 3"] --> PythonBindings
        NumPy["NumPy"] --> PythonBindings
        MatterSim --> PythonBindings
        MatterSim --> MattersimMain
        MatterSim --> Tests
    end
    
    subgraph "Usage"
        MattersimMain --> CPPUsage["C++ Applications"]
        PythonBindings --> PyAPI["Python API"]
        PyAPI --> R2R["Room-to-Room Navigation"]
    end
```

Sources: [CMakeLists.txt:1-77]()

## Build Options

The build system provides several configuration options to customize the compilation process:

### Rendering Backends

The Matterport3D Simulator supports three rendering backends, controlled by CMake options:

| Backend | Option | Description | Default |
|---------|--------|-------------|---------|
| OpenGL | (default) | Standard OpenGL with GLEW for window-based rendering | Yes |
| EGL | `EGL_RENDERING=ON` | Offscreen GPU rendering using EGL | No |
| OSMesa | `OSMESA_RENDERING=ON` | Offscreen CPU rendering using OSMesa | No |

These options are mutually exclusive - enabling one will automatically disable the others.

```mermaid
graph TD
    subgraph "Rendering Backend Selection"
        CMake["cmake .."] --> DefaultRender["Default: OpenGL + GLEW"]
        CMake --> EGLRender["cmake -DEGL_RENDERING=ON .."]
        CMake --> OSMesaRender["cmake -DOSMESA_RENDERING=ON .."]
        
        DefaultRender --> WindowGL["Window-based Rendering<br>OPENGL_LIBRARIES + GLEW"]
        EGLRender --> HeadlessGPU["Headless GPU Rendering<br>OpenGL::OpenGL + OpenGL::EGL + EPOXY"]
        OSMesaRender --> HeadlessCPU["Headless CPU Rendering<br>OSMESA_LIBRARIES"]
        
        WindowGL --> WindowedApp["Applications with GUI"]
        HeadlessGPU --> ServerGPU["Servers with GPUs<br>No Display Required"]
        HeadlessCPU --> ServerCPU["CPU-only Servers<br>No GPU Required"]
    end
```

Sources: [CMakeLists.txt:4-41]()

### Other Build Options

The build system also sets certain defaults and optional features:

- **Build Type**: Release build by default if not specified
- **C++ Standard**: C++11
- **OpenMP**: Used if available for parallel processing
- **Python**: Python 3 with NumPy is required for Python bindings

Sources: [CMakeLists.txt:7-23]()

## Dependencies

The build system automatically detects and links against the following dependencies:

### Required Dependencies

- **OpenCV**: Used for image processing
- **JsonCPP**: Used for parsing JSON configuration files
- **OpenGL/EGL/OSMesa**: Rendering backend (depends on configuration)

### Optional Dependencies

- **OpenMP**: Used for parallel processing if available
- **GLEW**: Required for the default OpenGL backend
- **Epoxy**: Required for the EGL rendering backend

### Python Dependencies

- **Python 3**: Required for building Python bindings
- **NumPy**: Required for efficient array handling in Python
- **pybind11**: Used for creating Python bindings (included as a submodule)

Sources: [CMakeLists.txt:15-68]()

## Build Targets

The build system produces several targets:

### 1. MatterSim Library

The core simulation library is built as a shared library (`libMatterSim.so` on Linux):

```mermaid
graph LR
    subgraph "MatterSim Library Components"
        MatterSimCPP["src/lib/MatterSim.cpp"] --> MatterSim["libMatterSim.so"]
        NavGraphCPP["src/lib/NavGraph.cpp"] --> MatterSim
        BenchmarkCPP["src/lib/Benchmark.cpp"] --> MatterSim
        CBFCPP["src/lib/cbf.cpp"] --> MatterSim
    end
```

Sources: [CMakeLists.txt:43-48]()

### 2. Helper Applications

- **mattersim_main**: A driver executable for the simulator
- **tests**: A test executable for running unit tests

Sources: [CMakeLists.txt:50-55]()

### 3. Python Bindings

The `MatterSimPython` target builds Python bindings for the simulator, which are then renamed to `MatterSim` to be imported in Python code.

Sources: [CMakeLists.txt:72-77]()

## Build Process

### Basic Build Steps

To build the simulator with default options (OpenGL rendering backend):

1. Create a build directory
2. Run CMake from the build directory
3. Build the targets

```bash
mkdir build
cd build
cmake ..
make
```

### Configuring Rendering Backends

To use the EGL rendering backend (for headless GPU rendering):

```bash
cmake -DEGL_RENDERING=ON ..
make
```

To use the OSMesa rendering backend (for CPU-only rendering):

```bash
cmake -DOSMESA_RENDERING=ON ..
make
```

Sources: [CMakeLists.txt:4-41]()

## Documentation Generation

The project includes a Doxygen configuration file that can be used to generate detailed code documentation. The documentation can be generated by running:

```bash
doxygen
```

This will create documentation in the `./doxygen/` directory.

Sources: [Doxyfile:60-61]()

## Build System File Structure

The build system consists of the following key files:

- **CMakeLists.txt**: Main CMake configuration file
- **cmake/Modules/**: Directory containing custom CMake modules
- **.dockerignore**: File indicating which directories to ignore when building Docker images

Sources: [CMakeLists.txt:1-2](), [CMakeLists.txt:8-9](), [.dockerignore:1-3]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [tasks/R2R/env.py](tasks/R2R/env.py)

</details>



This page documents the Docker-based development and deployment environment for the Matterport3D Simulator. Docker is the recommended approach for working with the simulator as it provides a controlled environment with all dependencies pre-configured. For information about the build system itself without Docker, see [Build System](#5.1).

## Purpose and Overview

The Matterport3D Simulator provides a dockerized environment that:

1. Ensures consistent dependencies across different host systems
2. Simplifies GPU configuration for rendering
3. Manages complex library dependencies including CUDA, OpenCV, and rendering backends
4. Facilitates reproducible research by standardizing the environment

## Docker Environment Architecture

The Docker environment for the Matterport3D Simulator is built on NVIDIA's CUDA container with added libraries for rendering and simulator operation.

```mermaid
graph TD
    subgraph "Host System"
        HostGPU["NVIDIA GPU Driver ≥ 396.37"]
        HostDocker["Docker Engine"]
        NVDocker["nvidia-docker2.0"]
        MatterportData["Matterport3D Dataset"]
        SourceCode["Matterport3D Simulator Code"]
    end

    subgraph "Docker Container"
        BaseImage["nvidia/cudagl:9.2-devel-ubuntu18.04"]
        CUDNN["CUDNN 7.6.4.38"]
        RenderLibs["Rendering Libraries 
        (EGL, OSMesa, OpenGL)"]
        DevLibs["Development Libraries
        (CMake, OpenCV, GLM)"]
        PythonEnv["Python 3 Environment"]
        PyDeps["Python Dependencies
        (numpy, torch, etc.)"]
        CMake["CMake 3.12.2"]
        MatterSim["MatterSim Library"]
    end

    HostGPU --> NVDocker
    HostDocker --> NVDocker
    NVDocker --> BaseImage
    BaseImage --> CUDNN
    CUDNN --> RenderLibs
    RenderLibs --> DevLibs
    DevLibs --> PythonEnv
    PythonEnv --> PyDeps
    DevLibs --> CMake
    CMake --> MatterSim
    SourceCode -- "Mounted Volume" --> MatterSim
    MatterportData -- "Mounted Volume" --> MatterSim
```

Sources: [Dockerfile:1-32](), [README.md:52-67]()

## Prerequisites

Before using the Docker environment, ensure your system meets these requirements:

| Requirement | Minimum Version | Purpose |
|-------------|-----------------|---------|
| NVIDIA GPU  | Driver ≥ 396.37 | For GPU rendering |
| Docker      | Recent version  | Container platform |
| nvidia-docker2.0 | Latest     | GPU passthrough to containers |
| Matterport3D Dataset | - | Scan data for simulator |

Sources: [README.md:56-61]()

## Setting Up the Docker Environment

### 1. Cloning the Repository

```
# Make sure to clone with --recursive
git clone --recursive https://github.com/peteanderson80/Matterport3DSimulator.git
cd Matterport3DSimulator
```

If you didn't use `--recursive`, you'll need to initialize the submodules:

```
git submodule update --init --recursive
```

Sources: [README.md:64-75]()

### 2. Dataset Configuration

Set an environment variable pointing to the Matterport3D dataset location:

```
export MATTERPORT_DATA_DIR=<PATH>
```

Where `<PATH>` is the full absolute path to the directory containing the scan directories.

**Note**: If mounting a remote directory via sshfs, use the `-o allow_root` option so the Docker container can access it.

Sources: [README.md:77-86]()

### 3. Building the Docker Image

The Dockerfile defines a development environment based on the NVIDIA CUDA 9.2 image with necessary libraries for rendering and development.

```
docker build -t mattersim:9.2-devel-ubuntu18.04 .
```

This builds the image with tag `mattersim:9.2-devel-ubuntu18.04`.

Sources: [README.md:90-93](), [Dockerfile:1-32]()

## Docker Container Structure

The Docker image is structured as follows:

```mermaid
flowchart TD
    subgraph "Dockerfile Components"
        Base["Base Image: 
        nvidia/cudagl:9.2-devel-ubuntu18.04"]
        CUDNN["CUDNN Installation:
        v7.6.4.38"]
        Libs["System Libraries:
        - libjsoncpp-dev
        - libepoxy-dev
        - libglm-dev
        - libosmesa6/dev
        - libglew-dev
        - libopencv-dev"]
        Python["Python Environment:
        - opencv-python
        - torch/torchvision
        - numpy
        - pandas
        - networkx"]
        CMake["CMake v3.12.2"]
        Paths["Environment Setup:
        PYTHONPATH=/root/mount/Matterport3DSimulator/build"]
    end

    Base --> CUDNN
    CUDNN --> Libs
    Libs --> Python
    Libs --> CMake
    Python --> Paths
    CMake --> Paths
```

Sources: [Dockerfile:5-32]()

## Running the Docker Container

To run the container with GPU support and mounted volumes:

```
nvidia-docker run -it --mount type=bind,source=$MATTERPORT_DATA_DIR,target=/root/mount/Matterport3DSimulator/data/v1/scans --volume `pwd`:/root/mount/Matterport3DSimulator mattersim:9.2-devel-ubuntu18.04
```

This command:
1. Uses `nvidia-docker` to enable GPU access
2. Mounts the Matterport dataset at `/root/mount/Matterport3DSimulator/data/v1/scans`
3. Mounts the current directory (repository) at `/root/mount/Matterport3DSimulator`
4. Starts an interactive session with a terminal

Sources: [README.md:95-98]()

## Building the Simulator Inside Docker

Once inside the container, build the simulator with:

```
cd /root/mount/Matterport3DSimulator
mkdir build && cd build
cmake -DEGL_RENDERING=ON ..
make
cd ../
```

This configures the build with EGL rendering (off-screen GPU rendering), which is recommended for training agents.

Sources: [README.md:100-107]()

## Rendering Options

The simulator supports three rendering backends, configured during the build process:

| Rendering Backend | CMake Configuration | Use Case |
|-------------------|---------------------|----------|
| OpenGL (default) | `cmake ..` | Interactive use (requires X server) |
| EGL | `cmake -DEGL_RENDERING=ON ..` | Off-screen GPU rendering (recommended for training) |
| OSMesa | `cmake -DOSMESA_RENDERING=ON ..` | Off-screen CPU rendering (slower) |

Sources: [README.md:109-116]()

## Dataset Preprocessing

To optimize loading speed and memory usage, preprocess the dataset inside the Docker container:

### Downsizing Skybox Images

```
./scripts/downsize_skybox.py
```

This creates downscaled skybox images named `<PANO_ID>_skybox_small.jpg` in the dataset directories.

### Processing Depth Images (Optional)

If depth outputs are needed:

```
./scripts/depth_to_skybox.py
```

This generates depth skyboxes from the `undistorted_depth_images`.

Sources: [README.md:118-139]()

## Testing the Installation

Run unit tests to verify the simulator works correctly:

```
./build/tests ~Timing
```

To test rendering performance (requires ~50GB of memory):

```
./build/tests Timing
```

Sources: [README.md:142-153]()

## Running the Interactive Demo

For interactive visualization within Docker, share the host's X server:

```
xhost +
nvidia-docker run -it -e DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix --mount type=bind,source=$MATTERPORT_DATA_DIR,target=/root/mount/Matterport3DSimulator/data/v1/scans,readonly --volume `pwd`:/root/mount/Matterport3DSimulator mattersim:9.2-devel-ubuntu18.04
cd /root/mount/Matterport3DSimulator
```

**Note**: If you get a `BadShmSeg` error, add `-e="QT_X11_NO_MITSHM=1"` to the docker command.

Run the interactive Python demo:
```
python3 src/driver/driver.py
```

Or run the C++ demo:
```
build/mattersim_main
```

Sources: [README.md:160-180]()

## Docker for Room-to-Room Navigation Task

The Room-to-Room navigation task uses the Docker environment through the simulator's Python interface. The batch environment simplifies working with multiple agents in parallel.

```mermaid
flowchart TD
    subgraph "Room-to-Room Navigation in Docker"
        EnvBatch["EnvBatch Class"]
        R2RBatch["R2RBatch Class"]
        MatterSim["MatterSim.Simulator()"]
        SimConfig["Simulator Configuration:
        - setRenderingEnabled
        - setDiscretizedViewingAngles
        - setBatchSize
        - setCameraResolution
        - setCameraVFOV
        - initialize"]
        Episodes["Episode Management:
        - newEpisodes
        - getStates
        - makeActions"]
    end

    EnvBatch --> MatterSim
    MatterSim --> SimConfig
    EnvBatch --> Episodes
    R2RBatch --> EnvBatch
```

Sources: [tasks/R2R/env.py:19-102]()

## Common Docker Commands

| Command | Purpose |
|---------|---------|
| `docker ps` | List running containers |
| `docker images` | List available images |
| `docker exec -it <container_id> bash` | Connect to a running container |
| `docker stop <container_id>` | Stop a container |
| `exit` | Exit the Docker container |

## Troubleshooting

### Display Issues
- If X11 forwarding doesn't work, ensure X11 is properly configured with `xhost +`
- For errors like `BadShmSeg`, add `-e="QT_X11_NO_MITSHM=1"` to the docker command

### Memory Issues
- The simulator requires significant memory, especially when loading all environments
- If the container crashes, ensure your host has sufficient RAM (50+ GB recommended for full environment loading)

### CUDA Version Compatibility
- Ensure your NVIDIA driver version is compatible with CUDA 9.2
- Driver version 396.37 or higher is required

Sources: [README.md:56-61](), [README.md:151-153]()

---

# Page: Web Interfaces

# Web Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/.gitignore](web/.gitignore)
- [web/README.md](web/README.md)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)

</details>



The Matterport3D Simulator includes a suite of web-based visualization tools and interfaces that enable viewing navigation trajectories and collecting human annotations. This document provides an overview of these web interfaces, their technical implementation, and usage instructions. For information about the Python integration with the simulator, see [Python Integration](#3).

## Architecture Overview

The web interfaces consist of two main components:
1. **Trajectory Visualization** - For viewing and saving first-person trajectories
2. **Amazon Mechanical Turk (AMT) Interfaces** - For collecting and evaluating navigation instructions

```mermaid
graph TD
    subgraph "Web Interface Components"
        WebApp["Web Applications"]
        ThreeJS["three.js Rendering"]
        TweenJS["tween.js Animation"]
        GulpBuild["Gulp Build System"]
        
        WebApp --> TrajVis["Trajectory Visualization"]
        WebApp --> AMTInt["AMT Interfaces"]
        
        TrajVis --> ThreeJS
        AMTInt --> ThreeJS
        TrajVis --> TweenJS
        AMTInt --> TweenJS
    end
    
    subgraph "Data Sources"
        MP3D["Matterport3D Data"]
        ConnData["Connectivity Graphs"]
        R2RData["R2R Task Data"]
    end
    
    subgraph "Output"
        Vid["Video Export"]
        NavInstr["Navigation Instructions"]
        HumanTraj["Human Trajectories"]
    end
    
    MP3D --> ThreeJS
    ConnData --> WebApp
    R2RData --> TrajVis
    R2RData --> AMTInt
    
    TrajVis --> Vid
    AMTInt --> NavInstr
    AMTInt --> HumanTraj
    
    GulpBuild --> WebApp
```

Sources: [web/README.md:1-8](), [web/package.json:4-5]()

## Technical Implementation

The web interfaces are implemented using:

- **JavaScript** as the primary programming language
- **three.js** - A JavaScript library that abstracts WebGL for 3D rendering
- **tween.js** - A library for smooth animations and transitions
- **Gulp** - A task runner for Node.js used for development workflow and deployment

### Build System

The project uses Gulp to:
1. Spin up a local development server
2. Optimize and minify JavaScript for deployment
3. Process CSS and other assets

```mermaid
flowchart LR
    subgraph "Development Process"
        DevFiles["Source Files\n(JS, HTML, CSS)"]
        GulpTasks["Gulp Tasks"]
        BrowserSync["Browser Sync\nLocal Server"]
        MinifiedOutput["Optimized Output\n(main.min.js)"]
    end
    
    subgraph "Deployment"
        AMTDeployment["AMT HIT Deployment"]
    end
    
    DevFiles --> GulpTasks
    GulpTasks -- "gulp" --> BrowserSync
    GulpTasks -- "gulp build" --> MinifiedOutput
    MinifiedOutput --> AMTDeployment
```

Sources: [web/README.md:7-9](), [web/package.json:15-22]()

## Setup and Configuration

### Prerequisites

- Node.js ≥ 6.0.0
- Matterport data (installed as described in the main README)

### Installation Steps

1. Install Node.js dependencies:
```
npm install
```

2. Set up symlinks to data sources (from the app directory):
```
cd app
ln -s ../../tasks/R2R/data/ R2Rdata
ln -s ../../connectivity connectivity
ln -s ../../data data
```

3. Download the R2R trajectory data:
```
./tasks/R2R/data/download.sh
```

4. Start the development server:
```
gulp
```

Sources: [web/README.md:9-31](), [web/.gitignore:1-5]()

## Trajectory Visualization

The trajectory visualization interface (`trajectory.html`) allows users to view first-person trajectories and download them as videos.

### Key Features

- Loading trajectory files in the leaderboard submission format
- Playback of trajectory visualizations
- Video export (.webm format)
- Configurable camera parameters (width, height, field of view)
- Navigation between different trajectories in the loaded file

```mermaid
sequenceDiagram
    participant User
    participant UI as "Trajectory UI"
    participant Renderer as "three.js Renderer"
    participant FileSystem as "File System"
    
    User->>UI: Select trajectory file
    UI->>FileSystem: Load JSON data
    FileSystem-->>UI: Return trajectory data
    
    User->>UI: Set index and camera params
    User->>UI: Click "Play"
    
    UI->>Renderer: Initialize scene
    UI->>Renderer: Set up camera parameters
    
    loop For each step in trajectory
        UI->>Renderer: Update viewpoint position
        UI->>Renderer: Update camera orientation
        Renderer-->>UI: Render frame
        UI-->>User: Display frame
    end
    
    opt Download Video
        User->>UI: Click "Download video"
        UI->>Renderer: Record frames
        UI->>FileSystem: Create .webm file
        FileSystem-->>User: Download video
    end
```

Sources: [web/README.md:33-41]()

## Amazon Mechanical Turk Interfaces

The AMT interfaces were developed to collect navigation instructions and evaluate human navigation performance.

### Instruction Collection Interface

The `collect-hit.html` interface is used for collecting navigation instructions:

- Shows workers a predefined navigation trajectory
- Workers can only move along the trajectory (flythrough or step-by-step)
- Workers annotate the trajectory with natural language navigation instructions
- Data is loaded from the file `sample_room_paths.json`
- Instructions are collected in a textarea with ID `tag1`

### Navigation Evaluation Interface

The `eval-hit.html` interface is used for benchmarking human performance:

- Positions workers in an environment with a navigation instruction
- Workers can navigate freely in the environment
- Workers submit when they believe they've reached the goal location
- Navigation instructions are loaded from `R2R_test.json`
- Navigation trajectories are recorded as comma-separated tuples of (viewpointID, heading_degrees, elevation_degrees)

```mermaid
graph TD
    subgraph "AMT Data Collection"
        CollectHIT["collect-hit.html"]
        PathData["sample_room_paths.json"]
        Instructions["Navigation Instructions\n(tag1 textarea)"]
        
        PathData --> CollectHIT
        CollectHIT --> Instructions
    end
    
    subgraph "AMT Evaluation"
        EvalHIT["eval-hit.html"]
        TestData["R2R_test.json"]
        Trajectories["Human Trajectories\n(traj hidden input)"]
        
        TestData --> EvalHIT
        EvalHIT --> Trajectories
    end
    
    subgraph "Matterport Data"
        Skyboxes["Skybox Images"]
        ConnGraphs["Connectivity Graphs"]
    end
    
    Skyboxes --> CollectHIT
    Skyboxes --> EvalHIT
    ConnGraphs --> CollectHIT
    ConnGraphs --> EvalHIT
```

Sources: [web/README.md:43-54]()

## Integration with AMT

To integrate these interfaces with Amazon Mechanical Turk for actual data collection:

1. Generate optimized JavaScript with `gulp build`, which creates `main.min.js` in the `dist` directory
2. Host the following files on a public web server:
   - Minified JavaScript files
   - Downsized Matterport skybox images (recommended at 50% or smaller)
   - Connectivity graphs
   - Task-specific data files (`sample_room_paths.json` or `R2R_test.json`)
3. Modify the HTML templates:
   - Update HIT instructions
   - Replace local URLs with publicly hosted asset URLs
   - Replace URL parameters with AMT parameters (e.g., `var ix = ${ix}` instead of `var ix = location.search.split('ix=')[1];`)
4. Create AMT HITs using the modified templates

### Data Collection Flow

```mermaid
flowchart TB
    subgraph "Development"
        DevFiles["HTML/JS Source Files"]
        GulpBuild["gulp build"]
        MinifiedJS["main.min.js (dist/)"]
    end
    
    subgraph "Deployment"
        WebHost["Public Web Server"]
        Assets["Skyboxes, Connectivity\nData Files"]
        ModifiedTemplates["Modified HTML\nTemplates"]
    end
    
    subgraph "AMT Platform"
        AMTBatch["AMT HIT Batch"]
        Workers["AMT Workers"]
        Results["Collected Data\n(Instructions or Trajectories)"]
    end
    
    DevFiles --> GulpBuild
    GulpBuild --> MinifiedJS
    MinifiedJS --> WebHost
    Assets --> WebHost
    WebHost --> ModifiedTemplates
    ModifiedTemplates --> AMTBatch
    AMTBatch --> Workers
    Workers --> Results
```

Sources: [web/README.md:55-67]()

## Technical Details

The web interfaces require specific data folder structure and symlinks to work properly. The interface code expects to find:

- `R2Rdata` directory containing R2R task data
- `connectivity` directory containing JSON connectivity graphs
- `data` directory containing Matterport skybox images

All of these are set up as symlinks during the installation process.

| Interface | Primary Purpose | Input Data | Output Data |
|-----------|----------------|------------|-------------|
| trajectory.html | Trajectory visualization | Trajectory JSON files | .webm videos |
| collect-hit.html | Instruction collection | sample_room_paths.json | Natural language instructions |
| eval-hit.html | Human evaluation | R2R_test.json | Human navigation trajectories |

Sources: [web/README.md:14-19](), [web/.gitignore:3-5]()

---

# Page: Trajectory Visualization

# Trajectory Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/.gitignore](web/.gitignore)
- [web/README.md](web/README.md)
- [web/app/js/Trajectory.js](web/app/js/Trajectory.js)
- [web/app/trajectory.html](web/app/trajectory.html)

</details>



## Purpose and Scope

The Trajectory Visualization system provides a web-based interface for viewing navigation trajectories in the Matterport3D environments. This tool allows users to visualize, play back, and export first-person trajectories generated by navigation agents in the Room-to-Room (R2R) task. For information about the Mechanical Turk interfaces used for data collection, see [Mechanical Turk Interfaces](#6.2).

Sources: [web/README.md:33-41]()

## System Overview

The trajectory visualization tool is a web application that enables researchers to load trajectory files, visualize them in a 3D environment, navigate between viewpoints, and export the visualizations as videos or images. The system uses Three.js for 3D rendering, Tween.js for animations, and integrates with the Matterport3D dataset.

### Architecture Diagram

```mermaid
graph TD
    subgraph "User Interface Components"
        UI["HTML UI Elements<br>(trajectory.html)"] --> EventHandlers["Event Handlers"]
        EventHandlers --> StateManager["State Management"]
    end
    
    subgraph "Data Processing"
        DataLoader["JSON Loader"] --> Parser["Trajectory Parser"]
        Parser --> DataStore["Trajectory & Ground Truth Data"]
    end
    
    subgraph "Rendering Engine"
        RenderCore["Three.js Renderer"] --> Scene["3D Scene"]
        Scene --> Camera["PTZCameraControls"]
        Scene --> SkyboxRenderer["Skybox Rendering"]
        Scene --> ViewpointVis["Viewpoint Visualization"]
    end
    
    subgraph "Export Mechanisms"
        CanvasCapture["Canvas Capture"] --> VideoExport["Video Export (.webm)"]
        CanvasCapture --> ImageExport["Image Export (.png)"]
    end
    
    DataStore --> Scene
    StateManager --> Scene
    Camera --> StateManager
    UserInput["User Inputs"] --> EventHandlers
    EventHandlers --> DataLoader
```

Sources: [web/app/js/Trajectory.js:3-38](), [web/app/trajectory.html:4-64]()

## Data Flow

The trajectory visualization system processes and visualizes navigation trajectory data through a sequence of operations:

```mermaid
flowchart LR
    subgraph "Data Sources"
        TrajectoryJSON["Agent Trajectory JSONs"] --> LoadJSON["loadJson()"]
        R2RData["R2R Dataset JSONs"] --> Initialize["initialize()"]
    end
    
    subgraph "Data Processing"
        LoadJSON --> TrajectoryStore["traj variable"]
        Initialize --> GTStore["gt variable"]
        
        TrajectoryStore --> Draw["draw()"]
        GTStore --> Draw
    end
    
    subgraph "Environment Setup"
        Draw --> LoadConnections["load_connections()"]
        Draw --> SkyboxInit["skybox_init()"]
        
        LoadConnections --> ConnectionStore["connections"]
        LoadConnections --> CylinderFrame["cylinder_frame"]
        SkyboxInit --> Scene["THREE.Scene"]
    end
    
    subgraph "Rendering"
        CylinderFrame --> WorldFrame["world_frame"]
        ConnectionStore --> MoveToFunction["move_to()"]
        Scene --> RenderFunction["render()"]
    end
```

Sources: [web/app/js/Trajectory.js:112-133](), [web/app/js/Trajectory.js:135-152]()

## User Interface Components

The web interface provides various controls for interacting with the trajectory visualization:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| File Selection | Choose trajectory JSON file | `trajFile` input with event listener |
| Index Navigation | Navigate between trajectories | `ix` input and left/right buttons |
| Camera Parameters | Adjust view settings | `width`, `height`, `vfov` inputs |
| Playback Controls | Play/pause trajectory | `play` button and animation functions |
| Export Controls | Save video or image | `download` and `download_image` buttons |
| Viewpoint Toggle | Show/hide adjacent viewpoints | `show-instructions` checkbox |

Sources: [web/app/trajectory.html:14-50]()

## Rendering Pipeline

The rendering system creates a 3D visualization of the navigation environment and trajectory:

```mermaid
graph TD
    subgraph "Scene Initialization"
        SkyboxInit["skybox_init()"] --> Camera["THREE.PerspectiveCamera"]
        Camera --> CameraPose["camera_pose Group"]
        CameraPose --> WorldFrame["world_frame Group"]
        WorldFrame --> CubemapFrame["cubemap_frame Group"]
        CubemapFrame --> MainScene["THREE.Scene"]
    end
    
    subgraph "Environment Loading"
        LoadConnections["load_connections()"] --> ConnectivityData["connections data"]
        ConnectivityData --> Viewpoints["cylinder_frame viewpoints"]
        LoadCubeTexture["loadCubeTexture()"] --> SkyboxImages["skybox images"]
        SkyboxImages --> SceneBackground["scene.background"]
    end
    
    subgraph "Rendering Loop"
        RenderFunction["render()"] --> WebGLRenderer["THREE.WebGLRenderer"]
        WebGLRenderer --> Canvas["skybox canvas"]
        PTZControls["PTZCameraControls"] --> CameraUpdates["camera updates"]
        CameraUpdates --> RenderFunction
    end
    
    Viewpoints --> WorldFrame
    SceneBackground --> MainScene
    MainScene --> RenderFunction
```

Sources: [web/app/js/Trajectory.js:239-280](), [web/app/js/Trajectory.js:466-468]()

### Key Rendering Components

- **Skybox Renderer**: Uses cubemap textures to create a 360° environment view
- **Viewpoint Visualization**: Represents navigation points with 3D cylinders
- **Camera Controls**: Implements pan-tilt-zoom functionality for exploring the environment
- **Animation System**: Uses Tween.js for smooth transitions between viewpoints

Sources: [web/app/js/Trajectory.js:307-312](), [web/app/js/Trajectory.js:289-304]()

## Trajectory Playback

The trajectory playback system provides an animated walkthrough of agent navigation paths:

```mermaid
sequenceDiagram
    participant User
    participant UI as UI Controls
    participant PlaySystem as Play System
    participant ActionSystem as Action System
    participant Renderer as THREE.js Renderer
    
    User->>UI: Click "Play" button
    UI->>PlaySystem: Triggers play()
    PlaySystem->>PlaySystem: Reset position to start
    PlaySystem->>PlaySystem: Set playing = true
    PlaySystem->>ActionSystem: Calls step_forward()
    
    loop For each step in path
        ActionSystem->>ActionSystem: Increment step
        ActionSystem->>ActionSystem: Call take_action(path[step])
        ActionSystem->>Renderer: Animate camera movement
        
        alt Different viewpoint
            ActionSystem->>Renderer: Start texture loading
            ActionSystem->>Renderer: Animate rotation
            ActionSystem->>Renderer: Animate zoom
            ActionSystem->>ActionSystem: Update viewpoint on completion
        else Same viewpoint
            ActionSystem->>ActionSystem: Continue to next step
        end
        
        Renderer->>UI: Update visualization
        ActionSystem->>PlaySystem: Call step_forward() again
    end
    
    PlaySystem->>PlaySystem: Set playing = false when done
    PlaySystem->>UI: Enable controls
```

Sources: [web/app/js/Trajectory.js:196-236](), [web/app/js/Trajectory.js:384-462]()

## Export Functionality

The system provides two methods for exporting visualizations:

1. **Video Export**: Captures the canvas as a video stream during playback
   - Implemented using the MediaRecorder API
   - Saves as WebM format with H.264 codec
   - Includes configurable pauses at start and end

2. **Image Export**: Captures the current canvas view as a static image
   - Creates a PNG image from the canvas
   - Filename includes scan ID, viewpoint ID, heading, and elevation

Sources: [web/app/js/Trajectory.js:156-194]()

## Data Requirements and Setup

To use the trajectory visualization system, you need:

1. **Matterport3D Dataset**: Contains the environment data (skybox images)
2. **Connectivity Data**: JSON files describing the connections between viewpoints
3. **R2R Dataset**: Contains ground truth paths and instructions
4. **Agent Trajectory Files**: JSON files in the leaderboard submission format

The application expects these files to be accessible through specific paths:
- R2R data in `/R2Rdata/`
- Connectivity data in `/connectivity/`
- Matterport3D data in `/data/`

Sources: [web/README.md:14-25]()

## Using the Visualization Tool

### Loading Trajectories

1. Use the "Choose file" button to select a JSON trajectory file
2. The file should follow the leaderboard submission format
3. By default, `val_unseen_shortest_agent.json` is loaded

### Navigating Trajectories

1. Use left/right buttons or enter an index to navigate between trajectories
2. The instruction text and initial viewpoint will update accordingly
3. Use mouse to look around (click and drag) and zoom (scroll wheel)

### Playing and Exporting

1. Click "Play" to animate the trajectory
2. Click "Download video" to save the animation as a WebM video
3. Click "Download image" to save the current view as a PNG image

Sources: [web/README.md:33-41](), [web/app/trajectory.html:14-50]()

## Implementation Details

### Trajectory File Format

The trajectory files should contain an array of JSON objects with:
- `instr_id`: Instruction ID in format `[path_id]_[instruction_index]`
- `trajectory`: Array of viewpoint data as `[viewpoint_id, heading, elevation]` tuples

### Main JavaScript Objects

- `camera`, `scene`, `renderer`: Three.js core objects
- `controls`: PTZCameraControls for user interaction
- `world_frame`, `cylinder_frame`: Three.js Groups for organizing scene elements
- `connections`: Data describing viewpoint connectivity
- `traj`: Loaded trajectory data
- `gt`: Ground truth data from R2R dataset

Sources: [web/app/js/Trajectory.js:13-17]()

## Technical Requirements

The trajectory visualization tool requires:
- A modern web browser with WebGL support
- Firefox 43+ or Chrome 51+ for video download functionality
- Sufficient memory to load 3D environments and textures

Sources: [web/app/trajectory.html:48]()

---

# Page: Mechanical Turk Interfaces

# Mechanical Turk Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web/app/collect-hit.html](web/app/collect-hit.html)
- [web/app/eval-hit.html](web/app/eval-hit.html)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)

</details>



## Purpose and Scope

This document describes the Amazon Mechanical Turk (AMT) interfaces provided in the Matterport3D Simulator for collecting and evaluating natural language navigation instructions in 3D environments. These interfaces are critical components for the Room-to-Room (R2R) navigation task, enabling crowdsourced data collection and validation.

The system consists of two primary interfaces:
1. **Collection Interface** - For gathering natural language navigation instructions from AMT workers
2. **Evaluation Interface** - For validating the quality of collected instructions by having different workers follow them

These web-based interfaces connect to the Matterport3D Simulator and allow workers to interact with 3D environments through panoramic views.

For information about visualizing navigation trajectories outside of AMT, see [Trajectory Visualization](#6.1).

Sources: [web/package.json:3-4]()

## System Architecture

### Mechanical Turk Integration Architecture

```mermaid
graph TD
    subgraph "Amazon Mechanical Turk"
        AMT["AMT Platform"] --> |"Creates HITs"|AMTHITs["HIT Templates"]
        AMTHITs --> |"Displays"|CollectHIT["Collection HIT Interface"]
        AMTHITs --> |"Displays"|EvalHIT["Evaluation HIT Interface"]
    end
    
    subgraph "Matterport3D Simulator Web Interfaces"
        CollectHIT --> |"Uses"|Matt3DJS["Matterport3D.js"]
        EvalHIT --> |"Uses"|Matt3DJS
        Matt3DJS --> |"Renders with"|ThreeJS["Three.js"]
        Matt3DJS --> |"Animates with"|TweenJS["Tween.js"]
    end
    
    subgraph "Data Sources"
        Matt3DJS --> |"Loads"|ConnJSON["Connectivity JSON"]
        Matt3DJS --> |"Loads"|R2RData["R2R Test/Path Data"]
        Matt3DJS --> |"Loads"|SkyboxImg["Skybox Images"]
    end
    
    subgraph "Results"
        CollectHIT --> |"Produces"|Instructions["Navigation Instructions"]
        EvalHIT --> |"Records"|Trajectories["Navigation Trajectories"]
    end
```

Sources: [web/app/collect-hit.html:83-115](), [web/app/eval-hit.html:80-114]()

### Interface Components and Data Flow

```mermaid
graph LR
    subgraph "Collection Interface"
        CollectLoad["Load Path Data"] --> CollectRender["Render Environment"]
        CollectRender --> CollectInteract["User Interaction"]
        CollectInteract --> CollectSubmit["Submit Instructions"]
    end
    
    subgraph "Evaluation Interface"
        EvalLoad["Load Test Data & Instructions"] --> EvalRender["Render Environment"]
        EvalRender --> EvalInteract["User Navigation"]
        EvalInteract --> EvalRecord["Record Trajectory"]
        EvalRecord --> EvalSubmit["Submit Results"]
    end
    
    subgraph "Shared Components"
        skybox_init["skybox_init()"] --> |"Initializes"|ThreeScene["Three.js Scene"]
        load_connections["load_connections()"] --> |"Loads"|Connectivity["Connectivity Data"]
        move_to["move_to()"] --> |"Updates"|ViewPoint["Viewpoint Position"]
        take_action["take_action()"] --> |"Animates"|Movement["Movement Between Viewpoints"]
    end
```

Sources: [web/app/collect-hit.html:130-185](), [web/app/eval-hit.html:130-177]()

## Collection Interface

The Collection Interface allows workers to observe a predefined path through a 3D environment and write natural language instructions for navigation. The interface is implemented in `collect-hit.html`.

### Features and Functionality

- **Path Visualization**: Color-coded markers indicate the navigation path (green for start, red for goal, blue for intermediate points)
- **Interactive Viewing**: Workers can look around at each viewpoint using mouse controls
- **Path Traversal**: Workers can move between viewpoints by clicking on markers
- **Animated Fly-Through**: A play/replay button shows an automated fly-through of the entire path
- **Instruction Input**: A text area where workers enter natural language navigation instructions

### Key Implementation Details

The interface loads path data from a JSON file that defines navigation paths through Matterport3D environments:

```javascript
matt.loadJson('sample_room_paths.json').then(function(data){
  path = data[ix.toString()];
  scan = path['scan'];
  curr_image_id = path['path'][step]
  // ...
});
```

The panoramic views are created using skybox images (cube textures) loaded from the Matterport3D dataset:

```javascript
function cube_urls(scan, image_id) {
  var urlPrefix = "data/v1/scans/" + scan + "/matterport_skybox_images/" + image_id;
  return [ urlPrefix + "_skybox2_sami.jpg", urlPrefix + "_skybox4_sami.jpg",
      urlPrefix + "_skybox0_sami.jpg", urlPrefix + "_skybox5_sami.jpg",
      urlPrefix + "_skybox1_sami.jpg", urlPrefix + "_skybox3_sami.jpg" ];
}
```

The interface prevents workers from submitting newline characters in their instructions, as these would be stripped by AMT:

```javascript
$("#tag1").keypress(function(event) {
  if(event.which == '13') {
    return false;
  }
});
```

Sources: [web/app/collect-hit.html:116-126](), [web/app/collect-hit.html:319-324](), [web/app/collect-hit.html:109-114]()

## Evaluation Interface

The Evaluation Interface presents workers with a starting viewpoint and navigation instructions, and asks them to follow these instructions to reach a goal location. The interface is implemented in `eval-hit.html`.

### Features and Functionality

- **Instruction Display**: Workers are shown the navigation instructions to follow
- **Interactive Viewing**: Workers can look around at each viewpoint using mouse controls
- **Navigation**: Workers can move between viewpoints by clicking on blue cylinders
- **Trajectory Recording**: The interface records the worker's trajectory through the environment
- **Performance-Based Bonuses**: Workers receive a $0.10 bonus if they reach within 3 meters of the goal

### Key Implementation Details

The interface loads test data from the R2R dataset:

```javascript
matt.loadJson('/R2Rdata/R2R_test.json').then(function(data){
  task = data[ix.toString()];
  scan = task['scan'];
  curr_image_id = task['path'][0]
  instructions = task['instructions'][0]
  $('#instr').text(instructions);
  // ...
});
```

The worker's trajectory is recorded as a series of viewpoint IDs and camera orientations:

```javascript
function log_pose() {
  var pose = get_pose_string();
  if (pose !== last_pose) {
    $('#traj').val($('#traj').val()+','+pose);
    last_pose = pose;
  }
}
```

The interface calculates the heading and elevation angles to accurately track the worker's view direction:

```javascript
function get_pose_string(){
  var m = get_camera_pose();
  // calculate heading
  var rot = new THREE.Matrix3();
  rot.setFromMatrix4(m);
  var cam_look = new THREE.Vector3(0,0,1);
  cam_look.applyMatrix3(rot);
  heading = Math.PI/2.0 -Math.atan2(cam_look.y, cam_look.x);
  if (heading < 0) {
    heading += 2.0*Math.PI;
  }
  // calculate elevation
  elevation = -Math.atan2(cam_look.z, Math.sqrt(Math.pow(cam_look.x,2) + Math.pow(cam_look.y,2)))
  return "("+curr_image_id+","+Math.degrees(heading)+","+Math.degrees(elevation)+")";
}
```

Sources: [web/app/eval-hit.html:115-127](), [web/app/eval-hit.html:272-278](), [web/app/eval-hit.html:280-297]()

## Shared Components

Both interfaces share several key components that provide the core functionality for interacting with the Matterport3D environments.

### Camera Controls and 3D Rendering

```mermaid
graph TD
    subgraph "3D Scene Setup"
        skybox_init["skybox_init()"] --> |"Creates"|camera["Three.js Camera"]
        skybox_init --> |"Creates"|scene["Three.js Scene"]
        skybox_init --> |"Initializes"|controls["PTZCameraControls"]
        skybox_init --> |"Sets up"|renderer["WebGL Renderer"]
    end
    
    subgraph "Navigation System"
        load_connections["load_connections()"] --> |"Creates"|cylinder_frame["Cylinder Frame for Viewpoints"]
        load_connections --> |"Builds"|connectivity["Connectivity Graph"]
        move_to["move_to()"] --> |"Updates"|camera_pose["Camera Position"]
        move_to --> |"Updates"|cylinder_visibility["Viewpoint Visibility"]
    end
    
    subgraph "Interaction Handling"
        controls --> |"Triggers"|select["select() Function"]
        select --> |"Calls"|take_action["take_action()"]
        take_action --> |"Animates with"|TWEEN["TWEEN Animations"]
        take_action --> |"Calls"|move_to
    end
```

Sources: [web/app/collect-hit.html:187-235](), [web/app/eval-hit.html:180-235]()

### Key Shared Functions

| Function | Purpose |
|----------|---------|
| `skybox_init()` | Initializes the Three.js scene, camera, and controls |
| `load_connections()` | Loads environment connectivity data and creates navigation points |
| `cube_urls()` | Generates URLs for skybox image textures |
| `move_to()` | Updates the camera position and viewpoint visibility |
| `take_action()` | Animates camera movement between viewpoints |
| `render()` | Renders the 3D scene |

Each viewpoint in the environment is represented by a cylinder in 3D space that serves as a clickable navigation point. The `load_connections()` function creates these cylinders and associates them with the corresponding viewpoint IDs.

Movement between viewpoints is animated using Tween.js, providing a smooth transition that includes camera rotation to face the target viewpoint and a brief zoom effect:

```javascript
var rotate_tween = new TWEEN.Tween({
  x: camera.rotation.x,
  y: camera.rotation.y,
  z: camera.rotation.z})
.to({
  x: camera.rotation.x,
  y: target_y,
  z: 0 }, 2000*Math.abs(rotate))
.easing(TWEEN.Easing.Cubic.InOut)
// ...
var zoom_tween = new TWEEN.Tween({
  vfov: VFOV})
.to({vfov: new_vfov}, 500)
.easing(TWEEN.Easing.Cubic.InOut)
// ...
```

Sources: [web/app/eval-hit.html:373-436](), [web/app/collect-hit.html:373-436]()

## Integration with Amazon Mechanical Turk

The HTML files are designed as templates for Amazon Mechanical Turk HITs. They include standard MTurk interface elements such as instruction panels and form inputs. When a HIT is created, AMT renders the template with specific parameters (such as the path index) and presents it to workers.

### Collection HIT Setup

1. The collection HIT shows a predefined path in a Matterport3D environment
2. Workers write navigation instructions in the provided text area
3. When submitted, the instructions are stored in the MTurk results as the `tag1` field

### Evaluation HIT Setup

1. The evaluation HIT shows a starting point and previously collected instructions
2. Workers navigate through the environment following the instructions
3. Their trajectory is recorded in the hidden `traj` input field
4. The final distance to the goal determines if they receive a bonus

The templates include placeholder variables (e.g., `${ix}`) that are replaced with actual values when the HITs are deployed on MTurk:

```javascript
//var ix = ${ix}   // UNCOMMENT THIS LINE WHEN INTEGRATING WITH AMT
var ix = location.search.split('ix=')[1];   // UNCOMMENT THIS LINE TO RUN UI LOCALLY WITH GULP
```

Sources: [web/app/collect-hit.html:117-118](), [web/app/eval-hit.html:98-99]()

## Development and Testing

The web interfaces can be tested locally using the Gulp development server included in the project. The package.json file includes dependencies for browser-sync, gulp, and other development tools.

To run the interfaces locally:

1. Navigate to the `web` directory
2. Install dependencies with `npm install`
3. Start the development server with `gulp`
4. Access the interfaces at `http://localhost:3000/app/collect-hit.html?ix=0` or `http://localhost:3000/app/eval-hit.html?ix=0`

The local development setup uses URL parameters to simulate the MTurk environment variables.

Sources: [web/package.json:15-27]()

## Summary

The Mechanical Turk Interfaces provide a complete system for collecting and evaluating natural language navigation instructions using crowdsourced workers. They leverage web technologies and 3D visualization to create an immersive and interactive experience for Mechanical Turk workers, allowing them to either create navigation instructions or follow them in realistic 3D environments.

These interfaces are essential for the Room-to-Room (R2R) navigation task, as they enable the creation of a large dataset of human-generated navigation instructions paired with ground-truth paths and evaluation metrics.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/Catch.hpp](include/Catch.hpp)
- [sim_imgs/.gitkeep](sim_imgs/.gitkeep)
- [src/test/main.cpp](src/test/main.cpp)
- [src/test/rendertest_spec.json](src/test/rendertest_spec.json)

</details>



This document provides an overview of the testing infrastructure for the Matterport3D Simulator. It covers how to run tests, the different test categories, and how to extend the test suite.

## Testing Infrastructure

The Matterport3D Simulator uses the Catch2 C++ testing framework. All tests are defined in a single file (`src/test/main.cpp`) and are organized by categories using tags.

**Test Architecture**

```mermaid
graph TD
    subgraph "Testing Framework"
        Catch2["Catch2 Framework<br>include/Catch.hpp"] --> TestMain["Test Runner<br>src/test/main.cpp"]
        TestMain --> TestCategories["Test Categories"]
        TestCategories --> ActionTests["Action Tests<br>[Actions]"]
        TestCategories --> RenderTests["Rendering Tests<br>[Rendering]"]
    end

    subgraph "Simulator Core"
        MatterSim["MatterSim<br>(C++ Library)"] --> Simulator["Simulator Class"]
        Simulator --> NavGraph["Navigation Graph"]
        Simulator --> Renderer["Rendering Pipeline"]
    end

    subgraph "Test Resources"
        RenderSpec["Test Specification<br>rendertest_spec.json"] --> RefImages["Reference Images"]
        ConnectivityJSON["Connectivity JSONs"] --> NavGraph
    end

    ActionTests --> Simulator
    ActionTests --> NavGraph
    RenderTests --> Renderer
    RenderTests --> RenderSpec
```

Sources: [src/test/main.cpp](), [include/Catch.hpp]()

## Running Tests

The test executable is built during the standard build process and placed in the `build` directory. You can run tests with various options:

```bash
# Run all tests
./build/tests

# Run only specific tagged tests
./build/tests [Actions]

# Exclude certain tests
./build/tests exclude:[Rendering]
```

Note that tests tagged with `[Rendering]` require the Matterport3D dataset to be installed. If you don't have the dataset, exclude these tests:

```bash
./build/tests exclude:[Rendering]
```

Sources: [src/test/main.cpp:25-28]()

## Test Categories

### Action Tests

Tests tagged with `[Actions]` verify the motion and navigation capabilities of the simulator:

```mermaid
graph LR
    subgraph "Action Tests [Actions]"
        CM["Continuous Motion<br>TEST_CASE"] --> |"Tests"| makeAction["sim.makeAction()<br>continuous angles"]
        DM["Discrete Motion<br>TEST_CASE"] --> |"Tests"| discAction["sim.makeAction()<br>discrete angles"]
        RC["Robot Relative Coords<br>TEST_CASE"] --> |"Tests"| relCoords["rel_heading/elevation<br>coordinates"]
        NL["Navigable Locations<br>TEST_CASE"] --> |"Tests"| navLoc["navigableLocations<br>viewpoint connections"]
    end
```

These tests verify:

| Test Case | Description |
|-----------|-------------|
| Continuous Motion | Tests that the simulator correctly handles continuous heading and elevation changes |
| Discrete Motion | Tests the simulator with discretized viewing angles |
| Robot Relative Coords | Ensures coordinate calculations relative to the agent are accurate |
| Navigable Locations | Verifies that navigation between viewpoints works according to connectivity data |

Sources: [src/test/main.cpp:47-339]()

### Rendering Tests

Tests tagged with `[Rendering]` verify the rendering pipeline:

```mermaid
graph TD
    subgraph "Rendering Tests [Rendering]"
        RGB["RGB Image Test<br>TEST_CASE"] --> |"Tests"| Render["Image Rendering"]
        Timing["Timing Test<br>TEST_CASE"] --> |"Tests"| Performance["Rendering Performance"]
    end
    
    subgraph "Test Process"
        Init["1. Initialize Simulator"] --> LoadSpec["2. Load Test Specification"]
        LoadSpec --> RenderImage["3. Render Images"]
        RenderImage --> Compare["4. Compare with Reference"]
    end
    
    Render --> Init
    RenderSpec["rendertest_spec.json"] --> LoadSpec
    RefImages["webgl_imgs/*.png"] --> Compare
    SimImages["sim_imgs/*.png"] --> Compare
```

| Test Case | Description |
|-----------|-------------|
| RGB Image | Compares rendered images with reference images to ensure visual accuracy |
| Timing | Measures performance of the rendering system across different environments |

The RGB Image test:
1. Loads test specifications from `rendertest_spec.json`
2. Renders scenes according to specified parameters
3. Compares rendered images with reference images 
4. Saves rendered images to the `sim_imgs` directory for manual inspection

Sources: [src/test/main.cpp:342-435](), [src/test/rendertest_spec.json]()

## Test Structure

Tests are defined using the Catch2 framework's `TEST_CASE` macro. Each test follows this general structure:

```cpp
TEST_CASE("Test name", "[Tag]") {
    // 1. Setup simulator
    Simulator sim;
    sim.setCameraResolution(width, height);
    // Other configuration...

    // 2. Initialize simulator
    REQUIRE_NOTHROW(sim.initialize());

    // 3. Run test operations
    // ...
    
    // 4. Check results
    CHECK(condition);         // Non-fatal assertion
    REQUIRE(critical_condition); // Fatal assertion

    // 5. Cleanup
    REQUIRE_NOTHROW(sim.close());
}
```

Catch2 provides two main assertion types:
- `CHECK`: Continues test execution if the assertion fails
- `REQUIRE`: Stops test execution if the assertion fails

Sources: [src/test/main.cpp:47-85]()

## Adding New Tests

When adding new features to the simulator, you should add corresponding tests:

1. Add test cases to `src/test/main.cpp` using the `TEST_CASE` macro
2. Tag tests appropriately to allow selective running
3. Use `CHECK` for non-fatal assertions and `REQUIRE` for fatal assertions

For rendering tests:
1. Create reference images for expected outputs
2. Add test specifications to `rendertest_spec.json`
3. Tag the test with `[Rendering]` to indicate dataset dependency

Example test case template:

```cpp
TEST_CASE("My new feature", "[MyTag]") {
    // Setup the simulator
    Simulator sim;
    sim.setCameraResolution(200, 100);
    sim.setRenderingEnabled(false);
    REQUIRE_NOTHROW(sim.initialize());
    
    // Test specific functionality
    // ...
    
    // Assert expectations
    CHECK(result == expectedValue);
    
    // Cleanup
    REQUIRE_NOTHROW(sim.close());
}
```

Sources: [src/test/main.cpp]()

---

# Page: C++ Tests

# C++ Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/Catch.hpp](include/Catch.hpp)
- [src/test/main.cpp](src/test/main.cpp)

</details>



This document describes the C++ testing framework and test cases used in the Matterport3D Simulator. These tests validate core simulator functionality including motion, action processing, rendering, and navigation. For information about rendering-specific tests, see [Rendering Tests](#7.2).

## Testing Framework

The Matterport3D Simulator uses the Catch2 framework (version 2.0.1) for C++ tests. Catch2 is a header-only testing framework that simplifies test creation and execution with an expressive syntax.

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        CatchHeader["Catch.hpp"]
        TestRunner["Test Runner\n(main.cpp)"]
        TestCases["Test Cases"]
    end
    
    subgraph "Matterport3D Simulator"
        MatterSim["MatterSim.hpp"]
        SimObj["Simulator Class"]
        NavGraph["Navigation Graph"]
        Rendering["Rendering Pipeline"]
    end
    
    CatchHeader --> TestRunner
    TestRunner --> TestCases
    TestCases --> SimObj
    SimObj --> NavGraph
    SimObj --> Rendering
    MatterSim --> SimObj
```

Sources: [src/test/main.cpp:1-23]()

### Setup and Configuration

The test entry point is configured in `main.cpp` with the macro `CATCH_CONFIG_MAIN`, which instructs Catch2 to generate the `main()` function. The test file includes the following key components:

- Catch2 header inclusion
- Test case definitions using `TEST_CASE` macros
- Assertion macros: `CHECK`, `REQUIRE`, `INFO`, etc.
- Test categorization via tags: `[Actions]` and `[Rendering]`

```mermaid
graph LR
    subgraph "Test Case Structure"
        Setup["1. Setup\nCreate/configure\nsimulator"]
        Execute["2. Execute\nRun simulator\nactions"]
        Assert["3. Assert\nVerify behavior\nwith CHECK/REQUIRE"]
        Cleanup["4. Cleanup\nClose simulator"]
    end
    
    Setup --> Execute --> Assert --> Cleanup
```

Sources: [src/test/main.cpp:1-23](), [src/test/main.cpp:47-86]()

## Test Categories

The C++ tests are organized into two main categories:

### Action Tests

Tests tagged with `[Actions]` validate the simulator's motion and action processing capabilities:

| Test Case | Purpose | Key Validation Points |
|-----------|---------|------------------------|
| Continuous Motion | Tests continuous movement in 3D space | Heading/elevation accuracy, state transitions |
| Discrete Motion | Tests discretized viewing angles | Angle quantization, viewpoint indices |
| Robot Relative Coords | Tests coordinate transformations | Relative positioning, offset calculations |
| Navigable Locations | Tests navigation graph functionality | Viewpoint visibility, connectivity validation |

Sources: [src/test/main.cpp:47-86](), [src/test/main.cpp:89-129](), [src/test/main.cpp:132-193](), [src/test/main.cpp:196-339]()

### Rendering Tests

Tests tagged with `[Rendering]` verify the simulator's rendering functionality:

| Test Case | Purpose | Key Validation Points |
|-----------|---------|------------------------|
| RGB Image | Tests image rendering quality | RGB image comparison with reference images |
| Timing | Tests rendering performance | Processing time measurement across environments |

**Note**: Rendering tests require the dataset to be installed.

Sources: [src/test/main.cpp:342-387](), [src/test/main.cpp:390-435]()

## Test Implementation Details

### Assertion Types

The tests use a variety of assertion types from the Catch2 framework:

```mermaid
graph TD
    subgraph "Catch2 Assertion Types"
        CHECK["CHECK(expression)\nContinues test if failed"]
        REQUIRE["REQUIRE(expression)\nAborts test if failed"]
        REQUIRE_NOTHROW["REQUIRE_NOTHROW(expression)\nVerifies no exceptions thrown"]
        INFO["INFO(context)\nProvides debugging context"]
    end
    
    subgraph "Common Test Assertions"
        StateChecks["State Validation\nCHECK(state->heading == Approx(radians(heading[t])))\nCHECK(state->elevation == Approx(radians(elevation[t])))"]
        DimensionChecks["Dimension Validation\nCHECK(state->rgb.rows == height)\nCHECK(state->rgb.cols == width)"]
        PositionChecks["Position Validation\nREQUIRE(loc->x == Approx(target.x))"]
        ExceptionChecks["Exception Handling\nREQUIRE_NOTHROW(sim.initialize())"]
    end
    
    CHECK --> StateChecks
    CHECK --> DimensionChecks
    REQUIRE --> PositionChecks
    REQUIRE_NOTHROW --> ExceptionChecks
    INFO --> StateChecks
```

Sources: [src/test/main.cpp:47-86](), [src/test/main.cpp:89-129](), [src/test/main.cpp:132-193]()

### Test Execution Flow

The typical execution flow for a simulator test case follows this pattern:

```mermaid
sequenceDiagram
    participant TestCase as "TEST_CASE"
    participant Sim as "Simulator"
    participant State as "SimState"
    participant Assert as "Catch Assertions"
    
    TestCase->>Sim: Create simulator instance
    TestCase->>Sim: setCameraResolution(width, height)
    TestCase->>Sim: setCameraVFOV(radians(angle))
    TestCase->>Sim: setRenderingEnabled(bool)
    TestCase->>Sim: setBatchSize(n)
    TestCase->>Assert: REQUIRE_NOTHROW(sim.initialize())
    
    TestCase->>Sim: newEpisode(scanIds, viewpointIds, headings, elevations)
    
    loop For test steps
        TestCase->>Sim: getState()
        Sim->>State: Return current state
        TestCase->>Assert: CHECK state values
        TestCase->>Sim: makeAction(indices, headings, elevations)
    end
    
    TestCase->>Assert: REQUIRE_NOTHROW(sim.close())
```

Sources: [src/test/main.cpp:47-86](), [src/test/main.cpp:89-129]()

## Running the Tests

### Basic Test Execution

To run all tests:

```bash
./build/tests
```

### Selective Test Execution

To run tests without requiring the dataset (excluding rendering tests):

```bash
./build/tests exclude:[Rendering]
```

To run specific test cases:

```bash
./build/tests "Continuous Motion"
```

Sources: [src/test/main.cpp:25-28]()

## Test Case Details

### Continuous Motion Test

Tests continuous motion with precise heading and elevation changes. Verifies:
- State transitions during movement
- Heading and elevation tracking accuracy
- RGB image dimensions
- ViewpointId consistency

```cpp
// Setup simulator with specified resolution and field of view
// Initialize with multiple environments in batch mode
// Test various heading and elevation changes
// Verify state consistency after each action
```

Sources: [src/test/main.cpp:47-86]()

### Discrete Motion Test

Tests the simulator's discretized viewing angle functionality. Verifies:
- Angle quantization to prespecified discrete values
- Correct viewpoint index updates
- State consistency during discrete motion

Sources: [src/test/main.cpp:89-129]()

### Robot Relative Coordinates Test

Tests the accuracy of relative coordinate calculations. Verifies:
- Robot-relative position calculations (rel_heading, rel_elevation, rel_distance)
- Coordinate transformation accuracy
- Trigonometric offset calculations

Sources: [src/test/main.cpp:132-193]()

### Navigable Locations Test

Tests the navigation graph functionality. Verifies:
- Loading of connectivity graphs
- Visibility calculations for viewpoints
- Inclusion/exclusion of viewpoints based on visibility
- Self-reachability of viewpoints

Sources: [src/test/main.cpp:196-339]()

### RGB Image Test

Tests the rendering quality by comparing against reference images. Verifies:
- RGB image rendering accuracy
- Error measurement between rendered and reference images
- Image dimension correctness

Sources: [src/test/main.cpp:342-387]()

### Timing Test

Tests the rendering performance across multiple environments. Verifies:
- Processing speed with batch execution
- Performance across randomized environments
- Function call timing statistics

Sources: [src/test/main.cpp:390-435]()

## Test Dependencies

The tests have the following dependencies:

- Catch2 testing framework (`Catch.hpp`)
- OpenCV for image processing and comparison
- JSON library for parsing connectivity graphs
- MatterSim library being tested
- Reference images for rendering tests

Sources: [src/test/main.cpp:1-16]()

---

# Page: Rendering Tests

# Rendering Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/Benchmark.hpp](include/Benchmark.hpp)
- [sim_imgs/.gitkeep](sim_imgs/.gitkeep)
- [src/lib/Benchmark.cpp](src/lib/Benchmark.cpp)
- [src/test/rendertest_spec.json](src/test/rendertest_spec.json)

</details>



## Purpose and Scope

This document describes the rendering test system in the Matterport3D Simulator, which verifies the correctness and consistency of the simulator's rendering pipeline across different rendering backends (OpenGL, EGL, OSMesa) and code changes. These tests ensure that visual output remains consistent regardless of the rendering environment or code modifications. For information about C++ unit tests, see [C++ Tests](#7.1).

## Overview of Rendering Tests

The rendering tests in the Matterport3D Simulator work by rendering specific viewpoints in 3D environments and comparing the rendered images against reference images to detect unexpected visual changes.

```mermaid
graph TD
    TS["Test Specification"] --> |"Defines viewpoints"| RT["Rendering Test Runner"]
    RT --> |"Loads scan"| MatterSim["MatterSim Simulator"]
    MatterSim --> |"Sets viewpoint"| RenderScene["Render Scene"]
    RenderScene --> |"Produces"| RenderedImage["Rendered Image"]
    ReferenceImage["Reference Image"] --> |"Compare with"| ImageComp["Image Comparison"]
    RenderedImage --> |"Compare with"| ImageComp
    ImageComp --> |"Reports"| TestResults["Test Results"]
    Timer["Timer Class"] --> |"Measures performance"| RT
```

Sources: [src/test/rendertest_spec.json:1-152](), [include/Benchmark.hpp:1-26]()

## Test Specification Format

The rendering tests are driven by a JSON specification file that defines a collection of viewpoints to render and compare. Each test case specifies a location in a Matterport3D scan and a reference image to compare against.

The test specification is organized as an array of test batches, where each batch contains multiple test cases. This structure allows for parallel testing of different scenes.

### Sample Test Case Structure

```
{
  "scanId": "17DRP5sb8fy",
  "viewpointId": "85c23efeaecd4d43a7dcd5b90137179e",
  "elevation": 0.008557380839564054,
  "heading": 2.551961945320492,
  "reference_image": "17DRP5sb8fy_85c23efeaecd4d43a7dcd5b90137179e_2.551961945320492_0.008557380839564054.png"
}
```

| Field | Description |
|-------|-------------|
| `scanId` | Identifier for the Matterport3D scan to load |
| `viewpointId` | Specific viewpoint within the scan |
| `elevation` | Vertical angle in radians |
| `heading` | Horizontal angle in radians |
| `reference_image` | Filename of the reference image to compare against |

Sources: [src/test/rendertest_spec.json:1-152]()

## Rendering Test Workflow

```mermaid
sequenceDiagram
    participant TestRunner as "Rendering Test Runner"
    participant Simulator as "MatterSim::Simulator"
    participant NavGraph as "MatterSim::NavGraph"
    participant Renderer as "Rendering Backend"
    participant FileSystem as "File System"
    
    TestRunner->>FileSystem: Load rendertest_spec.json
    loop For each test batch
        loop For each test case
            TestRunner->>Simulator: Initialize simulator
            TestRunner->>Simulator: setDatasetPath()
            TestRunner->>Simulator: setCameraResolution()
            TestRunner->>Simulator: setCameraVFOV()
            TestRunner->>Simulator: setRenderingEnabled()
            TestRunner->>Simulator: initialize()
            
            TestRunner->>Simulator: newEpisode(scanId, viewpointId, heading, elevation)
            Simulator->>NavGraph: loadViewpointData()
            NavGraph->>FileSystem: Load skybox textures
            
            TestRunner->>+Timer: Start()
            Simulator->>Renderer: Render scene
            Renderer-->>Simulator: Return rendered RGB image
            TestRunner->>-Timer: Stop()
            
            TestRunner->>FileSystem: Load reference image
            TestRunner->>TestRunner: Compare rendered image with reference
            TestRunner->>TestRunner: Log results and timing
        end
    end
```

Sources: [include/Benchmark.hpp:1-26](), [src/lib/Benchmark.cpp:1-54](), [src/test/rendertest_spec.json:1-152]()

## Performance Benchmarking

The rendering tests use the `Timer` class to measure rendering performance. This helps track the efficiency of the rendering pipeline across different backends and code changes.

```mermaid
classDiagram
    class Timer {
        -bool running_
        -steady_clock::time_point start_
        -steady_clock::duration elapsed_
        +Timer()
        +void Start()
        +void Stop()
        +void Reset()
        +float MilliSeconds()
        +float MicroSeconds()
        +float Seconds()
        +bool running()
    }
```

The `Timer` class provides methods to:
- Start, stop, and reset timing
- Get elapsed time in microseconds, milliseconds, or seconds
- Check if the timer is currently running

Sources: [include/Benchmark.hpp:8-23](), [src/lib/Benchmark.cpp:7-51]()

## Image Storage and Comparison

The rendering tests compare rendered images against reference images to detect visual differences. Reference images are stored in the repository, while newly rendered images are typically stored in the `sim_imgs` directory.

```mermaid
graph LR
    RTS["rendertest_spec.json"] --> |"Defines"| RefImg["Reference Image Path"]
    RTS --> |"Specifies viewpoint"| SimImg["Rendered Test Image"]
    
    RefImg --> |"Load"| Compare["Image Comparison"]
    SimImg --> |"Load"| Compare
    
    Compare --> |"Produces"| Results["Test Results"]
    Compare --> |"May generate"| DiffImg["Difference Visualization"]
    
    RefImg --> |"Stored in"| RefDir["Reference Image Directory"]
    SimImg --> |"Stored in"| SimDir["sim_imgs Directory"]
```

Sources: [src/test/rendertest_spec.json:1-152](), [sim_imgs/.gitkeep:1]()

## Running Rendering Tests

To run the rendering tests, the simulator must first be built with the desired rendering backend. The tests will then render each viewpoint specified in the test specification and compare the output with reference images.

### Test Execution Flow

1. Load the test specification from `rendertest_spec.json`
2. Initialize the simulator with appropriate settings
3. For each test case:
   - Navigate to the specified viewpoint
   - Render the scene
   - Compare with reference image
   - Record timing information
4. Report test results, including:
   - Pass/fail status for each test
   - Visual differences detected
   - Performance metrics

Sources: [src/test/rendertest_spec.json:1-152](), [include/Benchmark.hpp:1-26]()

## Common Use Cases

1. **Regression Testing**: Verify that code changes don't unexpectedly alter rendering output
2. **Backend Validation**: Ensure consistent rendering across OpenGL, EGL, and OSMesa backends
3. **Performance Tracking**: Measure and compare rendering performance over time
4. **Visual Quality Verification**: Confirm that rendered images match expected visual quality

## Troubleshooting

When rendering tests fail, common issues include:

1. **Backend Differences**: Different rendering backends may produce slightly different outputs
2. **Graphics Driver Issues**: Outdated or incompatible graphics drivers can affect rendering
3. **Configuration Problems**: Incorrect configuration of the rendering environment
4. **Reference Image Mismatch**: Reference images may need to be updated after intentional visual changes

To resolve failures, examine the difference between rendered and reference images, check renderer settings, and update reference images when appropriate after verifying visual changes are expected.