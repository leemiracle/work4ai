<!-- source: DeepWiki mcp.deepwiki.com · repo playcanvas/engine · page 6 Particle System · fetched 2026-11-12 -->

# Particle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/components/particle-system/component.js
- src/framework/components/particle-system/data.js
- src/framework/components/particle-system/system.js
- src/scene/materials/default-material.js
- src/scene/materials/material.js
- src/scene/mesh-instance.js
- src/scene/morph-instance.js
- src/scene/morph-target.js
- src/scene/morph.js
- src/scene/particle-system/cpu-updater.js
- src/scene/particle-system/gpu-updater.js
- src/scene/particle-system/particle-emitter.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleInputRgba8.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleOutputRgba8.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleUpdaterNoRespawn.js
- src/scene/shader-lib/glsl/chunks/particle/frag/particleUpdaterRespawn.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleInputRgba8.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleOutputRgba8.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleUpdaterNoRespawn.js
- src/scene/shader-lib/wgsl/chunks/particle/frag/particleUpdaterRespawn.js

</details>



The Particle System enables simulation and rendering of particle effects in PlayCanvas. It provides CPU and GPU-based particle simulation modes, supporting configurable emission patterns, animated particle properties, and integration with the scene's lighting and rendering pipeline. Particles can be rendered as billboards, meshes, or stretched along their motion vector.

