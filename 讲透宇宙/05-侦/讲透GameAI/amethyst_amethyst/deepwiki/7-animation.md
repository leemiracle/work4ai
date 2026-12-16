<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 7 Animation · fetched 2026-11-12 -->

# Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_animation/src/bundle.rs
- amethyst_animation/src/lib.rs
- amethyst_animation/src/material.rs
- amethyst_animation/src/resources.rs
- amethyst_animation/src/skinning/resources.rs
- amethyst_animation/src/skinning/systems.rs
- amethyst_animation/src/sprite.rs
- amethyst_animation/src/systems/control.rs
- amethyst_animation/src/systems/mod.rs
- amethyst_animation/src/systems/sampling.rs
- amethyst_animation/src/transform.rs
- amethyst_animation/src/util.rs
- examples/animation/main.rs
- examples/arc_ball_camera/main.rs
- examples/asset_loading/main.rs
- examples/custom_game_data/main.rs
- examples/custom_ui/main.rs
- examples/fly_camera/main.rs
- examples/material/main.rs
- examples/prefab/main.rs
- examples/renderable/main.rs
- examples/sphere/main.rs
- examples/spotlights/main.rs

</details>



The Animation system in Amethyst provides a framework for animating various properties of game entities using interpolation techniques. It supports animations for transforms (position, rotation, scale), materials, sprites, and skeletal animations via vertex skinning. This page explains the core concepts, architecture, and usage of the animation system.

Sources: [amethyst_animation/src/lib.rs:1-47](), [examples/animation/main.rs:1-40]()

## Core Concepts

### Animation and Sampler

An Animation in Amethyst is a collection of Samplers that work together as a unit. Each Sampler defines animation for a specific property (channel) of a component.

```mermaid
classDiagram
    class Animation {
        +nodes: Vec~(usize, Channel, Handle~Sampler~)~
        +new_single(index, channel, sampler)
        +add(node_index, channel, sampler)
    }
    
    class Sampler {
        +input: Vec~f32~ // Time keyframes
        +output: Vec~T~ // Values at keyframes  
        +function: InterpolationFunction
    }
    
    Animation --> Sampler : contains
```

- **Animation**: Defines a complete animation by connecting node indices (in a hierarchy) to samplers
- **Sampler**: Contains keyframe times (`input`), values at those times (`output`), and an interpolation function that determines how to blend between keyframes

Sources: [amethyst_animation/src/resources.rs:220-286](), [amethyst_animation/src/resources.rs:60-100]()

### Animation Sampling

Components that can be animated must implement the `AnimationSampling` trait, which defines how animation values are applied to a component.

```mermaid
classDiagram
    class AnimationSampling {
        <<trait>>
        +type Primitive
        +type Channel
        +apply_sample(channel, data, buffer)
        +current_sample(channel)
        +default_primitive(channel)
        +blend_method(channel)
    }
    
    class Transform {
        +implements AnimationSampling
        +Channel: TransformChannel
        +Primitive: SamplerPrimitive~f32~
    }
    
    class Material {
        +implements AnimationSampling
        +Channel: MaterialChannel
        +Primitive: MaterialPrimitive
    }
    
    class SpriteRender {
        +implements AnimationSampling
        +Channel: SpriteRenderChannel
        +Primitive: SpriteRenderPrimitive
    }
    
    AnimationSampling <|-- Transform
    AnimationSampling <|-- Material
    AnimationSampling <|-- SpriteRender
```

Sources: [amethyst_animation/src/resources.rs:32-57](), [amethyst_animation/src/transform.rs:1-81](), [amethyst_animation/src/material.rs:1-178](), [amethyst_animation/src/sprite.rs:1-135]()

### Control Structures

Amethyst provides several structures for managing and controlling animations:

- **AnimationSet**: Maps identifiers to animation handles for an entity
- **AnimationControlSet**: Contains all currently running animations for an entity
- **SamplerControlSet**: Manages active samplers for a specific component

Sources: [amethyst_animation/src/resources.rs:687-925](), [amethyst_animation/src/resources.rs:377-548]()

### Animation Hierarchy

For animations that target multiple entities (like skeletal animations), the `AnimationHierarchy` structure maps node indices to entity IDs.

```mermaid
graph TD
    A["AnimationHierarchy"] --> B["Entity Map (indices → entities)"]
    C["Animation"] --> D["(index 0, channel, sampler)"]
    C --> E["(index 1, channel, sampler)"]
    C --> F["(index 2, channel, sampler)"]
    
    D --> G["Entity #1 (via hierarchy)"]
    E --> H["Entity #2 (via hierarchy)"]
    F --> I["Entity #3 (via hierarchy)"]
```

