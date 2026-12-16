<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/kubric · page 4 Dataset Generation · fetched 2026-11-24 -->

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

