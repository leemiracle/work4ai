<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/kubric · page 2 Core Architecture · fetched 2026-11-24 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubric/__init__.py](kubric/__init__.py)
- [kubric/assets/asset_source.py](kubric/assets/asset_source.py)
- [kubric/core/assets.py](kubric/core/assets.py)
- [kubric/core/cameras.py](kubric/core/cameras.py)
- [kubric/core/color.py](kubric/core/color.py)
- [kubric/core/materials.py](kubric/core/materials.py)
- [kubric/core/scene.py](kubric/core/scene.py)
- [kubric/core/traits.py](kubric/core/traits.py)
- [kubric/renderer/blender.py](kubric/renderer/blender.py)
- [kubric/simulator/pybullet.py](kubric/simulator/pybullet.py)
- [kubric/utils.py](kubric/utils.py)

</details>



This page provides an overview of Kubric's core architecture, explaining the fundamental components and their interactions. Kubric is a framework for generating synthetic data for computer vision tasks through a modular, extensible design.

For specific implementations of renderers and simulators, see [Renderers and Simulators](#2.3). For details about the asset system, see [Asset Management](#3).

## System Overview

Kubric uses a modular architecture centered around a few key concepts:

1. **Scene**: The central coordinator that manages objects, cameras, and global properties
2. **Assets**: Objects, cameras, lights, and materials that populate a scene
3. **Views**: Components that observe the scene and provide specific functionality like rendering or physics simulation

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Core Components"
        Scene["Scene"] --- Assets["Assets"]
        Scene --- Views["Views"]
        Scene --- GlobalProps["Global Properties"]
    end
    
    subgraph "Assets"
        Assets --- Object3D["Object3D"]
        Assets --- Camera["Camera"]
        Assets --- Light["Light"]
        Assets --- Material["Material"]
        Object3D --- PhysicalObject["PhysicalObject"]
    end
    
    subgraph "Views"
        Views --- Renderer["Renderer"]
        Views --- Simulator["Simulator"]
    end
    
    subgraph "Global Properties"
        GlobalProps --- Resolution["Resolution"]
        GlobalProps --- FrameRate["Frame Rate"]
        GlobalProps --- Gravity["Gravity"]
        GlobalProps --- Background["Background"]
    end
```

Sources: [kubric/core/scene.py:28-206](), [kubric/__init__.py:23-54]()

### Data Flow

```mermaid
flowchart LR
    subgraph "Input"
        AssetSource["AssetSource"] --> Assets["Assets"]
        Config["Configuration"] --> Scene["Scene"]
    end
    
    subgraph "Processing"
        Scene --> Renderer["Renderer"]
        Scene --> Simulator["Simulator"]
        Assets --> Scene
    end
    
    subgraph "Output"
        Renderer --> Images["Rendered Images"]
        Renderer --> SegMasks["Segmentation Masks"]
        Renderer --> Depth["Depth Maps"]
        Renderer --> Flow["Optical Flow"]
        Simulator --> Trajectories["Object Trajectories"]
        Simulator --> Collisions["Collision Events"]
    end
```

Sources: [kubric/renderer/blender.py:252-298](), [kubric/simulator/pybullet.py:221-305]()

## Scene System

The `Scene` class is the central component of Kubric's architecture. It manages assets, global properties, and associated views.

### Key Responsibilities

1. **Asset Management**: Adding, removing, and tracking assets
2. **View Coordination**: Linking and unlinking views (renderers and simulators)
3. **Global Properties**: Managing scene-wide settings like frame rate, resolution, and gravity

### Scene Properties

| Property | Description | Default |
|----------|-------------|---------|
| frame_start | First frame of the animation | 1 |
| frame_end | Last frame of the animation | 48 |
| frame_rate | Frames per second | 24 |
| step_rate | Physics simulation steps per second | 240 |
| resolution | Width and height in pixels | (512, 512) |
| gravity | Gravity vector (x, y, z) | (0, 0, -10) |
| camera | Active camera | UndefinedCamera() |
| ambient_illumination | Global illumination color | black |
| background | Background color | black |

Sources: [kubric/core/scene.py:46-62](), [kubric/core/scene.py:64-75]()

## Asset System

Assets are the building blocks of a scene. All assets derive from the base `Asset` class and can be tracked, animated, and observed.

### Asset Hierarchy

```mermaid
classDiagram
    Asset <|-- Object3D
    Asset <|-- Material
    Asset <|-- Light
    Asset <|-- Camera
    
    Object3D <|-- PhysicalObject
    PhysicalObject <|-- Cube
    PhysicalObject <|-- Sphere
    PhysicalObject <|-- FileBasedObject
    
    Material <|-- PrincipledBSDFMaterial
    Material <|-- FlatMaterial
    
    Light <|-- DirectionalLight
    Light <|-- PointLight
    Light <|-- SpotLight
    Light <|-- RectAreaLight
    
    Camera <|-- PerspectiveCamera
    Camera <|-- OrthographicCamera
    
    class Asset {
        +uid: string
        +name: string
        +background: bool
        +metadata: dict
        +keyframe_insert()
        +at_frame()
    }
    
    class Object3D {
        +position: Vector3D
        +quaternion: Quaternion
        +scale: Scale
    }
    
    class PhysicalObject {
        +mass: float
        +friction: float
        +restitution: float
        +velocity: Vector3D
        +angular_velocity: Vector3D
    }
```

Sources: [kubric/core/assets.py:27-168](), [kubric/__init__.py:22-54]()

### Asset Properties

All assets share these common properties:
- **uid**: Unique identifier (auto-generated)
- **name**: Base name used to create UIDs
- **background**: Whether the asset is part of the background
- **metadata**: Dictionary for arbitrary metadata
- **keyframes**: Support for animation through keyframe insertion

Sources: [kubric/core/assets.py:39-45](), [kubric/core/assets.py:85-94]()

## Views System

Views are components that observe a scene and provide specific functionality. The two main types of views are renderers and simulators.

### View Architecture

```mermaid
graph TD
    subgraph "View Pattern"
        Scene["Scene"] --> ViewInterface["View Interface"]
        ViewInterface --> BlenderView["Blender Renderer"]
        ViewInterface --> PyBulletView["PyBullet Simulator"]
    end
    
    subgraph "Observer Pattern"
        Asset["Asset"] --> Observer["Observer"]
        Observer --> ViewImpl["View Implementation"]
        ViewImpl --> ExternalLib["External Library"]
    end
    
    Scene -- "add(asset)" --> Asset
    Asset -- "observe()" --> ViewImpl
    ViewImpl -- "update_external_representation()" --> ExternalLib
```

Sources: [kubric/renderer/blender.py:58-782](), [kubric/simulator/pybullet.py:59-406]()

### Observers and Change Propagation

Kubric uses the observer pattern to propagate changes from assets to views. When an asset property changes, all observers of that property are notified:

1. The `Scene` class adds assets to all linked views
2. Views observe specific properties of assets
3. When a property changes, the view updates the external representation

Example of observers in the Blender renderer:

```python
obj.observe(AttributeSetter(blender_obj, "location"), "position")
obj.observe(KeyframeSetter(blender_obj, "location"), "position", type="keyframe")
```

Sources: [kubric/renderer/blender.py:784-813](), [kubric/simulator/pybullet.py:328-346]()

## Renderers and Simulators

Kubric implements two main view types:

### Blender Renderer

The `Blender` class implements rendering functionality using Blender's Cycles engine. It:
- Creates Blender objects for Kubric assets
- Maps Kubric properties to Blender properties
- Renders images with various output layers (RGB, depth, segmentation, etc.)

### PyBullet Simulator

The `PyBullet` class implements physics simulation using the PyBullet engine. It:
- Creates PyBullet objects for Kubric assets
- Maps Kubric physical properties to PyBullet properties
- Simulates physics and propagates the results back to Kubric assets

Sources: [kubric/renderer/blender.py:58-146](), [kubric/simulator/pybullet.py:59-86]()

## Integration Example

Here's a sequence diagram showing how the components work together:

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Scene as "Scene"
    participant Asset as "Asset"
    participant Renderer as "Blender"
    participant Simulator as "PyBullet"
    
    User->>Scene: create(frame_rate=24, resolution=(512, 512))
    User->>Scene: link_view(Blender)
    User->>Scene: link_view(PyBullet)
    
    User->>Asset: create_cube(position=(0,0,1))
    User->>Scene: add(cube)
    Scene->>Renderer: add(cube)
    Renderer->>Asset: observe("position", "quaternion", etc.)
    Scene->>Simulator: add(cube)
    Simulator->>Asset: observe("position", "quaternion", etc.)
    
    User->>Simulator: run(frame_start=1, frame_end=48)
    Simulator->>Asset: set position, quaternion at each frame
    Asset->>Renderer: notify position changed
    
    User->>Renderer: render()
    Renderer->>User: return rendered frames
```

Sources: [kubric/utils.py:92-102](), [kubric/simulator/pybullet.py:221-305](), [kubric/renderer/blender.py:252-298]()

## Configuration System

Kubric provides a unified configuration system through the `ArgumentParser` class:

```python
scene = kubric_scene.Scene.from_flags(flags)
```

Key configuration options:
- **frame_rate**: Frames per second (default: 24)
- **step_rate**: Physics steps per second (default: 240)
- **frame_start/end**: Animation frame range (default: 1-24)
- **resolution**: Image dimensions (default: 512x512)
- **scratch_dir**: Directory for temporary files

Sources: [kubric/utils.py:41-86](), [kubric/utils.py:92-102]()

## Summary

Kubric's core architecture is built around:

1. A central `Scene` that manages assets and global properties
2. Asset types that can be observed and animated
3. Views that provide rendering and simulation functionality
4. An observer pattern that propagates changes between components

This modular design allows for flexible configuration and extension to support different rendering engines, simulators, and asset types.

---

