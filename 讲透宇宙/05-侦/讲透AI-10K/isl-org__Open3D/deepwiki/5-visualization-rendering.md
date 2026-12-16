<!-- source: DeepWiki mcp.deepwiki.com · repo isl-org/Open3D · page 5 Visualization & Rendering · fetched 2026-11-19 -->

# Visualization & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/Open3DAddCompiledMaterials.cmake](cmake/Open3DAddCompiledMaterials.cmake)
- [cpp/open3d/visualization/CMakeLists.txt](cpp/open3d/visualization/CMakeLists.txt)
- [cpp/open3d/visualization/gui/Application.cpp](cpp/open3d/visualization/gui/Application.cpp)
- [cpp/open3d/visualization/gui/Application.h](cpp/open3d/visualization/gui/Application.h)
- [cpp/open3d/visualization/gui/CMakeLists.txt](cpp/open3d/visualization/gui/CMakeLists.txt)
- [cpp/open3d/visualization/gui/ImguiFilamentBridge.h](cpp/open3d/visualization/gui/ImguiFilamentBridge.h)
- [cpp/open3d/visualization/gui/Layout.cpp](cpp/open3d/visualization/gui/Layout.cpp)
- [cpp/open3d/visualization/gui/Layout.h](cpp/open3d/visualization/gui/Layout.h)
- [cpp/open3d/visualization/gui/Materials/defaultLit.mat](cpp/open3d/visualization/gui/Materials/defaultLit.mat)
- [cpp/open3d/visualization/gui/Materials/gaussianSplat.mat](cpp/open3d/visualization/gui/Materials/gaussianSplat.mat)
- [cpp/open3d/visualization/gui/Native.h](cpp/open3d/visualization/gui/Native.h)
- [cpp/open3d/visualization/gui/NativeMacOS.mm](cpp/open3d/visualization/gui/NativeMacOS.mm)
- [cpp/open3d/visualization/gui/SceneWidget.cpp](cpp/open3d/visualization/gui/SceneWidget.cpp)
- [cpp/open3d/visualization/gui/SceneWidget.h](cpp/open3d/visualization/gui/SceneWidget.h)
- [cpp/open3d/visualization/gui/Theme.h](cpp/open3d/visualization/gui/Theme.h)
- [cpp/open3d/visualization/gui/Window.cpp](cpp/open3d/visualization/gui/Window.cpp)
- [cpp/open3d/visualization/gui/Window.h](cpp/open3d/visualization/gui/Window.h)
- [cpp/open3d/visualization/rendering/Material.h](cpp/open3d/visualization/rendering/Material.h)
- [cpp/open3d/visualization/rendering/MaterialRecord.h](cpp/open3d/visualization/rendering/MaterialRecord.h)
- [cpp/open3d/visualization/rendering/Open3DScene.cpp](cpp/open3d/visualization/rendering/Open3DScene.cpp)
- [cpp/open3d/visualization/rendering/Open3DScene.h](cpp/open3d/visualization/rendering/Open3DScene.h)
- [cpp/open3d/visualization/rendering/Scene.h](cpp/open3d/visualization/rendering/Scene.h)
- [cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.cpp](cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.h](cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.h)
- [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp](cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.h](cpp/open3d/visualization/rendering/filament/FilamentResourceManager.h)
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp](cpp/open3d/visualization/rendering/filament/FilamentScene.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentScene.h](cpp/open3d/visualization/rendering/filament/FilamentScene.h)
- [cpp/open3d/visualization/rendering/filament/LineSetBuffers.cpp](cpp/open3d/visualization/rendering/filament/LineSetBuffers.cpp)
- [cpp/open3d/visualization/rendering/filament/PointCloudBuffers.cpp](cpp/open3d/visualization/rendering/filament/PointCloudBuffers.cpp)
- [cpp/open3d/visualization/rendering/filament/TriangleMeshBuffers.cpp](cpp/open3d/visualization/rendering/filament/TriangleMeshBuffers.cpp)
- [cpp/open3d/visualization/shader/glsl/ShCoeffsToColorFast.glsl](cpp/open3d/visualization/shader/glsl/ShCoeffsToColorFast.glsl)
- [cpp/open3d/visualization/visualizer/GuiSettingsModel.cpp](cpp/open3d/visualization/visualizer/GuiSettingsModel.cpp)
- [cpp/open3d/visualization/visualizer/GuiSettingsModel.h](cpp/open3d/visualization/visualizer/GuiSettingsModel.h)
- [cpp/open3d/visualization/visualizer/GuiSettingsView.cpp](cpp/open3d/visualization/visualizer/GuiSettingsView.cpp)
- [cpp/open3d/visualization/visualizer/GuiSettingsView.h](cpp/open3d/visualization/visualizer/GuiSettingsView.h)
- [cpp/open3d/visualization/visualizer/GuiVisualizer.cpp](cpp/open3d/visualization/visualizer/GuiVisualizer.cpp)
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp](cpp/open3d/visualization/visualizer/O3DVisualizer.cpp)
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h](cpp/open3d/visualization/visualizer/O3DVisualizer.h)
- [cpp/pybind/visualization/gui/gui.cpp](cpp/pybind/visualization/gui/gui.cpp)
- [cpp/pybind/visualization/o3dvisualizer.cpp](cpp/pybind/visualization/o3dvisualizer.cpp)
- [cpp/pybind/visualization/rendering/rendering.cpp](cpp/pybind/visualization/rendering/rendering.cpp)
- [python/open3d/visualization/draw.py](python/open3d/visualization/draw.py)

