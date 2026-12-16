<!-- source: DeepWiki mcp.deepwiki.com · repo cjy1992/gym-carla · page 3 Rendering System · fetched 2026-12-07 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_carla/envs/render.py](gym_carla/envs/render.py)

</details>



This document covers the visual rendering and display system used in gym-carla for creating birdeye view observations and providing visual feedback during training. The rendering system consists of two main components: static map rendering (`MapImage`) and dynamic scene rendering (`BirdeyeRender`), which work together to create composite views of the CARLA simulation environment.

For information about the observation space that uses rendered images, see [Observation Space](#2.1). For route planning visualization, see [Route Planning](#3.1).

## Architecture Overview

The rendering system follows a layered architecture where static map elements are pre-rendered once, and dynamic elements (vehicles, pedestrians, waypoints) are rendered on each frame and composited together.

```mermaid
graph TB
    subgraph "CARLA World Data"
        CW["carla.World"]
        CM["carla.Map"] 
        CA["carla.Actors"]
        CT["carla.Transform"]
    end
    
    subgraph "Static Rendering"
        MI["MapImage"]
        DRAW_ROAD["draw_road_map()"]
        WTP["world_to_pixel()"]
        BIG_SURF["big_map_surface"]
    end
    
    subgraph "Dynamic Rendering" 
        BR["BirdeyeRender"]
        SPLIT["_split_actors()"]
        RENDER_ACTORS["render_actors()"]
        RENDER_WAYPOINTS["render_waypoints()"]
    end
    
    subgraph "Surface Management"
        ACTORS_SURF["actors_surface"]
        WAYPOINTS_SURF["waypoints_surface"] 
        RESULT_SURF["result_surface"]
        HERO_SURF["hero_surface"]
    end
    
    subgraph "Output"
        PYGAME_DISPLAY["pygame.display"]
        CLIPPING["clip_surfaces()"]
        ROTATION["rotozoom()"]
    end

    CW --> MI
    CM --> MI
    CW --> BR
    CA --> BR
    CT --> BR
    
    MI --> DRAW_ROAD
    DRAW_ROAD --> WTP
    WTP --> BIG_SURF
    
    BR --> SPLIT
    SPLIT --> RENDER_ACTORS
    BR --> RENDER_WAYPOINTS
    
    RENDER_ACTORS --> ACTORS_SURF
    RENDER_WAYPOINTS --> WAYPOINTS_SURF
    BIG_SURF --> RESULT_SURF
    ACTORS_SURF --> RESULT_SURF
    WAYPOINTS_SURF --> RESULT_SURF
    
    RESULT_SURF --> CLIPPING
    CLIPPING --> HERO_SURF
    HERO_SURF --> ROTATION
    ROTATION --> PYGAME_DISPLAY
```

**Sources**: [gym_carla/envs/render.py:84-607]()

## MapImage - Static Map Rendering

The `MapImage` class handles pre-rendering of static map elements including roads, lanes, lane markings, and traffic signs. This class creates a large surface that contains the entire map and is initialized once per town.

### Key Components

| Component | Function | Description |
|-----------|----------|-------------|
| `__init__()` | Map initialization | Creates map bounds and initializes pygame surface |
| `draw_road_map()` | Road rendering | Renders all static map elements |
| `world_to_pixel()` | Coordinate transform | Converts CARLA world coordinates to pixel coordinates |
| `big_map_surface` | Surface storage | Pygame surface containing the rendered map |

The class automatically calculates map boundaries by analyzing waypoints and applies a margin for complete coverage:

```python
max_x = max(waypoints, key=lambda x: x.transform.location.x).transform.location.x + margin
```

### Rendering Pipeline

The static rendering process follows these steps:

1. **Topology Analysis**: Extract road topology from `carla_map.get_topology()` [gym_carla/envs/render.py:348]()
2. **Lane Rendering**: Draw driving lanes, shoulders, parking, and sidewalks [gym_carla/envs/render.py:269-349]()  
3. **Lane Markings**: Render solid, broken, and complex lane markings [gym_carla/envs/render.py:146-241]()
4. **Traffic Signs**: Add stop signs and yield signs with proper orientation [gym_carla/envs/render.py:243-372]()

**Sources**: [gym_carla/envs/render.py:84-381]()

## BirdeyeRender - Dynamic Scene Rendering

The `BirdeyeRender` class orchestrates real-time rendering of dynamic scene elements and manages the overall rendering pipeline. It maintains multiple pygame surfaces for different scene layers and supports both global and ego-centric viewing modes.

### Core Functionality

```mermaid
flowchart TD
    subgraph "Initialization"
        BR_INIT["BirdeyeRender.__init__()"]
        SET_HERO["set_hero()"]
        WORLD_TICK["world.on_tick()"]
    end
    
    subgraph "Per-Frame Processing"
        TICK["tick()"]
        GET_ACTORS["world.get_actors()"]
        SPLIT_ACTORS["_split_actors()"]
        ACTOR_TRANSFORMS["actors_with_transforms"]
    end
    
    subgraph "Rendering Layers"
        RENDER_ACTORS_FUNC["render_actors()"]
        RENDER_WAYPOINTS_FUNC["render_waypoints()"] 
        RENDER_HIST["_render_hist_actors()"]
    end
    
    subgraph "Surface Composition"
        CLIP_SURFACES["clip_surfaces()"]
        BLIT_SURFACES["Util.blits()"]
        ROTOZOOM["pygame.transform.rotozoom()"]
    end
    
    BR_INIT --> SET_HERO
    SET_HERO --> WORLD_TICK
    WORLD_TICK --> TICK
    
    TICK --> GET_ACTORS
    GET_ACTORS --> SPLIT_ACTORS
    SPLIT_ACTORS --> ACTOR_TRANSFORMS
    
    ACTOR_TRANSFORMS --> RENDER_ACTORS_FUNC
    ACTOR_TRANSFORMS --> RENDER_HIST
    RENDER_ACTORS_FUNC --> RENDER_HIST
    
    RENDER_HIST --> CLIP_SURFACES
    RENDER_WAYPOINTS_FUNC --> CLIP_SURFACES
    CLIP_SURFACES --> BLIT_SURFACES
    BLIT_SURFACES --> ROTOZOOM
```

**Sources**: [gym_carla/envs/render.py:383-607]()

### Actor Rendering System

The system maintains separate polygon histories for vehicles and walkers, rendering them with temporal fade effects:

| Actor Type | Color System | History Length |
|------------|--------------|----------------|
| Hero Vehicle | Red with fade | 10 frames |
| Other Vehicles | Green with fade | 10 frames |  
| Pedestrians | Yellow with fade | 10 frames |

The `_render_hist_actors()` method applies transparency based on frame age: [gym_carla/envs/render.py:473-496]()

```python
color_value = max(0.8 - 0.8/lp*(i+1), 0)
```

**Sources**: [gym_carla/envs/render.py:451-496]()

## Coordinate Transformation System

The rendering system uses a consistent coordinate transformation pipeline to convert between CARLA's world coordinates and pygame pixel coordinates.

### Core Transform Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `world_to_pixel()` | 3D world → 2D pixel | Actor positioning, waypoint display |
| `world_to_pixel_width()` | World distance → pixel width | Line thickness, font sizing |
| `lateral_shift()` | Lane-relative positioning | Lane marking placement |

The transformation accounts for world offset and scaling: [gym_carla/envs/render.py:374-380]()

```python
x = self.scale * self._pixels_per_meter * (location.x - self._world_offset[0])
y = self.scale * self._pixels_per_meter * (location.y - self._world_offset[1])
```

**Sources**: [gym_carla/envs/render.py:374-380](), [gym_carla/envs/render.py:265-267]()

## Rendering Pipeline and Surface Management

The rendering system uses a multi-surface approach for efficient compositing and supports selective rendering based on requirements.

```mermaid
graph LR
    subgraph "Surface Layers"
        MAP_SURF["map_image.surface<br/>(Static Map)"]
        ACTORS_SURF["actors_surface<br/>(Dynamic Actors)"]
        WAYPOINTS_SURF["waypoints_surface<br/>(Planned Route)"]
    end
    
    subgraph "Composition"
        RESULT_SURF["result_surface<br/>(Composite)"]
        HERO_SURF["hero_surface<br/>(Ego View)"]
    end
    
    subgraph "View Modes"
        GLOBAL_VIEW["Global View<br/>(Fixed Camera)"]
        EGO_VIEW["Ego-Centric View<br/>(Following Hero)"]
    end
    
    subgraph "Output Processing"
        CLIPPING_RECT["clipping_rect<br/>(View Bounds)"]
        ROTATION_ANGLE["rotation_angle<br/>(Hero Yaw + 90°)"]
        PYGAME_DISPLAY["pygame.display<br/>(Final Output)"]
    end
    
    MAP_SURF --> RESULT_SURF
    ACTORS_SURF --> RESULT_SURF
    WAYPOINTS_SURF --> RESULT_SURF
    
    RESULT_SURF --> GLOBAL_VIEW
    RESULT_SURF --> HERO_SURF
    HERO_SURF --> EGO_VIEW
    
    GLOBAL_VIEW --> CLIPPING_RECT
    EGO_VIEW --> ROTATION_ANGLE
    CLIPPING_RECT --> PYGAME_DISPLAY
    ROTATION_ANGLE --> PYGAME_DISPLAY
```

### Selective Rendering

The `render()` method supports selective rendering through the `render_types` parameter: [gym_carla/envs/render.py:543-554]()

| Render Type | Surface Included | Use Case |
|-------------|------------------|----------|
| `'roadmap'` | Static map only | Map visualization |
| `'actors'` | Vehicle/pedestrian polygons | Actor tracking |
| `'waypoints'` | Planned route | Path visualization |
| `None` | All surfaces | Complete scene |

**Sources**: [gym_carla/envs/render.py:519-607]()

## Configuration and Integration

The rendering system is configured through the `params` dictionary passed to `BirdeyeRender.__init__()`. Key parameters include:

| Parameter | Type | Purpose | Default Usage |
|-----------|------|---------|---------------|
| `pixels_per_meter` | float | Rendering resolution | Map scaling |
| `screen_size` | tuple | Display dimensions | Surface sizing |
| `pixels_ahead_vehicle` | int | Ego view offset | Camera positioning |

The system integrates with CarlaEnv through actor polygon updates and waypoint information managed by the environment's state tracking.

**Sources**: [gym_carla/envs/render.py:384-430]()

---

