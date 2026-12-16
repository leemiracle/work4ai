<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco · extra page Filament Renderer Backend · fetched 2026-11-19 -->

# Filament Renderer Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/programming/rendering.rst](doc/programming/rendering.rst)
- [include/mujoco/mjrfilament.h](include/mujoco/mjrfilament.h)
- [python/mujoco/studio/native_viewer.py](python/mujoco/studio/native_viewer.py)
- [python/mujoco/studio/viewer_protocol.py](python/mujoco/studio/viewer_protocol.py)
- [sample/render.cc](sample/render.cc)
- [src/experimental/filament/CMakeLists.txt](src/experimental/filament/CMakeLists.txt)
- [src/experimental/filament/compat/scene_bridge.cc](src/experimental/filament/compat/scene_bridge.cc)
- [src/experimental/filament/compat/scene_bridge.h](src/experimental/filament/compat/scene_bridge.h)
- [src/experimental/filament/compat/scene_geom_util.cc](src/experimental/filament/compat/scene_geom_util.cc)
- [src/experimental/filament/compat/scene_geom_util.h](src/experimental/filament/compat/scene_geom_util.h)
- [src/experimental/filament/compat/scene_objects.cc](src/experimental/filament/compat/scene_objects.cc)
- [src/experimental/filament/compat/scene_objects.h](src/experimental/filament/compat/scene_objects.h)
- [src/experimental/filament/mjr_compat.cc](src/experimental/filament/mjr_compat.cc)
- [src/render/filament/CMakeLists.txt](src/render/filament/CMakeLists.txt)
- [src/render/filament/assets/decor.mat](src/render/filament/assets/decor.mat)
- [src/render/filament/assets/decor_fade.mat](src/render/filament/assets/decor_fade.mat)
- [src/render/filament/assets/pbr_packed_transparent.mat](src/render/filament/assets/pbr_packed_transparent.mat)
- [src/render/filament/assets/pbr_transparent.mat](src/render/filament/assets/pbr_transparent.mat)
- [src/render/filament/core/builtins.cc](src/render/filament/core/builtins.cc)
- [src/render/filament/core/color_grading_options.h](src/render/filament/core/color_grading_options.h)
- [src/render/filament/core/filament_context.cc](src/render/filament/core/filament_context.cc)
- [src/render/filament/core/filament_context.h](src/render/filament/core/filament_context.h)
- [src/render/filament/core/imgui_editor.cc](src/render/filament/core/imgui_editor.cc)
- [src/render/filament/core/light.cc](src/render/filament/core/light.cc)
- [src/render/filament/core/light.h](src/render/filament/core/light.h)
- [src/render/filament/core/material_manager.cc](src/render/filament/core/material_manager.cc)
- [src/render/filament/core/material_manager.h](src/render/filament/core/material_manager.h)
- [src/render/filament/core/mesh.cc](src/render/filament/core/mesh.cc)
- [src/render/filament/core/mesh.h](src/render/filament/core/mesh.h)
- [src/render/filament/core/object_manager.cc](src/render/filament/core/object_manager.cc)
- [src/render/filament/core/object_manager.h](src/render/filament/core/object_manager.h)
- [src/render/filament/core/renderable.cc](src/render/filament/core/renderable.cc)
- [src/render/filament/core/renderable.h](src/render/filament/core/renderable.h)
- [src/render/filament/core/scene_view.cc](src/render/filament/core/scene_view.cc)
- [src/render/filament/core/scene_view.h](src/render/filament/core/scene_view.h)
- [src/render/filament/mjrfilament.cc](src/render/filament/mjrfilament.cc)
- [src/render/filament/support/filament_util.cc](src/render/filament/support/filament_util.cc)
- [src/render/filament/support/filament_util.h](src/render/filament/support/filament_util.h)
- [src/render/filament/support/imgui_bridge.cc](src/render/filament/support/imgui_bridge.cc)
- [src/render/filament/support/imgui_bridge.h](src/render/filament/support/imgui_bridge.h)
- [src/render/filament/support/mjrf_ptr.h](src/render/filament/support/mjrf_ptr.h)
- [src/render/filament/support/model_lights.cc](src/render/filament/support/model_lights.cc)
- [src/render/filament/support/model_lights.h](src/render/filament/support/model_lights.h)
- [src/render/filament/support/model_renderables.cc](src/render/filament/support/model_renderables.cc)
- [src/render/filament/support/model_renderables.h](src/render/filament/support/model_renderables.h)
- [src/render/filament/support/model_resources.cc](src/render/filament/support/model_resources.cc)
- [src/render/filament/support/model_resources.h](src/render/filament/support/model_resources.h)
- [src/render/filament/support/renderer.cc](src/render/filament/support/renderer.cc)
- [src/render/filament/support/renderer.h](src/render/filament/support/renderer.h)
- [test/render/model_resources_test.cc](test/render/model_resources_test.cc)
- [test/render/renderer_test.cc](test/render/renderer_test.cc)
- [test/render/testdata/BUILD.bazel](test/render/testdata/BUILD.bazel)
- [test/sample/render_test.sh](test/sample/render_test.sh)

