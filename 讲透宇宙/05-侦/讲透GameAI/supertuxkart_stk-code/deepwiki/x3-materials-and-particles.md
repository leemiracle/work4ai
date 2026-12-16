<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · extra page Materials and Particles · fetched 2026-11-12 -->

# Materials and Particles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/graphics/material.cpp
- src/graphics/material.hpp
- src/graphics/material_manager.cpp
- src/graphics/material_manager.hpp
- src/graphics/particle_emitter.cpp
- src/graphics/particle_emitter.hpp
- src/graphics/particle_kind.cpp
- src/graphics/particle_kind.hpp
- src/karts/kart_gfx.cpp
- src/karts/kart_gfx.hpp

</details>



This page documents the Material system and Particle effects in SuperTuxKart. These systems are responsible for visual properties of surfaces and special effects like smoke, fire, and skid marks. For information about the overall rendering pipeline, see [Rendering Pipeline](#2.1.1).

## Overview

The Material and Particle systems handle two key aspects of SuperTuxKart's graphics:

1. **Material System**: Manages texture properties, shader selection, collision behavior, and gameplay effects associated with surfaces.
2. **Particle System**: Creates and controls visual effects like smoke, fire, nitro flames, and skid marks.

### System Architecture

```mermaid
graph TD
    subgraph "Material System"
        Material["Material"]
        MaterialManager["MaterialManager"]
        Material -- "managed by" --> MaterialManager
    end

    subgraph "Particle System"
        ParticleKind["ParticleKind"]
        ParticleEmitter["ParticleEmitter"]
        ParticleKind -- "used by" --> ParticleEmitter
    end

    subgraph "Integration"
        KartGFX["KartGFX"]
        Material -- "defines effects" --> ParticleKind
        KartGFX -- "creates/manages" --> ParticleEmitter
    end

    MaterialManager -- "provides" --> Material
    Material -- "references" --> ParticleKind
```

Sources: [src/graphics/material.hpp:20-401](), [src/graphics/material_manager.hpp:20-96](), [src/graphics/particle_kind.hpp:19-157](), [src/graphics/particle_emitter.hpp:19-109](), [src/karts/kart_gfx.hpp:19-126]()

## Material System

The Material system defines visual and physical properties of surfaces in the game, from road textures to special effect areas like zippers.

### Material Class

The `Material` class represents a single material with various properties. Each material can define:

- Visual properties (texture, shader type, transparency)
- Physical properties (tire adhesion, collision behavior)
- Special effects (zipper boosts, particle emissions)
- Sound effects when driving on the material

```mermaid
classDiagram
    class Material {
        -m_texture: ITexture*
        -m_texname: string
        -m_full_path: string
        -m_shader_name: string
        -m_collision_reaction: CollisionReaction
        -m_particles_effects[]: ParticleKind*
        +getTexture(): ITexture*
        +setMaterialProperties(): void
        +isDriveReset(): bool
        +isZipper(): bool
        +getCollisionReaction(): CollisionReaction
    }
    
    class CollisionReaction {
        <<enumeration>>
        NORMAL
        RESCUE
        PUSH_BACK
        PUSH_SOCCER_BALL
    }
    
    Material --> CollisionReaction
```

Sources: [src/graphics/material.hpp:47-397](), [src/graphics/material.cpp:60-1014]()

Materials are typically defined in XML files and loaded during game initialization. Key properties include:

- **Shader selection**: Different shaders for different visual effects (`solid`, `alphablend`, `additive`, etc.)
- **Collision behavior**: How karts interact with the material (normal, rescue, push back)
- **Zipper properties**: Speed boost parameters when driving over zipper materials
- **Surface properties**: Whether the material has high tire adhesion, affects gravity, or resets the kart

Example material properties that affect gameplay:

| Property | Description | Gameplay Effect |
|----------|-------------|----------------|
| `high-adhesion` | Provides better grip | Better handling on surface |
| `zipper` | Speed boost area | Temporary speed increase |
| `drive-reset` | Reset trigger | Kart is rescued when driving on it |
| `falling-effect` | Indicates a fall zone | Camera shows falling animation |
| `collision-reaction` | How collision is handled | Different responses (rescue, push) |

Sources: [src/graphics/material.cpp:111-163]()

### MaterialManager

The `MaterialManager` class manages a collection of materials, providing methods to load, find, and access them:

```mermaid
classDiagram
    class MaterialManager {
        -m_materials: vector~Material*~
        -m_shared_material_index: int
        -m_default_sp_materials: map~string, Material*~
        +loadMaterial(): void
        +getMaterial(string): Material*
        +getMaterialFor(ITexture*): Material*
        +addSharedMaterial(string): void
        +pushTempMaterial(string): bool
        +popTempMaterial(): void
    }
    
    MaterialManager o-- Material
```

Sources: [src/graphics/material_manager.hpp:44-91](), [src/graphics/material_manager.cpp:43-454]()

Materials are loaded in several ways:

1. **Shared materials**: Loaded from `materials.xml` at startup and maintained throughout the game
2. **Track-specific materials**: Loaded when a track is loaded and unloaded when the track ends
3. **Dynamic materials**: Created on-demand for special effects

The shared materials are permanent, while track-specific materials are temporary and removed when no longer needed.

Sources: [src/graphics/material_manager.cpp:259-346]()

## Particle System

The Particle system creates visual effects like smoke, fire, and nitro flames. It consists of particle definitions and emitters.

### ParticleKind

The `ParticleKind` class defines a type of particle with properties like size, color, lifetime, and behavior:

```mermaid
classDiagram
    class ParticleKind {
        -m_max_size: float
        -m_min_size: float
        -m_angle_spread: int
        -m_shape: EmitterShape
        -m_min_rate: int
        -m_max_rate: int
        -m_lifetime_min: int
        -m_lifetime_max: int
        -m_min_start_color: SColor
        -m_max_start_color: SColor
        -m_material_file: string
        +getShape(): EmitterShape
        +getMaterial(): Material*
        +getMinRate(): int
        +getMaxRate(): int
    }
    
    class EmitterShape {
        <<enumeration>>
        EMITTER_POINT
        EMITTER_SPHERE
        EMITTER_BOX
    }
    
    ParticleKind --> EmitterShape
    ParticleKind --> "1" Material
```

Sources: [src/graphics/particle_kind.hpp:30-153](), [src/graphics/particle_kind.cpp:30-249]()

Particle kinds are defined in XML files with parameters controlling:

- **Appearance**: Size, color, material/texture
- **Behavior**: Lifetime, velocity, scale changes
- **Emission**: Shape (point, box, sphere), rate, angle spread

Example particle properties:

| Property | Description |
|----------|-------------|
| `size min/max` | Minimum and maximum particle size |
| `lifetime min/max` | How long particles exist (in milliseconds) |
| `rate min/max` | Emission rate (particles per second) |
| `velocity x/y/z` | Movement direction and speed |
| `color min/max` | Start and end colors for color transitions |

Sources: [src/graphics/particle_kind.cpp:144-194]()

### ParticleEmitter

The `ParticleEmitter` class creates and manages particle effects, controlling their position, rate, and behavior:

```mermaid
classDiagram
    class ParticleEmitter {
        -m_node: STKParticle*
        -m_position: Vec3
        -m_emitter: IParticleEmitter*
        -m_particle_type: ParticleKind*
        -m_min_rate: float
        -m_max_rate: float
        +setCreationRateAbsolute(float): void
        +setCreationRateRelative(float): void
        +setPosition(Vec3): void
        +setParticleType(ParticleKind*): void
        +update(float): void
    }
    
    ParticleEmitter o-- ParticleKind
```

Sources: [src/graphics/particle_emitter.hpp:43-104](), [src/graphics/particle_emitter.cpp:39-354]()

Particle emitters are responsible for:

- Creating particles according to the ParticleKind definition
- Controlling the emission rate
- Positioning and orienting the particle system
- Updating particles over time

The emitter can dynamically adjust properties like:

- **Creation rate**: How many particles are emitted per second
- **Position**: Where particles are emitted
- **Emitter box size**: Area from which particles are emitted

Sources: [src/graphics/particle_emitter.cpp:166-288]()

## Integration with Kart Effects

The `KartGFX` class demonstrates how materials and particles integrate to create vehicle effects like nitro flames, skid marks, and terrain interactions.

```mermaid
classDiagram
    class KartGFX {
        -m_all_emitters: vector~ParticleEmitter*~
        -m_kart: AbstractKart*
        -m_skid_kind0: ParticleKind*
        -m_skid_kind1: ParticleKind*
        -m_skid_kind2: ParticleKind*
        -m_nitro_light: ISceneNode*
        -m_skidding_light_1: ISceneNode*
        -m_skidding_light_2: ISceneNode*
        +setSkidLevel(unsigned int): void
        +updateTerrain(ParticleKind*): void
        +updateNitroGraphics(float): void
        +setCreationRateRelative(KartGFXType, float): void
    }
    
    KartGFX o-- "many" ParticleEmitter
    KartGFX --> "1" AbstractKart
    KartGFX --> "3" ParticleKind
    
    class KartGFXType {
        <<enumeration>>
        KGFX_NITRO1
        KGFX_NITRO2
        KGFX_ZIPPER
        KGFX_TERRAIN
        KGFX_SKIDL
        KGFX_SKIDR
        KGFX_EXHAUST1
        KGFX_EXHAUST2
    }
    
    KartGFX --> KartGFXType
```

Sources: [src/karts/kart_gfx.hpp:42-126](), [src/karts/kart_gfx.cpp:41-624]()

KartGFX manages multiple particle emitters for different effects:

1. **Nitro effects**: Flames and smoke when using nitro powerup
2. **Skidding effects**: Smoke and sparks when drifting (with different levels)
3. **Terrain effects**: Dust or splashes based on the material being driven on
4. **Zipper effects**: Fire effect when using a zipper boost pad

Each effect is controlled by:
- Adjusting emission rates based on speed, nitro level, or skid level
- Positioning effects relative to the kart
- Selecting appropriate particle types based on conditions

Sources: [src/karts/kart_gfx.cpp:111-121](), [src/karts/kart_gfx.cpp:459-509]()

## Material-Driven Particle Effects

Materials can trigger particle effects in two main ways:

1. **Terrain effects**: When a kart drives on a material, it can generate particles (like dust or water)
2. **Collision effects**: When a kart collides with a material, it can trigger specific particles

The material defines which particle effect to use:

```mermaid
sequenceDiagram
    participant Material
    participant ParticleKind
    participant KartGFX
    participant ParticleEmitter
    
    Material->>ParticleKind: References via m_particles_effects
    KartGFX->>Material: Gets terrain material
    Material-->>KartGFX: Returns associated ParticleKind
    KartGFX->>ParticleEmitter: Updates with ParticleKind
    ParticleEmitter->>ParticleEmitter: Sets emitter properties
```

Sources: [src/graphics/material.cpp:698-764](), [src/karts/kart_gfx.cpp:395-435]()

Material XML files can define particle effects using elements like:

- `<particles>` with a `condition` attribute (skid, drive)
- `<collision-particles>` for effects when colliding with the material

The MaterialManager loads these definitions and associates the correct ParticleKind with each Material.

Sources: [src/graphics/material.cpp:366-393]()

## XML Configuration

Both materials and particles are defined in XML files:

### Material XML Structure

Materials are defined in `materials.xml` with syntax like:

```xml
<material name="zipper.png">
  <zipper duration="3.5" max-speed-increase="15.0" fade-out-time="3.0"/>
  <particles condition="drive">
    <spreading angle="25"/>
    <velocity x="0.0" y="0.003" z="0.015"/>
  </particles>
</material>
```

Key material attributes include shader properties, collision behavior, and special effects like zippers.

Sources: [src/graphics/material.cpp:61-396]()

### Particle XML Structure

Particles are defined in files like `nitro.xml` with syntax like:

```xml
<particles emitter="box">
  <spreading angle="15"/>
  <velocity x="0.0" y="0.001" z="0.003"/>
  <material file="nitroflame.png"/>
  <rate min="800" max="800"/>
  <lifetime min="100" max="100"/>
  <size min="0.35" max="0.45"/>
  <color min="255 255 255 255" max="255 255 255 255"/>
</particles>
```

These files define how particles look and behave, with the material system providing the textures.

Sources: [src/graphics/particle_kind.cpp:30-224]()

## Performance Considerations

Both material and particle systems have performance implications:

1. **Material complexity**: Shader choice affects rendering performance
2. **Particle count**: Emission rates and lifetimes affect the number of particles
3. **User settings**: Particle effects can be disabled or reduced in settings

The system provides ways to adjust performance:

- Dynamic creation rate based on player settings
- Skipping certain effects for AI karts
- Disabling effects when not needed

Sources: [src/graphics/particle_emitter.cpp:171-179](), [src/karts/kart_gfx.cpp:456-493]()

---

