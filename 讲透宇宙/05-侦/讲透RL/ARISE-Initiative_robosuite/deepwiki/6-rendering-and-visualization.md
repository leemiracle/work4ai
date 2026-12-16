<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robosuite · page 6 Rendering and Visualization · fetched 2026-11-13 -->

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/modules/renderers.md](docs/modules/renderers.md)
- [robosuite/scripts/render_dataset_with_omniverse.py](robosuite/scripts/render_dataset_with_omniverse.py)
- [robosuite/utils/usd/camera.py](robosuite/utils/usd/camera.py)
- [robosuite/utils/usd/demo.py](robosuite/utils/usd/demo.py)
- [robosuite/utils/usd/exporter.py](robosuite/utils/usd/exporter.py)
- [robosuite/utils/usd/lights.py](robosuite/utils/usd/lights.py)
- [robosuite/utils/usd/objects.py](robosuite/utils/usd/objects.py)
- [robosuite/utils/usd/shapes.py](robosuite/utils/usd/shapes.py)
- [robosuite/utils/usd/utils.py](robosuite/utils/usd/utils.py)

</details>



This document covers the rendering and visualization systems in robosuite, from basic MuJoCo rendering capabilities to photorealistic USD export for external rendering engines. The system provides multiple rendering backends optimized for different use cases, from real-time interaction to high-quality data generation.

## Rendering System Architecture

The robosuite rendering system consists of three main components: standard MuJoCo rendering, USD export capabilities, and observable/sensor data processing.

```mermaid
graph TB
    subgraph "MuJoCo Rendering"
        MjRC["MjRenderContext"]
        MjRCOff["MjRenderContextOffscreen"]
        SCENE["MjvScene"]
        CAM["MjvCamera"]
    end
    
    subgraph "USD Export System"
        USDEXP["USDExporter"]
        USDOBJ["USDObject"]
        USDMESH["USDMesh"]
        USDLIGHT["USDSphereLight"]
        USDCAM["USDCamera"]
    end
    
    subgraph "Rendering Backends"
        MUJOCO["MuJoCo OpenGL"]
        ISAAC["Isaac Sim"]
        RAYTRACING["RayTracedLighting"]
        PATHTRACING["PathTracing"]
    end
    
    MjRC --> MUJOCO
    MjRCOff --> MUJOCO
    USDEXP --> ISAAC
    ISAAC --> RAYTRACING
    ISAAC --> PATHTRACING
    
    USDEXP --> USDOBJ
    USDOBJ --> USDMESH
    USDEXP --> USDLIGHT
    USDEXP --> USDCAM
```

Sources:
- [docs/modules/renderers.md:1-75]()
- [robosuite/utils/usd/exporter.py:51-124]()
- [robosuite/scripts/render_dataset_with_omniverse.py:1-104]()

## Standard Rendering

The standard rendering system in robosuite is built on MuJoCo's OpenGL-based renderer, providing efficient real-time visualization and image capture capabilities.

### MuJoCo Rendering Architecture

The core MuJoCo rendering functionality is encapsulated in the `MjRenderContext` classes, which manage the OpenGL context and rendering pipeline.

```mermaid
classDiagram
    class MjRenderContext {
        +scene: MjvScene
        +cam: MjvCamera  
        +vopt: MjvOption
        +con: MjrContext
        +gl_ctx: GLContext
        +render(width, height, camera_id, segmentation)
        +read_pixels(width, height, depth, segmentation)
        +update_offscreen_size(width, height)
    }
    
    class MjRenderContextOffscreen {
        +device_id: int
        +max_width: int
        +max_height: int
        +__init__(sim, device_id, max_width, max_height)
    }
    
    class MjvScene {
        +ngeom: int
        +geoms: MjvGeom[]
        +nlight: int
        +lights: MjvLight[]
        +camera: MjvGLCamera[]
    }
    
    MjRenderContext <|-- MjRenderContextOffscreen
    MjRenderContext --> MjvScene
```

