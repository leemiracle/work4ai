<!-- source: DeepWiki mcp.deepwiki.com · repo love2d/love · page 3 Physics System · fetched 2026-11-12 -->

# Physics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changes.txt
- src/modules/physics/box2d/Body.cpp
- src/modules/physics/box2d/Body.h
- src/modules/physics/box2d/Physics.cpp
- src/modules/physics/box2d/Physics.h
- src/modules/physics/box2d/World.cpp
- src/modules/physics/box2d/World.h
- src/modules/physics/box2d/wrap_Body.cpp
- src/modules/physics/box2d/wrap_Body.h
- src/modules/physics/box2d/wrap_Physics.cpp
- src/modules/physics/box2d/wrap_Physics.h
- src/modules/physics/box2d/wrap_World.cpp
- src/modules/physics/box2d/wrap_World.h

</details>



The Physics System in LÖVE provides a 2D rigid body physics simulation through integration with Box2D. This module allows for realistic physics behavior including collisions, joints, forces, impulses, and various physical constraints. The physics system is separate from but works alongside the [Graphics System](#2) to provide a complete game development environment.

## Core Architecture

The LÖVE physics system is a wrapper around the Box2D library, translating C++ Box2D functionality into Lua-accessible components. The system manages physical simulations in a separate space from rendering, with built-in unit scaling to handle the conversion between pixel coordinates and physics simulation units (meters).

```mermaid
classDiagram
    class Physics["Physics Module (love.physics)"] {
        +newWorld()
        +newBody()
        +newShapes()
        +newJoints()
        +setMeter()
        +getMeter()
    }
    
    class World {
        +update(dt)
        +setGravity()
        +getContacts()
        +rayCast()
        +queryShapesInArea()
        +setCallbacks()
    }
    
    class Body {
        +getPosition()
        +setPosition()
        +applyForce()
        +applyImpulse()
        +getType()
        +setType()
    }
    
    class Shape {
        <<abstract>>
        +getType()
        +setDensity()
        +setFriction()
        +setRestitution()
    }
    
    class Contact {
        +isTouching()
        +getNormal()
        +getPositions()
        +getFriction()
        +getRestitution()
    }
    
    World "1" o-- "*" Body : contains
    Body "1" o-- "*" Shape : has
    World "1" o-- "*" Joint : contains
    World "1" o-- "*" Contact : manages
    
    Shape <|-- CircleShape
    Shape <|-- PolygonShape
    Shape <|-- EdgeShape
    Shape <|-- ChainShape
    
    Physics ..> World : creates
    Physics ..> Body : creates
    Physics ..> Shape : creates
    Physics ..> Joint : creates
```

Sources: src/modules/physics/box2d/Physics.h:56-473, src/modules/physics/box2d/World.h:59-348, src/modules/physics/box2d/Body.h:49-432

## Core Components and Relationships

### Physics Module

The Physics module (`love.physics`) is the entry point to the physics system. It provides factory methods to create worlds, bodies, and joints, and handles global settings like the meter scale. This module is implemented in `Physics.cpp` and exposed to Lua through `wrap_Physics.cpp`.

### World

The World is the container for all physics objects and is responsible for the simulation. It holds and manages:

- Bodies (physical entities with position and movement properties)
- Joints (constraints between bodies)
- Contacts (information about collisions between shapes)

The World handles collision detection, forces, and runs the simulation steps that update the physics state.

### Bodies

Bodies represent physical objects in the simulation. Each Body has:

- A position and orientation
- Linear and angular velocity
- Mass properties
- Type (static, dynamic, or kinematic)

Bodies themselves don't have collision geometry - this is provided by attaching one or more Shapes to them.

### Shapes

Shapes define the collision geometry for Bodies. Types include:

- CircleShape
- PolygonShape (including rectangles)
- EdgeShape
- ChainShape

Shapes have properties like density, friction, and restitution (bounciness).

### Joints

Joints constrain the movement of bodies relative to each other. LÖVE supports various joint types:

- DistanceJoint
- RevoluteJoint
- PrismaticJoint
- MouseJoint
- PulleyJoint
- GearJoint
- WeldJoint
- WheelJoint
- RopeJoint
- MotorJoint

Each type of joint provides different constraints and behaviors.

### Contacts

Contacts represent collision points between shapes. They provide information about the collision like contact points, normal vectors, and friction.

Sources: src/modules/physics/box2d/Physics.cpp:37-474, src/modules/physics/box2d/World.cpp:39-759, src/modules/physics/box2d/Body.cpp:40-596

## Key Concepts

### Physics Space vs. Pixel Space

Box2D operates in meters for optimal simulation, while LÖVE games typically use pixels. The physics system automatically handles this conversion with a scale factor:

```mermaid
graph LR
    pixelSpace["Pixel Space (LÖVE)"] <--> |"scaleDown()/scaleUp()"| meterSpace["Meter Space (Box2D)"]
    
    subgraph "Physics Module"
        direction TB
        scaleDown["Physics.scaleDown()"]
        scaleUp["Physics.scaleUp()"]
    end
    
    pixelSpace --- |"Default: 30 pixels = 1 meter"| meterSpace
    scaleDown --> meterSpace
    scaleUp --> pixelSpace
```

The default scale is 30 pixels = 1 meter, but this can be customized with `love.physics.setMeter()`.

Sources: src/modules/physics/box2d/Physics.cpp:353-403

### Body Types

Bodies can be one of three types, affecting how they behave in the simulation:

| Type | Description | Use Cases |
|------|-------------|-----------|
| Static | Zero mass, zero velocity, can't move | Ground, walls, fixed obstacles |
| Dynamic | Positive mass, moves according to forces | Players, moving objects, projectiles |
| Kinematic | Zero mass, can move with velocity but not affected by forces | Moving platforms, conveyor belts |

Sources: src/modules/physics/box2d/Body.cpp:152-169, src/modules/physics/box2d/Body.cpp:290-306

### Simulation and Update Loop

The physics world is updated by calling `World:update(dt)` in the game's update loop. This advances the simulation by the specified time step, and is typically called once per frame:

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant World as "Physics World"
    participant Bodies as "Bodies"
    participant Joints as "Joints"
    participant Contacts as "Contacts"
    
    Game->>World: update(dt)
    World->>World: Step simulation
    World->>Bodies: Update positions and velocities
    World->>Joints: Apply constraints
    World->>Contacts: Detect and resolve collisions
    
    World-->>Game: Return control
    Game->>World: Query updated state
    World-->>Game: Return positions, velocities, etc.
```

Sources: src/modules/physics/box2d/World.cpp:305-339

### Collision Callbacks

The physics world can trigger Lua callbacks on collision events:

1. **beginContact** - Called when two fixtures start touching
2. **endContact** - Called when two fixtures stop touching
3. **preSolve** - Called before collision resolution
4. **postSolve** - Called after collision resolution

These callbacks enable custom game logic in response to physics events.

Sources: src/modules/physics/box2d/World.cpp:341-365, src/modules/physics/box2d/World.cpp:395-446

## Practical Usage

### Creating a Physics World

```lua
-- Create a world with gravity of 0,9.81 (earth gravity pointing down) 
-- and allow bodies to sleep when inactive
local world = love.physics.newWorld(0, 9.81, true)
```

### Creating Bodies and Shapes

```lua
-- Create a dynamic body at position 100,100
local body = love.physics.newBody(world, 100, 100, "dynamic")

-- Create a circle shape with radius 20 pixels
local shape = love.physics.newCircleShape(20)

-- Attach the shape to the body with a density of 1
local fixture = love.physics.newFixture(body, shape, 1)

-- Set physical properties
fixture:setRestitution(0.6)  -- Bounciness
fixture:setFriction(0.5)     -- Surface friction
```

### The Update Loop

```lua
function love.update(dt)
    -- Update the physics world
    world:update(dt)
    
    -- Get the position of a body for rendering
    x, y = body:getPosition()
    angle = body:getAngle()
end

function love.draw()
    -- Draw a representation of the physical body
    love.graphics.circle("fill", x, y, 20)
end
```

### Applying Forces

```lua
-- Apply force at the center of the body
body:applyForce(100, 0)  -- Push right with 100N

-- Apply impulse (immediate change in momentum)
body:applyLinearImpulse(0, -100)  -- Jump upward
```

### Querying the World

```lua
-- Find all shapes in a rectangular area
local shapes = world:getShapesInArea(x1, y1, x2, y2)

-- Cast a ray and find the first object hit
local shape, x, y, nx, ny, fraction = world:rayCastClosest(x1, y1, x2, y2)
```

Sources: src/modules/physics/box2d/wrap_Physics.cpp:53-783, src/modules/physics/box2d/wrap_World.cpp:38-281, src/modules/physics/box2d/wrap_Body.cpp:40-789

## Advanced Features

### Collision Filtering

Bodies and fixtures can be assigned to collision categories and given masks to control which objects can collide with each other.

### Raycasting

The physics world supports different raycasting modes:
- `rayCast` - Call a function for each fixture hit by a ray
- `rayCastAny` - Find if a ray hits any fixture
- `rayCastClosest` - Find the closest fixture hit by a ray

Sources: src/modules/physics/box2d/World.cpp:595-695

### Shape Queries

Find shapes in a given area:
- `queryShapesInArea` - Call a function for each shape in an area
- `getShapesInArea` - Return all shapes in an area

Sources: src/modules/physics/box2d/World.cpp:595-623

### Complex Joints

LÖVE supports a wide variety of joints for connecting bodies, each with unique properties:

```mermaid
graph TD
    Joint["Joint (Base Class)"] --> RevoluteJoint["RevoluteJoint (Rotation)"]
    Joint --> PrismaticJoint["PrismaticJoint (Linear)"]
    Joint --> DistanceJoint["DistanceJoint (Fixed Length)"]
    Joint --> PulleyJoint["PulleyJoint (Pulley System)"]
    Joint --> MouseJoint["MouseJoint (Mouse Control)"]
    Joint --> GearJoint["GearJoint (Gears)"]
    Joint --> WheelJoint["WheelJoint (Car Wheel)"]
    Joint --> WeldJoint["WeldJoint (Fixed Connection)"]
    Joint --> RopeJoint["RopeJoint (Max Distance)"]
    Joint --> MotorJoint["MotorJoint (Position Control)"]
    Joint --> FrictionJoint["FrictionJoint (Friction)"]
    
    Body1["Body 1"] --- RevoluteJoint
    Body2["Body 2"] --- RevoluteJoint
    
    Body1 --- PrismaticJoint
    Body2 --- PrismaticJoint
```

Sources: src/modules/physics/box2d/Physics.cpp:235-308, src/modules/physics/box2d/wrap_Physics.cpp:479-759

## Implementation Details

### Box2D Integration

LÖVE's physics system is a thin wrapper around Box2D, translating between Lua and C++ and handling memory management. Key integration points include:

1. **Object Management**: LÖVE tracks Box2D objects to manage their lifecycle and prevent memory leaks.
2. **Lua Callbacks**: C++ code invokes Lua callbacks for collision events and other physics interactions.
3. **Unit Scaling**: Automatic conversion between Box2D's meter units and LÖVE's pixel units.

### Component Lifecycle

1. **World** - Container for all physics objects; manages simulation and Box2D callbacks
2. **Body** - Physical entity with position and velocity; persists across frames
3. **Shape/Fixture** - Collision geometry attached to bodies
4. **Joint** - Constraints between bodies
5. **Contact** - Temporary objects created during collision detection

### Memory Management

The physics system uses reference counting to manage memory. When objects are created in Lua, they're also tracked in C++. Destruction happens when either:

1. Objects are explicitly destroyed (`world:destroy()`, `body:destroy()`)
2. Objects are garbage collected in Lua and their reference count drops to zero

Sources: src/modules/physics/box2d/World.cpp:740-755, src/modules/physics/box2d/Body.cpp:551-570

## Common Pitfalls and Best Practices

1. **Scale Awareness**: Always remember the conversion between pixels and meters. Values like density, force, and impulse work in the physics system's meter scale.

2. **Performance Considerations**:
   - Keep the number of dynamic bodies to a minimum
   - Use simple collision shapes where possible
   - Consider using sleep settings for inactive bodies

3. **Stability Issues**:
   - Avoid very small or very large bodies
   - Don't use extremely high velocities
   - Consider splitting the simulation step if physics is unstable

4. **Best Practices**:
   - Update the physics world with a fixed time step for consistent simulation
   - Use Box2D debugging to visualize physics objects during development
   - Group objects with collision filtering to improve performance

---