</details>



The Open3D visualization and rendering system provides a complete stack for displaying 3D geometry, managing interactive scenes, and producing high-quality rendered output. The system consists of three main layers: the GUI layer (covered in section 5.1), scene management with visualizer classes (section 5.2), and the Filament-based rendering pipeline (section 5.3).

## Architecture Overview

The visualization stack integrates multiple subsystems to transform user-provided geometry into interactive 3D visualizations:

```mermaid
graph TB
    subgraph "GUI Layer (Section 5.1)"
        Application["gui::Application"]
        Window["gui::Window"]
        SceneWidget["gui::SceneWidget"]
    end
    
    subgraph "Visualizer Layer (Section 5.2)"
        O3DVisualizer["O3DVisualizer"]
        Visualizer["Visualizer"]
        VisualizerWithKeyCallback["VisualizerWithKeyCallback"]
    end
    
    subgraph "Scene Management"
        Open3DScene["rendering::Open3DScene"]
        Scene["rendering::Scene"]
    end
    
    subgraph "Rendering Backend (Section 5.3)"
        FilamentScene["rendering::FilamentScene"]
        FilamentResourceManager["FilamentResourceManager"]
        FilamentEngine["FilamentEngine"]
        FilamentRenderer["FilamentRenderer"]
    end
    
    Application --> Window
    Window --> SceneWidget
    SceneWidget --> Open3DScene
    O3DVisualizer --> Window
    O3DVisualizer --> SceneWidget
    O3DVisualizer --> Open3DScene
    Visualizer -.legacy.-> Open3DScene
    Open3DScene --> Scene
    Scene --> FilamentScene
    FilamentScene --> FilamentResourceManager
    FilamentScene --> FilamentEngine
    FilamentRenderer --> FilamentEngine
```

**Three-Layer Architecture:**

The visualization system follows a three-layer design:

| Layer | Components | Purpose |
|-------|------------|---------|
| **GUI Layer** | `gui::Application`, `gui::Window`, `gui::SceneWidget` | Manages application lifecycle, window system integration, and UI widgets. Detailed in section 5.1. |
| **Visualizer Layer** | `O3DVisualizer`, `Visualizer`, `rendering::Open3DScene` | Provides high-level interfaces for adding geometry, controlling cameras, and managing scenes. Detailed in section 5.2. |
| **Rendering Backend** | `FilamentScene`, `FilamentResourceManager`, `FilamentEngine` | Implements physically-based rendering using Google's Filament engine. Detailed in section 5.3. |

Sources:
- [cpp/open3d/visualization/gui/Application.cpp:176-179](()): Application singleton
- [cpp/open3d/visualization/gui/Window.cpp:237-252](()): Window class
- [cpp/open3d/visualization/gui/SceneWidget.cpp:307-400](()): SceneWidget implementation
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp:89-110](()): O3DVisualizer class
- [cpp/open3d/visualization/rendering/Open3DScene.cpp:38-42](()): Open3DScene
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:149-158](()): FilamentScene