Key rendering components:
- **MjRenderContext**: Base rendering context managing OpenGL state
- **MjRenderContextOffscreen**: Specialized for headless rendering
- **MjvScene**: Scene representation containing geometry, lights, and cameras
- **MjvCamera**: Camera configuration for viewpoint control

Sources:
- [robosuite/utils/binding_utils.py:47-215]()
- [docs/modules/renderers.md:16-21]()

### Camera System and Vision Modalities

The MuJoCo renderer supports multiple vision modalities through the camera system:

```mermaid
flowchart TB
    subgraph "Camera Configuration"
        CAMID["camera_id"]
        WIDTH["width"]
        HEIGHT["height"]
        SEGTYPE["segmentation_type"]
    end
    
    subgraph "MjRenderContext.render()"
        RENDER["render()"]
        READPIX["read_pixels()"]
    end
    
    subgraph "Vision Modalities"
        RGB["RGB: [0,255] uint8"]
        DEPTH["Depth: [0,1] float32"]
        SEG["Segmentation: int32 IDs"]
    end
    
    CAMID --> RENDER
    WIDTH --> RENDER
    HEIGHT --> RENDER
    SEGTYPE --> RENDER
    
    RENDER --> READPIX
    READPIX --> RGB
    READPIX --> DEPTH
    READPIX --> SEG
    
    SEG --> GEOM["Geom-based"]
    SEG --> INSTANCE["Instance-based"]
    SEG --> CLASS["Class-based"]
```

Supported vision modalities:
- **RGB**: 3-channel color images with pixel values in `[0, 255]`
- **Depth**: Single-channel depth maps with normalized values in `[0, 1]`  
- **Segmentation**: Integer ID maps supporting geom, instance, or class-based segmentation

Sources:
- [docs/modules/renderers.md:5-10]()
- [robosuite/utils/binding_utils.py:165-189]()

### Rendering Performance

The MuJoCo renderer provides real-time performance suitable for interactive applications:

| Renderer       | Estimated FPS |
|----------------|---------------|
| MuJoCo OpenGL  | 3500          |
| Ray Tracing    | 58            |
| Path Tracing   | 2.8           |

Sources:
- [docs/modules/renderers.md:68-74]()

## USD Export and Photorealistic Rendering

The USD export system enables high-quality photorealistic rendering by converting MuJoCo scenes to Universal Scene Description format for use with NVIDIA Isaac Sim.

### USDExporter System

The `USDExporter` class provides the core functionality for converting MuJoCo simulations to USD format:

```mermaid
classDiagram
    class USDExporter {
        +model: MjModel
        +max_geom: int
        +output_directory_name: str
        +light_intensity: int
        +framerate: int
        +shareable: bool
        +online: bool
        +camera_names: List[str]
        +stage: Usd.Stage
        +scene: MjvScene
        +geom_refs: Dict
        +usd_lights: List
        +usd_cameras: Dict
        +update_scene(data, camera, scene_option)
        +_update_geoms()
        +_update_lights()  
        +_update_cameras()
        +_load_geom(geom)
        +save_scene(filetype)
        +add_light(pos, intensity, color, light_type)
        +add_camera(pos, rotation_xyz)
    }
    
    class USDObject {
        <<abstract>>
        +stage: Usd.Stage
        +model: MjModel
        +geom: MjvGeom
        +obj_name: str
        +rgba: ndarray
        +texture_file: str
        +xform_path: str
        +usd_xform: UsdGeom.Xform
        +transform_op: UsdGeom.XformOp
        +scale_op: UsdGeom.XformOp
        +update(pos, mat, visible, frame, scale)
        +_get_uv_geometry()
        +_get_mesh_geometry()
        +attach_image_material(usd_mesh)
        +attach_solid_material(usd_mesh)
    }
    
    class USDMesh {
        +dataid: int
        +usd_mesh: UsdGeom.Mesh
        +usd_prim: Usd.Prim
        +_get_mesh_geometry()
        +_get_uv_geometry()
    }
    
    class USDPrimitiveMesh {
        +mesh_config: Dict
        +prim_mesh: TriangleMesh
        +generate_primitive_mesh()
    }
    
    class USDTendon {
        +tendon_parts: Dict
        +usd_refs: Dict
        +generate_primitive_mesh()
    }
    
    USDObject <|-- USDMesh
    USDObject <|-- USDPrimitiveMesh  
    USDObject <|-- USDTendon
    USDExporter --> USDObject
```

