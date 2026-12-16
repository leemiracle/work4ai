<!-- source: DeepWiki mcp.deepwiki.com · repo mrdoob/three.js · extra page GPGPU & Compute Pipelines · fetched 2026-11-12 -->

# GPGPU & Compute Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eslint.config.js
- examples/jsm/gpgpu/BitonicSort.js
- examples/jsm/loaders/MTLLoader.js
- examples/jsm/misc/ConvexObjectBreaker.js
- examples/jsm/misc/GPUComputationRenderer.js
- examples/jsm/misc/Gyroscope.js
- examples/jsm/misc/MD2Character.js
- examples/jsm/misc/MD2CharacterComplex.js
- examples/jsm/misc/MorphAnimMesh.js
- examples/jsm/misc/MorphBlendMesh.js
- examples/jsm/misc/ProgressiveLightMap.js
- examples/jsm/misc/ProgressiveLightMapGPU.js
- examples/jsm/misc/RollerCoaster.js
- examples/jsm/misc/TubePainter.js
- examples/jsm/misc/Volume.js
- examples/jsm/misc/VolumeSlice.js
- examples/jsm/objects/MarchingCubes.js
- examples/jsm/objects/ShadowMesh.js
- examples/jsm/shaders/ToonShader.js
- examples/jsm/textures/FlakesTexture.js
- examples/screenshots/webgl_gpgpu_birds.jpg
- examples/screenshots/webgl_gpgpu_birds_gltf.jpg
- examples/screenshots/webgl_marchingcubes.jpg
- examples/screenshots/webgpu_compute_birds.jpg
- examples/screenshots/webgpu_compute_cloth.jpg
- examples/screenshots/webgpu_compute_particles_fluid.jpg
- examples/screenshots/webgpu_compute_particles_rain.jpg
- examples/screenshots/webgpu_compute_particles_snow.jpg
- examples/screenshots/webgpu_compute_water.jpg
- examples/screenshots/webgpu_materials_transmission.jpg
- examples/screenshots/webgpu_mrt.jpg
- examples/screenshots/webgpu_postprocessing.jpg
- examples/screenshots/webgpu_tsl_compute_attractors_particles.jpg
- examples/webgl_gpgpu_birds.html
- examples/webgl_gpgpu_birds_gltf.html
- examples/webgl_gpgpu_protoplanet.html
- examples/webgl_gpgpu_water.html
- examples/webgl_marchingcubes.html
- examples/webgl_materials_subsurface_scattering.html
- examples/webgpu_compute_audio.html
- examples/webgpu_compute_birds.html
- examples/webgpu_compute_cloth.html
- examples/webgpu_compute_particles.html
- examples/webgpu_compute_particles_fluid.html
- examples/webgpu_compute_particles_rain.html
- examples/webgpu_compute_particles_snow.html
- examples/webgpu_compute_points.html
- examples/webgpu_compute_sort_bitonic.html
- examples/webgpu_compute_texture_3d.html
- examples/webgpu_compute_water.html
- examples/webgpu_mrt.html
- examples/webgpu_storage_buffer.html
- examples/webgpu_test_memory.html
- examples/webgpu_texturegrad.html
- src/nodes/accessors/StorageTextureNode.js
- src/nodes/core/ConstNode.js
- src/nodes/gpgpu/AtomicFunctionNode.js
- src/nodes/gpgpu/BarrierNode.js
- src/nodes/gpgpu/ComputeBuiltinNode.js
- src/nodes/gpgpu/ComputeNode.js
- src/nodes/gpgpu/SubgroupFunctionNode.js
- src/nodes/gpgpu/WorkgroupInfoNode.js
- src/nodes/math/MathUtils.js
- src/nodes/procedural/Checker.js
- src/nodes/utils/Oscillators.js
- src/nodes/utils/Packing.js
- src/nodes/utils/Timer.js
- test/unit/addons/tsl/GPUSubgroupAllAny.tests.js
- test/unit/addons/tsl/GPUSubgroupBroadcastFirst.tests.js
- test/unit/addons/tsl/GPUTest.tests.js
- test/unit/addons/tsl/GPUWorkgroupAtomic.tests.js
- test/unit/addons/tsl/TSLGainPcurve.tests.js
- test/unit/addons/tsl/TSLLogicBitwise.tests.js
- test/unit/addons/tsl/TSLSinc.tests.js
- test/unit/addons/tsl/TSLTypeConstructors.tests.js
- test/unit/addons/tsl/gpu-test-utils.js
- test/unit/puppeteer.unit.js
- test/unit/three.addons.unit.js

