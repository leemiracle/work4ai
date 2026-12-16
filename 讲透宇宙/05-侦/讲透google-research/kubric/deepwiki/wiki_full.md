# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [challenges/robust_nerf/README.md](challenges/robust_nerf/README.md)
- [challenges/robust_nerf/teaser.png](challenges/robust_nerf/teaser.png)
- [codecov.yml](codecov.yml)
- [docs/images/teaser.gif](docs/images/teaser.gif)
- [docs/index.rst](docs/index.rst)

</details>



Kubric is a Python framework for generating synthetic multi-object videos with rich annotations for computer vision research. This page provides a high-level overview of Kubric's purpose, architecture, and capabilities for synthetic data generation.

For detailed information about specific components, see [Core Architecture](#2), [Assets and Objects](#2.2), or [Renderers and Simulators](#2.3).

## Purpose and Motivation

Kubric addresses the need for better data in training and evaluating machine learning systems, especially for unsupervised multi-object video understanding. Current systems typically succeed on toy datasets but fail on real-world data. Kubric bridges this gap by enabling researchers to create customizable datasets with varying complexity, precise ground truth annotations, and controlled train/test splits to evaluate compositionality and generalization.

Key motivations include:
- Creating a pipeline for conveniently generating synthetic video data
- Providing physics simulation for realistic object interactions
- Offering fine-grained control over dataset complexity
- Delivering rich ground truth annotations for evaluation
- Supporting controlled train/test splits for systematic evaluation

Sources: [README.md:9-18](), [README.md:40-46]()

## System Architecture

Kubric is built primarily on two foundational technologies:
- **PyBullet**: Handles physics simulation
- **Blender**: Manages 3D rendering

The architecture is designed to be modular, potentially supporting different rendering backends.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Core System"
        Scene["Scene Manager"] -- "manages" --> Assets["Asset System"]
        Scene -- "configures" --> Camera["Camera System"]
        Scene -- "creates" --> Views["Views"]
        
        Assets -- "includes" --> O3D["Object3D"]
        O3D -- "specializes to" --> PhysObj["PhysicalObject"]
        O3D -- "includes" --> Lights["Lights"]
        
        Views -- "renders with" --> Renderer["Renderers"]
        Views -- "simulates with" --> Simulator["Simulators"]
        
        Renderer -- "implements" --> Blender["Blender Renderer"]
        Simulator -- "implements" --> PyBullet["PyBullet Simulator"]
    end
```

Sources: [README.md:19-20]()

### Rendering and Simulation Pipeline

```mermaid
flowchart LR
    subgraph "Input Sources"
        AssetSource["AssetSource
        - Local files
        - Remote sources
        - Manifests"]
        
        RandomParams["Random Parameters
        - Positions
        - Rotations
        - Colors"]
    end
    
    subgraph "Scene Configuration"
        Scene["Scene
        - Frame settings
        - Resolution
        - Gravity"]
        
        Objects["Objects
        - Position, scale
        - Materials
        - Physics properties"]
        
        Cameras["Camera
        - Perspective/Orthographic
        - Position, rotation
        - Field of view"]
    end
    
    subgraph "Processing"
        PhysicsSimulator["PyBullet Simulator
        - Physics simulation
        - Collision detection
        - Animation data"]
        
        RenderEngine["Blender Renderer
        - RGB rendering
        - Multi-layer EXR
        - Segmentation"]
    end
    
    subgraph "Output"
        RenderLayers["Output Layers
        - RGB images
        - Depth maps
        - Segmentation masks
        - Optical flow
        - Normal maps"]
        
        Metadata["Metadata
        - Camera parameters
        - Object trajectories
        - Collision events
        - Visibility"]
    end
    
    AssetSource --> Objects
    RandomParams --> Objects
    RandomParams --> Cameras
    
    Objects --> Scene
    Cameras --> Scene
    
    Scene --> PhysicsSimulator
    PhysicsSimulator --> RenderEngine
    Scene --> RenderEngine
    
    RenderEngine --> RenderLayers
    PhysicsSimulator --> Metadata
    RenderEngine --> Metadata
```

Sources: [README.md:9-11]()

## Capabilities

Kubric enables the generation of:

1. **Synthetic videos** with multiple objects interacting through physics simulation
2. **Rich annotations** including:
   - Instance segmentation masks
   - Depth maps
   - Optical flow
   - Normal maps
   - Object trajectories
   - Camera parameters
   - Collision events
   - Visibility information
3. **Customizable scenes** with:
   - Controllable complexity
   - Various lighting conditions
   - Different materials and textures
   - Complex physical interactions

### Dataset Generation System

```mermaid
graph TD
    subgraph "Kubric Core"
        Scene["Scene"]
        Renderer["Renderer"]
        Simulator["Simulator"]
        PostProc["Post Processing"]
    end
    
    subgraph "Dataset Challenges"
        MOVi["MOVi A-F Datasets"] --> BeamBuilder["TFDS Beam Builders"]
        PT["Point Tracking"] --> TFDataset["TF Dataset"]
        SVR["Single View Reconstruction"]
        VBR["Video Based Reconstruction"]
        NeRF["NeRF Challenges"]
    end
    
    Scene --> Worker["Worker Scripts"]
    Renderer --> Worker
    Simulator --> Worker
    
    MOVi --> Worker
    PT --> Worker
    SVR --> Worker
    VBR --> Worker
    NeRF --> Worker
    
    Worker --> PostProc
    
    Worker --> K8sJob["Kubernetes Jobs"]
    Worker --> DockerRun["Local Docker Execution"]
    
    BeamBuilder --> OutputDS["Public Datasets"]
    TFDataset --> OutputDS
```

Sources: [README.md:49-61]()

## Challenges and Datasets

Kubric has been used to generate datasets for various computer vision challenges:

| Challenge Category | Examples | Purpose |
|-------------------|----------|---------|
| Multi-Object Video (MOVi) | MOVi A through F | Multi-object tracking and segmentation |
| NeRF-related | Texture-Structure, Robust NeRF | Neural radiance field research |
| Optical Flow | Optical Flow Challenge | Motion and flow estimation |
| Reconstruction | Single-view, Video-based | 3D reconstruction from limited data |
| Point Tracking | Point Tracking Challenge | Tracking 3D points across frames |
| Visual Representations | Pre-training Visual | Self-supervised learning |
| Material | Complex BRDF, Multi-view Matting | Material and texture modeling |

These datasets provide standardized benchmarks for various computer vision tasks, with fully controlled environments and ground truth annotations that would be difficult or impossible to obtain with real-world data.

Sources: [README.md:52-61](), [challenges/robust_nerf/README.md:1-15]()

## Getting Started

Kubric can be run using Docker to ensure consistent environments. The basic workflow involves:

1. Cloning the repository
2. Pulling the Docker image
3. Running a script to generate data
4. Accessing the output files

For detailed installation and usage instructions, refer to the [documentation](https://kubric.readthedocs.io).

Sources: [README.md:22-36]()

## Deployment Architecture

```mermaid
graph TD
    subgraph "Docker Images"
        Blender["Blender Image"] --> Kubruntu["Kubruntu Image"]
        Kubruntu --> KubruntuDev["KubruntuDev Image"]
    end
    
    subgraph "Execution Options"
        Local["Local Docker Run"] --> Kubruntu
        Cloud["Kubernetes/Cloud"] --> Kubruntu
    end
    
    subgraph "Usage Patterns"
        HelloWorld["Hello World Example"]
        CustomDataset["Custom Dataset Generation"]
        PredefinedChallenges["Predefined Challenges"]
    end
    
    Kubruntu --> HelloWorld
    Kubruntu --> CustomDataset
    Kubruntu --> PredefinedChallenges
    
    HelloWorld --> Output["Output Files
    - Images
    - Videos
    - Metadata
    - Annotations"]
    CustomDataset --> Output
    PredefinedChallenges --> Output
```

Sources: [README.md:25-36]()

This overview provides a foundation for understanding Kubric's architecture and capabilities. For more detailed information about specific components, refer to the other sections in this documentation.

---

# Page: Core Architecture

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

# Page: Scene System

# Scene System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubric/core/__init__.py](kubric/core/__init__.py)
- [kubric/core/assets.py](kubric/core/assets.py)
- [kubric/core/cameras.py](kubric/core/cameras.py)
- [kubric/core/color.py](kubric/core/color.py)
- [kubric/core/lights.py](kubric/core/lights.py)
- [kubric/core/materials.py](kubric/core/materials.py)
- [kubric/core/scene.py](kubric/core/scene.py)
- [kubric/core/traits.py](kubric/core/traits.py)
- [kubric/core/view.py](kubric/core/view.py)
- [test/test_core.py](test/test_core.py)
- [test/test_scene.py](test/test_scene.py)

</details>



The Scene System is the core organizational component in Kubric that manages all assets and acts as the central coordinator for rendering and simulation. It serves as a container for 3D objects, cameras, lights, and other assets, while also maintaining global scene properties like frame settings, resolution, and physical attributes like gravity.

For information about Assets and Objects themselves, see [Assets and Objects](#2.2). For details about how renderers and simulators interact with the Scene, see [Renderers and Simulators](#2.3).

## Scene Class Overview

The Scene class is the central container that coordinates assets, cameras, and views (renderers/simulators). It provides methods for adding and removing assets, linking and unlinking views, and maintains global scene properties.

```mermaid
classDiagram
    class Scene {
        +uid: str
        +frame_start: int
        +frame_end: int
        +frame_rate: int
        +step_rate: int
        +resolution: tuple(int, int)
        +gravity: Vector3D
        +camera: Camera
        +ambient_illumination: RGBA
        +background: RGBA
        +assets: tuple()
        +views: tuple()
        +link_view(view)
        +unlink_view(view)
        +add(asset)
        +remove(asset)
    }
    
    Scene "1" -- "0..*" Asset: contains
    Scene "1" -- "0..*" View: "links to"
    Scene "1" -- "1" Camera: "has"
```

Sources: [kubric/core/scene.py:28-46]()

## Scene Properties

The Scene has several properties that control rendering and simulation behavior:

| Property | Type | Description | Default |
|----------|------|-------------|---------|
| frame_start | Integer | First frame of the animation | 1 |
| frame_end | Integer | Last frame of the animation | 48 |
| frame_rate | Integer | Frames per second | 24 |
| step_rate | Integer | Physics simulation steps per second | 240 |
| resolution | Tuple(int, int) | Width and height in pixels | (512, 512) |
| gravity | Vector3D | Gravity vector (x, y, z) | (0, 0, -10) |
| camera | Camera | Active camera for the scene | UndefinedCamera() |
| ambient_illumination | RGBA | Global illumination color | black |
| background | RGBA | Background color | black |

These properties are defined as traits using the traitlets library, which allows for change observation and validation.

Sources: [kubric/core/scene.py:47-62](), [kubric/core/scene.py:64-75]()

### Property Validation

The Scene enforces certain constraints on its properties:

- `step_rate` must be greater than 0 and a multiple of `frame_rate`
- `frame_rate` must be greater than 0 and `step_rate` must be a multiple of it

```python
# Example validation for step_rate
@tl.validate("step_rate")
def _valid_step_rate(self, proposal):
    proposed_step_rate = proposal["value"]
    if proposed_step_rate <= 0:
        raise tl.TraitError(f"step_rate should be > 0, but was {proposed_step_rate}")
    if proposed_step_rate % self.frame_rate != 0:
        raise tl.TraitError("step_rate should be a multiple of frame_rate")
    return proposed_step_rate
```

Sources: [kubric/core/scene.py:82-100]()

## Asset Management

The Scene maintains a collection of assets and provides methods to add and remove them. Assets include 3D objects, cameras, lights, and materials.

### Adding Assets

Assets can be added to a scene using either the `add()` method or the `+=` operator.

```mermaid
graph TD
    subgraph "Asset Addition Flow"
        AddCall["scene.add(asset)"] --> CheckList["Is asset a list?"]
        CheckList -->|"Yes"| RecurseList["Recursively add each asset"]
        CheckList -->|"No"| CheckDefined["Is asset undefined?"]
        CheckDefined -->|"Yes"| End["Return (do nothing)"]
        CheckDefined -->|"No"| CheckExists["Asset already in scene?"]
        CheckExists -->|"Yes"| End
        CheckExists -->|"No"| AddToScene["Add to scene._assets"]
        AddToScene --> AddSceneToAsset["Add scene to asset.scenes"]
        AddSceneToAsset --> AddToViews["Add asset to all views"]
        AddToViews --> CheckCamera["Is asset a Camera?"]
        CheckCamera -->|"Yes"| SetCamera["Set as scene.camera if none set"]
        CheckCamera -->|"No"| End
    end
```

Sources: [kubric/core/scene.py:135-158](), [kubric/core/scene.py:159-162]()

### Removing Assets

Assets can be removed from a scene using the `remove()` method:

```python
def remove(self, asset: Asset):
    if asset not in self._assets:
        raise ValueError(f"{asset} cannot be removed, because it is not part of this scene.")
    self._assets.remove(asset)
    asset.scenes.remove(self)

    for view in self._views:
        view.remove(asset)
```

Sources: [kubric/core/scene.py:164-172]()

### Asset Categorization

The Scene categorizes assets as either foreground or background assets:

```python
@property
def foreground_assets(self):
    return tuple(a for a in self._assets if isinstance(a, Object3D) and not a.background)

@property
def background_assets(self):
    return tuple(a for a in self._assets if a.background)
```

This distinction is used by renderers to determine how assets should be treated (e.g., whether they should cast shadows or be affected by physics).

Sources: [kubric/core/scene.py:106-112]()

## View Integration

Views in Kubric are external systems like renderers or simulators that need access to the scene data. The Scene provides methods to link and unlink views.

```mermaid
sequenceDiagram
    participant S as "Scene"
    participant A as "Asset"
    participant V as "View (Renderer/Simulator)"
    
    S->>V: link_view(view)
    Note over S,V: View is added to scene._views
    
    loop For each asset in scene
        S->>V: view.add(asset)
    end
    
    Note over S,A: Later, when adding new assets
    S->>S: add(asset)
    S->>A: asset.scenes.append(self)
    
    loop For each view
        S->>V: view.add(asset)
    end
    
    Note over S,V: When unlinking a view
    S->>V: unlink_view(view)
    Note over S,V: View is removed from scene._views
    
    loop For each asset in scene
        S->>V: view.remove(asset)
    end
```

Sources: [kubric/core/scene.py:118-133](), [kubric/core/view.py:28-101]()

## Camera Management

The Scene has a special relationship with cameras. A scene's `camera` property is used by renderers to determine which camera to use for rendering. Whenever a new camera is set, the Scene ensures it's added to the scene's assets.

```mermaid
graph TD
    subgraph "Camera Management"
        Camera["Camera"] --- Scene["Scene"]
        Scene -->|"camera property"| Camera
        
        Scene -->|"@observe('camera')"| ObserveCamera["_observe_camera()"]
        ObserveCamera -->|"If camera not in assets"| AddCamera["scene.add(camera)"]
    end
```

Sources: [kubric/core/scene.py:193-197](), [kubric/core/cameras.py:23-64]()

## Scene Creation from Command-Line Arguments

The Scene class provides a static method `from_flags()` to create a Scene from command-line arguments, which is useful for scripting and batch processing:

```python
@staticmethod
def from_flags(flags):
    # Parse resolution string or integer
    if isinstance(flags.resolution, str):
        resolution = tuple(int(x) for x in flags.resolution.split("x"))
        if len(resolution) == 1:
            resolution = (resolution[0], resolution[0])
    elif isinstance(flags.resolution, int):
        resolution = (flags.resolution, flags.resolution)
    else:
        resolution = tuple(flags.resolution)
    
    # Create the scene with parsed values
    return Scene(frame_start=flags.frame_start,
                 frame_end=flags.frame_end,
                 frame_rate=flags.frame_rate,
                 step_rate=flags.step_rate,
                 resolution=resolution)
```

Sources: [kubric/core/scene.py:174-191]()

## Example Usage

Here's a basic example of how to use the Scene system:

```python
# Create a scene with custom settings
scene = Scene(
    frame_start=1,
    frame_end=48,
    frame_rate=24,
    step_rate=240,
    resolution=(1280, 720),
    gravity=(0, 0, -9.81)
)

# Create and add a camera
camera = PerspectiveCamera(position=(0, -5, 2), look_at=(0, 0, 0))
scene.camera = camera  # Automatically adds the camera to the scene

# Create and add a cube
cube = Cube(position=(0, 0, 1))
scene += cube  # Using the += operator to add assets

# Link a renderer (view)
renderer = BlenderRenderer(scene=scene)
# scene.link_view(renderer)  # Alternative way to link a view

# Render the scene
renderer.render()
```

The scene coordinates with both the assets (camera, cube) and the view (renderer) to ensure consistent state and proper rendering.

Sources: [kubric/core/scene.py:28-205](), [test/test_scene.py:26-138]()

## Internal Asset Management

When assets are added to a scene, they maintain a bidirectional relationship:

```mermaid
graph TD
    subgraph "Asset-Scene Relationship"
        Scene["Scene"] -->|"_assets list"| Asset["Asset"]
        Asset -->|"scenes list"| Scene
        
        Scene -->|"add(asset)"| AddToScene["Adds asset to _assets"]
        AddToScene --> AddSceneToAsset["Adds scene to asset.scenes"]
        
        Scene -->|"remove(asset)"| RemoveFromScene["Removes asset from _assets"]
        RemoveFromScene --> RemoveSceneFromAsset["Removes scene from asset.scenes"]
    end
```

This bidirectional relationship ensures that both the scene and the asset maintain consistent references to each other, which is essential for proper operation of the system.

Sources: [kubric/core/scene.py:135-158](), [kubric/core/scene.py:164-172](), [kubric/core/assets.py:27-67]()

---

# Page: Assets and Objects

# Assets and Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubric/core/objects.py](kubric/core/objects.py)
- [kubric/randomness.py](kubric/randomness.py)
- [kubric/redirect_io.py](kubric/redirect_io.py)
- [test/test_color.py](test/test_color.py)
- [test/test_traits.py](test/test_traits.py)

</details>



This document describes the object model used in Kubric, including the hierarchy of classes from `Object3D` to `PhysicalObject` and specialized object types. It explains the fundamental properties of 3D objects, how physical properties are defined, and the basic object types available. For information about how objects interact with the Scene system, see [Scene System](#2.1).

## Object Class Hierarchy

Kubric implements a hierarchical class structure for objects that can be placed in a scene:

```mermaid
classDiagram
    direction TB
    
    Asset <|-- Object3D
    Object3D <|-- PhysicalObject
    PhysicalObject <|-- Cube
    PhysicalObject <|-- Sphere
    PhysicalObject <|-- FileBasedObject
    
    class Asset["Asset"] {
        +asset_id: str
    }
    
    class Object3D["Object3D"] {
        +position: Vector3D
        +quaternion: Quaternion
        +up: str
        +front: str
        +look_at(target)
        +rotation_matrix
        +matrix_world
    }
    
    class PhysicalObject["PhysicalObject"] {
        +scale: Scale
        +velocity: Vector3D
        +angular_velocity: Vector3D
        +static: bool
        +mass: float
        +friction: float
        +restitution: float
        +bounds: Tuple[Vector3D, Vector3D]
        +material: Material
        +segmentation_id: int
        +bbox_3d
        +aabbox
    }
    
    class Cube["Cube"] {
        +bounds: ((-1,-1,-1), (1,1,1))
    }
    
    class Sphere["Sphere"] {
        +bounds: ((-1,-1,-1), (1,1,1))
    }
    
    class FileBasedObject["FileBasedObject"] {
        +asset_id: str
        +simulation_filename: str
        +render_filename: str
        +render_import_kwargs: dict
        +use_parenting_instead_of_join: bool
    }
```

Sources: [kubric/core/objects.py:108-304]()

## Object3D

`Object3D` is the foundational class for all 3D objects in Kubric. It inherits from `Asset` and adds spatial positioning capabilities.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `position` | Vector3D | XYZ coordinates in world space |
| `quaternion` | Quaternion | WXYZ quaternion rotation |
| `up` | str | Direction considered "up" (X, Y, Z, -X, -Y, -Z) |
| `front` | str | Direction considered "front" (X, Y, Z, -X, -Y, -Z) |

### Methods

| Method | Description |
|--------|-------------|
| `look_at(target)` | Rotates object to face a specific target point |
| `rotation_matrix` | Returns the rotation matrix corresponding to the quaternion |
| `matrix_world` | Returns the homogeneous transformation matrix for the object |

### Constructor Parameters

```python
Object3D(
    position=(0., 0., 0.),   # Initial position
    quaternion=None,         # Initial rotation as quaternion
    up="Y",                  # Which direction is "up"
    front="-Z",              # Which direction is "front"
    look_at=None,            # Target to face (alternative to quaternion)
    euler=None,              # Euler angles (alternative to quaternion)
    **kwargs                 # Additional parameters for Asset
)
```

Sources: [kubric/core/objects.py:109-151]()

## PhysicalObject

`PhysicalObject` extends `Object3D` with properties for physics simulation and rendering.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `scale` | Scale | Scale factor along each axis |
| `velocity` | Vector3D | Linear velocity vector |
| `angular_velocity` | Vector3D | Angular velocity vector |
| `static` | bool | Whether object participates in physics (False) or is static (True) |
| `mass` | float | Mass in kg (must be positive) |
| `friction` | float | Friction coefficient (0-1) |
| `restitution` | float | Bounciness coefficient (0-1) |
| `bounds` | Tuple[Vector3D, Vector3D] | Axis-aligned bounding box around object center |
| `material` | Material | Material assigned to the object |
| `segmentation_id` | int | ID used for segmentation maps in rendered output |

### Computed Properties

| Property | Description |
|----------|-------------|
| `bbox_3d` | 3D bounding box as array of 8 corners (shape=[8, 3]) |
| `aabbox` | Axis-aligned bounding box [(min_x, min_y, min_z), (max_x, max_y, max_z)] |

```mermaid
graph TB
    subgraph "PhysicalObject Components"
        Pose["Pose"] --> Pos["position: (x,y,z)"]
        Pose --> Rot["quaternion: (w,x,y,z)"]
        
        Physics["Physics Properties"] --> Mass["mass: float"]
        Physics --> Fric["friction: float"]
        Physics --> Rest["restitution: float"]
        Physics --> Stat["static: bool"]
        Physics --> Vel["velocity: (vx,vy,vz)"]
        Physics --> AngVel["angular_velocity: (wx,wy,wz)"]
        
        Geom["Geometry"] --> Scale["scale: (sx,sy,sz)"]
        Geom --> Bounds["bounds: ((min_x,min_y,min_z), (max_x,max_y,max_z))"]
        
        Render["Rendering"] --> Mat["material: Material"]
        Render --> SegID["segmentation_id: int"]
    end
```

Sources: [kubric/core/objects.py:154-260]()

## Specialized Object Types

Kubric provides several pre-defined physical object types:

### Cube

A cube-shaped object with default bounds of (-1,-1,-1) to (1,1,1).

```python
cube = Cube(
    position=(0,0,0),
    scale=1.0,             # Uniform scaling
    mass=1.0,              # Mass in kg
    friction=0.5,          # Friction coefficient
    restitution=0.5,       # Bounciness
    material=None          # Default material
)
```

Sources: [kubric/core/objects.py:262-265]()

### Sphere

A spherical object with default bounds of (-1,-1,-1) to (1,1,1).

```python
sphere = Sphere(
    position=(0,0,0),
    scale=1.0,             # Uniform scaling
    mass=1.0,              # Mass in kg
    friction=0.5,          # Friction coefficient
    restitution=0.5        # Bounciness
)
```

Sources: [kubric/core/objects.py:268-271]()

### FileBasedObject

An object loaded from external 3D model files, which can have different files for simulation and rendering.

| Property | Type | Description |
|----------|------|-------------|
| `asset_id` | str | Identifier for the asset |
| `simulation_filename` | str | Path to file used for physics simulation |
| `render_filename` | str | Path to file used for rendering |
| `render_import_kwargs` | dict | Arguments for importing the render file |
| `glb_do_transform_apply_after_import` | bool | Whether to apply transforms after loading GLB |
| `use_parenting_instead_of_join` | bool | Whether to use parenting approach for imported objects |

Sources: [kubric/core/objects.py:274-304]()

## Object Manipulation Utilities

Kubric provides utilities for working with objects, particularly for randomization.

### Position and Rotation

The `look_at_quat` function computes a quaternion that orients an object to face a target:

```python
# Make object at position (0,0,0) look at target (1,2,3)
quaternion = look_at_quat(
    position=(0,0,0),
    target=(1,2,3),
    up="Y",             # Which direction is "up"
    front="-Z"          # Which direction is "front"
)
```

Sources: [kubric/core/objects.py:70-98](), [kubric/core/objects.py:138]()

### Randomization

The `randomness` module provides utilities for random object placement, rotation, and color selection:

```mermaid
graph LR
    subgraph "Object Randomization"
        RS["RandomState"] --> Pos["position_sampler()"]
        RS --> Rot["rotation_sampler()"]
        RS --> Col["sample_color()"]
        RS --> Size["sample_sizes()"]
        
        Pos --> Region["((min_x,min_y,min_z), (max_x,max_y,max_z))"]
        Rot --> Axis["axis=(optional)"]
        Col --> Strat["strategy='clevr'|'uniform_hue'"]
        Size --> SStrat["strategy='clevr'|'uniform'|'const'"]
        
        RUtil["resample_while()"] --> Sampl["samplers=[position_sampler, rotation_sampler]"]
        RUtil --> Cond["condition=simulator.check_overlap"]
        
        MUtil["move_until_no_overlap()"] --> Sim["simulator"]
        MUtil --> SReg["spawn_region"]
    end
```

The key functions include:

#### Position Sampling

```python
# Create position sampler for a region
position_sampler(region=((-5,-5,0), (5,5,5)))

# Create sampler for objects at the bottom of a region
bottom_sampler(region=((-5,-5,0), (5,5,5)))
```

#### Rotation Sampling

```python
# Random rotation in any direction
rotation_sampler()

# Random rotation around a specific axis
rotation_sampler(axis="Z")  # Only rotate around Z axis
```

#### Collision-Free Placement

```python
# Place object randomly until no overlap with other objects
move_until_no_overlap(
    asset,                           # The object to place
    simulator,                       # Physics simulator
    spawn_region=((-1,-1,-1), (1,1,1)),  # Region to place within
    max_trials=100                   # Maximum placement attempts
)
```

Sources: [kubric/randomness.py:36-189]()

## Creating and Working with Objects

Here's an example of creating and manipulating objects:

```python
# Create a basic cube
cube = Cube(
    position=(0, 1, 0),            # Position in 3D space
    scale=2.0,                     # Uniform scaling of 2x
    quaternion=(1, 0, 0, 0),       # No rotation (identity quaternion)
    mass=5.0,                      # 5kg mass
    friction=0.7,                  # High friction (0-1)
    restitution=0.3                # Low bounciness (0-1)
)

# Or create object with look_at orientation
sphere = Sphere(
    position=(0, 0, 0),
    look_at=(1, 0, 0),             # Look at point (1,0,0)
    up="Y",                        # Y axis is up
    scale=1.5                      # Uniform scaling of 1.5x
)

# Get computed properties
rotation_matrix = cube.rotation_matrix   # 3x3 rotation matrix
world_matrix = cube.matrix_world         # 4x4 transformation matrix
bbox_corners = cube.bbox_3d              # 8 corners of bounding box
axis_aligned_box = cube.aabbox           # Axis-aligned bounding box
```

Sources: [kubric/core/objects.py:123-136](), [kubric/core/objects.py:140-151]()

---

# Page: Renderers and Simulators

# Renderers and Simulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubric/file_io.py](kubric/file_io.py)
- [kubric/kubric_typing.py](kubric/kubric_typing.py)
- [kubric/renderer/blender.py](kubric/renderer/blender.py)
- [kubric/renderer/blender_utils.py](kubric/renderer/blender_utils.py)
- [kubric/scripts/kubasic.py](kubric/scripts/kubasic.py)
- [kubric/simulator/pybullet.py](kubric/simulator/pybullet.py)

</details>



This page documents the rendering and physics simulation systems in Kubric. These systems are responsible for visualizing 3D scenes and simulating physical interactions between objects. In Kubric's architecture, both renderers and simulators are implementations of the core `View` class, which observes and interacts with a `Scene` object.

For information about the Scene system that these components interact with, see [Scene System](#2.1). For details about the objects they operate on, see [Assets and Objects](#2.2).

## Overview of Renderers and Simulators

Renderers and simulators serve complementary functions in the Kubric pipeline:

- **Renderers**: Generate visual output from scenes, producing images and associated data like depth maps, segmentation masks, and optical flow
- **Simulators**: Compute physical interactions between objects over time, generating animation data and collision information

```mermaid
flowchart LR
    subgraph "Core Architecture"
        Scene["Scene"]
        Assets["Assets"]
        Camera["Camera"]
        
        Scene --- Assets
        Scene --- Camera
        
        subgraph "Views"
            Renderer["Renderer Interface"]
            Simulator["Simulator Interface"]
            
            Renderer --> BlenderImpl["Blender Renderer"]
            Simulator --> PyBulletImpl["PyBullet Simulator"]
        end
        
        Scene --- Views
    end
```

Sources: [kubric/renderer/blender.py:58-61](), [kubric/simulator/pybullet.py:59-60]()

## Renderer Interface

In Kubric, renderers are responsible for taking a scene description and generating visual output. The primary renderer implementation is the Blender renderer, which uses Blender's Cycles rendering engine.

### Blender Renderer

The `Blender` class implements a rendering backend using Blender/Cycles. It handles a wide range of rendering features, including:

- Adaptive sampling for efficient rendering
- Denoising for improved image quality
- Customizable samples per pixel
- Background transparency options
- Motion blur support
- Multiple output layers (RGB, depth, segmentation, etc.)

```mermaid
classDiagram
    class View {
        <<Abstract>>
        +observe(scene)
        +add_asset(asset)
        +remove_asset(asset)
    }
    
    class Blender {
        -scratch_dir
        -adaptive_sampling
        -use_denoising
        -samples_per_pixel
        -background_transparency
        -use_gpu
        +render(frames, return_layers)
        +render_still(frame, return_layers)
        +save_state(path)
        +postprocess(from_dir, return_layers)
    }
    
    View <|-- Blender
```

Sources: [kubric/renderer/blender.py:58-302]()

### Renderer Configuration and Output

The Blender renderer can be configured with several options:

```python
renderer = kb.Blender(
    scene=scene,
    scratch_dir="/tmp/render_output",
    adaptive_sampling=True,
    use_denoising=True,
    samples_per_pixel=128,
    background_transparency=False,
    motion_blur=0.5
)
```

The renderer outputs multiple data layers when rendering:

| Layer | Description | Data Type |
|-------|------------|-----------|
| `rgba` | RGB color image with alpha channel | float32, range [0,1] |
| `depth` | Distance from camera center | float32 |
| `normal` | Surface normal vectors | uint16 |
| `segmentation` | Object instance IDs | uint32 |
| `backward_flow` | Optical flow in previous frame | float32 |
| `forward_flow` | Optical flow in next frame | float32 |
| `object_coordinates` | Normalized object-space coordinates | uint16 |

Sources: [kubric/renderer/blender.py:252-268](), [kubric/renderer/blender_utils.py:199-275]()

### Rendering Process

The rendering process follows these steps:

1. Assets are added to the Blender scene and observed for changes
2. The Blender renderer is configured with scene parameters
3. Various rendering passes are activated (RGB, depth, normals, etc.)
4. The scene is rendered frame by frame
5. Post-processing converts the raw Blender output into standardized formats
6. Results are returned as a dictionary of numpy arrays

```mermaid
flowchart TD
    A["Scene Setup"] --> B["Add Assets to Renderer"]
    B --> C["Configure Rendering Parameters"]
    C --> D["Activate Render Passes"]
    D --> E["Render Frames"]
    E --> F["Post-process Results"]
    F --> G["Return Image Arrays"]
    
    subgraph "Post-processing"
        F1["Process RGB"] 
        F2["Process Depth"]
        F3["Process Flow"]
        F4["Process Segmentation"]
        F1 & F2 & F3 & F4 --> F
    end
```

Sources: [kubric/renderer/blender.py:252-299](), [kubric/renderer/blender_utils.py:430-478]()

## Simulator Interface

Simulators handle physics interactions between objects in the scene. The primary simulator implementation is the PyBullet simulator.

### PyBullet Simulator

The `PyBullet` class implements a physics simulation backend using the PyBullet physics engine. It handles:

- Physics simulation according to Newton's laws
- Collision detection between objects
- Object properties like mass, friction, and restitution
- Animation data generation from simulations

```mermaid
classDiagram
    class View {
        <<Abstract>>
        +observe(scene)
        +add_asset(asset)
        +remove_asset(asset)
    }
    
    class PyBullet {
        -physics_client
        -scratch_dir
        +run(frame_start, frame_end)
        +check_overlap(obj)
        +save_state(path)
        +get_position_and_rotation(obj_idx)
        +get_velocities(obj_idx)
    }
    
    View <|-- PyBullet
```

Sources: [kubric/simulator/pybullet.py:59-192]()

### Physics Simulation Properties

The PyBullet simulator supports various physical properties:

| Property | Description |
|----------|-------------|
| `mass` | Object mass in kg |
| `static` | Whether the object is immovable |
| `friction` | Lateral friction coefficient |
| `restitution` | Bounciness (0-1) |
| `position` | 3D position vector |
| `quaternion` | Rotation quaternion |
| `velocity` | Linear velocity vector |
| `angular_velocity` | Angular velocity vector |

Sources: [kubric/simulator/pybullet.py:329-346]()

### Simulation Process

The simulation process follows these steps:

1. Physical objects are added to the PyBullet simulation
2. Physics properties are set on each object
3. The simulation runs frame by frame, calculating physics interactions
4. Contact points between objects are detected and recorded as collision events
5. Animation data (positions, rotations, velocities) is captured for each frame
6. The resulting animation is applied to object keyframes for rendering

```mermaid
flowchart TD
    A["Scene Setup"] --> B["Add Assets to Simulator"]
    B --> C["Configure Physics Properties"]
    C --> D["Run Simulation"]
    D --> E["Record Collisions"]
    D --> F["Capture Animation Data"]
    E & F --> G["Apply to Object Keyframes"]
    
    subgraph "Per-step Simulation"
        D1["Get Contact Points"]
        D2["Record Object States"]
        D3["Step Simulation"]
        D1 --> D2 --> D3
    end
```

Sources: [kubric/simulator/pybullet.py:221-305]()

## Integration Between Renderers and Simulators

Renderers and simulators work together in the Kubric pipeline to create physically realistic animations:

```mermaid
sequenceDiagram
    participant Scene
    participant Simulator
    participant Assets
    participant Renderer
    
    Scene->>Simulator: Create and configure
    Scene->>Renderer: Create and configure
    Scene->>Assets: Add to scene
    Assets->>Simulator: Add assets to simulation
    Assets->>Renderer: Add assets to rendering
    Simulator->>Simulator: Run physics simulation
    Simulator->>Assets: Apply simulation as keyframes
    Assets->>Renderer: Updates through observation
    Renderer->>Renderer: Render frames
```

The workflow typically follows these steps:

1. Create a scene with assets, a camera, and physical properties
2. Add both a simulator and a renderer as views to the scene
3. Run the physics simulation to generate animation data
4. Use the renderer to visualize the result

Example workflow:

```python
# Create scene with assets
scene = kb.Scene()
# Add objects, camera, etc.

# Set up simulator and renderer
simulator = kb.PyBullet(scene)
renderer = kb.Blender(scene)

# Run simulation
animation, collisions = simulator.run(
    frame_start=0, 
    frame_end=scene.frame_end
)

# Render the results
frames = renderer.render(
    frames=range(scene.frame_start, scene.frame_end + 1),
    return_layers=["rgba", "depth", "segmentation"]
)
```

Both renderers and simulators provide `add_asset` methods to integrate assets into their respective systems. These methods are automatically called when assets are added to the scene.

Sources: [kubric/renderer/blender.py:375-701](), [kubric/simulator/pybullet.py:87-188]()

## Asset Handling in Renderers and Simulators

### Supported Asset Types

Both the Blender renderer and PyBullet simulator support various asset types, though with different capabilities:

| Asset Type | Blender Support | PyBullet Support |
|------------|----------------|-----------------|
| Cube | ✓ | ✓ |
| Sphere | ✓ | ✓ |
| FileBasedObject | ✓ (.obj, .glb, .gltf, .fbx, .x3d, .blend) | ✓ (.urdf) |
| Lights | ✓ | ✗ |
| Cameras | ✓ | ✗ |
| Materials | ✓ | ✗ |

When an asset is added to a view (renderer or simulator), its properties are observed for changes and synchronized with the corresponding Blender or PyBullet object.

```mermaid
flowchart TD
    Asset["Kubric Asset"]

    subgraph "Renderer"
        RenderObject["Blender Object"]
        Material["Blender Material"]
        Camera["Blender Camera"]
        Light["Blender Light"]
    end

    subgraph "Simulator"
        PhysicsObject["PyBullet Body"]
    end

    Asset -->|"add_asset()"|RenderObject
    Asset -->|"add_asset()"|Material
    Asset -->|"add_asset()"|Camera
    Asset -->|"add_asset()"|Light
    Asset -->|"add_asset()"|PhysicsObject
    
    Asset -.->|"property changes"|RenderObject
    Asset -.->|"property changes"|Material
    Asset -.->|"property changes"|Camera
    Asset -.->|"property changes"|Light
    Asset -.->|"property changes"|PhysicsObject
```

Sources: [kubric/renderer/blender.py:375-701](), [kubric/simulator/pybullet.py:87-188]()

### Conversion Between Simulation and Rendering

For file-based objects, Kubric allows separate files for rendering and simulation:

- `render_filename`: Path to the file used for visual representation (like .obj, .gltf)
- `simulation_filename`: Path to the file used for physics simulation (like .urdf)

The `kubasic.py` script demonstrates how visual geometry and collision geometry can be prepared from a single source:

1. Visual geometry is exported as an .obj file with materials
2. Collision geometry is simplified using PyBullet's VHACD algorithm
3. A URDF file is created to describe the physical properties

Sources: [kubric/scripts/kubasic.py:62-146]()

## Conclusion

Renderers and simulators are core components of the Kubric pipeline, responsible for visualization and physics respectively. By implementing the common `View` interface, they seamlessly integrate with the scene system while providing specialized functionality.

The Blender renderer offers high-quality visualization with multiple output layers, while the PyBullet simulator provides realistic physics interactions. Together, they enable the creation of physically accurate synthetic data for computer vision tasks.

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubric/__init__.py](kubric/__init__.py)
- [kubric/assets/__init__.py](kubric/assets/__init__.py)
- [kubric/assets/asset_preprocessing.py](kubric/assets/asset_preprocessing.py)
- [kubric/assets/asset_source.py](kubric/assets/asset_source.py)
- [kubric/assets/utils.py](kubric/assets/utils.py)
- [kubric/utils.py](kubric/utils.py)
- [test/test_blender.py](test/test_blender.py)
- [test/test_postprocessing.py](test/test_postprocessing.py)

</details>



The Asset Management system in Kubric provides a structured way to source, load, and preprocess 3D assets used in simulations and renderings. This page describes how assets are defined, loaded from various sources, and prepared for use within the Kubric framework.

For information about using assets in scenes, see [Scene System](#2.1). For details about object types and hierarchies, see [Assets and Objects](#2.2).

## Asset Source System Overview

The core of Kubric's asset management is the `AssetSource` class. This system enables loading 3D models, textures, and other assets from local or remote sources while handling caching, preprocessing, and cleanup.

```mermaid
flowchart TD
    subgraph "Asset Source System"
        AssetSource["AssetSource"] --> |"inherits from"| ClosableResource["ClosableResource"]
        AssetSource --> |"creates"| Asset["Asset Instances"]
        AssetSource --> |"loads from"| Manifest["Asset Manifest"]
        AssetSource --> |"manages"| LocalCache["Local Cache"]
        
        Manifest --> |"describes"| AssetEntry["Asset Entry"]
        AssetEntry --> AssetType["Asset Type"]
        AssetEntry --> AssetPath["Asset Path"]
        AssetEntry --> AssetMetadata["Asset Metadata"]
        AssetEntry --> AssetKwargs["Asset Constructor Args"]
        
        LocalCache --> |"stores"| ExtractedAssets["Extracted Asset Files"]
    end
    
    subgraph "Input Sources"
        RemoteSource["Remote Storage\n(GCS, etc)"]
        LocalSource["Local Files"]
    end
    
    subgraph "Asset Types"
        FileBasedObject["FileBasedObject"]
        Texture["Texture"]
    end
    
    RemoteSource --> |"fetched to"| LocalCache
    LocalSource --> |"copied to"| LocalCache
    AssetType --> |"resolves to"| FileBasedObject
    AssetType --> |"resolves to"| Texture
```

Sources: [kubric/assets/asset_source.py:59-242](), [kubric/__init__.py:58-59]()

## Asset Manifests

Assets are typically defined in JSON manifest files that catalog available assets. Each entry in the manifest includes the asset type, file path, constructor arguments, and metadata.

Example manifest structure:
```
{
  "name": "KuBasic",
  "data_dir": "gs://kubric-public/assets/KuBasic",
  "assets": {
    "cube": {
      "asset_type": "FileBasedObject",
      "path": "cube.tar.gz",
      "kwargs": {
        "scale": 1.0
      },
      "metadata": {
        "category": "primitive",
        "license": "CC0"
      }
    },
    "dome": {
      "asset_type": "FileBasedObject",
      "path": "dome.tar.gz",
      "kwargs": {
        "scale": 100.0
      },
      "metadata": {
        "category": "environment"
      }
    }
  }
}
```

An `AssetSource` can be created from a manifest file using the class method `from_manifest()`:

```mermaid
sequenceDiagram
    participant User
    participant AssetSource
    participant FileIO
    participant RemoteStorage
    participant LocalCache
    
    User->>AssetSource: from_manifest(manifest_path, scratch_dir)
    AssetSource->>FileIO: read_json(manifest_path)
    FileIO-->>AssetSource: manifest data
    AssetSource->>AssetSource: Initialize with manifest data
    AssetSource-->>User: AssetSource instance
    
    User->>AssetSource: create("cube")
    AssetSource->>AssetSource: Find asset entry in manifest
    AssetSource->>AssetSource: Resolve asset type and path
    AssetSource->>AssetSource: fetch(asset_path, asset_id)
    AssetSource->>RemoteStorage: Copy file to local cache
    RemoteStorage-->>LocalCache: asset.tar.gz
    AssetSource->>LocalCache: Extract archive
    AssetSource->>AssetSource: Construct asset with kwargs
    AssetSource-->>User: Asset instance
```

Sources: [kubric/assets/asset_source.py:63-79](), [kubric/assets/asset_source.py:167-217]()

## Asset Fetching and Caching

When assets are requested, Kubric first checks if they exist in the local cache. If not, they are fetched from the source location (which could be remote storage like GCS), extracted, and stored in a temporary directory for future use.

```mermaid
flowchart LR
    subgraph "Asset Fetching Process"
        direction TB
        Request["Request asset\nby ID"] --> LocalCheck["Check local cache"]
        LocalCheck -->|"Not present"| FetchRemote["Fetch from\nremote source"]
        LocalCheck -->|"Present"| UseLocal["Use cached version"]
        FetchRemote --> Extract["Extract tar.gz"]
        Extract --> Cache["Store in local cache"]
        Cache --> ReturnPath["Return local path"]
        UseLocal --> ReturnPath
    end
```

Sources: [kubric/assets/asset_source.py:219-241]()

## Asset Creation Workflow

The creation of an asset involves several steps, from identifying the asset in the manifest to constructing it with the appropriate parameters and metadata.

```mermaid
flowchart TD
    subgraph "Asset Creation Process"
        Start["create(asset_id)"] --> FindEntry["Find asset entry\nin manifest"]
        FindEntry --> ResolveType["Resolve asset type\n(FileBasedObject, Texture)"]
        ResolveType --> ResolvePath["Resolve asset path"]
        ResolvePath --> NeedsFetch{"Path exists?"}
        NeedsFetch -->|"Yes"| FetchAsset["Fetch and extract\nasset files"]
        NeedsFetch -->|"No"| BuildArgs["Build constructor\narguments"]
        FetchAsset --> BuildArgs
        BuildArgs --> AdjustPaths["Adjust paths in args\n(replace {asset_dir})"]
        AdjustPaths --> CreateAsset["Create asset instance"]
        CreateAsset --> AddMetadata["Add metadata\nfrom manifest"]
        AddMetadata --> ReturnAsset["Return asset"]
    end
```

Sources: [kubric/assets/asset_source.py:167-217]()

## Asset Resource Management

`AssetSource` inherits from `ClosableResource`, which provides a mechanism for tracking and cleaning up resources. When an `AssetSource` is no longer needed, the `close()` method should be called to remove temporary files.

```mermaid
classDiagram
    class ClosableResource {
        -_set_of_open_resources: WeakSet
        +__init__()
        +close()
        +close_all()
    }
    
    class AssetSource {
        -name: str
        -data_dir: PathLike
        -local_dir: Path
        -_assets: Dict
        +__init__(name, data_dir, assets, scratch_dir)
        +close()
        +__enter__()
        +__exit__()
        +from_manifest(manifest_path, scratch_dir)
        +create(asset_id, add_metadata, **kwargs)
        +fetch(asset_path, asset_id)
        +get_test_split(fraction)
        -_resolve_asset_type(asset_type)
        -_resolve_asset_path(path, asset_id)
        -_adjust_paths(asset_kwargs, asset_dir)
    }
    
    ClosableResource <|-- AssetSource
```

Sources: [kubric/assets/asset_source.py:34-57](), [kubric/assets/asset_source.py:96-102](), [kubric/assets/__init__.py:15]()

## Asset Preprocessing

Before assets can be used in simulations or renderings, they often need preprocessing. The `asset_preprocessing.py` module provides utilities for:

1. Creating and validating Trimesh objects
2. Centering meshes
3. Computing physical properties (mass, inertia, etc.)
4. Exporting assets to different formats (OBJ, URDF)

```mermaid
flowchart TD
    subgraph "Asset Preprocessing"
        ObjFile["3D Object File"] --> CreateTrimesh["Create Trimesh"]
        CreateTrimesh --> Validate["Validate Mesh\n(watertight, etc.)"]
        Validate --> ComputeProps["Compute Physical\nProperties"]
        ComputeProps --> CenterMesh["Center Mesh"]
        CenterMesh --> ExportVis["Export Visual\nGeometry"]
        CenterMesh --> ConvexHull["Create Convex Hull\nfor Collision"]
        ConvexHull --> ExportColl["Export Collision\nGeometry"]
        ExportVis --> CreateURDF["Create URDF File"]
        ExportColl --> CreateURDF
        ComputeProps --> CreateURDF
        CreateURDF --> PackTarGz["Pack as tar.gz"]
    end
```

Sources: [kubric/assets/asset_preprocessing.py:88-257]()

## Practical Usage Examples

### Creating an AssetSource from a Manifest

```python
# Create an asset source from a manifest file
asset_source = kb.AssetSource.from_manifest(
    "gs://kubric-public/assets/KuBasic.json",
    scratch_dir="/tmp/kubric_cache"
)

# Use with context manager for automatic cleanup
with kb.AssetSource.from_manifest("gs://kubric-public/assets/KuBasic.json") as source:
    # source will be automatically closed when exiting the context
    cube = source.create("cube")
```

### Creating Assets from an AssetSource

```python
# Create a simple asset
cube = asset_source.create("cube", scale=2.0)

# Create an asset with custom properties
sphere = asset_source.create(
    "sphere", 
    scale=1.5, 
    position=(0, 0, 1),
    material=kb.PrincipledBSDFMaterial(color=kb.Color.from_name("red"))
)
```

### Using Utility Functions for Common Assets

The `utils.py` module provides helper functions for creating common asset setups:

```python
# Create CLEVR-style lighting
lights = kb.assets.utils.get_clevr_lights()

# Create a random object with materials
obj = kb.assets.utils.get_random_kubasic_object(
    asset_source,
    objects_set="kubasic",  # or "clevr"
    color_strategy="uniform_hue",
    size_strategy="uniform"
)
```

Sources: [kubric/assets/utils.py:28-141]()

## Best Practices

1. **Use context managers for AssetSource**: This ensures proper cleanup of temporary files.
   ```python
   with kb.AssetSource.from_manifest("path/to/manifest.json") as source:
       # work with source...
   ```

2. **Reuse AssetSource objects**: Creating multiple instances of the same asset source is inefficient.

3. **Specify a scratch directory**: By default, assets are extracted to a temporary directory. For better performance across multiple runs, specify a persistent scratch directory.

4. **Clean up resources**: Call `ClosableResource.close_all()` to ensure all resources are cleaned up, especially in long-running programs.
   ```python
   # At the end of your program
   kb.assets.ClosableResource.close_all()
   ```

5. **Consider asset test/train splits**: For machine learning applications, use `get_test_split()` to create consistent train/test splits of your assets.

Sources: [kubric/assets/asset_source.py:243-258](), [kubric/utils.py:114-125]()

## Resource Limitations and Considerations

- **Memory usage**: Large assets can consume significant memory when loaded.
- **Disk space**: The local cache can grow large with many assets.
- **Network bandwidth**: Remote assets need to be downloaded, which can be slow for large assets.
- **Cleanup**: Failing to close AssetSource objects can leave temporary files on disk.

The `ClosableResource` system helps manage these resources, but it's important to be mindful of resource usage, especially when working with large assets or in constrained environments.

Sources: [kubric/assets/asset_source.py:34-57](), [kubric/utils.py:114-125]()

---

# Page: Asset Sources

# Asset Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubric/__init__.py](kubric/__init__.py)
- [kubric/assets/asset_source.py](kubric/assets/asset_source.py)
- [kubric/utils.py](kubric/utils.py)
- [shapenet2kubric/convert.py](shapenet2kubric/convert.py)
- [shapenet2kubric/parfor.py](shapenet2kubric/parfor.py)
- [shapenet2kubric/pybullet_vhacd.py](shapenet2kubric/pybullet_vhacd.py)
- [shapenet2kubric/shapenet_denylist.py](shapenet2kubric/shapenet_denylist.py)
- [shapenet2kubric/urdf_template.py](shapenet2kubric/urdf_template.py)

</details>



The Asset Sources system in Kubric provides a unified interface for loading, managing, and creating 3D assets from various locations. This system handles the retrieval, unpacking, and preprocessing of assets, making them ready for use in scenes, rendering, and physics simulations.

For information about how assets are preprocessed after loading, see [Asset Preprocessing](#3.2).

## Overview and Purpose

The Asset Sources system acts as a bridge between external asset repositories (local files, remote storage, or databases) and Kubric's internal asset representation. It provides functionality to:

1. Load assets from manifest files that describe collections of assets
2. Fetch assets from local or remote sources
3. Unpack compressed asset archives
4. Create appropriate asset instances with necessary metadata
5. Manage the lifecycle of temporary asset files

```mermaid
flowchart TD
    subgraph "Asset Source System"
        Manifest["Asset Manifest
        - Asset metadata
        - File paths
        - Asset types"]
        
        AssetSource["AssetSource Class
        - Load from manifest
        - Create assets
        - Fetch and unpack"]
        
        LocalCache["Local Cache
        - Temporary storage
        - Extracted assets"]
    end
    
    subgraph "External Sources"
        RemoteStorage["Remote Storage
        - GCS/S3 buckets
        - HTTP servers"]
        
        LocalFiles["Local Files
        - File system assets
        - User-created assets"]
        
        ExternalDB["External Databases
        - ShapeNet
        - Google Scanned Objects"]
    end
    
    subgraph "Kubric Core"
        Scene["Scene"]
        Objects["Object3D / PhysicalObject"]
        Materials["Materials / Textures"]
    end
    
    ExternalDB -->|"Export/Convert"| RemoteStorage
    RemoteStorage -->|"Fetch"| AssetSource
    LocalFiles -->|"Load"| AssetSource
    Manifest -->|"Define"| AssetSource
    AssetSource -->|"Extract to"| LocalCache
    AssetSource -->|"Create"| Objects
    AssetSource -->|"Create"| Materials
    Objects --> Scene
    Materials --> Objects
```

Diagram: Asset Source System Architecture

Sources: [kubric/assets/asset_source.py:59-242](), [kubric/__init__.py:59]()

## The AssetSource Class

The central component of the Asset Sources system is the `AssetSource` class, which inherits from `ClosableResource` to manage temporary file cleanup. This class provides methods to create, fetch, and manage assets.

```mermaid
classDiagram
    class ClosableResource {
        -_set_of_open_resources: WeakSet
        +__init__()
        +close()
        +close_all()
    }
    
    class AssetSource {
        -name: str
        -data_dir: Path
        -local_dir: Path
        -_assets: Dict
        +from_manifest(manifest_path, scratch_dir): AssetSource
        +__init__(name, data_dir, assets, scratch_dir)
        +close()
        +db: pandas.DataFrame
        +categories: List[str]
        +all_asset_ids: List[str]
        -_resolve_asset_type(asset_type): Type
        -_resolve_asset_path(path, asset_id): Path
        -_adjust_paths(asset_kwargs, asset_dir): Dict
        +create(asset_id, add_metadata, **kwargs): Asset
        +fetch(asset_path, asset_id): Path
        +get_test_split(fraction): Tuple[List, List]
    }
    
    ClosableResource <|-- AssetSource
```

Diagram: AssetSource Class Structure

Sources: [kubric/assets/asset_source.py:34-57](), [kubric/assets/asset_source.py:59-258]()

### Key Methods

#### Creating an AssetSource

An AssetSource can be created either directly or from a manifest file:

```python
# Create from manifest
asset_source = AssetSource.from_manifest("path/to/manifest.json", scratch_dir="/tmp")

# Create directly
asset_source = AssetSource(
    name="my_assets",
    data_dir="path/to/assets",
    assets=asset_dict,
    scratch_dir="/tmp"
)
```

The `from_manifest` method [kubric/assets/asset_source.py:63-79]() loads a JSON manifest file that describes a collection of assets and their metadata.

Sources: [kubric/assets/asset_source.py:63-79](), [kubric/assets/asset_source.py:81-94]()

#### Creating Assets

The `create` method is used to instantiate assets defined in the manifest:

```python
# Create an asset by ID
sphere = asset_source.create("sphere_001")

# Create with custom parameters
box = asset_source.create("box_001", scale=2.0, mass=5.0)
```

This method performs these steps:
1. Looks up the asset entry in the manifest
2. Determines the asset type and path
3. Fetches and unpacks the asset if needed
4. Constructs parameters for the asset
5. Creates the asset instance with appropriate metadata

Sources: [kubric/assets/asset_source.py:167-217]()

## Asset Manifest Format

Asset manifests are JSON files that describe collections of assets. Each entry in the manifest includes:

1. Asset type (e.g., `FileBasedObject`, `Texture`)
2. Path to the asset file (can be local or remote)
3. Constructor parameters for the asset
4. Metadata about the asset

Example manifest format:

```json
{
  "name": "My Asset Collection",
  "data_dir": "gs://kubric-public/assets/my_collection",
  "assets": {
    "sphere_001": {
      "asset_type": "FileBasedObject",
      "path": "sphere_001.tar.gz",
      "kwargs": {
        "scale": 1.0,
        "bounds": [[-1, -1, -1], [1, 1, 1]]
      },
      "metadata": {
        "category": "sphere",
        "author": "Kubric Team"
      }
    },
    "wood_texture": {
      "asset_type": "Texture",
      "path": "textures/wood.png",
      "kwargs": {
        "resolution": [1024, 1024]
      },
      "metadata": {
        "category": "texture",
        "material": "wood"
      }
    }
  }
}
```

The `AssetSource` class provides the `db` property that exposes this manifest data as a pandas DataFrame for easy filtering and selection.

Sources: [kubric/assets/asset_source.py:110-125](), [kubric/assets/asset_source.py:127-133]()

## Asset Loading Process

When an asset is created, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant AssetSource
    participant FileSystem
    participant RemoteStorage
    participant AssetClass

    User->>AssetSource: create("asset_id")
    AssetSource->>AssetSource: Look up asset entry in manifest
    
    alt Asset needs to be fetched
        AssetSource->>FileSystem: Check if asset is in local cache
        
        alt Asset not in local cache
            AssetSource->>RemoteStorage: Fetch asset archive
            RemoteStorage-->>AssetSource: Return asset archive
            AssetSource->>FileSystem: Save to local_dir
            AssetSource->>FileSystem: Extract archive
        end
        
        FileSystem-->>AssetSource: Return path to extracted asset
    end
    
    AssetSource->>AssetSource: Construct kwargs with adjusted paths
    AssetSource->>AssetClass: Instantiate with kwargs
    AssetClass-->>AssetSource: Return asset instance
    AssetSource->>AssetSource: Add metadata to asset
    AssetSource-->>User: Return asset instance
```

Diagram: Asset Loading Process

Sources: [kubric/assets/asset_source.py:167-217](), [kubric/assets/asset_source.py:219-241]()

### Path Resolution

Asset paths in the manifest can be:
1. Absolute paths to remote storage (e.g., `gs://bucket/path`)
2. Relative paths within the `data_dir`
3. Empty strings, in which case the path is derived from the asset ID

The `_resolve_asset_path` method [kubric/assets/asset_source.py:146-152]() handles this resolution.

Additionally, paths within asset parameters can include the placeholder `{asset_dir}`, which is replaced with the actual path to the extracted asset. This is handled by the `_adjust_paths` method [kubric/assets/asset_source.py:155-165]().

Sources: [kubric/assets/asset_source.py:146-152](), [kubric/assets/asset_source.py:155-165]()

## Asset Fetching and Caching

Assets are fetched from their source location and cached locally in a temporary directory. The `fetch` method [kubric/assets/asset_source.py:219-241]() handles this process:

1. Determine the local path for the asset
2. If the asset doesn't exist locally, copy it from the source
3. Extract the archived asset (usually a tar.gz file)
4. Return the path to the extracted asset

The local cache is automatically cleaned up when the `AssetSource` is closed, either explicitly via `close()` or implicitly via the context manager interface (`with` statement).

Sources: [kubric/assets/asset_source.py:219-241](), [kubric/assets/asset_source.py:96-108]()

## Converting External Assets for Kubric

Kubric includes tools for converting external asset repositories, such as ShapeNet, into the format required by Kubric. The `shapenet2kubric` directory contains scripts for this purpose.

```mermaid
flowchart LR
    subgraph "ShapeNet Conversion Pipeline"
        direction TB
        OBJ["Original OBJ Files"]
        Stage0["Stage 0: OBJ to GLB 
        Convert to visual geometry"]
        Stage1["Stage 1: Create Watertight Mesh
        Make mesh manifold"]
        Stage2["Stage 2: Create Collision Geometry
        Using VHACD"]
        Stage3["Stage 3: Clean Visual Mesh
        Using Blender"]
        Stage4["Stage 4: Generate URDF & Metadata
        Create physics properties"]
        Stage5["Stage 5: Package Assets
        Create .tar.gz archive"]
        Stage6["Stage 6: Move to Target Location
        Organize in data directory"]
        
        OBJ --> Stage0
        Stage0 --> Stage1
        Stage1 --> Stage2
        Stage2 --> Stage3
        Stage3 --> Stage4
        Stage4 --> Stage5
        Stage5 --> Stage6
    end
    
    subgraph "Kubric Asset Format"
        KubricArchive["Asset Archive (.tar.gz)"]
        VisualGeometry["visual_geometry.glb"]
        CollisionGeometry["collision_geometry.obj"]
        WatertightMesh["model_watertight.obj"]
        URDF["object.urdf"]
        Metadata["data.json"]
        
        KubricArchive --> VisualGeometry
        KubricArchive --> CollisionGeometry
        KubricArchive --> WatertightMesh
        KubricArchive --> URDF
        KubricArchive --> Metadata
    end
    
    Stage6 --> KubricArchive
```

Diagram: ShapeNet to Kubric Conversion Pipeline

Sources: [shapenet2kubric/convert.py:42-293](), [shapenet2kubric/parfor.py:126-157]()

### Conversion Stages

The conversion process involves several stages:

1. **Stage 0**: Convert OBJ to GLB for visual geometry
2. **Stage 1**: Create watertight mesh using manifold tool
3. **Stage 2**: Generate collision geometry using VHACD
4. **Stage 3**: Clean the visual mesh using Blender
5. **Stage 4**: Generate URDF file and metadata
6. **Stage 5**: Package assets into a tar.gz archive
7. **Stage 6**: Move archive to target location

Each stage builds on the previous one, creating the necessary files for Kubric to use the asset for both rendering and physics simulation.

Sources: [shapenet2kubric/convert.py:42-69](), [shapenet2kubric/convert.py:74-98](), [shapenet2kubric/convert.py:104-132](), [shapenet2kubric/convert.py:138-160](), [shapenet2kubric/convert.py:199-262](), [shapenet2kubric/convert.py:270-293](), [shapenet2kubric/convert.py:295-315]()

## Practical Usage Examples

### Loading Assets from a Manifest

```python
import kubric as kb

# Create an asset source from a manifest
asset_source = kb.AssetSource.from_manifest(
    "gs://kubric-public/assets/GSO/GSO.json",
    scratch_dir="/tmp/kubric_cache"
)

# Create a scene
scene = kb.Scene(resolution=(640, 480))

# Create an asset and add it to the scene
chair = asset_source.create("chair_123")
scene.add(chair)

# Close the asset source when done to clean up temporary files
asset_source.close()
```

### Using Asset Source as a Context Manager

```python
import kubric as kb

# Use the asset source as a context manager to auto-clean
with kb.AssetSource.from_manifest("gs://kubric-public/assets/CLEVR/CLEVR.json") as source:
    # Get all asset IDs in the collection
    all_ids = source.all_asset_ids
    
    # Filter assets by category using the pandas DataFrame
    metal_objects = source.db[source.db.material == "metal"]
    
    # Create and add some assets to the scene
    scene = kb.Scene()
    for asset_id in metal_objects.id[:5]:
        obj = source.create(asset_id)
        scene.add(obj)
```

### Creating a Train/Test Split

The AssetSource provides a method to create consistent train/test splits for experiments:

```python
train_ids, test_ids = asset_source.get_test_split(fraction=0.1)
```

This method ensures that the same assets are used consistently for training and testing across different runs.

Sources: [kubric/assets/asset_source.py:243-258]()

## Key Considerations

1. **Resource Management**: Always close AssetSource instances when done to clean up temporary files. Use the context manager pattern when possible.

2. **Remote Assets**: When working with remote assets, ensure you have proper access permissions and sufficient bandwidth.

3. **Asset Format**: Assets should follow Kubric's expected format, including:
   - Visual geometry (GLB or other supported format)
   - Collision geometry (typically OBJ)
   - Metadata (data.json)
   - Physics properties (URDF or similar)

4. **ShapeNet Integration**: When using ShapeNet, you need to agree to their terms and conditions and obtain the correct manifest URL.

5. **Denied Assets**: Some assets might be problematic for various reasons. The ShapeNet conversion tools include a denylist of such assets.

Sources: [kubric/assets/asset_source.py:68-72](), [shapenet2kubric/shapenet_denylist.py:19-135]()

---

# Page: Asset Preprocessing

# Asset Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kubric/assets/__init__.py](kubric/assets/__init__.py)
- [kubric/assets/asset_preprocessing.py](kubric/assets/asset_preprocessing.py)
- [kubric/assets/utils.py](kubric/assets/utils.py)
- [shapenet2kubric/convert.py](shapenet2kubric/convert.py)
- [shapenet2kubric/parfor.py](shapenet2kubric/parfor.py)
- [shapenet2kubric/pybullet_vhacd.py](shapenet2kubric/pybullet_vhacd.py)
- [shapenet2kubric/shapenet_denylist.py](shapenet2kubric/shapenet_denylist.py)
- [shapenet2kubric/urdf_template.py](shapenet2kubric/urdf_template.py)
- [test/test_blender.py](test/test_blender.py)
- [test/test_postprocessing.py](test/test_postprocessing.py)

</details>



This page documents the asset preprocessing systems in Kubric, which transform raw 3D models into simulation-ready assets with physical properties. Asset preprocessing is a critical step that bridges the gap between raw 3D models and assets that can be accurately rendered and physically simulated in Kubric scenes.

For information about how assets are sourced and loaded, see [Asset Sources](#3.1). For details on how processed assets are used in the scene system, see [Assets and Objects](#2.2).

## Overview of Asset Preprocessing

Asset preprocessing in Kubric involves converting raw 3D model files into format-specific assets with accurately calculated physical properties, appropriate collision geometry, and metadata. This process ensures that assets behave realistically in both rendering and physics simulations.

```mermaid
flowchart TD
    subgraph "Input"
        raw["Raw 3D Model
        (.obj, .fbx, etc.)"]
    end

    subgraph "Asset Preprocessing"
        vis["Visual Geometry Processing
        - Format conversion
        - Mesh cleanup
        - Material handling"]
        
        phys["Physical Property Calculation
        - Mass and density
        - Center of mass
        - Inertia tensor"]
        
        coll["Collision Geometry
        - Simplified mesh
        - Convex decomposition
        - Watertight verification"]
        
        meta["Metadata Generation
        - JSON data file
        - Physical properties
        - Mesh statistics"]
        
        urdf["URDF Creation
        - Physics parameters
        - Collision and visual links
        - Inertial properties"]
        
        raw --> vis
        vis --> phys
        phys --> coll
        phys --> urdf
        vis --> meta
        phys --> meta
        coll --> urdf
    end
    
    subgraph "Output"
        kubric["Kubric Asset
        - Visual geometry (.obj/.glb)
        - Collision geometry (.obj)
        - URDF file
        - Metadata (data.json)"]
    end
    
    meta --> kubric
    urdf --> kubric
    coll --> kubric
    vis --> kubric
```

Sources: [kubric/assets/asset_preprocessing.py:105-134](), [shapenet2kubric/convert.py:198-253]()

## Asset Preprocessing Core Components

Kubric's asset preprocessing system consists of several key components that work together to transform raw 3D models into simulation-ready assets:

```mermaid
classDiagram
    class "TrimeshProcessor" {
        create_trimesh_from_obj()
        get_object_properties()
    }
    
    class "MeshTransformer" {
        center_mesh_around()
        apply_transformations()
    }
    
    class "URDFGenerator" {
        save_urdf()
        URDF_TEMPLATE
    }
    
    class "CollisionMeshGenerator" {
        save_collision_geometry()
        pybullet_vhacd()
    }
    
    class "VisualGeometryProcessor" {
        save_visual_geometry()
        select()
        center()
    }
    
    class "MetadataGenerator" {
        save_properties()
    }
    
    class "AssetPackager" {
        compress_object_dir()
        kubricify()
    }
    
    "TrimeshProcessor" --> "MeshTransformer"
    "TrimeshProcessor" --> "URDFGenerator"
    "MeshTransformer" --> "VisualGeometryProcessor"
    "MeshTransformer" --> "CollisionMeshGenerator"
    "VisualGeometryProcessor" --> "AssetPackager"
    "CollisionMeshGenerator" --> "AssetPackager"
    "URDFGenerator" --> "AssetPackager"
    "TrimeshProcessor" --> "MetadataGenerator"
    "MetadataGenerator" --> "AssetPackager"
```

Sources: [kubric/assets/asset_preprocessing.py:59-304]()

### Visual Geometry Processing

The visual geometry processing component handles the conversion and preparation of 3D models for rendering. This includes:

1. **Model Format Conversion**: Converting between different 3D model formats (e.g., OBJ to GLB)
2. **Mesh Cleanup**: Removing unnecessary geometry, fixing mesh issues
3. **Mesh Centering**: Centering the mesh around its center of mass for proper physics
4. **Transformation Application**: Applying scale and rotation transformations

Key functions include:
- `create_trimesh_from_obj()`: Converts Blender mesh objects to Trimesh objects for processing
- `center_mesh_around()`: Centers a mesh around a specific point (typically center of mass)
- `apply_transformations()`: Applies transformations like rotation and scale to objects
- `save_visual_geometry()`: Exports the visual geometry to an OBJ file

Sources: [kubric/assets/asset_preprocessing.py:63-87](), [kubric/assets/asset_preprocessing.py:137-154](), [kubric/assets/asset_preprocessing.py:277-287]()

### Physical Properties Calculation

This component calculates the physical properties of 3D models needed for accurate physics simulation:

1. **Mass and Density**: Calculated based on volume and assigned material density
2. **Center of Mass**: Computed based on the geometry
3. **Inertia Tensor**: Calculated for proper rotational physics
4. **Material Properties**: Setting friction, restitution, etc.

The main function here is `get_object_properties()`, which computes a wide range of physical properties for an object:

```
properties = {
    "id": obj.name,
    "material": obj.active_material.name if obj.active_material else None,
    "density": roundf(tmesh.density),
    "friction": roundf(friction),
    "nr_vertices": len(tmesh.vertices),
    "nr_faces": len(tmesh.faces),
    "bounds": rounda(tmesh.bounds),
    "area": roundf(tmesh.area),
    "volume": roundf(tmesh.volume),
    "mass": roundf(tmesh.mass),
    "center_mass": rounda(tmesh.center_mass),
    "inertia": rounda(tmesh.moment_inertia),
    "is_convex": tmesh.is_convex,
    "euler_number": tmesh.euler_number,
}
```

Sources: [kubric/assets/asset_preprocessing.py:105-134]()

### Collision Geometry Generation

The collision geometry component creates simplified mesh representations for efficient physics simulations:

1. **VHACD Algorithm**: Uses Volumetric Hierarchical Approximate Convex Decomposition to create simplified collision meshes
2. **Convex Hull Generation**: For non-convex objects, a convex hull is generated as an approximation
3. **Mesh Validation**: Ensures meshes are watertight and suitable for physics

Key functions:
- `save_collision_geometry()`: Exports collision geometry to an OBJ file
- Externally, the system may use tools like PyBullet's VHACD implementation to generate collision meshes

Sources: [kubric/assets/asset_preprocessing.py:267-274](), [shapenet2kubric/pybullet_vhacd.py:20-22]()

### URDF Generation

The URDF (Unified Robot Description Format) generation component creates XML files that describe an object's physical properties for simulation:

1. **URDF Template**: A template XML structure used for all assets
2. **Physics Parameters**: Including mass, inertia, and friction
3. **Visual and Collision Links**: References to the visual and collision geometries

The main function here is `save_urdf()`, which fills in the URDF template with the object's properties:

```xml
<robot name="{id}">
    <link name="base">
        <contact>
            <lateral_friction value="{friction}" />  
        </contact>
        <inertial>
            <origin xyz="{center_mass[0]} {center_mass[1]} {center_mass[2]}" />
            <mass value="{mass}" />
            <inertia ixx="{inertia[0][0]}" ixy="{inertia[0][1]}" 
                     ixz="{inertia[0][2]}" iyy="{inertia[1][1]}" 
                     iyz="{inertia[1][2]}" izz="{inertia[2][2]}" />
        </inertial>
        <visual>
            <origin xyz="0 0 0" />
            <geometry>
                <mesh filename="visual_geometry.obj" />
            </geometry>
        </visual>
        <collision>
            <origin xyz="0 0 0" />
            <geometry>
                <mesh filename="collision_geometry.obj" />
            </geometry>
        </collision>
    </link>
</robot>
```

Sources: [kubric/assets/asset_preprocessing.py:29-56](), [kubric/assets/asset_preprocessing.py:290-295]()

### Metadata Generation

This component creates structured metadata for assets:

1. **JSON Data**: Creates a data.json file with all object properties
2. **Asset Metadata**: Includes information like category, ID, and physical properties
3. **Model Statistics**: Stores vertex count, face count, volume, etc.

Key function: `save_properties()`, which writes the object properties to a JSON file.

Sources: [kubric/assets/asset_preprocessing.py:297-303](), [shapenet2kubric/convert.py:233-255]()

## Asset Preprocessing Workflow

The full asset preprocessing workflow combines all these components to transform raw 3D models into Kubric assets:

```mermaid
sequenceDiagram
    participant "Raw 3D Model" as raw
    participant "Mesh Processor" as mesh
    participant "Property Calculator" as props
    participant "Collision Generator" as collision
    participant "URDF Generator" as urdf
    participant "Metadata Generator" as meta
    participant "Asset Packager" as package
    
    raw->>mesh: Import raw model
    mesh->>mesh: Center mesh
    mesh->>mesh: Apply transformations
    mesh->>props: Calculate physical properties
    
    props->>collision: Generate collision geometry
    props->>urdf: Generate URDF
    props->>meta: Generate metadata
    
    mesh->>package: Export visual geometry
    collision->>package: Export collision geometry
    urdf->>package: Save URDF file
    meta->>package: Save data.json
    
    package->>package: Compress into tar.gz
```

The main entry point for this workflow is the `kubricify()` function, which orchestrates the entire process:

```python
def kubricify(output_folder, obj=None, density=None, friction=None):
    # Get active object if none specified
    # Apply transformations
    # Convert to trimesh for validation
    # Center the mesh around its center of mass
    # Compute physical properties
    # Export files (visual, collision, URDF, JSON)
    # Compress the output directory
```

Sources: [kubric/assets/asset_preprocessing.py:211-257]()

## ShapeNet to Kubric Conversion Pipeline

Kubric provides a specialized pipeline for converting ShapeNet 3D models to Kubric assets. This multi-stage pipeline is implemented in `shapenet2kubric/convert.py` and handles large-scale batch processing of ShapeNet models.

```mermaid
flowchart TD
    s0["Stage 0: OBJ to GLB Conversion
    OBJ → GLB (visual_geometry_pre.glb)"]
    
    s1["Stage 1: Watertight Mesh
    Manifold tool → model_watertight.obj"]
    
    s2["Stage 2: Collision Geometry
    PyBullet VHACD → collision_geometry.obj"]
    
    s3["Stage 3: Visual Geometry Cleanup
    Blender cleanup → visual_geometry.glb"]
    
    s4["Stage 4: Generate URDF & Metadata
    Properties → object.urdf, data.json"]
    
    s5["Stage 5: Compress Asset
    All files → kubric.tar.gz"]
    
    s6["Stage 6: Move to Output Directory
    category_id_asset_id.tar.gz"]
    
    s0 --> s1
    s1 --> s2
    s0 --> s3
    s2 --> s4
    s3 --> s4
    s4 --> s5
    s5 --> s6
```

Each stage performs a specific task in the asset preprocessing pipeline:

| Stage | Function | Purpose |
|-------|----------|---------|
| 0 | `stage0` | Converts OBJ models to GLB format using obj2gltf |
| 1 | `stage1` | Creates watertight meshes using the manifold tool |
| 2 | `stage2` | Generates collision geometry using PyBullet's VHACD |
| 3 | `stage3` | Cleans up the visual mesh using Blender |
| 4 | `stage4` | Generates URDF and metadata files with physical properties |
| 5 | `stage5` | Compresses all files into a tar.gz archive |
| 6 | `stage6` | Moves the archive to the output directory with a standardized naming |

The entire pipeline can be run in parallel using the `parfor.py` script, which distributes the processing across multiple CPU cores.

Sources: [shapenet2kubric/convert.py:42-316](), [shapenet2kubric/parfor.py:127-148]()

## Structure of a Processed Kubric Asset

After preprocessing, a Kubric asset has the following structure:

```
asset_name.tar.gz
├── visual_geometry.glb/obj   # Visual mesh for rendering
├── collision_geometry.obj    # Simplified collision mesh for physics
├── model_watertight.obj      # Watertight version of the mesh (optional)
├── object.urdf               # URDF file with physical properties
└── data.json                 # Metadata and properties
```

The `data.json` file contains comprehensive information about the asset:

```json
{
    "id": "asset_id",
    "asset_type": "FileBasedObject",
    "kwargs": {
        "bounds": [[x_min, y_min, z_min], [x_max, y_max, z_max]],
        "mass": 1.0,
        "render_filename": "visual_geometry.glb",
        "simulation_filename": "object.urdf"
    },
    "license": "license_info",
    "metadata": {
        "category": "category_name",
        "category_id": "category_id",
        "nr_faces": 1000,
        "nr_vertices": 500,
        "surface_area": 10.0,
        "volume": 5.0
    }
}
```

Sources: [shapenet2kubric/convert.py:233-255](), [shapenet2kubric/convert.py:269-292]()

## Using the Asset Preprocessing Utilities

Kubric provides utilities for processing custom assets through the `asset_preprocessing.py` module. Here's how to use them:

1. **For individual objects in Blender**:
   ```python
   from kubric.assets import asset_preprocessing
   
   # Process the active object in Blender
   asset_preprocessing.kubricify("/path/to/output")
   
   # Or specify an object, density, and friction
   asset_preprocessing.kubricify("/path/to/output", obj=my_object, 
                                density=2.0, friction=0.5)
   ```

2. **For multiple objects in a Blender collection**:
   ```python
   from kubric.assets import asset_preprocessing
   
   # Process all objects in a collection
   asset_preprocessing.export_collection("MyCollection", "/path/to/output")
   ```

3. **For ShapeNet datasets**:
   ```bash
   # Process a specific ShapeNet model
   python convert.py --datadir /ShapeNetCore.v2 --model 02933112/718f8fe82bc186a086d53ab0fe94e911 --stages 0 1 2 3 4 5 6
   
   # Process the entire ShapeNet dataset in parallel
   python parfor.py --datadir /ShapeNetCore.v2 --num_processes 48
   ```

Sources: [kubric/assets/asset_preprocessing.py:211-257](), [kubric/assets/asset_preprocessing.py:306-313](), [shapenet2kubric/convert.py:321-343]()

## Common Asset Preprocessing Challenges

When preprocessing assets, you may encounter several challenges:

1. **Non-watertight Meshes**: Meshes must be watertight for accurate physics simulation
   - The `stage1` step in ShapeNet conversion uses the manifold tool to fix this
   - For custom assets, ensure meshes are closed and have no holes

2. **Complex Collision Geometry**: High-poly meshes can slow down physics simulation
   - Use VHACD to simplify collision geometry
   - For very complex meshes, consider using simpler convex hulls

3. **Incorrect Center of Mass**: Improper center of mass can cause unrealistic physics
   - The preprocessing pipeline automatically centers meshes around their center of mass
   - For custom assets, use `center_mesh_around()` to fix this

4. **Missing Textures**: Some assets may reference missing texture files
   - The ShapeNet pipeline includes a denylist of problematic assets
   - For custom assets, ensure all texture files are available

5. **Large-Scale Processing**: Processing thousands of assets can be time-consuming
   - Use parallel processing via `parfor.py` for batch processing
   - Consider adding problematic assets to a denylist

Sources: [kubric/assets/asset_preprocessing.py:87-102](), [shapenet2kubric/shapenet_denylist.py:15-149]()

---

# Page: Dataset Generation

# Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [challenges/movi/README.md](challenges/movi/README.md)
- [challenges/movi/images/movi_f_1.gif](challenges/movi/images/movi_f_1.gif)
- [challenges/movi/images/teaser.jpg](challenges/movi/images/teaser.jpg)
- [challenges/movi/movi_def_worker.py](challenges/movi/movi_def_worker.py)
- [challenges/movi/panning_movi_e.py](challenges/movi/panning_movi_e.py)

</details>



This document explains how Kubric generates synthetic datasets for computer vision tasks. Dataset generation in Kubric involves creating scenes, simulating physics, rendering images, and extracting various annotations. For information about the core architecture that enables these capabilities, see [Core Architecture](#2).

## Dataset Generation Workflow

The dataset generation process in Kubric follows a standard workflow that combines scene configuration, simulation, rendering, and post-processing steps to create richly annotated synthetic data.

```mermaid
flowchart TD
    subgraph "Configuration"
        A["Scene Setup"] --> B["Asset Loading"]
        B --> C["Camera Configuration"]
        C --> D["Physics Properties"]
    end
    
    subgraph "Execution"
        D --> E["Physics Simulation"]
        E --> F["Scene Rendering"]
        F --> G["Annotation Extraction"]
    end
    
    subgraph "Packaging"
        G --> H["Data Formatting"]
        H --> I["Dataset Export"]
    end
    
    J["Worker Scripts"] --> A
    K["Asset Sources"] --> B
    L["Configuration Parameters"] --> A
```

Sources: [challenges/movi/movi_def_worker.py:19-80](), [challenges/movi/README.md:36-46]()

The workflow begins with configuration of scene parameters, including loading assets from sources, setting up cameras, and defining physics properties. The scene is then simulated using a physics engine (PyBullet), rendered using Blender, and various annotations are extracted. Finally, the data is formatted and exported as a dataset, often using TensorFlow Datasets (TFDS) for distribution.

## Key Components and Architecture

The dataset generation system in Kubric connects several components to transform configurations into rich, annotated datasets.

```mermaid
graph TD
    subgraph "Dataset Generation System"
        WS["Worker Scripts"] --> SC["Scene Configuration"]
        SC --> AS["Asset Sources"]
        SC --> PC["Physics Configuration"]
        SC --> CC["Camera Setup"]
        
        PC --> PS["Physics Simulator"]
        CC --> RD["Renderer"]
        AS --> RD
        
        PS --> MD["Metadata"]
        RD --> IM["Image Layers"]
        
        IM --> PP["Post Processing"]
        MD --> PP
        
        PP --> DT["Dataset Builder"]
        
        DT --> TF["TFDS Format"]
    end
    
    AS --> |"GSO/ShapeNet/HDRI"| EX["External Assets"]
    WS --> |"CLI Arguments"| CP["Configuration Parameters"]
    
    PS --> |"Collisions"| EV["Event Data"]
    RD --> |"RGB/Depth/Segmentation"| LA["Layer Data"]
```

Sources: [challenges/movi/movi_def_worker.py:78-85](), [challenges/movi/panning_movi_e.py:200-266]()

The architecture consists of:

1. **Worker Scripts**: Executable scripts that orchestrate the dataset generation process
2. **Scene Configuration**: Setup of scene parameters, assets, camera, and physics properties
3. **Asset Sources**: Libraries of 3D assets (like Google Scanned Objects)
4. **Physics Simulator**: PyBullet for simulating physics interactions
5. **Renderer**: Blender for generating RGB images and other visual layers
6. **Post Processing**: Extraction of annotations and metadata
7. **Dataset Builder**: Conversion to standardized dataset formats

## Worker Scripts

Worker scripts are the entry point for dataset generation, providing a command-line interface to configure and run the generation process.

```mermaid
graph TD
    subgraph "Worker Script Flow"
        A["ArgumentParser"] --> B["Scene Setup"]
        B --> C["Simulator & Renderer Setup"]
        C --> D["Asset Loading"]
        D --> E["Background Setup"]
        E --> F["Camera Setup"]
        F --> G["Object Placement"]
        G --> H["Physics Simulation"]
        H --> I["Scene Rendering"]
        I --> J["Post-processing"]
        J --> K["Metadata Collection"]
        K --> L["Data Export"]
    end
```

Sources: [challenges/movi/movi_def_worker.py:34-69](), [challenges/movi/movi_def_worker.py:277-322]()

Worker scripts accept various configuration parameters through command-line arguments, including:

- Number and types of objects
- Camera behavior
- Background settings
- Physics properties
- Rendering options

Example of running a worker script:

```bash
docker run --rm --interactive \
  --user $(id -u):$(id -g)    \
  --volume "$(pwd):/kubric"   \
  kubricdockerhub/kubruntu    \
  /usr/bin/python3 challenges/movi/movi_def_worker.py \
  --camera=linear_movement \
  --max_camera_movement=4.0
```

## Dataset Formats and Annotations

Kubric generates datasets with rich annotations that can be used for various computer vision tasks.

| Annotation Type | Description | Format |
|-----------------|-------------|--------|
| RGB Images | Color images rendered from the scene | (frames, height, width, 3) [uint8] |
| Segmentation Masks | Per-pixel object IDs | (frames, height, width, 1) [uint8] |
| Depth Maps | Distance from camera center | (frames, height, width, 1) [float32] |
| Optical Flow | Pixel motion between frames | (frames, height, width, 2) [float32] |
| Normal Maps | Surface normal vectors | (frames, height, width, 3) [uint16] |
| Object Coordinates | Position relative to object bounding box | (frames, height, width, 3) [uint16] |
| Instance Information | Object properties, positions, rotations, etc. | Nested dictionary |
| Camera Parameters | Focal length, sensor width, positions, etc. | Nested dictionary |
| Collision Events | Information about object collisions | List of dictionaries |

Sources: [challenges/movi/README.md:618-741](), [challenges/movi/panning_movi_e.py:223-266]()

After generation, datasets are typically converted to TensorFlow Datasets (TFDS) format for easy distribution and consumption.

## Example Datasets: MOVi

The Multi-Object Video (MOVi) datasets showcase Kubric's dataset generation capabilities. They consist of variants (A through F) with increasing complexity.

| Variant | Key Features | Objects | Background | Camera |
|---------|--------------|---------|------------|--------|
| MOVi-A | Basic dataset | CLEVR-like (3-10) | Gray floor | Fixed with jitter |
| MOVi-B | Extended shapes | Extended shapes (3-10) | Colored | Random position |
| MOVi-C | Realistic objects | Google Scanned Objects | HDRI dome | Fixed random |
| MOVi-D | Static & dynamic | GSO (10-20 static, 1-3 dynamic) | HDRI dome | Fixed random |
| MOVi-E | Camera movement | GSO (10-20 static, 1-3 dynamic) | HDRI dome | Linear movement |
| MOVi-F | Motion blur | GSO (10-20 static, 1-3 dynamic) | HDRI dome | Linear movement |

Sources: [challenges/movi/README.md:1-12](), [challenges/movi/README.md:20-36](), [challenges/movi/README.md:131-155]()

Each dataset is designed to test different aspects of computer vision algorithms, from basic object tracking to more complex scenarios with camera movement and realistic textures.

## Scene and Object Configuration

Objects in scenes are configured with physical properties and positioned either statically or with initial velocities for dynamic behavior.

```mermaid
graph TD
    subgraph "Object Configuration"
        A["Asset Selection"] --> B["Scale Setting"]
        B --> C["Position Determination"]
        C --> D1["Static Objects"]
        C --> D2["Dynamic Objects"]
        
        D1 --> E1["Run Settlement Simulation"]
        D2 --> E2["Set Initial Velocities"]
        
        E1 --> F["Final Scene"]
        E2 --> F
    end
```

Sources: [challenges/movi/movi_def_worker.py:204-267]()

For dynamic objects, initial velocities are often set to bias their trajectory toward the center of the scene:

```python
obj.velocity = (rng.uniform(*VELOCITY_RANGE) - [obj.position[0], obj.position[1], 0])
```

Static objects are typically placed first and run through a settlement simulation before dynamic objects are added.

## Camera Configuration

Kubric supports various camera configurations, from fixed positions to complex movement patterns.

```mermaid
graph TD
    subgraph "Camera Configuration Patterns"
        A["Camera Setup"] --> B1["Fixed Position"]
        A --> B2["Random Position"]
        A --> B3["Linear Movement"]
        A --> B4["Linear Movement with Look-at"]
        
        B1 --> C1["Static Camera"]
        B2 --> C1
        
        B3 --> C2["Dynamic Camera"]
        B4 --> C2
        
        C1 --> D["Keyframe Insertion"]
        C2 --> D
    end
```

Sources: [challenges/movi/movi_def_worker.py:114-201]()

For dynamic cameras, positions and orientations are keyframed for each frame of the animation, allowing for smooth camera movement throughout the scene.

## Post-Processing and Annotations

After rendering, Kubric performs post-processing to extract various annotations and prepare the data for export.

```mermaid
flowchart TD
    subgraph "Post-Processing Pipeline"
        A["Raw Render Data"] --> B["Compute Visibility"]
        B --> C["Sort Objects by Visibility"]
        C --> D["Adjust Segmentation IDs"]
        D --> E["Write Image Data"]
        E --> F["Compute Bounding Boxes"]
        F --> G["Extract Metadata"]
        G --> H["Format Event Data"]
        H --> I["Export Final Dataset"]
    end
```

Sources: [challenges/movi/movi_def_worker.py:289-322]()

Post-processing steps include:
- Computing visibility of objects in the scene
- Sorting foreground assets by visibility
- Adjusting segmentation IDs for consistency
- Computing 2D bounding boxes from segmentation masks
- Collecting metadata for the scene, camera, and objects
- Formatting collision events
- Exporting all data in a standardized format

## Creating Custom Datasets

To create a custom dataset with Kubric, you typically need to:

1. Create a worker script defining scene configuration
2. Define a TFDS dataset builder for standardized export
3. Run the worker script to generate individual scenes
4. Use the dataset builder to convert scenes to a dataset

The worker script should handle scene setup, simulation, rendering, and basic post-processing, while the dataset builder handles conversion to a standardized format.

Example of a minimal worker script structure:

```python
# Set up CLI arguments
parser = kb.ArgumentParser()
parser.add_argument("--your_parameter", type=int, default=10)
FLAGS = parser.parse_args()

# Set up scene and components
scene, rng, output_dir, scratch_dir = kb.setup(FLAGS)
simulator = PyBullet(scene, scratch_dir)
renderer = Blender(scene, scratch_dir)
asset_source = kb.AssetSource.from_manifest("path/to/assets.json")

# Configure scene elements
scene.camera = kb.PerspectiveCamera(focal_length=35.0)
scene.camera.position = (0, 0, 10)
scene.camera.look_at((0, 0, 0))

# Add objects
for i in range(FLAGS.your_parameter):
    obj = asset_source.create(asset_id=rng.choice(available_assets))
    scene += obj
    kb.move_until_no_overlap(obj, simulator, spawn_region=SPAWN_REGION, rng=rng)

# Run simulation and rendering
animation, collisions = simulator.run(frame_start=0, frame_end=scene.frame_end)
data_stack = renderer.render()

# Post-process and save
kb.post_processing.compute_visibility(data_stack["segmentation"], scene.assets)
kb.write_image_dict(data_stack, output_dir)
kb.write_json(filename=output_dir / "metadata.json", data={
    "metadata": kb.get_scene_metadata(scene),
    "camera": kb.get_camera_info(scene.camera),
    "instances": kb.get_instance_info(scene, scene.foreground_assets),
})
```

Sources: [challenges/movi/movi_def_worker.py:29-323]()

## Conclusion

Kubric's dataset generation system provides a flexible framework for creating synthetic datasets for computer vision tasks. By combining scene configuration, physics simulation, rendering, and post-processing, Kubric can generate datasets with rich annotations that would be difficult or impossible to create manually.

For specific dataset examples and implementations, refer to the MOVi datasets, which showcase different levels of complexity and features that can be achieved with Kubric.

---

# Page: MOVi Datasets

# MOVi Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [challenges/movi/README.md](challenges/movi/README.md)
- [challenges/movi/images/movi_f_1.gif](challenges/movi/images/movi_f_1.gif)
- [challenges/movi/images/teaser.jpg](challenges/movi/images/teaser.jpg)
- [challenges/movi/movi_a.py](challenges/movi/movi_a.py)
- [challenges/movi/movi_b.py](challenges/movi/movi_b.py)
- [challenges/movi/movi_c.py](challenges/movi/movi_c.py)
- [challenges/movi/movi_d.py](challenges/movi/movi_d.py)
- [challenges/movi/movi_def_worker.py](challenges/movi/movi_def_worker.py)
- [challenges/movi/movi_e.py](challenges/movi/movi_e.py)
- [challenges/movi/movi_f.py](challenges/movi/movi_f.py)
- [challenges/movi/panning_movi_e.py](challenges/movi/panning_movi_e.py)
- [kubric/datasets/utils.py](kubric/datasets/utils.py)

</details>



This document describes the Multi-Object Video (MOVi) datasets, a family of synthetic datasets for computer vision tasks. These datasets are generated using the Kubric framework and feature physics-based simulations of objects in motion. For information about the general Kubric system architecture, see [Core Architecture](#2).

## 1. Overview

MOVi datasets consist of short (2-second) rigid body simulations with objects falling and colliding. Each variant builds on the previous one with increasing complexity, ranging from simple geometric shapes to realistic textured objects and from static cameras to moving ones.

The datasets provide comprehensive annotations including RGB frames, segmentation masks, depth maps, optical flow, surface normals, object coordinates, and physics properties. These rich annotations make MOVi suitable for a wide range of vision tasks including object tracking, segmentation, depth estimation, and 3D understanding.

```mermaid
graph TD
    subgraph "MOVi Dataset Family"
        A["MOVi-A
        - CLEVR-like
        - Simple shapes
        - Fixed camera"]
        
        B["MOVi-B
        - More shapes
        - Random camera
        - Colored background"]
        
        C["MOVi-C
        - GSO objects
        - HDRI background
        - Fixed camera"]
        
        D["MOVi-D
        - Static & dynamic objects
        - 10-20 static objects
        - 1-3 dynamic objects"]
        
        E["MOVi-E
        - Moving camera
        - Linear camera motion
        - Looking at origin"]
        
        PE["Panning MOVi-E
        - Moving camera
        - Moving look-at point
        - Longer camera motion"]
        
        F["MOVi-F
        - Motion blur
        - Higher resolution
        - Based on MOVi-E"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> PE
```

Sources: [challenges/movi/README.md:5-7](). [challenges/movi/README.md:237-242]().

## 2. Dataset Variants

### 2.1 MOVi-A

The simplest variant based on the CLEVR dataset. Features:
- Gray floor, four light sources
- 3-10 random objects per scene
- Objects are simple geometric shapes: cube, sphere, cylinder
- Two object sizes: small, large
- Two materials: rubber, metal
- Eight predefined colors: blue, brown, cyan, gray, green, purple, red, yellow
- Camera with small random jitter around a fixed position

Objects are spawned without overlap in a specified region and given initial velocities that bias their trajectories toward the center of the scene.

Sources: [challenges/movi/README.md:20-35](). [challenges/movi/movi_a.py:29-50]().

### 2.2 MOVi-B

Extends MOVi-A with:
- 11 object shapes (adding cone, torus, gear, torus_knot, sponge, spot, teapot, suzanne)
- Randomly placed camera in a half-sphere shell looking at the center
- Random object hue (uniformly sampled)
- Continuous scale range (uniformly sampled between 0.7 and 1.4)
- Random background color

Sources: [challenges/movi/README.md:131-143](). [challenges/movi/movi_b.py:29-50]().

### 2.3 MOVi-C

A significant step up in complexity:
- Uses realistic, richly textured objects from the Google Scanned Objects (GSO) dataset
- HDRI backgrounds from Poly Haven projected onto a dome (serving as floor, background, and lighting)
- Fixed camera with random position in a half-sphere shell around the scene
- 3-10 objects per scene with realistic appearance

Sources: [challenges/movi/README.md:237-246](). [challenges/movi/movi_c.py:29-50]().

### 2.4 MOVi-D

Increases scene complexity by adding static objects:
- 10-20 static objects placed on the floor
- Only 1-3 dynamic objects tossed into the scene
- Same GSO objects and HDRI backgrounds as MOVi-C
- Tests for handling larger numbers of objects and non-moving objects

Sources: [challenges/movi/README.md:340-348](). [challenges/movi/movi_d.py:29-50]().

### 2.5 MOVi-E

Introduces camera movement:
- Camera moves on a straight line with constant velocity
- Starting position randomly sampled in a half-sphere shell
- Random movement direction with distance between 0-4 units
- Camera always points toward the origin
- Same object configuration as MOVi-D

Sources: [challenges/movi/README.md:446-458](). [challenges/movi/movi_e.py:29-50]().

#### 2.5.1 Panning MOVi-E

A specialized variant of MOVi-E:
- Camera movement up to 8 units
- Both camera position and look-at point move linearly
- Used for training TAPIR (Tracking Any Point with per-frame Initialization and temporal Refinement)

Sources: [challenges/movi/README.md:470-481](). [challenges/movi/panning_movi_e.py:29-50]().

### 2.6 MOVi-F

Based on MOVi-E with added motion blur:
- Random amount of motion blur in each video
- Higher resolution (512x512 with downsampled variants)
- Same scene configuration and camera movement as MOVi-E
- Created specifically for training optical flow predictors

Sources: [challenges/movi/README.md:576-581](). [challenges/movi/movi_f.py:29-50]().

## 3. Data Structure and Format

The MOVi datasets follow a consistent structure with variant-specific additions:

```mermaid
classDiagram
    class MOViSample {
        +metadata: Metadata
        +video: Array[24, h, w, 3]
        +segmentations: Array[24, h, w, 1]
        +depth: Array[24, h, w, 1]
        +forward_flow: Array[24, h, w, 2]
        +backward_flow: Array[24, h, w, 2]
        +normal: Array[24, h, w, 3]
        +object_coordinates: Array[24, h, w, 3]
        +instances: Array[Instance]
        +camera: Camera
        +events: Events
        +background*: String
    }
    
    class Metadata {
        +video_name: String
        +depth_range: Array[2]
        +forward_flow_range: Array[2]
        +backward_flow_range: Array[2]
        +num_frames: Integer
        +num_instances: Integer
        +height: Integer
        +width: Integer
        +motion_blur*: Float
        +background_color*: Array[3]
    }
    
    class Instance {
        +mass: Float
        +friction: Float
        +restitution: Float
        +positions: Array[24, 3]
        +quaternions: Array[24, 4]
        +velocities: Array[24, 3]
        +angular_velocities: Array[24, 3]
        +bboxes_3d: Array[24, 8, 3]
        +image_positions: Array[24, 2]
        +bboxes: Array[n, 4]
        +bbox_frames: Array[n]
        +visibility: Array[24]
        +variant_specific_fields*
    }
    
    class Camera {
        +focal_length: Float
        +sensor_width: Float
        +field_of_view: Float
        +positions: Array[24, 3]
        +quaternions: Array[24, 4]
    }
    
    class Events {
        +collisions: Array[Collision]
    }
    
    class Collision {
        +instances: Array[2]
        +frame: Integer
        +force: Float
        +position: Array[3]
        +image_position: Array[2]
        +contact_normal: Array[3]
    }
    
    MOViSample -- Metadata
    MOViSample -- Instance
    MOViSample -- Camera
    MOViSample -- Events
    Events -- Collision
```

Sources: [challenges/movi/README.md:618-741](). [kubric/datasets/utils.py:28-65]().

### 3.1 Common Data Fields

Each sample contains the following video-format data:

| Field | Type | Description |
|-------|------|-------------|
| `video` | `(s, h, w, 3) [uint8]` | RGB frames |
| `segmentations` | `(s, h, w, 1) [uint8]` | Instance segmentation masks (0 = background) |
| `depth` | `(s, h, w, 1) [float32]` | Distance from camera (needs rescaling) |
| `forward_flow` | `(s, h, w, 2) [uint16]` | Forward optical flow |
| `backward_flow` | `(s, h, w, 2) [uint16]` | Backward optical flow |
| `normal` | `(s, h, w, 3) [uint16]` | Surface normals in world coordinates |
| `object_coordinates` | `(s, h, w, 3) [uint16]` | Object-relative coordinates |

Where:
- `s`: sequence length (24 frames)
- `h`: height (256 or 128, 512 for MOVi-F)
- `w`: width (same as height)

Sources: [challenges/movi/README.md:622-665](). [challenges/movi/movi_c.py:49-81]().

### 3.2 Instance-Specific Information

Each dataset includes rich instance-level information:

| Field | Type | Description |
|-------|------|-------------|
| `mass` | `[float32]` | Object mass for simulation |
| `friction` | `[float32]` | Friction coefficient |
| `restitution` | `[float32]` | Bounciness coefficient |
| `positions` | `(s, 3) [float32]` | 3D world positions per frame |
| `quaternions` | `(s, 4) [float32]` | Rotation quaternions per frame |
| `velocities` | `(s, 3) [float32]` | Linear velocities per frame |
| `angular_velocities` | `(s, 3) [float32]` | Angular velocities per frame |
| `bboxes_3d` | `(s, 8, 3) [float32]` | 3D bounding box corners |
| `image_positions` | `(s, 2) [float32]` | Normalized 2D positions |
| `bboxes` | `(None, 4) [float32]` | 2D bounding boxes for visible frames |
| `bbox_frames` | `(None,) [int]` | Frames with visible objects |
| `visibility` | `(s,) [uint16]` | Pixel count visibility per frame |

Sources: [challenges/movi/README.md:670-696](). [kubric/datasets/utils.py:166-190]().

### 3.3 Variant-Specific Instance Fields

Each MOVi variant adds specific instance attributes:

#### MOVi-A
- `shape_label`: "cube", "cylinder", "sphere"
- `size_label`: "small", "large"
- `color`: RGB color values
- `color_label`: One of eight predefined colors
- `material_label`: "metal" or "rubber"

#### MOVi-B
- `shape_label`: One of 11 shapes
- `color`: RGB color values
- `material_label`: "metal" or "rubber"

#### MOVi-C/D/E/F
- `asset_id`: GSO dataset object identifier
- `category`: Object category (e.g., "Action Figures", "Bag")
- `scale`: Object scale factor (between 0.75 and 3.0)
- `is_dynamic` (MOVi-D/E/F only): Boolean indicating if object is tossed

Sources: [challenges/movi/README.md:52-63](). [challenges/movi/README.md:161-172](). [challenges/movi/README.md:264-276](). [challenges/movi/README.md:380-381]().

### 3.4 Camera Information

Consistent across all variants:

| Field | Type | Description |
|-------|------|-------------|
| `focal_length` | `[float32]` | Focal length in mm |
| `sensor_width` | `[float32]` | Camera sensor width in mm |
| `field_of_view` | `[float32]` | Field of view angle in degrees |
| `positions` | `(s, 3) [float32]` | Camera positions per frame |
| `quaternions` | `(s, 4) [float32]` | Camera rotations per frame |

Sources: [challenges/movi/README.md:697-723](). [kubric/datasets/utils.py:118-127]().

### 3.5 Collision Events

Collision data is stored in the `events.collisions` field:

| Field | Type | Description |
|-------|------|-------------|
| `instances` | `(2,) [uint16]` | Indices of colliding objects (65535 = background) |
| `frame` | `[int32]` | Frame in which collision occurred |
| `force` | `[float32]` | Strength of the collision |
| `position` | `(3,) [float32]` | 3D position of collision |
| `image_position` | `(2,) [float32]` | 2D normalized position of collision |
| `contact_normal` | `(3,) [float32]` | Collision normal vector |

Sources: [challenges/movi/README.md:726-741](). [kubric/datasets/utils.py:140-162]().

## 4. Generation Process

The MOVi datasets are generated using Kubric's simulation and rendering pipeline:

```mermaid
flowchart TD
    subgraph "Worker Setup"
        Config["Configuration Parameters"]
        KubricSetup["Scene, Simulator, Renderer Setup"]
        AssetSources["Asset Sources
        - GSO
        - HDRI
        - KuBasic"]
    end
    
    subgraph "Scene Construction"
        Background["Add Background/Dome"]
        Camera["Setup Camera
        - Fixed or Moving"]
        StaticObjects["Add Static Objects
        - MOVi-D/E/F only"]
        SettleStatic["Simulate Static Objects
        - MOVi-D/E/F only"]
        DynamicObjects["Add Dynamic Objects"]
    end
    
    subgraph "Simulation & Rendering"
        Simulation["PyBullet Simulation
        - Track object positions
        - Record collisions"]
        Rendering["Blender Rendering
        - RGB frames
        - Segmentation masks
        - Depth maps
        - Optical flow
        - Normals
        - Object coordinates"]
    end
    
    subgraph "Data Processing"
        Metadata["Generate Metadata
        - Object properties
        - Camera parameters"]
        RangeMapping["Compute Data Ranges
        - Depth
        - Flow"]
        TFDSConversion["TFDS Builder
        - Load scene directories
        - Process/resize images
        - Format data
        - Train/val/test splits"]
    end
    
    Config --> KubricSetup
    KubricSetup --> Background
    AssetSources --> Background
    AssetSources --> StaticObjects
    AssetSources --> DynamicObjects
    
    Background --> Camera
    Camera --> StaticObjects
    StaticObjects --> SettleStatic
    SettleStatic --> DynamicObjects
    DynamicObjects --> Simulation
    
    Simulation --> Rendering
    Simulation --> Metadata
    Rendering --> RangeMapping
    
    Metadata --> TFDSConversion
    RangeMapping --> TFDSConversion
```

Sources: [challenges/movi/movi_def_worker.py:28-309](). [challenges/movi/README.md:36-47]().

### 4.1 Worker Scripts

The dataset generation is implemented in worker scripts:

- `movi_ab_worker.py`: For MOVi-A and MOVi-B
- `movi_def_worker.py`: For MOVi-C through MOVi-F

The workflow includes:

1. Set up scene, simulator (PyBullet), and renderer (Blender)
2. Load asset sources (GSO, HDRI, KuBasic)
3. Create the background/floor
4. Configure the camera (fixed or moving)
5. Place objects in the scene:
   - For MOVi-D/E/F: First place static objects and simulate them to settle
   - Add dynamic objects with initial velocities
6. Run the physics simulation and record collisions
7. Render all output layers
8. Save the results including metadata and events

Sources: [challenges/movi/movi_def_worker.py:71-309](). [challenges/movi/README.md:36-47]().

### 4.2 TFDS Conversion

Each MOVi variant has a corresponding TFDS builder (`movi_a.py`, `movi_b.py`, etc.) that:

1. Defines the dataset structure and features
2. Creates training/validation/test splits
3. Loads and processes the raw simulation outputs
4. Formats data for TensorFlow Datasets

The conversion process includes:
- Resizing images to target resolution (256x256, 128x128)
- Converting floating-point data (e.g., depth) to uint16 format
- Computing data ranges for rescaling
- Formatting instance and camera information

Sources: [challenges/movi/movi_c.py:174-330](). [kubric/datasets/utils.py:28-65]().

## 5. Using the Datasets

### 5.1 Loading and Accessing

MOVi datasets can be loaded using TensorFlow Datasets:

```python
# Load MOVi-A at 256x256 resolution
ds = tfds.load("movi_a/256x256", data_dir="gs://kubric-public/tfds")

# Load MOVi-C at 128x128 resolution
ds = tfds.load("movi_c/128x128", data_dir="gs://kubric-public/tfds")

# Load Panning MOVi-E
ds = tfds.load("panning_movi_e", data_dir="gs://kubric-public/tfds")
```

Access data fields:

```python
for sample in ds.take(1):
    # RGB video frames
    video = sample["video"]
    
    # Segmentation masks
    segmentations = sample["segmentations"]
    
    # Convert depth to world units
    depth_range = sample["metadata"]["depth_range"]
    depth = sample["depth"] / 65535 * (depth_range[1] - depth_range[0]) + depth_range[0]
    
    # Access instance information
    positions = sample["instances"]["positions"]
    visibility = sample["instances"]["visibility"]
    
    # Camera parameters
    camera_pos = sample["camera"]["positions"]
```

Sources: [challenges/movi/README.md:10-14](). [challenges/movi/README.md:634-642]().

### 5.2 Test Split Evaluation

MOVi-C, MOVi-D, and MOVi-E include test splits with held-out objects and backgrounds to evaluate generalization:

```python
# Load test split with held-out objects/backgrounds
test_ds = tfds.load("movi_c/256x256", split="test", data_dir="gs://kubric-public/tfds")
```

Sources: [challenges/movi/README.md:17-17](). [challenges/movi/movi_c.py:190-204]().

## 6. Comparison of Variants

| Feature | MOVi-A | MOVi-B | MOVi-C | MOVi-D | MOVi-E | MOVi-F |
|---------|--------|--------|--------|--------|--------|--------|
| Objects | 3-10 simple shapes | 3-10 extended shapes | 3-10 GSO objects | 10-20 static + 1-3 dynamic | 10-20 static + 1-3 dynamic | 10-20 static + 1-3 dynamic |
| Object types | cube, sphere, cylinder | 11 shape types | GSO dataset | GSO dataset | GSO dataset | GSO dataset |
| Background | Gray floor | Colored floor | HDRI dome | HDRI dome | HDRI dome | HDRI dome |
| Camera | Fixed with jitter | Random position | Fixed random | Fixed random | Linear motion | Linear motion |
| Special feature | Basic CLEVR-like | Random colors | Realistic textures | Static objects | Moving camera | Motion blur |
| Resolutions | 256x256, 128x128 | 256x256, 128x128 | 256x256, 128x128 | 256x256, 128x128 | 256x256, 128x128 | 512x512, 256x256, 128x128 |
| Test split | No | No | Yes | Yes | Yes | No |

Sources: [challenges/movi/README.md:20-580]().

---

# Page: Point Tracking

# Point Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [challenges/optical_flow/README.md](challenges/optical_flow/README.md)
- [challenges/point_tracking/dataset.py](challenges/point_tracking/dataset.py)

</details>



This document describes Kubric's point tracking system, which generates synthetic data for training and evaluating computer vision algorithms that track points across video frames. The system creates precise ground truth trajectories with occlusion information, enabling research on visual correspondence problems.

For optical flow prediction (a related but different task), see [Optical Flow Prediction](#4.3).

## System Overview

The point tracking system generates datasets where specific points on 3D objects are tracked across video frames. The system provides:

1. Query points - selected points from the scene
2. Target trajectories - 2D coordinates of these points in each frame
3. Occlusion masks - Boolean flags indicating when points are not visible
4. Relative depth - Depth of points relative to their query frame

```mermaid
flowchart TD
    subgraph "Input"
        KubricScene["Kubric Scene
        - 3D Objects
        - Camera parameters
        - Physics simulation"]
    end
    
    subgraph "Processing"
        Rendering["Scene Rendering
        - RGB video
        - Depth maps
        - Segmentation masks
        - Object coordinates
        - Surface normals"]
        
        PointSelection["Query Point Selection
        - Biased toward objects
        - Grid-based sampling
        - Boundary handling"]
        
        Projection["3D-2D Projection
        - Camera transformation
        - Perspective projection"]
        
        OcclusionDetection["Occlusion Detection
        - Depth testing
        - Segmentation testing
        - Surface normal testing"]
    end
    
    subgraph "Output"
        Dataset["Point Tracking Dataset
        - query_points [num_points, 3]
        - target_points [num_points, num_frames, 2]
        - occluded [num_points, num_frames]
        - video [num_frames, height, width, 3]"]
    end
    
    KubricScene --> Rendering
    Rendering --> PointSelection
    PointSelection --> Projection
    Rendering --> Projection
    Projection --> OcclusionDetection
    Rendering --> OcclusionDetection
    OcclusionDetection --> Dataset
```

Sources: [challenges/point_tracking/dataset.py:464-533](), [challenges/point_tracking/dataset.py:856-967]()

## Core Components

### Point Selection and Tracking

The system selects query points from the rendered scene using a biased sampling strategy that favors foreground objects:

```mermaid
flowchart LR
    subgraph "Sample Points"
        RandGrid["Random Grid Sampling
        spatial stride = sampling_stride"]
        
        CountPoints["Count Points Per Object"]
        
        AllocatePoints["Allocate Points to Objects
        get_num_to_sample()"]
        
        SampleObject["Sample Points from Each Object"]
    end
    
    subgraph "Track Points"
        Reconstruct["3D Reconstruction
        - Object points: from object coordinates
        - Background: from depth map"]
        
        Project["2D Reprojection
        reproject()"]
        
        DetectOcclusion["Occlusion Detection
        - Depth test
        - Segment test
        - Normal test"]
    end
    
    RandGrid --> CountPoints
    CountPoints --> AllocatePoints
    AllocatePoints --> SampleObject
    
    SampleObject --> Reconstruct
    Reconstruct --> Project
    Project --> DetectOcclusion
```

Sources: [challenges/point_tracking/dataset.py:413-459](), [challenges/point_tracking/dataset.py:522-583]()

### Projection and Reprojection

The system uses several functions to handle the conversion between 3D and 2D coordinates:

1. `project_point` - Projects 3D world coordinates to 2D image coordinates
2. `unproject` - Reconstructs 3D coordinates from 2D pixel coordinates using depth
3. `reproject` - Reconstructs 3D points and reprojects them to pixels across frames

```mermaid
flowchart TD
    subgraph "3D to 2D Projection"
        Point3D["3D Point [x, y, z]"] --> HomogeneousPoint["4D Homogeneous Point [x, y, z, 1]"]
        CameraTransform["Camera Transform Matrix"] --> CameraSpace["Camera Space Coordinates"]
        HomogeneousPoint --> CameraSpace
        CameraSpace --> PixelCoordinates["2D Pixel Coordinates + Visibility Flag"]
        CameraIntrinsics["Camera Intrinsics"] --> PixelCoordinates
    end
    
    subgraph "2D to 3D Unprojection"
        Pixel2D["2D Pixel [x, y]"] --> RasterNormalized["Normalized Raster Coordinates"]
        RasterNormalized --> CameraPlane["Camera Plane Coordinates"]
        CameraIntrinsics2["Camera Intrinsics⁻¹"] --> CameraPlane
        CameraPlane --> CameraBall["Camera Ray Direction"]
        DepthMap["Depth Map"] --> ScaledCameraRay["Scaled Camera Ray"]
        CameraBall --> ScaledCameraRay
        ScaledCameraRay --> WorldPoint3D["3D World Point"]
        CameraTransform2["Camera Transform Matrix"] --> WorldPoint3D
    end
```

Sources: [challenges/point_tracking/dataset.py:28-54](), [challenges/point_tracking/dataset.py:57-103](), [challenges/point_tracking/dataset.py:106-159]()

### Occlusion Detection

The system employs multiple strategies to determine when a point is occluded:

```mermaid
flowchart TD
    Point["Tracked Point"] --> ZTest["Z-Test
    Is point behind camera?"]
    
    Point --> DepthTest["Depth Test
    Is point behind visible surface?
    estimate_occlusion_by_depth_and_segment()"]
    
    Point --> SegmentTest["Segment Test
    Does segment ID match?"]
    
    Point --> NormalTest["Surface Normal Test
    Does normal face away from camera?
    rotate_surface_normals()"]
    
    Point --> BoundaryTest["Boundary Test
    Is point outside frame?"]
    
    ZTest --> OcclusionFlag["Final Occlusion Flag"]
    DepthTest --> OcclusionFlag
    SegmentTest --> OcclusionFlag
    NormalTest --> OcclusionFlag
    BoundaryTest --> OcclusionFlag
```

Sources: [challenges/point_tracking/dataset.py:162-226](), [challenges/point_tracking/dataset.py:287-319](), [challenges/point_tracking/dataset.py:374-410]()

## Dataset Generation Process

The point tracking dataset generation follows these steps:

1. Load Kubric scene data (MOVi-E dataset by default)
2. Process each video by:
   - Optionally applying random cropping
   - Selecting query points based on a biased sampling strategy
   - Computing trajectories for each point across frames
   - Detecting occlusions
3. Format the data into a TensorFlow dataset

```mermaid
flowchart LR
    LoadKubric["Load Kubric Data
    tfds.load('movi_e/256x256')"] --> ApplyTracks["Apply Tracking
    add_tracks()"]
    
    subgraph "add_tracks()"
        CropVideo["Optional Random Crop"]
        TrackPoints["Track Points
        track_points()"]
        ResizeVideo["Resize Video"]
        FormatOutput["Format Output"]
    end
    
    ApplyTracks --> Shuffle["Optional Shuffle"]
    Shuffle --> Batch["Optional Batching"]
    Batch --> FinalDataset["Final TensorFlow Dataset"]
    
    CropVideo --> TrackPoints
    TrackPoints --> ResizeVideo
    ResizeVideo --> FormatOutput
```

Sources: [challenges/point_tracking/dataset.py:856-967](), [challenges/point_tracking/dataset.py:970-1043]()

## Dataset Format and Usage

The generated dataset provides the following for each video:

| Key | Shape | Description |
|-----|-------|-------------|
| `query_points` | `[num_points, 3]` | Query points in format `[t, y, x]` |
| `target_points` | `[num_points, num_frames, 2]` | Trajectories in format `[x, y]` per point per frame |
| `occluded` | `[num_points, num_frames]` | Boolean mask indicating occlusion |
| `relative_depth` | `[num_points, num_frames]` | Depth of each point relative to query frame |
| `video` | `[num_frames, height, width, 3]` | RGB video normalized to range [-1, 1] |

The dataset can be created with the `create_point_tracking_dataset` function:

```python
ds = create_point_tracking_dataset(
    train_size=(256, 256),          # Output resolution
    tracks_to_sample=256,           # Number of tracks per video
    shuffle_buffer_size=256,        # Size of shuffle buffer
    split='train',                  # Data split to use
    sampling_stride=4,              # Grid stride for efficiency
    max_seg_id=25,                  # Maximum segment ID in video
    max_sampled_frac=0.1,           # Maximum fraction of points per object
    snap_to_occluder=False          # Whether to bias to foreground objects
)
```

For visualization, the `plot_tracks` function can render trajectories with occlusion flags:

```python
visualization = plot_tracks(
    data['video'],          # RGB video
    data['target_points'],  # Point trajectories
    data['occluded']        # Occlusion flags
)
```

Sources: [challenges/point_tracking/dataset.py:970-1043](), [challenges/point_tracking/dataset.py:1046-1106]()

## Advanced Features

### Handling Occlusion Boundaries

The system can be configured to handle points near occlusion boundaries differently:

- With `snap_to_occluder=True`, query points near occlusion boundaries will track the occluding surface rather than the background
- This creates a bias toward tracking foreground objects, which can be desirable for certain applications

### Surface Normal Testing

For objects with reliable surface normal information, the system can detect occlusions based on whether the surface normal points away from the camera:

- The `rotate_surface_normals` function rotates normals based on object orientation
- A point is considered occluded if its surface normal faces away from the camera
- The system includes reliability detection to avoid using this test on objects with unreliable normals

Sources: [challenges/point_tracking/dataset.py:287-319](), [challenges/point_tracking/dataset.py:512-517](), [challenges/point_tracking/dataset.py:616-626]()

## Implementation Notes

- The system uses MOVi-E from the Kubric datasets as the basis for point tracking
- For performance reasons, points are sampled from a random grid rather than all pixels
- The system balances points across objects to ensure diversity
- Tracking is performed using a combination of object coordinates and depth map information
- Visualization tools are provided to display tracks with color-coded occlusion

Sources: [challenges/point_tracking/dataset.py:1016-1020](), [challenges/point_tracking/dataset.py:1046-1106](), [challenges/optical_flow/README.md:1-22]()

---

# Page: 3D Reconstruction Challenges

# 3D Reconstruction Challenges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [challenges/single_view_reconstruction/README.md](challenges/single_view_reconstruction/README.md)
- [challenges/texture_structure_nerf/README.md](challenges/texture_structure_nerf/README.md)
- [challenges/video_based_reconstruction/README.md](challenges/video_based_reconstruction/README.md)
- [challenges/video_based_reconstruction/images/airplane-rot-obj.gif](challenges/video_based_reconstruction/images/airplane-rot-obj.gif)
- [challenges/video_based_reconstruction/images/human-2.gif](challenges/video_based_reconstruction/images/human-2.gif)
- [challenges/video_based_reconstruction/images/textured-torus.gif](challenges/video_based_reconstruction/images/textured-torus.gif)

</details>



## Purpose and Scope

This page documents the 3D reconstruction datasets and challenge frameworks in Kubric. It covers single-view reconstruction (SVR), video-based reconstruction (VBR), and Neural Radiance Fields (NeRF) texture structure challenges. For information about other dataset challenges like MOVi or Point Tracking, see the respective pages ([MOVi Datasets](#4.1) and [Point Tracking](#4.2)).

## Overview of Reconstruction Challenges in Kubric

Kubric provides infrastructure for generating three types of 3D reconstruction challenge datasets:

```mermaid
graph TD
    subgraph "3D Reconstruction Challenges"
        SVR["Single-View Reconstruction (SVR)"]
        VBR["Video-Based Reconstruction (VBR)"]
        NERF["Neural Radiance Fields (NeRF)"]
    end
    
    SVR --> ShapeNetCore["ShapeNetCoreV2 Dataset"]
    SVR --> RandomViewpoints["24 Random Viewpoints"]
    SVR --> Difficulties["In-distribution & OOD Tasks"]
    
    VBR --> Rigid["Rigid ShapeNet Objects"]
    VBR --> NonRigid["Non-Rigid Human Animations"]
    VBR --> LASRFormats["LASR-compatible Output"]
    
    NERF --> RandomShapes["Procedural Shapes"]
    NERF --> TextureBands["Frequency Band Textures"]
    NERF --> JAXNeRFOutput["JAXNeRF-compatible Output"]
```

Sources:
- `challenges/single_view_reconstruction/README.md`
- `challenges/video_based_reconstruction/README.md`
- `challenges/texture_structure_nerf/README.md`

## Single-View Reconstruction (SVR)

The SVR challenge is based on ShapeNetCoreV2, consisting of 55 categories with approximately 51,300 object models. Each model is rendered from 24 random viewpoints while maintaining consistent meta information (camera pose and object category).

### Dataset Structure and Evaluation

The dataset is divided into two evaluation protocols:

| Evaluation Protocol | Training Set | Testing Set |
|---------------------|--------------|------------|
| In-distribution | 80% of each category | 20% of each category |
| Out-of-distribution | All categories except 4 | 4 held-out classes (train, tower, washer, vessel) |

The pre-rendered dataset is available at: `gs://kubric-public/data/single_view_reconstruction`

Sources:
- `challenges/single_view_reconstruction/README.md`

## Video-Based Reconstruction (VBR)

The VBR challenge targets monocular video-based 3D reconstruction methods like LASR. It includes rigid objects from ShapeNet and non-rigid human animations from quaternius.

### Dataset Format

The generated data follows LASR's required format:

| Output Directory | Content |
|------------------|---------|
| `<object>/FlowBW`, `<object>/FlowFW` | Backward and forward optical flow images |
| `<object>/LASR/Annotations/Full-Resolution/(r)<object>` | Object masks |
| `<object>/LASR/Camera/Full-Resolution/(r)<object>` | Camera extrinsics in LASR format |
| `<object>/LASR/JPEGImages/Full-Resolution/(r)<object>` | RGB object images |

### Generation Options

The worker script supports various parameters:

| Parameter | Description |
|-----------|-------------|
| `rotate_camera` | Whether to rotate camera during simulation |
| `camera_rot_range` | Radius angle for camera rotation |
| `object` | Object type (cube, torus, car, airplane, chair, table, pillow) |
| `extra_obj_texture` | Whether to apply external texture |
| `obj_texture_path` | Path to external texture |
| `no_texture` | Whether to remove all texture |

The pre-rendered dataset is available at: `gs://kubric-public/data/video_based_reconstruction`

Sources:
- `challenges/video_based_reconstruction/README.md`
- `challenges/video_based_reconstruction/images/airplane-rot-obj.gif`

## Texture Structure in NeRF

This dataset contains randomly placed shapes with procedural textures for measuring the correlation between texture frequency and solid structure in NeRF reconstructions.

### Dataset Structure

The output is organized for compatibility with JAXNeRF:

| Output Files | Content |
|--------------|---------|
| `[train|val|test]/*.png` | RGB color images |
| `[train|val|test]/*_segmentation.png` | Segmentation maps indicating frequency bands |
| `transforms_[train|val|test].json` | Camera information for each data split |

### Generation Options

The worker script supports these parameters:

| Parameter | Description |
|-----------|-------------|
| `num_objects` | Number of objects to generate |
| `num_frequency_bands` | Number of discrete frequency bands |
| `min_log_frequency`, `max_log_frequency` | Range of frequency values (log scale) |
| `num_train_frames`, `num_validation_frames`, `num_test_frames` | Split sizes |

The pre-rendered dataset is available at: `gs://kubric-public/data/texture_structure_nerf`

Sources:
- `challenges/texture_structure_nerf/README.md`

## Dataset Generation Workflow

The workflow for generating 3D reconstruction datasets in Kubric:

```mermaid
flowchart TD
    subgraph "Input Configuration"
        Models["Models
        - ShapeNetCoreV2
        - Quaternius Humans
        - Procedural Shapes"]
        
        Params["Parameters
        - Camera positioning
        - Object rotation
        - Texturing options"]
    end
    
    subgraph "Kubric Core Components"
        Scene["Scene"]
        Renderer["Blender Renderer"]
        Simulator["PyBullet Simulator"]
    end
    
    subgraph "Worker Scripts"
        SVRWorker["single_view_reconstruction/worker.py"]
        VBRWorker["video_based_reconstruction/worker.py"]
        NeRFWorker["texture_structure_nerf/worker.py"]
    end
    
    subgraph "Output Datasets"
        SVROutput["Single-View Reconstruction Dataset"]
        VBROutput["Video-Based Reconstruction Dataset"]
        NeRFOutput["NeRF Texture Structure Dataset"]
    end
    
    Models --> Scene
    Params --> Scene
    
    Scene --> Renderer
    Scene --> Simulator
    
    Renderer --> SVRWorker
    Renderer --> VBRWorker
    Renderer --> NeRFWorker
    
    Simulator --> VBRWorker
    
    SVRWorker --> SVROutput
    VBRWorker --> VBROutput
    NeRFWorker --> NeRFOutput
```

Sources:
- `challenges/single_view_reconstruction/README.md`
- `challenges/video_based_reconstruction/README.md`
- `challenges/texture_structure_nerf/README.md`

## Integration with Kubric Ecosystem

The 3D reconstruction challenges integrate with the broader Kubric system:

```mermaid
graph TD
    subgraph "Kubric Core"
        Scene["Scene Manager"]
        AssetSources["AssetSource System"]
        Renderer["Blender Renderer"]
        Simulator["PyBullet Simulator"]
    end
    
    subgraph "Challenge Workers"
        SVRWorker["SVR Worker
        - Generate 24 viewpoints per model
        - Maintain camera metadata"]
        
        VBRWorker["VBR Worker
        - Generate video frames
        - Calculate optical flow
        - Format for LASR"]
        
        NeRFWorker["NeRF Worker
        - Generate frequency-textured objects
        - Create train/val/test splits"]
    end
    
    subgraph "Output"
        CloudStorage["GCS Buckets
        - kubric-public/data/single_view_reconstruction
        - kubric-public/data/video_based_reconstruction
        - kubric-public/data/texture_structure_nerf"]
        
        LocalOutput["Local Output
        - SVR metadata
        - VBR LASR format
        - NeRF JAXNeRF format"]
    end
    
    Scene --> SVRWorker
    Scene --> VBRWorker
    Scene --> NeRFWorker
    
    AssetSources --> SVRWorker
    AssetSources --> VBRWorker
    AssetSources --> NeRFWorker
    
    Renderer --> SVRWorker
    Renderer --> VBRWorker
    Renderer --> NeRFWorker
    
    Simulator --> VBRWorker
    
    SVRWorker --> CloudStorage
    VBRWorker --> CloudStorage
    NeRFWorker --> CloudStorage
    
    SVRWorker --> LocalOutput
    VBRWorker --> LocalOutput
    NeRFWorker --> LocalOutput
```

Sources:
- `challenges/single_view_reconstruction/README.md`
- `challenges/video_based_reconstruction/README.md`
- `challenges/texture_structure_nerf/README.md`

## Running Reconstruction Challenge Workers

To generate custom reconstruction datasets, you can use Docker with the appropriate worker script:

### Single-View Reconstruction

```bash
docker run --rm --interactive \
  --user $(id -u):$(id -g)    \
  --volume "$(pwd):/kubric"   \
  kubricdockerhub/kubruntu    \
  /usr/bin/python3 challenges/single_view_reconstruction/worker.py
```

### Video-Based Reconstruction

```bash
docker run --rm --interactive \
  --user $(id -u):$(id -g)    \
  --volume "$(pwd):/kubric"   \
  kubricdockerhub/kubruntu    \
  /usr/bin/python3 challenges/video_based_reconstruction/worker.py \
  --object=car
```

### NeRF Texture Structure

```bash
docker run --rm --interactive \
  --user $(id -u):$(id -g)    \
  --volume "$(pwd):/kubric"   \
  kubricdockerhub/kubruntu    \
  /usr/bin/python3 challenges/texture_structure_nerf/worker.py
```

Sources:
- `challenges/video_based_reconstruction/README.md`
- `challenges/texture_structure_nerf/README.md`

---

# Page: Build System and Deployment

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [Makefile](Makefile)
- [docker/Blender.Dockerfile](docker/Blender.Dockerfile)
- [docker/Kubruntu.Dockerfile](docker/Kubruntu.Dockerfile)
- [docker/KubruntuDev.Dockerfile](docker/KubruntuDev.Dockerfile)
- [docker/cycles_free_patch.txt](docker/cycles_free_patch.txt)
- [docs/requirements.txt](docs/requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes Kubric's build system, deployment infrastructure, and release processes. It covers the Docker-based containerization, package building mechanisms, and continuous integration/delivery pipelines used to distribute Kubric. For detailed information about the core architecture of Kubric, see [Core Architecture](#2), and for how to use Kubric containers in practice, see [Examples and Tutorials](#6).

## Build System Overview

Kubric uses a layered build system based on Docker containers, with integrated CI/CD processes that automate package deployment to PyPI. The system consists of three primary components:

1. **Docker containerization** - Provides consistent development and execution environments
2. **Package building process** - Creates distributable Python packages
3. **Continuous integration workflows** - Automates testing and deployment

### Build and Deployment Architecture

```mermaid
flowchart TD
    subgraph "Docker Images"
        blender["Blender Image
        (Base with Blender)"]
        kubruntu["Kubruntu Image
        (Base + Kubric)"]
        kubruntudev["KubruntuDev Image
        (Development Environment)"]
        
        blender --> kubruntu
        blender --> kubruntudev
    end
    
    subgraph "Build Process"
        make["Makefile Targets"]
        setuppy["setup.py
        Version Management"]
        dist["Python Package
        (Source/Wheel)"]
        
        make --> setuppy
        setuppy --> dist
        dist --> kubruntu
    end
    
    subgraph "Release Process"
        tag["Git Tagging"]
        actions["GitHub Actions"]
        pypi["PyPI Release"]
        docker_hub["Docker Hub"]
        
        tag --> actions
        actions --> pypi
        make --> docker_hub
    end
    
    setuppy -.-> actions
    make --> blender
    make --> kubruntu
    make --> kubruntudev
    make --> docker_hub
```

Sources: [Makefile:14-36](), [docker/Blender.Dockerfile](), [docker/Kubruntu.Dockerfile](), [docker/KubruntuDev.Dockerfile](), [setup.py:15-56](), [.github/workflows/pypi.yml]()

## Docker Containerization

Kubric uses a three-tiered approach to Docker containerization, with each layer building on the previous one:

```mermaid
flowchart LR
    subgraph "Container Hierarchy"
        direction TB
        blender["Blender
        Base image with Blender compiled from source"]
        kubruntu["Kubruntu 
        Production-ready image with Kubric installed"]
        kubruntudev["KubruntuDev
        Development environment with test tools"]
        
        blender --> kubruntu
        blender --> kubruntudev
    end
```

Sources: [docker/Blender.Dockerfile](), [docker/Kubruntu.Dockerfile](), [docker/KubruntuDev.Dockerfile]()

### Container Types and Their Purposes

| Container Name | Purpose | Key Features | When to Use |
|----------------|---------|--------------|------------|
| Blender | Base image with Blender | Compiled Blender with Python integration | As a base for other images |
| Kubruntu | Production environment | Pre-installed Kubric package | Running examples and generating datasets |
| KubruntuDev | Development environment | Live code editing, testing tools | Local development and testing |

### Blender Image

The Blender image is a multi-stage build that:

1. Compiles Blender from source with Python support in the first stage
2. Creates a minimal runtime environment in the second stage
3. Applies patches to fix known issues (e.g., cycle free patch)

Sources: [docker/Blender.Dockerfile:1-124](), [docker/cycles_free_patch.txt]()

### Kubruntu Image

The Kubruntu image:
- Builds on top of the Blender base image
- Installs Python dependencies from requirements files
- Installs the Kubric wheel package
- Is designed for production use

Sources: [docker/Kubruntu.Dockerfile:1-34]()

### KubruntuDev Image

The KubruntuDev image:
- Is designed for development rather than production
- Includes additional dependencies for testing and documentation
- Sets up Python path to allow importing Kubric without installation
- Allows mounting the host directory for live code editing

Sources: [docker/KubruntuDev.Dockerfile:1-46]()

## Building and Packaging

Kubric uses a combination of Makefile targets and Python's setuptools to build and package the library.

### Make Targets

The Makefile provides a comprehensive set of targets for building, testing, and deploying:

```mermaid
flowchart TD
    subgraph "Main Targets"
        dist["dist
        Build Python packages"]
        blender["blender
        Build Blender image"]
        kubruntu["kubruntu
        Build Kubruntu image"]
        kubruntudev["kubruntudev
        Build KubruntuDev image"]
        push["*/push
        Push images to Docker Hub"]
        
        blender --> kubruntu
        dist --> kubruntu
        blender --> kubruntudev
    end
    
    subgraph "Development Targets"
        docs["docs
        Build documentation"]
        examples["examples/*
        Run example scripts"]
        pytest["pytest
        Run tests"]
        pylint["pylint
        Run linter"]
    end
    
    subgraph "Release Targets"
        tag["tag
        Create git tag for release"]
        pypi_test["pypi_test/*
        Test PyPI deployment"]
        clean["clean
        Clean build artifacts"]
    end
```

Sources: [Makefile:15-126]()

### Package Versioning

Kubric uses a flexible versioning scheme managed in `setup.py`:

1. **Tagged releases** - Use explicit version tags (v1.2.3)
2. **Nightly builds** - Use date-based versions (YYYY.MM.DD)
3. **Development builds** - Use timestamp-based versions (YYYY.MM.DD.HH.MM.SS)

The version is dynamically updated in the `__init__.py` file during build and reverted after.

Sources: [setup.py:15-56](), [setup.py:98-99]()

### Building the Python Package

The package building process:
1. Determines the version based on arguments or defaults
2. Updates the version in the source code
3. Builds source and wheel distributions
4. Reverts the version in the source code

Sources: [setup.py:72-96](), [Makefile:18-20]()

## Continuous Integration and Deployment

Kubric uses GitHub Actions for automated CI/CD processes:

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        tag_push["Git Tag Push"]
        schedule["Daily Schedule
        (00:30 UTC)"]
        
        pypi_workflow["pypi.yml
        Release Deployment"]
        nightly_workflow["nightly.yml
        Nightly Build"]
        
        tag_push --> pypi_workflow
        schedule --> nightly_workflow
        
        pypi_workflow --> pypi["PyPI
        (kubric)"]
        nightly_workflow --> pypi_nightly["PyPI
        (kubric-nightly)"]
    end
```

Sources: [.github/workflows/pypi.yml](), [.github/workflows/nightly.yml]()

### PyPI Release Workflow

The `pypi.yml` workflow is triggered when a new tag is pushed:
1. Checks out the repository
2. Sets up Python
3. Installs packaging dependencies
4. Extracts the version from the tag
5. Builds the package with the tag version
6. Uploads to PyPI

Sources: [.github/workflows/pypi.yml:1-44]()

### Nightly Build Workflow

The `nightly.yml` workflow runs daily at 00:30 UTC:
1. Checks out the repository
2. Sets up Python
3. Installs packaging dependencies
4. Builds the package with the date-based nightly version
5. Uploads to PyPI as `kubric-nightly`

Sources: [.github/workflows/nightly.yml:1-34]()

## Release Process

The release process involves:

1. Creating a git tag with the `make tag` command
2. Pushing the tag to GitHub
3. GitHub Actions automatically building and publishing the package

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Make as "Makefile"
    participant Git as "Git Repository"
    participant GH as "GitHub Actions"
    participant PyPI as "PyPI"
    
    Dev->>Make: make tag
    Make->>Dev: Prompt for commit, tag name, description
    Dev->>Make: Provide details
    Make->>Git: Create and push tag
    Git->>GH: Trigger workflow on tag
    GH->>GH: Build package with tag version
    GH->>PyPI: Upload package
```

Sources: [Makefile:108-115](), [.github/workflows/pypi.yml:3-6]()

### Manual PyPI Release Testing

For testing purposes, Kubric provides targets to publish to the PyPI test server:
1. `make pypi_test/write` - Builds and uploads to test.pypi.org
2. `make pypi_test/read` - Tests installing the package from test.pypi.org

Sources: [Makefile:92-106]()

## Local Development Environment

The KubruntuDev container provides a consistent environment for development:

```mermaid
flowchart LR
    subgraph "Host System"
        workspace["Local Code Directory"]
        cmd["Terminal"]
    end
    
    subgraph "Docker Container"
        mount["/workspace Mount Point"]
        bash["Interactive Bash"]
        python["Python Environment"]
        tools["Dev Tools
        - pytest
        - pylint
        - sphinx"]
    end
    
    cmd -->|"make kubruntudev/bash"| bash
    workspace -->|"Volume Mount"| mount
    mount -->|"PYTHONPATH"| python
    python --> tools
```

Sources: [Makefile:38-39](), [docker/KubruntuDev.Dockerfile:1-46]()

### Running Tests and Checks

Development tasks are simplified through Make targets:
- `make pytest TEST=test/path` - Run specific tests
- `make pylint TARGET=path` - Run linting on specific paths
- `make docs` - Build documentation
- `make docs_server` - Serve documentation locally

Sources: [Makefile:77-82](), [Makefile:84-89](), [Makefile:42-47]()

### Running Examples

Examples can be run within the Docker environment:
- `make examples/helloworld` - Runs the Hello World example
- `make examples/simulator` - Runs the simulator example
- `make examples/shapenet` - Runs the ShapeNet integration example

Sources: [Makefile:50-63]()

## Docker Image Publishing

Docker images are published to Docker Hub under the `kubricdockerhub` organization:

1. Images are built with the respective Make targets
2. Images are pushed with the corresponding `*/push` targets
3. GitHub Actions automates this process on pushes to the main branch

Sources: [Makefile:29-35]()

---

# Page: Docker Containers

# Docker Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [Makefile](Makefile)
- [docker/Blender.Dockerfile](docker/Blender.Dockerfile)
- [docker/Kubruntu.Dockerfile](docker/Kubruntu.Dockerfile)
- [docker/KubruntuDev.Dockerfile](docker/KubruntuDev.Dockerfile)
- [docker/cycles_free_patch.txt](docker/cycles_free_patch.txt)
- [docs/requirements.txt](docs/requirements.txt)
- [requirements_dev.txt](requirements_dev.txt)
- [setup.py](setup.py)

</details>



This page details Kubric's Docker-based deployment strategy, focusing on the three main Docker images used by the project: Blender, Kubruntu, and KubruntuDev. For information about the package and release process that interacts with these containers, see [Package and Release Process](#5.2).

## Overview

Kubric uses Docker containers to provide consistent, reproducible environments for development, testing, and running examples. These containers package all dependencies, including Blender and Python libraries, ensuring that Kubric runs consistently across different systems.

```mermaid
flowchart TD
    subgraph "Kubric Docker Container Hierarchy"
        Base["Ubuntu 20.04 Base Image"]
        Blender["kubricdockerhub/blender
        - Compiled Blender with Python support
        - Python 3.9"]
        Kubruntu["kubricdockerhub/kubruntu
        - Pre-installed Kubric package
        - Python dependencies"]
        KubruntuDev["kubricdockerhub/kubruntudev
        - Development environment
        - Testing & documentation tools"]
        
        Base --> Blender
        Blender --> Kubruntu
        Blender --> KubruntuDev
    end
```

Sources: [docker/Blender.Dockerfile](), [docker/Kubruntu.Dockerfile](), [docker/KubruntuDev.Dockerfile]()

## Docker Image Descriptions

### Blender Image

The `kubricdockerhub/blender` image provides a base environment with Blender compiled from source with Python support. It's built in two stages to minimize the final image size:

1. **Build stage**: Compiles Blender from source with Python bindings
2. **Final stage**: Installs only the necessary components in a clean environment

Key features:
- Based on Ubuntu 20.04
- Python 3.9 as default interpreter
- Blender 2.93 with importable `bpy` module
- Required system dependencies for OpenEXR and other libraries

Sources: [docker/Blender.Dockerfile:9-124](), [docker/cycles_free_patch.txt]()

### Kubruntu Image

The `kubricdockerhub/kubruntu` image builds on the Blender image and adds the Kubric package. This image is intended for running Kubric examples and generating datasets.

Key features:
- Pre-installed Kubric Python package
- All Python dependencies from requirements.txt and requirements_full.txt
- Configured TensorFlow logging level

Sources: [docker/Kubruntu.Dockerfile:1-34]()

### KubruntuDev Image

The `kubricdockerhub/kubruntudev` image is specifically designed for development purposes. It provides a more flexible environment where Kubric code can be modified and tested.

Key features:
- Configured PYTHONPATH to allow importing Kubric without installation
- Development dependencies (pytest, pylint, etc.)
- Documentation building tools
- Working directory mounted from host for live code editing

Sources: [docker/KubruntuDev.Dockerfile:1-46](), [requirements_dev.txt](), [docs/requirements.txt]()

## Container Build System

The build process for Docker images is orchestrated through Makefile targets, and automatic publishing is handled through GitHub Actions.

```mermaid
flowchart TD
    subgraph "Docker Image Build & Publishing Process"
        BuildBlender["make blender
        Builds kubricdockerhub/blender"]
        BuildKubruntu["make kubruntu
        Builds kubricdockerhub/kubruntu"]
        BuildKubruntuDev["make kubruntudev
        Builds kubricdockerhub/kubruntudev"]
        
        PushBlender["make blender/push
        Pushes to Docker Hub"]
        PushKubruntu["make kubruntu/push
        Pushes to Docker Hub"]
        PushKubruntuDev["make kubruntudev/push
        Pushes to Docker Hub"]
        
        GHAction["GitHub Actions
        Automatic publishing on push to main"]
        
        BuildBlender --> BuildKubruntu
        BuildBlender --> BuildKubruntuDev
        
        BuildKubruntu --> PushKubruntu
        BuildBlender --> PushBlender
        BuildKubruntuDev --> PushKubruntuDev
        
        GHAction --> PushBlender
        GHAction --> PushKubruntu
        GHAction --> PushKubruntuDev
    end
```

Sources: [Makefile:15-35]()

### Building Docker Images Locally

The Makefile provides targets for building all three Docker images:

1. **Blender image**: `make blender`
2. **Kubruntu image**: `make kubruntu` (depends on `dist` target which builds the Python wheel)
3. **KubruntuDev image**: `make kubruntudev`

The images are published to Docker Hub (user: kubricdockerhub) automatically by GitHub Actions when changes are pushed to the main branch, but can also be pushed manually using the corresponding push targets.

Sources: [Makefile:15-35]()

## Using Docker Containers

Kubric's Docker containers can be used in several ways, primarily for running examples and development.

```mermaid
flowchart TD
    subgraph "Docker Container Usage Patterns"
        Examples["Running Examples
        make examples/helloworld
        make examples/simulator
        etc."]
        
        Dev["Development
        make kubruntudev/bash
        Interactive development with
        mounted workspace"]
        
        Testing["Testing
        make pytest TEST=path/to/test
        make pylint TARGET=path/to/code"]
        
        DockerCMD["Docker Run Command
        docker run --rm --interactive
        --user $(id -u):$(id -g)
        --volume $PWD:/workspace
        kubricdockerhub/kubruntu
        python3 your_script.py"]
    end
```

Sources: [Makefile:38-74](), [Makefile:77-89]()

### Running Examples

The Makefile provides convenient targets for running examples using the appropriate Docker container:

```bash
# Run hello world example
make examples/helloworld

# Run physics simulator example
make examples/simulator

# Run ShapeNet example (with environment variables)
make examples/shapenet
```

These commands use the KubruntuDev image and mount the current directory as `/workspace` within the container, allowing the examples to access local files.

Sources: [Makefile:50-63]()

### Development Workflow

For development, the `kubruntudev/bash` target provides an interactive bash shell within the KubruntuDev container:

```bash
make kubruntudev/bash
```

This mounts the current directory as `/workspace` in the container, allowing for live code editing and testing. Inside this container, you can:

1. Run tests with pytest
2. Build documentation
3. Develop and test new features
4. Run examples directly

Sources: [Makefile:38-39](), [docker/KubruntuDev.Dockerfile:1-16]()

### Running Tests

The Docker containers also facilitate testing:

```bash
# Run a specific test file
make pytest TEST=test/test_core.py

# Run a specific test
make pytest TEST=test/test_core.py::test_asset_name_readonly

# Run pylint on specific files
make pylint TARGET=./kubric/core
```

Sources: [Makefile:77-89]()

## Integration with CI/CD

The Docker containers are integrated with Kubric's CI/CD workflow through GitHub Actions:

1. Docker images are automatically built and pushed on commits to the main branch
2. Tests are run within the Docker containers in CI workflows
3. Package releases via PyPI are also containerized

This ensures consistency between local development environments and CI/CD systems.

Sources: [.github/workflows/pypi.yml](), [.github/workflows/nightly.yml]()

## Advanced Usage

### Volume Mounting

The most important aspect when working with the Docker containers is mounting the appropriate volumes to share data between the host and container:

```bash
docker run --rm --interactive \
  --user $(id -u):$(id -g) \
  --volume "$PWD:/workspace" \
  --workdir "/workspace" \
  kubricdockerhub/kubruntu:latest \
  python3 examples/helloworld.py
```

Key flags:
- `--rm`: Removes the container after it exits
- `--interactive`: Keeps STDIN open
- `--user $(id -u):$(id -g)`: Uses the current user's UID/GID to prevent permission issues
- `--volume "$PWD:/workspace"`: Mounts the current directory to /workspace
- `--workdir "/workspace"`: Sets the working directory in the container

Sources: [docker/Kubruntu.Dockerfile:1-9](), [docker/KubruntuDev.Dockerfile:8-15]()

---

# Page: Package and Release Process

# Package and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [Makefile](Makefile)
- [kubric/post_processing.py](kubric/post_processing.py)
- [launch.sh](launch.sh)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document outlines the process of packaging and releasing Kubric to PyPI, along with the various automation mechanisms in place for version management, releases, and Docker image distribution. For information about Docker containers used in Kubric, see [Docker Containers](#5.1).

## Versioning Strategy

Kubric implements three different versioning strategies depending on the release type:

1. **Tagged Releases**: Official releases using semantic versioning (e.g., v1.2.3)
2. **Nightly Builds**: Automatic daily builds using date-based versioning (e.g., 2021.8.18)
3. **Development Builds**: On-demand builds with timestamp precision (e.g., 2021.8.18.16.13.12)

```mermaid
flowchart TD
    subgraph "Versioning Logic"
        Start["setup.py"] --> CheckArgs["Parse Arguments"]
        CheckArgs --> HasTag{"--tag argument\nprovided?"}
        HasTag -->|"Yes"| TagVersion["Use tag version\n(v1.2.3 format)"]
        HasTag -->|"No"| IsNightly{"--nightly flag\nprovided?"}
        IsNightly -->|"Yes"| NightlyVersion["Use date-based version\n(YYYY.MM.DD)"]
        IsNightly -->|"No"| SecondlyVersion["Use timestamp version\n(YYYY.MM.DD.HH.MM.SS)"]
        
        TagVersion --> ValidateVersion["Validate version format\nusing packaging.version"]
        NightlyVersion --> ValidateVersion
        SecondlyVersion --> ValidateVersion
        
        ValidateVersion --> UpdateInit["Update __version__ in\n__init__.py"]
    end
```

Sources: [setup.py:30-59]()

The version is dynamically injected into the `__init__.py` file during the packaging process and reverted back to "HEAD" after the package is built to avoid committing the version change.

## Package Building Process

Kubric uses setuptools to package the library. The build process includes:

1. Setting the appropriate version
2. Reading metadata from README.md
3. Extracting dependencies from requirements.txt
4. Building both source distribution (sdist) and wheel (bdist_wheel)

```mermaid
flowchart LR
    subgraph "Package Building"
        Setup["setup.py"] --> SetVersion["Set Version in __init__.py"]
        SetVersion --> ReadMeta["Read metadata\n(README.md)"]
        ReadMeta --> ReadDeps["Extract dependencies\n(requirements.txt)"]
        ReadDeps --> BuildPackage["Build packages\n(sdist & wheel)"]
        BuildPackage --> RevertVersion["Revert version\nto HEAD"]
    end
    
    subgraph "Make Target"
        MakeDistTarget["make dist"] --> RunSetup["python setup.py\nsdist bdist_wheel"]
    end
    
    MakeDistTarget -.-> Setup
```

Sources: [setup.py:60-99](), [Makefile:18-20]()

The package build process can be triggered manually using the `make dist` command, which executes the setup script to produce both the source distribution and wheel packages.

## Release Workflows

Kubric implements three different release workflows:

1. **Manual Tagged Releases**: Triggered by pushing a Git tag
2. **Automated Nightly Builds**: Run on a daily schedule
3. **Development Builds**: For local testing before official releases

### Tagged Release Process

```mermaid
flowchart TD
    subgraph "Manual Process"
        GitTag["Create tag using\nmake tag"] --> PushTag["Git push --tags"]
    end
    
    subgraph "GitHub Actions"
        TagEvent["Tag push event"] --> PyPIWorkflow["pypi.yml workflow"]
        PyPIWorkflow --> Checkout["Checkout code"]
        Checkout --> SetupPython["Setup Python"]
        SetupPython --> InstallDeps["Install packaging dependencies"]
        InstallDeps --> GetVersion["Extract version from tag"]
        GetVersion --> BuildPackage["Build package with tag"]
        BuildPackage --> TwineCheck["Check package with Twine"]
        TwineCheck --> TwineUpload["Upload to PyPI"]
    end
    
    PushTag --> TagEvent
```

Sources: [.github/workflows/pypi.yml:1-44](), [Makefile:108-115]()

Tagged releases are created by running `make tag`, which prompts for the commit SHA, tag name, and description. After the tag is pushed, the GitHub Actions workflow automatically builds and uploads the package to PyPI.

### Nightly Build Process

```mermaid
flowchart TD
    subgraph "GitHub Actions"
        Schedule["Daily cron job\n(00:30 UTC)"] --> NightlyWorkflow["nightly.yml workflow"]
        NightlyWorkflow --> Checkout["Checkout code"]
        Checkout --> SetupPython["Setup Python"]
        SetupPython --> InstallDeps["Install packaging dependencies"]
        InstallDeps --> BuildPackage["Build package with --nightly flag"]
        BuildPackage --> TwineCheck["Check package with Twine"]
        TwineCheck --> TwineUpload["Upload to PyPI as kubric-nightly"]
    end
```

Sources: [.github/workflows/nightly.yml:1-34]()

Nightly builds are automatically triggered by a scheduled GitHub Actions workflow that runs daily at 00:30 UTC. These builds use date-based versioning and are published as the `kubric-nightly` package on PyPI.

## Package Testing Process

Before publishing a release, it's important to test the package. Kubric provides Make targets for this purpose:

1. **Test Upload**: `make pypi_test/write` - Uploads to TestPyPI
2. **Test Install**: `make pypi_test/read VERSION=x.y.z` - Installs from TestPyPI and runs a basic test

```mermaid
flowchart LR
    subgraph "Test Release Process"
        CleanBuild["make clean_build"] --> BuildPackage["Build package with\n--secondly flag"]
        BuildPackage --> TwineCheck["Verify package format\ntwine check"]
        TwineCheck --> TwineUpload["Upload to TestPyPI"]
        TwineUpload --> CreateVenv["Create test virtualenv"]
        CreateVenv --> InstallPackage["Install from TestPyPI"]
        InstallPackage --> RunTest["Run basic.py example"]
    end
```

Sources: [Makefile:92-106]()

This testing process ensures the package can be properly installed and functions correctly before an official release.

## Docker Image Build Process

Kubric's Docker images are crucial for the package release process, as they provide standardized environments for building and testing:

```mermaid
flowchart TD
    subgraph "Docker Image Hierarchy"
        Blender["blender\n(Base with Blender)"] --> Kubruntu["kubruntu\n(Blender + Kubric)"]
        Blender --> KubruntuDev["kubruntudev\n(Development environment)"]
    end
    
    subgraph "Image Build Process"
        MakeBlender["make blender"] --> DockerBuildBlender["docker build -f\nBlender.Dockerfile"]
        MakeDist["make dist"] --> BuildKubric["Build Kubric package"]
        BuildKubric --> MakeKubruntu["make kubruntu"]
        MakeKubruntu --> DockerBuildKubruntu["docker build -f\nKubruntu.Dockerfile"]
        MakeKubruntuDev["make kubruntudev"] --> DockerBuildKubruntuDev["docker build -f\nKubruntuDev.Dockerfile"]
    end
    
    subgraph "Image Publishing"
        DockerBuildBlender --> PushBlender["docker push kubricdockerhub/blender"]
        DockerBuildKubruntu --> PushKubruntu["docker push kubricdockerhub/kubruntu"]
        DockerBuildKubruntuDev --> PushKubruntuDev["docker push kubricdockerhub/kubruntudev"]
    end
```

Sources: [Makefile:14-35]()

The Docker image build process follows a hierarchical structure:
1. The `blender` image provides the Blender installation
2. The `kubruntu` image adds the Kubric package to the Blender image
3. The `kubruntudev` image creates a development environment

These images can be built using Make targets (`make blender`, `make kubruntu`, `make kubruntudev`) and pushed to Docker Hub using the corresponding push targets.

## Package Dependencies

Kubric has several dependencies that are defined in the `requirements.txt` file and automatically included in the package:

| Category | Dependencies |
|----------|--------------|
| Core | numpy, pandas, munch, traitlets |
| File Handling | etils[epath_no_tf], imageio, pypng |
| Math | pyquaternion |
| 3D Processing | trimesh |
| Machine Learning | tensorflow, tensorflow-datasets, scikit-learn |
| Cloud | apache-beam[gcp], cloudml-hypertune, google-cloud-storage |
| Other | bidict, python-Levenshtein, dataclasses |

Sources: [requirements.txt:1-20](), [setup.py:67-69]()

Dependencies are extracted from the `requirements.txt` file during the package build process and included in the `install_requires` parameter of the `setuptools.setup()` function.

## Complete Release Process Integration

The following diagram illustrates how all components of the release process work together:

```mermaid
flowchart TD
    subgraph "Development Process"
        Code["Code Development"] --> Test["Testing\n(pytest, pylint)"]
        Test --> TagRelease["Tag Release\n(make tag)"]
    end
    
    subgraph "Automated Processes"
        TagRelease --> GHTagWorkflow["GitHub Actions\nTag Workflow"]
        Schedule["Daily Schedule\n(00:30 UTC)"] --> GHNightlyWorkflow["GitHub Actions\nNightly Workflow"]
        
        GHTagWorkflow --> BuildTagPackage["Build Package\nwith Tag Version"]
        GHNightlyWorkflow --> BuildNightlyPackage["Build Package\nwith Nightly Version"]
        
        BuildTagPackage --> PushToPyPI["Push to PyPI\nas kubric"]
        BuildNightlyPackage --> PushToNightly["Push to PyPI\nas kubric-nightly"]
    end
    
    subgraph "Docker Process"
        BuildBlender["Build blender\nimage"] --> PushBlender["Push blender\nimage"]
        BuildTagPackage --> BuildKubruntu["Build kubruntu\nimage"]
        BuildKubruntu --> PushKubruntu["Push kubruntu\nimage"]
        BuildKubruntuDev["Build kubruntudev\nimage"] --> PushKubruntuDev["Push kubruntudev\nimage"]
    end
    
    PushToPyPI --> Installation["User Installation\n(pip install kubric)"]
    PushToNightly --> NightlyInstallation["Testing Installation\n(pip install kubric-nightly)"]
```

Sources: [Makefile:1-127](), [.github/workflows/pypi.yml:1-44](), [.github/workflows/nightly.yml:1-34](), [setup.py:1-99]()

This diagram shows the complete picture of how code development, testing, releases, and Docker images are integrated into a cohesive release process.

## Using the Released Package

After Kubric is released to PyPI, it can be installed using pip:

```
pip install kubric           # Install the stable release
pip install kubric-nightly   # Install the latest nightly build
```

The package provides a Python API for creating synthetic data for computer vision tasks, which is the primary purpose of Kubric.

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/tasks.json](.vscode/tasks.json)
- [docs/source/0_installing.rst](docs/source/0_installing.rst)
- [docs/source/1_helloworld.rst](docs/source/1_helloworld.rst)
- [examples/basic.py](examples/basic.py)
- [examples/bouncing_balls.py](examples/bouncing_balls.py)
- [examples/helloworld.py](examples/helloworld.py)
- [examples/simulator.py](examples/simulator.py)

</details>



This page provides practical examples and tutorials for using Kubric to generate synthetic data for computer vision tasks. The examples progress from basic scene creation to more complex simulation scenarios. For information about specific dataset generation, see [Dataset Generation](#4).

## Running Kubric Examples

There are two primary ways to run the provided examples:

### Using Docker (Recommended)

The simplest way to run Kubric examples is using the official Docker image, which includes all dependencies:

```bash
docker run --rm --interactive \
    --user $(id -u):$(id -g) \
    --volume "$PWD:/workspace" \
    kubricdockerhub/kubruntu \
    python3 examples/helloworld.py
```

This command mounts your current directory to `/workspace` in the container and executes the example.

### Using Visual Studio Code Tasks

If you're using VS Code, the repository includes predefined tasks for running examples:

```json
{
  "label": "Kubruntudev examples/helloworld.py",
  "command": "docker run --rm --interactive --user $(id -u):$(id -g) --volume '${workspaceFolder}:/kubric' kubricdockerhub/kubruntudev python3 examples/helloworld.py"
}
```

You can run these tasks directly from VS Code's command palette.

Sources: [.vscode/tasks.json:14-26](), [docs/source/0_installing.rst:12-26]()

## Core Kubric Workflow

The typical Kubric workflow involves these key steps:

```mermaid
flowchart LR
    Scene["kb.Scene()"]
    View["View (Renderer/Simulator)"]
    Assets["Assets (Objects/Camera/Lights)"]
    Execution["Execution (Render/Simulate)"]
    Output["Output (Images/Animation/Metadata)"]
    
    Scene --> |"Attach to"| View
    Scene --> |"Add objects via +="| Assets
    View --> |"save_state() / render() / run()"| Execution
    Execution --> |"write_png() / write_image_dict()"| Output
```

## Hello World Example

The Hello World example demonstrates the basic workflow of creating and rendering a simple scene.

```mermaid
graph TD
    SceneCreation["kb.Scene(resolution=(256, 256))"] --> Renderer["KubricRenderer(scene)"]
    
    Renderer --> Objects
    
    subgraph Objects["Scene Objects"]
        Cube["kb.Cube(name='floor')"]
        Sphere["kb.Sphere(name='ball')"]
        Light["kb.DirectionalLight(name='sun')"]
        Camera["kb.PerspectiveCamera(name='camera')"]
    end
    
    Objects --> Rendering["renderer.render_still()"]
    
    Rendering --> Output
    
    subgraph Output["Output Layers"]
        RGB["frame['rgba']"]
        Segmentation["frame['segmentation']"]
        Depth["frame['depth']"]
    end
    
    Output --> SaveOutput["kb.write_png()/kb.write_palette_png()"]
```

### Key Steps:

1. **Create Scene and Renderer**:
   ```python
   scene = kb.Scene(resolution=(256, 256))
   renderer = KubricRenderer(scene)
   ```

2. **Add Objects**:
   ```python
   scene += kb.Cube(name="floor", scale=(10, 10, 0.1), position=(0, 0, -0.1))
   scene += kb.Sphere(name="ball", scale=1, position=(0, 0, 1.))
   ```

3. **Add Lighting and Camera**:
   ```python
   scene += kb.DirectionalLight(name="sun", position=(-1, -0.5, 3), look_at=(0, 0, 0))
   scene += kb.PerspectiveCamera(name="camera", position=(3, -1, 4), look_at=(0, 0, 1))
   ```

4. **Render and Save**:
   ```python
   frame = renderer.render_still()
   kb.write_png(frame["rgba"], "output/helloworld.png")
   kb.write_palette_png(frame["segmentation"], "output/helloworld_segmentation.png")
   kb.write_scaled_png(frame["depth"], "output/helloworld_depth.png")
   ```

This example produces three output files:
- RGB image (`helloworld.png`)
- Segmentation mask (`helloworld_segmentation.png`)
- Depth map (`helloworld_depth.png`)

You can also save the Blender state with `renderer.save_state("output/helloworld.blend")` to examine the scene in Blender.

Sources: [examples/helloworld.py:21-41](), [docs/source/1_helloworld.rst:9-61]()

## Physics Simulation Example

The Physics Simulation example demonstrates how to combine rendering with physics simulation using PyBullet.

```mermaid
graph TD
    Scene["kb.Scene()"] --> Renderer["KubricBlender(scene)"]
    Scene --> Simulator["KubricSimulator(scene)"]
    
    subgraph SceneSetup["Scene Setup"]
        Floor["kb.Cube(static=True)"]
        Light["kb.DirectionalLight()"]
        Camera["kb.PerspectiveCamera()"]
        Spheres["kb.Sphere(velocity=...)"]
    end
    
    Scene --> |"scene +="| SceneSetup
    
    Simulator --> |"move_until_no_overlap()"| ObjectPlacement["Position Objects Without Overlap"]
    Simulator --> |"simulator.run()"| Physics["Physics Simulation"]
    Physics --> |"Store keyframes"| Animation["Animation Data"]
    Renderer --> |"renderer.render()"| Rendering["Multi-frame Rendering"]
    
    Animation --> Rendering
    Rendering --> |"kb.write_image_dict()"| Output["Output Images & Metadata"]
```

### Key Components:

1. **Scene Configuration**:
   ```python
   scene = kb.Scene(resolution=(256, 256))
   scene.frame_end = 48   # numbers of frames to render
   scene.frame_rate = 24  # rendering framerate
   scene.step_rate = 240  # simulation framerate
   ```

2. **Create Both Renderer and Simulator**:
   ```python
   renderer = KubricBlender(scene)
   simulator = KubricSimulator(scene)
   ```

3. **Add Static and Dynamic Objects**:
   ```python
   # Static floor
   scene += kb.Cube(name="floor", scale=(3, 3, 0.1), position=(0, 0, -0.1), static=True)
   
   # Dynamic spheres with random velocities
   for i in range(8):
     velocity = rng.uniform([-1, -1, 0], [1, 1, 0])
     material = kb.PrincipledBSDFMaterial(color=kb.random_hue_color(rng=rng))
     sphere = kb.Sphere(scale=0.1, velocity=velocity, material=material)
     scene += sphere
     kb.move_until_no_overlap(sphere, simulator, spawn_region=spawn_region)
   ```

4. **Run Physics Simulation**:
   ```python
   simulator.run()  # executes the simulation and stores keyframes
   ```

5. **Render Animation Frames**:
   ```python
   frames_dict = renderer.render()  # renders all frames
   kb.write_image_dict(frames_dict, "output")  # saves all frames and layers
   ```

The `simulator.run()` method performs the physics simulation using PyBullet, computing object positions and rotations for each frame. The renderer then uses these keyframes to create the final animation.

Sources: [examples/simulator.py:23-55]()

## Advanced Example: Bouncing Balls

The Bouncing Balls example demonstrates a more complex scene with physics simulation, customization via command-line arguments, and post-processing of the output data.

```mermaid
flowchart TD
    Parser["kb.ArgumentParser()"] --> Setup["kb.setup(FLAGS)"]
    Setup --> Scene["scene, rng, output_dir, scratch_dir"]
    
    Scene --> Simulator["PyBullet(scene, scratch_dir)"]
    Scene --> Renderer["Blender(scene, scratch_dir)"]
    
    subgraph SceneConstruction["Scene Construction"]
        Room["Create Room (Walls/Floor)"]
        Balls["Create Colored Balls"]
        Camera["Set Orthographic Camera"]
    end
    
    Scene --> SceneConstruction
    
    Simulator --> |"simulator.run()"| Animation["animation, collisions"]
    Renderer --> |"renderer.render()"| DataStack["data_stack (images)"]
    
    Animation --> DataStack
    
    DataStack --> PostProcess["Post-Processing:
    - Visibility computation
    - Bounding box generation
    - Metadata collection"]
    
    PostProcess --> |"kb.write_image_dict()"| Images["Output Images"]
    PostProcess --> |"kb.write_json()"| Metadata["Metadata & Events"]
```

### Key Features:

1. **Command-Line Arguments**: Uses `kb.ArgumentParser()` to allow customization of scene parameters:
   ```python
   parser = kb.ArgumentParser()
   parser.add_argument("--min_nr_balls", type=int, default=4)
   parser.add_argument("--ball_radius", type=float, default=0.15)
   parser.add_argument("--restitution", type=float, default=1.)
   ```

2. **Scene Setup with Helper Function**:
   ```python
   scene, rng, output_dir, scratch_dir = kb.setup(FLAGS)
   simulator = PyBullet(scene, scratch_dir)
   renderer = Blender(scene, scratch_dir, use_denoising=True, adaptive_sampling=False)
   ```

3. **Randomized Object Creation**:
   ```python
   # Create balls with different colors
   for color in colors:
     ball = get_random_ball(color)
     scene.add(ball)
     kb.resample_while(ball, samplers, simulator.check_overlap, rng=rng)
   ```

4. **Post-Processing**:
   ```python
   # Compute object visibility
   kb.compute_visibility(data_stack["segmentation"], scene.assets)
   
   # Generate bounding boxes
   kb.post_processing.compute_bboxes(data_stack["segmentation"], visible_foreground_assets)
   
   # Save metadata and collision events
   kb.write_json(filename=output_dir / "metadata.json", data={
       "metadata": kb.get_scene_metadata(scene, **scene_metadata),
       "instances": kb.get_instance_info(scene, assets_subset=visible_foreground_assets),
   })
   ```

The output includes animation frames, visibility information, bounding boxes, and collision events, providing a rich dataset for computer vision tasks.

Sources: [examples/bouncing_balls.py:29-179]()

## ShapeNet Integration

Kubric supports integration with external 3D model repositories like ShapeNet. 

```mermaid
flowchart LR
    subgraph AssetSourceSystem["Asset Source System"]
        LocalSource["FileBasedSource"]
        ShapeNetSource["ShapeNetSource"]
        GSO["GoogleScannedObjectsSource"]
    end
    
    AssetSourceSystem --> |"source.create(asset_id)"| Assets["3D Assets"]
    
    Assets --> SceneObjects["kb.Object3D / kb.PhysicalObject"]
    
    SceneObjects --> |"scene +="| Scene["kb.Scene"]
    
    Scene --> Renderer["KubricRenderer"]
    Scene --> Simulator["KubricSimulator"]
    
    Simulator --> |"Compute physical properties"| PhysicalAssets["Assets with physics"]
```

### Working with External Assets:

1. **Asset Source Configuration**:
   ```python
   shapenet_source = kb.AssetSource.from_manifest("path/to/shapenet_manifest.json")
   ```

2. **Loading Models**:
   ```python
   chair_asset = shapenet_source.create(asset_id="chair_0001")
   scene += chair_asset
   ```

3. **Adding Physical Properties**:
   ```python
   chair_asset.friction = 0.5
   chair_asset.restitution = 0.3
   chair_asset.mass = 5.0
   ```

The asset source system allows Kubric to work with various external 3D model repositories, following a consistent interface for loading and manipulating assets.

## Summary Table of Example Scripts

| Example | File | Key Features | Output |
|---------|------|-------------|--------|
| Hello World | `examples/helloworld.py` | Basic scene creation and rendering | RGB, depth, segmentation images |
| Simulator | `examples/simulator.py` | Physics simulation with PyBullet | Animation frames, object trajectories |
| Bouncing Balls | `examples/bouncing_balls.py` | CLI arguments, complex scene, post-processing | Animation, bounding boxes, visibility data, collision events |
| Basic | `examples/basic.py` | Simple scene without advanced dependencies | Scene representation (no rendering) |

Sources: [examples/helloworld.py](), [examples/simulator.py](), [examples/bouncing_balls.py](), [examples/basic.py]()

---

# Page: Hello World Example

# Hello World Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/tasks.json](.vscode/tasks.json)
- [docs/source/0_installing.rst](docs/source/0_installing.rst)
- [docs/source/1_helloworld.rst](docs/source/1_helloworld.rst)
- [examples/basic.py](examples/basic.py)
- [examples/bouncing_balls.py](examples/bouncing_balls.py)
- [examples/helloworld.py](examples/helloworld.py)
- [examples/simulator.py](examples/simulator.py)

</details>



This document provides a step-by-step walkthrough of the Kubric Hello World example, which demonstrates the fundamental capabilities of Kubric for creating and rendering a basic 3D scene. This example serves as an entry point for understanding how to use Kubric to generate synthetic data for computer vision tasks. For more advanced physics simulation, see [Physics Simulation Example](#6.2).

## Overview of the Hello World Example

The Hello World example creates a minimal scene containing a floor (cube), a ball (sphere), a directional light, and a camera, then renders it using Blender and saves the output as image files. This simple demonstration covers the core workflow of Kubric: scene creation, object placement, rendering, and output generation.

### Components of the Hello World Example

```mermaid
graph TD
    Scene["kb.Scene"] --> Renderer["KubricRenderer"]
    Scene --> Objects["Objects"]
    Objects --> CubeFloor["kb.Cube (floor)"]
    Objects --> SphereBall["kb.Sphere (ball)"]
    Scene --> Lights["Lights"]
    Lights --> DirectionalLight["kb.DirectionalLight (sun)"]
    Scene --> Cameras["Cameras"]
    Cameras --> PerspectiveCamera["kb.PerspectiveCamera (camera)"]
```

Sources: [examples/helloworld.py:22-31]()

## Step-by-Step Walkthrough

### 1. Setting Up the Scene

The first step is to create a scene with a specific resolution and attach a renderer to it:

```mermaid
flowchart LR
    CreateScene["Create kb.Scene"] --> AttachRenderer["Attach KubricRenderer"]
```

The scene is created with a resolution of 256x256 pixels, and the Blender renderer is attached to it.

Sources: [examples/helloworld.py:22-23]()

### 2. Populating the Scene

Next, the scene is populated with objects, a light, and a camera:

- **Floor**: A cube scaled and positioned to act as a floor
- **Ball**: A sphere positioned above the floor
- **Light**: A directional light to illuminate the scene
- **Camera**: A perspective camera positioned to view the scene

Sources: [examples/helloworld.py:26-31]()

### 3. Rendering and Saving Output

After setting up the scene, the example renders it and saves the output:

```mermaid
flowchart LR
    SaveBlenderFile["renderer.save_state()"] --> RenderScene["renderer.render_still()"]
    RenderScene --> SaveOutputImages["kb.write_png()\nkb.write_palette_png()\nkb.write_scaled_png()"]
```

First, the Blender scene state is saved to a `.blend` file, which can be opened in Blender for inspection. Then, the scene is rendered, producing a dictionary containing different output layers. Finally, these layers are saved as PNG files.

Sources: [examples/helloworld.py:34-41]()

### 4. Output Layers

The rendering process produces several output layers, which are saved as separate image files:

```mermaid
flowchart TD
    RenderOutput["renderer.render_still()"] --> RGBAImage["frame['rgba']"]
    RenderOutput --> DepthMap["frame['depth']"]
    RenderOutput --> SegmentationMap["frame['segmentation']"]
    RGBAImage --> MainImage["helloworld.png"]
    DepthMap --> DepthImage["helloworld_depth.png"]
    SegmentationMap --> SegmentationImage["helloworld_segmentation.png"]
```

- **RGBA Image**: The main rendered image with color and transparency
- **Depth Map**: A grayscale image representing the distance of each pixel from the camera
- **Segmentation Map**: An image where each object has a unique color, useful for instance segmentation tasks

Sources: [examples/helloworld.py:38-41]()

## Running the Hello World Example

The Hello World example can be run in two ways:

### Using Docker (Recommended)

Docker provides the easiest way to run Kubric examples, as it includes all necessary dependencies:

```
docker run --rm --interactive --user $(id -u):$(id -g) --volume "$PWD:/kubric" kubricdockerhub/kubruntudev python3 examples/helloworld.py
```

Sources: [.vscode/tasks.json:19-27]()

### Using Blender Directly

For those who have Blender installed with the necessary dependencies:

```
blender --background --python examples/helloworld.py
```

Sources: [.vscode/tasks.json:7-16]()

## Understanding the Output

After running the example, three image files are generated in the output directory:

| File | Description | Generated By |
|------|-------------|--------------|
| `helloworld.png` | Main rendered image with colors and lighting | `kb.write_png(frame["rgba"], ...)` |
| `helloworld_depth.png` | Grayscale depth map showing distance from camera | `kb.write_scaled_png(frame["depth"], ...)` |
| `helloworld_segmentation.png` | Colored segmentation map with unique colors per object | `kb.write_palette_png(frame["segmentation"], ...)` |

Additionally, a Blender file (`helloworld.blend`) is saved, which can be opened in Blender for further inspection or modification.

Sources: [examples/helloworld.py:34-41]()

## Key Concepts Demonstrated

The Hello World example demonstrates several key concepts in Kubric:

1. **Scene Creation**: How to create and configure a basic scene
2. **Object Management**: How to add and position 3D objects in the scene
3. **Lighting and Camera Setup**: How to set up lighting and camera position for rendering
4. **Rendering**: How to render the scene using Blender
5. **Output Generation**: How to extract and save different output layers

These concepts form the foundation for more complex Kubric workflows, such as physics simulations and animated scenes.

Sources: [examples/helloworld.py:22-41]()

## Common Issues and Troubleshooting

- **Missing Output Directory**: Ensure that the output directory exists before running the example
- **Blender Dependencies**: If running outside Docker, ensure that Blender is properly installed and accessible
- **Rendering Performance**: Rendering can be computationally intensive; adjust the resolution if needed for faster results

## Next Steps

After understanding the Hello World example, you can explore more advanced features of Kubric:

- Try modifying the example to change objects, lighting, or camera positions
- Experiment with different materials and object properties
- Move on to the Physics Simulation Example to learn about dynamic scenes
- Explore integration with external 3D model libraries

---

# Page: Physics Simulation Example

# Physics Simulation Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/basic.py](examples/basic.py)
- [examples/bouncing_balls.py](examples/bouncing_balls.py)
- [examples/helloworld.py](examples/helloworld.py)
- [examples/simulator.py](examples/simulator.py)
- [kubric/renderer/blender.py](kubric/renderer/blender.py)
- [kubric/simulator/pybullet.py](kubric/simulator/pybullet.py)

</details>



This page demonstrates how to set up and run physics simulations using Kubric's PyBullet integration. It provides practical examples of creating physically realistic animations by simulating dynamics, collisions, and object interactions. For information about rendering the output of physics simulations, see [Renderers and Simulators](#2.3).

## Physics Simulation Overview

Kubric uses PyBullet as its physics simulation engine. The `PyBullet` class implements the `View` interface, allowing it to observe and interact with a `Scene`. When enabled, the physics simulator tracks the physical properties of objects like position, rotation, velocity, mass, friction, and restitution, simulating how they would behave in the real world.

```mermaid
flowchart TD
    subgraph "Physics Simulation Pipeline"
        Scene["Scene
        - frame_rate
        - step_rate
        - gravity
        - assets"]
        
        PhysObjects["PhysicalObjects
        - position, scale
        - velocity
        - mass, friction
        - restitution"]
        
        PyBulletSim["PyBullet Simulator
        - simulate()
        - run()
        - check_overlap()"]
        
        Animation["Simulation Results
        - position keyframes
        - rotation keyframes
        - collision events"]
    end
    
    Scene --> PhysObjects
    PhysObjects --> PyBulletSim
    PyBulletSim --> Animation
    Animation --> Scene
```

Sources: [kubric/simulator/pybullet.py:59-315]()

## Setting Up a Basic Physics Simulation

The following steps outline how to create a basic physics simulation in Kubric:

1. Create a scene with appropriate frame rate settings
2. Add static and dynamic objects with physical properties
3. Initialize the PyBullet simulator
4. Run the simulation
5. Render or use the resulting animation data

### Scene Configuration

When setting up a scene for physics simulation, you need to configure:

- `frame_end`: Total number of frames to simulate
- `frame_rate`: Rendering frame rate (frames per second)
- `step_rate`: Physics simulation rate (steps per second)
- `gravity`: Gravitational force (default: [0, 0, -9.8])

```mermaid
graph LR
    subgraph "Scene Configuration"
        SceneNode["Scene"]
        FrameRate["frame_rate = 24"]
        StepRate["step_rate = 240"]
        Gravity["gravity = [0,0,-9.8]"]
    end
    
    FrameRate -->|"Rendering\nFrequency"| SceneNode
    StepRate -->|"Physics\nCalculation\nFrequency"| SceneNode
    Gravity -->|"Physics\nParameters"| SceneNode
```

Sources: [examples/simulator.py:23-27](), [examples/bouncing_balls.py:39-40]()

### Sample Physics Simulation Code

Here's how to set up a basic physics simulation with a floor and falling objects:

1. Create a scene and attach the simulator
2. Add a static floor and dynamic objects
3. Run the simulation
4. Optionally, render the results

Table of essential physical properties:

| Property | Description | Default |
|----------|-------------|---------|
| `static` | Whether the object is immovable | `False` |
| `mass` | Object's mass (affects gravity) | `1.0` |
| `friction` | Surface friction coefficient | `0.5` |
| `restitution` | Bounciness (0=none, 1=perfect) | `0.0` |
| `velocity` | Initial linear velocity | `[0,0,0]` |
| `angular_velocity` | Initial rotational velocity | `[0,0,0]` |

Sources: [examples/simulator.py:15-55](), [kubric/simulator/pybullet.py:331-346]()

## Running the Simulation

The PyBullet simulator provides the `run()` method to execute the physics simulation:

```mermaid
sequenceDiagram
    participant Scene
    participant Objects as "Physical Objects"
    participant PyBullet as "PyBullet Simulator"
    participant Animation as "Animation Keyframes"
    
    Scene->>PyBullet: "Initialize objects"
    PyBullet->>Scene: "Link objects"
    
    loop For each simulation step
        PyBullet->>PyBullet: "stepSimulation()"
        PyBullet->>PyBullet: "detect collisions"
    end
    
    loop For each rendered frame
        PyBullet->>Animation: "Store positions & rotations"
    end
    
    PyBullet->>Objects: "Apply keyframes to objects"
    Objects->>Scene: "Update object states"
    PyBullet->>Animation: "Return animation data and collisions"
```

Sources: [kubric/simulator/pybullet.py:221-306]()

### Running the Simulator

The `run()` method:

1. Simulates physics for all objects in the scene
2. Performs collision detection 
3. Stores the resulting animation as keyframes in the objects
4. Returns the animation data and collision events

```python
animation, collisions = simulator.run(frame_start=0, frame_end=scene.frame_end)
```

The `animation` dictionary contains position and rotation data for each object at each frame, while `collisions` lists all detected collision events with their timing, location, and force.

Sources: [examples/simulator.py:50](), [examples/bouncing_balls.py:141](), [kubric/simulator/pybullet.py:221-306]()

## Working with Physical Objects

### Supported Object Types

The PyBullet simulator supports these geometric primitives:

- `Cube`: Box with uniform or non-uniform scaling
- `Sphere`: Ball with uniform scaling required
- `FileBasedObject`: Objects loaded from URDF files

Each object needs physical properties such as mass, friction, and restitution.

### Placing Objects Without Overlap

Kubric provides utilities to place objects in the scene without initial overlaps:

- `move_until_no_overlap()`: Repositions an object until it doesn't overlap with others
- `check_overlap()`: Checks if an object overlaps with other objects in the scene
- Position and rotation samplers for randomized placement

```python
# Example of random non-overlapping placement
sampler = kb.position_sampler(region=[(-1, -1, 0), (1, 1, 1)])
kb.resample_while(object, sampler, simulator.check_overlap, rng=rng)
```

Sources: [examples/simulator.py:47](), [examples/bouncing_balls.py:132](), [kubric/simulator/pybullet.py:190-204]()

## Advanced Example: Bouncing Balls Simulation

The bouncing balls example demonstrates a more complex physics simulation with:

1. A room with floor and walls
2. Multiple balls with configurable physical properties
3. Collision detection and event recording
4. Visualization of the trajectories

```mermaid
graph TD
    subgraph "Bouncing Balls Example"
        Setup["1. Setup scene with floor and walls"]
        Objects["2. Create balls with physical properties"]
        Placement["3. Place balls without overlap"]
        Simulation["4. Run physics simulation"]
        Render["5. Render animation frames"]
        Postprocess["6. Process collision data"]
    end
    
    Setup --> Objects
    Objects --> Placement
    Placement --> Simulation
    Simulation --> Render
    Render --> Postprocess
```

### Key Components:

- Scene with orthographic camera for 2D-like view
- Walls and floor with configured restitution and friction
- Balls with random positions, colors, and initial velocities
- Collision detection and event logging
- Post-processing for visibility and bounding boxes

Sources: [examples/bouncing_balls.py:15-181]()

## Integration with Rendering

After running the physics simulation, the objects' keyframes can be rendered using Kubric's Blender renderer:

1. Run the physics simulation to generate keyframes
2. Initialize a renderer with the same scene
3. Render the frames with the animated objects
4. Save or process the rendered output

```python
# After simulation
renderer = kb.Blender(scene)
frames_dict = renderer.render()  # Renders all keyframes
kb.write_image_dict(frames_dict, output_dir)
```

Sources: [examples/simulator.py:53-55](), [examples/bouncing_balls.py:149-151]()

## Troubleshooting

Common issues with physics simulation:

1. **Objects falling through surfaces**: Check that collision shapes match visual geometry and objects don't start in overlapping positions
2. **Unstable simulation**: Increase the step_rate or reduce object velocities
3. **"Sticky" collisions**: Use recommended physics parameters to avoid the sticky walls problem (already configured in the default PyBullet setup)
4. **Performance issues**: Reduce the number of objects or simplify collision geometries

Sources: [kubric/simulator/pybullet.py:66-73](), [kubric/simulator/pybullet.py:114-126](), [kubric/simulator/pybullet.py:168-177]()

---

# Page: ShapeNet Integration

# ShapeNet Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/shapenet.py](examples/shapenet.py)
- [kubric/datasets/movid.py](kubric/datasets/movid.py)
- [kubric/safeimport/bpy.py](kubric/safeimport/bpy.py)
- [shapenet2kubric/convert.py](shapenet2kubric/convert.py)
- [shapenet2kubric/parfor.py](shapenet2kubric/parfor.py)
- [shapenet2kubric/pybullet_vhacd.py](shapenet2kubric/pybullet_vhacd.py)
- [shapenet2kubric/shapenet_denylist.py](shapenet2kubric/shapenet_denylist.py)
- [shapenet2kubric/shapenet_synsets.py](shapenet2kubric/shapenet_synsets.py)
- [shapenet2kubric/trimesh_utils.py](shapenet2kubric/trimesh_utils.py)
- [shapenet2kubric/urdf_template.py](shapenet2kubric/urdf_template.py)

</details>



This document explains how to integrate ShapeNet 3D models with Kubric for synthetic data generation. ShapeNet is a large-scale 3D model dataset that contains thousands of objects across hundreds of categories, making it valuable for creating diverse training data. This page covers the process of converting ShapeNet models to Kubric-compatible assets and demonstrates how to use them in Kubric scenes.

## What is ShapeNet?

ShapeNet is a richly-annotated, large-scale dataset of 3D shapes developed by researchers at Princeton, Stanford, and TTIC. It contains over 51,000 unique 3D models organized into 55 common object categories. For Kubric integration, we primarily use ShapeNetCore.v2, which consists of clean 3D models with consistent alignment.

## Conversion Process

Before using ShapeNet models in Kubric, they must be converted to a compatible format. The Kubric repository includes tools for this conversion in the `shapenet2kubric` directory.

### Conversion Pipeline

The diagram below shows the conversion pipeline implemented in `shapenet2kubric/convert.py`:

```mermaid
flowchart TD
    ShapeNetObj["ShapeNet .obj file"] --> stage0["stage0() in convert.py"]
    stage0 --> stage1["stage1() in convert.py"]
    stage1 --> stage2["stage2() in convert.py"]
    stage2 --> stage3["stage3() in convert.py"]
    stage3 --> stage4["stage4() in convert.py"]
    stage4 --> stage5["stage5() in convert.py"]
    stage5 --> stage6["stage6() in convert.py"]
    stage6 --> KubricAsset["Kubric Asset"]
    
    ParallelProc["parfor() in parfor.py"] -.-> stage0
```

Sources: [shapenet2kubric/convert.py:42-313](), [shapenet2kubric/parfor.py:101-121]()

Each stage performs a specific task:

| Stage | Function | Description | Output File |
|-------|----------|-------------|------------|
| 0 | `stage0` | Converts OBJ to GLB format using obj2gltf | `visual_geometry_pre.glb` |
| 1 | `stage1` | Creates watertight mesh using Manifold | `model_watertight.obj` |
| 2 | `stage2` | Generates collision geometry using PyBullet VHACD | `collision_geometry.obj` |
| 3 | `stage3` | Cleans and optimizes visual mesh with Blender | `visual_geometry.glb` |
| 4 | `stage4` | Generates URDF and metadata JSON | `object.urdf`, `data.json` |
| 5 | `stage5` | Packages files into a tar.gz archive | `kubric.tar.gz` |
| 6 | `stage6` | Moves archive to target location | `categoryID_modelID.tar.gz` |

Sources: [shapenet2kubric/convert.py:42-68](), [shapenet2kubric/convert.py:74-98](), [shapenet2kubric/convert.py:104-132](), [shapenet2kubric/convert.py:138-159](), [shapenet2kubric/convert.py:199-263](), [shapenet2kubric/convert.py:270-292](), [shapenet2kubric/convert.py:295-316]()

### Structure of Converted Assets

The following diagram shows the file structure of a converted ShapeNet asset:

```mermaid
graph TD
    tarball["categoryID_modelID.tar.gz"] --> visual["visual_geometry.glb"]
    tarball --> collision["collision_geometry.obj"]
    tarball --> watertight["model_watertight.obj"]
    tarball --> urdf["object.urdf"]
    tarball --> datajson["data.json"]
```

Sources: [shapenet2kubric/convert.py:270-292]()

Each file serves a specific purpose:
- `visual_geometry.glb`: High-quality visual mesh for rendering
- `collision_geometry.obj`: Simplified geometry for physics simulation
- `model_watertight.obj`: Closed mesh for accurate physics properties
- `object.urdf`: Physics simulation parameters in URDF format
- `data.json`: Asset metadata and parameters

The `data.json` file contains essential metadata about the asset:

```json
{
  "id": "asset_id",
  "asset_type": "FileBasedObject",
  "kwargs": {
    "bounds": [[x_min, y_min, z_min], [x_max, y_max, z_max]],
    "mass": mass_value,
    "render_filename": "visual_geometry.glb",
    "simulation_filename": "object.urdf"
  },
  "license": "https://shapenet.org/terms",
  "metadata": {
    "category": "category_name",
    "category_id": "category_id",
    "watertight_mesh_filename": "model_watertight.obj",
    "nr_faces": number_of_faces,
    "nr_vertices": number_of_vertices,
    "surface_area": surface_area,
    "volume": volume
  }
}
```

Sources: [shapenet2kubric/convert.py:226-255]()

## Converting ShapeNet Models

### Prerequisites

Before running the conversion, you need:
1. A local copy of the ShapeNetCore.v2 dataset
2. The following tools installed:
   - obj2gltf (for OBJ to GLB conversion)
   - Manifold (for watertight mesh creation)
   - PyBullet (for collision geometry generation)
   - Blender (for mesh cleanup)

### Single Model Conversion

To convert a single ShapeNet model:

```bash
python shapenet2kubric/convert.py --datadir /path/to/ShapeNetCore.v2 --model 02691156/1a04e3eab45ca15dd86060f189eb133 --stages 0 1 2 3 4 5 6
```

Where:
- `--datadir` points to the ShapeNetCore.v2 directory
- `--model` specifies the category ID and model ID
- `--stages` lists which conversion stages to run

Sources: [shapenet2kubric/convert.py:321-343]()

### Batch Conversion

For batch conversion of multiple models in parallel:

```bash
python shapenet2kubric/parfor.py --datadir /path/to/ShapeNetCore.v2 --num_processes 8
```

The `parfor.py` script processes objects in parallel using multiprocessing:

```python
# Process collection of ShapeNet objects in parallel
parfor(collection, functor_with_stages, args.num_processes, manifest_path)
```

Sources: [shapenet2kubric/parfor.py:101-187]()

### Handling Problematic Models

Some ShapeNet models have issues like missing textures or invalid geometry. These are listed in `shapenet_denylist.py` and automatically skipped during batch conversion.

Sources: [shapenet2kubric/shapenet_denylist.py:19-135](), [shapenet2kubric/parfor.py:89-91]()

## Using ShapeNet in Kubric

After conversion, you can use ShapeNet models in your Kubric scenes. The following diagram shows the integration flow:

```mermaid
flowchart LR
    ManifestFile["ShapeNetCore.v2.json"] --> AssetSource["AssetSource.from_manifest()"]
    AssetSource --> AssetList["shapenet._assets"]
    AssetList --> CreateAsset["shapenet.create()"]
    CreateAsset --> FileBasedObject["FileBasedObject"]
    FileBasedObject --> AddToScene["scene.add()"]
    
    AssetList --> FilterByCategory["Filter by category"]
    FilterByCategory --> CreateAsset
```

Sources: [examples/shapenet.py:38-39](), [examples/shapenet.py:64-69]()

### Loading the Asset Source

```python
import kubric as kb

# Access ShapeNet manifest (local or remote)
source_path = os.getenv("SHAPENET_GCP_BUCKET", 
                        "gs://kubric-public/assets/ShapeNetCore.v2.json")
shapenet = kb.AssetSource.from_manifest(source_path)
```

This loads the ShapeNet manifest file, which contains references to all available ShapeNet assets.

Sources: [examples/shapenet.py:38-39]()

### Selecting Assets by Category

ShapeNet models are organized by category. You can filter assets by their category:

```python
# Find all objects in a specific category (e.g., airplane)
airplane_ids = [name for name, spec in shapenet._assets.items()
                if spec["metadata"]["category"] == "airplane"]

# Randomly select one
asset_id = rng.choice(airplane_ids)
```

Categories are mapped from ShapeNet category IDs to human-readable names in `shapenet_synsets.py`. For example, category ID "02691156" corresponds to "airplane".

Sources: [examples/shapenet.py:64-69](), [shapenet2kubric/shapenet_synsets.py:17-370]()

### Creating and Positioning Objects

To create an object from a ShapeNet asset:

```python
# Create the object
obj = shapenet.create(asset_id=asset_id)

# Position and orient the object
obj.quaternion = kb.Quaternion(axis=[1, 0, 0], degrees=90)
obj.position = obj.position - (0, 0, obj.aabbox[0][2])  # Make object flat on floor
scene.add(obj)
```

Sources: [examples/shapenet.py:69-75]()

### Complete Example

The Kubric repository includes a complete example in `examples/shapenet.py`:

```bash
python examples/shapenet.py --frame_end 10 --resolution 512,512
```

This example:
1. Loads the ShapeNet asset source
2. Sets up a scene with lights and a shadow-catcher floor
3. Creates an animated camera path
4. Selects a random airplane model
5. Positions it in the scene
6. Renders the scene and saves images and metadata

Sources: [examples/shapenet.py:1-101]()

## Physical Properties

The conversion process calculates various physical properties for each model:

```python
properties = {
    "bounds": tmesh.bounds.tolist(),
    "center_mass": tmesh.center_mass.tolist(),
    "inertia": tmesh.moment_inertia.tolist(),
    "mass": tmesh.volume * density,
}
```

These properties are stored in the URDF file using a template:

```xml
<robot name="{id}">
    <link name="base">
        <inertial>
            <origin xyz="{center_mass[0]} {center_mass[1]} {center_mass[2]}" />
            <mass value="{mass}" />
            <inertia ixx="{inertia[0][0]}" ixy="{inertia[0][1]}" 
                     ixz="{inertia[0][2]}" iyy="{inertia[1][1]}" 
                     iyz="{inertia[1][2]}" izz="{inertia[2][2]}" />
        </inertial>
        <visual>...</visual>
        <collision>...</collision>
    </link>
</robot>
```

Sources: [shapenet2kubric/trimesh_utils.py:31-42](), [shapenet2kubric/urdf_template.py:16-40]()

## Troubleshooting

### Common Issues

1. **Missing dependencies**:
   ```
   Error: obj2gltf: command not found
   ```
   Ensure all dependencies (obj2gltf, Manifold, PyBullet, Blender) are installed.

2. **Invalid models**:
   ```
   Pipeline exception on "02958343/3c33f9f8edc558ce77aa0b62eed1492"
   ```
   Some ShapeNet models have issues and are automatically skipped during conversion.

3. **Blender import errors**:
   ```
   Error: No module named 'bpy'
   ```
   Ensure you're running from the Kubric docker container, not a raw Python environment.

Sources: [shapenet2kubric/parfor.py:150-154](), [kubric/safeimport/bpy.py:15-33]()

## Technical Details

### Mesh Processing

- **Watertight mesh creation**: Uses Manifold to create closed, watertight meshes needed for accurate physics simulation
- **Collision geometry**: Uses PyBullet's VHACD (Volumetric Hierarchical Approximate Convex Decomposition) to create simplified collision meshes
- **Mesh cleanup**: Uses Blender to clean, optimize, and verify the visual mesh

Sources: [shapenet2kubric/convert.py:74-98](), [shapenet2kubric/convert.py:104-132](), [shapenet2kubric/pybullet_vhacd.py:16-33]()

### Mesh Properties Calculation

The `trimesh_utils.py` module calculates important mesh properties:

```python
def get_object_properties(obj_path, logger=_DEFAULT_LOGGER, density=1.0):
  tmesh = get_tmesh(str(obj_path))
  properties = {
    "bounds": tmesh.bounds.tolist(),
    "center_mass": tmesh.center_mass.tolist(),
    "inertia": tmesh.moment_inertia.tolist(),
    "mass": tmesh.volume * density,
  }
  return properties
```

Sources: [shapenet2kubric/trimesh_utils.py:31-42]()

## Conclusion

The ShapeNet integration for Kubric enables the use of thousands of high-quality 3D models for synthetic data generation. By converting these models to a format compatible with Kubric's rendering and physics simulation systems, you can create diverse and realistic scenes for computer vision tasks.

Remember that the conversion process can be time-consuming, especially for large batch conversions, but the resulting assets can be reused across multiple projects. For optimal performance, run the conversion on a machine with multiple cores and sufficient memory.

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer.json](.devcontainer.json)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [setup.py](setup.py)

</details>



This guide outlines the process and best practices for contributing to the Kubric project. It covers setting up your development environment, making changes, testing, and submitting contributions. For information about using Kubric to generate datasets, see [Examples and Tutorials](#6).

## Development Environment Setup

Kubric uses Docker containers for development to ensure consistent environments. There are three main Docker images used in the project:

1. **Blender** - Base image with Blender pre-installed
2. **Kubruntu** - Contains Blender and Kubric for running examples
3. **KubruntuDev** - Development image with additional tools for contributing

```mermaid
flowchart TD
    subgraph "Docker Container Setup"
        A["Blender Image"] --> B["Kubruntu Image"]
        B --> C["KubruntuDev Image"]
    end
    
    subgraph "Development Options"
        D["VS Code + Dev Container"]
        E["Direct Docker Usage"]
        F["Local Environment"]
    end
    
    C --> D
    C --> E
    B --> F
```

### Setting up with Docker

To build the Docker images locally:

```bash
# Build the base Blender image
make blender

# Build the Kubruntu image (requires building Blender first)
make kubruntu

# Build the development image
make kubruntudev
```

To start an interactive development shell:

```bash
make kubruntudev/bash
```

### Using VS Code Dev Containers

For VS Code users, Kubric provides a dev container configuration that automatically sets up your environment:

1. Install the "Remote - Containers" extension in VS Code
2. Open the Kubric repository in VS Code
3. When prompted, click "Reopen in Container"

Sources: [.devcontainer.json:1-37](), [Makefile:15-39]()

### Local Environment Setup

If you prefer not to use Docker, you can set up a local development environment:

1. Install dependencies from `requirements.txt`
2. Install Blender (version 2.93 recommended)
3. Install PyBullet for physics simulation

## Code Standards and Checks

### Linting and Style

Kubric uses pylint for code quality checks. To run the linter:

```bash
# Run pylint on the entire kubric/ directory
make pylint

# Run pylint on a specific directory
make pylint TARGET=./kubric/core
```

### Running Tests

Tests are written using pytest. To run the test suite:

```bash
# Run all tests
make pytest

# Run a specific test file
make pytest TEST=test/test_core.py

# Run a specific test
make pytest TEST=test/test_core.py::test_asset_name_readonly
```

Sources: [Makefile:75-89]()

## Making Changes

The contribution workflow typically follows these steps:

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Setup Dev Environment"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Submit PR"]
    
    G["Code Review"] --> H["Address Feedback"]
    F --> G
    H --> G
```

1. Fork the Kubric repository on GitHub
2. Set up your development environment
3. Create a feature branch for your changes
4. Make your changes, following the coding standards
5. Run tests to ensure your changes don't break existing functionality
6. Submit a pull request (PR) to the main repository

## Building and Releasing

### Package Building

Kubric uses setuptools for packaging. To build the package:

```bash
# Build the distribution packages
make dist
```

This creates both source distribution and wheel packages in the `dist/` directory.

Sources: [setup.py:1-99](), [Makefile:18-20]()

### Versioning

Kubric uses three versioning schemes:

1. **Tagged releases** - Manual versions for official releases (v1.2.3)
2. **Nightly builds** - Automatic versions based on date (YYYY.MM.DD)
3. **Development builds** - Precise versions including seconds (YYYY.MM.DD.HH.MM.SS)

```mermaid
flowchart TD
    subgraph "Version Types"
        A["Tagged Release (v1.2.3)"]
        B["Nightly Build (YYYY.MM.DD)"]
        C["Development Build (YYYY.MM.DD.HH.MM.SS)"]
    end
    
    subgraph "Release Process"
        D["Tag Commit"]
        E["GitHub Action Triggered"]
        F["Build Package"]
        G["Upload to PyPI"]
    end
    
    D --> E
    E --> F
    F --> G
```

To create a new release:

```bash
# Create and push a new tag
make tag
```

This will prompt you for:
- The commit SHA to tag
- The tag name (e.g., v0.1)
- A tag description

When tags are pushed, a GitHub Action automatically builds and uploads the package to PyPI.

Sources: [setup.py:15-46](), [Makefile:108-115](), [.github/workflows/pypi.yml:1-44]()

## Documentation

### Building Documentation

Kubric uses Sphinx for documentation. To build the docs:

```bash
# Build HTML documentation
make docs

# Start a local server to view the docs
make docs_server
```

After running `make docs_server`, you can view the documentation at http://localhost:8000.

Sources: [Makefile:41-47]()

## Example Workflow

Here's a typical workflow for contributing to Kubric:

1. Set up your development environment using Docker:
   ```bash
   make kubruntudev
   make kubruntudev/bash
   ```

2. Run the tests to ensure everything is working:
   ```bash
   make pytest
   ```

3. Make your changes and run linting:
   ```bash
   make pylint
   ```

4. Test your changes by running an example:
   ```bash
   make examples/helloworld
   ```

5. Build and check the documentation if you made doc changes:
   ```bash
   make docs
   make docs_server
   ```

6. Create a pull request with your changes

Sources: [Makefile:49-63]()

## Release Process

The release process is largely automated through GitHub Actions:

1. For official releases:
   - Tag a commit using `make tag`
   - The tag triggers the PyPI workflow
   - Package is built and uploaded to PyPI

2. For nightly releases:
   - Automatic daily builds are created
   - Uploaded to PyPI with a nightly versioning scheme

Sources: [.github/workflows/nightly.yml:1-34](), [.github/workflows/pypi.yml:1-44]()

## Docker Image Updates

Docker images are automatically pushed to Docker Hub when changes are merged to the main branch:

```bash
# You can manually push images if needed (not normally required)
make blender/push
make kubruntu/push
make kubruntudev/push
```

Sources: [Makefile:28-35]()

## Additional Resources

- Running examples: `make examples/helloworld`, `make examples/simulator`, etc.
- Cleaning build artifacts: `make clean`
- Testing with specific versions: `make pypi_test/read VERSION=2021.8.18.5.26.53`

By following these guidelines, you'll help maintain the quality and consistency of the Kubric codebase while making your contribution process smoother.