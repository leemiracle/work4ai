<!-- source: DeepWiki mcp.deepwiki.com · repo rohanpsingh/mujoco-python-viewer · page 1 Overview · fetched 2026-12-07 -->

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