</details>



The purpose of this page is to document the **Filament Renderer Backend** (`src/render/filament`) in MuJoCo, which provides a high-performance, modern PBR (Physically Based Rendering) pipeline built on Google's Filament graphics engine. This backend implements the `mjrf_*` API (`include/mujoco/mjrfilament.h` [include/mujoco/mjrfilament.h:1-421]()) and includes compatibility layers (`src/experimental/filament/`) to support classic rendering workflows using Filament.

---

## Architecture and Core Managers

The Filament renderer backend is organized around core manager classes that wrap and interact with Google's Filament engine components. `FilamentContext` owns the core `filament::Engine`, `ObjectManager`, and `MaterialManager`.

```mermaid
graph TD
    A[FilamentContext] --> B(ObjectManager);
    A --> C(MaterialManager);
    A --> D(SceneView);

    subgraph FilamentContext
        A_desc[Manages filament::Engine (OpenGL / Vulkan backend)]
        A_desc --> A
        A_desc2[Owns ObjectManager, MaterialManager, ReflectionManager]
        A_desc2 --> A
    end

    subgraph ObjectManager
        B_desc[Manages meshes]
        B_desc --> B
        B_desc2[Textures, etc.]
        B_desc2 --> B
    end

    subgraph MaterialManager
        C_desc[PBR / Phong]
        C_desc --> C
        C_desc2[Material cache]
        C_desc2 --> C
    end

    subgraph SceneView
        D_desc[filament::View]
        D_desc --> D
        D_desc2[Cameras/Lights]
        D_desc2 --> D
    end
```
Sources: `src/render/filament/mjrfilament.cc` [src/render/filament/mjrfilament.cc:134-136](), `include/mujoco/mjrfilament.h` [include/mujoco/mjrfilament.h:1-421](), `src/render/filament/core/material_manager.cc` [src/render/filament/core/material_manager.cc:73-117]()

- **`FilamentContext`**: Initialized via `mjrf_createContext` [src/render/filament/mjrfilament.cc:134-136](), it establishes the underlying graphics API (OpenGL or Vulkan) and manages lifecycle allocations. The `FilamentContext` constructor `FilamentContext::FilamentContext` [src/render/filament/core/filament_context.cc:49-83]() creates the `filament::Engine` and `filament::Renderer`, and initializes `ObjectManager` and `MaterialManager`.
- **`ObjectManager`**: Manages low-level graphics assets like geometries, buffers, and primitive bindings.
- **`MaterialManager`**: Caches and manages `filament::MaterialInstance` objects based on material types (PBR, Phong, Unlit UI, transparent variants, etc.) and vertex attributes [src/render/filament/core/material_manager.cc:73-117](). The `MaterialManager::GetMaterialType` method [src/render/filament/core/material_manager.cc:119-195]() determines the appropriate material type based on `mjrfMaterial` properties and mesh attributes.
- **`SceneView`**: Implements `mjrfScene` wrapping `filament::Scene`, multiple `filament::View` instances (main, depth/segmentation, reflections), and camera management [src/render/filament/core/scene_view.cc:140-167]().

---

## Renderables, Lights, and Textures

The backend maps MuJoCo model elements and visualization items (`mjvGeom`, `mjvScene`) to Filament entities using specialized support and core classes.

