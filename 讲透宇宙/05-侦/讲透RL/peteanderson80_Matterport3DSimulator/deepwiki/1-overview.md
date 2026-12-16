<!-- source: DeepWiki mcp.deepwiki.com · repo peteanderson80/Matterport3DSimulator · page 1 Overview · fetched 2026-11-13 -->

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