Sources: [amethyst_animation/src/resources.rs:129-189]()

## System Architecture

The animation system consists of three main components:

### Overall Architecture

```mermaid
graph TD
    A["AnimationBundle"] --> B["AnimationControlSystem"]
    A --> C["SamplerInterpolationSystem"]
    D["VertexSkinningBundle"] --> E["VertexSkinningSystem"]
    
    B --> F["AnimationControlSet Components"]
    F --> G["SamplerControlSet Components"]
    C --> G
    G --"Apply animations"--> H["Target Components (Transform, Material, etc.)"]
    
    E --> I["Joint Components"]
    E --> J["Skin Components"]
    I --> K["Transform Components"]
    J --> L["Mesh Entities"]
```

Sources: [amethyst_animation/src/bundle.rs:1-102](), [amethyst_animation/src/systems/control.rs:1-653](), [amethyst_animation/src/systems/sampling.rs:1-263](), [amethyst_animation/src/skinning/systems.rs:1-133]()

### AnimationControlSystem

This system processes `AnimationControlSet` components and creates `SamplerControlSet` components based on the animations being played.

Key responsibilities:
- Initialize new animations
- Start, pause, and abort animations
- Manage animation playback rates
- Handle animation completion and looping

Sources: [amethyst_animation/src/systems/control.rs:22-217]()

### SamplerInterpolationSystem

This system processes `SamplerControlSet` components and applies the interpolated values to target components.

Key responsibilities:
- Interpolate between keyframes based on time
- Handle different interpolation functions
- Apply interpolated values to target components
- Blend multiple animations if supported

Sources: [amethyst_animation/src/systems/sampling.rs:30-145]()

### VertexSkinningSystem

This system handles skeletal animations by transforming vertices based on joint transforms.

Key responsibilities:
- Calculate joint matrices based on current transforms
- Apply joint matrices to meshes
- Handle binding between skeletons and meshes

Sources: [amethyst_animation/src/skinning/systems.rs:22-133]()

## Animation Flow

```mermaid
sequenceDiagram
    participant User as Game Code
    participant ACS as AnimationControlSet
    participant ACSys as AnimationControlSystem
    participant SCS as SamplerControlSet
    participant SIS as SamplerInterpolationSystem
    participant Comp as Target Component
    
    User->>ACS: add_animation(id, animation, end_control, rate)
    ACS->>ACSys: process animation control
    ACSys->>SCS: create SamplerControl objects
    
    User->>ACS: start()/pause()/toggle()/abort()
    ACS->>SCS: update sampler state
    
    SIS->>SCS: interpolate samplers based on time
    SCS->>Comp: apply_sample(channel, value)
```

Sources: [amethyst_animation/src/systems/control.rs:264-286](), [amethyst_animation/src/systems/sampling.rs:86-145]()

## Supported Animation Types

### Transform Animations

Transform animations allow you to animate the position, rotation, and scale of entities.

```rust
// Available channels for Transform
enum TransformChannel {
    Translation, // Position in 3D space
    Rotation,    // Orientation in 3D space
    Scale        // Size in 3D space
}
```

Sources: [amethyst_animation/src/transform.rs:16-25]()

### Material Animations

Material animations allow you to animate various properties of materials, such as textures and UV offsets.

```rust
// Available channels for Material
enum MaterialChannel {
    AlbedoTexture,
    EmissionTexture,
    NormalTexture,
    MetallicRoughnessTexture,
    AmbientOcclusionTexture,
    CavityTexture,
    UvOffset
}
```

Sources: [amethyst_animation/src/material.rs:84-101]()

### Sprite Animations

Sprite animations allow you to animate sprite sheets and sprite indices.

```rust
// Available channels for SpriteRender
enum SpriteRenderChannel {
    SpriteSheet, // Switch between sprite sheets
    SpriteIndex  // Switch between sprites in a sheet
}
```

Sources: [amethyst_animation/src/sprite.rs:66-73]()

### Skeletal Animations (Vertex Skinning)

Skeletal animations use joints and skins to deform meshes based on skeleton movements.

Key components:
- **Joint**: Attached to entities with transforms, forming the skeleton
- **Skin**: Contains information about how vertices deform based on joint movements

```mermaid
graph TD
    A["VertexSkinningSystem"] --> B["Joint Components"]
    A --> C["Skin Components"]
    B --> D["Transform Components"]
    C --> E["Mesh Entities"]
    F["Animation"] --> G["Joint Transforms"]
    G --> A
```

