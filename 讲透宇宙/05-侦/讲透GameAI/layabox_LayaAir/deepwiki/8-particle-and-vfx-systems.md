<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 8 Particle and VFX Systems · fetched 2026-11-12 -->

# Particle and VFX Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/d3/core/scene/SceneRenderManager.ts
- src/layaAir/laya/particle/d3/ShurikenParticleData.ts
- src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts
- src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts
- src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts
- src/layaAir/laya/particle/d3/module/Emission.ts

</details>



LayaAir provides a comprehensive particle effects and visual-effect architecture spanning both 3D and 2D rendering pipelines, as well as a data-driven VFX graph system. These subsystems allow for the creation of complex visual effects like fire, smoke, magical trails, and modular GPU-driven animations by simulating large numbers of particles and geometries controlled by mathematical modules and expressions.

## High-Level Architecture

The VFX and particle features are divided into three primary subsystems depending on the rendering context and data-driven needs:

### 3D Shuriken Particle System
The 3D system, known as **Shuriken**, is designed for spatial particle effects within a 3D scene. It utilizes GPU instancing (`ShurikenParticleInstanceSystem`) [src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts:28]() and specialized geometry elements (`ShurikenParticleSystem`) [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:65]() to render thousands of particles efficiently under `ShurikenParticleRenderer` [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37]().
- **Details**: For technical architecture, modules (Emission, VelocityOverLifetime, RotationOverLifetime), and GPU instancing, see **[3D Particle System (ShuriKen)](#8.1)**.

### 2D Particles and Trail Rendering
The 2D system integrates particle emitters and trails directly into the 2D display and rendering pipelines, utilizing `ShurikenParticle2DSystem`, `ShurikenParticle2DRenderer`, `Trail2DRender`, and 3D trail components (`TrailRenderer`, `TrailGeometry`) for dynamic ribbons and lines.
- **Details**: For 2D integration, trail geometry, and line renderers, see **[2D Particles and Trail Rendering](#8.2)**.

### VFX Graph System
The data-driven `laya/vfx` module provides a modular visual-effect graph pipeline (`VisualEffect`, `VFXAsset`, `VFXRenderer`) supporting spawner tasks, custom shader expression evaluation, billboard/line geometries, and static-mesh particle systems.
- **Details**: For graph asset parsing, spawner tasks, and expression evaluation, see **[VFX Graph System](#8.3)**.

## Core Entity Mapping

The following diagram associates the natural language concepts of the particle and VFX systems with their specific implementation classes and data structures in the codebase.

**System Entity Relationship**
```mermaid
graph TD
    subgraph "Logic & Control"
        S3D["ShurikenParticleSystem"]
        S2D["ShurikenParticle2DSystem"]
        VE["VisualEffect"]
    end

    subgraph "Rendering Drivers"
        SPR["ShurikenParticleRenderer"]
        S2DR["ShurikenParticle2DRenderer"]
        VFXR["VFXRenderer"]
        T2DR["Trail2DRender"]
    end

    subgraph "Data Structures & Assets"
        SPD["ShurikenParticleData"]
        EMI["Emission"]
        VA["VFXAsset"]
        TG["TrailGeometry"]
    end

    S3D --> SPR
    S2D --> S2DR
    VE --> VFXR
    VE --> VA
    S3D --> EMI
    S3D -.-> SPD
    T2DR --> TG
```
Sources: [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:65-108](), [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37-94](), [src/layaAir/laya/particle/d3/module/Emission.ts:8-22](), [src/layaAir/laya/particle/d3/ShurikenParticleData.ts:22-30]()

## Rendering Pipeline Integration

Particle systems and VFX modules interface with the rendering engine through specialized geometry elements, vertex declarations, and `ShaderData` uniform configurations. They leverage `ShaderDefine` flags to enable or disable specific module calculations on the GPU.

**Code-to-Render Pipeline Bridge**
```mermaid
graph LR
    subgraph "Entity Space"
        SPR["ShurikenParticleRenderer"]
        S2DR["ShurikenParticle2DRenderer"]
        VFXR["VFXRenderer"]
    end

    subgraph "Driver Space"
        ISD["ShaderData"]
        RE["RenderElement"]
    end

    subgraph "GPU Space"
        DT["DrawType"]
        MT["MeshTopology"]
        VB["VertexBuffer3D"]
    end

    SPR --> ISD
    S2DR --> RE
    VFXR --> RE
    ISD --> VB
    RE --> DT
    RE --> MT
```
Sources: [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:107-151](), [src/layaAir/laya/particle/d3/ShurikenParticleInstanceSystem.ts:28-51]()

## Common Module Features

Both particle and VFX systems rely on modular structures to govern behavior over time, such as emission rates, life cycles, and shape bounding volumes.

| Subsystem | Core Component | Render Node | Key Modules / Features |
| :--- | :--- | :--- | :--- |
| **3D Shuriken** | `ShurikenParticleSystem` [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:65]() | `ShurikenParticleRenderer` [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37]() | Emission, VelocityOverLifetime, ColorOverLifetime, SizeOverLifetime, RotationOverLifetime, Shape |
| **2D & Trails** | `ShurikenParticle2DSystem` | `ShurikenParticle2DRenderer`, `Trail2DRender` | 2D Shuriken modules, `TrailGeometry`, `Line2DRender` |
| **VFX Graph** | `VisualEffect` | `VFXRenderer` | `VFXAsset`, spawner tasks, shader expression evaluation, billboard/line geometries |

Sources: [src/layaAir/laya/particle/d3/ShurikenParticleSystem.ts:65-131](), [src/layaAir/laya/particle/d3/ShurikenParticleRenderer.ts:37-57]()

## Child Pages

For deep technical details on implementation, shader integration, and specific rendering techniques, refer to the following sub-pages:

*   **[3D Particle System (ShuriKen)](#8.1)** — Document 3D particle system architecture including `ShurikenParticleSystem`, `ShurikenParticleRenderer`, particle modules, and instanced rendering via `SubMeshInstanceBatch`.
*   **[2D Particles and Trail Rendering](#8.2)** — Document the 2D particle system, particle 2D shaders, `Trail2DRender`, and `Trail3D` (`TrailRenderer`, `TrailGeometry`, `TrailFilter`).
*   **[VFX Graph System](#8.3)** — Document the `laya/vfx` module: `VisualEffect` component, `VFXAsset`, `VFXRenderer`, particle and static-mesh systems, and spawner tasks.

---

