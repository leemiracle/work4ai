<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · extra page Kart Visual Effects · fetched 2026-11-12 -->

# Kart Visual Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/stk_config.xml
- src/config/stk_config.cpp
- src/config/stk_config.hpp
- src/graphics/material.cpp
- src/graphics/material.hpp
- src/graphics/material_manager.cpp
- src/graphics/material_manager.hpp
- src/graphics/particle_emitter.cpp
- src/graphics/particle_emitter.hpp
- src/graphics/particle_kind.cpp
- src/graphics/particle_kind.hpp
- src/karts/abstract_kart.cpp
- src/karts/abstract_kart.hpp
- src/karts/kart.cpp
- src/karts/kart.hpp
- src/karts/kart_gfx.cpp
- src/karts/kart_gfx.hpp
- src/karts/kart_model.cpp
- src/karts/kart_model.hpp
- src/karts/kart_properties.cpp
- src/karts/kart_properties.hpp

</details>



This document describes the visual effects system for karts in SuperTuxKart. It covers particle effects, animation effects, and other visual feedback systems related to kart actions like skidding, nitro, and terrain interaction. For information about kart physics, see [Kart Physics](#3.1.1).

## Overview

Kart visual effects provide visual feedback for player actions and game events. They include particle systems (like nitro flames, skid marks), model animations, and other graphical enhancements that make the game more visually engaging and provide important gameplay feedback.

```mermaid
flowchart TD
    subgraph "Kart Visual Effects"
        KartGFX["KartGFX<br>Manages all particle effects"]
        ParticleEmitters["ParticleEmitters<br>Creates and controls particles"]
        SpeedWeightedObjs["SpeedWeightedObjects<br>Speed-affected model parts"]
        HeadlightObjs["HeadlightObjects<br>Kart headlights"]
        Animations["KartModel Animations<br>Steering, winning, etc."]
    end
    
    KartGFX --> ParticleEmitters
    KartModel --> SpeedWeightedObjs
    KartModel --> HeadlightObjs
    KartModel --> Animations
    
    Kart --> KartGFX
    Kart --> KartModel
```

Sources: [src/karts/kart_gfx.hpp:51-55](), [src/karts/kart_model.hpp:88-88](), [src/karts/kart_model.hpp:118-154]()

## Primary Components

### KartGFX

The `KartGFX` class is the central manager for all particle effects associated with a kart. It handles the creation, updating, and deletion of various particle emitters based on kart actions.

```mermaid
classDiagram
    class KartGFX {
        -AbstractKart* m_kart
        -ParticleEmitter* m_all_emitters[KGFX_COUNT]
        -scene::ISceneNode* m_nitro_light
        -scene::ISceneNode* m_skidding_light_1
        -scene::ISceneNode* m_skidding_light_2
        -int m_skid_level
        +KartGFX(AbstractKart*, bool)
        +~KartGFX()
        +updateGraphics(float dt)
        +updateNitroGraphics(bool)
        +updateSkiddingEffects(float dt)
        +reset()
    }
```

Sources: [src/karts/kart_gfx.hpp:42-140](), [src/karts/kart_gfx.cpp:41-101]()

### KartModel

`KartModel` manages the 3D model representation of the kart, including:
- Wheel animations
- Speed-weighted objects (parts of the model that animate based on kart speed)
- Headlight objects
- Animation states for various kart actions (steering, winning, etc.)

### ParticleEmitter

The `ParticleEmitter` class creates and manages particle systems. It uses a `ParticleKind` to define the appearance and behavior of particles.

```mermaid
classDiagram
    class ParticleEmitter {
        -STKParticle* m_node
        -scene::IParticleEmitter* m_emitter
        -const ParticleKind* m_particle_type
        -Vec3 m_position
        -float m_min_rate
        -float m_max_rate
        +ParticleEmitter(ParticleKind*, Vec3, ...)
        +~ParticleEmitter()
        +setParticleType(ParticleKind*)
        +setCreationRateRelative(float)
        +setCreationRateAbsolute(float)
        +setPosition(Vec3)
    }
```

Sources: [src/graphics/particle_emitter.hpp:43-90](), [src/graphics/particle_emitter.cpp:39-113]()

### Material System Integration

Particle effects often use the material system for rendering. Materials define properties like textures, transparency, and other visual characteristics.

## Effect Types

### Nitro Effects

When a kart uses nitro, multiple visual effects are triggered:

1. **Nitro Flames**: Particle emitters create fire effects at the back of the kart
2. **Nitro Light**: A colored light source provides dynamic lighting
3. **Nitro Sound**: Accompanied by audio feedback

```
KartGFX::updateNitroGraphics(bool is_active)
```

Sources: [src/karts/kart_gfx.cpp:167-219]()

### Skidding Effects

When a kart is skidding, these effects are shown:

1. **Skid Marks**: Persistent marks on the track surface
2. **Skid Particles**: Dust or smoke particles based on the terrain
3. **Skidding Lights**: Colored light effects depending on skid level
4. **Wheel Effects**: Wheel motion is adjusted to reflect skidding

```
KartGFX::updateSkiddingEffects(float dt)
```

Sources: [src/karts/kart_gfx.cpp:221-287]()

### Terrain-Based Effects

Different surfaces generate different particle effects when driving over them:

1. **Material-defined particles**: Materials can specify particle effects on contact
2. **Conditional emission**: Effects can be triggered on "drive" or "skid" conditions

```mermaid
flowchart TD
    Kart["Kart"] --> DetectTerrain["Detect Terrain Material"]
    DetectTerrain --> TerrainHasEffect{"Material has<br>particle effect?"}
    TerrainHasEffect -->|Yes| ApplyEffect["Create appropriate<br>particle effect"]
    TerrainHasEffect -->|No| NoEffect["No special effect"]
```

Sources: [src/graphics/material.cpp:699-764](), [src/karts/kart.cpp:285-288]()

### Other Visual Effects

- **Zipper Effects**: Visual feedback when hitting a zipper
- **Collision Effects**: Particles when hitting objects or other karts
- **Flying/Jumping**: Animation changes during jumps
- **Explosion Effects**: When a kart is blown up

## Speed-Weighted Objects

`SpeedWeightedObject` represents objects whose properties are influenced by the kart's speed:

- Animation strength based on speed
- Animation speed based on speed
- Usually used for spinning wheels and other moving kart parts

```mermaid
classDiagram
    class SpeedWeightedObject {
        +scene::IAnimatedMesh* m_model
        +scene::IAnimatedMeshSceneNode* m_node
        +core::matrix4 m_location
        +std::string m_name
        +std::string m_bone_name
        +Properties m_properties
    }
    
    class Properties {
        +float m_strength_factor
        +float m_speed_factor
        +MovingTexture* m_moving_texture
        +loadFromXMLNode(XMLNode*)
    }
    
    SpeedWeightedObject *-- Properties
```

Sources: [src/karts/kart_model.hpp:44-88](), [src/karts/kart_model.cpp:62-85]()

## Kart Animation System

The kart model supports various animations for different states:

- **Steering Animations**: Left/right steering
- **Victory/Defeat Animations**: For race results
- **Jump Animations**: When kart is airborne
- **Explosion Animations**: When hit by weapons

Animations are frame-based, with specific frames defined in the kart XML configuration.

Sources: [src/karts/kart_model.cpp:161-189]()

## Configuration and Customization

### XML Configuration

Kart visual effects can be customized through various XML files:

1. **Kart XML**: Defines model, animations, speed-weighted objects, etc.
2. **Materials XML**: Defines particle effects for different materials
3. **STK Config**: Global parameters affecting visual effects

Example from kart XML:
```xml
<animations left="25" straight="35" right="43" />
<speed-weighted-objects>
  <object name="wheel-front-left.b3d" strength-factor="0.05" />
</speed-weighted-objects>
```

### Material-Defined Effects

Materials can define particle effects to be created when:
- A kart drives over the material
- A kart skids on the material
- A kart collides with the material

Sources: [src/graphics/material.cpp:699-764]()

## Implementation Details

### Effect Creation and Management

1. When a kart is created, it creates a `KartGFX` instance
2. `KartGFX` creates various `ParticleEmitter` instances for different effects
3. `KartGFX::updateGraphics()` is called each frame to update all effects
4. Effect properties (position, intensity) are updated based on kart state
5. Effects are activated/deactivated based on kart actions

### Effect Rendering

Particle effects in SuperTuxKart utilize the Irrlicht engine's particle system:

1. `STKParticle` extends Irrlicht's particle system
2. Different emitter types (point, box, sphere) shape the particle distribution
3. Material system provides textures and rendering properties
4. Dynamic lights add illumination for some effects (nitro, skidding)

Sources: [src/graphics/particle_emitter.cpp:179-340]()

## Integration with Game State

Kart visual effects are tightly integrated with the game state:

1. **Physics Integration**: Effects react to kart speed, position, and movement
2. **Gameplay Events**: Special effects for items, collisions, and race events
3. **Terrain Interaction**: Different effects based on track surface
4. **Skill-Based Feedback**: Visual cues for actions like successful drifting

Sources: [src/karts/kart.cpp:136-189](), [src/karts/kart.cpp:826-852]()

## Optimization Considerations

- Particle effects are optimized for performance with configurable limits
- `skid-marks max-number="500" fadeout-time="60"` in `stk_config.xml` controls skid mark limits
- Less important effects are disabled in split-screen mode to maintain performance
- Effects can be scaled based on graphics settings

Sources: [data/stk_config.xml:206-207]()

---