## Core Visualization Workflow

**Data Flow from Geometry to Display:**

```mermaid
graph LR
    UserCode["User Code"] --> GeometryInput["Geometry3D or<br/>t::geometry::Geometry"]
    GeometryInput --> AddGeometry["AddGeometry()"]
    AddGeometry --> MaterialRecord["MaterialRecord"]
    MaterialRecord --> Open3DScene
    Open3DScene --> Scene["rendering::Scene"]
    Scene --> FilamentScene
    FilamentScene --> GeometryBuffers["GeometryBuffersBuilder"]
    GeometryBuffers --> VertexBuffer["filament::VertexBuffer"]
    GeometryBuffers --> IndexBuffer["filament::IndexBuffer"]
    VertexBuffer --> FilamentEntity["filament::Entity"]
    IndexBuffer --> FilamentEntity
    FilamentEntity --> FilamentSceneObj["filament::Scene"]
    FilamentSceneObj --> FilamentView["filament::View"]
    FilamentView --> FilamentRenderer["filament::Renderer"]
    FilamentRenderer --> Display["Display"]
```

The visualization workflow proceeds through these stages:

1. **Geometry Input**: User provides `geometry::Geometry3D` (legacy) or `t::geometry::Geometry` (tensor-based)
2. **Material Assignment**: `MaterialRecord` specifies rendering properties (colors, textures, shaders)
3. **Scene Addition**: `Open3DScene::AddGeometry()` adds geometry to the scene
4. **Buffer Creation**: `GeometryBuffersBuilder` converts geometry to GPU buffers
5. **Entity Creation**: Filament entities are created with vertex/index buffers and materials
6. **Rendering**: Filament renders the scene to the display

Sources:
- [cpp/open3d/visualization/rendering/Open3DScene.cpp:77-120](()): AddGeometry workflow
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:307-367](()): Geometry addition to FilamentScene
- [cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.cpp:40-70](()): Buffer building
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:471-529](()): Entity creation

## Scene Management Components

**Key Classes for Scene Management:**

```mermaid
classDiagram
    class Open3DScene {
        +AddGeometry(name, geom, material)
        +RemoveGeometry(name)
        +ShowGeometry(name, show)
        +SetLighting(profile, sun_dir)
        +ShowSkybox(enable)
        +ShowAxes(enable)
        +SetBackground(color, image)
        +GetCamera() Camera*
        +GetView() View*
    }
    
    class Scene {
        <<interface>>
        +AddGeometry(name, geometry, material) bool
        +RemoveGeometry(name)
        +AddPointLight(...)
        +AddDirectionalLight(...)
        +SetBackground(...)
    }
    
    class O3DVisualizer {
        +AddGeometry(name, geom, material, group, time)
        +AddAction(name, callback)
        +SetShader(shader)
        +SetPointSize(size)
        +EnableBasicMode(enable)
        +SetCurrentTime(t)
    }
    
    Open3DScene --> Scene
    O3DVisualizer --> Open3DScene
```

**`Open3DScene`** is the primary high-level interface for scene management. It wraps the lower-level `Scene` interface and provides convenient methods for common operations.

**`O3DVisualizer`** extends `gui::Window` and combines `Open3DScene` with a complete UI for visualization controls. It manages groups of geometry, time-based animations, and provides a settings panel.

For detailed information on these classes and the visualizer hierarchy, see section 5.2.

Sources:
- [cpp/open3d/visualization/rendering/Open3DScene.h:38-85](()): Open3DScene interface
- [cpp/open3d/visualization/rendering/Scene.h:42-90](()): Scene interface
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h:38-160](()): O3DVisualizer class

## Rendering and Materials

The rendering system transforms geometry into visual output using Google's Filament engine. The process involves:

1. **Geometry Buffer Creation**: Converting geometry to GPU-friendly vertex and index buffers
2. **Material Application**: Assigning physically-based materials with shaders and properties  
3. **Scene Assembly**: Creating Filament entities and adding them to the scene
4. **Rendering**: Filament renders frames using OpenGL, Vulkan, or Metal backends

**Common Material Shaders:**