</details>



This page covers General-Purpose computation on Graphics Processing Units (GPGPU) and compute pipelines within Three.js. It details the modern WebGPU compute architecture—including `ComputeNode`, storage buffers, storage textures, atomic and subgroup functions—along with concrete WebGPU compute examples such as particles, birds, water, and bitonic sort. It also discusses the legacy WebGL `GPUComputationRenderer` pattern used for GPGPU in WebGL environments.

---

## 1. ComputeNode & WebGPU Compute Architecture

Three.js integrates compute shader support by leveraging its TypeScript Shading Language (TSL) and WebGPU backend. A compute shader kernel is defined as a TSL function using the `Fn()` helper and executed for a specified number of elements via the `.compute(count)` method. This produces a `ComputeNode` that represents GPU compute work.

The `ComputeNode` encapsulates the compute program, input buffers, bindings, and dispatch dimensions. It is passed to the `WebGPURenderer.compute()` method, which dispatches the compute workload on the GPU's compute pipeline.

The data flow can be summarized as:

```mermaid
graph TD
    A["User TSL kernel function (Fn())"] -->|".compute(count)"| B["ComputeNode (src/nodes/core/ComputeNode.js)"]
    B -->|Passed to| C["WebGPURenderer.compute()"]
    C -->|Dispatches compute work| D["WebGPU Compute Pipeline"]
    D -->|Updates| E["Storage Buffers / Storage Textures"]
```

This model abstracts compute shader dispatches under the familiar node framework, enabling expressive GPU compute workflows using TSL.

Sources: [examples/webgpu_compute_particles.html:84-129](), [src/nodes/core/ComputeNode.js:1-80]()

---

## 2. Storage Buffers and Storage Textures

GPGPU operations require mutable GPU memory resources accessible from compute shaders. Three.js exposes this via two main storage resource types:

### 2.1 Storage Buffers (`instancedArray`)

The `instancedArray(count, type)` function (TSL helper) declares a buffer array on the GPU where each element can be scalars or vectors (e.g., `vec3`, `float`). The buffer acts as a structured storage buffer for compute kernels.

- Each element is indexed in shaders by the built-in `instanceIndex` node.
- Storage buffers are used for large arrays of data updated and read by arbitrary compute invocations.

This enables low-latency, large-scale parallel data mutation inside compute shaders.

### 2.2 Storage Textures (`StorageTextureNode`)

Storage Textures are special GPU textures with read-write capabilities supporting `textureStore()` operations to write texel values in compute shaders.

- `StorageTextureNode` extends `TextureNode` to support storage textures in TSL.
- It enables fine-grained per-texel mutation inside compute shaders.
- Useful for structured data grids like heightmaps, particle states, or arbitrary arrays stored as textures.

```mermaid
graph LR
    subgraph Compute Shader Execution
        A["Compute Kernel"] --> B["StorageTextureNode (src/nodes/accessors/StorageTextureNode.js)"]
    end
    B --> C["textureStore() operation"]
    C --> D["Storage Texture GPU Render Target"]
```

Storage buffers and storage textures are the fundamental data containers for WebGPU GPGPU in Three.js.

Sources: [examples/webgpu_compute_particles.html:74-129](), [src/nodes/accessors/StorageTextureNode.js:1-35]()

---

## 3. Atomic and Subgroup Operations

In parallel GPU computation, multiple invocations may contend to read/write shared memory. To avoid data races and enable cooperative computations, Three.js provides atomic and subgroup function nodes.

### 3.1 Atomic Function Nodes (`AtomicFunctionNode`)

- Implements atomic memory operations such as `atomicAdd`, `atomicLoad`, `atomicStore`, `atomicMin`, and `atomicMax`.
- Supports safe mutation of shared variables without race conditions.
- Wrapped as TSL nodes for easy use in shaders.