The `USDExporter` manages:
- **Scene conversion**: Converting MuJoCo `MjvScene` to USD `Stage`
- **Geometry export**: Handling meshes, primitives, and tendon visualization
- **Animation**: Creating keyframe animations for object motion
- **Asset management**: Texture and material export with relative/absolute paths

Sources:
- [robosuite/utils/usd/exporter.py:51-541]()
- [robosuite/utils/usd/objects.py:32-187]()

### USD Object Hierarchy

The USD export system handles different types of scene objects:

```mermaid
flowchart TB
    subgraph "MuJoCo Scene Objects"
        MJGEOM["MjvGeom (meshes)"]
        MJLIGHT["MjvLight (lighting)"] 
        MJCAM["MjvCamera (cameras)"]
        MJTENDON["Tendons"]
    end
    
    subgraph "USD Object Types"
        USDMESH["USDMesh"]
        USDPRIM["USDPrimitiveMesh"]
        USDTENDON["USDTendon"]
        USDLIGHT["USDSphereLight<br/>USDDomeLight<br/>USDRectLight<br/>USDCylinderLight"]
        USDCAMERA["USDCamera"]
    end
    
    subgraph "USD Stage Elements"
        STAGE["Usd.Stage"]
        XFORM["UsdGeom.Xform"]
        MESH["UsdGeom.Mesh"]
        MATERIAL["UsdShade.Material"]
        LIGHT["UsdLux.Light"]
        CAMERA["UsdGeom.Camera"]
    end
    
    MJGEOM --> USDMESH
    MJGEOM --> USDPRIM
    MJTENDON --> USDTENDON
    MJLIGHT --> USDLIGHT
    MJCAM --> USDCAMERA
    
    USDMESH --> XFORM
    USDPRIM --> XFORM
    USDTENDON --> XFORM
    XFORM --> MESH
    MESH --> MATERIAL
    USDLIGHT --> LIGHT
    USDCAMERA --> CAMERA
    
    STAGE --> XFORM
    STAGE --> LIGHT  
    STAGE --> CAMERA
```

Sources:
- [robosuite/utils/usd/objects.py:188-362]()
- [robosuite/utils/usd/lights.py:26-136]()
- [robosuite/utils/usd/camera.py:26-52]()

### Isaac Sim Integration

The `render_dataset_with_omniverse.py` script provides integration with Isaac Sim for photorealistic rendering:

```mermaid
flowchart TB
    subgraph "Dataset Processing"
        HDF5["HDF5 Dataset"]
        ENVMETA["get_env_metadata_from_dataset()"]
        ROBOSUITE_ENV["RobosuiteEnvInterface"]
    end
    
    subgraph "USD Generation"
        USDEXP["USDExporter"]
        USDSTAGE["USD Stage"]
        GEOMUPDATE["update_scene()"]
    end
    
    subgraph "Isaac Sim Rendering"
        DATAGENERATOR["DataGenerator"]
        RENDERPRODUCTS["rep.create.render_product()"]
        WRITER["RobosuiteWriter"]
        ANNOTATORS["Annotators"]
    end
    
    subgraph "Output Modalities"
        RGB_OUT["RGB Images"]
        NORMALS["Normal Maps"] 
        SEMANTIC["Semantic Segmentation"]
        VIDEO["MP4 Videos"]
    end
    
    HDF5 --> ENVMETA
    ENVMETA --> ROBOSUITE_ENV
    ROBOSUITE_ENV --> USDEXP
    USDEXP --> USDSTAGE
    USDSTAGE --> GEOMUPDATE
    
    USDSTAGE --> DATAGENERATOR
    DATAGENERATOR --> RENDERPRODUCTS
    RENDERPRODUCTS --> WRITER
    WRITER --> ANNOTATORS
    
    ANNOTATORS --> RGB_OUT
    ANNOTATORS --> NORMALS
    ANNOTATORS --> SEMANTIC
    RGB_OUT --> VIDEO
```

