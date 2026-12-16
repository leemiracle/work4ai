<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 8 Game Entities · fetched 2026-11-12 -->

# Game Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_core/src/named.rs
- amethyst_core/src/transform/bundle.rs
- amethyst_core/src/transform/components/mod.rs
- amethyst_core/src/transform/components/parent.rs
- amethyst_core/src/transform/components/transform.rs
- book/src/concepts/event-channel.md
- book/src/concepts/system.md
- book/src/controlling_system_execution/custom_game_data.md
- book/src/controlling_system_execution/state-specific_dispatcher.md
- book/src/input/handling_input.md
- book/src/pong-tutorial/pong-tutorial-01.md
- book/src/pong-tutorial/pong-tutorial-02.md
- book/src/pong-tutorial/pong-tutorial-03.md
- book/src/pong-tutorial/pong-tutorial-04.md
- book/src/pong-tutorial/pong-tutorial-05.md
- book/src/pong-tutorial/pong-tutorial-06.md
- book/src/testing.md
- book/src/testing/test_examples.md
- book/src/ui/interacting.md
- rustfmt.toml

</details>



This page explains the fundamental building blocks of games in Amethyst: entities and their components, with a focus on positioning and hierarchical relationships. For information about working with entity systems, see [Entity Component System](#2.1).

## What are Game Entities?

In Amethyst, game entities are the basic objects that exist in your game world. They follow the Entity Component System (ECS) architecture pattern, where:

- **Entities** are simple identifiers or containers
- **Components** are data attached to entities
- **Systems** process entities with specific components

This separation allows for flexible game object composition and efficient processing.

```mermaid
graph TD
    subgraph "Core Entity Concepts"
        E["Entity"] --- C["Components"]
        E --- H["Hierarchies"]
        
        C --- C1["Transform"]
        C --- C2["Named"]
        C --- C3["Parent/Children"]
        C --- C4["Game-specific<br>Components"]
        
        H --- H1["Parent-Child<br>Relationships"]
        H --- H2["Transform<br>Inheritance"]
    end
```

Sources: [amethyst_core/src/transform/components/transform.rs](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/transform.rs), [amethyst_core/src/transform/components/parent.rs](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/parent.rs), [amethyst_core/src/named.rs](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/named.rs)

## Creating and Managing Entities

Entities in Amethyst are created and managed through the `World` class. The `World` stores all the entities and their components.

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant World as "World"
    participant Entity as "Entity"
    participant Components as "Components"
    
    Game->>World: Create entity
    World->>Entity: Create with unique ID
    World-->>Game: Return entity
    Game->>World: Add components to entity
    World->>Components: Store components
    World->>Components: Associate with entity
    
    Game->>World: Fetch entities with component
    World->>Components: Query for entities
    Components-->>Game: Return matching entities
    
    Game->>World: Delete entity
    World->>Components: Remove all components
    World->>Entity: Remove entity
```

The basic operations with entities are:

### Creating Entities

```rust
// Create an entity with components
let entity = world.push((
    Transform::default(),
    Named::new("Player"),
));
```

### Adding Components to Entities

```rust
// Add a component to an existing entity
let component = MyComponent;
write_storage.insert(entity, component);
```

### Querying Entities with Components

```rust
// Iterate over all entities with specific components
for (entity, transform, named) in (&entities, &transforms, &names).join() {
    println!("Entity {} is at position {:?}", named.0, transform.translation());
}
```

### Removing Entities

```rust
// Remove an entity
entities.delete(entity);
```

Sources: [book/src/pong-tutorial/pong-tutorial-02.md:245-252](https://github.com/amethyst/amethyst/blob/master/book/src/pong-tutorial/pong-tutorial-02.md), [book/src/concepts/system.md:166-173](https://github.com/amethyst/amethyst/blob/master/book/src/concepts/system.md)

## Core Entity Components

### Transform Component

The `Transform` component is fundamental for positioning entities in space. It handles:

- Translation (position)
- Rotation
- Scale
- Local and global space transformations

```mermaid
classDiagram
    class Transform {
        +isometry: Isometry3~f32~
        +scale: Vector3~f32~
        +global_matrix: Matrix4~f32~
        +parent_matrix: Matrix4~f32~
        +new(position, rotation, scale)
        +set_translation(position)
        +translation() Vector3~f32~
        +set_rotation(rotation)
        +rotation() UnitQuaternion~f32~
        +move_forward(amount)
        +move_right(amount)
        +move_up(amount)
        +prepend_translation(translation)
        +append_translation(translation)
        +concat(other) Transform
    }
```

The Transform component encapsulates:
- Position in 3D space via translation vector
- Orientation via quaternion rotation
- Size via scale vector
- Hierarchical relationships via matrices

Key transformation operations:
- **Translation**: Moving an entity in space
- **Rotation**: Changing an entity's orientation
- **Scaling**: Resizing an entity
- **Concatenation**: Combining transformations

Sources: [amethyst_core/src/transform/components/transform.rs:17-57](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/transform.rs), [amethyst_core/src/transform/components/transform.rs:59-586](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/transform.rs)

### Named Component

The `Named` component gives a name to an entity, making it easier to identify and work with.

```rust
// Create an entity with a name
world.push((
    Transform::default(),
    Named::new("Player"),
));
```

Sources: [amethyst_core/src/named.rs:5-74](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/named.rs)

## Entity Hierarchies

Amethyst supports hierarchical relationships between entities through the `Parent` and `Children` components.

```mermaid
graph TD
    subgraph "Entity Hierarchy Example"
        Root["Root Entity<br>Transform: (0,0,0)"] --- Child1["Child Entity 1<br>Transform: (1,0,0)<br>Global: (1,0,0)"]
        Root --- Child2["Child Entity 2<br>Transform: (0,1,0)<br>Global: (0,1,0)"]
        Child1 --- Grandchild["Grandchild Entity<br>Transform: (0,0,1)<br>Global: (1,0,1)"]
    end
```

When entities are in a hierarchy:

1. A child entity has a `Parent` component pointing to its parent
2. A parent entity has a `Children` component containing references to its children
3. Transform changes are propagated through the hierarchy

Creating a parent-child relationship:

```rust
// Create parent and child entities
let parent = world.push((Transform::default(), Named::new("Parent")));
let child = world.push((Transform::default(), Named::new("Child"), Parent(parent)));
```

The transform system automatically updates the global transformations based on the parent-child relationships, ensuring that:

1. Children move, rotate, and scale with their parents
2. Children's local transformations are relative to their parent's space
3. Changes to a parent cascade to all its children

Sources: [amethyst_core/src/transform/components/parent.rs:7-21](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/parent.rs), [amethyst_core/src/transform/bundle.rs:15-29](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/bundle.rs)

## Transform System

The `TransformBundle` includes multiple systems that work together to manage entity transformations and hierarchies:

```mermaid
flowchart TD
    subgraph "TransformBundle Systems"
        MPS["MissingPreviousParentSystem"] --> PUS["ParentUpdateSystem"]
        PUS --> TS["TransformSystem"]
    end
    
    subgraph "System Responsibilities"
        MPS -.- MPS1["Handles detached entities"]
        PUS -.- PUS1["Updates parent-child relationships"]
        TS -.- TS1["Calculates global transforms"]
        TS -.- TS2["Propagates changes through hierarchy"]
    end
```

The transform systems handle:

1. **MissingPreviousParentSystem**: Tracks when entities have been detached from their parent
2. **ParentUpdateSystem**: Updates parent-child relationships when they change
3. **TransformSystem**: Calculates the global transformations for all entities based on their local transformations and any parent-child relationships

Adding the transform systems to your game:

```rust
let game_data = DispatcherBuilder::default()
    .add_bundle(TransformBundle::new())?;
```

Sources: [amethyst_core/src/transform/bundle.rs:15-29](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/bundle.rs), [amethyst_core/src/transform/components/mod.rs:1-12](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/mod.rs)

## Practical Example: Creating Game Entities

Here's an example from the Pong tutorial showing how entities are created in practice:

```mermaid
graph TD
    subgraph "Pong Game Entities"
        Camera["Camera Entity"]
        LeftPaddle["Left Paddle Entity"]
        RightPaddle["Right Paddle Entity"]
        Ball["Ball Entity"]
        Score["Score Entities"]
    end
    
    subgraph "Components"
        Camera --- C1["Camera"]
        Camera --- C2["Transform"]
        
        LeftPaddle --- P1["Paddle<Side::Left>"]
        LeftPaddle --- P2["Transform"]
        LeftPaddle --- P3["SpriteRender"]
        
        RightPaddle --- R1["Paddle<Side::Right>"]
        RightPaddle --- R2["Transform"]
        RightPaddle --- R3["SpriteRender"]
        
        Ball --- B1["Ball"]
        Ball --- B2["Transform"]
        Ball --- B3["SpriteRender"]
        
        Score --- S1["UiTransform"]
        Score --- S2["UiText"]
    end
```

Creating a camera entity:

```rust
fn initialize_camera(world: &mut World) {
    let mut transform = Transform::default();
    transform.set_translation_xyz(ARENA_WIDTH * 0.5, ARENA_HEIGHT * 0.5, 1.0);

    world.push((Camera::standard_2d(ARENA_WIDTH, ARENA_HEIGHT), transform));
}
```

Creating paddle entities:

```rust
fn initialize_paddles(world: &mut World, sprite_sheet_handle: Handle<SpriteSheet>) {
    let mut left_transform = Transform::default();
    let mut right_transform = Transform::default();

    // Position the paddles
    let y = ARENA_HEIGHT / 2.0;
    left_transform.set_translation_xyz(PADDLE_WIDTH * 0.5, y, 0.0);
    right_transform.set_translation_xyz(ARENA_WIDTH - PADDLE_WIDTH * 0.5, y, 0.0);

    // Create a sprite render for the paddles
    let sprite_render = SpriteRender::new(sprite_sheet_handle, 0);

    // Create the left paddle entity
    world.push((
        sprite_render.clone(),
        Paddle::new(Side::Left),
        left_transform,
    ));

    // Create the right paddle entity
    world.push((
        sprite_render,
        Paddle::new(Side::Right),
        right_transform,
    ));
}
```

Sources: [book/src/pong-tutorial/pong-tutorial-02.md:96-104](https://github.com/amethyst/amethyst/blob/master/book/src/pong-tutorial/pong-tutorial-02.md), [book/src/pong-tutorial/pong-tutorial-02.md:238-253](https://github.com/amethyst/amethyst/blob/master/book/src/pong-tutorial/pong-tutorial-02.md), [book/src/pong-tutorial/pong-tutorial-04.md:56-70](https://github.com/amethyst/amethyst/blob/master/book/src/pong-tutorial/pong-tutorial-04.md)

## Common Entity Operations

Here are some common operations performed on entities:

### Moving Entities

```rust
// Move an entity
transform.prepend_translation_xyz(x, y, z);
transform.append_translation_xyz(x, y, z);

// Move in local space (relative to entity's orientation)
transform.move_forward(amount);
transform.move_right(amount);
transform.move_up(amount);
```

### Rotating Entities

```rust
// Rotate an entity
transform.prepend_rotation_x_axis(angle);
transform.append_rotation_y_axis(angle);
transform.set_rotation_euler(x, y, z);

// Make entity face a direction
transform.face_towards(target, up);
```

### Scaling Entities

```rust
// Scale an entity
transform.set_scale(Vector3::new(x, y, z));
```

Sources: [amethyst_core/src/transform/components/transform.rs:180-262](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/transform.rs), [amethyst_core/src/transform/components/transform.rs:316-413](https://github.com/amethyst/amethyst/blob/master/amethyst_core/src/transform/components/transform.rs)

## Summary

Game entities in Amethyst use the Entity Component System architecture to create flexible, composable game objects:

1. **Entities** are identifiers created and managed via the `World`
2. **Components** like `Transform`, `Named`, `Parent`, and `Children` define an entity's behavior and relationships
3. **Systems** process entities with specific components, allowing for efficient and modular game logic
4. **Entity hierarchies** enable complex relationships between game objects
5. **The Transform system** handles positioning, rotation, and scaling of entities

Understanding game entities is fundamental to building games with Amethyst, as they form the foundation of your game world.

---

