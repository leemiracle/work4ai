<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/kubric · page 6 Examples and Tutorials · fetched 2026-11-24 -->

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