Key classes in the Isaac Sim integration:
- **RobosuiteEnvInterface**: Manages robosuite environment loading and state management
- **DataGenerator**: Orchestrates the rendering pipeline using Isaac Sim's replicator
- **RobosuiteWriter**: Custom writer for handling multiple rendering modalities

Rendering modes available:
- **RayTracedLighting**: Real-time ray tracing (~58 FPS)
- **PathTracing**: High-quality path tracing (~2.8 FPS)

Sources:
- [robosuite/scripts/render_dataset_with_omniverse.py:262-400]()
- [robosuite/scripts/render_dataset_with_omniverse.py:405-474]()
- [robosuite/scripts/render_dataset_with_omniverse.py:483-684]()

## Observables and Sensors

The observables system in robosuite provides structured access to sensor data from cameras and other sensors, with support for data processing, corruption, and filtering.

### Camera Observables

Camera-based observables provide the primary visual sensor data in robosuite environments:

```mermaid
flowchart TB
    subgraph "Camera Configuration"
        CAMNAMES["camera_names: List[str]"]
        CAMOBS["use_camera_obs: bool"]
        CAMDEPTHS["camera_depths: bool"]
        CAMSEGS["camera_segmentations: List[str]"]
        CAMHEIGHTS["camera_heights: int"]
        CAMWIDTHS["camera_widths: int"]
    end
    
    subgraph "Observable Generation"
        RENDER["MjRenderContext.render()"]
        READPIX["read_pixels()"]
        OBSKEYS["Observable Keys"]
    end
    
    subgraph "Vision Modalities"
        RGB["'{camera}_image'<br/>RGB uint8[H,W,3]"]
        DEPTH["'{camera}_depth'<br/>float32[H,W,1]"]
        SEG["'{camera}_segmentation'<br/>int32[H,W,1]"]
    end
    
    CAMNAMES --> RENDER
    CAMOBS --> RENDER
    CAMDEPTHS --> RENDER
    CAMSEGS --> RENDER
    CAMHEIGHTS --> RENDER
    CAMWIDTHS --> RENDER
    
    RENDER --> READPIX
    READPIX --> OBSKEYS
    
    OBSKEYS --> RGB
    OBSKEYS --> DEPTH  
    OBSKEYS --> SEG
```

Camera observables are generated with standardized naming:
- **RGB images**: `{camera_name}_image` with shape `[height, width, 3]` and dtype `uint8`
- **Depth maps**: `{camera_name}_depth` with shape `[height, width, 1]` and dtype `float32`
- **Segmentation**: `{camera_name}_segmentation` with shape `[height, width, 1]` and dtype `int32`

Sources:
- [docs/modules/renderers.md:5-10]()

### Segmentation Types

The segmentation observable supports multiple segmentation modes:

| Segmentation Type | Description | Use Case |
|-------------------|-------------|----------|
| `"instance"` | Each object instance gets unique ID | Object detection, tracking |
| `"class"` | Objects of same class share ID | Semantic segmentation |
| `"geom"` | Each geometry element gets unique ID | Fine-grained part segmentation |

