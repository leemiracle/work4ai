<!-- source: DeepWiki mcp.deepwiki.com · repo semitable/robotic-warehouse · page 4 Visualization and Rendering · fetched 2026-11-13 -->

# Visualization and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/img/collision1.gif](docs/img/collision1.gif)
- [docs/img/collision2.gif](docs/img/collision2.gif)
- [docs/img/collision3.gif](docs/img/collision3.gif)
- [docs/img/rware-1.png](docs/img/rware-1.png)
- [docs/img/rware.png](docs/img/rware.png)
- [rware/rendering.py](rware/rendering.py)
- [rware/warehouse.py](rware/warehouse.py)

</details>



## Purpose and Scope

This page documents the visualization and rendering system of the RWARE (Robotic Warehouse) environment. It explains how the environment is visually represented, the components responsible for rendering, and how to customize or extend the visualization. The document covers both the real-time rendering for human viewing and the image-based observation systems used for agent training.

For information about the core environment mechanics, see [Core Environment](#3). For information about observation spaces in general, see [Observation Space](#3.5).

## Rendering System Overview

The RWARE environment uses Pyglet, an OpenGL-based library, to render the warehouse environment. The rendering system visualizes the grid, agents, shelves, and goal locations, providing a clear representation of the environment state.

```mermaid
flowchart TD
    subgraph "Environment"
        Warehouse["Warehouse Class"]
        ImageLayers["ImageLayer Enum"]
    end
    
    subgraph "Rendering"
        Viewer["Viewer Class"]
        RenderMethods["Drawing Methods"]
    end
    
    Warehouse -- "creates if needed" --> Viewer
    Warehouse -- "calls with self" --> Viewer
    ImageLayers -- "used by" --> Warehouse
    Viewer -- "contains" --> RenderMethods
    RenderMethods -- "draw_grid()" --> Grid
    RenderMethods -- "draw_shelfs()" --> Shelves
    RenderMethods -- "draw_agents()" --> Agents
    RenderMethods -- "draw_goals()" --> Goals
```

The rendering system consists of a `Viewer` class that is instantiated when the environment's `render()` method is called. The viewer is responsible for creating the display window and drawing the environment components.

Sources: [rware/warehouse.py:948-956](), [rware/rendering.py:87-111]()

## Rendering Components and Process

The rendering system follows a specific process to visualize the environment:

```mermaid
sequenceDiagram
    participant Env as Warehouse Environment
    participant Viewer as Viewer Class
    participant Pyglet as Pyglet/OpenGL
    
    Env->>Env: Check if renderer exists
    Env->>Viewer: Create Viewer if needed
    Env->>Viewer: Call render(self, return_rgb_array)
    Viewer->>Pyglet: Clear window
    Viewer->>Pyglet: Draw grid
    Viewer->>Pyglet: Draw goals
    Viewer->>Pyglet: Draw shelves
    Viewer->>Pyglet: Draw agents
    
    alt return_rgb_array=True
        Viewer->>Pyglet: Get buffer
        Viewer->>Viewer: Convert to numpy array
        Viewer-->>Env: Return numpy array
    else return_rgb_array=False
        Viewer-->>Env: Return isopen status
    end
```

### The Viewer Class

The `Viewer` class is responsible for managing the rendering window and drawing the environment components. It is initialized with the size of the grid world and handles the OpenGL rendering context.

Key methods include:
- `render(env, return_rgb_array)`: Main rendering method that draws all components
- `_draw_grid()`: Draws the grid lines
- `_draw_shelfs(env)`: Draws the shelves in the environment
- `_draw_goals(env)`: Draws the goal positions
- `_draw_agents(env)`: Draws the agents and their directions

Sources: [rware/rendering.py:87-111](), [rware/rendering.py:121-139]()

### Drawing Components

#### Grid

The grid is drawn as a series of horizontal and vertical lines. The grid size is determined by the environment configuration.

Sources: [rware/rendering.py:141-178]()

#### Shelves

Shelves are drawn as colored squares. Requested shelves (those that need to be delivered) are drawn with a different color.

```mermaid
flowchart TD
    Shelf["Shelf"]
    ShelfNormal["Normal Shelf (DARKSLATEBLUE)"]
    ShelfRequested["Requested Shelf (TEAL)"]
    
    Shelf -- "in request_queue?" --> Decision{In Request Queue?}
    Decision -- "Yes" --> ShelfRequested
    Decision -- "No" --> ShelfNormal
```

Sources: [rware/rendering.py:180-209]()

#### Goals

Goals are drawn as colored boxes with a "G" label. These represent the delivery locations where agents need to bring the requested shelves.

Sources: [rware/rendering.py:211-256]()

#### Agents

Agents are drawn as circles with a line indicating their direction. The color of the agent changes depending on whether it is carrying a shelf.

```mermaid
flowchart TD
    Agent["Agent"]
    Circle["Draw Circle"]
    Direction["Draw Direction Line"]
    AgentNormal["Normal Agent (DARKORANGE)"]
    AgentLoaded["Loaded Agent (RED)"]
    
    Agent -- "draw base" --> Circle
    Agent -- "carrying_shelf?" --> Decision{Carrying Shelf?}
    Decision -- "Yes" --> AgentLoaded
    Decision -- "No" --> AgentNormal
    Agent -- "draw direction" --> Direction
```

Sources: [rware/rendering.py:258-333]()

## Image Observations

In addition to the visual rendering for human viewers, the RWARE environment also provides image-based observations that can be used for training agents. These observations are configured through the `observation_type` and `image_observation_layers` parameters.

### Image Observation Types

The environment supports several observation types related to images:
- `ObservationType.IMAGE`: Returns pure image observations
- `ObservationType.IMAGE_DICT`: Returns a dictionary with both image data and feature vectors

### Image Layers

The `ImageLayer` enum defines the possible layers that can be included in image observations:

```mermaid
classDiagram
    class ImageLayer {
        <<enumeration>>
        SHELVES
        REQUESTS
        AGENTS
        AGENT_DIRECTION
        AGENT_LOAD
        GOALS
        ACCESSIBLE
    }
    
    class ObservationType {
        <<enumeration>>
        DICT
        FLATTENED
        IMAGE
        IMAGE_DICT
    }
    
    ObservationType -- ImageLayer : uses for IMAGE types
```

Each layer represents different information about the environment:
- `SHELVES`: Binary layer showing shelf positions
- `REQUESTS`: Binary layer showing requested shelf positions
- `AGENTS`: Binary layer showing agent positions
- `AGENT_DIRECTION`: Shows agent directions as numerical values
- `AGENT_LOAD`: Binary layer showing which agents are carrying shelves
- `GOALS`: Binary layer showing goal/delivery locations
- `ACCESSIBLE`: Binary layer showing accessible cells

Sources: [rware/warehouse.py:59-71](), [rware/warehouse.py:352-396]()

### Image Observation Generation

When image observations are enabled, the environment generates them through the `_make_img_obs` method. This method creates global observation layers and then extracts the portion relevant to each agent's sensor range.

```mermaid
flowchart TD
    MakeObs["_make_obs()"]
    DecideType{"Observation Type?"}
    MakeImg["_make_img_obs()"]
    MakeImgDict["Image Dict Processing"]
    DefaultObs["_get_default_obs()"]
    
    MakeObs --> DecideType
    DecideType -- "IMAGE" --> MakeImg
    DecideType -- "IMAGE_DICT" --> MakeImgDict
    DecideType -- "DICT/FLATTENED" --> DefaultObs
    MakeImgDict --> MakeImg
    MakeImgDict --> FeatureVector["Create Feature Vector"]
```

For directional observations, the image is rotated to match the agent's orientation, providing a more intuitive representation of the agent's perspective.

Sources: [rware/warehouse.py:527-596](), [rware/warehouse.py:722-744]()

## Customization and Extension

### Render Modes

The environment supports two render modes:
- `"human"`: Renders to a window for human viewing
- `"rgb_array"`: Returns an RGB array of the rendered scene

You can set the render mode when creating the environment:

```python
env = gym.make("rware-tiny-2ag-v2", render_mode="human")
```

### Global Image Observations

For obtaining a global view of the environment, the `get_global_image` method can be used. This allows retrieval of specific image layers for the entire environment.

```python
# Get a global image with specific layers
global_image = env.get_global_image(
    image_layers=[ImageLayer.SHELVES, ImageLayer.GOALS],
    recompute=True
)
```

Sources: [rware/warehouse.py:966-983]()

## Integration with Environment

The rendering system is integrated with the environment through the `render` method of the `Warehouse` class. This method creates a `Viewer` instance if one doesn't exist and then calls the viewer's `render` method with the environment as an argument.

```mermaid
classDiagram
    class Warehouse {
        +grid
        +agents
        +shelfs
        +goals
        +renderer
        +render_mode
        +render()
        +close()
    }
    
    class Viewer {
        +window
        +grid_size
        +icon_size
        +render(env, return_rgb_array)
        +close()
        -_draw_grid()
        -_draw_shelfs(env)
        -_draw_goals(env)
        -_draw_agents(env)
    }
    
    Warehouse "1" --> "0..1" Viewer : creates and uses
```

When the environment is closed, the `close` method ensures that the rendering window is also closed.

Sources: [rware/warehouse.py:948-956](), [rware/warehouse.py:958-960]()

## Example Usage

Here's an example of how to use the rendering system in a typical reinforcement learning loop:

```python
import gymnasium as gym

# Create environment with human render mode
env = gym.make("rware-tiny-2ag-v2", render_mode="human")
obs, info = env.reset()

for _ in range(1000):
    actions = [env.action_space.sample()[0] for _ in range(env.n_agents)]
    obs, rewards, done, truncated, info = env.step(actions)
    
    # Render the environment
    env.render()
    
    if done:
        obs, info = env.reset()

env.close()
```

For obtaining image observations, you would create the environment with the appropriate observation type:

```python
from rware.warehouse import ObservationType, ImageLayer

env = gym.make(
    "rware-tiny-2ag-v2",
    observation_type=ObservationType.IMAGE,
    image_observation_layers=[
        ImageLayer.SHELVES,
        ImageLayer.AGENTS,
        ImageLayer.GOALS
    ]
)
```

Sources: [rware/warehouse.py:262-289](), [rware/warehouse.py:352-396]()

---