### Renderables and Geometry Processing
- **`ModelRenderables`**: Traverses the model and scene data to generate and update renderable entities [src/render/filament/support/model_renderables.cc:165-184](). This class is responsible for creating and managing `mjrfRenderable` objects for various MuJoCo geom types, sites, flexes, skins, and tendons.
- **Primitive Geometries**: Geometries like boxes, spheres, cylinders, and capsules (`mjGEOM_SPHERE`, `mjGEOM_BOX`, etc.) are mapped to procedural meshes with configurable stacks, slices, and quads (`vis.quality.numstacks`, `vis.quality.numslices`) [src/experimental/filament/compat/scene_geom_util.cc:31-132](). The `PrepareGeomMeshes` function [src/experimental/filament/compat/scene_geom_util.cc:31-132]() in the compatibility layer handles this mapping.
- **Flex and Skin Meshes**: Flex elements and skins are handled dynamically, updating vertex positions and index buffers per frame [src/experimental/filament/compat/scene_bridge.cc:122-152](). The `SceneBridge::Update` method [src/experimental/filament/compat/scene_bridge.cc:101-177]() specifically processes flex vertices and edges as separate renderables.
- **`Renderable`**: The core `Renderable` class [src/render/filament/core/renderable.cc:63-70]() manages the lifecycle of a Filament renderable entity, including its parts, mesh, material, and transform. `Renderable::SetMesh` [src/render/filament/core/renderable.cc:98-146]() sets the mesh data for a renderable, while `Renderable::SetTransform` [src/render/filament/core/renderable.cc:181-184]() and `Renderable::SetSize` [src/render/filament/core/renderable.cc:187-190]() update its pose and scale.

### Lighting and Shadows
- **`ModelLights`**: Configures scene lights, directional/point lights, and camera-aligned headlights based on model specifications and render requests [src/experimental/filament/compat/scene_bridge.cc:54](). The `ModelLights::Prepare` method [src/render/filament/support/model_lights.cc:132-178]() iterates through `mjModel` lights and creates corresponding `mjrfLight` objects.
- Shadows and reflections are managed at the `SceneView` level, supporting shadow mapping, cascade configurations, and reflection planes [src/render/filament/core/scene_view.cc:161-167](). `SceneView::SetupCamera` [src/render/filament/core/scene_view.cc:106-132]() and `SceneView::SetupReflectionCamera` [src/render/filament/core/scene_view.cc:137-150]() configure cameras for rendering and reflections.

### Textures and Materials
- **`Texture`**: Wraps `filament::Texture` for 2D, cubemap, and compressed texture formats, supporting uploads of `mjrfTextureData` [src/render/filament/mjrfilament.cc:148-207]().
- **Material Selection**: `MaterialManager::GetMaterialType` [src/render/filament/core/material_manager.cc:119-195]() chooses between PBR packed, standard PBR, Phong, and fade/transparent variants depending on texture availability, specular/roughness properties, and alpha values. The `UpdateGeomMaterial` function [src/experimental/filament/compat/scene_geom_util.cc:135-176]() in the compatibility layer sets material properties for `mjrfRenderable` objects based on `mjvGeom` and `mjModel` material data.

---

## The `mjrfilament` API

The public C interface for the Filament renderer is defined in `include/mujoco/mjrfilament.h` [include/mujoco/mjrfilament.h:1-421](). It provides opaque handles and request structures for asynchronous rendering:

| Opaque Handle / Struct | Purpose |
| :--- | :--- |
| `mjrfContext` | Rendering context wrapping `filament::Engine`. |
| `mjrfScene` | Scene container wrapping `filament::Scene` and `filament::View`. |
| `mjrfMesh` | Vertex and index buffer container. |
| `mjrfTexture` | Texture object wrapper. |
| `mjrfRenderable` | Renderable object container. |
| `mjrfRenderTarget` | Offscreen render target attachment. |
| `mjrfRenderRequest` | Parameters for a single render operation (viewport, camera, draw mode, shadows, headlight) [include/mujoco/mjrfilament.h:80-96](). |
| `mjrfReadRequest` | Parameters for reading pixels from a render target [include/mujoco/mjrfilament.h:104-109](). |

