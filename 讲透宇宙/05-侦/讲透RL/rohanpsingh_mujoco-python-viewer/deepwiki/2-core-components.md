<!-- source: DeepWiki mcp.deepwiki.com · repo rohanpsingh/mujoco-python-viewer · page 2 Core Components · fetched 2026-12-07 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_viewer/__init__.py](mujoco_viewer/__init__.py)
- [mujoco_viewer/mujoco_viewer.py](mujoco_viewer/mujoco_viewer.py)

</details>



This section provides a detailed examination of the main architectural components that form the foundation of the mujoco-python-viewer system. These components work together to provide real-time visualization, user interaction, and data plotting capabilities for MuJoCo physics simulations.

For specific implementation details of the `MujocoViewer` class methods and properties, see [MujocoViewer Class](#2.1). For information about user input handling and callback systems, see [Input Handling and Callbacks](#2.2). For package organization details, see [Package Structure](#2.3).

## Component Architecture Overview

The mujoco-python-viewer system is built around a central `MujocoViewer` class that coordinates several specialized subsystems. Each component has distinct responsibilities while maintaining tight integration with the MuJoCo physics engine.

### Core Component Relationships

```mermaid
graph TB
    subgraph "MujocoViewer Class"
        A[MujocoViewer] --> A1["vopt: MjvOption"]
        A --> A2["cam: MjvCamera"] 
        A --> A3["scn: MjvScene"]
        A --> A4["ctx: MjrContext"]
        A --> A5["viewport: MjrRect"]
        A --> A6["figs: List[MjvFigure]"]
        A --> A7["_markers: List[dict]"]
        A --> A8["_overlay: dict"]
    end
    
    subgraph "External Dependencies"
        B1["model: MjModel"]
        B2["data: MjData"] 
        B3["window: GLFWwindow"]
    end
    
    subgraph "Configuration System"
        C1["CONFIG_PATH"]
        C2["YAML persistence"]
    end
    
    subgraph "Rendering Pipeline"
        D1["mjv_updateScene()"]
        D2["mjr_render()"]
        D3["mjr_overlay()"]
        D4["mjr_figure()"]
    end
    
    A --> B1
    A --> B2
    A --> B3
    A --> C1
    A1 --> D1
    A3 --> D1
    A3 --> D2
    A4 --> D2
    A6 --> D4
    A8 --> D3
```

Sources: [mujoco_viewer/mujoco_viewer.py:12-136]()

## Core Class Structure

The `MujocoViewer` class inherits from `Callbacks` and serves as the primary interface for all visualization functionality. The class maintains several key data structures that correspond directly to MuJoCo's rendering system.

### MujocoViewer Class Components

```mermaid
classDiagram
    class MujocoViewer {
        +MjModel model
        +MjData data
        +str render_mode
        +bool is_alive
        +Path CONFIG_PATH
        +GLFWwindow window
        +MjvOption vopt
        +MjvCamera cam
        +MjvScene scn
        +MjvPerturb pert
        +MjrContext ctx
        +MjrRect viewport
        +List~MjvFigure~ figs
        +List~dict~ _markers
        +dict _overlay
        +__init__(model, data, mode, title, width, height, hide_menus)
        +render()
        +read_pixels(camid, depth)
        +add_marker(**marker_params)
        +add_line_to_fig(line_name, fig_idx)
        +add_data_to_line(line_name, line_data, fig_idx)
        +apply_perturbations()
        +close()
    }
    
    class Callbacks {
        +_cursor_pos_callback()
        +_mouse_button_callback()
        +_scroll_callback()
        +_key_callback()
    }
    
    MujocoViewer --|> Callbacks
    
    class MjvOption {
        +geomgroup[]
        +frame
    }
    
    class MjvCamera {
        +type
        +fixedcamid
        +trackbodyid
        +lookat[]
        +distance
        +azimuth
        +elevation
    }
    
    class MjvScene {
        +maxgeom
        +ngeom
        +geoms[]
    }
    
    MujocoViewer --> MjvOption
    MujocoViewer --> MjvCamera
    MujocoViewer --> MjvScene
```

Sources: [mujoco_viewer/mujoco_viewer.py:12-22](), [mujoco_viewer/mujoco_viewer.py:70-78]()

## Rendering Pipeline

The rendering system operates through a coordinated sequence of MuJoCo rendering functions, with different behavior depending on the rendering mode (`'window'` or `'offscreen'`).

### Rendering Data Flow

```mermaid
flowchart TB
    A["render() called"] --> B{"render_mode check"}
    B -->|"window"| C["update() function"]
    B -->|"offscreen"| D["read_pixels() only"]
    
    C --> E["_create_overlay()"]
    E --> F["glfw.get_framebuffer_size()"]
    F --> G["mjv_updateScene()"]
    G --> H["Add markers to scene"]
    H --> I["mjr_render()"]
    I --> J["mjr_overlay()"]
    J --> K["mjr_figure()"]
    K --> L["glfw.swap_buffers()"]
    L --> M["glfw.poll_events()"]
    
    D --> N["mjv_updateScene()"]
    N --> O["mjr_render()"]
    O --> P["mjr_readPixels()"]
    P --> Q["Return numpy array"]
    
    subgraph "Scene Update Process"
        G1["model + data"] --> G
        G2["vopt (options)"] --> G
        G3["pert (perturbations)"] --> G
        G4["cam (camera)"] --> G
        G5["scn (scene)"] --> G
    end
    
    subgraph "Marker Processing"
        H1["_markers list"] --> H
        H2["_add_marker_to_scene()"] --> H
        H3["scn.geoms[] modification"] --> H
    end
```

Sources: [mujoco_viewer/mujoco_viewer.py:380-475](), [mujoco_viewer/mujoco_viewer.py:343-378]()

## Scene and Camera Management

The viewer maintains several MuJoCo data structures that control how the 3D scene is rendered and viewed. These components work together to provide flexible camera control and scene visualization.

### Scene Components

| Component | Type | Purpose | Key Properties |
|-----------|------|---------|----------------|
| `vopt` | `MjvOption` | Visualization options | `geomgroup[]`, `frame` |
| `cam` | `MjvCamera` | Camera parameters | `type`, `lookat`, `distance`, `azimuth`, `elevation` |
| `scn` | `MjvScene` | 3D scene geometry | `maxgeom`, `ngeom`, `geoms[]` |
| `pert` | `MjvPerturb` | Force perturbations | Applied via `mjv_applyPerturbPose()` |
| `ctx` | `MjrContext` | Rendering context | Font scale, OpenGL state |
| `viewport` | `MjrRect` | Render target area | `width`, `height`, position |

The camera system supports three modes managed through the `cam.type` property:
- `mjCAMERA_FREE`: User-controlled camera movement
- `mjCAMERA_FIXED`: Fixed camera at `fixedcamid` 
- `mjCAMERA_TRACKING`: Camera tracking body at `trackbodyid`

Sources: [mujoco_viewer/mujoco_viewer.py:70-78](), [mujoco_viewer/mujoco_viewer.py:114-125]()

## Figure and Plotting System

The viewer includes a 2D plotting system built on MuJoCo's `MjvFigure` functionality. Up to three figures can be displayed simultaneously in the right panel of the window.

### Figure Management Structure

```mermaid
graph TB
    A["figs: List[MjvFigure]"] --> B["fig[0]: MjvFigure"]
    A --> C["fig[1]: MjvFigure"] 
    A --> D["fig[2]: MjvFigure"]
    
    B --> B1["linename[]"]
    B --> B2["linedata[]"]
    B --> B3["linepnt[]"]
    
    C --> C1["linename[]"]
    C --> C2["linedata[]"] 
    C --> C3["linepnt[]"]
    
    D --> D1["linename[]"]
    D --> D2["linedata[]"]
    D --> D3["linepnt[]"]
    
    subgraph "Figure Display"
        E["Width: window_width/4"]
        F["Height: window_height/4"]
        G["Position: 3*width/4 + x_offset"]
        H["Stacked vertically"]
    end
    
    B --> E
    C --> F
    D --> G
```

Each figure supports multiple data lines with automatic scrolling display. Lines are identified by string names and data points are stored with automatic X-axis assignment based on time sequence.

Sources: [mujoco_viewer/mujoco_viewer.py:81-90](), [mujoco_viewer/mujoco_viewer.py:137-181](), [mujoco_viewer/mujoco_viewer.py:432-442]()

## Marker System

The marker system allows dynamic addition of visual elements to the scene without modifying the underlying MuJoCo model. Markers are stored as parameter dictionaries and converted to scene geometry during rendering.

### Marker Processing Pipeline

```mermaid
flowchart LR
    A["add_marker(**params)"] --> B["_markers.append()"]
    B --> C["render() loop"]
    C --> D["_add_marker_to_scene()"]
    D --> E["scn.geoms[ngeom]"]
    E --> F["Set geometry properties"]
    F --> G["scn.ngeom += 1"]
    G --> H["mjr_render()"]
    H --> I["Clear _markers"]
```

Supported marker parameters include geometric properties (`type`, `size`, `pos`), visual properties (`rgba`, `specular`, `shininess`), and metadata (`label`, `category`). The system validates parameter types and automatically reshapes array inputs to match MuJoCo's expected formats.

Sources: [mujoco_viewer/mujoco_viewer.py:182-231](), [mujoco_viewer/mujoco_viewer.py:411-413](), [mujoco_viewer/mujoco_viewer.py:470-471]()

## Configuration and State Management

The viewer implements persistent configuration storage using YAML files located at `~/.config/mujoco_viewer/config.yaml`. Camera settings are automatically saved and restored between sessions.

### Configuration Data Flow

The configuration system manages camera state persistence:

| Property | Type | Description |
|----------|------|-------------|
| `type` | `int` | Camera type (free, fixed, tracking) |
| `fixedcamid` | `int` | Fixed camera ID |
| `trackbodyid` | `int` | Tracking target body ID |
| `lookat` | `float[3]` | Camera target position |
| `distance` | `float` | Camera distance from target |
| `azimuth` | `float` | Camera azimuth angle |
| `elevation` | `float` | Camera elevation angle |

The configuration loading process validates camera IDs against model limits (`model.ncam`, `model.nbody`) before applying saved settings.

Sources: [mujoco_viewer/mujoco_viewer.py:34-36](), [mujoco_viewer/mujoco_viewer.py:92-128]()

## Integration Points

The core components integrate with external systems through well-defined interfaces:

- **MuJoCo Physics Engine**: Direct integration through `MjModel` and `MjData` objects
- **GLFW Windowing**: Window creation and event handling via `glfw` module  
- **OpenGL Rendering**: Low-level rendering through MuJoCo's OpenGL wrappers
- **YAML Configuration**: Settings persistence using `yaml.safe_load()` and file I/O

The modular design allows each component to operate independently while maintaining synchronized state through the central `MujocoViewer` instance.

Sources: [mujoco_viewer/mujoco_viewer.py:1-8](), [mujoco_viewer/__init__.py:1-2]()

---

