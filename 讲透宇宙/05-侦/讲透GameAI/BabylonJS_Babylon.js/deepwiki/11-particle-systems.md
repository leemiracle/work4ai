<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 11 Particle Systems · fetched 2026-11-12 -->

# Particle Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/core/src/Particles/IGPUParticleSystemPlatform.ts
- packages/dev/core/src/Particles/IParticleSystem.ts
- packages/dev/core/src/Particles/baseParticleSystem.ts
- packages/dev/core/src/Particles/computeShaderParticleSystem.ts
- packages/dev/core/src/Particles/gpuParticleSystem.ts
- packages/dev/core/src/Particles/particleSystem.functions.ts
- packages/dev/core/src/Particles/particleSystem.ts
- packages/dev/core/src/Particles/thinParticleSystem.ts
- packages/dev/core/src/Particles/webgl2ParticleSystem.ts
- packages/dev/core/src/Shaders/gpuUpdateParticles.vertex.fx
- packages/dev/core/src/ShadersWGSL/gpuUpdateParticles.compute.fx

</details>



Particle systems in Babylon.js are fundamental for creating dynamic visual effects involving large numbers of small particles, such as fire, smoke, and magic effects. The engine supports multiple implementations tailored to different use cases and performance needs, ranging from CPU-driven to GPU-driven systems, along with a node-based system for visual authoring.

---

## Core Particle Architecture

All particle systems in Babylon.js conform to a common interface, `IParticleSystem`, which specifies essential properties including emission rate, particle textures, gravity, lifecycle, and rendering characteristics [packages/dev/core/src/Particles/IParticleSystem.ts:33-215](). The abstraction starts with `BaseParticleSystem`, an abstract base providing core features like blend modes and color gradients [packages/dev/core/src/Particles/baseParticleSystem.ts:5-8](). Its lightweight subclass `ThinParticleSystem` offers a minimal framework for simpler particle use-cases [packages/dev/core/src/Particles/thinParticleSystem.ts:1-1]().

The primary concrete classes representing particle systems are structured as follows:

### Title: Particle System Class Inheritance Hierarchy
```mermaid
graph TD
    IParticleSystem["IParticleSystem"] --> BaseParticleSystem["BaseParticleSystem"]
    BaseParticleSystem --> ThinParticleSystem["ThinParticleSystem"]
    BaseParticleSystem --> GPUParticleSystem["GPUParticleSystem"]
    ThinParticleSystem --> ParticleSystem["ParticleSystem"]

    GPUParticleSystem -.-> IGPUParticleSystemPlatform["IGPUParticleSystemPlatform"]
    IGPUParticleSystemPlatform --> WebGL2ParticleSystem["WebGL2ParticleSystem"]
    IGPUParticleSystemPlatform --> ComputeShaderParticleSystem["ComputeShaderParticleSystem"]

    subgraph "Emitter Types and Node-Based Logic"
        IParticleEmitterType["IParticleEmitterType"]
        NodeParticleSystemSet["NodeParticleSystemSet"]
    end

    ParticleSystem -.-> IParticleEmitterType
    ParticleSystem -.-> NodeParticleSystemSet
```

This diagram illustrates the hierarchy and some relationships between the CPU and GPU particle systems, their interfaces, and the node-based system container.

**Sources:**  
[packages/dev/core/src/Particles/IParticleSystem.ts:33-215](),  
[packages/dev/core/src/Particles/baseParticleSystem.ts:5-8](),  
[packages/dev/core/src/Particles/thinParticleSystem.ts:1-1](),  
[packages/dev/core/src/Particles/particleSystem.ts:5-8](),  
[packages/dev/core/src/Particles/gpuParticleSystem.ts:1-4](),  
[packages/dev/core/src/Particles/computeShaderParticleSystem.ts:1-10](),  
[packages/dev/core/src/Particles/webgl2ParticleSystem.ts:5-11](),  
[packages/dev/core/src/Particles/IGPUParticleSystemPlatform.ts:1-28]().

---

## CPU and GPU Particle Systems

Babylon.js splits particle system implementations based on the processing location for particle animation updates:

- **CPU Particle System (`ParticleSystem`)** handles particle updates entirely on the main JavaScript thread [packages/dev/core/src/Particles/particleSystem.ts:5-8](). This approach favors flexibility and compatibility but has performance limits on very high particle counts.

- **GPU Particle System (`GPUParticleSystem`)** offloads particle updates and animations to the GPU for highly performant simulations.  
  - **WebGL2ParticleSystem** utilizes WebGL2's Transform Feedback mechanism for GPU updates [packages/dev/core/src/Particles/webgl2ParticleSystem.ts:5-11]().  
  - **ComputeShaderParticleSystem** is a WebGPU implementation using compute shaders to execute particle update logic in shaders defined in WGSL (`gpuUpdateParticles.compute.fx`) [packages/dev/core/src/Particles/computeShaderParticleSystem.ts:1-10](), [packages/dev/core/src/ShadersWGSL/gpuUpdateParticles.compute.fx:1-218]().