```mermaid
graph TD
    req_struct["mjrfRenderRequest (struct)"]
    read_req_struct["mjrfReadRequest (struct)"]
    mjrf_render_func["mjrf_render(ctx, req, nreq, read_req, nread_req)"]
    filament_engine["Filament Engine (internal)"]
    mjrf_wait_func["mjrf_waitForFrame(ctx, frame_handle)"]

    req_struct -- "Input parameters" --> mjrf_render_func
    read_req_struct -- "Input parameters" --> mjrf_render_func
    mjrf_render_func -- "Submits rendering commands" --> filament_engine
    filament_engine -- "Asynchronous queue execution" --> filament_engine
    filament_engine -- "Readback pixels (if read_req)" --> read_req_struct
    mjrf_render_func -- "Returns mjrfFrameHandle" --> mjrf_wait_func
    mjrf_wait_func -- "Blocks until frame completed" --> filament_engine
```
Sources: `include/mujoco/mjrfilament.h` [include/mujoco/mjrfilament.h:1-421](), `src/render/filament/mjrfilament.cc` [src/render/filament/mjrfilament.cc:260-262]()

The `mjrf_render` function [include/mujoco/mjrfilament.h:127-128]() submits render and read requests to the Filament backend. Rendering happens asynchronously, and `mjrf_waitForFrame` [include/mujoco/mjrfilament.h:132]() can be used to block until a specific frame is completed.

---

## Compatibility Layer (`mjr` to `mjrf`)

To allow applications built around classic MuJoCo rendering (`mjr_*`) to use Filament without rewriting their rendering loops, `src/experimental/filament/` provides a drop-in compatibility layer (`mjr_compat.cc`) [src/experimental/filament/mjr_compat.cc:1-327]() and the `SceneBridge` class [src/experimental/filament/compat/scene_bridge.cc:43-55]().

```mermaid
graph TD
    A[Classic mjr_* API Calls] --> B(mjr_compat.cc);
    B --> C(SceneBridge);
    C --> D[mjrf_* Backend];

    subgraph Classic mjr_* API Calls
        A_desc[mjr_makeContext, mjr_render, mjr_readPixels]
        A_desc --> A
    end

    subgraph mjr_compat.cc
        B_desc[CompatContext thread-local state wrapper]
        B_desc --> B
    end

    subgraph SceneBridge
        C_desc[Translates mjvScene geoms -> mjrfRenderable]
        C_desc --> C
        C_desc2[Manages ModelResources, ModelLights, SceneObjects]
        C_desc2 --> C
    end
```
Sources: `src/experimental/filament/mjr_compat.cc` [src/experimental/filament/mjr_compat.cc:1-327](), `src/experimental/filament/compat/scene_bridge.cc` [src/experimental/filament/compat/scene_bridge.cc:43-55](), `src/experimental/filament/CMakeLists.txt` [src/experimental/filament/CMakeLists.txt:19-41]()

- **`SceneBridge`**: This class, instantiated in `CompatContext` [src/experimental/filament/mjr_compat.cc:90-92](), bridges `mjvScene` objects to Filament renderables [src/experimental/filament/compat/scene_bridge.cc:43-112](). During `SceneBridge::Update` [src/experimental/filament/compat/scene_bridge.cc:101-177](), it removes previous frame drawables, processes `mjvGeom` items (including flex vertices/edges), updates materials, and computes projection/view matrices using `CalculateClipFromWorld` [src/experimental/filament/compat/scene_bridge.cc:73-98]().
- **Offscreen Readback**: `CompatContext::ReadPixels` [src/experimental/filament/mjr_compat.cc:127-193]() handles offscreen rendering. It allocates `mjrfRenderTarget` attachments for RGB and depth formats, submits render and read requests via `mjrf_render`, and blocks on `mjrf_waitForFrame`.

Sources:
- `src/experimental/filament/CMakeLists.txt`
- `src/experimental/filament/compat/scene_bridge.cc`
- `src/experimental/filament/compat/scene_geom_util.cc`
- `src/render/filament/support/model_renderables.cc`
- `src/render/filament/core/material_manager.cc`
- `include/mujoco/mjrfilament.h`
- `test/render/renderer_test.cc`
- `src/render/filament/core/scene_view.cc`
- `src/render/filament/mjrfilament.cc`
- `src/experimental/filament/mjr_compat.cc`
- `sample/render.cc`
- `src/experimental/filament/compat/scene_bridge.h`
- `src/render/filament/core/filament_context.cc`
- `src/render/filament/core/renderable.cc`
- `src/render/filament/support/model_lights.cc`

---