| Shader | Purpose | Key Properties |
|--------|---------|----------------|
| `defaultLit` | PBR with lighting | `base_color`, `base_roughness`, `base_metallic` |
| `defaultUnlit` | No lighting | `base_color` |
| `normals` | Show surface normals | None |
| `depth` | Show depth buffer | None |
| `gaussianSplat` | Point-based rendering | None |
| `unlitLine` | Line rendering | `line_width` |

Example material setup:
```cpp
rendering::MaterialRecord material;
material.shader = "defaultLit";
material.base_color = Eigen::Vector4f(1.0, 0.5, 0.2, 1.0);
material.base_roughness = 0.5f;
material.base_metallic = 0.0f;
```

The rendering pipeline, materials system, resource management, and Filament integration are covered in detail in section 5.3.

Sources:
- [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp:318-360](()): Default materials
- [cpp/open3d/visualization/rendering/MaterialRecord.h:24-80](()): Material properties
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:471-529](()): Entity creation

## High-Level API: `draw()`

Open3D provides a simplified high-level API for visualization through the `draw()` function in Python:

```python
import open3d as o3d

# Load a mesh
mesh = o3d.io.read_triangle_mesh("model.obj")

# Visualize with default settings
o3d.visualization.draw([{
    "name": "mesh",
    "geometry": mesh,
    "material": None,  # Uses default material
    "group": "",       # No group
    "time": 0          # No animation time
}])

# Or with simplified syntax
o3d.visualization.draw(mesh)

# Advanced usage with camera control and lighting
o3d.visualization.draw(
    [mesh],
    title="Custom Visualization",
    width=1024,
    height=768,
    lookat=[0, 0, 0],  # Look at origin
    eye=[0, 0, 5],     # Camera position
    up=[0, 1, 0],      # Up direction
    field_of_view=60.0,
    bg_color=(0.1, 0.1, 0.1, 1.0),
    ibl="default",     # Image-based lighting
    show_skybox=True,
    show_ui=True,
    point_size=2,
    line_width=1
)
```

The `draw()` function creates an `O3DVisualizer` window, adds the geometry, and runs the application event loop. It provides numerous parameters for customizing the visualization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `geometry` | List[Geometry] or List[Dict] | 3D data to display |
| `title` | str | Window title |
| `width`, `height` | int | Viewport dimensions |
| `lookat`, `eye`, `up` | List[float] | Camera positioning |
| `field_of_view` | float | Camera field of view in degrees |
| `bg_color` | Tuple[float] | Background color (RGBA) |
| `ibl` | str | Image-based lighting environment |
| `show_skybox` | bool | Whether to show the skybox |
| `show_ui` | bool | Whether to show the UI controls |
| `point_size` | int | Size of points in point clouds |
| `line_width` | int | Width of lines in line sets |
| `animation_time_step` | float | Time between animation frames |
| `on_init`, `on_animation_frame` | Callable | Callbacks for initialization and animation |

Sources:
- [python/open3d/visualization/draw.py:12-38](()): Draw function signature
- [python/open3d/visualization/draw.py:39-63](()): Draw function documentation

## Camera Controls and Interaction

The `gui::SceneWidget` provides multiple interaction modes through the `Controls` enumeration:

**Camera Control Modes:**

| Mode | Description | Mouse Controls |
|------|-------------|----------------|
| `ROTATE_CAMERA` | Arcball rotation | Left-drag: rotate, Right-drag: pan, Wheel: zoom |
| `ROTATE_CAMERA_SPHERE` | Constrained arcball | Same as ROTATE_CAMERA but prevents tilting |
| `FLY` | First-person navigation | WASD keys move, mouse rotates view |
| `ROTATE_SUN` | Adjust directional light | Left-drag: rotate light direction |
| `ROTATE_IBL` | Adjust environment lighting | Left-drag: rotate IBL orientation |
| `ROTATE_MODEL` | Rotate geometry | Left-drag: rotate model, camera stays fixed |
| `PICK_POINTS` | Point selection | Click: select point, Ctrl+Alt+Click: polygon select |

The mouse interactors delegate to logic classes:
- `CameraInteractorLogic`: Handles camera transformations
- `CameraSphereInteractorLogic`: Constrained camera movement
- `LightDirectionInteractorLogic`: Adjusts light direction
- `IBLRotationInteractorLogic`: Rotates environment map
- `ModelInteractorLogic`: Transforms geometry
- `PickPointsInteractor`: Point/region selection