Both CPU and GPU systems rely on a variety of emitter types that define particle emission volumes and initial directions. These built-in emitters include box, sphere (and directed sphere), cone, cylinder (and directed cylinder), hemispheric, point, and mesh emitters [packages/dev/core/src/Particles/IParticleSystem.ts:5-17](), with convenient factory functions to instantiate them [packages/dev/core/src/Particles/particleSystem.functions.ts:12-117]().

### Title: Emitter Type Relationships and Implementations
```mermaid
graph LR
    ParticleSystem["ParticleSystem"] --> EmitterTypes["IParticleEmitterType"]
    GPUParticleSystem["GPUParticleSystem"] --> WebGL2ParticleSystem["WebGL2ParticleSystem"]
    GPUParticleSystem --> ComputeShaderParticleSystem["ComputeShaderParticleSystem"]
    EmitterTypes --> BoxParticleEmitter["BoxParticleEmitter"]
    EmitterTypes --> SphereParticleEmitter["SphereParticleEmitter / SphereDirectedParticleEmitter"]
    EmitterTypes --> ConeParticleEmitter["ConeParticleEmitter / ConeDirectedParticleEmitter"]
    EmitterTypes --> CylinderParticleEmitter["CylinderParticleEmitter / CylinderDirectedParticleEmitter"]
    EmitterTypes --> HemisphericParticleEmitter["HemisphericParticleEmitter"]
    EmitterTypes --> PointParticleEmitter["PointParticleEmitter"]
    EmitterTypes --> MeshParticleEmitter["MeshParticleEmitter"]
```

For detailed comparisons, performance considerations, and implementation details, see the child page [CPU and GPU Particle Systems](#11.1).

**Sources:**  
[packages/dev/core/src/Particles/particleSystem.ts:5-8](),  
[packages/dev/core/src/Particles/gpuParticleSystem.ts:1-4](),  
[packages/dev/core/src/Particles/computeShaderParticleSystem.ts:1-10](),  
[packages/dev/core/src/Particles/webgl2ParticleSystem.ts:5-11](),  
[packages/dev/core/src/ShadersWGSL/gpuUpdateParticles.compute.fx:1-218](),  
[packages/dev/core/src/Particles/particleSystem.functions.ts:12-117](),  
[packages/dev/core/src/Particles/IParticleSystem.ts:5-17]().

---

## Node Particle System

The Node Particle System introduces a graph-based approach to author complex particle behaviors visually via a node editor interface. Instead of manually writing code or setting static properties, users compose particle behavior by connecting specialized blocks representing logic, math, and emitters.

- **NodeParticleSystemSet** acts as a container for a graph-defined particle system composed of interconnected node blocks. It can also convert legacy particle systems into this node-based format.

- **Blocks** are functional units such as `SystemBlock` (the main node managing the system), `CreateParticleBlock` (particle initialization), and various update or shape blocks for position, color, physics, and velocity.

- **Editor UI Integration**: The `BlockTools` class maps string identifiers to block classes, supporting dynamic block creation in the editor. The `NodeListComponent` provides the UI component listing blocks, tooltips, and categories.

For detailed usage, custom block creation, and the Node Particle Editor tool, see the child page [Node Particle System](#11.2).

**Sources:**  
[packages/dev/core/src/Particles/Node/nodeParticleSystemSet.helper.ts:81-109](),  
[packages/dev/core/src/Particles/Node/Blocks/index.ts:1-42](),  
[packages/dev/core/src/Particles/Node/Blocks/systemBlock.ts:5-8]()

---

## Summary of Key Classes and Interfaces

| Class / Interface               | Purpose / Responsibility                                   | Source / Location                                                  |
| ------------------------------ | ---------------------------------------------------------- | ----------------------------------------------------------------- |
| `IParticleSystem`               | Core interface defining particle system properties          | [packages/dev/core/src/Particles/IParticleSystem.ts:33-215]()     |
| `BaseParticleSystem`            | Abstract base with common particle system functionality      | [packages/dev/core/src/Particles/baseParticleSystem.ts:5-8]()     |
| `ThinParticleSystem`            | Lightweight subclass stripping non-essential logic          | [packages/dev/core/src/Particles/thinParticleSystem.ts:1-1]()     |
| `ParticleSystem`                | CPU-based particle system implementation                     | [packages/dev/core/src/Particles/particleSystem.ts:5-8]()         |
| `GPUParticleSystem`             | Abstract GPU-based system                                    | [packages/dev/core/src/Particles/gpuParticleSystem.ts:1-4]()      |
| `WebGL2ParticleSystem`          | GPU system using WebGL2 transform feedback                   | [packages/dev/core/src/Particles/webgl2ParticleSystem.ts:5-11]()  |
| `ComputeShaderParticleSystem`  | GPU system using WebGPU and compute shaders                  | [packages/dev/core/src/Particles/computeShaderParticleSystem.ts:1-10]()|
| `IParticleEmitterType`          | Interface and implementations for particle emitters         | [packages/dev/core/src/Particles/IParticleSystem.ts:6-17]()       |

**Sources:**  
All sources listed above.

---

This overview page introduces the particle systems architecture and main components in Babylon.js. Detailed technical explanations and usage samples are available on the following child pages:

- [CPU and GPU Particle Systems](#11.1)  
- [Node Particle System](#11.2)

---