```mermaid
flowchart LR
    subgraph "Segmentation Pipeline"
        GEOMID["geom.objid"]
        CLASSMAP["env.model._geom_ids_to_classes"]
        SEGTYPE["segmentation_type"]
    end
    
    subgraph "Segmentation Output"
        INSTID["Instance IDs"]
        CLASSID["Class IDs"] 
        GEOMIDS["Geometry IDs"]
    end
    
    GEOMID --> INSTID
    GEOMID --> CLASSMAP
    CLASSMAP --> CLASSID
    GEOMID --> GEOMIDS
    
    SEGTYPE --> INSTID
    SEGTYPE --> CLASSID
    SEGTYPE --> GEOMIDS
```

For Isaac Sim rendering, semantic information is attached to USD primitives:

```python
# Semantic segmentation setup in Isaac Sim
if args.semantic_segmentation:
    for geom in exp.scene.geoms:
        geom_id = geom.objid
        geom_name = exp._get_geom_name(geom)
        if geom_id in self.env.model._geom_ids_to_classes:
            semantic_value = self.env.model._geom_ids_to_classes[geom_id]
            prim = exp.geom_refs[geom_name].usd_prim
            instance_name = f"class_{semantic_value}"
            sem = Semantics.SemanticsAPI.Apply(prim, instance_name)
```

Sources:
- [robosuite/scripts/render_dataset_with_omniverse.py:369-384]()

### Observable Data Processing

The rendering system provides various modalities for Isaac Sim that include data processing and normalization:

```mermaid
flowchart TB
    subgraph "Isaac Sim Annotators"
        RGBANN["rep.AnnotatorRegistry.get_annotator('rgb')"]
        NORMALANN["rep.AnnotatorRegistry.get_annotator('normals')"]
        SEGANN["rep.AnnotatorRegistry.get_annotator('semantic_segmentation')"]
    end
    
    subgraph "Data Processing"
        NORMALPROC["Normal Processing<br/>normals_normalized = normals / clip(norm_lengths, 1e-8, None)<br/>img = ((normals_normalized + 1) / 2 * 255).astype(uint8)"]
        RGBPROC["RGB Processing<br/>Direct uint8 output"]
        SEGPROC["Segmentation Processing<br/>Colorized output"]
    end
    
    subgraph "Output Files"
        RGBFILES["rgb_{frame_id}.png"]
        NORMALFILES["normals_{frame_id}.png"] 
        SEGFILES["semantic_segmentation_{frame_id}.png"]
    end
    
    RGBANN --> RGBPROC
    NORMALANN --> NORMALPROC
    SEGANN --> SEGPROC
    
    RGBPROC --> RGBFILES
    NORMALPROC --> NORMALFILES
    SEGPROC --> SEGFILES
```

The `RobosuiteWriter` class handles the processing pipeline:
- **RGB**: Direct passthrough of annotator data
- **Normals**: Normalization and conversion to uint8 range `[0, 255]`
- **Segmentation**: Colorized segmentation maps for visualization

Sources:
- [robosuite/scripts/render_dataset_with_omniverse.py:429-470]()

## Object Visualization Control

Robosuite provides fine-grained control over how objects are visualized through the MuJoCo XML format and object classes.

### Object Geom Groups

Object visualization is controlled through geom groups:

```mermaid
flowchart TB
    A["MujocoObject"]
    A --> B["obj_type = collision"]
    A --> C["obj_type = visual"]
    A --> D["obj_type = all"]
    
    B --> E["Physics only\nGroup 0"]
    C --> F["Visualization only\nGroup 1"]
    D --> G["Physics + Visualization\nGroups 0 and 1"]
    
    H["duplicate_collision_geoms"]
    H --> I["TRUE: Create visual copy\nof each collision geom"]
    H --> J["FALSE: No duplication"]
```

Source:
- [robosuite/models/objects/objects.py:22-28]()
- [robosuite/models/objects/objects.py:31-102]()

### Composite Objects

Robosuite allows creating complex visual objects by composing primitive shapes:

