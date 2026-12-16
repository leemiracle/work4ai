<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/HighwayEnv · page 5 Rendering and Visualization · fetched 2026-11-13 -->

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/graphics.py](highway_env/envs/common/graphics.py)
- [highway_env/road/graphics.py](highway_env/road/graphics.py)
- [highway_env/vehicle/graphics.py](highway_env/vehicle/graphics.py)

</details>



This wiki page covers the `pygame`-based rendering pipeline, coordinate transformations, and traffic regulation visualization in `highway-env`. It acts as a high-level overview of the graphics subsystem, connecting environment simulation states to visual outputs.

For deep technical dives into specific modules, see the child pages:
- **[EnvViewer and WorldSurface](#5.1)**
- **[RegulatedRoad and Traffic Rules](#5.2)**

## System Overview

The visualization architecture separates the simulation state from its graphical representation. Key components include a high-level viewer that manages the display loop, a specialized surface for coordinate transformations, and a set of graphics classes that handle the drawing logic for specific entities.

### Visualization Architecture

The following diagram illustrates the relationship between simulation entities and their corresponding code entities in the rendering pipeline.

**Rendering Entity Mapping**
```mermaid
graph TD
    subgraph "Simulation Space"
        AbstractEnv["AbstractEnv"]
        Road["Road"]
        Vehicle["Vehicle"]
        Obs["ObservationType"]
    end

    subgraph "Rendering Space"
        EnvViewer["EnvViewer"]
        WorldSurface["WorldSurface"]
        RoadGraphics["RoadGraphics"]
        VehicleGraphics["VehicleGraphics"]
        ObservationGraphics["ObservationGraphics"]
    end

    AbstractEnv -->|"manages"| EnvViewer
    EnvViewer -->|"owns"| WorldSurface
    Road -->|"drawn by"| RoadGraphics
    Vehicle -->|"drawn by"| VehicleGraphics
    Obs -->|"drawn by"| ObservationGraphics
    RoadGraphics -.->|"uses"| WorldSurface
    VehicleGraphics -.->|"uses"| WorldSurface
```
Sources: [highway_env/envs/common/graphics.py:30-72](), [highway_env/road/graphics.py:21-40](), [highway_env/vehicle/graphics.py:20-39]()

---

## 5.1 EnvViewer and WorldSurface

The `EnvViewer` class in `highway_env/envs/common/graphics.py` acts as the central coordinator for the rendering process [highway_env/envs/common/graphics.py:30-31](). It initializes `pygame`, manages window/offscreen surfaces, handles event forwarding [highway_env/envs/common/graphics.py:124-132](), and runs the main display loop [highway_env/envs/common/graphics.py:133-178](). 

The `WorldSurface` class extends `pygame.Surface` to implement local coordinate mapping between meters and pixels [highway_env/road/graphics.py:21-22](). It provides scaling factors, camera tracking via `move_display_window_to()` [highway_env/road/graphics.py:83-94](), and visibility checks [highway_env/road/graphics.py:70-81](). Rendering helpers such as `LaneGraphics`, `VehicleGraphics` (including `blit_rotate()`), and `ObservationGraphics` draw lanes, rotated vehicle bounding boxes, tires, and sensors onto these surfaces [highway_env/road/graphics.py:127-149](), [highway_env/vehicle/graphics.py:31-182]().

For detailed coverage of offscreen rendering, trajectory overlay, and user controls, see [EnvViewer and WorldSurface](#5.1).

Sources: [highway_env/envs/common/graphics.py:30-179](), [highway_env/road/graphics.py:21-112](), [highway_env/vehicle/graphics.py:20-182]()

---

## 5.2 RegulatedRoad and Traffic Rules

In intersection and regulated environments, traffic rules and right-of-way dynamics are managed by `RegulatedRoad` and associated regulation logic. The visualization system interacts with these components to render traffic states, such as yielding indicators and priority conflicts.

For detailed breakdowns of conflict detection, collision checking via SAT, yielding states, and regulation frequencies, see [RegulatedRoad and Traffic Rules](#5.2).

Sources: [highway_env/envs/common/graphics.py:133-178]()

---

## Rendering Pipeline Flow

During each call to `env.render()`, operations execute in a precise sequence to update the display window or capture frames offscreen:

**Sequence of Rendering Operations**
```mermaid
sequenceDiagram
    participant E as AbstractEnv
    participant V as EnvViewer
    participant S as WorldSurface
    participant RG as RoadGraphics
    participant VG as VehicleGraphics

    E->>V: display()
    V->>S: move_display_window_to(position)
    V->>RG: display(road, surface)
    RG->>S: pos2pix() transforms
    V->>VG: display_traffic(road, surface)
    VG->>S: blit_rotate(vehicle_surface, angle)
    V->>S: pygame.display.flip()
```
Sources: [highway_env/envs/common/graphics.py:133-178](), [highway_env/road/graphics.py:51-59](), [highway_env/vehicle/graphics.py:149-182]()

## Coordinate Systems

| System | Units | Origin | Description |
| :--- | :--- | :--- | :--- |
| **World Space** | Meters (m) | Defined by `RoadNetwork` | Used for simulation physics, kinematics, and trajectory planning. |
| **Surface Space** | Pixels (px) | Top-left of `WorldSurface` | Scaled and translated world coordinates mapped via `WorldSurface`. |
| **Screen Space** | Pixels (px) | Top-left of Window | The actual `pygame` display window. |

Conversions between World and Surface coordinates are governed by `scaling` (pixels per meter) and `centering_position` properties [highway_env/road/graphics.py:29-40]().

Sources: [highway_env/road/graphics.py:21-69](), [highway_env/envs/common/graphics.py:36-68]()

---