Sources: [amethyst_animation/src/skinning/resources.rs:13-96](), [amethyst_animation/src/skinning/systems.rs:22-133]()

## Using the Animation System

### Creating Animations

Here's an example of creating a simple transform animation:

```rust
// Create a sampler with three keyframes
let sampler = loader.load_from_data(
    Sampler::<SamplerPrimitive<f32>> {
        input: vec![0., 1., 2.],
        output: vec![
            SamplerPrimitive::Vec3([0., 0., 0.]),
            SamplerPrimitive::Vec3([2., 3., 0.]),
            SamplerPrimitive::Vec3([1., 2., 3.]),
        ],
        function: InterpolationFunction::Linear,
    },
    (),
    &resources.get::<ProcessingQueue<Sampler<SamplerPrimitive<f32>>>>().unwrap(),
);

// Create an animation using the sampler for a translation channel
let animation = loader.load_from_data(
    Animation::<Transform>::new_single(0, TransformChannel::Translation, sampler),
    (),
    &resources.get().unwrap(),
);

// Add to an animation set
let mut animation_set: AnimationSet<AnimationId, Transform> = AnimationSet::new();
animation_set.insert(AnimationId::Test, animation);
```

Sources: [examples/animation/main.rs:129-153]()

### Controlling Animations

Animations are controlled using `AnimationControlSet`:

```rust
// Get the animation control set for an entity
let control_set = get_animation_set::<AnimationId, Transform, World>(
    world,
    &mut buffer,
    entity,
).unwrap();

// Start an animation (with looping)
control_set.add_animation(
    AnimationId::Test,
    &animation,
    EndControl::Loop(None),
    1.0,
    AnimationCommand::Start,
);

// Pause an animation
control_set.pause(&AnimationId::Test);

// Resume a paused animation
control_set.start(&AnimationId::Test);

// Toggle between playing and paused
control_set.toggle(&AnimationId::Test);

// Change playback speed
control_set.set_rate(&AnimationId::Test, 0.5);

// Abort an animation
control_set.abort(&AnimationId::Test);
```

Sources: [examples/animation/main.rs:346-400](), [amethyst_animation/src/resources.rs:708-872]()

### Animation Bundle Setup

To use animations in your game, you need to add the `AnimationBundle` to your game data:

```rust
// Add animation bundle to game data
game_data.add_bundle(
    AnimationBundle::<AnimationId, Transform>::default()
);
```

Sources: [examples/animation/main.rs:330-331]()

### Example Usage

The animation example in the Amethyst repository demonstrates creating and controlling a simple animation for a sphere:

```rust
// Add animation to an entity
let sphere = world.push((
    Transform::default(),
    mesh,
    material,
    animation_set
));

// Handle user input to control animation
if is_key_down(&event, VirtualKeyCode::Space) {
    add_animation(
        world,
        resources,
        sphere,
        AnimationId::Test,
        1.0,
        None,
        true,
    );
}
```

The example supports:
- Starting/stopping animations with Space
- Changing animation speed with F/H/V keys
- Stepping through animations with arrow keys
- Chaining multiple animations with the D key

Sources: [examples/animation/main.rs:153-154](), [examples/animation/main.rs:166-207]()

## Advanced Features

### Animation Blending

The animation system supports blending multiple animations when the target component implements a blend method. This is particularly useful for smooth transitions between animations.

### Deferred Animations

Animations can be started with delays or set to begin after other animations complete:

```rust
// Start second animation after first animation
control_set.add_deferred_animation(
    AnimationId::Rotate,
    &animation,
    EndControl::Normal,
    rate,
    AnimationCommand::Start,
    AnimationId::Translate,
    DeferStartRelation::End,
);

// Start third animation partway through second animation
control_set.add_deferred_animation(
    AnimationId::Scale,
    &animation,
    EndControl::Normal,
    rate,
    AnimationCommand::Start,
    AnimationId::Rotate,
    DeferStartRelation::Start(0.666),
);
```

Sources: [examples/animation/main.rs:189-206](), [amethyst_animation/src/resources.rs:656-665]()

### Animation End Control

The animation system provides several options for what happens when an animation ends:

```rust
enum EndControl {
    // Loop a specific number of times (None = infinite)
    Loop(Option<u32>),
    // Return to rest state when done
    Normal,
    // Remain at the final frame
    Stay,
}
```

Sources: [amethyst_animation/src/resources.rs:330-338]()

---