For detailed information on GUI widgets, event handling, and the application lifecycle, see section 5.1.

Sources:
- [cpp/open3d/visualization/gui/SceneWidget.h:49-70](()): Controls enumeration
- [cpp/open3d/visualization/gui/SceneWidget.cpp:45-152](()): Mouse interactor implementations
- [cpp/open3d/visualization/rendering/CameraInteractorLogic.h:20-50](()): Camera logic interface

## Common Usage Patterns

### Adding Geometry to a Scene

```cpp
// Create a material
rendering::MaterialRecord material;
material.shader = "defaultLit";
material.base_color = Eigen::Vector4f(1.0, 0.0, 0.0, 1.0);  // Red color
material.base_roughness = 0.5f;
material.base_metallic = 0.0f;
material.base_reflectance = 0.5f;

// Add geometry to scene
open3d_scene->AddGeometry("point_cloud", point_cloud, material);

// Add geometry with custom point size
material.point_size = 5.0f;
open3d_scene->AddGeometry("large_points", point_cloud, material);

// Add line set with custom width
material.shader = "unlitLine";
material.line_width = 3.0f;
open3d_scene->AddGeometry("thick_lines", line_set, material);
```

### Camera Control

```cpp
// Set up camera with view parameters
open3d_scene->SetupCamera(60.0,  // Field of view in degrees
                         center,  // Look-at point
                         eye,     // Camera position
                         up);     // Up direction

// Or directly control camera properties
auto camera = scene->GetCamera();
camera->SetProjection(60.0, aspect_ratio, near_plane, far_plane,
                     Camera::FovType::Vertical);
camera->LookAt(center, eye, up);

// Set up camera from intrinsic matrix
camera->SetProjection(intrinsic_matrix, near_plane, far_plane, 
                     image_width, image_height);
```

### Lighting Setup

```cpp
// Set up lighting with a profile
open3d_scene->SetLighting(Open3DScene::LightingProfile::SOFT_SHADOWS,
                         Eigen::Vector3f(0.577, -0.577, -0.577));  // Sun direction

// Add custom lights
scene->AddPointLight("point_light", 
                    Eigen::Vector3f(1.0, 1.0, 1.0),  // Color
                    Eigen::Vector3f(0.0, 0.0, 2.0),  // Position
                    100.0,  // Intensity
                    10.0,   // Falloff
                    true);  // Cast shadows

// Add directional light (sun)
scene->AddDirectionalLight("sun", 
                          Eigen::Vector3f(1.0, 1.0, 1.0),  // Color
                          Eigen::Vector3f(0.577, -0.577, -0.577),  // Direction
                          100000.0,  // Intensity
                          true);  // Cast shadows

// Set up image-based lighting
scene->SetIndirectLight("default.hdr");  // Uses default HDR environment map
scene->SetIndirectLightIntensity(10000.0);
```

### Offscreen Rendering

```cpp
// Create an offscreen renderer
auto renderer = std::make_shared<rendering::OffscreenRenderer>(
        width, height, resource_path);

// Get the scene and set up camera
auto scene = renderer->GetScene();
scene->SetupCamera(60.0, center, eye, up);

// Add geometry
scene->AddGeometry("mesh", mesh, material);

// Render to image
std::shared_ptr<geometry::Image> image = renderer->RenderToImage();
std::shared_ptr<geometry::Image> depth = renderer->RenderToDepthImage();
```

Sources:
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp:95-150](()): Example usage
- [cpp/open3d/visualization/rendering/Open3DScene.cpp:65-85](()): Scene setup
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:134-150](()): Light setup
- [cpp/pybind/visualization/rendering/rendering.cpp:30-64](()): Offscreen rendering

## Conclusion

The Open3D visualization and rendering system provides a comprehensive framework for interactive 3D visualization. By combining a flexible GUI system with a powerful physically-based rendering engine, it enables applications ranging from simple geometry viewing to complex interactive visualization tools.

Sources: 
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h:38-89](()): Core visualization capabilities
- [cpp/open3d/visualization/rendering/Open3DScene.cpp:1-50](()): Scene management overview

---

