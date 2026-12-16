# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the `mujoco-python-viewer` project, explaining its purpose as an interactive visualization tool for MuJoCo physics simulations and outlining its core architectural components. This overview covers the project's capabilities, dependencies, and basic usage patterns.

For detailed installation instructions, see [Installation and Quick Start](#1.1). For comprehensive API documentation, see [API Reference](#4). For practical usage examples, see [Usage Guide](#3).

## What is mujoco-python-viewer

The `mujoco-python-viewer` is an interactive renderer designed to work with the official Python bindings for MuJoCo physics engine. It provides a lightweight, easy-to-use visualization interface for MuJoCo simulations with both windowed and offscreen rendering capabilities.

**Key Capabilities:**
- Interactive 3D visualization of MuJoCo models and simulations
- Real-time rendering with user input controls (keyboard and mouse)
- Offscreen rendering for headless environments and image generation
- Force and torque application through mouse interactions
- Customizable camera controls and viewing modes
- Data plotting and marker visualization
- Configuration persistence through YAML files

Sources: [README.md:1-78](), [setup.py:20-21]()

## System Architecture

The following diagram shows the core architectural components and their relationships to actual code entities:

### Core System Components

```mermaid
graph TB
    subgraph "mujoco_viewer Package"
        MujocoViewer["MujocoViewer class<br/>(main interface)"]
        MujocoViewer --> render["render() method"]
        MujocoViewer --> read_pixels["read_pixels() method"]
        MujocoViewer --> is_alive["is_alive property"]
        MujocoViewer --> close["close() method"]
    end
    
    subgraph "MuJoCo Integration"
        MjModel["mujoco.MjModel"]
        MjData["mujoco.MjData"]
        mj_step["mujoco.mj_step()"]
        mj_forward["mujoco.mj_forward()"]
    end
    
    subgraph "External Dependencies"
        GLFW["glfw >= 2.5.0<br/>(windowing)"]
        ImageIO["imageio<br/>(image processing)"]
        PyYAML["pyyaml<br/>(configuration)"]
        MuJoCo_Core["mujoco >= 2.1.5<br/>(physics engine)"]
    end
    
    MujocoViewer --> MjModel
    MujocoViewer --> MjData
    MujocoViewer --> GLFW
    MujocoViewer --> ImageIO
    MujocoViewer --> PyYAML
    MjModel --> MuJoCo_Core
    MjData --> MuJoCo_Core
    mj_step --> MuJoCo_Core
    mj_forward --> MuJoCo_Core
```

Sources: [README.md:24-43](), [README.md:60-70](), [setup.py:7-12]()

## Core Usage Workflow

This diagram illustrates the typical workflow and method calls for using the viewer:

### Standard Simulation Loop

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant MuJoCo as "mujoco module"
    participant Viewer as "MujocoViewer instance"
    participant System as "GLFW/OpenGL"
    
    User->>MuJoCo: "MjModel.from_xml_path('model.xml')"
    MuJoCo-->>User: "model object"
    User->>MuJoCo: "MjData(model)"
    MuJoCo-->>User: "data object"
    
    User->>Viewer: "MujocoViewer(model, data)"
    Viewer->>System: "Initialize window/context"
    
    loop "Simulation Loop"
        User->>Viewer: "viewer.is_alive"
        Viewer-->>User: "True/False"
        User->>MuJoCo: "mj_step(model, data)"
        User->>Viewer: "viewer.render()"
        Viewer->>System: "Render frame"
        System->>Viewer: "Process input events"
    end
    
    User->>Viewer: "viewer.close()"
    Viewer->>System: "Cleanup resources"
```

Sources: [README.md:23-43]()

## Rendering Modes

The viewer supports two primary rendering modes:

| Mode | Usage | Key Methods | Use Cases |
|------|-------|-------------|-----------|
| **Windowed** | `MujocoViewer(model, data)` | `render()`, `is_alive`, `close()` | Interactive development, debugging, demonstrations |
| **Offscreen** | `MujocoViewer(model, data, 'offscreen')` | `read_pixels()`, `mj_forward()` | Headless environments, batch processing, image generation |

Sources: [README.md:22-43](), [README.md:58-70]()

## Dependencies and Requirements

The project has the following core dependencies as defined in [setup.py:7-12]():

- **mujoco >= 2.1.5**: Core physics engine with official Python bindings
- **glfw >= 2.5.0**: Cross-platform windowing and input handling
- **imageio**: Image input/output operations
- **pyyaml**: Configuration file parsing and persistence
- **Python >= 3.6**: Minimum Python version requirement

## Key Features Summary

**Interactive Controls:**
- Mouse-based camera manipulation (rotation, panning, zooming)
- Keyboard shortcuts for simulation control, visualization toggles
- Force and torque application via mouse interactions (with `Ctrl` + double-click)

**Visualization Capabilities:**
- Real-time 3D model rendering with lighting and shadows
- Contact force visualization
- Joint and constraint visualization  
- Custom marker and figure plotting systems
- Configurable camera presets and view modes

**Customization Options:**
- Window title, width, and height configuration
- Menu visibility controls (`hide_menus` parameter)
- Camera settings persistence through YAML configuration
- Overlay menu system with help display (`H` key or `Alt` hold)

For detailed information about specific components, see [Core Components](#2). For hands-on usage instructions, see [Usage Guide](#3).

Sources: [README.md:47-55](), [README.md:72-78]()

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/sample.py](examples/sample.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page covers installing mujoco-python-viewer and running your first MuJoCo visualization. It includes installation methods, dependencies, and basic usage examples to get you rendering physics simulations quickly. For detailed API documentation see [MujocoViewer API](#4.1), and for advanced features like markers, plotting, and customization see [Advanced Features](#3.2).

## Prerequisites and Dependencies

The mujoco-python-viewer requires Python 3.6 or higher and depends on several key packages for physics simulation and OpenGL rendering:

| Package | Version | Purpose |
|---------|---------|---------|
| `mujoco` | >= 2.1.5 | Physics simulation engine |
| `glfw` | >= 2.5.0 | Cross-platform windowing and input |
| `imageio` | Latest | Image I/O for screenshots and offscreen rendering |
| `pyyaml` | Latest | Configuration file parsing |

**Installation Flow**
```mermaid
graph TD
    A["User System"] --> B["Check Python >= 3.6"]
    B --> C["Choose Installation Method"]
    C --> D["PyPI Installation"]
    C --> E["Development Installation"]
    
    D --> F["pip install mujoco-python-viewer"]
    F --> G["Auto-install Dependencies"]
    
    E --> H["git clone repository"]
    H --> I["pip install -e ."]
    I --> G
    
    G --> J["mujoco >= 2.1.5"]
    G --> K["glfw >= 2.5.0"] 
    G --> L["imageio"]
    G --> M["pyyaml"]
    
    J --> N["Ready to Use"]
    K --> N
    L --> N
    M --> N
```

Sources: [setup.py:7-12](), [README.md:10-19]()

## Installation Methods

### Install from PyPI

The simplest installation method uses pip to install the published package:

```bash
pip install mujoco-python-viewer
```

This automatically installs all required dependencies and makes the `mujoco_viewer` package available for import.

### Install from Source

For development or to get the latest features, install directly from the GitHub repository:

```bash
git clone https://github.com/rohanpsingh/mujoco-python-viewer
cd mujoco-python-viewer
pip install -e .
```

The `-e` flag creates an editable installation, allowing you to modify the source code and see changes immediately.

Sources: [README.md:11-19]()

## Quick Start Examples

### Basic Window Rendering

The most common use case is interactive visualization with a window display. Here's the minimal example:

```python
import mujoco
import mujoco_viewer

# Load MuJoCo model and create data
model = mujoco.MjModel.from_xml_path('humanoid.xml')
data = mujoco.MjData(model)

# Create the viewer object
viewer = mujoco_viewer.MujocoViewer(model, data)

# Simulation loop
for _ in range(10000):
    if viewer.is_alive:
        mujoco.mj_step(model, data)
        viewer.render()
    else:
        break

# Clean up
viewer.close()
```

**Basic Usage Flow**
```mermaid
sequenceDiagram
    participant U as "User Code"
    participant MJ as "mujoco"
    participant MV as "MujocoViewer"
    participant GLFW as "GLFW Window"
    
    U->>MJ: "MjModel.from_xml_path()"
    U->>MJ: "MjData(model)"
    U->>MV: "MujocoViewer(model, data)"
    MV->>GLFW: "Create window & OpenGL context"
    MV->>MV: "Initialize rendering pipeline"
    
    loop "Simulation Loop"
        U->>U: "Check viewer.is_alive"
        U->>MJ: "mj_step(model, data)"
        U->>MV: "render()"
        MV->>GLFW: "Update display"
        GLFW->>MV: "Process input events"
    end
    
    U->>MV: "close()"
    MV->>GLFW: "Destroy window"
```

The `viewer.is_alive` property returns `False` when the user closes the window (typically by pressing `ESC`), allowing for clean loop termination.

Sources: [README.md:23-43](), [examples/sample.py:1-8]()

### Offscreen Rendering

For headless environments or image generation, use offscreen rendering mode:

```python
import mujoco
import mujoco_viewer

# Load model and data
model = mujoco.MjModel.from_xml_path('humanoid.xml')
data = mujoco.MjData(model)

# Create offscreen viewer
viewer = mujoco_viewer.MujocoViewer(model, data, 'offscreen')

# Update simulation state
mujoco.mj_forward(model, data)

# Render and capture image
img = viewer.read_pixels(camid=2)
# img is now a numpy array containing the rendered image
```

**Offscreen Rendering Components**
```mermaid
graph LR
    A["MujocoViewer('offscreen')"] --> B["OpenGL Context"]
    B --> C["Framebuffer"]
    C --> D["Depth Buffer"]
    C --> E["Color Buffer"]
    
    F["mj_forward()"] --> G["Update mjData"]
    G --> A
    A --> H["read_pixels()"]
    H --> E
    E --> I["numpy.ndarray"]
    
    J["Camera ID"] --> H
    K["Width/Height"] --> H
```

The `camid` parameter specifies which camera view to render from. If not specified, it uses the current camera.

Sources: [README.md:58-70]()

## Basic Configuration Options

The `MujocoViewer` constructor accepts several optional parameters for customization:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `title` | `str` | `"mujoco-python-viewer"` | Window title |
| `width` | `int` | Full screen width | Window width in pixels |
| `height` | `int` | Full screen height | Window height in pixels |
| `hide_menus` | `bool` | `False` | Hide overlay menus |

Example with custom parameters:
```python
viewer = mujoco_viewer.MujocoViewer(
    model, data, 
    title='My Simulation',
    width=800, 
    height=600,
    hide_menus=True
)
```

Sources: [README.md:72-77]()

## Interactive Controls Overview

Once the viewer is running, you can interact with the simulation using keyboard and mouse controls:

- **ESC**: Quit the application
- **H** or **Alt**: Show/hide help overlay with all key bindings
- **Space**: Pause/resume simulation
- **Mouse**: Camera control (rotate, pan, zoom)
- **Ctrl + Mouse**: Apply forces and torques to objects

For complete control reference, see [Input Controls Reference](#4.2).

Sources: [README.md:53-54]()

## Next Steps

After completing this quick start:

1. **Learn the full API**: See [MujocoViewer API](#4.1) for all available methods and properties
2. **Explore advanced features**: Check [Advanced Features](#3.2) for markers, plotting, and customization
3. **View complete examples**: See [Model Examples](#3.3) for different types of MuJoCo models
4. **Set up development**: For contributing, see [Project Setup](#5.1)

The [examples/sample.py:1-46]() file demonstrates additional features like data plotting and figure customization that build on these basics.

Sources: [README.md:46](), [examples/sample.py:10-29]()

---

# Page: Core Components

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

# Page: MujocoViewer Class

# MujocoViewer Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_viewer/mujoco_viewer.py](mujoco_viewer/mujoco_viewer.py)

</details>



This document provides comprehensive documentation of the `MujocoViewer` class, which serves as the core visualization component of the mujoco-python-viewer package. The class is responsible for creating interactive or offscreen rendering windows, managing MuJoCo scene objects, handling user input, and providing visualization features such as markers, plotting, and overlays.

For information about input handling and user interactions, see [Input Handling and Callbacks](#2.2). For practical usage examples, see [Basic Visualization](#3.1) and [Advanced Features](#3.2).

## Overview and Purpose

The `MujocoViewer` class [mujoco_viewer/mujoco_viewer.py:12]() is the primary interface for visualizing MuJoCo physics simulations. It inherits from the `Callbacks` class to provide input handling capabilities and supports both interactive window-based rendering and offscreen pixel buffer rendering.

```mermaid
classDiagram
    class Callbacks {
        +hide_menus
        +_gui_lock
        +_paused
        +_render_every_frame
        +_time_per_render
        +_cursor_pos_callback()
        +_mouse_button_callback()
        +_scroll_callback()
        +_key_callback()
    }
    
    class MujocoViewer {
        +model: mujoco.MjModel
        +data: mujoco.MjData
        +render_mode: str
        +window: GLFWwindow
        +vopt: mujoco.MjvOption
        +cam: mujoco.MjvCamera
        +scn: mujoco.MjvScene
        +ctx: mujoco.MjrContext
        +figs: List[mujoco.MjvFigure]
        +__init__(model, data, mode, title, width, height, hide_menus)
        +render()
        +read_pixels(camid, depth)
        +add_marker(**marker_params)
        +add_line_to_fig(line_name, fig_idx)
        +add_data_to_line(line_name, line_data, fig_idx)
        +close()
    }
    
    Callbacks <|-- MujocoViewer
```

Sources: [mujoco_viewer/mujoco_viewer.py:12-22](), [mujoco_viewer/mujoco_viewer.py:7]()

## Initialization and Configuration

### Constructor Parameters

The `MujocoViewer` constructor [mujoco_viewer/mujoco_viewer.py:13-21]() accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `mujoco.MjModel` | Required | MuJoCo model object |
| `data` | `mujoco.MjData` | Required | MuJoCo data object |
| `mode` | `str` | `'window'` | Rendering mode: `'window'` or `'offscreen'` |
| `title` | `str` | `"mujoco-python-viewer"` | Window title |
| `width` | `int` | `None` | Window width (auto-detected if None) |
| `height` | `int` | `None` | Window height (auto-detected if None) |
| `hide_menus` | `bool` | `False` | Hide overlay menus |

### Initialization Flow

```mermaid
flowchart TD
    A["__init__()"] --> B["Validate render_mode"]
    B --> C["Initialize GLFW"]
    C --> D["Get screen dimensions"]
    D --> E{"mode == 'offscreen'?"}
    E -->|Yes| F["Set GLFW_VISIBLE=0"]
    E -->|No| G["Keep window visible"]
    F --> H["Create GLFW window"]
    G --> H
    H --> I["Make context current"]
    I --> J{"mode == 'window'?"}
    J -->|Yes| K["Install input callbacks"]
    J -->|No| L["Skip callbacks"]
    K --> M["Create MuJoCo objects"]
    L --> M
    M --> N["Initialize figures"]
    N --> O["Load camera config"]
    O --> P["Set viewport"]
    P --> Q["Initialize overlays & markers"]
```

Sources: [mujoco_viewer/mujoco_viewer.py:13-136]()

### Configuration Management

The viewer automatically manages camera configuration persistence using a YAML file stored at `~/.config/mujoco_viewer/config.yaml` [mujoco_viewer/mujoco_viewer.py:34-35](). The configuration includes:

- Camera type (`mjtCamera.mjCAMERA_FREE`, `mjCAMERA_FIXED`, or `mjCAMERA_TRACKING`)
- Fixed camera ID and tracking body ID
- Camera position parameters (lookat, distance, azimuth, elevation)

Sources: [mujoco_viewer/mujoco_viewer.py:92-128]()

## Rendering Modes

The `MujocoViewer` supports two distinct rendering modes that affect its behavior and available methods:

### Window Mode

Window mode [mujoco_viewer/mujoco_viewer.py:27]() creates an interactive GLFW window with full input handling capabilities. Key characteristics:

- Interactive user input via keyboard and mouse
- Real-time rendering with `render()` method
- Overlay menus and information displays
- Camera controls and simulation controls

### Offscreen Mode

Offscreen mode [mujoco_viewer/mujoco_viewer.py:46-47]() creates a hidden window for headless rendering. Key characteristics:

- No user input handling
- Pixel buffer access via `read_pixels()` method
- Suitable for automated screenshot generation
- No overlay displays

```mermaid
flowchart LR
    subgraph WindowMode["Window Mode"]
        A["GLFW Visible Window"] --> B["Input Callbacks"]
        B --> C["render() method"]
        C --> D["Interactive Display"]
    end
    
    subgraph OffscreenMode["Offscreen Mode"]
        E["GLFW Hidden Window"] --> F["No Callbacks"]
        F --> G["read_pixels() method"]
        G --> H["Pixel Buffer"]
    end
    
    I["mode parameter"] --> WindowMode
    I --> OffscreenMode
```

Sources: [mujoco_viewer/mujoco_viewer.py:27-29](), [mujoco_viewer/mujoco_viewer.py:46-47](), [mujoco_viewer/mujoco_viewer.py:57-68]()

## Core MuJoCo Objects

The `MujocoViewer` manages several core MuJoCo objects that handle different aspects of the rendering pipeline:

```mermaid
graph TB
    subgraph "Input Objects"
        A["model: MjModel"]
        B["data: MjData"]
    end
    
    subgraph "Rendering Objects"
        C["vopt: MjvOption"]
        D["cam: MjvCamera"]
        E["scn: MjvScene"]
        F["ctx: MjrContext"]
        G["pert: MjvPerturb"]
    end
    
    subgraph "UI Objects"
        H["figs: List[MjvFigure]"]
        I["viewport: MjrRect"]
        J["_overlay: dict"]
        K["_markers: list"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> I
    H --> F
    J --> F
    K --> E
```

### Object Initialization Details

| Object | Type | Purpose | Initialization |
|--------|------|---------|----------------|
| `vopt` | `MjvOption` | Visualization options | [Line 71]() |
| `cam` | `MjvCamera` | Camera configuration | [Line 72]() |
| `scn` | `MjvScene` | Scene geometry (maxgeom=10000) | [Line 73]() |
| `pert` | `MjvPerturb` | Force perturbations | [Line 74]() |
| `ctx` | `MjrContext` | Rendering context | [Line 76-77]() |
| `figs` | `List[MjvFigure]` | 2D plotting figures (max 3) | [Line 82-90]() |

Sources: [mujoco_viewer/mujoco_viewer.py:70-91]()

## Key Methods

### Rendering Methods

#### `render()`
Primary rendering method for window mode [mujoco_viewer/mujoco_viewer.py:380]():
- Validates window mode and window state
- Updates scene with current simulation data
- Renders overlays and markers
- Handles figure plotting
- Manages frame timing and pausing

#### `read_pixels(camid=None, depth=False)`
Pixel buffer access for offscreen mode [mujoco_viewer/mujoco_viewer.py:343]():
- Returns RGB or RGB+depth pixel arrays
- Supports camera selection via `camid` parameter
- Returns flipped images (correcting OpenGL coordinate system)

```mermaid
flowchart TD
    A["render()"] --> B{"render_mode == 'window'?"}
    B -->|Yes| C["Check window alive"]
    B -->|No| D["Raise NotImplementedError"]
    C --> E["Update scene"]
    E --> F["Add markers"]
    F --> G["Render scene"]
    G --> H["Render overlays"]
    H --> I["Handle figures"]
    I --> J["Swap buffers"]
    
    K["read_pixels()"] --> L{"render_mode == 'offscreen'?"}
    L -->|Yes| M["Set camera if specified"]
    L -->|No| N["Raise NotImplementedError"]
    M --> O["Update scene"]
    O --> P["Render scene"]
    P --> Q["Read pixel buffer"]
    Q --> R["Return flipped image"]
```

Sources: [mujoco_viewer/mujoco_viewer.py:380-478](), [mujoco_viewer/mujoco_viewer.py:343-378]()

### Visualization Methods

#### `add_marker(**marker_params)`
Adds temporary markers to the scene [mujoco_viewer/mujoco_viewer.py:182-183]():
- Markers are cleared after each render cycle
- Supports all `mjtGeom` attributes as parameters
- Validated and added to scene during rendering

#### `add_line_to_fig(line_name, fig_idx=0)` 
Creates a new plot line [mujoco_viewer/mujoco_viewer.py:137]():
- Validates unique line names within each figure
- Initializes X-axis data automatically
- Supports up to 3 figures (indices 0-2)

#### `add_data_to_line(line_name, line_data, fig_idx=0)`
Adds data points to existing plot lines [mujoco_viewer/mujoco_viewer.py:161]():
- Shifts existing data points to create scrolling effect
- Supports up to `mjMAXLINEPNT` data points per line
- Real-time data visualization during simulation

Sources: [mujoco_viewer/mujoco_viewer.py:137-181](), [mujoco_viewer/mujoco_viewer.py:182-231]()

## Internal Architecture

### Rendering Pipeline

The rendering pipeline differs significantly between the two modes:

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant Viewer as "MujocoViewer"
    participant MuJoCo as "MuJoCo Engine"
    participant GLFW as "GLFW Window"
    participant OpenGL as "OpenGL Context"
    
    Note over App,OpenGL: Window Mode Rendering
    App->>Viewer: render()
    Viewer->>Viewer: _create_overlay()
    Viewer->>MuJoCo: mjv_updateScene()
    Viewer->>Viewer: _add_marker_to_scene()
    Viewer->>MuJoCo: mjr_render()
    Viewer->>MuJoCo: mjr_overlay()
    Viewer->>MuJoCo: mjr_figure()
    Viewer->>GLFW: swap_buffers()
    GLFW->>OpenGL: Display frame
    
    Note over App,OpenGL: Offscreen Mode Rendering
    App->>Viewer: read_pixels()
    Viewer->>MuJoCo: mjv_updateScene()
    Viewer->>MuJoCo: mjr_render()
    Viewer->>MuJoCo: mjr_readPixels()
    Viewer->>App: Return pixel array
```

### Overlay System

The overlay system [mujoco_viewer/mujoco_viewer.py:233-337]() provides runtime information display:

```mermaid
graph LR
    A["_create_overlay()"] --> B["Grid Positions"]
    B --> C["TOPLEFT: Controls & Settings"]
    B --> D["TOPRIGHT: Available"]
    B --> E["BOTTOMLEFT: Performance Stats"]
    B --> F["BOTTOMRIGHT: Available"]
    
    C --> G["Run Speed"]
    C --> H["Render Mode"]
    C --> I["Camera Info"]
    C --> J["Visual Toggles"]
    
    E --> K["FPS"]
    E --> L["Solver Iterations"]
    E --> M["Simulation Step"]
    E --> N["Timestep"]
```

Sources: [mujoco_viewer/mujoco_viewer.py:233-337](), [mujoco_viewer/mujoco_viewer.py:392-450]()

---

# Page: Input Handling and Callbacks

# Input Handling and Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_viewer/callbacks.py](mujoco_viewer/callbacks.py)

</details>



This page covers the input handling system in mujoco-python-viewer, which processes user keyboard and mouse interactions to control simulation playback, camera movement, visualization options, and object manipulation. The input system is implemented through the `Callbacks` class that registers event handlers with the GLFW windowing system.

For information about the main viewer class that uses these callbacks, see [MujocoViewer Class](#2.1). For a complete reference of all available input controls, see [Input Controls Reference](#4.2).

## System Architecture

The input handling system operates through GLFW callback functions that are registered when the viewer is initialized. These callbacks process user input events and translate them into MuJoCo operations or viewer state changes.

### Input Event Flow

```mermaid
flowchart TD
    User["User Input Events"]
    GLFW["GLFW Window System"]
    Callbacks["Callbacks Class"]
    
    subgraph CallbackMethods["Callback Methods"]
        KeyCallback["_key_callback()"]
        MouseCallback["_mouse_button_callback()"]
        CursorCallback["_cursor_pos_callback()"]
        ScrollCallback["_scroll_callback()"]
    end
    
    subgraph StateManagement["State Management"]
        SimState["Simulation State (_paused, _run_speed)"]
        VisState["Visualization Flags (_contacts, _joints, etc.)"]
        CameraState["Camera State (cam.type, cam.lookat)"]
        MouseState["Mouse State (_button_left_pressed, etc.)"]
    end
    
    subgraph MuJoCoOps["MuJoCo Operations"]
        CameraOps["mjv_moveCamera()"]
        PerturbOps["mjv_movePerturb()"]
        SelectOps["mjv_select()"]
        RenderOps["mjr_readPixels()"]
    end
    
    User --> GLFW
    GLFW --> Callbacks
    Callbacks --> KeyCallback
    Callbacks --> MouseCallback
    Callbacks --> CursorCallback
    Callbacks --> ScrollCallback
    
    KeyCallback --> SimState
    KeyCallback --> VisState
    KeyCallback --> RenderOps
    
    MouseCallback --> MouseState
    MouseCallback --> SelectOps
    
    CursorCallback --> CameraOps
    CursorCallback --> PerturbOps
    
    ScrollCallback --> CameraOps
    
    SimState --> CameraState
    VisState --> CameraState
```

Sources: [mujoco_viewer/callbacks.py:1-323]()

### Callbacks Class Structure

```mermaid
classDiagram
    class Callbacks {
        -_gui_lock: Lock
        -_button_left_pressed: bool
        -_button_right_pressed: bool
        -_paused: bool
        -_hide_graph: bool
        -_contacts: bool
        -_joints: bool
        -_shadows: bool
        -_wire_frame: bool
        -_run_speed: float
        -_image_idx: int
        +_key_callback(window, key, scancode, action, mods)
        +_cursor_pos_callback(window, xpos, ypos)
        +_mouse_button_callback(window, button, act, mods)
        +_scroll_callback(window, x_offset, y_offset)
    }
    
    class GLFWCallbacks {
        <<interface>>
        +key_callback()
        +cursor_pos_callback()
        +mouse_button_callback()
        +scroll_callback()
    }
    
    class MuJoCoVisualization {
        +cam: mjvCamera
        +vopt: mjvOption
        +scn: mjvScene
        +pert: mjvPerturb
        +model: mjModel
        +data: mjData
    }
    
    Callbacks --|> GLFWCallbacks
    Callbacks --> MuJoCoVisualization
```

Sources: [mujoco_viewer/callbacks.py:11-40]()

## Keyboard Input Handling

The keyboard input system processes key events through the `_key_callback` method, which implements a comprehensive set of hotkeys for controlling various aspects of the simulation and visualization.

### Simulation Control Keys

| Key | Function | Implementation |
|-----|----------|----------------|
| `Space` | Pause/unpause simulation | Sets `_paused` flag |
| `Right Arrow` | Advance by one step | Sets `_advance_by_one_step` and pauses |
| `F` | Speed up simulation | Multiplies `_run_speed` by 2.0 |
| `S` | Slow down simulation | Divides `_run_speed` by 2.0 |
| `D` | Toggle frame rendering | Toggles `_render_every_frame` |
| `Escape` | Quit application | Calls `glfw.set_window_should_close()` |

### Camera Control Keys

| Key | Function | MuJoCo API Call |
|-----|----------|-----------------|
| `Tab` | Cycle through cameras | Sets `cam.fixedcamid` and `cam.type` |
| `Ctrl+S` | Save camera configuration | Exports camera state to YAML |

### Visualization Toggle Keys

The system provides extensive visualization control through toggle keys:

| Key | Feature | MuJoCo Flag |
|-----|---------|-------------|
| `C` | Contact forces | `mjVIS_CONTACTPOINT`, `mjVIS_CONTACTFORCE` |
| `J` | Joint visualization | `mjVIS_JOINT` |
| `I` | Inertia visualization | `mjVIS_INERTIA` |
| `M` | Center of mass | `mjVIS_COM` |
| `V` | Convex hulls | `mjVIS_CONVEXHULL` |
| `O` | Shadows | `mjRND_SHADOW` |
| `W` | Wireframe | `mjRND_WIREFRAME` |
| `R` | Transparency | Modifies `model.geom_rgba` |
| `0-5` | Geom group visibility | Toggles `vopt.geomgroup` |

### Advanced Features

```mermaid
flowchart LR
    subgraph KeyActions["Key Actions"]
        Screenshot["T: Screenshot"]
        MenuToggle["H: Menu Toggle"]
        GraphToggle["G: Graph Toggle"]
        FrameToggle["E: Frame Toggle"]
    end
    
    subgraph Implementations["Implementations"]
        PixelRead["mjr_readPixels()"]
        MenuState["_hide_menus flag"]
        GraphState["_hide_graph flag"]
        FrameState["vopt.frame increment"]
    end
    
    subgraph OutputFiles["Output Files"]
        ImageFile["/tmp/frame_%07d.png"]
        ConfigFile["YAML camera config"]
    end
    
    Screenshot --> PixelRead
    PixelRead --> ImageFile
    
    MenuToggle --> MenuState
    GraphToggle --> GraphState
    FrameToggle --> FrameState
```

Sources: [mujoco_viewer/callbacks.py:41-152]()

## Mouse Input Handling

The mouse input system implements sophisticated camera control and object interaction through three callback methods that work together to provide intuitive 3D navigation.

### Mouse Button States

The system tracks mouse button states and implements double-click detection:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> LeftPressed: Left button press
    Idle --> RightPressed: Right button press
    
    LeftPressed --> LeftDoubleClick: Second press within 0.3s
    LeftPressed --> Idle: Button release
    
    RightPressed --> RightDoubleClick: Second press within 0.2s
    RightPressed --> Idle: Button release
    
    LeftDoubleClick --> SelectionMode: Process selection
    RightDoubleClick --> LookatMode: Set camera target
    
    SelectionMode --> Idle
    LookatMode --> Idle
```

Sources: [mujoco_viewer/callbacks.py:194-224]()

### Camera Movement

Mouse drag operations control camera movement through the `_cursor_pos_callback` method:

| Mouse Action | Modifier | MuJoCo Action | Effect |
|--------------|----------|---------------|--------|
| Left drag | None | `mjMOUSE_ROTATE_V` | Vertical camera rotation |
| Left drag | Shift | `mjMOUSE_ROTATE_H` | Horizontal camera rotation |
| Right drag | None | `mjMOUSE_MOVE_V` | Vertical camera movement |
| Right drag | Shift | `mjMOUSE_MOVE_H` | Horizontal camera movement |
| Scroll wheel | None | `mjMOUSE_ZOOM` | Camera zoom |

### Object Selection and Perturbation

Double-click operations enable object selection and camera tracking:

```mermaid
flowchart TD
    DoubleClick["Double Click Event"]
    
    subgraph SelectionModes["Selection Modes"]
        Mode1["Left: Select object"]
        Mode2["Right: Set lookat"]
        Mode3["Ctrl+Right: Track object"]
    end
    
    subgraph MuJoCoSelection["MuJoCo Selection"]
        SelectCall["mjv_select()"]
        GetBody["Get body ID"]
        GetPoint["Get 3D point"]
    end
    
    subgraph Results["Results"]
        SetPerturb["Set pert.select"]
        SetLookat["Set cam.lookat"]
        SetTracking["Set cam.trackbodyid"]
    end
    
    DoubleClick --> Mode1
    DoubleClick --> Mode2
    DoubleClick --> Mode3
    
    Mode1 --> SelectCall
    Mode2 --> SelectCall
    Mode3 --> SelectCall
    
    SelectCall --> GetBody
    SelectCall --> GetPoint
    
    GetBody --> SetPerturb
    GetPoint --> SetLookat
    GetBody --> SetTracking
```

The system supports object perturbation when `Ctrl` is held:

| Mouse + Ctrl | Action | MuJoCo Perturbation |
|--------------|--------|---------------------|
| Left drag | Rotate object | `mjPERT_ROTATE` |
| Right drag | Translate object | `mjPERT_TRANSLATE` |

Sources: [mujoco_viewer/callbacks.py:154-323]()

## Thread Safety and State Management

The callback system implements thread safety through a GUI lock and maintains consistent state across all input events:

### Synchronization Mechanism

```mermaid
sequenceDiagram
    participant User
    participant GLFW
    participant Callback
    participant GuiLock
    participant MuJoCo
    
    User->>GLFW: Input event
    GLFW->>Callback: Event callback
    Callback->>GuiLock: Acquire lock
    GuiLock->>Callback: Lock acquired
    Callback->>MuJoCo: API call
    MuJoCo->>Callback: Return
    Callback->>GuiLock: Release lock
```

### State Variables

The `Callbacks` class maintains state through instance variables:

| Category | Variables | Purpose |
|----------|-----------|---------|
| Mouse State | `_button_left_pressed`, `_button_right_pressed` | Track button states |
| Click Detection | `_last_left_click_time`, `_last_right_click_time` | Double-click timing |
| Simulation | `_paused`, `_run_speed`, `_advance_by_one_step` | Control playback |
| Visualization | `_contacts`, `_joints`, `_shadows`, `_wire_frame` | Toggle display features |
| Rendering | `_render_every_frame`, `_hide_graph`, `_transparent` | Control rendering behavior |

Sources: [mujoco_viewer/callbacks.py:12-40]()

## Integration with MuJoCo Systems

The callback system interfaces directly with MuJoCo's visualization and physics APIs to provide real-time control:

### MuJoCo API Integration

```mermaid
graph TB
    subgraph CallbackSystem["Callback System"]
        KeyHandler["_key_callback"]
        MouseHandler["_mouse_button_callback"]
        CursorHandler["_cursor_pos_callback"]
        ScrollHandler["_scroll_callback"]
    end
    
    subgraph MuJoCoAPIs["MuJoCo APIs"]
        CameraAPI["mjv_moveCamera"]
        SelectAPI["mjv_select"]
        PerturbAPI["mjv_movePerturb"]
        InitPerturbAPI["mjv_initPerturb"]
        RenderAPI["mjr_readPixels"]
    end
    
    subgraph DataStructures["MuJoCo Data Structures"]
        Camera["mjvCamera (cam)"]
        Options["mjvOption (vopt)"]
        Scene["mjvScene (scn)"]
        Perturb["mjvPerturb (pert)"]
        Model["mjModel (model)"]
        Data["mjData (data)"]
    end
    
    KeyHandler --> RenderAPI
    MouseHandler --> SelectAPI
    MouseHandler --> InitPerturbAPI
    CursorHandler --> CameraAPI
    CursorHandler --> PerturbAPI
    ScrollHandler --> CameraAPI
    
    CameraAPI --> Camera
    CameraAPI --> Scene
    SelectAPI --> Model
    SelectAPI --> Data
    PerturbAPI --> Perturb
    RenderAPI --> Data
```

Sources: [mujoco_viewer/callbacks.py:1-8](), [mujoco_viewer/callbacks.py:172-189](), [mujoco_viewer/callbacks.py:262-286]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_viewer/__init__.py](mujoco_viewer/__init__.py)
- [mujoco_viewer/mujoco_viewer.py](mujoco_viewer/mujoco_viewer.py)

</details>



This document describes how the `mujoco_viewer` Python package is organized, including its module hierarchy, import relationships, and public API exposure. For detailed information about the `MujocoViewer` class itself, see [MujocoViewer Class](#2.1). For specifics about input handling, see [Input Handling and Callbacks](#2.2).

## Package Organization

The `mujoco_viewer` package follows a simple, focused structure designed around a single primary class with supporting callback functionality.

### File Structure

```mermaid
graph TD
    subgraph "mujoco_viewer Package"
        init["__init__.py"]
        main["mujoco_viewer.py"]
        callbacks["callbacks.py"]
    end
    
    subgraph "External Dependencies"
        mujoco["mujoco"]
        glfw["glfw"]
        numpy["numpy"]
        yaml["yaml"]
        pathlib["pathlib"]
        time["time"]
    end
    
    init --> main
    main --> callbacks
    main --> mujoco
    main --> glfw
    main --> numpy
    main --> yaml
    main --> pathlib
    main --> time
```

**Sources:** [mujoco_viewer/__init__.py:1](), [mujoco_viewer/mujoco_viewer.py:1-7]()

## Module Hierarchy and Responsibilities

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `__init__.py` | Package entry point and public API exposure | `MujocoViewer` import |
| `mujoco_viewer.py` | Core viewer implementation | `MujocoViewer` class |
| `callbacks.py` | Input handling and event processing | `Callbacks` class |

### Module Dependencies

```mermaid
graph TB
    subgraph "Package Modules"
        MujocoViewer["MujocoViewer class"]
        Callbacks["Callbacks class"]
    end
    
    subgraph "Core Dependencies"
        mujoco_lib["mujoco library"]
        glfw_lib["glfw library"]
    end
    
    subgraph "Utility Dependencies"
        numpy_lib["numpy"]
        yaml_lib["yaml"]
        pathlib_lib["pathlib"]
        time_lib["time"]
    end
    
    MujocoViewer --> Callbacks
    MujocoViewer --> mujoco_lib
    MujocoViewer --> glfw_lib
    MujocoViewer --> numpy_lib
    MujocoViewer --> yaml_lib
    MujocoViewer --> pathlib_lib
    MujocoViewer --> time_lib
    
    Callbacks --> glfw_lib
    Callbacks --> mujoco_lib
```

**Sources:** [mujoco_viewer/mujoco_viewer.py:1-7](), [mujoco_viewer/mujoco_viewer.py:12]()

## Public API Exposure

The package exposes a minimal, clean public interface through its `__init__.py` file:

```python
from mujoco_viewer.mujoco_viewer import MujocoViewer
```

This design pattern means users can import the main class directly:

```python
from mujoco_viewer import MujocoViewer
```

### Import Chain

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Init as "__init__.py"
    participant Module as "mujoco_viewer.py"
    participant Base as "callbacks.py"
    
    User->>Init: "from mujoco_viewer import MujocoViewer"
    Init->>Module: "from mujoco_viewer.mujoco_viewer import MujocoViewer"
    Module->>Base: "from .callbacks import Callbacks"
    Base-->>Module: "Callbacks class"
    Module-->>Init: "MujocoViewer class"
    Init-->>User: "MujocoViewer class"
```

**Sources:** [mujoco_viewer/__init__.py:1](), [mujoco_viewer/mujoco_viewer.py:7]()

## Class Inheritance Structure

The package implements a simple inheritance hierarchy where the main viewer class inherits input handling capabilities:

```mermaid
classDiagram
    class Callbacks {
        <<base class>>
        +_cursor_pos_callback()
        +_mouse_button_callback()
        +_scroll_callback()
        +_key_callback()
        +input handling methods
    }
    
    class MujocoViewer {
        +__init__(model, data, mode, title, width, height, hide_menus)
        +render()
        +read_pixels()
        +add_marker()
        +add_line_to_fig()
        +add_data_to_line()
        +apply_perturbations()
        +close()
        -model: mujoco.MjModel
        -data: mujoco.MjData
        -window: GLFWwindow
        -ctx: mujoco.MjrContext
        -scn: mujoco.MjvScene
        -cam: mujoco.MjvCamera
        -vopt: mujoco.MjvOption
        -figs: list[mujoco.MjvFigure]
    }
    
    MujocoViewer --|> Callbacks : inherits
```

**Sources:** [mujoco_viewer/mujoco_viewer.py:12](), [mujoco_viewer/mujoco_viewer.py:13-21]()

## Configuration and State Management

The package manages configuration through a centralized approach:

### Configuration Path Structure

```mermaid
graph LR
    subgraph "User Home Directory"
        home["~"]
        config_dir[".config"]
        app_dir["mujoco_viewer"]
        config_file["config.yaml"]
    end
    
    home --> config_dir
    config_dir --> app_dir
    app_dir --> config_file
    
    subgraph "MujocoViewer Instance"
        CONFIG_PATH["self.CONFIG_PATH"]
    end
    
    CONFIG_PATH --> config_file
```

**Sources:** [mujoco_viewer/mujoco_viewer.py:34-36]()

### Core State Objects

The `MujocoViewer` class manages several key MuJoCo state objects:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `model` | `mujoco.MjModel` | Physics model definition |
| `data` | `mujoco.MjData` | Simulation state data |
| `vopt` | `mujoco.MjvOption` | Visualization options |
| `cam` | `mujoco.MjvCamera` | Camera configuration |
| `scn` | `mujoco.MjvScene` | 3D scene representation |
| `ctx` | `mujoco.MjrContext` | Rendering context |
| `figs` | `list[mujoco.MjvFigure]` | 2D plotting figures |

**Sources:** [mujoco_viewer/mujoco_viewer.py:24-25](), [mujoco_viewer/mujoco_viewer.py:71-83]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/sample.py](examples/sample.py)

</details>



This document provides practical examples and tutorials for using mujoco-python-viewer to visualize MuJoCo physics simulations. It covers the essential workflows from basic model rendering to advanced data visualization features. For installation instructions, see [Installation and Quick Start](#1.1). For comprehensive API documentation, see [API Reference](#4).

## Basic Usage Patterns

The mujoco-python-viewer follows a standard pattern for physics simulation visualization. The core workflow involves creating a `MujocoViewer` instance with your MuJoCo model and data, then repeatedly stepping the simulation and rendering frames in a loop.

### Fundamental Workflow

```mermaid
flowchart TD
    A["Load MuJoCo Model"] --> B["Create MjData"]
    B --> C["Initialize MujocoViewer"]
    C --> D["Simulation Loop"]
    D --> E["mj_step()"]
    E --> F["viewer.render()"]
    F --> G{"viewer.is_alive?"}
    G -->|Yes| D
    G -->|No| H["viewer.close()"]
    
    subgraph "MujocoViewer Methods"
        C1["MujocoViewer(model, data)"]
        C2["MujocoViewer(model, data, 'offscreen')"]
    end
    
    C --> C1
    C --> C2
```

**Core Methods and Classes**
- `MujocoViewer`: Main visualization class
- `render()`: Updates and displays the current simulation frame
- `is_alive`: Property indicating if the viewer window is still active
- `close()`: Cleanup method to properly terminate the viewer

Sources: [README.md:23-43](), [examples/sample.py:30-45]()

## Interactive Window Rendering

Interactive rendering creates a window where users can manipulate the camera, apply forces, and control the simulation in real-time. This is the default mode when creating a `MujocoViewer` without specifying a mode.

### Basic Interactive Setup

The standard interactive visualization pattern loads a MuJoCo model, creates the viewer, and runs a simulation loop. The viewer automatically handles window management, input processing, and rendering.

```mermaid
graph LR
    subgraph "User Code"
        A["mujoco.MjModel.from_xml_path()"]
        B["mujoco.MjData()"]
        C["MujocoViewer(model, data)"]
        D["Simulation Loop"]
    end
    
    subgraph "Viewer Internals"
        E["GLFW Window Creation"]
        F["Input Callback Registration"]
        G["Rendering Pipeline"]
        H["Camera Management"]
    end
    
    A --> B
    B --> C
    C --> E
    C --> F
    C --> G
    C --> H
    D --> G
```

Key features of interactive mode:
- **Real-time rendering**: Frames update as the simulation progresses
- **User input**: Mouse and keyboard controls for camera and simulation
- **Force application**: Double-click geoms and use Ctrl+mouse to apply forces and torques
- **Overlay menus**: Press `H` or hold `Alt` to access help and controls

Sources: [README.md:22-47]()

### Input Controls

Interactive mode provides comprehensive input handling:
- **ESC**: Quit the application
- **H** or **Alt**: Show overlay help menu
- **Double-click + Ctrl**: Enable force/torque application mode
- **Right mouse button**: Apply forces when in application mode  
- **Left mouse button**: Apply torques when in application mode

Sources: [README.md:48-54]()

## Offscreen Rendering

Offscreen rendering enables headless visualization for automated processing, image generation, or integration into larger applications without requiring a display window.

### Offscreen Mode Setup

Creating an offscreen viewer requires specifying `'offscreen'` as the mode parameter. This mode provides pixel access through the `read_pixels()` method.

```mermaid
graph TD
    A["MujocoViewer(model, data, 'offscreen')"] --> B["Headless Context"]
    B --> C["mj_forward(model, data)"]
    C --> D["viewer.read_pixels(camid=n)"]
    D --> E["Image Array Output"]
    
    subgraph "Camera Options"
        F["camid Parameter"]
        F --> F1["Camera 0"]
        F --> F2["Camera 1"]
        F --> F3["Camera 2"]
        F --> F4["Camera N"]
    end
    
    D --> F
```

**Offscreen-Specific Methods**:
- `read_pixels(camid)`: Captures the current frame as a pixel array from the specified camera
- Camera selection through `camid` parameter allows multi-view rendering

Sources: [README.md:58-70]()

## Data Visualization and Plotting

The viewer provides integrated plotting capabilities for real-time data visualization during simulation. This feature enables monitoring of joint positions, forces, and custom metrics.

### Figure and Line Management

The plotting system uses `mjvFigure` objects that can be customized and populated with data lines during simulation.

```mermaid
graph TD
    A["viewer.add_line_to_fig()"] --> B["Line Creation"]
    B --> C["Figure Assignment"]
    C --> D["Data Updates"]
    D --> E["viewer.add_data_to_line()"]
    E --> F["Real-time Plotting"]
    
    subgraph "Figure Customization"
        G["viewer.figs[idx]"]
        G --> G1["fig.title"]
        G --> G2["fig.flg_legend"]
        G --> G3["fig.xlabel"]
        G --> G4["fig.figurergba"]
        G --> G5["fig.gridsize"]
    end
    
    C --> G
```

**Key Plotting Methods**:
- `add_line_to_fig(line_name, fig_idx)`: Creates a named data line in the specified figure
- `add_data_to_line(line_name, line_data, fig_idx)`: Appends data points to an existing line
- `figs[idx]`: Access to `mjvFigure` objects for customization

**Figure Properties**:
- `title`: Figure title display
- `flg_legend`: Enable/disable legend display
- `xlabel`: X-axis label
- `figurergba`: Background color and transparency
- `gridsize`: Grid line density

Sources: [examples/sample.py:10-29](), [examples/sample.py:32-37]()

### Data Collection Workflow

Real-time plotting typically involves setting up figures and lines before the simulation loop, then updating data during each simulation step.

```mermaid
sequenceDiagram
    participant Setup as "Setup Phase"
    participant Loop as "Simulation Loop"
    participant Viewer as "MujocoViewer"
    participant MuJoCo as "MuJoCo Data"
    
    Setup->>Viewer: add_line_to_fig("root-pos-x", 0)
    Setup->>Viewer: add_line_to_fig("root-pos-z", 0)
    Setup->>Viewer: Configure fig.title, fig.flg_legend
    
    loop Simulation Steps
        Loop->>MuJoCo: Extract data.qpos[0]
        Loop->>Viewer: add_data_to_line("root-pos-x", data)
        Loop->>MuJoCo: mj_step(model, data)
        Loop->>Viewer: render()
    end
```

Sources: [examples/sample.py:10-37]()

## Configuration and Customization

The `MujocoViewer` constructor accepts several optional parameters to customize the viewing experience and window behavior.

### Window Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `title` | string | `"mujoco-python-viewer"` | Window title bar text |
| `width` | integer | Full screen width | Window width in pixels |
| `height` | integer | Full screen height | Window height in pixels |
| `hide_menus` | boolean | `False` | Hide overlay menu system |

### Usage Examples

**Custom Window Size**:
```python
# Referenced from README.md:75-76
viewer = mujoco_viewer.MujocoViewer(model, data, width=300, height=300)
```

**Custom Title**:
```python
# Referenced from README.md:74
viewer = mujoco_viewer.MujocoViewer(model, data, title='My Demo')
```

**Hidden Menus**:
```python
# Referenced from README.md:77
viewer = mujoco_viewer.MujocoViewer(model, data, hide_menus=True)
```

Sources: [README.md:72-77]()

## Common Workflows

### Complete Interactive Simulation

This workflow demonstrates the standard pattern for interactive MuJoCo visualization with real-time data plotting.

```mermaid
flowchart TD
    A["Load Model & Data"] --> B["Create MujocoViewer"]
    B --> C["Setup Plotting"]
    C --> D["Configure Figures"]
    D --> E["Simulation Loop"]
    E --> F["Update Plot Data"]
    F --> G["Step Physics"]
    G --> H["Render Frame"]
    H --> I{"Continue?"}
    I -->|Yes| F
    I -->|No| J["Close Viewer"]
    
    subgraph "Plot Setup"
        C1["add_line_to_fig()"]
        C2["Configure fig properties"]
    end
    
    subgraph "Loop Operations"
        F1["add_data_to_line()"]
        G1["mj_step()"]
        H1["viewer.render()"]
    end
    
    C --> C1
    C --> C2
    F --> F1
    G --> G1
    H --> H1
```

This pattern supports monitoring multiple data streams simultaneously across different figures, providing comprehensive simulation insight.

Sources: [examples/sample.py:1-45]()

### Headless Processing Pipeline

For automated analysis or batch processing, the offscreen mode enables pixel extraction without user interface requirements.

```mermaid
graph LR
    A["Batch Models"] --> B["Offscreen Viewer"]
    B --> C["Physics Forward"]
    C --> D["Multi-Camera Capture"]
    D --> E["Image Processing"]
    E --> F["Results Storage"]
    
    subgraph "Camera Views"
        D1["read_pixels(camid=0)"]
        D2["read_pixels(camid=1)"]
        D3["read_pixels(camid=2)"]
    end
    
    D --> D1
    D --> D2
    D --> D3
```

Sources: [README.md:58-70]()

---

# Page: Basic Visualization

# Basic Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/sample.py](examples/sample.py)

</details>



This document provides a step-by-step tutorial for basic MuJoCo model visualization using mujoco-python-viewer. It covers loading models, running simulations, and basic data plotting. For comprehensive API documentation, see [MujocoViewer API](#4.1). For advanced visualization features like markers and offscreen rendering, see [Advanced Features](#3.2).

## Basic Visualization Workflow

The fundamental workflow for visualizing MuJoCo simulations involves creating a `MujocoViewer` instance, running a simulation loop with `mj_step`, and calling `render()` to display frames. The following diagram shows the core components and their interactions:

**Basic MuJoCo Visualization Flow**
```mermaid
graph TD
    A["mujoco.MjModel.from_xml_path()"] --> B["MjModel"]
    B --> C["mujoco.MjData()"]
    C --> D["MjData"]
    B --> E["mujoco_viewer.MujocoViewer()"]
    D --> E
    E --> F["MujocoViewer"]
    
    F --> G["simulation_loop"]
    G --> H["mujoco.mj_step()"]
    H --> I["viewer.render()"]
    I --> J["viewer.is_alive"]
    J -->|True| H
    J -->|False| K["viewer.close()"]
    
    subgraph "Core Objects"
        B
        D
        F
    end
    
    subgraph "Simulation Loop"
        H
        I
        J
    end
```

Sources: [README.md:24-42](), [examples/sample.py:1-45]()

## Model Loading and Viewer Initialization

Model loading follows the standard MuJoCo Python pattern using `MjModel.from_xml_path()` and `MjData()`. The `MujocoViewer` constructor requires both the model and data objects:

**Model and Viewer Initialization**
```mermaid
graph LR
    A["XML Model File"] --> B["mujoco.MjModel.from_xml_path()"]
    B --> C["MjModel instance"]
    C --> D["mujoco.MjData()"]
    D --> E["MjData instance"]
    
    C --> F["mujoco_viewer.MujocoViewer()"]
    E --> F
    F --> G["MujocoViewer instance"]
    
    subgraph "Required Parameters"
        H["model parameter"]
        I["data parameter"]
    end
    
    C --> H
    E --> I
    H --> F
    I --> F
```

The basic initialization pattern shown in [README.md:27-31]() creates the three essential objects:

- `MjModel`: Contains the simulation model definition
- `MjData`: Holds the current simulation state
- `MujocoViewer`: Manages rendering and user interaction

Sources: [README.md:27-31](), [examples/sample.py:4-8]()

## Simulation Loop Structure

The core simulation loop combines MuJoCo physics stepping with viewer rendering. The `is_alive` property provides a clean exit mechanism when the user closes the window:

**Simulation Loop Components**
```mermaid
graph TD
    A["for _ in range(steps)"] --> B["viewer.is_alive check"]
    B -->|True| C["mujoco.mj_step(model, data)"]
    C --> D["viewer.render()"]
    D --> E["Continue loop"]
    E --> B
    B -->|False| F["break"]
    F --> G["viewer.close()"]
    
    subgraph "Loop Body"
        C
        D
    end
    
    subgraph "Exit Handling"
        B
        F
        G
    end
```

The pattern from [README.md:34-42]() demonstrates the standard structure:
- Check `viewer.is_alive` to detect window closure
- Call `mujoco.mj_step(model, data)` to advance physics
- Call `viewer.render()` to update display
- Call `viewer.close()` for cleanup

Sources: [README.md:34-42](), [examples/sample.py:31-45]()

## Data Visualization and Plotting

The viewer supports real-time data plotting through the figure system. Plots are created by adding lines to figures and continuously updating them with simulation data:

**Data Plotting Workflow**
```mermaid
graph TD
    A["viewer.add_line_to_fig()"] --> B["line_name parameter"]
    A --> C["fig_idx parameter"]
    B --> D["Line created in figure"]
    C --> D
    
    D --> E["viewer.figs[idx]"]
    E --> F["mjvFigure configuration"]
    F --> G["title, xlabel, legend settings"]
    
    H["simulation loop"] --> I["viewer.add_data_to_line()"]
    I --> J["line_name parameter"]
    I --> K["line_data parameter"]
    I --> L["fig_idx parameter"]
    
    J --> M["Data added to line"]
    K --> M
    L --> M
    
    subgraph "Setup Phase"
        A
        E
        F
        G
    end
    
    subgraph "Runtime Phase"
        H
        I
        M
    end
```

The plotting system uses two main methods:
- `add_line_to_fig(line_name, fig_idx)`: Creates a named line in a specific figure
- `add_data_to_line(line_name, line_data, fig_idx)`: Adds data points during simulation

Figure properties are accessed through `viewer.figs[idx]`, which returns an `mjvFigure` object that can be configured for titles, legends, and appearance.

Sources: [examples/sample.py:10-29](), [examples/sample.py:32-37]()

## Complete Example Walkthrough

The complete workflow combines model loading, viewer setup, figure configuration, and the simulation loop with data collection:

**Complete Visualization Pipeline**
```mermaid
graph TD
    A["Load Model"] --> B["mujoco.MjModel.from_xml_path()"]
    B --> C["Create Data"] 
    C --> D["mujoco.MjData()"]
    D --> E["Initialize Viewer"]
    E --> F["mujoco_viewer.MujocoViewer()"]
    
    F --> G["Setup Figures"]
    G --> H["viewer.add_line_to_fig()"]
    H --> I["Configure mjvFigure properties"]
    
    I --> J["Simulation Loop"]
    J --> K["viewer.add_data_to_line()"]
    K --> L["mujoco.mj_step()"]
    L --> M["viewer.render()"]
    M --> N["viewer.is_alive check"]
    N -->|True| K
    N -->|False| O["viewer.close()"]
    
    subgraph "Initialization"
        A
        C
        E
    end
    
    subgraph "Figure Setup"
        G
        H
        I
    end
    
    subgraph "Runtime Loop"
        J
        K
        L
        M
        N
    end
```

The example in [examples/sample.py:1-45]() demonstrates this complete workflow:

1. **Model Setup**: Load XML model and create data structures
2. **Viewer Creation**: Initialize `MujocoViewer` with model and data
3. **Figure Configuration**: Add lines for tracking specific data (root position, joint angles)
4. **Property Setting**: Configure figure titles, legends, and appearance
5. **Simulation Loop**: Continuously add data, step physics, and render

Key data extraction methods shown:
- Direct position access: `data.qpos[0]` for root position
- Joint lookup: `mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, "joint_name")`

Sources: [examples/sample.py:1-45](), [README.md:23-42]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/markers_demo.py](examples/markers_demo.py)
- [examples/offscreen_demo.py](examples/offscreen_demo.py)

</details>



This page covers advanced visualization capabilities available in mujoco-python-viewer beyond basic model rendering. The features described here enable sophisticated visualization scenarios including dynamic markers, offscreen rendering for image generation, and advanced customization options.

For basic visualization setup and model loading, see [Basic Visualization](#3.1). For complete API documentation of these features, see [MujocoViewer API](#4.1).

## Marker System

The marker system allows adding dynamic visual elements to the scene that are not part of the original MuJoCo model. Markers are useful for visualizing coordinate frames, force vectors, trajectories, and other debugging or analysis information.

### Marker Types and Properties

The `add_marker()` method supports multiple geometric primitives with configurable properties:

| Property | Type | Description |
|----------|------|-------------|
| `pos` | array-like | 3D position in world coordinates |
| `size` | array-like | Dimensions specific to marker type |
| `rgba` | array-like | Color and transparency [R, G, B, A] |
| `type` | `mujoco.mjtGeom` | Geometric primitive type |
| `mat` | array-like | 3x3 rotation matrix (optional) |
| `label` | string | Text label for marker (optional) |

### Marker Implementation Flow

```mermaid
graph TD
    UserCode["User Code"] --> AddMarker["viewer.add_marker()"]
    AddMarker --> ValidateParams["Validate Parameters"]
    ValidateParams --> StoreMarker["Store in Marker List"]
    StoreMarker --> RenderLoop["viewer.render()"]
    RenderLoop --> DrawMarkers["Draw All Markers"]
    DrawMarkers --> MuJoCoRender["MuJoCo Rendering Pipeline"]
    
    subgraph "Marker Types"
        SphereType["mjtGeom.mjGEOM_SPHERE"]
        ArrowType["mjtGeom.mjGEOM_ARROW"] 
        BoxType["mjtGeom.mjGEOM_BOX"]
        CylinderType["mjtGeom.mjGEOM_CYLINDER"]
    end
    
    ValidateParams --> SphereType
    ValidateParams --> ArrowType
    ValidateParams --> BoxType
    ValidateParams --> CylinderType
```

### Coordinate Frame Visualization Example

The markers demo demonstrates creating a coordinate frame visualization with colored arrows representing X, Y, and Z axes:

[examples/markers_demo.py:36-58]() shows how to create directional vectors and render them as arrows with different colors and transparency levels. The implementation uses rotation matrices to orient arrows along specific axes.

Sources: [examples/markers_demo.py:1-65]()

## Offscreen Rendering

Offscreen rendering enables headless image generation without creating a visible window. This is essential for automated testing, batch processing, and server environments.

### Offscreen Mode Configuration

```mermaid
graph LR
    ModelData["MjModel + MjData"] --> OffscreenViewer["MujocoViewer(model, data, 'offscreen')"]
    OffscreenViewer --> FrameBuffer["OpenGL Framebuffer"]
    FrameBuffer --> ReadPixels["viewer.read_pixels()"]
    ReadPixels --> ImageArray["numpy array"]
    ImageArray --> PIL["PIL.Image.fromarray()"]
    PIL --> Output["Save/Display Image"]
    
    subgraph "Camera Options"
        DefaultCam["Default Camera"]
        CamID["camid parameter"]
        CustomView["Custom Viewpoint"]
    end
    
    ReadPixels --> DefaultCam
    ReadPixels --> CamID
    ReadPixels --> CustomView
```

### Pixel Buffer Access

The `read_pixels()` method provides direct access to the rendered framebuffer:

- **Camera Selection**: Use `camid` parameter to specify which camera view to render
- **Format**: Returns RGB pixel data as numpy array
- **Integration**: Compatible with PIL, OpenCV, and other image processing libraries

The offscreen demo at [examples/offscreen_demo.py:8-12]() demonstrates the complete workflow from model loading to image export.

Sources: [examples/offscreen_demo.py:1-13]()

## Advanced Camera Controls

Beyond basic camera manipulation, the viewer provides programmatic camera control and preset management.

### Camera State Management

```mermaid
graph TD
    CameraPresets["Camera Presets"] --> YAMLConfig["YAML Configuration"]
    YAMLConfig --> LoadPreset["Load Camera State"]
    LoadPreset --> CameraParams["Camera Parameters"]
    
    subgraph "Camera Parameters"
        Position["cam.lookat"]
        Distance["cam.distance"] 
        Elevation["cam.elevation"]
        Azimuth["cam.azimuth"]
    end
    
    UserInput["User Input"] --> UpdateCamera["Update Camera State"]
    UpdateCamera --> CameraParams
    CameraParams --> SavePreset["Save to YAML"]
    SavePreset --> YAMLConfig
    
    CameraParams --> RenderView["Render View"]
```

### Multi-Camera Workflows

For models with multiple cameras, the viewer supports:

- **Camera Switching**: Cycle through available cameras using Tab key
- **Camera ID Access**: Direct camera selection via `camid` parameter
- **View Persistence**: Save and restore specific camera configurations

Sources: System architecture diagrams, inferred from MujocoViewer capabilities

## Configuration and Customization

The viewer supports persistent configuration through YAML files and runtime customization options.

### Configuration Architecture

```mermaid
graph TB
    UserSettings["User Settings"] --> ConfigManager["Configuration Manager"]
    ConfigManager --> YAMLFile["YAML Configuration File"]
    YAMLFile --> LoadConfig["Load on Startup"]
    LoadConfig --> ViewerState["Viewer State"]
    
    subgraph "Configurable Elements"
        WindowLayout["Window Layout"]
        CameraSettings["Camera Settings"]
        RenderOptions["Render Options"]
        KeyBindings["Key Bindings"]
    end
    
    ViewerState --> WindowLayout
    ViewerState --> CameraSettings
    ViewerState --> RenderOptions
    ViewerState --> KeyBindings
    
    RuntimeChanges["Runtime Changes"] --> UpdateConfig["Update Configuration"]
    UpdateConfig --> ConfigManager
```

### Visual Customization Options

The viewer provides several rendering customization options accessible through keyboard shortcuts:

| Feature | Control | Description |
|---------|---------|-------------|
| Wireframe | `W` | Toggle wireframe rendering |
| Transparency | `T` | Toggle transparent rendering |
| Contacts | `C` | Show/hide contact forces |
| Joints | `J` | Visualize joint constraints |
| Shadows | `S` | Enable/disable shadows |

### Figure and Plotting System

For real-time data visualization, the viewer includes an integrated plotting system:

- **Multiple Figures**: Support for multiple simultaneous plots
- **Real-time Updates**: Live data streaming to plots
- **Custom Markers**: Integration with marker system for plot annotations

Sources: System architecture diagrams, input control specifications

## Performance Considerations

Advanced features impact rendering performance differently:

### Rendering Performance Factors

```mermaid
graph LR
    MarkerCount["Number of Markers"] --> RenderTime["Render Time"]
    MarkerComplexity["Marker Complexity"] --> RenderTime
    OffscreenRes["Offscreen Resolution"] --> MemoryUsage["Memory Usage"]
    FrameRate["Target Frame Rate"] --> CPUUsage["CPU Usage"]
    
    subgraph "Optimization Strategies"
        BatchMarkers["Batch Marker Updates"]
        LODMarkers["Level-of-Detail Markers"]
        ConditionalRender["Conditional Rendering"]
    end
    
    RenderTime --> BatchMarkers
    MemoryUsage --> LODMarkers
    CPUUsage --> ConditionalRender
```

**Best Practices:**
- Limit marker count for real-time applications
- Use appropriate marker complexity for viewing distance
- Consider offscreen resolution requirements vs. performance
- Batch marker updates when possible

Sources: Performance implications inferred from marker system design and offscreen rendering architecture

---

# Page: Model Examples

# Model Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/humanoid.xml](examples/humanoid.xml)
- [examples/simple_linkage.py](examples/simple_linkage.py)

</details>



This document showcases different types of MuJoCo models that can be visualized using mujoco-python-viewer, ranging from simple mechanical linkages to complex humanoid robots. These examples demonstrate how the viewer handles various model complexities, joint types, actuator configurations, and visual features.

For basic visualization setup and rendering techniques, see [Basic Visualization](#3.1). For advanced visualization features like markers and offscreen rendering, see [Advanced Features](#3.2).

## Model Complexity Spectrum

The mujoco-python-viewer can handle models across a wide range of complexity levels. The examples provided demonstrate this spectrum effectively:

```mermaid
graph LR
    A["Simple Linkage"] --> B["Intermediate Models"]
    B --> C["Complex Humanoid"]
    
    A1["4 Bodies<br/>3 Joints<br/>3 Actuators"] --> A
    B1["Multiple Systems<br/>Constraints<br/>Sensors"] --> B  
    C1["27 DOF<br/>21 Actuators<br/>Multi-body"] --> C
    
    A --> A2["examples/simple_linkage.py"]
    C --> C2["examples/humanoid.xml"]
```

**Sources:** [examples/simple_linkage.py:1-66](), [examples/humanoid.xml:1-166]()

## Simple Linkage Model

The simple linkage example demonstrates a basic kinematic chain with constraint-based motion. This model serves as an excellent starting point for understanding MuJoCo model structure and viewer integration.

### Model Structure

```mermaid
graph TD
    World["worldbody"] --> Link1["link_1<br/>(red cylinders)"]
    Link1 --> Link2["link_2<br/>(blue cylinders)"]
    Link2 --> Link3["link_3<br/>(green cylinders)"]
    Link3 --> Link4["link_4<br/>(white cylinders)"]
    
    Link1 -.-> Hinge1["hinge_1<br/>(X-axis rotation)"]
    Link2 -.-> Hinge2["hinge_2<br/>(X-axis rotation)"]
    Link3 -.-> Hinge3["hinge_3<br/>(X-axis rotation)"]
    
    Link1 -.-> Constraint["kinematic_link<br/>(equality constraint)"]
    Link4 -.-> Constraint
    
    Hinge1 --> Motor["motor actuator"]
    Hinge1 --> Position["position_servo"]
    Hinge1 --> Velocity["velocity_servo"]
```

**Sources:** [examples/simple_linkage.py:17-49]()

### Key Features

| Feature | Implementation | Line Reference |
|---------|---------------|----------------|
| **Materials** | Color-coded link identification | [examples/simple_linkage.py:9-13]() |
| **Joints** | Hinge joints with X-axis rotation | [examples/simple_linkage.py:22,27,32]() |
| **Constraints** | Kinematic loop closure | [examples/simple_linkage.py:42]() |
| **Actuators** | Motor, position servo, velocity servo | [examples/simple_linkage.py:45-47]() |
| **Physics** | Zero gravity, 2ms timestep | [examples/simple_linkage.py:7]() |

### Visualization Code Structure

```mermaid
flowchart TD
    XML["MODEL_XML string<br/>(inline XML definition)"] --> Model["mujoco.MjModel.from_xml_string()"]
    Model --> Data["mujoco.MjData(model)"]
    Data --> Viewer["mujoco_viewer.MujocoViewer(model, data)"]
    
    Loop["Simulation Loop<br/>(100000 iterations)"] --> Step["mujoco.mj_step(model, data)"]
    Step --> Render["viewer.render()"]
    Render --> Loop
    
    Loop --> Close["viewer.close()"]
```

**Sources:** [examples/simple_linkage.py:52-65]()

## Humanoid Model

The humanoid model represents a sophisticated bipedal robot with realistic joint limits, actuator gains, and visual complexity. This model demonstrates the viewer's capability to handle large-scale articulated systems.

### Body Hierarchy

```mermaid
graph TD
    Root["torso<br/>(freejoint root)"] --> Head["head<br/>(sphere geom)"]
    Root --> UpperWaist["upper_waist"]
    Root --> RightArm["right_upper_arm"]
    Root --> LeftArm["left_upper_arm"]
    
    UpperWaist --> LowerWaist["lower_waist<br/>(abdomen joints)"]
    LowerWaist --> Pelvis["pelvis"]
    
    Pelvis --> RightLeg["right_thigh"]
    Pelvis --> LeftLeg["left_thigh"]
    
    RightLeg --> RightShin["right_shin"]
    RightShin --> RightFoot["right_foot"]
    
    LeftLeg --> LeftShin["left_shin"] 
    LeftShin --> LeftFoot["left_foot"]
    
    RightArm --> RightForearm["right_lower_arm"]
    RightForearm --> RightHand["right_hand"]
    
    LeftArm --> LeftForearm["left_lower_arm"]
    LeftForearm --> LeftHand["left_hand"]
```

**Sources:** [examples/humanoid.xml:63-139]()

### Advanced Features

| System | Components | Implementation |
|--------|------------|----------------|
| **Degrees of Freedom** | 27 total DOF | Root freejoint + articulated joints |
| **Actuators** | 21 motor actuators | Realistic gear ratios and force limits |
| **Cameras** | Multiple viewpoints | back, side, egocentric cameras |
| **Lighting** | Dynamic illumination | spotlight, trackcom lighting |
| **Materials** | Textured surfaces | body texture, grid floor material |
| **Joint Types** | Hinge joints with limits | Hip, knee, ankle, shoulder, elbow |

**Sources:** [examples/humanoid.xml:142-164](), [examples/humanoid.xml:61-67](), [examples/humanoid.xml:29-36]()

### Joint Configuration

```mermaid
graph LR
    subgraph "Lower Body"
        Abdomen["abdomen_x/y/z<br/>(torso joints)"] --> Hip["hip_x/y/z<br/>(leg attachment)"]
        Hip --> Knee["knee<br/>(single DOF)"]
        Knee --> Ankle["ankle_x/y<br/>(foot joints)"]
    end
    
    subgraph "Upper Body"
        Shoulder["shoulder1/2<br/>(arm attachment)"] --> Elbow["elbow<br/>(single DOF)"]
    end
    
    subgraph "Actuation"
        Motors["21 motor actuators<br/>(gear ratios 20-120)"] --> Abdomen
        Motors --> Hip
        Motors --> Knee
        Motors --> Ankle
        Motors --> Shoulder
        Motors --> Elbow
    end
```

**Sources:** [examples/humanoid.xml:76-87](), [examples/humanoid.xml:115-125](), [examples/humanoid.xml:142-164]()

## Model Loading Patterns

Both examples demonstrate different approaches to model definition and loading that work seamlessly with `MujocoViewer`:

### Inline XML Definition

The simple linkage uses an embedded XML string within Python code:

```mermaid
flowchart LR
    PyFile["simple_linkage.py"] --> XMLString["MODEL_XML<br/>(inline string)"]
    XMLString --> FromXML["mujoco.MjModel.from_xml_string()"]
    FromXML --> Viewer["MujocoViewer"]
```

**Sources:** [examples/simple_linkage.py:4-50,52]()

### External XML File

The humanoid model exists as a standalone XML file:

```mermaid
flowchart LR
    XMLFile["humanoid.xml"] --> FromFile["mujoco.MjModel.from_xml_path()"]
    FromFile --> Viewer["MujocoViewer"] 
```

**Sources:** [examples/humanoid.xml:1-166]()

## Visualization Capabilities Demonstrated

These models showcase different aspects of the viewer's rendering capabilities:

| Model Type | Visual Features | Technical Highlights |
|------------|----------------|---------------------|
| **Simple Linkage** | Color-coded materials, cylindrical geometries | Real-time constraint visualization |
| **Humanoid** | Textured surfaces, skybox environment, shadows | Multi-camera perspectives, complex lighting |

The examples prove that `MujocoViewer` scales effectively from educational demonstrations to research-grade simulations, maintaining smooth real-time rendering across this complexity range.

**Sources:** [examples/simple_linkage.py:9-13,15-16](), [examples/humanoid.xml:29-36,52-57,61-62]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_viewer/callbacks.py](mujoco_viewer/callbacks.py)
- [mujoco_viewer/mujoco_viewer.py](mujoco_viewer/mujoco_viewer.py)

</details>



This page provides complete API documentation for all classes, methods, and parameters available in the mujoco-python-viewer package. It covers the core `MujocoViewer` class interface, input handling system, and visualization capabilities.

For practical usage examples and tutorials, see [Usage Guide](#3). For detailed explanation of the underlying system architecture, see [Core Components](#2).

## Class Hierarchy and Inheritance

The API is structured around a main viewer class that inherits input handling capabilities:

```mermaid
classDiagram
    class Callbacks {
        +_key_callback(window, key, scancode, action, mods)
        +_cursor_pos_callback(window, xpos, ypos)
        +_mouse_button_callback(window, button, act, mods)
        +_scroll_callback(window, x_offset, y_offset)
        -_gui_lock: Lock
        -_paused: bool
        -_render_every_frame: bool
        -_contacts: bool
        -_joints: bool
        -_shadows: bool
    }
    
    class MujocoViewer {
        +__init__(model, data, mode, title, width, height, hide_menus)
        +render()
        +read_pixels(camid, depth)
        +add_marker(**marker_params)
        +add_line_to_fig(line_name, fig_idx)
        +add_data_to_line(line_name, line_data, fig_idx)
        +apply_perturbations()
        +close()
        +model: MjModel
        +data: MjData
        +cam: MjvCamera
        +scn: MjvScene
        +ctx: MjrContext
        +vopt: MjvOption
        +figs: List[MjvFigure]
    }
    
    Callbacks <|-- MujocoViewer
```

Sources: [mujoco_viewer/mujoco_viewer.py:12-23](), [mujoco_viewer/callbacks.py:11-40]()

## MujocoViewer Class API

### Constructor

The `MujocoViewer` class is initialized with MuJoCo model and data objects:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `mujoco.MjModel` | Required | MuJoCo model object |
| `data` | `mujoco.MjData` | Required | MuJoCo data object |
| `mode` | `str` | `'window'` | Rendering mode: `'window'` or `'offscreen'` |
| `title` | `str` | `"mujoco-python-viewer"` | Window title |
| `width` | `int` | `None` | Window width (defaults to monitor width) |
| `height` | `int` | `None` | Window height (defaults to monitor height) |
| `hide_menus` | `bool` | `False` | Whether to hide overlay menus |

Sources: [mujoco_viewer/mujoco_viewer.py:13-21]()

### Core Rendering Methods

```mermaid
graph TB
    subgraph "Rendering Methods"
        A["render()"] --> A1["Window Mode Only"]
        A --> A2["Updates Scene"]
        A --> A3["Renders Frame"]
        A --> A4["Handles Input"]
        
        B["read_pixels(camid, depth)"] --> B1["Offscreen Mode Only"]
        B --> B2["Returns Image Array"]
        B --> B3["Optional Depth Buffer"]
    end
    
    subgraph "Mode Selection"
        C["mode='window'"] --> A
        D["mode='offscreen'"] --> B
    end
    
    C --> C1["Interactive Display"]
    C --> C2["Real-time Input"]
    D --> D1["Headless Rendering"]
    D --> D2["Image Export"]
```

Sources: [mujoco_viewer/mujoco_viewer.py:380-479](), [mujoco_viewer/mujoco_viewer.py:343-378]()

#### `render()`

Renders the current frame for interactive window mode. This method:
- Updates the 3D scene with current physics state
- Processes input events and updates camera
- Renders markers and overlay information
- Displays 2D plotting figures
- Handles frame timing and simulation speed control

**Raises:** `NotImplementedError` if called in offscreen mode

Sources: [mujoco_viewer/mujoco_viewer.py:380-475]()

#### `read_pixels(camid=None, depth=False)`

Captures rendered frame data for offscreen mode.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `camid` | `int` | `None` | Camera ID to render from (-1 for free camera) |
| `depth` | `bool` | `False` | Whether to return depth buffer |

**Returns:** 
- If `depth=False`: `numpy.ndarray` of shape `(height, width, 3)` with RGB data
- If `depth=True`: Tuple of `(rgb_array, depth_array)`

**Raises:** `NotImplementedError` if called in window mode

Sources: [mujoco_viewer/mujoco_viewer.py:343-378]()

### Visualization and Marker Methods

```mermaid
graph LR
    subgraph "Marker System"
        A["add_marker(**kwargs)"] --> A1["Adds to _markers list"]
        A1 --> A2["_add_marker_to_scene(marker)"]
        A2 --> A3["Creates MjvGeom"]
        A3 --> A4["Added to scn.geoms"]
    end
    
    subgraph "Plotting System"
        B["add_line_to_fig(name, idx)"] --> B1["Creates line in figs[idx]"]
        C["add_data_to_line(name, data, idx)"] --> C1["Updates line data"]
        B1 --> D["MjvFigure Rendering"]
        C1 --> D
    end
```

Sources: [mujoco_viewer/mujoco_viewer.py:182-231](), [mujoco_viewer/mujoco_viewer.py:137-181]()

#### `add_marker(**marker_params)`

Adds a visual marker to the scene. Markers are temporary and cleared each frame.

**Common marker parameters:**
- `type`: Geometry type (e.g., `mujoco.mjtGeom.mjGEOM_BOX`)
- `size`: Size array `[x, y, z]`
- `pos`: Position array `[x, y, z]`
- `mat`: Rotation matrix (3x3)
- `rgba`: Color array `[r, g, b, a]`
- `label`: Text label string

Sources: [mujoco_viewer/mujoco_viewer.py:182-183](), [mujoco_viewer/mujoco_viewer.py:185-231]()

#### `add_line_to_fig(line_name, fig_idx=0)`

Creates a new plot line in the specified figure.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `line_name` | `str` | Required | Unique name for the line |
| `fig_idx` | `int` | `0` | Figure index (0-2) |

**Raises:** `Exception` if line name already exists or is empty

Sources: [mujoco_viewer/mujoco_viewer.py:137-160]()

#### `add_data_to_line(line_name, line_data, fig_idx=0)`

Updates data for an existing plot line.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `line_name` | `str` | Required | Name of existing line |
| `line_data` | `float` | Required | New data point to add |
| `fig_idx` | `int` | `0` | Figure index (0-2) |

**Raises:** `Exception` if line name doesn't exist

Sources: [mujoco_viewer/mujoco_viewer.py:161-181]()

### Physics and Simulation Methods

#### `apply_perturbations()`

Applies user-applied forces and perturbations to the simulation. This method:
- Clears previous applied forces
- Applies pose perturbations from mouse interactions
- Applies force perturbations from user input

Sources: [mujoco_viewer/mujoco_viewer.py:338-341]()

#### `close()`

Properly shuts down the viewer and frees resources:
- Sets `is_alive` to `False`
- Terminates GLFW context
- Frees MuJoCo rendering context

Sources: [mujoco_viewer/mujoco_viewer.py:476-479]()

## Input Handling API

The input system is implemented through callback methods in the `Callbacks` class:

```mermaid
graph TB
    subgraph "Input Events"
        A["GLFW Input Events"] --> B["Key Callback"]
        A --> C["Mouse Button Callback"] 
        A --> D["Cursor Position Callback"]
        A --> E["Scroll Callback"]
    end
    
    subgraph "Input Processing"
        B --> B1["Keyboard Shortcuts"]
        B1 --> B2["Camera Control"]
        B1 --> B3["Simulation Control"]
        B1 --> B4["Visualization Toggles"]
        
        C --> C1["Mouse Button States"]
        C1 --> C2["Object Selection"]
        C1 --> C3["Perturbation Setup"]
        
        D --> D1["Camera Movement"]
        D1 --> D2["Object Manipulation"]
        
        E --> E1["Camera Zoom"]
    end
    
    subgraph "State Updates"
        B2 --> F["Camera State"]
        B3 --> G["Simulation State"]
        B4 --> H["Visualization Options"]
        C2 --> I["Selection State"]
        C3 --> J["Perturbation State"]
        D1 --> F
        D2 --> J
        E1 --> F
    end
```

Sources: [mujoco_viewer/callbacks.py:41-323]()

### Keyboard Controls Reference

The complete keyboard control system is implemented in `_key_callback`:

| Key | Function | State Variable |
|-----|----------|----------------|
| `Tab` | Cycle cameras | `cam.fixedcamid` |
| `Space` | Pause/unpause simulation | `_paused` |
| `Right Arrow` | Advance one step when paused | `_advance_by_one_step` |
| `S` | Slow down simulation | `_run_speed` |
| `F` | Speed up simulation | `_run_speed` |
| `D` | Toggle render every frame | `_render_every_frame` |
| `T` | Capture screenshot | `_image_idx` |
| `C` | Toggle contact forces | `_contacts` |
| `J` | Toggle joint visualization | `_joints` |
| `E` | Cycle reference frames | `vopt.frame` |
| `H` | Toggle menu visibility | `_hide_menus` |
| `R` | Toggle transparency | `_transparent` |
| `G` | Toggle graph overlay | `_hide_graph` |
| `I` | Toggle inertia visualization | `_inertias` |
| `M` | Toggle center of mass | `_com` |
| `O` | Toggle shadows | `_shadows` |
| `V` | Toggle convex hull rendering | `_convex_hull_rendering` |
| `W` | Toggle wireframe | `_wire_frame` |
| `0-5` | Toggle geom groups | `vopt.geomgroup` |
| `Ctrl+S` | Save camera config | CONFIG_PATH |
| `Esc` | Quit application | Window close |

Sources: [mujoco_viewer/callbacks.py:41-152]()

### Mouse Controls Reference

Mouse interaction is handled through multiple callback methods:

```mermaid
graph LR
    subgraph "Mouse Events"
        A["Left Click"] --> A1["Camera Rotation"]
        A --> A2["Object Selection"]
        
        B["Right Click"] --> B1["Camera Translation"]
        B --> B2["Camera Tracking"]
        
        C["Double Click"] --> C1["Object Selection"]
        C --> C2["Camera Lookat"]
        
        D["Scroll"] --> D1["Camera Zoom"]
        
        E["Ctrl + Mouse"] --> E1["Force Perturbation"]
    end
    
    subgraph "Modifiers"
        F["Shift"] --> F1["Horizontal Movement"]
        G["Ctrl"] --> G1["Perturbation Mode"]
    end
```

Sources: [mujoco_viewer/callbacks.py:154-323]()

## Core Data Structures

The viewer manages several key MuJoCo data structures:

| Structure | Type | Purpose |
|-----------|------|---------|
| `model` | `mujoco.MjModel` | Physics model definition |
| `data` | `mujoco.MjData` | Simulation state data |
| `cam` | `mujoco.MjvCamera` | Camera configuration |
| `scn` | `mujoco.MjvScene` | 3D scene representation |
| `ctx` | `mujoco.MjrContext` | Rendering context |
| `vopt` | `mujoco.MjvOption` | Visualization options |
| `pert` | `mujoco.MjvPerturb` | Perturbation state |
| `figs` | `List[mujoco.MjvFigure]` | 2D plotting figures |

Sources: [mujoco_viewer/mujoco_viewer.py:70-90]()

## Configuration and Persistence

The viewer supports camera configuration persistence through YAML files:

```mermaid
graph LR
    A["CONFIG_PATH"] --> B["~/.config/mujoco_viewer/config.yaml"]
    B --> C["Camera Configuration"]
    C --> D["type, fixedcamid, trackbodyid"]
    C --> E["lookat, distance, azimuth, elevation"]
    F["Ctrl+S"] --> G["Save Current Camera"]
    H["Initialization"] --> I["Load Saved Camera"]
```

**Configuration parameters:**
- `type`: Camera type (free, fixed, tracking)
- `fixedcamid`: ID of fixed camera
- `trackbodyid`: ID of body to track
- `lookat`: Camera target position
- `distance`: Camera distance from target
- `azimuth`: Horizontal viewing angle
- `elevation`: Vertical viewing angle

Sources: [mujoco_viewer/mujoco_viewer.py:34-36](), [mujoco_viewer/mujoco_viewer.py:92-128](), [mujoco_viewer/callbacks.py:131-146]()

---

# Page: MujocoViewer API

# MujocoViewer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_viewer/mujoco_viewer.py](mujoco_viewer/mujoco_viewer.py)

</details>



This page provides comprehensive API documentation for the `MujocoViewer` class, which is the primary interface for visualizing MuJoCo physics simulations. This covers all public methods, initialization parameters, and configuration options available to users of the mujoco-python-viewer library.

For basic usage examples and tutorials, see [Basic Visualization](#3.1). For information about input handling and keyboard shortcuts, see [Input Controls Reference](#4.2).

## Class Overview

The `MujocoViewer` class serves as the main interface for rendering MuJoCo simulations in both interactive window mode and offscreen mode. It inherits from the `Callbacks` class to handle user input and provides methods for visualization, data plotting, and marker rendering.

```mermaid
classDiagram
    class MujocoViewer {
        +model: MjModel
        +data: MjData
        +render_mode: str
        +is_alive: bool
        +window: GLFWwindow
        +cam: MjvCamera
        +scn: MjvScene
        +ctx: MjrContext
        +vopt: MjvOption
        +pert: MjvPerturb
        +figs: List[MjvFigure]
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
        +_key_callback()
        +_mouse_button_callback()
        +_cursor_pos_callback()
        +_scroll_callback()
    }
    
    MujocoViewer --|> Callbacks
    MujocoViewer --> "1" MjModel
    MujocoViewer --> "1" MjData
    MujocoViewer --> "1" MjvCamera
    MujocoViewer --> "1" MjvScene
    MujocoViewer --> "1" MjrContext
    MujocoViewer --> "3" MjvFigure
```

Sources: [mujoco_viewer/mujoco_viewer.py:12-136]()

## Constructor

### `__init__(model, data, mode='window', title="mujoco-python-viewer", width=None, height=None, hide_menus=False)`

Initializes a new MujocoViewer instance for visualizing MuJoCo simulations.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `mujoco.MjModel` | Required | MuJoCo model containing the simulation definition |
| `data` | `mujoco.MjData` | Required | MuJoCo data structure containing simulation state |
| `mode` | `str` | `'window'` | Rendering mode: `'window'` for interactive display, `'offscreen'` for headless rendering |
| `title` | `str` | `"mujoco-python-viewer"` | Window title (only applies to window mode) |
| `width` | `int` | `None` | Window width in pixels (defaults to monitor width) |
| `height` | `int` | `None` | Window height in pixels (defaults to monitor height) |
| `hide_menus` | `bool` | `False` | Whether to hide overlay menus by default |

**Raises:**
- `NotImplementedError`: If mode is not `'window'` or `'offscreen'`

The constructor performs several initialization steps:
1. Sets up GLFW window and OpenGL context
2. Creates MuJoCo visualization objects (`MjvCamera`, `MjvScene`, `MjrContext`, etc.)
3. Initializes figure objects for 2D plotting
4. Loads camera configuration from YAML file if available
5. Registers input callbacks for window mode

Sources: [mujoco_viewer/mujoco_viewer.py:13-136]()

## Rendering Methods

### `render()`

Renders the current simulation state to the window. This method should be called in the main simulation loop for interactive visualization.

**Raises:**
- `NotImplementedError`: If called in offscreen mode
- `Exception`: If GLFW window does not exist

The rendering process includes:
1. Scene updates with current simulation data
2. Marker rendering
3. Overlay text rendering
4. Figure/plot rendering
5. Buffer swapping for display

The method handles different rendering scenarios:
- **Paused mode**: Continuous rendering until unpaused
- **Real-time mode**: Frame rate controlled by `_run_speed` and `_render_every_frame` settings
- **Step mode**: Single frame rendering when advancing by one step

Sources: [mujoco_viewer/mujoco_viewer.py:380-475]()

### `read_pixels(camid=None, depth=False)`

Captures the current frame as pixel data for offscreen rendering scenarios.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `camid` | `int` | `None` | Camera ID to use (-1 for free camera, positive for fixed cameras) |
| `depth` | `bool` | `False` | Whether to return depth information along with RGB |

**Returns:**
- If `depth=False`: `numpy.ndarray` of shape `(height, width, 3)` with RGB values
- If `depth=True`: Tuple of `(rgb_array, depth_array)` where depth has shape `(height, width, 1)`

**Raises:**
- `NotImplementedError`: If called in window mode

Sources: [mujoco_viewer/mujoco_viewer.py:343-378]()

## Visualization Methods

### `add_marker(**marker_params)`

Adds a visual marker to the scene for the next render call. Markers are temporary and cleared after each frame.

**Parameters:**
- `**marker_params`: Arbitrary keyword arguments corresponding to `mjtGeom` fields

Common marker parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `type` | `mujoco.mjtGeom` | Geometry type (e.g., `mjGEOM_SPHERE`, `mjGEOM_BOX`) |
| `pos` | `array-like` | Position in world coordinates |
| `size` | `array-like` | Size dimensions |
| `rgba` | `array-like` | Color and transparency `[r, g, b, a]` |
| `mat` | `array-like` | 3x3 rotation matrix |
| `label` | `str` | Text label for the marker |

Example usage:
```python
viewer.add_marker(
    type=mujoco.mjtGeom.mjGEOM_SPHERE,
    pos=[1.0, 0.0, 0.5],
    size=[0.1, 0.1, 0.1],
    rgba=[1.0, 0.0, 0.0, 0.8]
)
```

Sources: [mujoco_viewer/mujoco_viewer.py:182-231]()

## Plotting Methods

### `add_line_to_fig(line_name, fig_idx=0)`

Creates a new line plot in the specified figure for real-time data visualization.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `line_name` | `str` | Required | Unique identifier for the line |
| `fig_idx` | `int` | `0` | Figure index (0-2) |

**Raises:**
- `AssertionError`: If `line_name` is not a string
- `Exception`: If line name is empty or already exists

Sources: [mujoco_viewer/mujoco_viewer.py:137-160]()

### `add_data_to_line(line_name, line_data, fig_idx=0)`

Adds a new data point to an existing line plot. Data points are stored in a rolling buffer with automatic scrolling.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `line_name` | `str` | Required | Name of the line (must exist) |
| `line_data` | `float` | Required | Y-value for the new data point |
| `fig_idx` | `int` | `0` | Figure index (0-2) |

**Raises:**
- `Exception`: If line name doesn't exist

Sources: [mujoco_viewer/mujoco_viewer.py:161-181]()

## Control Methods

### `apply_perturbations()`

Applies any active perturbations to the simulation. This includes forces and poses modified through mouse interactions.

This method:
1. Clears existing applied forces
2. Applies pose perturbations via `mjv_applyPerturbPose`
3. Applies force perturbations via `mjv_applyPerturbForce`

Sources: [mujoco_viewer/mujoco_viewer.py:338-342]()

### `close()`

Properly shuts down the viewer and releases resources.

This method:
1. Sets `is_alive` to `False`
2. Terminates GLFW
3. Frees the MuJoCo rendering context

Sources: [mujoco_viewer/mujoco_viewer.py:476-480]()

## Internal Architecture

The MujocoViewer maintains several key data structures that work together to provide visualization capabilities:

```mermaid
graph TB
    subgraph "GLFW Layer"
        Window["window: GLFWwindow"]
        Callbacks["Input Callbacks"]
    end
    
    subgraph "MuJoCo Rendering"
        Context["ctx: MjrContext"]
        Scene["scn: MjvScene"]
        Camera["cam: MjvCamera"]
        Options["vopt: MjvOption"]
        Viewport["viewport: MjrRect"]
    end
    
    subgraph "Data Visualization"
        Figures["figs: List[MjvFigure]"]
        Markers["_markers: List[dict]"]
        Overlay["_overlay: dict"]
    end
    
    subgraph "Physics Integration"
        Model["model: MjModel"]
        Data["data: MjData"]
        Perturbations["pert: MjvPerturb"]
    end
    
    Window --> Context
    Callbacks --> Camera
    Callbacks --> Perturbations
    
    Context --> Scene
    Scene --> Camera
    Scene --> Options
    Scene --> Viewport
    
    Model --> Scene
    Data --> Scene
    Perturbations --> Scene
    
    Markers --> Scene
    Figures --> Context
    Overlay --> Context
```

Sources: [mujoco_viewer/mujoco_viewer.py:70-136]()

## Configuration and State Management

The viewer automatically manages camera configuration through a YAML file stored at `~/.config/mujoco_viewer/config.yaml`. This includes:

- Camera type (`mjCAMERA_FREE`, `mjCAMERA_FIXED`, `mjCAMERA_TRACKING`)
- Camera parameters (position, orientation, distance, etc.)
- View settings that persist between sessions

The configuration system supports:

| Setting | Type | Description |
|---------|------|-------------|
| `type` | `int` | Camera type enumeration |
| `fixedcamid` | `int` | Fixed camera ID for fixed camera mode |
| `trackbodyid` | `int` | Body ID for tracking camera mode |
| `lookat` | `list` | Look-at point in world coordinates |
| `distance` | `float` | Camera distance from target |
| `azimuth` | `float` | Horizontal rotation angle |
| `elevation` | `float` | Vertical rotation angle |

Sources: [mujoco_viewer/mujoco_viewer.py:92-128]()

## Thread Safety and Synchronization

The viewer includes thread synchronization mechanisms through the `_gui_lock` attribute inherited from the `Callbacks` class. Critical rendering operations are protected to ensure thread safety when the viewer is used in multi-threaded applications.

The main synchronization points occur during:
- Scene updates
- Marker additions
- Rendering operations
- Overlay updates

Sources: [mujoco_viewer/mujoco_viewer.py:401-443]()

---

# Page: Input Controls Reference

# Input Controls Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mujoco_viewer/callbacks.py](mujoco_viewer/callbacks.py)

</details>



This document provides a complete reference for all keyboard shortcuts, mouse controls, and input handling capabilities in mujoco-python-viewer. It covers the interactive controls available during simulation visualization and explains how user inputs are processed by the system.

For information about the overall MujocoViewer API, see [MujocoViewer API](#4.1). For usage examples of these controls in context, see [Basic Visualization](#3.1).

## Input Processing Architecture

The input handling system is implemented through the `Callbacks` class, which registers event handlers with GLFW for keyboard, mouse, and scroll events. All input processing occurs within callback functions that modify viewer state and MuJoCo visualization parameters.

### Input Flow Diagram

```mermaid
graph TD
    subgraph "Hardware Input"
        A["Keyboard Events"]
        B["Mouse Events"] 
        C["Scroll Events"]
    end
    
    subgraph "GLFW Event System"
        D["glfw.set_key_callback"]
        E["glfw.set_cursor_pos_callback"]
        F["glfw.set_mouse_button_callback"]
        G["glfw.set_scroll_callback"]
    end
    
    subgraph "Callbacks Class Methods"
        H["_key_callback"]
        I["_cursor_pos_callback"]
        J["_mouse_button_callback"]
        K["_scroll_callback"]
    end
    
    subgraph "State Updates"
        L["Viewer State Variables"]
        M["MuJoCo Visualization Options"]
        N["Camera Parameters"]
        O["Simulation Controls"]
    end
    
    A --> D
    B --> E
    B --> F
    C --> G
    
    D --> H
    E --> I
    F --> J
    G --> K
    
    H --> L
    H --> M
    H --> N
    H --> O
    
    I --> N
    J --> N
    J --> L
    K --> N
```

*Sources: [mujoco_viewer/callbacks.py:11-323]()*

## Keyboard Controls

All keyboard controls are handled by the `_key_callback` method and are activated on key release events unless otherwise specified.

### Simulation Control

| Key | Function | Description |
|-----|----------|-------------|
| `Space` | Pause/Resume | Toggle simulation pause state |
| `Right Arrow` | Step Forward | Advance simulation by one step (when paused) |
| `S` | Slow Down | Decrease simulation speed by factor of 2 |
| `F` | Speed Up | Increase simulation speed by factor of 2 |
| `D` | Toggle Frame Rendering | Enable/disable rendering every frame |
| `Esc` | Quit | Close viewer window and exit |

*Sources: [mujoco_viewer/callbacks.py:54-68](), [mujoco_viewer/callbacks.py:148-151]()*

### Camera Control

| Key | Function | Description |
|-----|----------|-------------|
| `Tab` | Switch Camera | Cycle through fixed cameras, then free camera |
| `Ctrl+S` | Save Camera Config | Save current camera configuration to YAML file |

*Sources: [mujoco_viewer/callbacks.py:47-52](), [mujoco_viewer/callbacks.py:131-146]()*

### Visualization Options

| Key | Function | Description |
|-----|----------|-------------|
| `C` | Contact Forces | Toggle display of contact points and forces |
| `J` | Joints | Toggle joint visualization |
| `E` | Frame Type | Cycle through different frame visualization modes |
| `R` | Transparency | Toggle transparent rendering of all geometries |
| `I` | Inertias | Toggle inertia visualization |
| `M` | Center of Mass | Toggle center of mass visualization |
| `O` | Shadows | Toggle shadow rendering |
| `V` | Convex Hulls | Toggle convex hull rendering |
| `W` | Wireframe | Toggle wireframe rendering mode |

*Sources: [mujoco_viewer/callbacks.py:78-127]()*

### Interface Control

| Key | Function | Description |
|-----|----------|-------------|
| `H` | Toggle Menu | Show/hide overlay help menu |
| `Alt` | Menu Visibility | Hold to show menu, release to hide |
| `G` | Toggle Graph | Show/hide graph overlay |
| `T` | Screenshot | Capture and save screenshot to `/tmp/frame_XXXXXXX.png` |

*Sources: [mujoco_viewer/callbacks.py:92-106](), [mujoco_viewer/callbacks.py:70-77]()*

### Geometry Group Visibility

| Key | Function | Description |
|-----|----------|-------------|
| `0`-`5` | Toggle Groups | Toggle visibility of geometry groups 0-5 |

*Sources: [mujoco_viewer/callbacks.py:129-130]()*

## Mouse Controls

Mouse interactions provide intuitive camera control and object manipulation capabilities. The behavior depends on which buttons are pressed and whether modifier keys are held.

### Mouse Interaction Modes

```mermaid
graph TD
    subgraph "Mouse Button States"
        A["Left Button Pressed"]
        B["Right Button Pressed"] 
        C["No Buttons Pressed"]
    end
    
    subgraph "Modifier Keys"
        D["Shift Held"]
        E["Ctrl Held"]
        F["No Modifiers"]
    end
    
    subgraph "Camera Actions"
        G["mjMOUSE_ROTATE_H"]
        H["mjMOUSE_ROTATE_V"]
        I["mjMOUSE_MOVE_H"]
        J["mjMOUSE_MOVE_V"]
        K["mjMOUSE_ZOOM"]
    end
    
    subgraph "Perturbation Actions"
        L["mjPERT_ROTATE"]
        M["mjPERT_TRANSLATE"]
    end
    
    A --> F --> H
    A --> D --> G
    B --> F --> J
    B --> D --> I
    C --> K
    
    A --> E --> L
    B --> E --> M
```

*Sources: [mujoco_viewer/callbacks.py:154-193]()*

### Basic Mouse Operations

| Action | Function | Description |
|--------|----------|-------------|
| Left Drag | Camera Rotation | Rotate camera vertically (or horizontally with Shift) |
| Right Drag | Camera Translation | Move camera vertically (or horizontally with Shift) |
| Scroll Wheel | Zoom | Zoom camera in/out |
| Left Double-Click | Select Object | Select body for perturbation |
| Right Double-Click | Set Lookat | Set camera focus point |
| Right Double-Click + Ctrl | Track Object | Enable camera tracking of selected body |

*Sources: [mujoco_viewer/callbacks.py:194-318](), [README.md:48-49]()*

### Force Application

When an object is selected (via double-click) and `Ctrl` is held:

| Action | Function | Description |
|--------|----------|-------------|
| Ctrl + Left Drag | Apply Torque | Apply rotational forces to selected object |
| Ctrl + Right Drag | Apply Force | Apply translational forces to selected object |

*Sources: [mujoco_viewer/callbacks.py:225-239](), [README.md:48]()*

## Input State Management

The `Callbacks` class maintains several internal state variables to track input conditions and user preferences.

### State Variables

```mermaid
graph LR
    subgraph "Mouse State"
        A["_button_left_pressed"]
        B["_button_right_pressed"]
        C["_last_mouse_x"]
        D["_last_mouse_y"]
        E["_left_double_click_pressed"]
        F["_right_double_click_pressed"]
    end
    
    subgraph "Simulation State"
        G["_paused"]
        H["_run_speed"]
        I["_advance_by_one_step"]
        J["_render_every_frame"]
    end
    
    subgraph "Visualization State"
        K["_contacts"]
        L["_joints"]
        M["_shadows"]
        N["_wire_frame"]
        O["_transparent"]
        P["_inertias"]
        Q["_com"]
    end
    
    subgraph "Interface State"
        R["_hide_menus"]
        S["_hide_graph"]
        T["_image_idx"]
    end
```

*Sources: [mujoco_viewer/callbacks.py:13-39]()*

## Double-Click Detection

The system implements custom double-click detection with timing thresholds to distinguish between single clicks and double-clicks for object selection and camera control.

### Double-Click Timing

| Parameter | Value | Description |
|-----------|-------|-------------|
| Minimum Time | 0.01 seconds | Minimum time between clicks |
| Maximum Time (Left) | 0.3 seconds | Maximum time for left double-click |
| Maximum Time (Right) | 0.2 seconds | Maximum time for right double-click |

*Sources: [mujoco_viewer/callbacks.py:202-223]()*

## Configuration Persistence

The viewer supports saving and loading camera configurations using YAML format. Camera settings are saved to a configurable path when `Ctrl+S` is pressed.

### Saved Camera Parameters

- Camera type (`mjCAMERA_FREE`, `mjCAMERA_FIXED`, `mjCAMERA_TRACKING`)
- Fixed camera ID
- Track body ID  
- Look-at point coordinates
- Distance from target
- Azimuth angle
- Elevation angle

*Sources: [mujoco_viewer/callbacks.py:132-146]()*

## Thread Safety

Input handling uses a threading lock (`_gui_lock`) to ensure thread-safe access to MuJoCo data structures during camera movements and perturbations, preventing race conditions between input processing and rendering.

*Sources: [mujoco_viewer/callbacks.py:13](), [mujoco_viewer/callbacks.py:172-189]()*

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



This document provides an overview of the development infrastructure for the mujoco-python-viewer project, covering the build system, dependency management, and development workflows. It serves as an entry point for contributors and maintainers working on the project itself.

For detailed setup instructions, see [Project Setup](#5.1). For information about automated workflows, see [CI/CD Pipeline](#5.2). For contribution guidelines and best practices, see [Contributing Guidelines](#5.3).

## Development Overview

The mujoco-python-viewer project is structured as a Python package with a standard setuptools-based build system. The development infrastructure focuses on maintaining code quality through automated formatting and providing a streamlined package distribution pipeline.

The project follows Python packaging best practices with clear dependency specification, version management, and build artifact handling. Development workflows are designed to minimize manual overhead while ensuring consistent code formatting and reliable releases.

## Package Architecture and Dependencies

The package is built using setuptools with a straightforward dependency tree that minimizes external requirements while providing full MuJoCo visualization capabilities.

### Package Dependency Structure

```mermaid
graph TB
    subgraph "Core Package"
        A[setup.py] --> B["mujoco-python-viewer"]
        B --> C["find_packages()"]
    end
    
    subgraph "Runtime Dependencies"
        D["mujoco >= 2.1.5"] --> E["Physics Engine"]
        F["glfw >= 2.5.0"] --> G["Window Management"]
        H["imageio"] --> I["Image I/O"]
        J["pyyaml"] --> K["Configuration"]
    end
    
    subgraph "Python Requirements"
        L["python >= 3.6"] --> M["Python 3.6+"]
        M --> N["Python 3.7+"]
        M --> O["Python 3 Only"]
    end
    
    B --> D
    B --> F
    B --> H
    B --> J
    B --> L
    
    subgraph "Package Metadata"
        P["VERSION = '0.1.4'"]
        Q["author = 'Rohan P. Singh'"]
        R["url = 'github.com/rohanpsingh/mujoco-python-viewer'"]
    end
    
    A --> P
    A --> Q
    A --> R
```

Sources: [setup.py:1-33]()

### Build System Configuration

The build system configuration in `setup.py` defines the package structure and metadata required for distribution:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Package Discovery | `find_packages()` | Automatically discovers package modules |
| Version Management | `VERSION = '0.1.4'` | Centralized version definition |
| Dependency Specification | `INSTALL_REQUIRES` tuple | Runtime dependency declarations |
| Python Compatibility | `python_requires='>=3.6'` | Minimum Python version enforcement |
| Package Metadata | Classifiers | PyPI categorization and compatibility |

The package uses a minimal configuration approach, with `zip_safe=False` to ensure proper installation and `packages=find_packages()` for automatic module discovery.

Sources: [setup.py:5-32]()

## Development Artifact Management

The project uses standard Python development practices for managing build artifacts and development files through version control exclusions.

### Build Artifact Exclusion Strategy

```mermaid
graph LR
    subgraph "Version Control"
        A[".gitignore"] --> B["Exclusion Rules"]
    end
    
    subgraph "Build Artifacts"
        C["build/"] --> D["setuptools build output"]
        E["dist/"] --> F["Distribution packages"]
        G["*.egg-info"] --> H["Package metadata"]
    end
    
    subgraph "Runtime Artifacts"
        I["__pycache__"] --> J["Compiled Python bytecode"]
        K["MUJOCO_LOG.TXT"] --> L["MuJoCo runtime logs"]
        M["*~"] --> N["Temporary editor files"]
    end
    
    B --> C
    B --> E
    B --> G
    B --> I
    B --> K
    B --> M
```

Sources: [.gitignore:1-7]()

The `.gitignore` configuration ensures that development and build artifacts are excluded from version control:

- **Build Artifacts**: `build/`, `dist/`, `*.egg-info` directories created during package building
- **Runtime Cache**: `mujoco_viewer/__pycache__` Python bytecode cache specific to the package
- **Application Logs**: `mujoco_viewer/MUJOCO_LOG.TXT` MuJoCo runtime log files
- **Editor Files**: `*~` temporary files created by text editors

This exclusion strategy keeps the repository clean while allowing local development artifacts to exist without interference.

Sources: [.gitignore:2-6]()

## Development Infrastructure Components

The development infrastructure consists of several key components that work together to support the development lifecycle:

### Development Environment Setup

The project requires a Python 3.6+ environment with the ability to install OpenGL-dependent packages. The dependency on `mujoco >= 2.1.5` requires proper MuJoCo installation, while `glfw >= 2.5.0` needs system-level OpenGL support.

### Package Distribution Pipeline

The `setup.py` configuration supports standard Python packaging workflows:

- **Local Development**: `pip install -e .` for editable installs
- **Package Building**: `python setup.py sdist bdist_wheel` for distribution packages  
- **PyPI Distribution**: Compatible with standard upload tools like `twine`

### Code Quality Management

The project structure supports automated code quality tools through the standardized package layout discovered by `find_packages()`. This enables consistent application of formatting, linting, and testing tools across the codebase.

Sources: [setup.py:14-32]()

## Related Development Topics

This overview provides the foundation for understanding the mujoco-python-viewer development infrastructure. For specific development tasks:

- **[Project Setup](#5.1)**: Detailed instructions for setting up a development environment
- **[CI/CD Pipeline](#5.2)**: Documentation of automated workflows for testing and deployment  
- **[Contributing Guidelines](#5.3)**: Best practices and requirements for contributing to the project

The development infrastructure is designed to be straightforward and follow Python community standards, making it accessible for contributors while maintaining code quality and reliable distribution capabilities.

---

# Page: Project Setup

# Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [mujoco_viewer/__init__.py](mujoco_viewer/__init__.py)
- [setup.py](setup.py)

</details>



This document covers setting up a development environment for the mujoco-python-viewer project, including understanding the project structure, dependencies, and build configuration. This guide is intended for contributors and developers who want to work on the mujoco-python-viewer codebase itself.

For information about installing and using the package as an end user, see [Installation and Quick Start](#1.1). For details about the CI/CD workflows, see [CI/CD Pipeline](#5.2).

## Prerequisites and Dependencies

The mujoco-python-viewer project requires Python 3.6 or higher and several key dependencies for physics simulation, windowing, and rendering.

### Core Dependencies

The project's dependencies are defined in [setup.py:7-12]() and include:

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `mujoco` | >= 2.1.5 | Physics simulation engine |
| `glfw` | >= 2.5.0 | Cross-platform windowing and input |
| `imageio` | (latest) | Image I/O operations |
| `pyyaml` | (latest) | YAML configuration file support |

### Python Version Support

The project supports Python 3.6 and above, as specified in [setup.py:24]() and [setup.py:26-29](). The supported versions include:
- Python 3.6
- Python 3.7  
- Python 3 (3.8+)

**Dependency Architecture**
```mermaid
graph TB
    subgraph "mujoco-python-viewer"
        A["setup.py"]
        B["mujoco_viewer package"]
    end
    
    subgraph "Core Dependencies"
        C["mujoco >= 2.1.5"]
        D["glfw >= 2.5.0"] 
        E["imageio"]
        F["pyyaml"]
    end
    
    subgraph "System Integration"
        G["MuJoCo Physics Engine"]
        H["OpenGL Rendering"]
        I["GLFW Window System"]
        J["YAML Config Files"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> G
    D --> I
    E --> H
    F --> J
```

Sources: [setup.py:7-12]()

## Development Environment Setup

### Repository Structure

The project follows a standard Python package layout with automated build and distribution configuration.

**Project File Structure**
```mermaid
graph TB
    subgraph "Root Directory"
        A["setup.py"]
        B[".gitignore"]
        C["README.md"]
    end
    
    subgraph "mujoco_viewer Package"
        D["mujoco_viewer/__init__.py"]
        E["mujoco_viewer/mujoco_viewer.py"]
        F["mujoco_viewer/__pycache__/"]
        G["mujoco_viewer/MUJOCO_LOG.TXT"]
    end
    
    subgraph "Build Artifacts (Ignored)"
        H["build/"]
        I["dist/"]
        J["*.egg-info"]
    end
    
    A --> D
    D --> E
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
```

Sources: [setup.py:23](), [.gitignore:1-7](), [mujoco_viewer/__init__.py:1]()

### Local Development Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/rohanpsingh/mujoco-python-viewer.git
   cd mujoco-python-viewer
   ```

2. **Install in development mode:**
   ```bash
   pip install -e .
   ```

3. **Verify installation:**
   ```python
   from mujoco_viewer import MujocoViewer
   ```

### Build Artifacts and Gitignore

The [.gitignore:1-7]() file excludes several categories of files from version control:

- **Temporary files:** `*~` 
- **Build directories:** `build/`, `dist/`
- **Python packaging:** `*.egg-info`
- **Runtime artifacts:** `mujoco_viewer/__pycache__`, `mujoco_viewer/MUJOCO_LOG.TXT`

Sources: [.gitignore:1-7]()

## Package Configuration

### Setup.py Configuration

The [setup.py]() file defines the package metadata and build configuration:

| Configuration | Value | Location |
|---------------|-------|----------|
| Package Name | `mujoco-python-viewer` | [setup.py:15]() |
| Version | `0.1.4` | [setup.py:5]() |
| Author | Rohan P. Singh | [setup.py:17]() |
| Repository URL | GitHub repository | [setup.py:19]() |
| Description | Interactive renderer for MuJoCo Python | [setup.py:20-21]() |

### Package Discovery

The project uses `find_packages()` from setuptools to automatically discover Python packages in the directory structure, as specified in [setup.py:23](). This ensures that the `mujoco_viewer` package and any sub-packages are included in the distribution.

**Package Import Structure**
```mermaid
graph LR
    subgraph "Package Entry Point"
        A["mujoco_viewer.__init__.py"]
    end
    
    subgraph "Core Module"
        B["mujoco_viewer.mujoco_viewer"]
        C["MujocoViewer class"]
    end
    
    subgraph "Public API"
        D["from mujoco_viewer import MujocoViewer"]
    end
    
    A --> B
    B --> C
    A --> D
    C --> D
```

Sources: [setup.py:23](), [mujoco_viewer/__init__.py:1]()

## Dependency Analysis

### MuJoCo Integration

The `mujoco >= 2.1.5` requirement ensures compatibility with the modern Python bindings for MuJoCo. This version requirement is specified in [setup.py:8]() and represents the minimum version that provides the necessary Python API features.

### GLFW Windowing

The `glfw >= 2.5.0` dependency handles cross-platform window creation and input management. This version requirement in [setup.py:9]() ensures compatibility with modern OpenGL contexts and input handling.

### Supporting Libraries

- **imageio:** Handles image I/O operations for screenshots and offscreen rendering
- **pyyaml:** Enables YAML configuration file support for camera presets and settings persistence

### Python Compatibility

The package maintains compatibility with Python 3.6+ as defined in [setup.py:24](), with specific classifier declarations for Python 3.6, 3.7, and Python 3 generally in [setup.py:26-29]().

Sources: [setup.py:7-12](), [setup.py:24](), [setup.py:26-29]()

## Build and Distribution

### Package Metadata

The setuptools configuration in [setup.py:14-32]() defines:
- Package discovery via `find_packages()`
- Dependency management through `install_requires`
- Python version constraints
- Package classifiers for PyPI
- Distribution settings (`zip_safe=False`)

### Development Workflow

The project structure supports standard Python development workflows:
1. Install dependencies via pip
2. Use setuptools for building distributions
3. Git-based version control with appropriate ignores
4. Standard Python package import structure

Sources: [setup.py:14-32](), [.gitignore:1-7](), [mujoco_viewer/__init__.py:1]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autopep8.yml](.github/workflows/autopep8.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)

</details>



This document covers the automated workflows used for continuous integration and continuous deployment in the mujoco-python-viewer project. The CI/CD pipeline consists of two main GitHub Actions workflows that handle code quality maintenance and package distribution.

For information about project setup and development environment, see [Project Setup](#5.1). For contributing guidelines and development practices, see [Contributing Guidelines](#5.3).

## Pipeline Overview

The mujoco-python-viewer project uses GitHub Actions to automate two critical development processes: code formatting and package publishing. These workflows ensure code quality standards and streamline the release process.

```mermaid
graph LR
    A["Push to Repository"] --> B["autopep8.yml"]
    B --> C["Code Formatting"]
    C --> D["Automated PR Creation"]
    
    E["GitHub Release"] --> F["python-publish.yml"]
    F --> G["Package Build"]
    G --> H["PyPI Publication"]
    
    I["Developer"] --> A
    I --> E
    
    D --> J["Code Review"]
    H --> K["Public Package"]
```

**Workflow Execution Flow**

The pipeline operates through two distinct triggers and execution paths, each serving a specific purpose in the development lifecycle.

Sources: [.github/workflows/autopep8.yml:1-23](), [.github/workflows/python-publish.yml:1-38]()

## Code Formatting Workflow

The `autopep8.yml` workflow maintains code quality by automatically formatting Python code according to PEP 8 standards. This workflow runs on every push to the repository and creates pull requests with formatting fixes when needed.

### Workflow Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| **Trigger** | `on: push` | Executes on any push to repository |
| **Runner** | `ubuntu-latest` | Linux environment for execution |
| **Action Version** | `peter-evans/autopep8@v2.0.0` | Specific autopep8 action version |

### Execution Steps

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub Repository"
    participant Action as "autopep8 Action"
    participant PR as "Pull Request"
    
    Dev->>GH: "Push code changes"
    GH->>Action: "Trigger autopep8.yml"
    Action->>Action: "Checkout repository"
    Action->>Action: "Run autopep8 --recursive --in-place ."
    Action->>PR: "Create Pull Request"
    PR->>GH: "autopep8-patches branch"
    GH->>Dev: "Notify reviewer: rohanpsingh"
```

**Automated Code Formatting Process**

The workflow uses the `--recursive --in-place` arguments to format all Python files in the repository tree and applies changes directly to the files.

### Pull Request Configuration

The workflow creates pull requests with specific metadata when formatting changes are detected:

- **Branch**: `autopep8-patches`
- **Title**: "Fixes by autopep8 action"
- **Labels**: `autopep8`, `automated pr`
- **Reviewer**: `rohanpsingh`
- **Base Branch**: `${{ github.head_ref }}`
- **Auto-delete**: Branch deleted after merge

Sources: [.github/workflows/autopep8.yml:1-23]()

## Package Publishing Workflow

The `python-publish.yml` workflow handles automated package distribution to PyPI when new releases are published. This workflow ensures that released versions are immediately available for installation via `pip`.

### Trigger and Permissions

The workflow activates only on published releases and operates with read-only content permissions for security:

```yaml
on:
  release:
    types: [published]

permissions:
  contents: read
```

### Build and Deployment Process

```mermaid
graph TD
    A["Release Published"] --> B["actions/checkout@v3"]
    B --> C["actions/setup-python@v3"]
    C --> D["Install build dependencies"]
    D --> E["python -m build"]
    E --> F["pypa/gh-action-pypi-publish"]
    F --> G["PyPI Package Available"]
    
    H["PYPI_API_TOKEN"] --> F
    
    D --> D1["pip install build"]
    C --> C1["Python 3.x setup"]
```

**Package Build and Publication Workflow**

### Deployment Steps

| Step | Action | Purpose |
|------|--------|---------|
| **1** | `actions/checkout@v3` | Retrieve source code |
| **2** | `actions/setup-python@v3` | Configure Python 3.x environment |
| **3** | Install dependencies | Install `build` package via pip |
| **4** | `python -m build` | Create source and wheel distributions |
| **5** | `pypa/gh-action-pypi-publish` | Upload package to PyPI |

### Authentication and Security

The publishing process uses token-based authentication with PyPI:
- **Authentication Method**: `__token__` user with API token
- **Secret**: `${{ secrets.PYPI_API_TOKEN }}` stored in repository secrets
- **Action Version**: `pypa/gh-action-pypi-publish@27b31702a0e7fc50959f5ad993c78deac1bdfc29`

Sources: [.github/workflows/python-publish.yml:1-38]()

## Workflow Dependencies and Actions

The CI/CD pipeline relies on several third-party GitHub Actions and tools to function properly.

### External Actions Used

```mermaid
graph TB
    subgraph "Code Formatting Pipeline"
        A1["actions/checkout@v2"] --> A2["peter-evans/autopep8@v2.0.0"]
        A2 --> A3["peter-evans/create-pull-request@v4.1.1"]
    end
    
    subgraph "Publishing Pipeline"
        B1["actions/checkout@v3"] --> B2["actions/setup-python@v3"]
        B2 --> B3["pypa/gh-action-pypi-publish@27b31702a0e7fc50959f5ad993c78deac1bdfc29"]
    end
    
    subgraph "Python Tools"
        C1["autopep8"] --> C2["python -m build"]
        C2 --> C3["twine (via gh-action-pypi-publish)"]
    end
    
    A2 --> C1
    B2 --> C2
    B3 --> C3
```

**CI/CD Action Dependencies**

### Version Management

| Component | Version | Update Policy |
|-----------|---------|---------------|
| `autopep8` action | `v2.0.0` | Pinned for stability |
| `create-pull-request` | `v4.1.1` | Pinned for stability |
| `checkout` (formatting) | `v2` | Major version pinned |
| `checkout` (publishing) | `v3` | Major version pinned |
| `setup-python` | `v3` | Major version pinned |
| `gh-action-pypi-publish` | Commit hash | SHA pinned for security |

The publishing workflow uses commit SHA pinning for the PyPI publish action to ensure maximum security and reproducibility.

Sources: [.github/workflows/autopep8.yml:8-13](), [.github/workflows/python-publish.yml:22-37]()

## Pipeline Configuration Files

Both workflows are defined in YAML files located in the `.github/workflows/` directory and follow GitHub Actions syntax and conventions.

### File Structure

```
.github/
└── workflows/
    ├── autopep8.yml          # Code formatting automation
    └── python-publish.yml    # Package publishing automation
```

### Workflow Naming Convention

- **autopep8.yml**: `name: Format python code`
- **python-publish.yml**: `name: Upload Python Package`

These descriptive names appear in the GitHub Actions interface and help identify workflow purposes in the repository's Actions tab.

Sources: [.github/workflows/autopep8.yml:1](), [.github/workflows/python-publish.yml:9]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autopep8.yml](.github/workflows/autopep8.yml)
- [LICENSE](LICENSE)

</details>



This document provides guidelines for contributing to the mujoco-python-viewer project. It covers code style requirements, licensing terms, development workflow practices, and the automated systems that maintain code quality. 

For information about setting up a development environment, see [Project Setup](#5.1). For details about the automated testing and publishing infrastructure, see [CI/CD Pipeline](#5.2).

## Purpose and Scope

The mujoco-python-viewer project welcomes contributions that improve the visualization capabilities, fix bugs, or enhance the user experience. This page outlines the standards and processes that contributors must follow to ensure code quality and maintain project consistency.

## Licensing and Copyright

All contributions to mujoco-python-viewer are subject to the BSD 2-Clause License as defined in the project repository. The license grants broad permissions for use, modification, and distribution while requiring attribution.

### License Terms

| License Type | BSD 2-Clause License |
|--------------|---------------------|
| Copyright Holder | Rohan P. Singh (2022) |
| Permissions | Use, modify, distribute |
| Requirements | Include copyright notice, include license text |
| Limitations | No warranty, no liability |

Contributors must ensure their submissions are compatible with this licensing model and do not introduce conflicting license requirements.

**Sources:** [LICENSE:1-26]()

## Code Style and Formatting

The project enforces consistent code style through automated formatting tools. All Python code must conform to PEP 8 standards as implemented by the `autopep8` tool.

### Automated Code Formatting Workflow

```mermaid
graph TD
    A["Developer pushes code"] --> B["autopep8 workflow triggered"]
    B --> C["ubuntu-latest runner"]
    C --> D["actions/checkout@v2"]
    D --> E["peter-evans/autopep8@v2.0.0"]
    E --> F["autopep8 --recursive --in-place ."]
    F --> G{"Formatting changes needed?"}
    G -->|Yes| H["peter-evans/create-pull-request@v4.1.1"]
    G -->|No| I["Workflow complete"]
    H --> J["Create autopep8-patches branch"]
    J --> K["Generate PR with fixes"]
    K --> L["Assign rohanpsingh as reviewer"]
    L --> M["Label: autopep8, automated pr"]
```

**Sources:** [.github/workflows/autopep8.yml:1-23]()

### Formatting Configuration

The automated formatting system applies the following configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Tool | `autopep8` | Python code formatter |
| Arguments | `--recursive --in-place .` | Process all files in-place |
| Trigger | `on: push` | Runs on every push |
| Target Branch | `autopep8-patches` | Dedicated branch for fixes |

**Sources:** [.github/workflows/autopep8.yml:8-12]()

## Development Workflow

The project uses a structured workflow that combines manual development with automated quality assurance. Contributors should understand both the human and automated aspects of the process.

### Contribution Process Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "GitHub Repository"
    participant Autopep8 as "autopep8 Workflow"
    participant Reviewer as "rohanpsingh"
    
    Dev->>Repo: "Push code changes"
    Repo->>Autopep8: "Trigger on push event"
    Autopep8->>Autopep8: "actions/checkout@v2"
    Autopep8->>Autopep8: "peter-evans/autopep8@v2.0.0"
    Autopep8->>Autopep8: "Run --recursive --in-place ."
    
    alt "Formatting needed"
        Autopep8->>Repo: "peter-evans/create-pull-request@v4.1.1"
        Autopep8->>Repo: "Create autopep8-patches branch"
        Autopep8->>Reviewer: "Assign for review"
        Reviewer->>Repo: "Review and merge formatting PR"
    else "No formatting needed"
        Autopep8->>Repo: "Workflow complete"
    end
    
    Dev->>Repo: "Address any remaining issues"
    Reviewer->>Repo: "Final review and merge"
```

**Sources:** [.github/workflows/autopep8.yml:1-23]()

## Pull Request Guidelines

When submitting contributions, follow these requirements to ensure smooth integration:

### Manual Pull Requests

- **Code Quality**: Ensure code follows PEP 8 standards before submission
- **Testing**: Verify that changes don't break existing functionality
- **Documentation**: Update relevant documentation for API or behavior changes
- **Scope**: Keep changes focused and avoid unrelated modifications

### Automated Pull Requests

The system automatically generates pull requests for code formatting fixes with specific characteristics:

| Property | Configuration |
|----------|---------------|
| Commit Message | `"autopep8 action fixes"` |
| PR Title | `"Fixes by autopep8 action"` |
| PR Body | `"This is an auto-generated PR with fixes by autopep8."` |
| Labels | `["autopep8", "automated pr"]` |
| Reviewer | `rohanpsingh` |
| Source Branch | `autopep8-patches` |
| Branch Management | `delete-branch: true` |

**Sources:** [.github/workflows/autopep8.yml:13-22]()

## Review Process

All contributions undergo review by the project maintainer. The review process ensures code quality, architectural consistency, and adherence to project standards.

### Review Responsibilities

- **Maintainer Review**: Primary review by `rohanpsingh` for all manual contributions
- **Automated Review**: Automated formatting PRs require maintainer approval before merge
- **Quality Gates**: Code style, functionality, and documentation completeness
- **Integration Testing**: Verification that changes work with existing codebase

### Branch Management

The project uses specific branch management strategies for different types of contributions:

- **Main Branch**: Primary development branch for stable code
- **Feature Branches**: Developer-created branches for new features or fixes  
- **autopep8-patches**: Automated branch for formatting fixes, automatically deleted after merge

**Sources:** [.github/workflows/autopep8.yml:20-22]()