Example atomic increment:

```glsl
atomicAdd( pointerNode, 1 );
```

Atomic operations enable counters, reductions, and synchronized accumulations inside compute shaders.

### 3.2 Subgroup Function Nodes (`SubgroupFunctionNode`)

- Provide hardware-accelerated intra-subgroup operations.
- Include ballot, shuffle, and broadcast operations for communication among threads in a subgroup.
- Allow reduction and data sharing without global memory writebacks.

These primitives enable optimized parallel algorithms like prefix sums and workgroup-wide computations.

Sources: [src/nodes/gpgpu/AtomicFunctionNode.js:1-227](), [src/nodes/gpgpu/SubgroupFunctionNode.js:1-110]()

---

## 4. WebGPU Compute Pipeline Examples

Three.js ships with rich WebGPU compute shader examples demonstrating advanced GPGPU use.

### 4.1 Compute Particles

- **webgpu_compute_particles.html** simulates 200k particles using `instancedArray` typed storage buffers for position, velocity, and color.
- Compute shaders implement physics update under gravity, floor collisions, and mouse impulses.
- Particle data is updated entirely on the GPU and rendered with `SpriteNodeMaterial`.

### 4.2 Compute Snow Particles

- **webgpu_compute_particles_snow.html** uses `instancedArray` buffers to simulate 100k snow particles.
- Includes collision detection via depth textures rendered from a collision camera.
- Demonstrates use of storage buffer data and compute dispatch with intricate position and ripple time updates.

### 4.3 Compute Birds (Boids Flocking)

- **webgpu_compute_birds.html** models flocking behavior with 8192 birds.
- Uses three storage buffers for position, velocity, and phase with GPU compute updating boids rules of separation, alignment, and cohesion.
- Uses a custom `BirdGeometry` and instance attributes to visualize computed bird positions and velocities.

### 4.4 Bitonic Sort

Advanced sorting algorithm implemented with compute shaders.

- The **BitonicSort.js** implements a parallel bitonic sorting network for sorting storage buffers on the GPU.
- Efficiently sorts large arrays using multiple compute dispatches.

The table below summarizes key example parameters:

| Example | Particles/Birds Count | Storage Type | Compute Feature |
|---|---|---|---|
| `webgpu_compute_particles.html` | 200,000 particles | Storage Buffers | Physics simulation |
| `webgpu_compute_particles_snow.html` | 100,000 particles | Storage Buffers | Collision detection |
| `webgpu_compute_birds.html` | 8,192 birds | Storage Buffers | Boids flocking rules |
| `BitonicSort.js` | Arbitrary array size | Storage Buffers | Parallel bitonic sort |

Sources: [examples/webgpu_compute_particles.html:45-130](), [examples/webgpu_compute_particles_snow.html:51-176](), [examples/webgpu_compute_birds.html:58-210](), [examples/jsm/gpgpu/BitonicSort.js:1-120]()

---

## 5. Legacy WebGL GPUComputationRenderer Pattern

For environments without native WebGPU support (or WebGL2-based pipelines), Three.js provides a legacy GPGPU abstraction: `GPUComputationRenderer`.

### 5.1 Design and Data Flow

- `GPUComputationRenderer` encodes simulation data as floating-point `WebGLRenderTarget` textures.
- It runs custom GLSL fragment shaders that perform simulation steps by rendering fullscreen quads.
- Supports multiple "variables" (textures) and manages ping-pong render targets (reading from one FBO, writing to another per frame) for simulation state updates.
- Variables declare dependencies for automatic sampler uniform management.
- The output textures serve as inputs for final rendering or GPU-driven visualizations.

### 5.2 Core Mechanism

```mermaid
graph TD
    A["WebGLRenderer"] -->|Render simulation pass| B["GPUComputationRenderer (examples/jsm/misc/GPUComputationRenderer.js)"]
    B -->|Read from| C["Ping-Pong RenderTarget A"]
    B -->|Write to| D["Ping-Pong RenderTarget B"]
    D -->|Swap| C
    D -->|Use as texture| E["Visual Materials (e.g. water, birds vertex shader)"]
```

### 5.3 Key Components