For UI-based 2D sprite rendering, see [Sprite Component](#5.3). For general 3D model rendering, see [Model and Render Components](#4.1).

---

## Architecture Overview

The particle system follows the Entity-Component-System pattern with three primary classes: `ParticleSystemComponent` manages component properties and lifecycle, `ParticleSystemComponentSystem` orchestrates updates across all particle system instances, and `ParticleEmitter` performs the actual particle simulation and rendering.

**Particle System Class Structure**

```mermaid
graph TB
    subgraph "Component Layer"
        PSC["ParticleSystemComponent<br/>(component.js)"]
        PSCS["ParticleSystemComponentSystem<br/>(system.js)"]
        PSCD["ParticleSystemComponentData<br/>(data.js)"]
    end
    
    subgraph "Simulation Core"
        PE["ParticleEmitter<br/>(particle-emitter.js)"]
        CPU["ParticleCPUUpdater<br/>(cpu-updater.js)"]
        GPU["ParticleGPUUpdater<br/>(gpu-updater.js)"]
    end
    
    subgraph "Rendering"
        MI["MeshInstance<br/>(mesh-instance.js)"]
        PM["ParticleMaterial<br/>(particle-material.js)"]
        Mesh["Mesh<br/>(mesh.js)"]
    end
    
    subgraph "Assets"
        ColorMap["Texture (colorMap)"]
        NormalMap["Texture (normalMap)"]
        MeshAsset["Mesh Asset"]
    end
    
    PSC -->|owns| PSCD
    PSC -->|managed by| PSCS
    PSC -->|creates| PE
    
    PE -->|uses| CPU
    PE -->|uses| GPU
    PE -->|creates| MI
    PE -->|creates| PM
    PE -->|creates| Mesh
    
    PSC -->|loads| ColorMap
    PSC -->|loads| NormalMap
    PSC -->|loads| MeshAsset
    
    MI -->|renders with| PM
    MI -->|renders| Mesh
```

Sources: [src/framework/components/particle-system/component.js:110-171](), [src/framework/components/particle-system/system.js:88-132](), [src/scene/particle-system/particle-emitter.js:223-388]()

---

## Component System Integration

The particle system integrates with the engine through `ParticleSystemComponentSystem`, which registers with the application's component systems and handles per-frame updates for all active particle emitters.

### Component Properties

`ParticleSystemComponent` exposes approximately 60 configurable properties organized into functional groups:

| Property Group | Key Properties | Description |
|---|---|---|
| **Emission** | `numParticles`, `rate`, `rate2`, `lifetime` | Controls particle allocation and spawn timing |
| **Emitter Shape** | `emitterShape`, `emitterExtents`, `emitterRadius` | Defines spatial distribution of particle spawning |
| **Velocity** | `initialVelocity`, `localVelocityGraph`, `velocityGraph` | Controls particle motion over lifetime |
| **Visual** | `colorGraph`, `alphaGraph`, `scaleGraph` | Animates particle appearance over lifetime |
| **Rendering** | `blendType`, `depthWrite`, `lighting`, `sort` | Determines how particles render to screen |
| **Animation** | `animTilesX`, `animTilesY`, `animSpeed`, `animLoop` | Configures sprite sheet animation on particles |
| **Space** | `localSpace`, `screenSpace`, `orientation` | Defines particle coordinate system |

Sources: [src/framework/components/particle-system/component.js:19-88](), [src/framework/components/particle-system/data.js:12-119]()

### Update Loop Integration

The system updates particles using a fixed timestep simulation with configurable substeps to maintain stable simulation regardless of frame rate:

```mermaid
sequenceDiagram
    participant App as AppBase
    participant PSCS as ParticleSystemComponentSystem
    participant PE as ParticleEmitter
    participant Updater as CPU/GPU Updater
    
    App->>PSCS: systems.update(dt)
    
    loop For each enabled component
        PSCS->>PE: simTime += dt
        
        alt simTime >= fixedTimeStep
            PSCS->>PSCS: numSteps = floor(simTime / fixedTimeStep)
            PSCS->>PSCS: numSteps = min(numSteps, maxSubSteps)
            
            loop For numSteps
                PSCS->>PE: addTime(fixedTimeStep, false)
                PE->>Updater: update(delta)
            end
        end
        
        PSCS->>PE: finishFrame()
    end
```

Sources: [src/framework/components/particle-system/system.js:209-261]()

---

## ParticleEmitter Core

`ParticleEmitter` is the central class managing particle simulation state, material properties, mesh instances, and update strategies. Each component instance owns one emitter.

### Initialization and Rebuild

The emitter initializes by allocating GPU textures for particle data storage, creating vertex/index buffers for rendering geometry, and compiling shaders for both simulation and rendering passes:

**Key Initialization Steps:**
1. **Texture allocation**: Creates `particleTexIN`, `particleTexOUT` textures sized `numParticles × particleTexHeight` to store particle state (position, velocity, rotation, lifetime)
2. **Vertex buffer creation**: Generates quad vertices or custom mesh instances for each particle
3. **Shader compilation**: Builds simulation shaders (`shaderParticleUpdateRespawn`, `shaderParticleUpdateNoRespawn`, `shaderParticleUpdateOnStop`) and rendering shader via `ParticleMaterial`
4. **Material setup**: Configures blend modes, depth testing, and shader parameters
5. **Mesh instance creation**: Creates `MeshInstance` with appropriate render style and layer assignment

Sources: [src/scene/particle-system/particle-emitter.js:239-388](), [src/scene/particle-system/particle-emitter.js:623-1079]()

### Emitter Shapes

Particles spawn within a defined volume controlled by `emitterShape`:

| Shape | Configuration | Spawn Distribution |
|---|---|---|
| `EMITTERSHAPE_BOX` | `emitterExtents`, `emitterExtentsInner` | Random positions within box bounds, excluding inner volume |
| `EMITTERSHAPE_SPHERE` | `emitterRadius`, `emitterRadiusInner` | Random positions on spherical surface or volume, excluding inner radius |

Initial velocity direction depends on shape: box emitters direct particles along local Z-axis, while sphere emitters direct particles radially outward.

Sources: [src/scene/particle-system/particle-emitter.js:264](), [src/scene/particle-system/cpu-updater.js:68-113]()

---

## Simulation Modes

The particle system supports two simulation modes: CPU-based (`ParticleCPUUpdater`) for flexibility and GPU-based (`ParticleGPUUpdater`) for performance. The mode is selected automatically based on device capabilities and user configuration.

### CPU Simulation

CPU mode runs particle updates in JavaScript, providing full control over particle behavior and supporting particle sorting for correct transparency rendering:

**CPU Update Process:**
1. Read particle state from `particleTex` array
2. Update each particle's position, velocity, rotation, and lifetime
3. Apply velocity graphs, local velocity, radial speed
4. Handle particle wrapping, collision with wrap bounds
5. Sort particles if `sort !== PARTICLESORT_NONE`
6. Write updated state to vertex buffer for rendering

CPU mode is required when `sort !== PARTICLESORT_NONE` or when the device lacks GPU particle support.

Sources: [src/scene/particle-system/cpu-updater.js:63-412]()

### GPU Simulation

GPU mode offloads particle simulation to shaders, rendering the particle state update as a full-screen pass into render targets. This provides significantly higher performance for large particle counts:

**GPU Update Process:**
1. Bind `particleTexIN` (current state) as input texture
2. Bind `particleTexOUT` render target as output
3. Set shader uniforms (emitter position, delta time, bounds, velocities)
4. Render full-screen quad with simulation shader
5. Swap input/output textures for next frame
6. Material reads from updated texture during render pass

The simulation state is encoded into RGBA textures, supporting both 32-bit float (`PIXELFORMAT_RGBA32F`) and 8-bit compressed (`PIXELFORMAT_RGBA8`) formats.

Sources: [src/scene/particle-system/gpu-updater.js:20-198](), [src/scene/particle-system/particle-emitter.js:1189-1275]()

### Simulation Shader Architecture

```mermaid
graph LR
    subgraph "GPU Simulation Pass"
        TexIN["particleTexIN<br/>(Float/RGBA8 Texture)"]
        SimShader["Simulation Shader<br/>(particleUpdateRespawn/<br/>NoRespawn/OnStop)"]
        RT["RenderTarget<br/>(particleTexOUT)"]
    end
    
    subgraph "Render Pass"
        RenderShader["Particle Render Shader<br/>(ParticleMaterial)"]
        FrameBuffer["Screen/RT"]
    end
    
    TexIN -->|read state| SimShader
    SimShader -->|write updated state| RT
    RT -->|becomes next frame's input| TexIN
    RT -->|read for rendering| RenderShader
    RenderShader -->|draw particles| FrameBuffer
```

Sources: [src/scene/particle-system/gpu-updater.js:90-197](), [src/scene/particle-system/particle-emitter.js:1189-1275]()

---

## Particle Properties and Animation

Particle appearance and behavior are controlled by time-based curves (`Curve` and `CurveSet`) that interpolate values over the particle's normalized lifetime (0 to 1).

### Graph Properties

Each graph property typically has two variants (`graphName` and `graphName2`) to enable random variation per particle:

| Property | Type | Purpose |
|---|---|---|
| `scaleGraph`, `scaleGraph2` | `Curve` | Particle size over lifetime |
| `colorGraph`, `colorGraph2` | `CurveSet` (RGB) | Particle color over lifetime |
| `alphaGraph`, `alphaGraph2` | `Curve` | Particle opacity over lifetime |
| `velocityGraph`, `velocityGraph2` | `CurveSet` (XYZ) | World-space velocity over lifetime |
| `localVelocityGraph`, `localVelocityGraph2` | `CurveSet` (XYZ) | Local-space velocity over lifetime |
| `rotationSpeedGraph`, `rotationSpeedGraph2` | `Curve` | Angular velocity over lifetime |
| `radialSpeedGraph`, `radialSpeedGraph2` | `Curve` | Radial expansion speed over lifetime |

Each particle randomly selects a value between the base graph and the secondary graph at spawn time, creating natural variation within the particle system.

Sources: [src/framework/components/particle-system/component.js:65-86](), [src/scene/particle-system/particle-emitter.js:312-332]()

### Texture Encoding for GPU

For GPU simulation, curve data is sampled at `precision` intervals (default 32) and packed into textures:

- `internalTex0`: Color and alpha curves packed as RGBA
- `internalTex1`: Velocity and local velocity data
- `internalTex2`: Scale, rotation speed, and radial speed data
- `internalTex3`: Additional animation and timing data

The shader samples these textures using the particle's normalized lifetime to retrieve interpolated values.

Sources: [src/scene/particle-system/particle-emitter.js:1080-1188]()

---

## Rendering Pipeline Integration

Particles render through the standard mesh instance pipeline, with custom material and shader support for particle-specific features.

### MeshInstance and Material

Each `ParticleEmitter` creates a `MeshInstance` with a `ParticleMaterial` (or `ShaderMaterial` for custom particles):

```mermaid
graph TB
    PE["ParticleEmitter"]
    MI["MeshInstance"]
    Mat["ParticleMaterial"]
    Mesh["Mesh (quad/custom)"]
    Layer["Scene Layer"]
    
    PE -->|creates| MI
    PE -->|creates| Mat
    PE -->|creates/references| Mesh
    
    MI -->|references| Mat
    MI -->|references| Mesh
    MI -->|added to| Layer
    
    Layer -->|renders| MI
```

The material configures:
- **Blend mode**: Set via `blendType` (additive, normal, premultiplied, etc.)
- **Depth writes**: Controlled by `depthWrite` property
- **Lighting**: Optional diffuse lighting via `lighting` and `halfLambert`
- **Texture maps**: `colorMap` and optional `normalMap`
- **Shader defines**: GPU vs CPU mode, lighting, animation, orientation

Sources: [src/scene/particle-system/particle-emitter.js:1276-1390](), [src/scene/particle-system/particle-emitter.js:388]()

### Particle Geometry

Particles can render as:

1. **Billboard quads** (default): Four vertices per particle, camera-facing
2. **Stretched quads**: Elongated along velocity vector via `stretch` property
3. **Custom mesh**: User-provided mesh via `mesh` or `meshAsset` properties

The vertex buffer layout includes:
- Particle position/velocity data (from texture or vertex attributes)
- Lifetime/angle data for shader animation
- UV coordinates for texture mapping
- Instance IDs for vertex shader to look up per-particle data

Sources: [src/scene/particle-system/particle-emitter.js:1390-1567]()

### Render Layers and Sorting

Particles are added to scene layers specified by the `layers` array property. The `sort` property determines rendering order:

| Sort Mode | Value | Behavior | Performance |
|---|---|---|---|
| `PARTICLESORT_NONE` | 0 | No sorting, arbitrary order | Fast (GPU supported) |
| `PARTICLESORT_DISTANCE` | 1 | Sort by distance to camera | Slow (CPU only) |
| `PARTICLESORT_NEWER_FIRST` | 2 | Sort by spawn time (newest first) | Slow (CPU only) |
| `PARTICLESORT_OLDER_FIRST` | 3 | Sort by spawn time (oldest first) | Slow (CPU only) |

Sorting forces CPU simulation mode due to the need to reorder particles each frame.

Sources: [src/framework/components/particle-system/component.js:483-504](), [src/scene/particle-system/particle-emitter.js:1568-1624]()

---

## Shader System

The particle system uses multiple shader chunks that combine to create complete vertex and fragment shaders for both simulation and rendering passes.

### Simulation Shaders

Three simulation shader variants handle different lifecycle modes:

- **`shaderParticleUpdateRespawn`**: Respawns particles when `loop === true`, wrapping lifetime back to spawn
- **`shaderParticleUpdateNoRespawn`**: Hides particles after death when `loop === false`
- **`shaderParticleUpdateOnStop`**: Handles graceful shutdown when system is stopped

These shaders are cached and shared between emitters with matching configurations.

Sources: [src/scene/particle-system/particle-emitter.js:365-367]()

### Rendering Shader Chunks

The rendering shader is built from chunks including:

- **Vertex shaders**: `particleVS`, `particle_billboardVS`, `particle_meshVS`, `particle_stretchVS`
- **Fragment shaders**: `particlePS`, `particle_lightingPS`, `particle_animFrameClampPS`
- **Input/output encoding**: `particleInputRgba8`, `particleOutputRgba8` for compressed texture formats

The system registers chunks for both GLSL (WebGL) and WGSL (WebGPU) via `particleChunksGLSL` and `particleChunksWGSL` collections.

Sources: [src/framework/components/particle-system/system.js:129-131](), [src/scene/shader-lib/glsl/chunks/particle/frag/particleInputRgba8.js:1-42](), [src/scene/shader-lib/wgsl/chunks/particle/frag/particleOutputRgba8.js:1-40]()

### Texture State Encoding

For GPU simulation with 8-bit texture compression (`pack8 === true`), particle state is encoded into RGBA8 textures to reduce memory bandwidth:

**Texture Layout (4 horizontal strips):**
- **Strip 0 (y < 1.0)**: Position X (RG encoded), Position Y (BA encoded)
- **Strip 1 (y < 2.0)**: Position Z (RG encoded), Rotation angle (BA encoded)
- **Strip 2 (y < 3.0)**: Velocity XYZ (RGB), Visibility flag (A)
- **Strip 3 (y < 4.0)**: Lifetime (RGBA encoded as single float)

Encoding functions like `encodeFloatRG` and `decodeFloatRGBA` pack/unpack float values to/from 8-bit channels with precision loss.

Sources: [src/scene/shader-lib/glsl/chunks/particle/frag/particleInputRgba8.js:1-42](), [src/scene/shader-lib/glsl/chunks/particle/frag/particleOutputRgba8.js:1-40](), [src/scene/particle-system/cpu-updater.js:38-60]()

---

## Property Change Handling

The component distinguishes between "simple" and "complex" property changes to optimize rebuilds:

**Simple Properties** (no rebuild required):
- `emitterExtents`, `emitterRadius`, `loop`, `initialVelocity`, `animSpeed`, `normalMap`, `particleNormal`

**Complex Properties** (trigger `rebuild()`):
- `numParticles`, `lifetime`, `rate`, `emitterShape`, `lighting`, `sort`, `depthWrite`, `screenSpace`, `colorMap`, mesh-related properties

**Graph Properties** (update internal textures):
- All curve/curve-set properties trigger texture regeneration for GPU simulation

Sources: [src/framework/components/particle-system/component.js:19-86]()

---

## Example Configuration

A typical fire particle effect might be configured as:

```javascript
entity.addComponent('particlesystem', {
    numParticles: 100,
    lifetime: 2.0,
    rate: 0.01,
    emitterShape: pc.EMITTERSHAPE_BOX,
    emitterExtents: new pc.Vec3(0.5, 0.1, 0.5),
    
    // Upward motion with randomness
    localVelocityGraph: new pc.CurveSet([
        [0, 0], [0, 0]  // X
    ], [
        [0, 2, 1, 3]    // Y (upward 2-3 m/s)
    ], [
        [0, 0], [0, 0]  // Z
    ]),
    
    // Fade from orange to red to transparent
    colorGraph: new pc.CurveSet([
        [0, 1, 1, 0.8]    // R
    ], [
        [0, 0.5, 1, 0.1]  // G
    ], [
        [0, 0, 1, 0]      // B
    ]),
    alphaGraph: new pc.Curve([0, 1, 1, 0]),
    
    // Grow then shrink
    scaleGraph: new pc.Curve([0, 0.1, 0.5, 1.0, 1, 0.2]),
    
    blendType: pc.BLEND_ADDITIVE,
    depthWrite: false,
    sort: pc.PARTICLESORT_NONE  // GPU simulation
});
```

Sources: [src/framework/components/particle-system/component.js:221-1656]()

---