```mermaid
flowchart TB
    A["CompositeObject"]
    A --> B["geom_types"]
    A --> C["geom_locations"]
    A --> D["geom_sizes"]
    A --> E["geom_rgbas"]
    A --> F["geom_materials"]
    
    G["MujocoGeneratedObject"]
    G --> A
    G --> H["CompositeBodyObject"]
    
    I["Examples"]
    I --> J["HammerObject"]
    I --> K["PotWithHandlesObject"]
    I --> L["HingedBoxObject"]
```

Source:
- [robosuite/models/objects/generated_objects.py:19-290]()
- [robosuite/models/objects/generated_objects.py:293-772]()
- [robosuite/models/objects/composite/pot_with_handles.py:8-349]()

## Using the Rendering System

### Standard MuJoCo Rendering

To use the default MuJoCo renderer for visualization:

1. Create an environment with appropriate rendering flags:
   ```python
   env = suite.make(
       "Lift",
       robots="Panda",
       has_renderer=True,  # Enable on-screen rendering
       has_offscreen_renderer=False,
       use_camera_obs=False,
   )
   ```

2. Call the render method in your loop:
   ```python
   for i in range(1000):
       action = ...
       obs, reward, done, info = env.step(action)
       env.render()
   ```

### Offscreen Rendering for Observations

To collect visual observations:

1. Create an environment with appropriate rendering flags:
   ```python
   env = suite.make(
       "Lift",
       robots="Panda",
       has_renderer=False,
       has_offscreen_renderer=True,
       use_camera_obs=True,
       camera_names=["frontview", "agentview"],
       camera_depths=True,  # Enable depth observations
       camera_segmentations=["instance"],  # Enable segmentation
   )
   ```

2. Observations will include image data:
   ```python
   obs, reward, done, info = env.step(action)
   rgb_frontview = obs["frontview_image"]
   depth_frontview = obs["frontview_depth"]
   segmentation_frontview = obs["frontview_segmentation"]
   ```

### Photorealistic Rendering with USD Export

To render a dataset with high-quality Isaac Sim rendering:

```bash
python robosuite/scripts/render_dataset_with_omniverse.py \
  --dataset path/to/dataset.hdf5 \
  --ds_format robosuite \
  --episode 0 \
  --camera agentview frontview \
  --width 1920 --height 1080 \
  --renderer RayTracedLighting \
  --save_video \
  --rgb --normals
```

Sources:
- [docs/modules/renderers.md:60-64]()
- [robosuite/scripts/render_dataset_with_omniverse.py:37-92]()

## Advanced Features

### Scene Modification and Visualization

Robosuite allows for programmatic modification of objects and their visual properties:

```python
# Changing object visibility
env.sim.model.geom_rgba[geom_id, 3] = 0.0  # Make transparent

# Changing object color
env.sim.model.geom_rgba[geom_id, :3] = [1.0, 0.0, 0.0]  # Red

# Adding visualization markers
env.visualize_grip_site = True  # Show robot grip sites
```

### Custom Camera Angles

You can define and use custom camera angles when rendering:

```python
env.viewer.set_camera(camera_id=0)  # Use a predefined camera
env.viewer.set_camera(distance=2.0, azimuth=45, elevation=-30)  # Custom angle
```

Source:
- [robosuite/utils/binding_utils.py:98-125]()

### Scene Inspection

For debugging purposes, robosuite provides a script to browse MJCF models:

```bash
python robosuite/scripts/browse_mjcf_model.py --filepath path/to/model.xml
```

This opens a viewer to inspect the model visually.

Source:
- [robosuite/scripts/browse_mjcf_model.py:1-68]()

## Conclusion

The rendering and visualization system in robosuite provides flexible options for different use cases, from fast real-time rendering for interactive applications to high-quality photorealistic rendering for generating training data. The modular design allows users to choose the appropriate rendering method based on their specific requirements.

---