- **Ping-Pong Render Targets**: Two render targets per simulation variable alternate each frame to read and write states.
- **Simulation Fragment Shaders**: Custom GLSL shader snippets calculate next simulation states per texel. Examples include velocity and position update shaders for birds or smoothing and water height for fluid simulations.
- **Data Initialization and Updates**: Initial textures hold starting state, updated each frame by rendering through user-defined fragment shaders.
- **Example Usage**:
  - `webgl_gpgpu_birds.html` employs this pattern with velocity and position textures, updated in two shader passes [examples/webgl_gpgpu_birds.html:36-217]().
  - `webgl_gpgpu_water.html` simulates water waves with a smoothing shader and water level read shader [examples/webgl_gpgpu_water.html:22-130]().

This pattern remains widely used for WebGL2-based GPGPU simulations but is superseded by native WebGPU compute pipelines in modern browsers.

Sources: [examples/jsm/misc/GPUComputationRenderer.js:13-201](), [examples/webgl_gpgpu_birds.html:36-217](), [examples/webgl_gpgpu_water.html:22-130]()

---

# Summary Diagrams Bridging Concepts to Code

```mermaid
graph LR
    NL["User Writes Compute Code (TSL, GLSL)"] --> CN["ComputeNode (src/nodes/core/ComputeNode.js)"]
    CN --> WGPU["WebGPURenderer.compute()"]
    WGPU --> PIPELINE["WebGPU Compute Pipeline"]
    PIPELINE --> BUFFERS["Storage Buffers (instancedArray) & Storage Textures (StorageTextureNode)"]

    NL2["User Writes GPGPU Sim (Fragment Shaders)"] --> GCR["GPUComputationRenderer (examples/jsm/misc/GPUComputationRenderer.js)"]
    GCR --> PINGPONG["Ping-Pong Render Targets"]
    PINGPONG --> FRAGS["Simulation Fragment Shaders (Velocity, Position)"]
```

```mermaid
classDiagram
    class ComputeNode {
      +constructor(fn: Fn)
      +compute(count: int)
      +dispatch()
    }

    class StorageTextureNode {
      +textureStore(...)
    }

    class AtomicFunctionNode {
      +atomicAdd(...)
      +atomicLoad(...)
      +atomicStore(...)
    }

    class GPUComputationRenderer {
      +addVariable(name, fragmentShader, initialTexture)
      +setVariableDependencies(variable, dependencies)
      +init()
      +compute()
      +getCurrentRenderTarget(variable)
    }

    ComputeNode <.. WebGPURenderer : uses
    StorageTextureNode <|-- ComputeNode : data storage
    AtomicFunctionNode <|-- ComputeNode : synchronization
    GPUComputationRenderer -- Uses --> FragmentShaderGl
```

---

# References

- `src/nodes/core/ComputeNode.js` (Compute node implementation)
- `src/nodes/accessors/StorageTextureNode.js` (Storage textures)
- `src/nodes/gpgpu/AtomicFunctionNode.js` (Atomic function nodes)
- `src/nodes/gpgpu/SubgroupFunctionNode.js` (Subgroup function nodes)
- `examples/jsm/misc/GPUComputationRenderer.js` (Legacy WebGL GPGPU pattern)
- `examples/webgpu_compute_particles.html`
- `examples/webgpu_compute_particles_snow.html`
- `examples/webgpu_compute_birds.html`
- `examples/webgl_gpgpu_birds.html`
- `examples/webgl_gpgpu_water.html`
- `examples/jsm/gpgpu/BitonicSort.js`

Sources:  
[examples/webgpu_compute_particles.html:74-129](), [examples/webgpu_compute_particles_snow.html:51-176](), [examples/webgpu_compute_birds.html:58-210](), [src/nodes/core/ComputeNode.js:1-80](), [src/nodes/accessors/StorageTextureNode.js:1-35](), [src/nodes/gpgpu/AtomicFunctionNode.js:1-227](), [src/nodes/gpgpu/SubgroupFunctionNode.js:1-110](), [examples/jsm/misc/GPUComputationRenderer.js:13-201](), [examples/webgl_gpgpu_birds.html:36-217](), [examples/webgl_gpgpu_water.html:22-130]()

---

