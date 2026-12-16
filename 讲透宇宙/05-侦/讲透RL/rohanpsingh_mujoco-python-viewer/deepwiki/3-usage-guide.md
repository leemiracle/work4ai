<!-- source: DeepWiki mcp.deepwiki.com · repo rohanpsingh/mujoco-python-viewer · page 3 Usage Guide · fetched 2026-12-07 -->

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

